"""Onde estão o ffmpeg, o node e a pasta de trabalho do pack, em Mac, Windows e Linux."""
import os, shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CASA = Path.home() / "luz-camera-prompt"  # pasta de trabalho do pack: marca.json, .venv e node_modules em comum
WIN = os.name == "nt"


def _acha(nome):
    if os.environ.get(nome.upper()):
        return os.environ[nome.upper()]
    exe = nome + (".exe" if WIN else "")
    for raiz in (CASA, KIT, *KIT.parents):  # o instalador do pack só baixa um quando o do computador falta ou não tem tudo
        for padrao in (f"node_modules/{nome}-static/{exe}", f"node_modules/@{nome}-installer/*/{exe}"):
            achado = next((p for p in raiz.glob(padrao) if p.is_file()), None)
            if achado:
                return str(achado)
    pastas = [Path(p) for p in ("/opt/homebrew/bin", "/usr/local/bin", "/snap/bin", "C:/ffmpeg/bin", "C:/ProgramData/chocolatey/bin")]
    for base in filter(None, (os.environ.get("LOCALAPPDATA") and Path(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet"), os.environ.get("PROGRAMFILES") and Path(os.environ["PROGRAMFILES"], "WinGet"))):
        pastas += [base / "Links", *base.glob("Packages/*FFmpeg*/*/bin")]  # o winget nem sempre põe no PATH
    return shutil.which(nome) or next((str(p / exe) for p in pastas if (p / exe).is_file()), nome)


FF, FFPROBE = _acha("ffmpeg"), _acha("ffprobe")


def python_do_kit():
    for base in (KIT / ".venv", CASA / ".venv"):
        p = base / ("Scripts/python.exe" if WIN else "bin/python")
        if p.exists():
            return str(p)
    return None


def onde_criar_venv():
    return (CASA if CASA in KIT.parents else KIT) / ".venv"
