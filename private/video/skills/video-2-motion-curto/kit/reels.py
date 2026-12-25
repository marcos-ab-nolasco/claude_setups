#!/usr/bin/env python3
"""Reels em motion: um comando para tudo (Mac, Windows e Linux). Rode de dentro da pasta do kit.

  python3 reels.py instalar                  prepara o Python do kit e a voz de ensaio (uma vez só)
  python3 reels.py novo <nome>               cria videos/<nome>/ com um filme curto de partida
  python3 reels.py texto <nome>              o texto exato para gravar ou gerar a narração numa tomada só
  python3 reels.py narrar <nome> [voz.mp3]   acha o tempo de cada palavra (sem arquivo: voz grátis de ensaio)
  python3 reels.py fotos <nome> "0,2,5.5"    quadros nesses segundos, com a área segura desenhada
  python3 reels.py fluidez <nome>            mede quadro a quadro: aponta trecho parado e tranco
  python3 reels.py ver <nome>                abre no navegador, em tempo real e com som
  python3 reels.py som <nome>                trilha, efeitos e mixagem (o render já faz sozinho)
  python3 reels.py render <nome> [--rapido]  vídeo final com som (--rapido = para conferir: 30 quadros/s)

No Windows use `py reels.py ...`.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("O Python deste computador é antigo. Instale o 3.12 (grátis): https://www.python.org/downloads/")
os.environ["PYTHONUTF8"] = "1"  # acentos certos no Windows, aqui e nos programas que este chama
for saida in (sys.stdout, sys.stderr):
    try:
        saida.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT / "motor"))
from caminhos import FF, python_do_kit, onde_criar_venv  # noqa: E402

MAC_M = sys.platform == "darwin" and os.uname().machine == "arm64"
TRANSCRITOR = ("mlx-whisper", "mlx_whisper") if MAC_M else ("faster-whisper", "faster_whisper")


def roda(*cmd, **k):
    r = subprocess.run([str(c) for c in cmd], cwd=KIT, **k)
    if r.returncode:
        sys.exit(r.returncode)
    return r


def node(*args, **k):
    if not shutil.which("node"):
        sys.exit("Falta o Node 20 ou mais novo: https://nodejs.org (Mac: brew install node · Windows: winget install OpenJS.NodeJS.LTS)")
    roda("node", *args, **k)


def tem(py, modulo):
    return subprocess.run([py, "-c", f"import importlib.util as u, sys; sys.exit(u.find_spec('{modulo}') is None)"]).returncode == 0


def pip(py, *pacotes):
    roda(py, "-m", "pip", "install", "-q", "--disable-pip-version-check", *pacotes)


def instalar():
    print("1) Python do kit e voz de ensaio")
    pasta = onde_criar_venv()
    if not python_do_kit() or not tem(python_do_kit(), "pip"):
        pasta.parent.mkdir(parents=True, exist_ok=True)
        shutil.rmtree(pasta, ignore_errors=True)  # sobra de uma instalação que parou no meio
        r = subprocess.run([sys.executable, "-m", "venv", str(pasta)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            shutil.rmtree(pasta, ignore_errors=True)
            sys.exit("Não consegui preparar o Python do kit. No Ubuntu e no Debian falta um pedaço: sudo apt install python3-venv\nDepois rode de novo.\n" + (r.stdout + r.stderr).strip()[-400:])
    pip(python_do_kit(), "numpy", "edge-tts")
    print("   ok:", pasta)
    print("2) ffmpeg, node e navegador")
    try:
        subprocess.run([FF, "-version"], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Falta o ffmpeg. Rode de novo o instalador do pack (node instalar.mjs), que baixa um só para ele.")
    if not any((p / "node_modules" / "puppeteer-core").exists() for p in (KIT, *KIT.parents)):
        roda("npm.cmd" if os.name == "nt" else "npm", "install", "--silent", "--no-fund", "--no-audit")
    print("   ok\nTudo pronto. Teste: python3 reels.py narrar exemplo && python3 reels.py render exemplo --rapido")


def transcritor(py):
    """Só quem usa a própria voz precisa: é o que acha o tempo de cada palavra num áudio pronto."""
    if not tem(py, TRANSCRITOR[1]):
        print("Primeira vez com um áudio seu: instalando a transcrição (cerca de 2 GB, uma vez só)…", flush=True)
        pip(py, TRANSCRITOR[0])


def novo(nome):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", nome):
        sys.exit("O nome do vídeo vira nome de pasta: use só letras minúsculas sem acento, números e traço. Exemplo: cafe-velho")
    casa = KIT / "videos" / nome
    if casa.exists():
        return print(f"videos/{nome}/ já existe: continuo nele.")
    shutil.copytree(KIT / "videos" / "modelo", casa, ignore=shutil.ignore_patterns("audio", "*.mp4", "fotos.jpg"))
    print(f"criado videos/{nome}/\n  roteiro.txt  uma frase por linha\n  filme.js     o filme: troque tudo pelo seu\nDepois: python3 reels.py narrar {nome}")


def som(nome):
    """Faz audio/mix.wav. Devolve o que o render precisa; vazio se o filme não tem som nenhum."""
    casa = KIT / "videos" / nome
    node("ferramentas/tira-som.mjs", "--pagina", f"videos/{nome}/index.html")
    arquivo = casa / "audio" / "som.json"
    s = json.loads(arquivo.read_text(encoding="utf-8"))
    if not (s.get("voz") or s.get("musica") or s["efeitos"]):
        print("Este filme não tem voz, trilha nem efeito: o vídeo sai mudo.")
        return []
    if s.get("trilha"):
        node("ferramentas/musica.mjs", arquivo, casa / "audio" / "trilha.wav", stdout=subprocess.DEVNULL)
    node("ferramentas/som.mjs", arquivo, casa / "audio" / "mix.wav")
    return ["--som", f"videos/{nome}/audio/mix.wav"]


def main():
    cmd, resto = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "instalar":
        return instalar()
    if cmd not in ("novo", "texto", "narrar", "fotos", "fluidez", "ver", "render", "som") or not resto:
        return print(__doc__)
    nome, pagina = resto[0], f"videos/{resto[0]}/index.html"
    if cmd == "novo":
        return novo(nome)
    if not (KIT / pagina).is_file():
        sys.exit(f"videos/{nome}/ não existe. Crie com: python3 reels.py novo {nome}")
    if cmd in ("texto", "narrar"):
        py = python_do_kit() or sys.exit("Rode primeiro: python3 reels.py instalar")
        if cmd == "texto":
            return roda(py, KIT / "motor" / "narracao.py", nome, "--texto")
        voz = os.path.abspath(resto[1]) if len(resto) > 1 else None
        if voz and not os.path.isfile(voz):
            sys.exit(f"não achei o áudio {voz}")
        if voz:
            transcritor(py)
        return roda(py, KIT / "motor" / "narracao.py", nome, *(["--take", voz] if voz else []))
    if cmd == "fotos":
        quais = ["--t", ",".join(resto[1:])] if len(resto) > 1 else ["--n", "18"]
        node("ferramentas/fotos.mjs", f"videos/{nome}/fotos.jpg", "--pagina", pagina, *quais, "--area")
    elif cmd == "fluidez":
        node("ferramentas/fluidez.mjs", "--pagina", pagina, *resto[1:])
    elif cmd == "ver":
        node("ferramentas/ver.mjs", "--pagina", pagina)
    elif cmd == "som":
        som(nome)
    elif cmd == "render":
        mix = som(nome)
        modo = ["--fps", "30", "--crf", "24"] if "--rapido" in resto else ["--obturador", "4", "--crf", "16"]
        node("ferramentas/render.mjs", f"videos/{nome}/{nome}.mp4", "--pagina", pagina, *mix, *modo)
        node("ferramentas/confere.mjs", f"videos/{nome}/{nome}.mp4")
        print(f"videos/{nome}/{nome}.mp4")


if __name__ == "__main__":
    main()
# rev b8c109a255
