"""Cor: mede um clipe e gera uma LUT (.cube) que leva a cor dele pra perto da referência,
mais os ajustes manuais (exposição, contraste, saturação, temperatura...)."""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from comum import ler_quadros

N = 33


def medir_clipe(arquivo, ini, fim, n=5):
    stats = []
    dur = max(0.1, fim - ini)
    for k in range(n):
        t = ini + dur * (k + 0.5) / n
        for _, q in ler_quadros(arquivo, 320, inicio=t, duracao=0.1):
            lab = cv2.cvtColor(q.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
            L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
            stats.append([np.percentile(L, 2), np.percentile(L, 50), np.percentile(L, 98), a.mean(), b.mean(),
                          np.sqrt(a ** 2 + b ** 2).mean()])
            break
    s = np.median(np.array(stats), axis=0)
    return {"L2": s[0], "L50": s[1], "L98": s[2], "a": s[3], "b": s[4], "croma": s[5]}


def _curva_L(L, src, dst):
    xs = [0, src[0], src[1], src[2], 100]
    ys = [0, dst[0], dst[1], dst[2], 100]
    # garante monotonia
    for i in range(1, len(xs)):
        xs[i] = max(xs[i], xs[i - 1] + 0.5)
        ys[i] = max(ys[i], ys[i - 1] + 0.3)
    return np.interp(L, xs, ys)


def gerar_lut(saida, origem=None, alvo=None, forca=0.7, ajustes=None):
    """origem/alvo: dicts de medir_clipe / analise.json['cor'].
    ajustes: exposicao (stops), contraste (1=igual), saturacao (1=igual), temperatura (+ = quente, em b*),
    tinta (+ = magenta, em a*), preto (0–10, levanta o preto), branco (90–100, teto)."""
    aj = ajustes or {}
    g = np.linspace(0, 1, N, dtype=np.float32)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")  # .cube: R varia mais rápido
    rgb = np.stack([r_, g_, b_], -1).reshape(-1, 1, 3)
    if aj.get("exposicao"):
        lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        lin = lin * (2 ** aj["exposicao"])
        rgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0, None), 1 / 2.4) - 0.055)
        rgb = np.clip(rgb, 0, 1).astype(np.float32)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    if origem and alvo and forca > 0:
        src = [origem["L2"], origem["L50"], origem["L98"]]
        dst_ref = [alvo["preto_L2"], alvo["meio_L50"], alvo["branco_L98"]]
        dst = [s + forca * (d - s) for s, d in zip(src, dst_ref)]
        L = _curva_L(L, src, dst)
        k = alvo["croma"] / max(origem["croma"], 1)
        k = 1 + forca * (np.clip(k, 0.55, 1.45) - 1)
        a = (a - origem["a"]) * k + origem["a"] + forca * (alvo["tinta_a"] - origem["a"])
        b = (b - origem["b"]) * k + origem["b"] + forca * (alvo["temperatura_b"] - origem["b"])
        # tom dividido: sombras e luzes puxadas pra cor das da referência
        peso_s = np.clip((40 - L) / 40, 0, 1) ** 1.5
        peso_l = np.clip((L - 60) / 40, 0, 1) ** 1.5
        if alvo.get("sombras_ab"):
            sa, sb = alvo["sombras_ab"]
            a += forca * 0.6 * peso_s * (sa - alvo["tinta_a"])
            b += forca * 0.6 * peso_s * (sb - alvo["temperatura_b"])
        if alvo.get("luzes_ab"):
            la, lb = alvo["luzes_ab"]
            a += forca * 0.6 * peso_l * (la - alvo["tinta_a"])
            b += forca * 0.6 * peso_l * (lb - alvo["temperatura_b"])
    c = aj.get("contraste", 1.0)
    if c != 1.0:
        L = np.clip(_s(L / 100, c), 0, 1) * 100
    if aj.get("preto") or aj.get("branco"):
        p0, p1 = aj.get("preto", 0), aj.get("branco", 100)
        L = p0 + L * (p1 - p0) / 100
    sat = aj.get("saturacao", 1.0)
    a, b = a * sat, b * sat
    b = b + aj.get("temperatura", 0)
    a = a + aj.get("tinta", 0)
    lab = np.stack([np.clip(L, 0, 100), a, b], -1).astype(np.float32)
    out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1).reshape(-1, 3)
    with open(saida, "w", encoding="utf-8") as f:
        f.write(f"LUT_3D_SIZE {N}\n")
        for r, gg, bb in out:
            f.write(f"{r:.5f} {gg:.5f} {bb:.5f}\n")
    return saida


def _s(x, c):
    """Curva em S (contraste > 1) que preserva preto e branco; < 1 achata em direção ao meio."""
    if c < 1:
        return 0.5 + (x - 0.5) * c
    k = 6 * (c - 1) + 1e-6
    y = 1 / (1 + np.exp(-k * (x - 0.5)))
    y0, y1 = 1 / (1 + np.exp(k * 0.5)), 1 / (1 + np.exp(-k * 0.5))
    return (y - y0) / (y1 - y0)


def lut_do_clipe(pasta_cache, arquivo, ini, fim, cor_cfg, alvo):
    """Gera (com cache) a LUT de um clipe. Retorna caminho ou None se não houver nada a fazer."""
    ajustes = {k: cor_cfg[k] for k in ("exposicao", "contraste", "saturacao", "temperatura", "tinta", "preto", "branco")
               if k in cor_cfg}
    usar_ref = alvo is not None and cor_cfg.get("forca", 0.7) > 0
    if not usar_ref and not any(v not in (0, 1, 1.0, 0.0, 100) for v in ajustes.values()):
        return None
    chave = hashlib.md5(json.dumps([str(arquivo), round(ini, 2), round(fim, 2), ajustes, cor_cfg.get("forca"),
                                    bool(usar_ref), alvo], sort_keys=True, default=str).encode()).hexdigest()[:12]
    saida = Path(pasta_cache) / f"lut_{chave}.cube"
    if saida.exists():
        return str(saida)
    origem = medir_clipe(arquivo, ini, fim) if usar_ref else None
    gerar_lut(saida, origem, alvo if usar_ref else None, cor_cfg.get("forca", 0.7), ajustes)
    return str(saida)
