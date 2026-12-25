#!/usr/bin/env python3
"""Instalador da skill Clonar Estilo — Mac, Windows e Linux.

Normalmente quem chama é o setup.sh (Mac/Linux) ou o setup.ps1 (Windows).
Direto: python instalar.py [--leve] [--refazer]
  --leve     não instala o Demucs (separador de voz/música): instala mais rápido, mede o som com menos precisão
  --refazer  apaga o ambiente (.venv) e instala de novo
Só usa a biblioteca padrão do Python (roda antes de qualquer pacote existir).
"""
import os
import platform
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SO = platform.system()  # Darwin | Windows | Linux
MAC, WIN = SO == "Darwin", SO == "Windows"
ARM = platform.machine().lower() in ("arm64", "aarch64")
VENV = AQUI / ".venv"
PY = VENV / ("Scripts/python.exe" if WIN else "bin/python")
# sem puxar o opencv-python com tela; o pacote diz que só vai até o Python 3.12, mas é código puro e roda nos mais novos
OCR = ("--no-deps", "--ignore-requires-python", "rapidocr-onnxruntime==1.4.4")
if WIN and not str(Path.home()).isascii():  # o leitor do modelo não abre pasta com acento no Windows
    os.environ.setdefault("HF_HOME", os.path.join(os.environ.get("PUBLIC") or os.path.join(os.environ.get("SystemDrive", "C:") + os.sep, "Users", "Public"), "luz-camera-prompt", "modelos"))

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # o download Xet do Hugging Face às vezes trava
os.environ.setdefault("PYTHONUTF8", "1")

for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def ok(m):
    print(f"  ✔ {m}", flush=True)


def aviso(m):
    print(f"  ! {m}", flush=True)


def erro(m):
    print(f"  ✘ {m}", flush=True)


def etapa(m):
    print(f"▶ {m}", flush=True)


def pip(*pkgs, quieto=True):
    cmd = [str(PY), "-m", "pip", "install", "--disable-pip-version-check"] + (["-q"] if quieto else []) + list(pkgs)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        (AQUI / ".instalacao_erro.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
        return False
    return True


def rodar_py(codigo, rotulo):
    r = subprocess.run([str(PY), "-c", codigo], cwd=AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        (AQUI / ".instalacao_erro.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
        erro(f"{rotulo} (detalhes em .instalacao_erro.txt)")
        return False
    return True


def main():
    args = sys.argv[1:]
    print("▶ Clonar Estilo — instalação", flush=True)
    v = sys.version_info
    ok(f"{SO} {platform.release()} · {platform.machine()} · Python {v.major}.{v.minor}")
    if v < (3, 9) or v >= (3, 15):
        erro("Precisa do Python 3.10 a 3.14 (o melhor é o 3.12): https://www.python.org/downloads/")
        return 1
    if WIN and sysconfig.get_platform() != "win-amd64":
        erro("Precisa do Python de 64 bits comum (x64), mesmo em computador com processador ARM. O setup.ps1 instala o certo.")
        return 1
    if MAC and not ARM:
        aviso("Mac com Intel: funciona, mas a transcrição fica mais lenta.")
    if MAC:  # arquivos baixados vêm "em quarentena": libera só a pasta da skill
        subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(AQUI)], capture_output=True)

    etapa("Ambiente Python da skill (.venv) — 5 a 15 minutos na primeira vez")
    if "--refazer" in args and VENV.exists():
        shutil.rmtree(VENV)
    if VENV.exists() and (not PY.exists() or subprocess.run([str(PY), "-m", "pip", "--version"], capture_output=True).returncode != 0):
        shutil.rmtree(VENV, ignore_errors=True)  # sobra de uma instalação que parou no meio
    if not PY.exists():
        r = subprocess.run([sys.executable, "-m", "venv", str(VENV)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            shutil.rmtree(VENV, ignore_errors=True)
            erro("não consegui criar o ambiente Python: " + (r.stdout + r.stderr).strip()[-300:])
            if not MAC and not WIN:
                erro("no Ubuntu e no Debian falta um pedaço: sudo apt install python3-venv")
            return 1
    pip("--upgrade", "pip")
    base = ["numpy<2.3" if v < (3, 14) else "numpy", "pillow", "scipy", "scikit-learn", "soundfile", "librosa", "imageio-ffmpeg", "yt-dlp"]
    perfil_win = os.environ.get("CLONAR_PERFIL") == "windows"  # só pra testar o pacote do Windows em outro sistema
    if MAC and ARM and not perfil_win:
        extra = ["opencv-python-headless", "mlx-whisper"]
    else:
        # Whisper do ctranslate2 + leitor de texto RapidOCR. OpenCV "headless": servidor sem tela (Linux) não tem libGL
        extra = ["opencv-python-headless", "faster-whisper", "onnxruntime", "pyclipper", "shapely", "six", "pyyaml", "tqdm"]
    ok_pkgs = pip(*(base + extra))
    if ok_pkgs and not (MAC and ARM and not perfil_win):
        ok_pkgs = pip(*OCR)
    if not ok_pkgs:
        erro("falhou ao instalar os pacotes (detalhes em .instalacao_erro.txt). Confira a internet e rode de novo.")
        return 1
    ok("pacotes (inclui ffmpeg, Whisper e yt-dlp)")
    if "--leve" not in args:
        if pip("demucs", "torchaudio"):
            ok("Demucs (separa voz e música para medir o som da referência)")
        else:
            aviso("Demucs não instalou — segue sem ele (o som da referência é medido com menos precisão)")

    etapa("Leitor de texto (lê as legendas da referência)")
    lido = False
    if MAC and shutil.which("swiftc") and not perfil_win:
        (AQUI / "bin").mkdir(exist_ok=True)
        r = subprocess.run(["swiftc", "-O", str(AQUI / "scripts/ocr.swift"), "-o", str(AQUI / "bin/ocr")], capture_output=True)
        lido = r.returncode == 0
        if lido:
            ok("leitor nativo da Apple")
    if not lido:
        if MAC:
            pip("onnxruntime", "pyclipper", "shapely", "six", "pyyaml", "tqdm")
            pip(*OCR)
        if rodar_py("from rapidocr_onnxruntime import RapidOCR; RapidOCR()", "leitor de texto"):
            ok("RapidOCR")
        else:
            aviso("sem leitor de texto — a análise segue sem ler as legendas")

    etapa("Efeitos sonoros")
    if rodar_py("import runpy, sys; sys.argv=['sfx.py']; runpy.run_path('scripts/sfx.py', run_name='__main__')", "efeitos sonoros"):
        ok("sons/ (14 efeitos próprios)")

    etapa("Modelo de transcrição (baixa ~1,5 GB na primeira vez)")
    aquecer = (
        "import sys; sys.path.insert(0, 'scripts'); import comum; import numpy as np\n"
        "import os\n"
        "try:\n"
        "    if os.environ.get('CLONAR_PERFIL') == 'windows': raise ImportError\n"
        "    import mlx_whisper\n"
        "    mlx_whisper.transcribe(np.zeros(16000, dtype='float32'), path_or_hf_repo='mlx-community/whisper-large-v3-turbo')\n"
        "except ImportError:\n"
        "    from faster_whisper import WhisperModel\n"
        "    m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')\n"
        "    list(m.transcribe(np.zeros(16000, dtype='float32'))[0])\n"
    )
    if not rodar_py(aquecer, "o modelo de transcrição não ficou pronto"):
        return 1
    ok("Whisper pronto")

    etapa("Teste final")
    teste = (
        "import sys, subprocess; sys.path.insert(0, 'scripts')\n"
        "import comum, cv2, librosa, PIL, ocr\n"
        "f = subprocess.run([comum.FFMPEG, '-hide_banner', '-filters'], capture_output=True, text=True, errors='replace').stdout\n"
        "assert 'lut3d' in f and 'loudnorm' in f, 'ffmpeg sem filtros'\n"
        "print('ocr:', ocr.motor())\n"
    )
    if not rodar_py(teste, "o teste final falhou"):
        return 1
    ok("tudo funcionando")
    print("\n✔ Clonar Estilo instalado. Feche e abra o Claude, depois mande o vídeo de referência.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
