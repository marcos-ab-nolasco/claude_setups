#!/usr/bin/env python3
"""Instalador da skill Remix — Mac, Windows e Linux.

Normalmente quem chama é o setup.sh (Mac/Linux) ou o setup.ps1 (Windows).
Direto: python instalar.py [--leve] [--refazer]
  --leve     não instala o Demucs (separador de voz): instala mais rápido, mas o remix não usa a voz original sozinha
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
SO = platform.system()
MAC, WIN = SO == "Darwin", SO == "Windows"
VENV = AQUI / ".venv"
PY = VENV / ("Scripts/python.exe" if WIN else "bin/python")
os.environ.setdefault("PYTHONUTF8", "1")
for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def ok(m): print(f"  ✔ {m}", flush=True)
def aviso(m): print(f"  ! {m}", flush=True)
def erro(m): print(f"  ✘ {m}", flush=True)
def etapa(m): print(f"▶ {m}", flush=True)


def pip(*pkgs):
    r = subprocess.run([str(PY), "-m", "pip", "install", "--disable-pip-version-check", "-q", *pkgs], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        (AQUI / ".instalacao_erro.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    return r.returncode == 0


def rodar_py(codigo, rotulo):
    r = subprocess.run([str(PY), "-c", codigo], cwd=AQUI, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        (AQUI / ".instalacao_erro.txt").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
        erro(f"{rotulo} (detalhes em .instalacao_erro.txt)")
        return False
    return True


def main():
    args = sys.argv[1:]
    print("▶ Remix — instalação", flush=True)
    v = sys.version_info
    ok(f"{SO} {platform.release()} · {platform.machine()} · Python {v.major}.{v.minor}")
    if v < (3, 9) or v >= (3, 15):
        erro("Precisa do Python 3.10 a 3.14 (o melhor é o 3.12): https://www.python.org/downloads/")
        return 1
    if WIN and sysconfig.get_platform() != "win-amd64":
        erro("Precisa do Python de 64 bits comum (x64), mesmo em computador com processador ARM. O setup.ps1 instala o certo.")
        return 1
    if MAC:
        subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(AQUI)], capture_output=True)

    etapa("Ambiente Python da skill (.venv) — 3 a 10 minutos na primeira vez")
    if "--refazer" in args and VENV.exists():
        shutil.rmtree(VENV)
    if VENV.exists() and (not PY.exists() or subprocess.run([str(PY), "-m", "pip", "--version"], capture_output=True).returncode != 0):
        shutil.rmtree(VENV, ignore_errors=True)
    if not PY.exists():
        r = subprocess.run([sys.executable, "-m", "venv", str(VENV)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            shutil.rmtree(VENV, ignore_errors=True)
            erro("não consegui criar o ambiente Python: " + (r.stdout + r.stderr).strip()[-300:])
            if not MAC and not WIN:
                erro("no Ubuntu e no Debian falta um pedaço: sudo apt install python3-venv")
            return 1
    pip("--upgrade", "pip")
    if not pip("numpy<2.3" if v < (3, 14) else "numpy", "scipy", "soundfile", "librosa", "pillow", "imageio-ffmpeg"):
        erro("falhou ao instalar os pacotes (detalhes em .instalacao_erro.txt). Confira a internet e rode de novo.")
        return 1
    ok("pacotes (inclui o ffmpeg)")
    if "--leve" not in args:
        etapa("Separador de voz, bateria e baixo (Demucs, ~1 GB com o modelo)")
        if pip("demucs") and rodar_py("from demucs.pretrained import get_model; get_model('htdemucs')", "o modelo do separador não baixou"):
            ok("Demucs pronto")
        else:
            aviso("o separador não instalou: segue sem ele (o remix usa a música inteira em vez da voz sozinha)")

    etapa("Teste final")
    teste = (
        "import sys, os, tempfile, numpy as np; sys.path.insert(0, 'scripts')\n"
        "import som, estilos, analisar, remixar\n"
        "d = tempfile.mkdtemp(); f = os.path.join(d, 't.wav'); x = np.zeros((som.SR * 2, 2)); som.poe(x, som.bumbo(), .1); som.grava(f, x)\n"
        "p, g = som.comprimido(f, os.path.join(d, 't.mp3')); assert p <= -.9, p\n"
        "p, g = som.comprimido(f, os.path.join(d, 't.m4a')); assert p <= -.9, p\n"
        "print('ok')\n"
    )
    if not rodar_py(teste, "o teste final falhou"):
        return 1
    ok("tudo funcionando")
    print("\n✔ Remix instalado. Mande a música, o vídeo ou o áudio que quer remixar e diga o estilo.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
