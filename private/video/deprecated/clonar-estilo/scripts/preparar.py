#!/usr/bin/env python3
"""Prepara o material bruto: transcreve com tempo de cada palavra e acha os trechos de fala sem as pausas.

Uso:
  python preparar.py BRUTO.mp4 [BRUTO2.mp4 ...] [--pausa 0.25] [--rascunho plano.json] [--idioma pt]

Gera, ao lado de cada vídeo (ou em ./transcricoes/ se a pasta for só leitura):
  <video>.palavras.json   palavras com tempo (o montar.py usa pra legenda automática)
  <video>.trechos.txt     trechos de fala numerados, já sem as pausas — pra escolher o que entra
Com --rascunho, escreve um plano.json inicial com todos os trechos em ordem.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analisar import extrair_audio, transcrever  # noqa: E402
from comum import info, tc  # noqa: E402


def destino(video, sufixo):
    p = Path(str(video) + sufixo)
    try:
        p.touch(exist_ok=True)
        return p
    except OSError:
        d = Path.cwd() / "transcricoes"
        d.mkdir(exist_ok=True)
        return d / (Path(video).name + sufixo)


def trechos(palavras, pausa=0.25, antes=0.08, depois=0.12, dur=None):
    """Junta palavras em trechos; abre trecho novo quando a pausa passa de `pausa` s."""
    res, cur = [], None
    for w in palavras:
        if cur and w["inicio"] - cur["ult"] > pausa:
            res.append(cur)
            cur = None
        if not cur:
            cur = {"ini": w["inicio"], "ult": w["fim"], "palavras": []}
        cur["ult"] = w["fim"]
        cur["palavras"].append(w["texto"])
    if cur:
        res.append(cur)
    out = []
    for k, t in enumerate(res):
        ini = max(0.0, t["ini"] - antes)
        fim = t["ult"] + depois
        if dur:
            fim = min(fim, dur)
        if out and ini < out[-1]["fim"]:  # sem sobreposição
            meio = (out[-1]["fim"] + ini) / 2
            out[-1]["fim"], ini = meio, meio
        out.append({"n": k + 1, "ini": round(ini, 3), "fim": round(fim, 3), "texto": " ".join(t["palavras"])})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--pausa", type=float, default=0.25, help="pausa (s) que vira corte; refs rápidas: 0.15–0.25")
    ap.add_argument("--idioma", default="pt")
    ap.add_argument("--rascunho")
    ap.add_argument("--refazer", action="store_true")
    args = ap.parse_args()
    clipes = []
    for v in args.videos:
        v = Path(v).resolve()
        inf = info(v)
        pj = destino(v, ".palavras.json")
        if pj.exists() and pj.stat().st_size > 10 and not args.refazer:
            dados = json.loads(pj.read_text(encoding="utf-8"))
        else:
            print(f"▶ transcrevendo {v.name} ({inf['duracao']:.0f} s)…", flush=True)
            tmp = Path(tempfile.mkdtemp())
            dados = transcrever(extrair_audio(v, tmp, 16000), args.idioma) if inf["tem_audio"] else {"palavras": []}
            pj.write_text(encoding="utf-8", data=json.dumps(dados, ensure_ascii=False, indent=0))
        tr = trechos(dados["palavras"], args.pausa, dur=inf["duracao"])
        fala = sum(t["fim"] - t["ini"] for t in tr)
        linhas = [f"# {v.name} — {len(tr)} trechos, {fala:.1f} s de fala de {inf['duracao']:.1f} s (pausa > {args.pausa}s vira corte)"]
        for t in tr:
            linhas.append(f"{t['n']:>3}  {tc(t['ini'])}–{tc(t['fim'])}  ({t['fim'] - t['ini']:.2f}s)  {t['texto']}")
        tt = destino(v, ".trechos.txt")
        tt.write_text(encoding="utf-8", data="\n".join(linhas) + "\n")
        print("\n".join(linhas[:40]) + ("\n  …" if len(linhas) > 40 else ""))
        print(f"✔ {pj}\n✔ {tt}")
        for t in tr:
            clipes.append({"arquivo": str(v), "ini": t["ini"], "fim": t["fim"], "_texto": t["texto"]})
        W, H = inf["largura"], inf["altura"]
    if args.rascunho:
        vertical = H >= W
        plano = {"saida": {"arquivo": "final.mp4", "largura": 1080 if vertical else 1920, "altura": 1920 if vertical else 1080, "fps": 30},
                 "clipes": clipes, "legenda": {"estilo": "legenda", "anim": "pop"},
                 "estilos": {"legenda": {"fonte": "Inter", "peso": 800, "tamanho": 78, "cor": "#ffffff", "y": 0.68}},
                 "audio": {"lufs": -14}}
        Path(args.rascunho).write_text(encoding="utf-8", data=json.dumps(plano, ensure_ascii=False, indent=1))
        print(f"✔ rascunho: {args.rascunho}")


if __name__ == "__main__":
    main()
