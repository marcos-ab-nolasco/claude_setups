"""Acha quem fala e decide o enquadramento: recorte no formato pedido, zoom preso nos olhos, câmera firme."""
import re
import subprocess
import tempfile

import numpy as np

from comum import FFMPEG, SKILL

LARG = 640


def _det(w, h):
    import cv2
    m = np.frombuffer((SKILL / "modelos/rosto.onnx").read_bytes(), np.uint8)
    return cv2.FaceDetectorYN.create("onnx", m, np.zeros(0, np.uint8), (w, h), 0.7, 0.3, 50)


def _amostra(arq, inf, filtro, antes, ve):
    """Passa quadros pequenos por `ve`, um de cada vez (uma hora de gravação não cabe na memória). Devolve os instantes."""
    w = LARG if inf["largura"] >= inf["altura"] else 2 * round(LARG * inf["largura"] / inf["altura"] / 2)
    h = 2 * round(w * inf["altura"] / inf["largura"] / 2)
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen([FFMPEG, "-hide_banner", "-nostdin", *antes, "-i", str(arq), "-map", f"0:{inf['faixa']}", "-an", "-sn", "-vf", f"{filtro}scale={w}:{h}:flags=area,showinfo",
                              "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=log)
        n = 0
        while True:
            b = p.stdout.read(w * h * 3)
            if len(b) < w * h * 3:
                break
            ve(n, np.frombuffer(b, np.uint8).reshape(h, w, 3))
            n += 1
        p.wait()
        log.seek(0)
        ts = [float(x) for x in re.findall(rb"pts_time:\s*(-?[\d.]+)", log.read())]
    return ts[:n]


def procura(arq, inf, dur):
    """[{t, cx, cy, olhos, larg}] em fração do quadro, do rosto principal, e um resumo da imagem."""
    achados, tons, d = [], [], {}

    def ve(n, f):
        h, w = f.shape[:2]
        if "d" not in d:
            d["d"] = _det(w, h)
        r = d["d"].detect(f)[1]
        achados.append([] if r is None else [{"cx": (x[0] + x[2] / 2) / w, "cy": (x[1] + x[3] / 2) / h, "olhos": (x[5] + x[7]) / 2 / h, "larg": x[2] / w, "alt": x[3] / h}
                                             for x in r if x[2] > w * 0.025])
        if n % 5 == 0:
            g = f[::6, ::6].reshape(-1, 3).astype(np.float32)
            y = g @ np.array([0.114, 0.587, 0.299], np.float32)
            tons.append((np.percentile(y, 2), np.percentile(y, 50), np.percentile(y, 98), (g.max(1) - g.min(1)).mean()))

    ts = _amostra(arq, inf, "", ("-skip_frame", "nokey"), ve)           # só os quadros-chave: rápido até em 4K
    if not ts or max(np.diff([0, *ts, dur])) > 2.6:
        achados, tons = [], []
        ts = _amostra(arq, inf, "fps=1," if dur > 600 else "fps=2,", (), ve)
    if not ts:
        return [], {}
    todos = list(zip(ts, achados))
    varios = np.mean([len([y for y in fs if y["larg"] > 0.5 * max(z["larg"] for z in fs)]) > 1 for _, fs in todos if fs] or [0])
    sai, ant = [], None
    for t, fs in todos:
        if not fs:
            continue
        m = max(fs, key=lambda y: y["larg"] * (1 if ant is None else 1 / (1 + 4 * abs(y["cx"] - ant["cx"]))))
        ant = m
        sai.append({"t": round(float(t), 3), **{k: round(float(v), 4) for k, v in m.items()}})
    baixo, meio, alto, sat = np.median(np.array(tons), axis=0)
    return sai, {"com_rosto": round(len(sai) / len(ts), 2), "varios": round(float(varios), 2), "parece_log": bool(baixo > 38 and alto < 205 and sat < 32),
                 "escuro": bool(meio < 38 and not inf["hdr"])}


def no_tempo(rs, t, campo):
    return float(np.interp(t, [r["t"] for r in rs], [r[campo] for r in rs]))


def enquadra(segs, fontes, W, H):
    """Escreve em cada trecho o caminho do recorte: pontos (tempo 0..1, x, y, largura, altura) em pixels da gravação."""
    ant = None
    for s in segs:
        v, rs = fontes[s["f"]]["video"], fontes[s["f"]]["rosto"]
        w, h = v["largura"], v["altura"]
        bw, bh = (h * W / H, h) if w / h > W / H else (w, w * H / W)
        dur = s["n"] / s["fps"]
        perto = [r for r in rs if s["ini"] - 2.1 <= r["t"] <= s["ini"] + dur + 2.1]
        if perto:
            k = 2 if dur < 2.5 else max(2, int(dur / 1.2) + 1)
            us = np.linspace(0, 1, k)
            xs = np.array([no_tempo(perto, s["ini"] + u * dur, "cx") * w for u in us])
            ys = np.array([no_tempo(perto, s["ini"] + u * dur, "olhos") * h for u in us])
            folga = 0.11 * bw
            if np.ptp(xs) < folga * 2:      # a pessoa ficou no lugar: câmera no tripé
                xs[:] = (xs.max() + xs.min()) / 2
            else:
                xs = np.convolve(np.pad(xs, 1, "edge"), [0.25, 0.5, 0.25], "valid")
            ys[:] = np.median(ys)
            if ant and ant["f"] == s["f"] and np.ptp(xs) == 0 and abs(ant["x"] - xs[0]) < 0.045 * bw:
                xs[:] = ant["x"]
            if ant and ant["f"] == s["f"] and abs(ant["y"] - ys[0]) < 0.03 * bh:
                ys[:] = ant["y"]
            ant = {"f": s["f"], "x": float(xs[-1]), "y": float(ys[0])}
        else:
            us = np.array([0.0, 1.0])
            xs, ys = np.array([w / 2] * 2), np.array([h * 0.4] * 2)
        if len(us) == 2 and s["z1"] != s["z0"]:
            us = np.linspace(0, 1, 9)
            xs, ys = np.interp(us, [0, 1], xs), np.interp(us, [0, 1], ys)
        pts = []
        for u, x, y in zip(us, xs, ys):
            e = u * u * (3 - 2 * u)
            z = s["z0"] * (s["z1"] / s["z0"]) ** e
            cw, ch = bw / z, bh / z
            topo = float(np.clip(y - 0.38 * bh, 0, h - bh))                     # onde ficam os olhos sem zoom
            rel = float(np.clip((y - topo) / bh, 0.2, 0.6)) * (1 - min(1, (z - 1) * 1.5)) + 0.38 * min(1, (z - 1) * 1.5)
            alvo_x = x if bw < w * 0.98 or z > 1.001 else w / 2
            pts.append((float(u), float(np.clip(alvo_x - cw / 2, 0, w - cw)), float(np.clip(y - rel * ch, 0, h - ch)), cw, ch))
        s["quadro"] = pts


def rosto_na_saida(segs, fontes):
    """Faixa vertical ocupada pelo rosto no vídeo pronto: (topo, queixo) em fração, no pior caso comum."""
    t, q = [], []
    for s in segs:
        rs = [r for r in fontes[s["f"]]["rosto"] if s["ini"] - 0.6 <= r["t"] <= s["ini"] + s["n"] / s["fps"] + 0.6]
        h = fontes[s["f"]]["video"]["altura"]
        for r in rs:
            _, _, y, _, ch = s["quadro"][len(s["quadro"]) // 2]
            t.append(((r["cy"] - r["alt"] / 2) * h - y) / ch)
            q.append(((r["cy"] + r["alt"] / 2) * h - y) / ch)
    return (float(np.percentile(t, 15)), float(np.percentile(q, 85))) if q else None


def _pose(x):
    """Para onde a cabeça aponta: giro de lado, inclinação e posição, tudo medido em distância entre os olhos."""
    e = max(1e-3, float(np.hypot(x[6] - x[4], x[7] - x[5])))
    mx, my = (x[4] + x[6]) / 2, (x[5] + x[7]) / 2
    return np.array([(x[8] - mx) / e, (x[9] - my) / e, mx / max(x[2], 1), my / max(x[3], 1)])


def vira(fonte, ini, fim, fala0, fala1, lado):
    """Segundos de sobra que podem ficar num corte antes de a cabeça virar (lado +1: depois da fala; -1: antes dela).
    Negativo: a cabeça virou ainda na última sílaba."""
    v = fonte["video"]
    a, z = (max(fala0, fala1 - 1.0), fim) if lado > 0 else (ini, min(fala1, fala0 + 1.0))
    fps, passa, t0 = 15, [], max(0.0, a)
    d = {}

    def ve(n, f):
        if "d" not in d:
            d["d"] = _det(f.shape[1], f.shape[0])
        r = d["d"].detect(f)[1]
        passa.append(None if r is None or not len(r) else max(r, key=lambda x: x[2]))

    _amostra(fonte["arquivo"], v, f"fps={fps}:start_time=0,", ("-ss", f"{t0:.3f}", "-t", f"{z - t0:.3f}"), ve)
    ps = [None if x is None else _pose(x) for x in passa]
    ts = [t0 + i / fps for i in range(len(ps))]
    firme = [p for p, t in zip(ps, ts) if p is not None and (t < fala1 - 0.25 if lado > 0 else t > fala0 + 0.25)]
    sobra = fim - fala1 if lado > 0 else fala0 - ini
    if len(firme) < 4:
        return sobra
    ref = np.median(firme, axis=0)
    solto = np.maximum(np.median(np.abs(np.array(firme) - ref), axis=0) * 4, [0.07, 0.12, 0.16, 0.1])
    ordem = list(zip(ts, ps)) if lado > 0 else list(zip(ts, ps))[::-1]
    for t, p in ordem:
        if (lado > 0 and t < fala1 - 0.2) or (lado < 0 and t > fala0 + 0.1):
            continue
        if p is None or np.any(np.abs(p - ref) > solto):
            return float(np.clip((t - fala1 if lado > 0 else fala0 - t) - 1.5 / fps, -0.14 if lado > 0 else 0.035, sobra))
    return sobra


def apara(cru, pj, guarda):
    """Encurta a sobra dos cortes em que a pessoa já está olhando para outro lado. `guarda` evita medir de novo."""
    from concurrent.futures import ThreadPoolExecutor
    ws, n = pj["palavras"], 0
    tarefas = []
    for s in cru:
        f = pj["fontes"][s["f"]]
        if len(f["rosto"]) < 2:
            continue
        p, u = ws[s["ps"][0]], ws[s["ps"][-1]]
        for lado, sobra in ((1, s["fim"] - u["fim"]), (-1, p["ini"] - s["ini"])):
            if sobra > 0.06 and u["fim"] - p["ini"] > 0.7:
                ch = f"{s['f']}|{lado}|{s['ini']:.3f}|{s['fim']:.3f}"
                tarefas.append((ch, s, lado, sobra, (f, s["ini"], s["fim"], p["ini"], u["fim"], lado)))
    falta = [t for t in tarefas if t[0] not in guarda]
    with ThreadPoolExecutor(3) as ex:
        for t, r in zip(falta, ex.map(lambda t: vira(*t[4]), falta)):
            guarda[t[0]] = round(r, 3)
    for ch, s, lado, sobra, _ in tarefas:
        r = guarda[ch]
        if r < sobra - 0.02:
            n += 1
            if lado > 0:
                s["fim"] = s["fim"] - (sobra - max(r, 0.035))
                s["segura"] = max(0.0, 0.035 - r)       # o som segue até o fim da palavra; a imagem para antes da virada
            else:
                s["ini"] = s["ini"] + (sobra - r)
    return n
