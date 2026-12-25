#!/usr/bin/env python3
"""Estuda a referência QUADRO A QUADRO — onde mora o que faz uma edição parecer igual
(entradas em degraus, seta desenhando, moldura abrindo, curva do zoom, texto entrando palavra por palavra).

Uso:
  python estudar.py REF.mp4 --saida ref_analise            # automático: cada corte e cada texto que entra
  python estudar.py REF.mp4 --de 1.2 --ate 1.9 --saida x   # um trecho específico

Gera em <saida>/quadros/:
  momento_XX_<t>.jpg   todos os quadros (30/s) de ~0,2 s antes a ~0,6 s depois de cada momento, numerados
  ESTUDO.md            por momento: quadros repetidos (animação em baixo fps), curva de zoom/posição medida

Olhe TODAS as folhas antes de escrever o plano: a análise geral dá a média; aqui aparecem os detalhes.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analisar import _movimento  # noqa: E402
from comum import fonte_padrao, info, ler_quadros, tc  # noqa: E402

FPS = 30


def folha(quadros, t0, saida, titulo):
    h, w = quadros[0].shape[:2]
    cols = 10
    rows = math.ceil(len(quadros) / cols)
    im = Image.new("RGB", (cols * w, rows * (h + 20) + 30), "white")
    d = ImageDraw.Draw(im)
    d.text((6, 6), titulo, fill="black", font=fonte_padrao(18))
    f = fonte_padrao(13)
    for k, q in enumerate(quadros):
        x, y = (k % cols) * w, 30 + (k // cols) * (h + 20)
        im.paste(Image.fromarray(q), (x, y))
        d.text((x + 3, y + h + 2), f"{t0 + k / FPS:.2f}s", fill="black", font=f)
    im.save(saida, quality=85)


def degraus(cinzas):
    """Quadros que repetem o anterior enquanto a imagem está mexendo = animação em baixo fps."""
    difs = [float(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean()) for a, b in zip(cinzas, cinzas[1:])]
    if len(difs) < 4:
        return None
    mexendo = [d for d in difs if d > 1.5]
    if len(mexendo) < 3:
        return {"parado": True}
    parados = sum(1 for d in difs if d < 0.35)
    # tamanho médio das "escadas": sequências de quadros iguais
    runs, r = [], 1
    for d in difs:
        if d < 0.35:
            r += 1
        else:
            runs.append(r)
            r = 1
    runs.append(r)
    seg = np.median(runs)
    return {"quadros_repetidos": parados, "de": len(difs), "degrau_quadros": float(seg),
            "fps_efetivo": round(FPS / seg, 1) if seg > 1 else FPS}


def curva(cinzas):
    """Zoom e deslocamento acumulados quadro a quadro (só faz sentido dentro do mesmo plano)."""
    z, x, y = 1.0, 0.0, 0.0
    pts = [(1.0, 0.0, 0.0)]
    for a, b in zip(cinzas, cinzas[1:]):
        s, _, tx, ty = _movimento(a, b)
        if 0.8 < s < 1.25:
            z *= s
        x += tx
        y += ty
        pts.append((round(z, 4), round(x, 4), round(y, 4)))
    return pts


def momentos_auto(analise):
    m = []
    for c in analise["cortes"]["cortes"]:
        m.append((c, "corte"))
    for e in analise.get("textos", []):
        if not e.get("fixo"):
            m.append((e["ini"], f"texto: {e['texto'][:24]}"))
    m.sort()
    juntos = []
    for t, r in m:  # junta momentos a menos de 0,4 s
        if juntos and t - juntos[-1][0] < 0.4:
            juntos[-1][1].append(r)
        else:
            juntos.append((t, [r]))
    out = []
    for t, rs in juntos:
        cortes = [r for r in rs if r == "corte"]
        txts = list(dict.fromkeys(r for r in rs if r != "corte"))
        rot = ("corte" if cortes else "") + (" + " if cortes and txts else "")
        if txts:
            rot += ", ".join(x.replace("texto: ", "“") + "”" for x in txts[:3]) + (f" (+{len(txts) - 3} textos)" if len(txts) > 3 else "")
        out.append((t, rot))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--de", type=float)
    ap.add_argument("--ate", type=float)
    ap.add_argument("--max", type=int, default=24, help="máximo de momentos no modo automático")
    a = ap.parse_args()
    ref = Path(a.ref)
    inf = info(ref)
    pasta = Path(a.saida) / "quadros"
    pasta.mkdir(parents=True, exist_ok=True)
    if a.de is not None:
        momentos = [(a.de, "trecho pedido", (a.ate or a.de + 0.8) - a.de)]
    else:
        an = json.loads((Path(a.saida) / "analise.json").read_text(encoding="utf-8"))
        momentos = [(t, r, None) for t, r in momentos_auto(an)][:a.max]
    tw = 160 if inf["altura"] > inf["largura"] else 240
    linhas = ["# Estudo quadro a quadro\n", "Abra cada `quadros/momento_*.jpg`. Para cada momento, anote o que entra, de onde, "
              "em quantos quadros, com que curva — e reproduza isso no plano (anim, dur_entrada, fps, x/y por quadro).\n"]
    for k, (t, rot, dur) in enumerate(momentos):
        ini = max(0.0, t - 0.2)
        d = dur if dur else 0.8
        qs = [q for _, q in ler_quadros(ref, tw, fps=FPS, inicio=ini, duracao=d)]
        if not qs:
            continue
        nome = f"momento_{k + 1:02d}_{t:.2f}s.jpg"
        folha(qs, ini, pasta / nome, f"{tc(t)} — {rot}")
        cinzas = [cv2.cvtColor(q, cv2.COLOR_RGB2GRAY) for q in qs]
        dg = degraus(cinzas)
        linhas.append(f"## {k + 1}. {tc(t)} — {rot}\n- folha: `quadros/{nome}`")
        if dg and not dg.get("parado"):
            if dg["fps_efetivo"] < 20:
                linhas.append(f"- **Animação em degraus: ~{dg['fps_efetivo']} fps** (cada posição fica {dg['degrau_quadros']:.0f} quadros) → `\"fps\": {round(dg['fps_efetivo'])}` na camada")
            else:
                linhas.append(f"- movimento contínuo ({dg['quadros_repetidos']} de {dg['de']} quadros repetidos)")
        elif dg:
            linhas.append("- quase parado")
        linhas.append("")
    # curva de zoom de cada plano de rosto (para copiar a curva, não só o total)
    if a.de is None:
        linhas.append("## Curva do zoom em cada plano (escala acumulada a cada 0,1 s)\n")
        for p in an["cortes"]["planos"]:
            if p["duracao"] < 0.6 or abs(p["zoom_total"]) < 0.02:
                continue
            qs = [cv2.cvtColor(q, cv2.COLOR_RGB2GRAY) for _, q in ler_quadros(ref, 160, fps=FPS, inicio=p["inicio"], duracao=p["duracao"])]
            c = curva(qs)
            amostra = [f"{i / FPS:.1f}s:{c[i][0]:.3f}" for i in range(0, len(c), 3)]
            linhas.append(f"- plano {tc(p['inicio'])} ({p['duracao']:.2f}s): " + " ".join(amostra))
            linhas.append("  → no plano: `\"zoom\": [[t, z], ...]` com esses pontos invertidos (zoom out medido = escala caindo ⇒ comece mais perto)")
    (Path(a.saida) / "ESTUDO.md").write_text(encoding="utf-8", data="\n".join(linhas) + "\n")
    print(f"✔ {len(momentos)} momentos em {pasta}\n✔ {Path(a.saida) / 'ESTUDO.md'}")


if __name__ == "__main__":
    main()
# build 2f4764c9c6
