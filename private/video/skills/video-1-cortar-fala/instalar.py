#!/usr/bin/env python3
"""Instalador da skill Corte Automático — Mac, Windows e Linux.

Normalmente quem chama é o setup.sh (Mac/Linux) ou o setup.ps1 (Windows).
Direto: python instalar.py [--refazer]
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
    print("▶ Corte Automático — instalação", flush=True)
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
    base = ["numpy<2.3" if v < (3, 14) else "numpy", "pillow", "scipy", "opencv-python-headless", "onnxruntime", "imageio-ffmpeg"]
    cpu = os.environ.get("CORTE_MOTOR") == "cpu"  # para testar no Mac o mesmo motor do Windows e do Linux
    if not pip(*base, "mlx-whisper" if MAC and ARM and not cpu else "faster-whisper"):
        erro("falhou ao instalar os pacotes (detalhes em .instalacao_erro.txt). Confira a internet e rode de novo.")
        return 1
    ok("pacotes (inclui ffmpeg e Whisper)")

    etapa("Modelo que entende a fala (baixa ~1,6 GB na primeira vez; se a video-2-copiar-edicao já estiver instalada, usa o mesmo)")
    if not rodar_py("import sys; sys.path.insert(0, 'scripts'); import fala, numpy as np; fala.transcreve(np.zeros(16000, np.float32), 'pt')", "o modelo não ficou pronto"):
        return 1
    ok("pronto: " + ("placa da Apple" if MAC and ARM and not cpu else "processador, ou placa NVIDIA se houver"))

    etapa("Teste final")
    if not rodar_py("import runpy, sys; sys.argv = ['corte.py', 'checar']; runpy.run_path('scripts/corte.py', run_name='__main__')", "o teste final falhou"):
        return 1
    ok("tudo funcionando")
    print("\n✔ Corte Automático instalado.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
