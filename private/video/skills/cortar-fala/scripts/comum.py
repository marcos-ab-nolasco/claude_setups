"""Base comum: caminhos, ffmpeg, informações do vídeo, leitura de áudio."""
import json
import os
import re
import subprocess
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
SKILL = Path(__file__).resolve().parent.parent
WINDOWS, MAC = sys.platform.startswith("win"), sys.platform == "darwin"
CASA = Path.home() / "luz-camera-prompt"
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
if WINDOWS and not str(Path.home()).isascii():  # o leitor do modelo não abre pasta com acento no Windows
    os.environ.setdefault("HF_HOME", os.path.join(os.environ.get("PUBLIC") or os.path.join(os.environ.get("SystemDrive", "C:") + os.sep, "Users", "Public"), "luz-camera-prompt", "modelos"))
for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import numpy as np  # noqa: E402

SR = 48000
FPS_PADRAO = (24000 / 1001, 24, 25, 30000 / 1001, 30, 48, 50, 60000 / 1001, 60)


class Erro(Exception):
    """Erro que a pessoa consegue resolver: aparece sem o rastro técnico."""


def _ffmpeg():
    if os.environ.get("CORTE_FFMPEG"):
        return os.environ["CORTE_FFMPEG"]
    import imageio_ffmpeg  # vem com a skill: igual no Mac, no Windows e no Linux
    return imageio_ffmpeg.get_ffmpeg_exe()


FFMPEG = _ffmpeg()


def ff(*args, entrada=None):
    """Roda o ffmpeg e devolve o que ele escreveu (stderr). Para com a mensagem dele se falhar."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-y", *map(str, args)], input=entrada, capture_output=True)
    err = r.stderr.decode("utf-8", "replace")
    if r.returncode:
        raise Erro("o ffmpeg parou: " + " ".join(l for l in err.strip().splitlines()[-4:])[:700])
    return err


def info(arq):
    """Duração, tamanho já girado, quadros por segundo, cor e faixas de áudio, lidos do próprio ffmpeg."""
    if not Path(arq).is_file():
        raise Erro(f"não achei o arquivo: {arq}")
    t = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-i", str(arq)], capture_output=True).stderr.decode("utf-8", "replace")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    r = {"arquivo": str(arq), "duracao": int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0, "audios": [], "video": None}
    blocos = re.split(r"\n(?=\s*Stream #)", t)
    for b in blocos:
        c = re.match(r"\s*Stream #0:(\d+).*?: (Video|Audio): (\w+)", b)
        if not c:
            continue
        if c[2] == "Audio":
            h = re.search(r", (\d+) Hz, ([^,\n]+)", b)
            if h and c[3] not in ("none", "apple_apac", "unknown"):  # o áudio espacial do iPhone não abre; o comum vem ao lado
                r["audios"].append({"faixa": int(c[1]), "codec": c[3], "canais": h[2].strip()})
        elif r["video"] is None and "attached pic" not in b:
            s = re.search(r", (\d{2,5})x(\d{2,5})", b)
            if not s:
                continue
            w, h = int(s[1]), int(s[2])
            sar = re.search(r"SAR (\d+):(\d+)", b)
            if sar and int(sar[2]) and int(sar[1]) != int(sar[2]):
                w = round(w * int(sar[1]) / int(sar[2]))
            g = re.search(r"rotation of (-?[\d.]+)", b)
            if g and abs(round(float(g[1]))) % 180 == 90:
                w, h = h, w
            f = re.search(r"([\d.]+) fps", b) or re.search(r"([\d.]+) tbr", b)
            fps = float(f[1]) if f else 30.0
            pix = re.search(r"Video: [^,]*(?:\([^)]*\))?[^,]*, ([a-z0-9]+)(?:\(([^)]*)\))?", b)
            cor = b.split("\n")[0]
            r["video"] = {"faixa": int(c[1]), "codec": c[3], "largura": w, "altura": h, "fps": fps,
                          "hdr": "hlg" if "arib-std-b67" in cor else "pq" if "smpte2084" in cor else "",
                          "bt2020": "bt2020" in cor, "pix": pix[1] if pix else ""}
    if not r["video"]:
        raise Erro(f"{Path(arq).name} não tem imagem que dê para abrir")
    return r


def fps_de_saida(fps):
    p = min(FPS_PADRAO, key=lambda x: abs(x - fps))
    if abs(p - fps) / fps < 0.03:
        return p
    return 60.0 if fps > 60 else 30.0 if fps > 26 else 25.0


def fps_texto(f):
    return f"{round(f * 1.001) * 1000}/1001" if abs(f - round(f)) > 0.005 else str(round(f))


def audio_bruto(arq, faixa=None, canais=2, sr=SR):
    """Áudio na mesma linha do tempo da imagem: o zero é o zero do arquivo, com os buracos preenchidos."""
    mapa = ["-map", f"0:{faixa}"] if faixa is not None else ["-map", "0:a:0"]
    p = subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-i", str(arq), *mapa, "-af", "aresample=async=1:first_pts=0",
                        "-ac", str(canais), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.float32)
    if not len(a):
        raise Erro(f"não consegui abrir o som de {Path(arq).name}: " + p.stderr.decode("utf-8", "replace")[-300:])
    return a[: len(a) // canais * canais].reshape(-1, canais)


def le(p, padrao=None):
    p = Path(p)
    if not p.exists():
        return padrao
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise Erro(f"{p.name} tem um erro de escrita: {e}")


def grava(p, d):
    p = Path(p)
    t = p.with_name(p.name + ".tmp")
    t.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(t, p)


def tc(s):
    s = max(0.0, s)
    return f"{int(s // 60)}:{s % 60:04.1f}"


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-7))


def diz(*a):
    print(*a, flush=True)
