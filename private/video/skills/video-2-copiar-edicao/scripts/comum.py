"""Funções compartilhadas: achar ffmpeg, rodar comandos, ler vídeo quadro a quadro."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import warnings

import numpy as np

warnings.filterwarnings("ignore", category=RuntimeWarning)  # avisos numéricos inofensivos (sklearn/librosa)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

SKILL = Path(__file__).resolve().parent.parent
# o sistema de download novo do Hugging Face (Xet) às vezes trava no meio; o clássico é estável
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
WINDOWS = sys.platform.startswith("win")
if WINDOWS and not str(Path.home()).isascii():  # o leitor do modelo não abre pasta com acento no Windows
    os.environ.setdefault("HF_HOME", os.path.join(os.environ.get("PUBLIC") or os.path.join(os.environ.get("SystemDrive", "C:") + os.sep, "Users", "Public"), "luz-camera-prompt", "modelos"))

for _f in (sys.stdout, sys.stderr):  # Windows: console em UTF-8 (acentos e ✔ ▶)
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _achar(nome, obrigatorio=True):
    if os.environ.get("CLONAR_FFMPEG_EMBUTIDO") and nome in ("ffmpeg", "ffprobe"):  # teste: como um PC sem ffmpeg
        if nome == "ffprobe":
            return None
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    for p in (os.environ.get(nome.upper()), shutil.which(nome),
              str(Path.cwd() / "tools/bin" / nome), f"/opt/homebrew/bin/{nome}", f"/usr/local/bin/{nome}"):
        if p and Path(p).exists():
            return p
    if nome == "ffmpeg":
        try:  # ffmpeg que vem junto com a skill (pacote imageio-ffmpeg, instalado pelo setup.sh)
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            pass
    if obrigatorio:
        sys.exit(f"Não achei o {nome}. Rode o setup.sh da skill de novo.")
    return None


FFMPEG = _achar("ffmpeg")
FFPROBE = _achar("ffprobe", obrigatorio=False)  # opcional: sem ele, lemos as informações pelo ffmpeg

# Bibliotecas (Whisper, Demucs, librosa) chamam "ffmpeg" pelo nome: garante um ffmpeg no PATH.
_bin = SKILL / "bin"
if not shutil.which("ffmpeg"):
    try:
        _bin.mkdir(exist_ok=True)
        _atalho = _bin / ("ffmpeg.exe" if WINDOWS else "ffmpeg")
        if not _atalho.exists():
            if WINDOWS:  # link simbólico pede administrador no Windows: usa hardlink ou cópia
                try:
                    os.link(FFMPEG, _atalho)
                except OSError:
                    shutil.copy2(FFMPEG, _atalho)
            else:
                _atalho.unlink(missing_ok=True)  # atalho quebrado
                _atalho.symlink_to(FFMPEG)
    except OSError:
        pass
os.environ["PATH"] = f"{_bin}{os.pathsep}{os.environ.get('PATH', '')}"


def rodar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        raise RuntimeError(f"falhou: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-2000:]}")
    return r.stdout + r.stderr


def _info_ffmpeg(caminho):
    """Informações do vídeo lendo a saída do `ffmpeg -i` (quando não há ffprobe)."""
    import re
    err = subprocess.run([FFMPEG, "-hide_banner", "-i", str(caminho)], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stderr
    res = {"duracao": 0.0, "tem_audio": " Audio: " in err}
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if m:
        res["duracao"] = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    v = re.search(r"Stream #.*?Video: (\w+).*?, (\d{2,5})x(\d{2,5})", err)
    if v:
        w, h = int(v[2]), int(v[3])
        fps = re.search(r"([\d.]+) fps", err) or re.search(r"([\d.]+) tbr", err)
        rot = re.search(r"rotat\w* of (-?[\d.]+)", err) or re.search(r"rotate\s*:\s*(-?\d+)", err)
        if rot and abs(round(float(rot[1]))) % 180 == 90:
            w, h = h, w
        res.update({"largura": w, "altura": h, "fps": round(float(fps[1]), 3) if fps else 30.0, "codec": v[1],
                    "cor": "smpte2084" if "smpte2084" in err else ("arib-std-b67" if "arib-std-b67" in err else ""),
                    "pix_fmt": ""})
    return res


def info(caminho):
    if not FFPROBE:
        return _info_ffmpeg(caminho)
    out = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams",
                          str(caminho)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    res = {"duracao": float(d["format"].get("duration", 0)), "tem_audio": a is not None}
    if v:
        num, den = v.get("avg_frame_rate", "30/1").split("/")
        fps = float(num) / float(den) if float(den) else 30.0
        if fps <= 0 or fps > 240:
            num, den = v.get("r_frame_rate", "30/1").split("/")
            fps = float(num) / float(den)
        w, h = int(v["width"]), int(v["height"])
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = int(v.get("tags", {}).get("rotate", rot))
        if abs(rot) in (90, 270):
            w, h = h, w
        res.update({"largura": w, "altura": h, "fps": round(fps, 3), "codec": v.get("codec_name"),
                    "cor": v.get("color_transfer") or "", "pix_fmt": v.get("pix_fmt")})
    return res


def ler_quadros(caminho, largura, fps=None, inicio=None, duracao=None, cinza=False):
    """Gera (indice, array HxWx3 uint8 RGB) de um vídeo, redimensionado pra `largura`."""
    inf = info(caminho)
    altura = int(round(inf["altura"] * largura / inf["largura"] / 2) * 2)
    cmd = [FFMPEG, "-v", "error"]
    if inicio is not None:
        cmd += ["-ss", f"{inicio:.3f}"]
    cmd += ["-i", str(caminho)]
    if duracao is not None:
        cmd += ["-t", f"{duracao:.3f}"]
    vf = f"scale={largura}:{altura}:flags=area"
    if fps:
        vf = f"fps={fps}," + vf
    pix = "gray" if cinza else "rgb24"
    cmd += ["-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"]
    canais = 1 if cinza else 3
    tam = largura * altura * canais
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    i = 0
    try:
        while True:
            buf = p.stdout.read(tam)
            if len(buf) < tam:
                break
            a = np.frombuffer(buf, np.uint8)
            yield i, (a.reshape(altura, largura) if cinza else a.reshape(altura, largura, 3))
            i += 1
    finally:
        p.stdout.close()
        p.wait()


def caminho_filtro(p):
    """Caminho seguro dentro de um filtro do ffmpeg (ex.: lut3d=...). No Windows, C:\\x vira C\\:/x."""
    q = Path(p).resolve().as_posix().replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    return f"'{q}'"


def tc(seg):
    m, s = divmod(max(seg, 0), 60)
    return f"{int(m)}:{s:05.2f}"


def fonte_padrao(tamanho, negrito=True):
    from PIL import ImageFont
    for p in (str(SKILL / "fontes" / "Inter-VF.ttf"), "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, tamanho)
            except Exception:
                pass
    return ImageFont.load_default()
