#!/usr/bin/env python3
"""Mede o estilo de edição de um vídeo de referência.

Uso:
  python analisar.py REF.mp4 [--saida pasta] [--rapido] [--sem-audio] [--sem-separar]

Gera na pasta de saída (padrão: <ref>_analise/):
  analise.json      todos os números (cortes, câmera, cor, texto, fala, música, efeitos)
  RESUMO.md         ficha técnica legível — comece por aqui
  folha_planos.jpg  um quadro de cada plano, com tempo, duração e movimento
  gancho.jpg        os 3 primeiros segundos, 5 quadros por segundo
  textos.jpg        recortes de cada legenda/título (pra identificar fonte, cor, contorno)
  linha_tempo.png   cortes × batidas × fala × textos × efeitos × volume
  transcricao.txt   fala com tempo
"""
import argparse
import os
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import FFMPEG, fonte_padrao, info, ler_quadros, rodar, tc  # noqa: E402
import ocr as leitor_ocr  # noqa: E402


# ----------------------------------------------------------------------------- cortes e câmera
def _hist(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()


def _movimento(g0, g1):
    """Escala, rotação e translação entre dois quadros cinza (fluxo óptico + RANSAC)."""
    flow = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 13, 3, 5, 1.1, 0)
    h, w = g0.shape
    ys, xs = np.mgrid[h * 0.06:h * 0.94:14j, w * 0.06:w * 0.94:10j]
    xs, ys = xs.ravel().astype(np.float32), ys.ravel().astype(np.float32)
    f = flow[ys.astype(int), xs.astype(int)]
    src = np.stack([xs, ys], 1)
    dst = src + f
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=1.0)
    if M is None:
        return 1.0, 0.0, 0.0, 0.0
    s = math.hypot(M[0, 0], M[1, 0])
    rot = math.degrees(math.atan2(M[1, 0], M[0, 0]))
    # translação do centro, normalizada pela largura
    cx, cy = w / 2, h / 2
    tx = (M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx) / w
    ty = (M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy) / w
    return s, rot, tx, ty


def _mesma_cena(a, b):
    """Compara o último quadro de um plano com o primeiro do seguinte: é o mesmo enquadramento
    com zoom (jump cut / punch-in)? Retorna escala ou None."""
    orb = cv2.ORB_create(600)
    k1, d1 = orb.detectAndCompute(a, None)
    k2, d2 = orb.detectAndCompute(b, None)
    if d1 is None or d2 is None or len(k1) < 30 or len(k2) < 30:
        return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 25:
        return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m])
    p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or inl is None or inl.sum() < 22 or inl.mean() < 0.35:
        return None
    return float(math.hypot(M[0, 0], M[1, 0]))


def analisar_cortes(ref, inf):
    fps = min(inf["fps"], 30.0)
    hists, lumas, scores, movs = [], [], [], []
    prev_g = prev_small = None
    for i, q in ler_quadros(ref, 192, fps=fps):
        g = cv2.cvtColor(q, cv2.COLOR_RGB2GRAY)
        small = cv2.resize(g, (96, int(96 * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_AREA)
        hh = _hist(q)
        lumas.append(float(g.mean()))
        if hists:
            dh = cv2.compareHist(hists[-1], hh, cv2.HISTCMP_BHATTACHARYYA)
            dp = float(np.abs(g.astype(np.int16) - prev_g.astype(np.int16)).mean()) / 255.0
            scores.append(0.6 * dh + 0.4 * min(1.0, dp * 4))
            movs.append(_movimento(prev_small, small))
        else:
            scores.append(0.0)
            movs.append((1.0, 0.0, 0.0, 0.0))
        hists.append(hh)
        prev_g, prev_small = g, small
    n = len(scores)
    sc = np.array(scores)
    lum = np.array(lumas)
    med = float(np.median(sc[1:])) if n > 1 else 0
    mad = float(np.median(np.abs(sc[1:] - med))) if n > 1 else 0
    limiar = max(0.26, med + 6 * mad)
    cortes, flashes = [], []
    for i in range(1, n):
        viz = sc[max(1, i - 3):min(n, i + 4)]
        if sc[i] < limiar or sc[i] < viz.max():
            continue
        if cortes and i - cortes[-1] < 3:
            continue
        # flash: clarão que volta (não é troca de plano necessariamente)
        base = np.median(lum[max(0, i - 5):i]) if i > 0 else lum[i]
        if lum[i] - base > 55 and lum[i] > 170:
            flashes.append(round(i / fps, 3))
        cortes.append(i)
    # planos
    lim = [0] + cortes + [n]
    planos = []
    for k in range(len(lim) - 1):
        a, b = lim[k], lim[k + 1]
        ms = movs[a + 1:b] if b - a > 1 else []
        logs = [math.log(m[0]) for m in ms if 0.8 < m[0] < 1.25]
        zoom = math.exp(sum(logs)) - 1 if logs else 0.0
        txs = np.array([m[2] for m in ms]) if ms else np.zeros(1)
        tys = np.array([m[3] for m in ms]) if ms else np.zeros(1)
        dur = (b - a) / fps
        pan_x, pan_y = float(txs.sum()), float(tys.sum())
        tremor = 0.0
        if len(txs) > 6:
            k5 = np.ones(5) / 5
            tremor = float(np.std(txs - np.convolve(txs, k5, "same")) + np.std(tys - np.convolve(tys, k5, "same")))
        rot = float(sum(m[1] for m in ms)) if ms else 0.0
        rotulo = []
        zps = zoom / dur if dur > 0 else 0
        if abs(zoom) >= 0.025:
            rotulo.append(f"zoom {'in' if zoom > 0 else 'out'} {abs(zoom) * 100:.0f}%")
        if abs(pan_x) > 0.12:
            rotulo.append(f"pan {'←' if pan_x > 0 else '→'}")
        if abs(pan_y) > 0.12:
            rotulo.append(f"tilt {'↑' if pan_y > 0 else '↓'}")
        if tremor > 0.004:
            rotulo.append("câmera na mão")
        if not rotulo:
            rotulo.append("parado")
        planos.append({"inicio": round(a / fps, 3), "fim": round(b / fps, 3), "duracao": round(dur, 3),
                       "zoom_total": round(zoom, 4), "zoom_por_s": round(zps, 4),
                       "pan_x": round(pan_x, 3), "pan_y": round(pan_y, 3), "tremor": round(tremor, 4),
                       "rotacao_graus": round(rot, 2), "luma_media": round(float(lum[a:b].mean()), 1),
                       "movimento": ", ".join(rotulo)})
    return {"fps_analise": fps, "limiar": round(limiar, 3), "cortes_quadros": cortes,
            "cortes": [round(c / fps, 3) for c in cortes], "flashes": flashes, "planos": planos,
            "lumas": lum.tolist()}


def jump_cuts(ref, cortes_t, inf):
    """Pra cada corte, verifica se os dois lados são o mesmo enquadramento (jump cut) e o zoom."""
    res = []
    if not cortes_t:
        return res
    fps = inf["fps"]
    for t in cortes_t:
        try:
            a = _quadro_cinza(ref, max(0, t - 1.5 / fps), 320)
            b = _quadro_cinza(ref, t + 1.0 / fps, 320)
        except Exception:
            continue
        if a is None or b is None:
            continue
        s = _mesma_cena(a, b)
        if s is not None:
            res.append({"t": t, "escala": round(s, 3)})
    return res


def _quadro_cinza(ref, t, w):
    for _, q in ler_quadros(ref, w, inicio=t, duracao=0.2, cinza=True):
        return q
    return None


def _quadro(ref, t, w):
    for _, q in ler_quadros(ref, w, inicio=max(0, t), duracao=0.25):
        return q
    return None


# ----------------------------------------------------------------------------- cor
def analisar_cor(ref, inf):
    pix_amostra, por_quadro = [], []
    barras, camera_q, partes_cam = [], [], []
    for i, q in ler_quadros(ref, 360, fps=2):
        lab = cv2.cvtColor(q, cv2.COLOR_RGB2LAB).astype(np.float32)
        L = lab[..., 0] * 100 / 255
        a = lab[..., 1] - 128
        b = lab[..., 2] - 128
        h, w = L.shape
        # barras pretas (letterbox / pillarbox)
        linhas = q.max(axis=(1, 2))
        topo = int(np.argmax(linhas > 24)) if (linhas > 24).any() else 0
        baixo = int(np.argmax(linhas[::-1] > 24)) if (linhas > 24).any() else 0
        barras.append((topo / h, baixo / h))
        hsv = cv2.cvtColor(q, cv2.COLOR_RGB2HSV)
        cs = int(min(h, w) * 0.14)
        cantos = np.concatenate([L[:cs, :cs].ravel(), L[:cs, -cs:].ravel(), L[-cs:, :cs].ravel(), L[-cs:, -cs:].ravel()])
        centro = L[h // 3:2 * h // 3, w // 3:2 * w // 3]
        g = cv2.cvtColor(q, cv2.COLOR_RGB2GRAY).astype(np.float32)
        hp = g - cv2.GaussianBlur(g, (0, 0), 1.2)
        grad = cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 2), cv2.CV_32F, 1, 1)
        plano = np.abs(grad) < np.percentile(np.abs(grad), 40)
        grao = float(hp[plano].std()) if plano.any() else 0.0
        sombras = L < 25
        luzes = L > 75
        por_quadro.append({
            "L2": float(np.percentile(L, 2)), "L50": float(np.percentile(L, 50)), "L98": float(np.percentile(L, 98)),
            "sat": float(hsv[..., 1].mean() / 255), "croma": float(np.sqrt(a ** 2 + b ** 2).mean()),
            "a": float(a.mean()), "b": float(b.mean()),
            "vinheta": float(cantos.mean() / max(centro.mean(), 1)),
            "grao": grao,
            "sombra_ab": [float(a[sombras].mean()), float(b[sombras].mean())] if sombras.sum() > 200 else None,
            "luz_ab": [float(a[luzes].mean()), float(b[luzes].mean())] if luzes.sum() > 200 else None,
        })
        sub = lab.reshape(-1, 3)[::97]
        pix_amostra.append(sub)
        # blocos "de câmera": têm textura/ruído de sensor e várias cores; gráfico é chapado
        bs = 24
        hb, wb = h // bs, w // bs
        hpa = np.abs(hp[:hb * bs, :wb * bs]).reshape(hb, bs, wb, bs).mean(axis=(1, 3))
        qz = (q[:hb * bs, :wb * bs] // 32).astype(np.int32)
        cod = (qz[..., 0] * 64 + qz[..., 1] * 8 + qz[..., 2]).reshape(hb, bs, wb, bs).transpose(0, 2, 1, 3).reshape(hb, wb, -1)
        dom = np.array([[np.bincount(cod[i, j], minlength=512).max() / cod.shape[2] for j in range(wb)] for i in range(hb)])
        cam = (hpa > 1.1) & (dom < 0.8)
        if cam.mean() >= 0.25:
            m = np.repeat(np.repeat(cam, bs, 0), bs, 1)
            Lc, ac, bc = L[:hb * bs, :wb * bs][m], a[:hb * bs, :wb * bs][m], b[:hb * bs, :wb * bs][m]
            camera_q.append({"L2": float(np.percentile(Lc, 2)), "L50": float(np.percentile(Lc, 50)),
                             "L98": float(np.percentile(Lc, 98)), "a": float(ac.mean()), "b": float(bc.mean()),
                             "croma": float(np.sqrt(ac ** 2 + bc ** 2).mean()),
                             "sombra_ab": [float(ac[Lc < 25].mean()), float(bc[Lc < 25].mean())] if (Lc < 25).sum() > 200 else None,
                             "luz_ab": [float(ac[Lc > 75].mean()), float(bc[Lc > 75].mean())] if (Lc > 75).sum() > 200 else None})
        partes_cam.append(float(cam.mean()))
    if not por_quadro:
        return {}

    def med(k):
        return round(float(np.median([p[k] for p in por_quadro])), 2)

    def med_par(k):
        v = [p[k] for p in por_quadro if p[k] is not None]
        return [round(float(np.median([x[0] for x in v])), 2), round(float(np.median([x[1] for x in v])), 2)] if v else None

    paleta = []
    try:
        from sklearn.cluster import KMeans
        px = np.concatenate(pix_amostra)
        if len(px) > 20000:
            px = px[np.random.default_rng(0).choice(len(px), 20000, replace=False)]
        km = KMeans(n_clusters=6, n_init=3, random_state=0).fit(px)
        cont = Counter(km.labels_)
        for c, n in cont.most_common():
            lab = np.uint8([[km.cluster_centers_[c].clip(0, 255)]])
            rgb = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)[0, 0]
            paleta.append({"hex": "#%02x%02x%02x" % tuple(int(x) for x in rgb), "parte": round(n / len(px), 3)})
    except Exception:
        pass
    topo = float(np.median([b[0] for b in barras]))
    baixo = float(np.median([b[1] for b in barras]))
    res = {
        "preto_L2": med("L2"), "meio_L50": med("L50"), "branco_L98": med("L98"),
        "contraste": round(med("L98") - med("L2"), 1),
        "saturacao": med("sat"), "croma": med("croma"),
        "temperatura_b": med("b"), "tinta_a": med("a"),
        "vinheta": med("vinheta"), "grao": med("grao"),
        "sombras_ab": med_par("sombra_ab"), "luzes_ab": med_par("luz_ab"),
        "barras": {"topo": round(topo, 3), "baixo": round(baixo, 3)},
        "paleta": paleta,
        "variacao_L50": round(float(np.std([p["L50"] for p in por_quadro])), 1),
        "parte_camera": round(float(np.mean(partes_cam)), 2) if partes_cam else None,
    }
    # cor só dos planos de câmera (o que o casador de cor usa); gráfico/motion fica de fora
    if len(camera_q) >= 3:
        mc = lambda k: round(float(np.median([p[k] for p in camera_q])), 2)  # noqa: E731

        def mp(k):
            v = [p[k] for p in camera_q if p[k] is not None]
            return [round(float(np.median([x[0] for x in v])), 2), round(float(np.median([x[1] for x in v])), 2)] if v else None
        res["camera"] = {"preto_L2": mc("L2"), "meio_L50": mc("L50"), "branco_L98": mc("L98"), "croma": mc("croma"),
                         "temperatura_b": mc("b"), "tinta_a": mc("a"), "sombras_ab": mp("sombra_ab"), "luzes_ab": mp("luz_ab"),
                         "quadros": len(camera_q)}
    return res


# ----------------------------------------------------------------------------- texto na tela (OCR)
def _norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


def analisar_textos(ref, inf, tmp, fps_ocr=8):
    if leitor_ocr.motor() is None:
        return {"erro": "leitor de texto não instalado (rode o instalador da skill)"}
    pasta = tmp / "ocr"
    pasta.mkdir(exist_ok=True)
    w = min(inf["largura"], 1080 if inf["altura"] > inf["largura"] else 1280)
    if leitor_ocr.motor() == "rapid":  # mais lento: quadros menores e 6 por segundo
        w = min(w, 720)
        fps_ocr = 6
    rodar([FFMPEG, "-v", "error", "-i", str(ref), "-vf", f"fps={fps_ocr},scale={w}:-2", "-q:v", "3",
           str(pasta / "q%05d.jpg")])
    quadros = {}
    for d in leitor_ocr.ler_pasta(pasta) or []:
        i = int(re.findall(r"\d+", d["arquivo"])[0]) - 1
        quadros[i] = [x for x in d["itens"] if x["conf"] >= 0.3 and re.search(r"\w", x["texto"])]
    n = max(quadros) + 1 if quadros else 0
    # eventos: mesmo texto, mesma posição, quadros seguidos
    abertos, eventos = [], []
    for i in range(n):
        itens = quadros.get(i, [])
        vistos = set()
        for it in itens:
            x, y, bw, bh = it["caixa"]
            chave = " ".join(_norm(it["texto"]))
            if not chave:
                continue
            achou = None
            for e in abertos:
                if e["chave"] == chave and abs(e["cy"] - (y + bh / 2)) < 0.04 and abs(e["cx"] - (x + bw / 2)) < 0.08 \
                        and i - e["ult"] <= 2:
                    achou = e
                    break
            if achou:
                achou["ult"] = i
                achou["caixas"].append(it["caixa"])
                vistos.add(id(achou))
            else:
                e = {"chave": chave, "texto": it["texto"], "ini": i, "ult": i, "cx": x + bw / 2, "cy": y + bh / 2,
                     "caixas": [it["caixa"]], "palavras": it["palavras"], "conf": it["conf"], "quadro": i}
                abertos.append(e)
                vistos.add(id(e))
        for e in list(abertos):
            if id(e) not in vistos and i - e["ult"] > 2:
                eventos.append(e)
                abertos.remove(e)
    eventos += abertos
    dur = inf["duracao"]
    evs = []
    for e in eventos:
        cx = np.median(np.array(e["caixas"]), axis=0)
        evs.append({"texto": e["texto"], "ini": round(e["ini"] / fps_ocr, 3), "fim": round((e["ult"] + 1) / fps_ocr, 3),
                    "caixa": [round(float(v), 4) for v in cx], "palavras": e["palavras"], "quadro": e["quadro"],
                    "n_palavras": len(_norm(e["texto"]))})
    evs.sort(key=lambda e: e["ini"])
    for e in evs:
        e["fixo"] = ((e["fim"] - e["ini"]) > max(0.6 * dur, 6) and dur > 8) or bool(re.match(r"^\W{0,2}@\w", e["texto"].strip()))
    return {"fps_ocr": fps_ocr, "eventos": evs, "pasta_quadros": str(pasta), "largura_quadros": w}


def ler_imagem(arq):
    """O cv2.imread não abre caminho com acento no Windows: lê os bytes e decodifica."""
    return cv2.cvtColor(cv2.imdecode(np.fromfile(str(arq), np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def cor_do_texto(pasta, ev, w_quadro):
    """Cor do texto, do contorno e do fundo de um evento, olhando os pixels da caixa."""
    arq = Path(pasta) / f"q{ev['quadro'] + 1:05d}.jpg"
    if not arq.exists():
        return None
    img = ler_imagem(arq)
    H, W = img.shape[:2]
    x, y, bw, bh = ev["caixa"]
    pad = bh * 0.35
    x0, y0 = int(max(0, (x - pad * 0.3) * W)), int(max(0, (y - pad) * H))
    x1, y1 = int(min(W, (x + bw + pad * 0.3) * W)), int(min(H, (y + bh + pad) * H))
    crop = img[y0:y1, x0:x1]
    if crop.size < 300:
        return None
    lab = cv2.cvtColor(crop, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    anel = np.concatenate([crop[:3].reshape(-1, 3), crop[-3:].reshape(-1, 3), crop[:, :3].reshape(-1, 3), crop[:, -3:].reshape(-1, 3)])
    fundo = np.median(anel, axis=0)
    fundo_unif = float(np.std(anel.astype(np.float32), axis=0).mean())
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab_lbl, cent = cv2.kmeans(lab, 3, None, crit, 2, cv2.KMEANS_PP_CENTERS)
    partes = np.bincount(lab_lbl.ravel(), minlength=3) / len(lab_lbl)
    cent_rgb = cv2.cvtColor(np.uint8(cent.reshape(1, 3, 3).clip(0, 255)), cv2.COLOR_LAB2RGB)[0].astype(int)
    dist = [float(np.linalg.norm(c - fundo)) for c in cent_rgb]
    ordem = sorted(range(3), key=lambda k: -dist[k])
    texto_k = next((k for k in ordem if partes[k] >= 0.06), ordem[0])
    texto_rgb = cent_rgb[texto_k]
    outros = [k for k in range(3) if k != texto_k]
    contorno = None
    for k in outros:
        c = cent_rgb[k]
        if partes[k] >= 0.05 and np.linalg.norm(c - fundo) > 60 and np.linalg.norm(c - texto_rgb) > 120:
            contorno = c
    hexa = lambda c: "#%02x%02x%02x" % tuple(int(v) for v in c)  # noqa: E731
    return {"texto": hexa(texto_rgb), "fundo": hexa(fundo), "fundo_uniforme": fundo_unif < 14,
            "contorno_ou_sombra": hexa(contorno) if contorno is not None else None}


def cor_palavras(pasta, ev):
    """Cor de cada palavra (pra achar a palavra destacada)."""
    arq = Path(pasta) / f"q{ev['quadro'] + 1:05d}.jpg"
    if not arq.exists() or len(ev["palavras"]) < 2:
        return []
    img = ler_imagem(arq)
    H, W = img.shape[:2]
    res = []
    for p in ev["palavras"]:
        x, y, bw, bh = p["caixa"]
        c = img[int(y * H):int((y + bh) * H), int(x * W):int((x + bw) * W)]
        if c.size < 30:
            continue
        hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV).reshape(-1, 3)
        # pixels "de tinta": os mais saturados/claros da caixa
        tinta = c.reshape(-1, 3)[hsv[:, 2] > np.percentile(hsv[:, 2], 70)]
        if len(tinta) == 0:
            continue
        m = np.median(tinta, axis=0)
        res.append({"palavra": p["texto"], "cor": "#%02x%02x%02x" % tuple(int(v) for v in m),
                    "sat": float(np.median(hsv[hsv[:, 2] > np.percentile(hsv[:, 2], 70)][:, 1]) / 255)})
    return res


def classificar_textos(txt, fala, inf):
    """Separa legenda (texto que repete a fala) de título/texto na tela e tira estatísticas."""
    if "eventos" not in txt:
        return {}
    palavras = fala.get("palavras", []) if fala else []
    H = 1920 if inf["altura"] >= inf["largura"] else 1080
    legendas, titulos, fixos = [], [], []
    for e in txt["eventos"]:
        if e["fixo"]:
            fixos.append(e)
            continue
        janela = [p for p in palavras if p["fim"] >= e["ini"] - 0.6 and p["inicio"] <= e["fim"] + 0.6]
        alvo = set(w for p in janela for w in _norm(p["texto"]))
        toks = _norm(e["texto"])
        casou = sum(1 for t in toks if t in alvo) / max(1, len(toks))
        e["casa_com_fala"] = round(casou, 2)
        if palavras and casou >= 0.6:
            primeira = next((p for p in janela if _norm(p["texto"]) and _norm(p["texto"])[0] in toks), None)
            e["atraso_vs_fala"] = round(e["ini"] - primeira["inicio"], 3) if primeira else None
            legendas.append(e)
        else:
            titulos.append(e)

    def stats(evs):
        if not evs:
            return None
        ys = [e["caixa"][1] + e["caixa"][3] / 2 for e in evs]
        hs = [e["caixa"][3] for e in evs]
        # altura de uma linha: a caixa de uma palavra
        hp = [p["caixa"][3] for e in evs for p in e["palavras"]] or hs
        npal = [e["n_palavras"] for e in evs]
        durs = [e["fim"] - e["ini"] for e in evs]
        maiusc = np.mean([sum(c.isupper() for c in e["texto"]) / max(1, sum(c.isalpha() for c in e["texto"])) for e in evs])
        cy = float(np.median(ys))
        pos = "topo" if cy < 0.33 else ("centro" if cy < 0.62 else "baixo")
        # acumula palavra por palavra? (texto do próximo começa com o anterior, mesmo lugar)
        acum = 0
        for a, b in zip(evs, evs[1:]):
            if abs((a["caixa"][1]) - (b["caixa"][1])) < 0.05 and " ".join(_norm(b["texto"])).startswith(" ".join(_norm(a["texto"]))) \
                    and len(_norm(b["texto"])) > len(_norm(a["texto"])):
                acum += 1
        atrasos = [e.get("atraso_vs_fala") for e in evs if e.get("atraso_vs_fala") is not None]
        return {
            "quantidade": len(evs),
            "palavras_por_vez_mediana": float(np.median(npal)), "palavras_por_vez_max": int(max(npal)),
            "duracao_mediana_s": round(float(np.median(durs)), 2),
            "posicao": pos, "centro_y": round(cy, 3), "y_min": round(float(np.percentile(ys, 10)), 3),
            "y_max": round(float(np.percentile(ys, 90)), 3),
            "centro_x": round(float(np.median([e["caixa"][0] + e["caixa"][2] / 2 for e in evs])), 3),
            "altura_linha_px_em_%d" % H: round(float(np.median(hp)) * H),
            "maiusculas": round(float(maiusc), 2),
            "acumula_palavra_por_palavra": round(acum / max(1, len(evs) - 1), 2),
            "atraso_vs_fala_s": round(float(np.median(atrasos)), 3) if atrasos else None,
            "cobertura": round(_uniao([(e["ini"], e["fim"]) for e in evs]) / max(inf["duracao"], 1), 2),
        }

    # cores (amostra)
    def cores(evs, k=14):
        if not evs:
            return None
        amostra = sorted(evs, key=lambda e: -(e["fim"] - e["ini"]))[:k]
        cs = [c for c in (cor_do_texto(txt["pasta_quadros"], e, txt["largura_quadros"]) for e in amostra) if c]
        if not cs:
            return None
        mais = lambda key: Counter(_arred(c[key]) for c in cs if c[key]).most_common(3)  # noqa: E731
        destaques = Counter()
        for e in amostra:
            pal = cor_palavras(txt["pasta_quadros"], e)
            if len(pal) >= 2:
                sats = [p["sat"] for p in pal]
                mx = max(range(len(pal)), key=lambda k: sats[k])
                if sats[mx] > 0.35 and sats[mx] - np.median(sats) > 0.25:
                    destaques[_arred(pal[mx]["cor"])] += 1
        return {"texto": mais("texto"), "contorno_ou_sombra": mais("contorno_ou_sombra"),
                "fundo_caixa": [c["fundo"] for c in cs if c["fundo_uniforme"]][:3],
                "proporcao_com_caixa": round(sum(c["fundo_uniforme"] for c in cs) / len(cs), 2),
                "palavra_destacada": destaques.most_common(3)}

    return {"legenda": stats(legendas), "legenda_cores": cores(legendas),
            "titulos": stats(titulos), "titulos_cores": cores(titulos, 10),
            "fixos": [{"texto": e["texto"], "caixa": e["caixa"]} for e in fixos],
            "n_legendas": len(legendas), "n_titulos": len(titulos),
            "_legendas": legendas, "_titulos": titulos}


def _uniao(iv):
    tot, fim = 0.0, -1e9
    for a, b in sorted(iv):
        if b <= fim:
            continue
        tot += b - max(a, fim)
        fim = b
    return tot


def _arred(hexa):
    if not hexa:
        return None
    r, g, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    q = lambda v: min(255, int(round(v / 32) * 32))  # noqa: E731
    return "#%02x%02x%02x" % (q(r), q(g), q(b))


# ----------------------------------------------------------------------------- áudio
def extrair_audio(ref, tmp, sr=22050):
    wav = tmp / f"audio_{sr}.wav"
    rodar([FFMPEG, "-v", "error", "-y", "-i", str(ref), "-vn", "-ac", "1", "-ar", str(sr), str(wav)])
    return wav


def placa_nvidia():
    """A placa NVIDIA deixa a transcrição muito mais rápida, mas só com as bibliotecas dela instaladas;
    sem elas, o programa fecha no meio. Aí vai pelo processador."""
    import ctypes
    try:
        import ctranslate2
        if not ctranslate2.get_cuda_device_count():
            return False
        for lib in ("cublas64_12.dll", "cudnn_ops64_9.dll") if os.name == "nt" else ("libcublas.so.12", "libcudnn_ops.so.9"):
            ctypes.CDLL(lib, winmode=0)
        return True
    except Exception:
        return False


def transcrever(wav, idioma=None):
    mlx_whisper = None
    if os.environ.get("CLONAR_WHISPER", "").lower() != "faster":
        try:
            import mlx_whisper
        except ImportError:
            mlx_whisper = None
    if mlx_whisper:
        import soundfile as sf
        audio, sr = sf.read(str(wav), dtype="float32")  # 16 kHz mono: passa o áudio direto (sem depender do ffmpeg)
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        r = mlx_whisper.transcribe(audio, path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
                                   word_timestamps=True, language=idioma, condition_on_previous_text=False)
        segs = r.get("segments", [])
        lingua = r.get("language")
    else:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            return {"erro": "sem Whisper instalado"}
        import soundfile as sf
        audio, _ = sf.read(str(wav), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        for onde, conta in ((("cuda", "float16"),) if placa_nvidia() else ()) + (("cpu", "int8"),):
            try:
                it, inf = WhisperModel("large-v3-turbo", device=onde, compute_type=conta).transcribe(
                    audio, word_timestamps=True, language=idioma, vad_filter=False)
                it = list(it)
                break
            except Exception:
                if onde == "cpu":
                    raise
        segs = [{"start": s.start, "end": s.end, "text": s.text,
                 "words": [{"word": w.word, "start": w.start, "end": w.end} for w in s.words]} for s in it]
        lingua = inf.language
    palavras = []
    for s in segs:
        for w in s.get("words", []):
            palavras.append({"texto": w["word"].strip(), "inicio": round(w["start"], 3), "fim": round(w["end"], 3)})
    palavras = _apertar_no_audio(palavras, wav)
    frases = [{"inicio": round(s["start"], 2), "fim": round(s["end"], 2), "texto": s["text"].strip()} for s in segs]
    return {"idioma": lingua, "palavras": palavras, "frases": frases}


def _apertar_no_audio(palavras, wav):
    """Os modelos às vezes esticam a palavra até a próxima (sobretudo o Whisper do Windows), escondendo as pausas.
    Aqui cada palavra é encolhida até onde existe som de verdade (energia a cada 10 ms)."""
    try:
        import soundfile as sf
        a, sr = sf.read(str(wav), dtype="float32")
    except Exception:
        return palavras
    if a.ndim > 1:
        a = a.mean(axis=1)
    hop = int(sr * 0.01)
    n = len(a) // hop
    if n < 10 or not palavras:
        return palavras
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    db = 20 * np.log10(np.maximum(rms, 1e-7))
    fala = np.percentile(db, 90)
    chao = np.percentile(db, 10)
    lim = max(chao + 0.35 * (fala - chao), fala - 32)  # entre o ruído de fundo e a voz
    som = db > lim
    for w in palavras:
        i0, i1 = int(w["inicio"] / 0.01), min(n - 1, int(w["fim"] / 0.01))
        if i1 - i0 < 6:
            continue
        a0, a1 = i0, i1
        while a1 > a0 + 5 and not som[a1 - 1:a1 + 1].any():
            a1 -= 1
        while a0 < a1 - 5 and not som[a0:a0 + 2].any():
            a0 += 1
        w["inicio"], w["fim"] = round(a0 * 0.01, 3), round(min(w["fim"], (a1 + 2) * 0.01), 3)
    return palavras


def stats_fala(fala, dur):
    p = fala.get("palavras", [])
    if len(p) < 3:
        return {"tem_fala": False}
    falando = p[-1]["fim"] - p[0]["inicio"]
    gaps = [b["inicio"] - a["fim"] for a, b in zip(p, p[1:])]
    gaps = [g for g in gaps if g > 0]
    return {"tem_fala": True, "palavras": len(p), "ppm": round(len(p) / max(falando, 1) * 60),
            "fala_comeca_s": p[0]["inicio"], "fala_termina_s": p[-1]["fim"],
            "pausas_maiores_que_0.3s": sum(g > 0.3 for g in gaps), "pausas_maiores_que_0.6s": sum(g > 0.6 for g in gaps),
            "maior_pausa_s": round(max(gaps), 2) if gaps else 0,
            "pausa_mediana_s": round(float(np.median(gaps)), 3) if gaps else 0,
            "cobertura_fala": round(falando / max(dur, 1), 2)}


def separar(wav, tmp):
    """Separa voz e resto (música + efeitos) com o Demucs, se instalado."""
    try:
        import demucs  # noqa: F401
    except ImportError:
        return None, None
    out = tmp / "sep"
    r = subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(out), str(wav)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return None, None
    voz = next(out.rglob("vocals.wav"), None)
    resto = next(out.rglob("no_vocals.wav"), None)
    return voz, resto


def _db(x):
    return 20 * np.log10(np.maximum(x, 1e-6))


def analisar_audio(ref, wav, voz, resto, cortes, textos_ini, fala):
    import librosa
    y, sr = librosa.load(str(wav), sr=22050, mono=True)
    hop = 512
    res = {}
    rms_mix = librosa.feature.rms(y=y, hop_length=hop)[0]
    res["volume_db"] = [round(float(v), 1) for v in _db(rms_mix)[::4]]  # ~ 10 por segundo
    res["volume_passo_s"] = round(4 * hop / sr, 4)
    base = y
    if resto is not None:
        yr, _ = librosa.load(str(resto), sr=22050, mono=True)
        yv, _ = librosa.load(str(voz), sr=22050, mono=True)
        n = min(len(yr), len(yv))
        yr, yv = yr[:n], yv[:n]
        rr = _db(librosa.feature.rms(y=yr, hop_length=hop)[0])
        rv = _db(librosa.feature.rms(y=yv, hop_length=hop)[0])
        ativo_v = rv > -40
        musica_presente = float(np.mean(rr > -42))
        res["fundo_presente"] = round(musica_presente, 2)
        if ativo_v.sum() > 20:
            res["fundo_abaixo_da_voz_db"] = round(float(np.median(rv[ativo_v]) - np.median(rr[ativo_v])), 1)
        if (~ativo_v).sum() > 20:
            res["fundo_sem_voz_db"] = round(float(np.median(rr[~ativo_v])), 1)
            res["fundo_com_voz_db"] = round(float(np.median(rr[ativo_v])), 1) if ativo_v.sum() > 20 else None
            if res.get("fundo_com_voz_db") is not None:
                res["ducking_db"] = round(res["fundo_sem_voz_db"] - res["fundo_com_voz_db"], 1)
        base = yr
    else:
        res["aviso"] = "sem separação (Demucs): batidas e efeitos medidos na mistura"
    # música: tempo e batidas
    tem_musica = resto is None or res.get("fundo_presente", 0) > 0.35
    if tem_musica:
        oenv = librosa.onset.onset_strength(y=base, sr=sr, hop_length=hop)
        tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=hop)
        bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
        tempo = float(np.atleast_1d(tempo)[0])
        res["musica"] = {"bpm": round(tempo, 1), "batidas": [round(float(b), 3) for b in bt]}
        if len(bt) > 4 and cortes:
            per = 60 / tempo if tempo > 0 else 0.5
            d = [float(np.min(np.abs(bt - c))) for c in cortes]
            tol = 0.07
            na = float(np.mean([x <= tol for x in d]))
            esperado = min(1.0, 2 * tol / per)
            res["cortes_na_batida"] = round(na, 2)
            res["cortes_na_batida_por_acaso"] = round(esperado, 2)
            # contratempo / meio tempo
            res["cortes_no_meio_tempo"] = round(float(np.mean([min(np.abs(bt + per / 2 - c)) <= tol for c in cortes])), 2)
    else:
        res["musica"] = None
    # efeitos sonoros: ataques no "resto" que caem num corte ou num texto entrando
    oenv = librosa.onset.onset_strength(y=base, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, backtrack=False, units="frames")
    if len(on):
        forca = oenv[on]
        lim = np.percentile(oenv, 97)
        fortes = [(librosa.frames_to_time(f, sr=sr, hop_length=hop), float(s)) for f, s in zip(on, forca) if s >= lim]
    else:
        fortes = []
    batidas = np.array(res["musica"]["batidas"]) if res.get("musica") else np.array([])
    sfx = []
    marcos = [("corte", c) for c in cortes] + [("texto", t) for t in textos_ini]
    for t, s in fortes:
        perto = [m for m in marcos if abs(m[1] - t) <= 0.15]
        na_batida = len(batidas) and np.min(np.abs(batidas - t)) < 0.04
        if not perto:
            continue
        tipo = _tipo_sfx(base, sr, t)
        sfx.append({"t": round(float(t), 3), "junto_de": perto[0][0], "tipo_aprox": tipo,
                    "pode_ser_batida": bool(na_batida)})
    # whooshes começam antes do corte: energia subindo nos 0,4 s antes
    res["efeitos"] = sfx
    res["efeitos_por_corte"] = round(sum(1 for s in sfx if s["junto_de"] == "corte" and not s["pode_ser_batida"]) / max(1, len(cortes)), 2)
    # loudness
    try:
        out = rodar([FFMPEG, "-nostats", "-i", str(ref), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
        LRA = re.findall(r"LRA:\s+([\d.]+) LU", out)
        pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)
        res["lufs"] = float(I[-1]) if I else None
        res["lra"] = float(LRA[-1]) if LRA else None
        res["pico_db"] = float(pk[-1]) if pk else None
    except Exception:
        pass
    return res


def _tipo_sfx(y, sr, t):
    import librosa
    a = int(max(0, (t - 0.45)) * sr)
    b = int(min(len(y), (t + 0.6) * sr))
    seg = y[a:b]
    if len(seg) < sr * 0.2:
        return "?"
    rms = librosa.feature.rms(y=seg, hop_length=256)[0]
    pico = int(np.argmax(rms))
    t_pico = pico * 256 / sr - (t - a / sr)
    acima = rms > rms.max() * 0.35
    dur = acima.sum() * 256 / sr
    cent = float(np.median(librosa.feature.spectral_centroid(y=seg, sr=sr, hop_length=256)[0][acima]))
    flat = float(np.median(librosa.feature.spectral_flatness(y=seg, hop_length=256)[0][acima]))
    subida = rms[:max(1, pico)]
    sobe_antes = len(subida) > 4 and rms[pico] > 3 * (subida[: max(1, len(subida) // 3)].mean() + 1e-6) and t_pico > -0.05
    if dur < 0.09 and cent > 2500:
        return "clique/pop"
    if cent < 900 and dur < 0.8:
        return "impacto/boom"
    if flat > 0.08 and 0.15 <= dur <= 0.9 and sobe_antes:
        return "whoosh"
    if dur > 0.9 and sobe_antes:
        return "riser/subida"
    if flat > 0.1:
        return "ruído/swoosh"
    return "tonal (ding/nota)"


# ----------------------------------------------------------------------------- imagens de conferência
def folha_planos(ref, planos, inf, saida, max_planos=72):
    if not planos:
        return
    sel = planos if len(planos) <= max_planos else [planos[int(i)] for i in np.linspace(0, len(planos) - 1, max_planos)]
    vertical = inf["altura"] > inf["largura"]
    tw = 200 if vertical else 300
    th = int(tw * inf["altura"] / inf["largura"])
    cols = 9 if vertical else 6
    rows = math.ceil(len(sel) / cols)
    faixa = 44
    folha = Image.new("RGB", (cols * tw, rows * (th + faixa)), "white")
    d = ImageDraw.Draw(folha)
    f = fonte_padrao(15)
    for k, p in enumerate(sel):
        q = _quadro(ref, (p["inicio"] + p["fim"]) / 2, tw)
        if q is None:
            continue
        im = Image.fromarray(q).resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * (th + faixa)
        folha.paste(im, (x, y))
        n = planos.index(p) + 1
        d.text((x + 6, y + th + 3), f"#{n} {tc(p['inicio'])}  {p['duracao']:.2f}s", fill="black", font=f)
        d.text((x + 6, y + th + 22), p["movimento"][:30], fill=(90, 90, 90), font=f)
    folha.save(saida, quality=85)


def folha_gancho(ref, inf, saida, segundos=3.0, fps=5):
    q = [x for _, x in ler_quadros(ref, 220, fps=fps, duracao=segundos)]
    if not q:
        return
    h, w = q[0].shape[:2]
    cols = int(fps * segundos) if inf["altura"] > inf["largura"] else 5
    cols = min(cols, 15)
    rows = math.ceil(len(q) / cols)
    folha = Image.new("RGB", (cols * w, rows * (h + 22)), "white")
    d = ImageDraw.Draw(folha)
    f = fonte_padrao(14)
    for k, a in enumerate(q):
        x, y = (k % cols) * w, (k // cols) * (h + 22)
        folha.paste(Image.fromarray(a), (x, y))
        d.text((x + 4, y + h + 3), f"{k / fps:.1f}s", fill="black", font=f)
    folha.save(saida, quality=85)


def folha_textos(txt, cls, saida, maximo=24):
    if not cls or "eventos" not in txt:
        return
    evs = []
    vistos = set()
    for grupo, rot in ((cls.get("_legendas", []), "legenda"), (cls.get("_titulos", []), "título")):
        for e in sorted(grupo, key=lambda e: -(e["fim"] - e["ini"])):
            if e["texto"] in vistos:
                continue
            vistos.add(e["texto"])
            evs.append((rot, e))
            if len([1 for r, _ in evs if r == rot]) >= maximo // 2:
                break
    if not evs:
        return
    evs.sort(key=lambda x: x[1]["ini"])
    pasta = Path(txt["pasta_quadros"])
    crops = []
    for rot, e in evs:
        arq = pasta / f"q{e['quadro'] + 1:05d}.jpg"
        if not arq.exists():
            continue
        im = Image.open(arq)
        W, H = im.size
        x, y, bw, bh = e["caixa"]
        pad = bh * 0.6
        c = im.crop((int(max(0, (x - 0.04) * W)), int(max(0, (y - pad) * H)), int(min(W, (x + bw + 0.04) * W)),
                     int(min(H, (y + bh + pad) * H))))
        c.thumbnail((540, 160))
        crops.append((rot, e, c))
    larg = 560
    alt = sum(c.size[1] + 30 for *_, c in crops) + 10
    folha = Image.new("RGB", (larg, alt), (235, 235, 235))
    d = ImageDraw.Draw(folha)
    f = fonte_padrao(14)
    y = 6
    for rot, e, c in crops:
        d.text((8, y), f"{rot} · {tc(e['ini'])}–{tc(e['fim'])} · y={e['caixa'][1] + e['caixa'][3] / 2:.2f}", fill="black", font=f)
        folha.paste(c, (10, y + 20))
        y += c.size[1] + 30
    folha.save(saida, quality=88)


def linha_tempo(dados, saida):
    dur = dados["video"]["duracao"]
    W, H = 1600, 360
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f = fonte_padrao(13)
    X = lambda t: 70 + (W - 90) * t / max(dur, 0.01)  # noqa: E731
    faixas = ["cortes", "batidas", "fala", "legenda", "títulos", "efeitos", "volume"]
    yy = {k: 20 + i * 46 for i, k in enumerate(faixas)}
    for k, y in yy.items():
        d.text((6, y + 8), k, fill="black", font=f)
        d.line([(70, y + 36), (W - 20, y + 36)], fill=(230, 230, 230))
    for s in range(0, int(dur) + 1, 5 if dur < 90 else 15):
        d.line([(X(s), 10), (X(s), H - 10)], fill=(245, 245, 245))
        d.text((X(s) + 2, H - 18), f"{s}s", fill=(120, 120, 120), font=f)
    for c in dados["cortes"]["cortes"]:
        d.line([(X(c), yy["cortes"]), (X(c), yy["cortes"] + 34)], fill="black", width=2)
    for c in dados["cortes"]["flashes"]:
        d.line([(X(c), yy["cortes"]), (X(c), yy["cortes"] + 34)], fill=(255, 190, 0), width=3)
    au = dados.get("audio") or {}
    if au.get("musica"):
        for b in au["musica"]["batidas"]:
            d.line([(X(b), yy["batidas"] + 8), (X(b), yy["batidas"] + 30)], fill=(80, 120, 255))
    for p in (dados.get("fala") or {}).get("palavras", []):
        d.rectangle([X(p["inicio"]), yy["fala"] + 8, max(X(p["inicio"]) + 1, X(p["fim"])), yy["fala"] + 30], fill=(60, 170, 90))
    cls = dados.get("textos_resumo") or {}
    for e in cls.get("_legendas", []):
        d.rectangle([X(e["ini"]), yy["legenda"] + 8, max(X(e["ini"]) + 1, X(e["fim"])), yy["legenda"] + 30], outline=(200, 60, 60))
    for e in cls.get("_titulos", []):
        d.rectangle([X(e["ini"]), yy["títulos"] + 8, max(X(e["ini"]) + 1, X(e["fim"])), yy["títulos"] + 30], outline=(150, 60, 200))
    cores = {"whoosh": (0, 150, 220), "impacto/boom": (200, 0, 0), "clique/pop": (0, 0, 0)}
    for s in au.get("efeitos", []):
        d.ellipse([X(s["t"]) - 4, yy["efeitos"] + 14, X(s["t"]) + 4, yy["efeitos"] + 22], fill=cores.get(s["tipo_aprox"], (130, 130, 130)))
    vol = au.get("volume_db", [])
    passo = au.get("volume_passo_s", 0.1)
    pts = [(X(i * passo), yy["volume"] + 36 - max(0, min(34, (v + 60) * 34 / 60))) for i, v in enumerate(vol)]
    if len(pts) > 1:
        d.line(pts, fill=(60, 60, 60))
    im.save(saida)


# ----------------------------------------------------------------------------- resumo
def resumo_md(D):
    v, c, cor = D["video"], D["cortes"], D.get("cor", {})
    pl = c["planos"]
    durs = np.array([p["duracao"] for p in pl]) if pl else np.array([0])
    L = []
    a = L.append
    a(f"# Análise de estilo: `{Path(D['arquivo']).name}`\n")
    a(f"**Formato:** {v['largura']}×{v['altura']} ({'vertical' if v['altura'] > v['largura'] else 'horizontal'}), "
      f"{v['fps']} fps, {v['duracao']:.1f} s. Barras pretas: topo {cor.get('barras', {}).get('topo', 0):.0%}, "
      f"baixo {cor.get('barras', {}).get('baixo', 0):.0%}.\n")
    a("## Ritmo de corte")
    a(f"- {len(pl)} planos · **{len(c['cortes']) / max(v['duracao'], 1) * 60:.0f} cortes/min** · plano mediano "
      f"**{np.median(durs):.2f} s** (mín {durs.min():.2f}, máx {durs.max():.2f})")
    for a0, a1 in ((0, 3), (3, 10), (10, 30), (30, 1e9)):
        n = sum(1 for p in pl if a0 <= p["inicio"] < a1)
        if a0 < v["duracao"]:
            seg = min(a1, v["duracao"]) - a0
            a(f"  - {a0:g}–{min(a1, v['duracao']):.0f} s: {n} planos ({n / max(seg, 0.1):.1f}/s)")
    if c["flashes"]:
        a(f"- Flashes (clarões): {len(c['flashes'])} em {', '.join(tc(x) for x in c['flashes'][:10])}")
    jc = D.get("jump_cuts", [])
    if jc:
        esc = [j["escala"] for j in jc]
        zi = sum(1 for e in esc if e > 1.04)
        zo = sum(1 for e in esc if e < 0.96)
        a(f"- **Jump cuts** (mesmo enquadramento dos dois lados): {len(jc)} de {len(c['cortes'])} cortes · "
          f"com zoom in: {zi}, zoom out: {zo}, sem zoom: {len(jc) - zi - zo} · escalas típicas: "
          f"{', '.join(f'{e:.2f}' for e in sorted(set(round(x, 2) for x in esc))[:8])}")
    a("\n## Câmera dentro do plano")
    mov = Counter(m.strip() for p in pl for m in p["movimento"].split(","))
    a("- " + " · ".join(f"{k}: {n}" for k, n in mov.most_common()))
    zz = [p["zoom_por_s"] for p in pl if abs(p["zoom_total"]) >= 0.025]
    if zz:
        a(f"- Velocidade típica do zoom: {np.median(np.abs(zz)) * 100:.1f}%/s")
    a("\n## Cor")
    if cor:
        a(f"- Preto (L2) {cor['preto_L2']} · meio (L50) {cor['meio_L50']} · branco (L98) {cor['branco_L98']} → "
          f"contraste {cor['contraste']} (0–100)")
        a(f"- Saturação {cor['saturacao']:.2f} · croma {cor['croma']} · temperatura b={cor['temperatura_b']} "
          f"({'quente' if cor['temperatura_b'] > 4 else 'fria' if cor['temperatura_b'] < -2 else 'neutra'}) · tinta a={cor['tinta_a']}")
        sa, la = cor.get("sombras_ab"), cor.get("luzes_ab")
        split = ""
        if sa and la and la[1] - sa[1] > 6:
            split = " → **sombra fria + luz quente (teal & orange)**"
        elif sa and sa[1] > 4:
            split = " → sombras quentes"
        elif sa and sa[1] < -4:
            split = " → sombras azuladas"
        a(f"- Sombras a/b {sa} · luzes a/b {la}{split}")
        a(f"- Vinheta (cantos/centro) {cor['vinheta']} · grão {cor['grao']} · variação de exposição entre planos {cor['variacao_L50']}")
        a("- Paleta: " + " ".join(f"{p['hex']} ({p['parte']:.0%})" for p in cor["paleta"]))
        cm = cor.get("camera")
        a(f"- Parte do quadro que é câmera (o resto é gráfico/motion): {cor.get('parte_camera')}")
        if cm:
            a(f"- **Cor só da câmera** (é o que o casador usa): preto {cm['preto_L2']} · meio {cm['meio_L50']} · branco {cm['branco_L98']} · "
              f"croma {cm['croma']} · b={cm['temperatura_b']} a={cm['tinta_a']} · sombras {cm['sombras_ab']} · luzes {cm['luzes_ab']}")
        else:
            a("- Quase sem imagem de câmera: **não use o casador de cor** desta referência; ajuste a cor à mão.")
    a("\n## Texto na tela")
    t = D.get("textos_resumo") or {}
    lg = t.get("legenda")
    if lg:
        a(f"- **Legenda** ({lg['quantidade']} trocas, cobre {lg['cobertura']:.0%} do vídeo): {lg['palavras_por_vez_mediana']:g} "
          f"palavra(s) por vez (máx {lg['palavras_por_vez_max']}), fica {lg['duracao_mediana_s']} s, posição **{lg['posicao']}** "
          f"(y={lg['centro_y']}, varia {lg['y_min']}–{lg['y_max']}), x={lg['centro_x']}")
        k = [x for x in lg if x.startswith("altura_linha")][0]
        a(f"  - altura da letra ≈ {lg[k]} px ({k.split('_')[-1]} de altura) · maiúsculas {lg['maiusculas']:.0%} · "
          f"acumula palavra por palavra {lg['acumula_palavra_por_palavra']:.0%} · atraso vs fala {lg['atraso_vs_fala_s']} s")
        lc = t.get("legenda_cores")
        if lc:
            a(f"  - cor {lc['texto']} · contorno/sombra {lc['contorno_ou_sombra']} · com caixa {lc['proporcao_com_caixa']:.0%} "
              f"{lc['fundo_caixa']} · palavra destacada {lc['palavra_destacada'] or 'nenhuma'}")
    else:
        a("- Sem legenda acompanhando a fala.")
    ti = t.get("titulos")
    if ti:
        a(f"- **Títulos/textos na tela** ({ti['quantidade']}): {ti['palavras_por_vez_mediana']:g} palavra(s), posição {ti['posicao']} "
          f"(y={ti['centro_y']}), maiúsculas {ti['maiusculas']:.0%}")
        tc_ = t.get("titulos_cores")
        if tc_:
            a(f"  - cor {tc_['texto']} · contorno/sombra {tc_['contorno_ou_sombra']} · com caixa {tc_['proporcao_com_caixa']:.0%}")
    if t.get("fixos"):
        a(f"- Fixo o tempo todo (provável marca d'água/@ — **não copiar**): {', '.join(x['texto'] for x in t['fixos'][:4])}")
    a("\n## Fala")
    fs = D.get("fala_stats") or {}
    if fs.get("tem_fala"):
        a(f"- {fs['palavras']} palavras · **{fs['ppm']} palavras/min** · começa em {fs['fala_comeca_s']} s · "
          f"pausas >0,3 s: {fs['pausas_maiores_que_0.3s']}, >0,6 s: {fs['pausas_maiores_que_0.6s']} (maior {fs['maior_pausa_s']} s, "
          f"mediana {fs['pausa_mediana_s']} s) → {'respirações cortadas' if fs['pausas_maiores_que_0.3s'] <= fs['palavras'] * 0.06 else 'mantém pausas'}")
        a(f"- Idioma: {(D.get('fala') or {}).get('idioma')}")
    else:
        a("- Sem fala (ou quase).")
    a("\n## Som")
    au = D.get("audio") or {}
    if au:
        a(f"- Loudness {au.get('lufs')} LUFS · LRA {au.get('lra')} · pico {au.get('pico_db')} dB")
        if au.get("musica"):
            a(f"- Música ~**{au['musica']['bpm']} BPM** · presente {au.get('fundo_presente', '?')} do tempo · "
              f"{au.get('fundo_abaixo_da_voz_db', '?')} dB abaixo da voz · ducking {au.get('ducking_db', '?')} dB")
            if "cortes_na_batida" in au:
                a(f"- Cortes na batida: **{au['cortes_na_batida']:.0%}** (por acaso seria ~{au['cortes_na_batida_por_acaso']:.0%}), "
                  f"no contratempo {au['cortes_no_meio_tempo']:.0%}")
        else:
            a("- Sem música de fundo.")
        tipos = Counter(s["tipo_aprox"] for s in au.get("efeitos", []) if not s["pode_ser_batida"])
        a(f"- Efeitos sonoros junto de cortes/textos: {sum(tipos.values())} ({au.get('efeitos_por_corte', 0):.0%} dos cortes) · "
          + (" · ".join(f"{k}: {n}" for k, n in tipos.most_common()) or "nenhum claro") + " (tipos aproximados — ouça)")
        if au.get("aviso"):
            a(f"- ⚠️ {au['aviso']}")
    a("\n## Estrutura")
    g = D.get("gancho", {})
    a(f"- Gancho (0–3 s): {g.get('planos_3s')} planos · texto no quadro 0: {g.get('texto_quadro0') or 'não'} · "
      f"primeira fala: “{g.get('primeira_frase', '')}”")
    if D.get("final"):
        a(f"- Final (últimos 6 s): fala “{D['final'].get('fala', '')}” · textos: {D['final'].get('textos')}")
    a("\n## Agora olhe as imagens")
    a("- `folha_planos.jpg`: que tipo de plano (rosto, b-roll, print, motion), enquadramento, cor.")
    a("- `gancho.jpg`: o que aparece no quadro 0 e como o gancho se monta.")
    a("- `textos.jpg`: fonte (serifa? condensada? peso), contorno, sombra, caixa, destaque, emoji.")
    a("- `linha_tempo.png`: o ritmo — cortes casam com batida, com fala ou com efeito?")
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("--saida")
    ap.add_argument("--sem-audio", action="store_true")
    ap.add_argument("--sem-separar", action="store_true", help="não usa o Demucs (mais rápido, menos preciso)")
    ap.add_argument("--sem-texto", action="store_true")
    ap.add_argument("--idioma", default=None)
    args = ap.parse_args()
    ref = Path(args.ref).resolve()
    saida = Path(args.saida) if args.saida else ref.with_name(ref.stem + "_analise")
    saida.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="clonar_"))
    inf = info(ref)
    print(f"▶ {ref.name}: {inf['largura']}×{inf['altura']} {inf['fps']} fps {inf['duracao']:.1f} s", flush=True)
    D = {"arquivo": str(ref), "video": inf}

    print("  · cortes e câmera…", flush=True)
    D["cortes"] = analisar_cortes(ref, inf)
    D["jump_cuts"] = jump_cuts(ref, D["cortes"]["cortes"], inf)
    print(f"    {len(D['cortes']['planos'])} planos, {len(D['jump_cuts'])} jump cuts", flush=True)
    print("  · cor…", flush=True)
    D["cor"] = analisar_cor(ref, inf)

    fala = {}
    if inf["tem_audio"] and not args.sem_audio:
        print("  · fala (Whisper)…", flush=True)
        wav16 = extrair_audio(ref, tmp, 16000)
        fala = transcrever(wav16, args.idioma)
        D["fala"] = fala
        D["fala_stats"] = stats_fala(fala, inf["duracao"])
    txt = {}
    if not args.sem_texto:
        print("  · texto na tela (OCR)…", flush=True)
        txt = analisar_textos(ref, inf, tmp)
        D["textos_resumo"] = classificar_textos(txt, fala, inf)
        D["textos"] = [{k: v for k, v in e.items() if k != "palavras"} for e in txt.get("eventos", [])]
    if inf["tem_audio"] and not args.sem_audio:
        wav = extrair_audio(ref, tmp, 22050)
        voz = resto = None
        if not args.sem_separar and inf["duracao"] <= 900:
            print("  · separando voz e música (Demucs)…", flush=True)
            voz, resto = separar(wav, tmp)
        print("  · música, efeitos, volume…", flush=True)
        ini_txt = [e["ini"] for e in txt.get("eventos", []) if not e.get("fixo")]
        D["audio"] = analisar_audio(ref, wav, voz, resto, D["cortes"]["cortes"], ini_txt, fala)
    # estrutura
    p0 = [p for p in D["cortes"]["planos"] if p["inicio"] < 3]
    t0 = [e["texto"] for e in txt.get("eventos", []) if e["ini"] <= 0.15 and not e.get("fixo")]
    frases = fala.get("frases", [])
    D["gancho"] = {"planos_3s": len(p0), "texto_quadro0": " / ".join(t0)[:120],
                   "primeira_frase": frases[0]["texto"] if frases else ""}
    fim = inf["duracao"] - 6
    D["final"] = {"fala": " ".join(f["texto"] for f in frases if f["fim"] > fim)[:300],
                  "textos": list(dict.fromkeys(e["texto"] for e in txt.get("eventos", []) if e["fim"] > fim and not e.get("fixo")))[:8]}

    print("  · folhas de conferência…", flush=True)
    folha_planos(ref, D["cortes"]["planos"], inf, saida / "folha_planos.jpg")
    folha_gancho(ref, inf, saida / "gancho.jpg")
    if txt:
        folha_textos(txt, D.get("textos_resumo"), saida / "textos.jpg")
    linha_tempo(D, saida / "linha_tempo.png")
    if frases:
        (saida / "transcricao.txt").write_text(encoding="utf-8", data="\n".join(f"[{tc(f['inicio'])}] {f['texto']}" for f in frases) + "\n")
    (saida / "RESUMO.md").write_text(encoding="utf-8", data=resumo_md(D))
    limpo = json.loads(json.dumps(D, default=lambda o: o.item() if hasattr(o, "item") else (o.tolist() if hasattr(o, "tolist") else None)))
    if limpo.get("textos_resumo"):
        for k in ("_legendas", "_titulos"):
            limpo["textos_resumo"].pop(k, None)
    limpo["cortes"].pop("lumas", None)
    (saida / "analise.json").write_text(encoding="utf-8", data=json.dumps(limpo, ensure_ascii=False, indent=1))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"✔ pronto: {saida}/RESUMO.md", flush=True)


if __name__ == "__main__":
    main()
