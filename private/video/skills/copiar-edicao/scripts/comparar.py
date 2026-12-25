#!/usr/bin/env python3
"""Compara o vídeo editado com a referência: mede o resultado e mostra lado a lado o que ficou diferente.

Uso:
  python comparar.py REF_analise/ RESULTADO.mp4 [--rapido]

Gera RESULTADO_analise/ (mesma análise) + RESULTADO_comparacao.jpg (gancho da ref × gancho do resultado)
e imprime uma tabela com os números que importam e um veredito por linha.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import fonte_padrao  # noqa: E402

AQUI = Path(__file__).resolve().parent


def pega(d, *ks):
    for k in ks:
        if d is None:
            return None
        d = d.get(k) if isinstance(d, dict) else None
    return d


def metricas(D):
    v = D["video"]
    pl = D["cortes"]["planos"]
    import numpy as np
    durs = [p["duracao"] for p in pl] or [0]
    lg = pega(D, "textos_resumo", "legenda") or {}
    cam = pega(D, "cor", "camera") or D.get("cor", {})
    au = D.get("audio") or {}
    fs = D.get("fala_stats") or {}
    return {
        "cortes por minuto": (len(D["cortes"]["cortes"]) / max(v["duracao"], 1) * 60, 0.25, "rel"),
        "plano mediano (s)": (float(np.median(durs)), 0.3, "rel"),
        "planos nos 3 primeiros s": (pega(D, "gancho", "planos_3s"), 1, "abs"),
        "palavras/min da fala": (fs.get("ppm"), 0.12, "rel"),
        "pausas > 0,3 s por 100 palavras": (((fs.get("pausas_maiores_que_0.3s") or 0) / max(fs.get("palavras") or 1, 1) * 100) if fs.get("tem_fala") else None, 3, "abs"),
        "legenda: palavras por vez": (lg.get("palavras_por_vez_mediana"), 0.6, "abs"),
        "legenda: posição y (0=topo)": (lg.get("centro_y"), 0.06, "abs"),
        "legenda: maiúsculas": (lg.get("maiusculas"), 0.3, "abs"),
        "legenda: cobre o vídeo": (lg.get("cobertura"), 0.2, "abs"),
        "cor: preto L2": (cam.get("preto_L2"), 4, "abs"),
        "cor: meio L50": (cam.get("meio_L50"), 8, "abs"),
        "cor: branco L98": (cam.get("branco_L98"), 6, "abs"),
        "cor: croma": (cam.get("croma"), 3, "abs"),
        "cor: temperatura b": (cam.get("temperatura_b"), 3, "abs"),
        "vinheta": (pega(D, "cor", "vinheta"), 0.12, "abs"),
        "loudness LUFS": (au.get("lufs"), 1.5, "abs"),
        "música abaixo da voz (dB)": (au.get("fundo_abaixo_da_voz_db"), 4, "abs"),
        "cortes na batida": (au.get("cortes_na_batida"), 0.2, "abs"),
        "efeitos por corte": (au.get("efeitos_por_corte"), 0.25, "abs"),
    }


def folha(ref_dir, res_dir, saida):
    a, b = Path(ref_dir) / "gancho.jpg", Path(res_dir) / "gancho.jpg"
    if not (a.exists() and b.exists()):
        return
    A, B = Image.open(a), Image.open(b)
    w = max(A.size[0], B.size[0])
    B = B.resize((w, int(B.size[1] * w / B.size[0])))
    A = A.resize((w, int(A.size[1] * w / A.size[0])))
    im = Image.new("RGB", (w, A.size[1] + B.size[1] + 70), "white")
    d = ImageDraw.Draw(im)
    f = fonte_padrao(22)
    d.text((8, 6), "REFERÊNCIA — 3 primeiros segundos", fill="black", font=f)
    im.paste(A, (0, 34))
    d.text((8, 40 + A.size[1]), "RESULTADO", fill="black", font=f)
    im.paste(B, (0, 70 + A.size[1]))
    im.save(saida, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref_analise")
    ap.add_argument("resultado")
    ap.add_argument("--rapido", action="store_true", help="sem separar voz/música (mais rápido)")
    a = ap.parse_args()
    res = Path(a.resultado).resolve()
    res_dir = res.with_name(res.stem + "_analise")
    cmd = [sys.executable, str(AQUI / "analisar.py"), str(res), "--saida", str(res_dir)]
    if a.rapido:
        cmd.append("--sem-separar")
    subprocess.run(cmd, check=True)
    R = json.loads((Path(a.ref_analise) / "analise.json").read_text(encoding="utf-8"))
    S = json.loads((res_dir / "analise.json").read_text(encoding="utf-8"))
    mr, ms = metricas(R), metricas(S)
    linhas = ["| medida | referência | resultado | |", "|---|---|---|---|"]
    fora = 0
    for k, (vr, tol, modo) in mr.items():
        vs = ms[k][0]
        if vr is None or vs is None:
            linhas.append(f"| {k} | {vr if vr is not None else '—'} | {vs if vs is not None else '—'} | |")
            continue
        dif = abs(vs - vr) / max(abs(vr), 1e-6) if modo == "rel" else abs(vs - vr)
        ok = dif <= tol
        fora += not ok
        linhas.append(f"| {k} | {vr:.2f} | {vs:.2f} | {'ok' if ok else ('⬆ acima' if vs > vr else '⬇ abaixo')} |")
    txt = "\n".join(linhas) + f"\n\n{fora} medida(s) fora da faixa.\n"
    (res_dir / "COMPARACAO.md").write_text(encoding="utf-8", data=txt)
    folha(a.ref_analise, res_dir, res.with_name(res.stem + "_comparacao.jpg"))
    print(txt)
    print(f"✔ {res_dir / 'COMPARACAO.md'}\n✔ {res.with_name(res.stem + '_comparacao.jpg')}")


if __name__ == "__main__":
    main()
# ref 4a44b6c31c
