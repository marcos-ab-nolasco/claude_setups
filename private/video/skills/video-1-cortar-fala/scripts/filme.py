"""Desenha o vídeo: lê cada trecho da gravação, recorta, aproxima, escreve a legenda e grava em H.264."""
import queue
import subprocess
import threading

import numpy as np

from comum import FFMPEG, MAC, Erro, fps_texto


def lut_hdr(tipo, pasta):
    """Tabela própria de HDR (iPhone, câmeras) para a cor normal das redes: pele natural, branco sem estourar."""
    p = pasta / f"_hdr_{tipo}.cube"
    if p.exists():
        return p
    n = 33
    e = np.linspace(0, 1, n)
    if tipo == "hlg":
        a, b, c = 0.17883277, 0.28466892, 0.55991073
        lin = np.where(e <= 0.5, e ** 2 / 3, (np.exp((e - c) / a) + b) / 12)
    else:
        m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
        q = e ** (1 / m2)
        lin = (np.maximum(q - c1, 0) / (c2 - c3 * q)) ** (1 / m1) * 10000
    B, G, R = np.meshgrid(lin, lin, lin, indexing="ij")
    x = np.stack([R, G, B], -1).reshape(-1, 3)
    y = x @ [0.2627, 0.6780, 0.0593]
    if tipo == "hlg":
        x = x * (np.maximum(y, 1e-9) ** 0.2)[:, None] * 1000     # tela de referência de 1000 nits
    x = x / 203 * 0.7                                            # branco de papel perto de 0,85: sobra lugar para céu e testa
    x = np.maximum(x @ np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]]).T, 0)
    m = np.maximum(x.max(1), 1e-9)
    k, teto = 0.5, (1000 if tipo == "hlg" else 2000) / 203 * 0.7
    u = np.clip((m - k) / (teto - k), 0, 1)
    s = (teto - k) / (1 - k)
    dobra = np.where(m > k, k + (1 - k) * (u * s / (1 + u * s)) * (1 + s) / s, m)
    x = x * (dobra / m)[:, None]
    cinza = x @ np.array([0.2126, 0.7152, 0.0722])
    q = np.clip((m - 1) / 4, 0, 0.6)[:, None]
    x = np.clip(x * (1 - q) + cinza[:, None] * q, 0, 1) ** (1 / 2.2)
    p.write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in x) + "\n")
    return p


def caminho(p):
    """Caminho dentro de um filtro do ffmpeg, também com C:, espaço, acento e aspas."""
    s = str(p).replace("\\", "/").replace(":", "\\:").replace("'", "'\\\\\\''")
    return f"'{s}'"


def da_gravacao(s, i):
    """Qual quadro da gravação vai no quadro i do trecho. Só muda no fim, quando a cabeça vira junto com a última
    sílaba: os últimos 0,6 s andam um pouco mais devagar e param antes da virada."""
    h = round(s.get("segura", 0) * s["fps"])
    j = min(s["n"], max(4 * h, round(0.6 * s["fps"])))
    if not h or s["n"] < 3 * h or i < s["n"] - j:
        return i
    return s["n"] - j + round((i - s["n"] + j) * (j - 1 - h) / (j - 1))


class Leitor:
    """Abre um trecho já recortado e no tamanho certo, e vai lendo à frente."""

    def __init__(self, fonte, s, W, H, pasta, cor, de=0, n=None, acel=MAC):
        v = fonte["video"]
        xs, ys = [p[1] for p in s["quadro"]], [p[2] for p in s["quadro"]]
        x0, y0 = int(min(xs)), int(min(ys))
        x1, y1 = min(v["largura"], int(np.ceil(max(p[1] + p[3] for p in s["quadro"])))), min(v["altura"], int(np.ceil(max(p[2] + p[4] for p in s["quadro"]))))
        x0, y0 = x0 // 2 * 2, y0 // 2 * 2
        cw, ch = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
        k = min(1.0, W / min(p[3] for p in s["quadro"]))      # nunca amplia aqui: isso fica para a conta final
        self.w, self.h = max(2, 2 * round(cw * k / 2)), max(2, 2 * round(ch * k / 2))
        self.x0, self.y0, self.kx, self.ky = x0, y0, self.w / cw, self.h / ch
        self.mapa = [da_gravacao(s, i) for i in (range(de, s["n"]) if n is None else range(de, de + n))]
        de = self.mapa[0]
        self.n = self.mapa[-1] - de + 1
        matriz = "bt2020" if v["bt2020"] or v["hdr"] else "bt709" if v["altura"] >= 700 or v["largura"] >= 1200 else "auto"
        f = [f"fps={fps_texto(s['fps'])}:start_time=0", f"crop={cw}:{ch}:{x0}:{y0}:exact=1",
             f"scale={self.w}:{self.h}:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix={matriz}:out_range=pc"]
        if v["hdr"]:
            f += ["format=rgb48le", f"lut3d=file={caminho(lut_hdr(v['hdr'], pasta))}:interp=tetrahedral"]
        if cor.get("lut"):
            f += ["format=rgb48le", f"lut3d=file={caminho(cor['lut'])}:interp=tetrahedral"]
        if cor.get("exposicao") or cor.get("contraste") or cor.get("saturacao"):
            f += [f"eq=brightness={float(cor.get('exposicao', 0)) * 0.1:.3f}:contrast={float(cor.get('contraste', 1)):.3f}:saturation={float(cor.get('saturacao', 1)):.3f}"]
        t = s["ini"] + de / s["fps"]
        self.cmd = [FFMPEG, "-v", "error", "-nostdin", *(["-hwaccel", "videotoolbox"] if acel else []), "-ss", f"{max(0, t):.4f}", "-i", fonte["arquivo"], "-map", f"0:{v['faixa']}", "-an", "-sn",
                    "-vf", ",".join(f), "-frames:v", str(self.n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p, self.fila = None, queue.Queue(8)

    def abre(self):
        if not self.p:
            self.p = subprocess.Popen(self.cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
            threading.Thread(target=self._le, daemon=True).start()
            self.err = []
            threading.Thread(target=lambda: self.err.append(self.p.stderr.read()), daemon=True).start()
        return self

    def _le(self):
        tam = self.w * self.h * 3
        while True:
            b, v = bytearray(tam), 0
            m = memoryview(b)
            while v < tam:
                c = self.p.stdout.readinto(m[v:])
                if not c:
                    self.fila.put(None)
                    return
                v += c
            self.fila.put(np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3))

    def quadros(self):
        ult, lidos = None, 0
        self.abre()
        for i in range(self.n):
            q = self.fila.get() if i == 0 or not getattr(self, "acabou", False) else None
            if q is None:
                self.acabou = True
                if ult is None:
                    self.p.wait()
                    raise Erro("não consegui ler a imagem da gravação: " + b"".join(self.err).decode("utf-8", "replace")[-400:])
            else:
                ult = q
            while lidos < len(self.mapa) and self.mapa[lidos] - self.mapa[0] == i:
                lidos += 1
                yield ult                                      # a gravação acabou antes: segura o último quadro
        self.fecha()

    def fecha(self):
        if self.p:
            self.p.kill()
            while self.p.poll() is None:                       # solta a leitura que estiver esperando lugar na fila
                try:
                    self.fila.get(timeout=0.05)
                except queue.Empty:
                    pass


def compoe(q, L, s, i, W, H):
    import cv2
    pts = s["quadro"]
    u = i / max(1, s["n"] - 1)
    U = [p[0] for p in pts]
    x, y, w, h = (np.interp(u, U, [p[k] for p in pts]) for k in (1, 2, 3, 4))
    x, y, w, h = (x - L.x0) * L.kx, (y - L.y0) * L.ky, w * L.kx, h * L.ky
    if abs(x) < 0.02 and abs(y) < 0.02 and L.w == W and L.h == H and abs(w - W) < 0.6:
        return q.copy()
    sx, sy = w / W, h / H
    M = np.float32([[sx, 0, x + 0.5 * sx - 0.5], [0, sy, y + 0.5 * sy - 0.5]])
    return cv2.warpAffine(q, M, (W, H), flags=(cv2.INTER_CUBIC if sx < 0.97 else cv2.INTER_LINEAR) | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def renderiza(pl, fontes, pintor, blocos, saida, pasta, cor, rapido=False, conta=lambda f: None):
    """Grava só a imagem. O som entra depois, sem recomprimir."""
    W, H, fps = pl["W"], pl["H"], pl["fps"]
    teto = round(W * H * (fps if fps < 40 else 40) / 4400)      # 1080p: uns 14 Mb/s; acima disso a rede social recomprime igual
    cod = ["-c:v", "libx264", "-preset", "ultrafast" if rapido else "fast", "-crf", "26" if rapido else "18", "-maxrate", f"{teto}k", "-bufsize", f"{2 * teto}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-g", str(round(fps * 2))]
    out = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps_texto(fps), "-i", "-",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int", *cod,
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(saida)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    ls = [Leitor(fontes[s["f"]], s, W, H, pasta, cor) for s in pl["segs"]]
    fila, erro = queue.Queue(6), []

    def escreve():
        while True:
            q = fila.get()
            if q is None:
                return
            if not erro:
                try:
                    out.stdin.write(q)
                except OSError as e:
                    erro.append(e)

    th = threading.Thread(target=escreve, daemon=True)
    th.start()
    b = 0
    try:
        for k, (s, L) in enumerate(zip(pl["segs"], ls)):
            for x in ls[k:k + 3]:
                x.abre()
            for i, q in enumerate(L.quadros()):
                f = compoe(q, L, s, i, W, H)
                t = (s["q0"] + i) / fps
                while b < len(blocos) and blocos[b]["fim"] <= t:
                    b += 1
                if pintor and b < len(blocos) and blocos[b]["ini"] <= t:
                    pintor.pinta(f, blocos[b], t)
                fila.put(f.tobytes())
                if erro:
                    raise Erro("a gravação do vídeo parou: " + out.stderr.read().decode("utf-8", "replace")[-400:])
            conta((s["q0"] + s["n"]) / pl["n"])
    finally:
        fila.put(None)
        th.join()
        for L in ls:
            if L.p:
                L.fecha()
        out.stdin.close()
        e = out.stderr.read().decode("utf-8", "replace")
    if out.wait():
        raise Erro("a gravação do vídeo parou: " + e[-400:])


def um_quadro(pl, fontes, pintor, blocos, n, pasta, cor):
    s = next(s for s in pl["segs"] if s["q0"] <= n < s["q0"] + s["n"])
    i = n - s["q0"]
    L = Leitor(fontes[s["f"]], s, pl["W"], pl["H"], pasta, cor, de=i, n=1)
    f = compoe(next(L.quadros()), L, s, i, pl["W"], pl["H"])
    L.fecha()
    t = n / pl["fps"]
    for b in blocos:
        if pintor and b["ini"] <= t < b["fim"]:
            pintor.pinta(f, b, t)
    return f
