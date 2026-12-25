"""Legenda: divide a fala em blocos que se leem de uma vez e desenha com a fonte, sem depender do ffmpeg."""
from functools import lru_cache
from pathlib import Path

import numpy as np

from comum import SKILL, Erro
from erros import PEQ, simples

ESTILOS = {
    # palavras por bloco, tamanho (fração do lado menor), peso, caixa alta, linhas
    "limpa":    {"fonte": "Inter", "peso": 650, "tam": 0.054, "palavras": 5, "letras": 26, "linhas": 2, "alta": False, "realce": "nenhum"},
    "destaque": {"fonte": "Montserrat", "peso": 800, "tam": 0.066, "palavras": 4, "letras": 20, "linhas": 2, "alta": False, "realce": "cor"},
    "caixa":    {"fonte": "Inter", "peso": 750, "tam": 0.058, "palavras": 4, "letras": 20, "linhas": 1, "alta": False, "realce": "caixa"},
    "impacto":  {"fonte": "Anton", "peso": 400, "tam": 0.105, "palavras": 2, "letras": 13, "linhas": 1, "alta": True, "realce": "cor"},
}
FONTES = {"inter": "Inter-VF.ttf", "montserrat": "Montserrat-VF.ttf", "anton": "Anton-Regular.ttf"}


def rgb(c):
    c = str(c).lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        raise Erro(f"cor inválida: {c} (use algo como #1E6BFF)")


@lru_cache(maxsize=32)
def fonte(nome, peso, px):
    from PIL import ImageFont
    p = FONTES.get(str(nome).lower())
    p = SKILL / "fontes" / p if p else Path(nome).expanduser()
    if not p.is_file():
        raise Erro(f"não achei a fonte {nome}: use Inter, Montserrat, Anton ou o caminho de um .ttf/.otf")
    import io
    f = ImageFont.truetype(io.BytesIO(p.read_bytes()), px)
    try:
        ajuste = {b"Weight": peso, b"Optical size": px}
        f.set_variation_by_axes([min(e["maximum"], max(e["minimum"], ajuste.get(e["name"], e["default"]))) for e in f.get_variation_axes()])
    except OSError:
        pass
    return f


def opcoes(dec, marca):
    c = {**(dec.get("legenda") or {})}
    nome = c.get("estilo", "destaque")
    if nome == "nenhuma":
        return None
    if nome not in ESTILOS:
        raise Erro(f"estilo de legenda desconhecido: {nome} (use {', '.join(ESTILOS)} ou nenhuma)")
    o = {**ESTILOS[nome], "estilo": nome, "cor": "#FFFFFF", "cor_realce": (marca.get("cores") or {}).get("destaque") or "#FFD60A", "altura": None, "pontuacao": False, **c}
    if c.get("maiusculas") is not None:
        o["alta"] = bool(c["maiusculas"])
    o["tam"] *= float(c.get("tamanho", 1))
    return o


def divide(ps, o):
    """ps: [{t, ini, fim, frase}] já no tempo do vídeo pronto. Escolhe as quebras de menor custo dentro de cada frase."""
    r, i = [], 0
    while i < len(ps):
        j = i + 1
        while j < len(ps) and ps[j]["frase"] == ps[i]["frase"] and ps[j]["ini"] - ps[j - 1]["fim"] < 0.6 and ps[j - 1]["t"][-1] not in ".!?…":
            j += 1
        n, w = j - i, ps[i:j]
        c, de = [0] + [1e9] * n, [0] * (n + 1)
        for b in range(1, n + 1):
            for a in range(max(0, b - o["palavras"]), b):
                letras = len(" ".join(x["t"] for x in w[a:b]))
                if letras > o["letras"] and b - a > 1:
                    continue
                dur = w[b - 1]["fim"] - w[a]["ini"]
                k = 1 + (max(0, 0.6 - letras / o["letras"]) * 2) ** 2 + max(0, 0.45 - dur) * 4
                if b < n:
                    if w[b - 1]["t"][-1] in ",;:":
                        k -= 0.7
                    elif simples(w[b - 1]["t"]) in PEQ:
                        k += 1.2          # não deixa "de", "que", "um" pendurado no fim do bloco
                    if b - a == 1 and o["palavras"] > 2:
                        k += 0.8
                if any(x["t"][-1] in ",;:" for x in w[a:b - 1]):
                    k += 0.5
                if c[a] + k < c[b]:
                    c[b], de[b] = c[a] + k, a
        cortes, b = [], n
        while b:
            cortes.append((de[b], b))
            b = de[b]
        r += [w[a:b] for a, b in reversed(cortes)]
        i = j
    bl = [{"ps": g, "ini": max(0, g[0]["ini"] - 0.05), "fim": g[-1]["fim"] + 0.12} for g in r]
    if bl and bl[0]["ini"] < 0.3:
        bl[0]["ini"] = 0.0
    for a, b in zip(bl, bl[1:]):
        if b["ini"] - a["fim"] < 0.35:    # sem piscar entre um bloco e outro
            a["fim"] = b["ini"]
    return bl


class Pintor:
    def __init__(self, o, W, H, y, destacar=()):
        self.o, self.W, self.H, self.y = o, W, H, y
        self.px = round(o["tam"] * min(W, H))
        self.dest = {simples(x) for x in destacar}
        self.guarda = {}

    def texto(self, t):
        t = t if self.o["pontuacao"] else t.strip("\"“”").rstrip(".,;:…")
        return t.upper() if self.o["alta"] else t

    def blocos(self, g, px):
        f = fonte(self.o["fonte"], self.o["peso"], px)
        esp, larg = f.getlength(" ") * (2.0 if self.o["realce"] == "caixa" else 1.08), self.W * (0.86 if self.W <= self.H else 0.7)
        it = [(self.texto(p["t"]), k) for k, p in enumerate(g["ps"])]
        med = [f.getlength(t) for t, _ in it]
        tot = sum(med) + esp * (len(med) - 1)
        if tot <= larg * (0.8 if self.o["linhas"] > 1 and len(it) > 3 else 1) or self.o["linhas"] == 1 or len(it) == 1:
            ls = [list(range(len(it)))]
        else:
            c = min(range(1, len(it)), key=lambda c: abs(sum(med[:c]) - sum(med[c:]) + esp * (2 * c - len(it))) + (px * 2 if simples(it[c - 1][0]) in PEQ else 0))
            ls = [list(range(c)), list(range(c, len(it)))]
        maior = max(sum(med[k] for k in l) + esp * (len(l) - 1) for l in ls)
        if maior > larg and px > 20:
            return self.blocos(g, int(px * larg / maior) - 1)
        return f, px, esp, it, med, ls, maior

    def figura(self, g, ativa):
        ch = (id(g), ativa)
        if ch in self.guarda:
            return self.guarda[ch]
        from PIL import Image, ImageDraw, ImageFilter
        o = self.o
        f, px, esp, it, med, ls, maior = self.blocos(g, self.px)
        alt, m = round(px * 1.22), round(px * 0.6)
        w, h = round(maior) + 2 * m, alt * len(ls) + 2 * m
        tinta, caixa, fundo = Image.new("RGBA", (w, h), (0, 0, 0, 0)), Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
        d, dc, df = ImageDraw.Draw(tinta), ImageDraw.Draw(caixa), ImageDraw.Draw(fundo)
        cor, real = rgb(o["cor"]), rgb(o["cor_realce"])
        cx = None
        for li, l in enumerate(ls):
            x = (w - sum(med[k] for k in l) - esp * (len(l) - 1)) / 2
            base = m + alt * li + round(px * 0.97)
            for k in l:
                t = it[k][0]
                forte = simples(t) in self.dest
                aceso = (o["realce"] == "cor" and k == ativa and not self.dest) or forte and o["realce"] != "caixa"
                c = real if aceso else cor
                if o["realce"] == "caixa" and k == ativa:
                    cx = (x - px * 0.2, base - px * 0.93, x + med[k] + px * 0.2, base + px * 0.27)
                    c = (0, 0, 0) if np.dot(real, (0.299, 0.587, 0.114)) > 150 else (255, 255, 255)
                d.text((x, base), t, font=f, fill=(*c, 255), anchor="ls")
                df.text((x, base + px * 0.03), t, font=f, fill=255, anchor="ls", stroke_width=max(1, round(px * 0.035)))
                x += med[k] + esp
        perto = fundo.filter(ImageFilter.GaussianBlur(px * 0.05))
        longe = fundo.filter(ImageFilter.GaussianBlur(px * 0.22))
        s = np.clip(np.asarray(perto, np.float32) * 0.75 + np.asarray(longe, np.float32) * 0.6, 0, 255).astype(np.uint8)
        im = Image.merge("RGBA", (Image.new("L", (w, h), 0),) * 3 + (Image.fromarray(s),))
        if cx:
            dc.rounded_rectangle(cx, radius=px * 0.22, fill=255)
            im = Image.alpha_composite(im, Image.merge("RGBA", tuple(Image.new("L", (w, h), v) for v in real) + (caixa,)))
        im = Image.alpha_composite(im, tinta)
        self.guarda[ch] = im
        if len(self.guarda) > 40:
            self.guarda.pop(next(iter(self.guarda)))
        return im

    def pinta(self, quadro, g, t):
        """Desenha o bloco no quadro (RGB), com uma entrada curta."""
        ativa = max((k for k, p in enumerate(g["ps"]) if p["ini"] - 0.04 <= t), default=0)
        im = self.figura(g, ativa)
        u = min(1.0, (t - g["ini"] + 0.02) / 0.1) if g["ini"] > 0.1 else 1.0   # o primeiro quadro vira capa: já nasce com a legenda
        op = 0.35 + 0.65 * u
        if u < 1:
            from PIL import Image
            e = 0.93 + 0.07 * (1 - (1 - u) ** 3)
            im = im.resize((max(2, round(im.width * e)), max(2, round(im.height * e))), Image.BICUBIC)
        a = np.asarray(im, np.float32)
        h, w = a.shape[:2]
        x, y = round((self.W - w) / 2), round(self.H * self.y - h / 2)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.W, x + w), min(self.H, y + h)
        a = a[y0 - y:y1 - y, x0 - x:x1 - x]
        al = a[..., 3:] * (op / 255)
        z = quadro[y0:y1, x0:x1]
        z[:] = (z * (1 - al) + a[..., :3] * al + 0.5).astype(np.uint8)


def altura_boa(o, W, H, rosto):
    """Centro da legenda (fração da altura): abaixo do queixo e acima dos botões do aplicativo."""
    if o["altura"] is not None:
        return float(o["altura"])
    em_pe = H > W * 1.2
    meio = (o["tam"] * min(W, H) * 1.22 * o["linhas"] / 2 + 0.01 * H) / H
    lo, hi = (0.60, 0.765) if em_pe else (0.74, 0.87)
    y = 0.70 if em_pe else 0.86
    if rosto:
        y = max(y, rosto[1] + meio + 0.015)
    return float(np.clip(y, lo, hi))


def srt(bl):
    f = lambda t: f"{int(t // 3600):02}:{int(t // 60) % 60:02}:{int(t) % 60:02},{int(round(t % 1 * 1000)) % 1000:03}"
    return "".join(f"{i}\n{f(round(b['ini'], 3))} --> {f(round(b['fim'], 3))}\n{' '.join(p['t'] for p in b['ps'])}\n\n" for i, b in enumerate(bl, 1))
# ref fd83352eda
