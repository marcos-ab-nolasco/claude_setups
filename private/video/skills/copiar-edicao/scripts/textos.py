"""Desenho de texto (legendas e títulos) com Pillow: fonte, contorno, sombra, caixa, destaque, animação."""
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from comum import SKILL

import os
PASTAS_FONTES = [SKILL / "fontes", Path.cwd() / "assets", Path.cwd() / "fontes", Path.home() / "Library/Fonts",
                 Path("/Library/Fonts"), Path("/System/Library/Fonts"), Path("/System/Library/Fonts/Supplemental"),
                 Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
                 Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Microsoft/Windows/Fonts",
                 Path("/usr/share/fonts"), Path.home() / ".local/share/fonts"]

PADRAO = {
    "fonte": "Inter", "peso": None, "tamanho": 80, "cor": "#ffffff", "contorno": None, "contorno_px": 0,
    "sombra": None, "sombra_desfoque": 10, "sombra_off": [0, 4], "caixa": None, "caixa_raio": 18,
    "caixa_pad": [26, 14], "caixa_modo": "bloco", "caixa_palavra": None, "maiusculas": False,
    "destaque_cor": None, "destaque_escala": 1.0, "espaco_letras": 0, "x": 0.5, "y": 0.7,
    "largura_max": 0.84, "entrelinha": 1.08, "alinhar": "centro", "opacidade": 1.0,
}


def _cor(c):
    """Aceita "#fff", "#ffffff", "#ffffffaa", "#fffa", [r, g, b(, a)] e nomes ("white", "black", "red"...)."""
    if c is None or c is False:
        return None
    if isinstance(c, (list, tuple)):
        return tuple(int(v) for v in c) + ((255,) if len(c) == 3 else ())
    c = str(c).strip()
    if not c.startswith("#"):
        from PIL import ImageColor
        r = ImageColor.getrgb(c)
        return tuple(r) + ((255,) if len(r) == 3 else ())
    c = c.lstrip("#")
    if len(c) in (3, 4):
        c = "".join(ch * 2 for ch in c)
    if len(c) == 6:
        c += "ff"
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))


@lru_cache(maxsize=None)
def achar_fonte(nome):
    p = Path(nome).expanduser()
    if p.suffix.lower() in (".ttf", ".otf", ".ttc") and p.exists():
        return str(p)
    alvo = re.sub(r"[^a-z0-9]", "", nome.lower())
    cand = []
    for pasta in PASTAS_FONTES:
        if not pasta.exists():
            continue
        for f in pasta.rglob("*"):
            if f.suffix.lower() not in (".ttf", ".otf", ".ttc"):
                continue
            n = re.sub(r"[^a-z0-9]", "", f.stem.lower())
            if n == alvo:
                return str(f)
            if n.startswith(alvo) or alvo in n:
                cand.append(f)
    if cand:
        # prefere "Regular"/variável e nome mais curto
        cand.sort(key=lambda f: (("regular" not in f.stem.lower() and "vf" not in f.stem.lower() and "wght" not in f.stem.lower()), len(f.stem)))
        return str(cand[0])
    raise FileNotFoundError(f"fonte '{nome}' não encontrada (procure em {SKILL / 'fontes'} ou passe o caminho do .ttf)")


@lru_cache(maxsize=256)
def carregar_fonte(nome, tamanho, peso=None):
    f = ImageFont.truetype(achar_fonte(nome), int(tamanho))
    if peso:
        try:
            eixos = f.get_variation_axes()
            vals = []
            for e in eixos:
                tag = e.get("name", b"")
                tag = tag.decode() if isinstance(tag, bytes) else str(tag)
                if "eight" in tag or tag.lower().startswith("wght") or tag == "Weight":
                    vals.append(max(e["minimum"], min(e["maximum"], peso)))
                else:
                    vals.append(e.get("default", e["minimum"]))
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    return f


def estilo(base=None, **kw):
    e = dict(PADRAO)
    if base:
        e.update(base)
    e.update(kw)  # None/false explícito desliga (ex.: "caixa": null tira a caixa herdada)
    return e


def _medir(fonte, s, esp):
    if not esp:
        return fonte.getlength(s)
    return sum(fonte.getlength(c) for c in s) + esp * max(0, len(s) - 1)


def _escrever(d, xy, s, fonte, fill, esp, stroke=0, stroke_fill=None):
    if not esp:
        d.text(xy, s, font=fonte, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        return
    x, y = xy
    for c in s:
        d.text((x, y), c, font=fonte, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += fonte.getlength(c) + esp


def desenhar_bloco(palavras, est, W, H, visiveis=None, atual=None, escalas=None):
    """Desenha um bloco de texto. `palavras` = lista de (texto, destaque:bool).
    visiveis: quantas palavras aparecem (acumula); atual: índice da palavra falada agora (karaokê).
    Retorna (imagem RGBA, (x0, y0)) já posicionada no quadro W×H."""
    tam = est["tamanho"] * H / 1920
    fonte = carregar_fonte(est["fonte"], round(tam), est.get("peso"))
    esp = est.get("espaco_letras", 0) * tam / 100
    txts = [(p.upper() if est["maiusculas"] else p) for p, _ in palavras]
    larg_esp = fonte.getlength(" ")
    maxw = est["largura_max"] * W
    linhas, linha, lw = [], [], 0
    for i, t in enumerate(txts):
        w = _medir(fonte, t, esp)
        if linha and lw + larg_esp + w > maxw:
            linhas.append((linha, lw))
            linha, lw = [], 0
        lw = lw + (larg_esp if linha else 0) + w
        linha.append((i, t, w))
    if linha:
        linhas.append((linha, lw))
    asc, desc = fonte.getmetrics()
    alt_linha = (asc + desc) * est["entrelinha"]
    sw = int(round(est.get("contorno_px", 0) * H / 1920)) if est.get("contorno") else 0
    px, py = (est["caixa_pad"][0] * H / 1920, est["caixa_pad"][1] * H / 1920) if (est.get("caixa") or est.get("caixa_palavra")) else (0, 0)
    blur = est.get("sombra_desfoque", 0) * H / 1920 if est.get("sombra") else 0
    margem = int(sw + px + blur * 2 + 12 + abs(est["sombra_off"][1]) * H / 1920)
    bw = int(max(l for _, l in linhas) + 2 * margem)
    bh = int(alt_linha * len(linhas) + 2 * margem)
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    texto_l = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(texto_l)
    caixas = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    dc = ImageDraw.Draw(caixas)
    cor = _cor(est["cor"])
    dest = _cor(est.get("destaque_cor")) or cor
    raio = est.get("caixa_raio", 0) * H / 1920
    pos_palavras = []
    for li, (linha, lw) in enumerate(linhas):
        if est["alinhar"] == "esquerda":
            x = margem
        elif est["alinhar"] == "direita":
            x = bw - margem - lw
        else:
            x = (bw - lw) / 2
        y = margem + li * alt_linha
        if est.get("caixa") and est.get("caixa_modo") == "linha":
            dc.rounded_rectangle([x - px, y - py * 0.6, x + lw + px, y + alt_linha / est["entrelinha"] + py * 0.6], raio, fill=_cor(est["caixa"]))
        for i, t, w in linha:
            pos_palavras.append((i, x, y, w))
            x += w + larg_esp
    if est.get("caixa") and est.get("caixa_modo", "bloco") == "bloco":
        x0 = min(p[1] for p in pos_palavras) - px
        x1 = max(p[1] + p[3] for p in pos_palavras) + px
        y0 = margem - py
        y1 = margem + alt_linha * (len(linhas) - 1) + (asc + desc) + py
        dc.rounded_rectangle([x0, y0, x1, y1], raio, fill=_cor(est["caixa"]))
    for i, x, y, w in pos_palavras:
        if visiveis is not None and i >= visiveis:
            continue
        destaque = palavras[i][1] or (atual is not None and i == atual and est.get("destaque_cor"))
        if est.get("caixa_palavra") and atual is not None and i == atual:
            dc.rounded_rectangle([x - px * 0.5, y - py * 0.3, x + w + px * 0.5, y + asc + desc + py * 0.3], raio, fill=_cor(est["caixa_palavra"]))
        f = cor if not destaque else dest
        _escrever(d, (x, y), txts[i], fonte, f, esp, sw, _cor(est.get("contorno")))
    if est.get("sombra"):
        a = texto_l.split()[-1]
        som = Image.new("RGBA", (bw, bh), _cor(est["sombra"])[:3] + (0,))
        alpha = a.point(lambda v: v * _cor(est["sombra"])[3] // 255)
        som.putalpha(alpha)
        if blur:
            som = som.filter(ImageFilter.GaussianBlur(blur))
        off = (int(est["sombra_off"][0] * H / 1920), int(est["sombra_off"][1] * H / 1920))
        img.alpha_composite(som, off)
    img.alpha_composite(caixas)
    img.alpha_composite(texto_l)
    x0 = est["x"] * W - bw / 2
    if est.get("ancora") == "esquerda":  # x = onde o texto começa
        x0 = est["x"] * W - margem
    y0 = est["y"] * H - bh / 2
    return img, (x0, y0)


def ease_out_back(t, s=1.7):
    t = min(max(t, 0), 1) - 1
    return t * t * ((s + 1) * t + s) + 1


def ease_out(t):
    t = min(max(t, 0), 1)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def transformar(img, escala=1.0, alfa=1.0, desfoque=0.0):
    if escala != 1.0:
        w, h = img.size
        img = img.resize((max(1, int(w * escala)), max(1, int(h * escala))), Image.LANCZOS)
    if desfoque > 0.3:
        img = img.filter(ImageFilter.GaussianBlur(desfoque))
    if alfa < 0.999:
        a = img.split()[-1].point(lambda v: int(v * alfa))
        img = img.copy()
        img.putalpha(a)
    return img


def compor(quadro, img, x0, y0):
    """Cola RGBA (Pillow) em quadro RGB numpy, in-place."""
    H, W = quadro.shape[:2]
    a = np.asarray(img)
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    if xb <= xa or yb <= ya:
        return
    sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4].astype(np.float32) / 255.0
    reg = quadro[ya:yb, xa:xb].astype(np.float32)
    quadro[ya:yb, xa:xb] = (sub[..., :3] * al + reg * (1 - al)).astype(np.uint8)


# ----------------------------------------------------------------------------- legendas
LIGACAO = set("o a os as um uma uns umas de do da dos das e é que em no na nos nas por pra pro para com sem se ao à "
               "mas ou nem como seu sua meu minha teu tua the a an to of and or in on at for with my your is".split())


def _ligacao(t):
    return re.sub(r"[^\w]", "", t.lower()) in LIGACAO


def agrupar(palavras, max_palavras=3, max_chars=18, quebra_pausa=0.35, segurar=0.5):
    """palavras: [{texto, ini, fim, destaque?}] no tempo do vídeo final → grupos [{ini, fim, palavras}]"""
    grupos, g = [], []
    for i, p in enumerate(palavras):
        if g:
            chars = sum(len(x["texto"]) + 1 for x in g) + len(p["texto"])
            pausa = p["ini"] - g[-1]["fim"]
            fim_frase = re.search(r"[.!?…]$", g[-1]["texto"]) is not None
            if len(g) >= max_palavras or chars > max_chars or pausa > quebra_pausa or fim_frase:
                grupos.append(g)
                g = []
        g.append(p)
    if g:
        grupos.append(g)
    # não deixa artigo/preposição/conjunção sozinho no fim do grupo: passa pro próximo
    for k in range(len(grupos) - 1):
        while len(grupos[k]) > 1 and _ligacao(grupos[k][-1]["texto"]) and grupos[k + 1][0]["ini"] - grupos[k][-1]["fim"] < quebra_pausa:
            grupos[k + 1].insert(0, grupos[k].pop())
    grupos = [g for g in grupos if g]
    res = []
    for k, g in enumerate(grupos):
        ini = g[0]["ini"]
        prox = grupos[k + 1][0]["ini"] if k + 1 < len(grupos) else 1e9
        fim = min(prox, g[-1]["fim"] + segurar)
        res.append({"ini": ini, "fim": fim, "palavras": g})
    return res


class Legenda:
    """Renderiza a legenda quadro a quadro com cache."""

    def __init__(self, grupos, est, anim, W, H, antecipar=0.0, limpar=None):
        self.g = grupos
        self.est = est
        self.anim = anim
        self.W, self.H = W, H
        self.ant = antecipar
        self.limpar = limpar
        self._cache = {}

    def _base(self, gi, visiveis, atual):
        k = (gi, visiveis, atual)
        if k not in self._cache:
            g = self.g[gi]
            pal = [(self._txt(p["texto"]), bool(p.get("destaque"))) for p in g["palavras"]]
            self._cache[k] = desenhar_bloco(pal, self.est, self.W, self.H, visiveis, atual)
            if len(self._cache) > 400:
                self._cache.pop(next(iter(self._cache)))
        return self._cache[k]

    def _txt(self, t):
        if self.limpar:
            t = re.sub(self.limpar, "", t)
        return t

    ocultar = ()

    def aplicar(self, quadro, t):
        if any(a <= t < b for a, b in self.ocultar):
            return
        t = t + self.ant
        for gi, g in enumerate(self.g):
            if g["ini"] <= t < g["fim"]:
                break
        else:
            return
        dt = t - g["ini"]
        ps = g["palavras"]
        atual = max([i for i, p in enumerate(ps) if p["ini"] <= t] or [0])
        a = self.anim
        if a == "acumula":
            img, (x0, y0) = self._base(gi, atual + 1, None)
            esc, alfa = 1.0, 1.0
            # a última palavra que entrou dá um pulinho
        elif a == "karaoke":
            img, (x0, y0) = self._base(gi, None, atual)
            esc, alfa = 0.9 + 0.1 * ease_out_back(dt / 0.12), 1.0
        else:
            img, (x0, y0) = self._base(gi, None, None)
            if a == "pop":
                esc, alfa = 0.72 + 0.28 * ease_out_back(dt / 0.16, 2.2), min(1, dt / 0.05)
            elif a == "sobe":
                esc, alfa = 1.0, ease_out(dt / 0.14)
                y0 += (1 - ease_out(dt / 0.18)) * 40 * self.H / 1920
            elif a == "desfoque":
                esc, alfa = 1.04 - 0.04 * ease_out(dt / 0.2), ease_out(dt / 0.15)
            else:  # frase
                esc, alfa = 1.0, 1.0
        esc = round(esc, 2)
        if esc != 1.0 or alfa < 1:
            blur = (1 - ease_out(dt / 0.2)) * 8 * self.H / 1920 if a == "desfoque" else 0
            im2 = transformar(img, esc, alfa, blur)
            x0 += (img.size[0] - im2.size[0]) / 2
            y0 += (img.size[1] - im2.size[1]) / 2
            img = im2
        compor(quadro, img, x0, y0)


class TextoTela:
    """Título/texto solto com entrada e saída."""

    def __init__(self, cam, est, W, H):
        self.c = cam
        self.W, self.H = W, H
        self.est = est
        pal = [(w, False) for w in cam["texto"].split()]
        for w in cam.get("destacar", []):
            pal = [(p, d or p.strip(".,!?").lower() == w.lower()) for p, d in pal]
        self.img, self.pos = desenhar_bloco(pal, est, W, H)
        self.pal = pal

    def aplicar(self, quadro, t):
        c = self.c
        if not (c["ini"] <= t < c["fim"]):
            return
        dt, rest = t - c["ini"], c["fim"] - t
        if c.get("fps"):
            dt = math.floor(dt * c["fps"] + 1e-6) / c["fps"]
        anim = c.get("anim", "pop")
        img, (x0, y0) = self.img, self.pos
        esc, alfa, blur, dy = 1.0, 1.0, 0.0, 0.0
        if anim == "pop":
            esc = 0.7 + 0.3 * ease_out_back(dt / 0.18, 2.0)
            alfa = min(1, dt / 0.06)
        elif anim == "fade":
            alfa = ease_in_out(dt / 0.35)
        elif anim == "sobe":
            alfa = ease_out(dt / 0.25)
            dy = (1 - ease_out(dt / 0.3)) * 60 * self.H / 1920
        elif anim == "desfoque":
            alfa = ease_out(dt / 0.3)
            blur = (1 - ease_out(dt / 0.35)) * 14 * self.H / 1920
            esc = 1.06 - 0.06 * ease_out(dt / 0.4)
        elif anim == "maquina":
            n = len(c["texto"])
            k = int(min(n, dt / c.get("seg_por_letra", 0.045)))
            if k < n:
                parcial = c["texto"][:k]
                pal = [(w, False) for w in parcial.split()] or [(" ", False)]
                img, (x0, y0) = desenhar_bloco(pal, self.est, self.W, self.H)
                x0, y0 = self.pos[0], self.pos[1] + (y0 - self.pos[1])
        elif anim == "palavra":
            n = len(self.pal)
            if c.get("tempos"):  # quando cada palavra entra (s desde o início da camada)
                k = max(0, sum(1 for x in c["tempos"] if dt >= x))
            else:
                k = int(min(n, 1 + dt / c.get("seg_por_palavra", 0.18)))
            if k == 0:
                return
            img, _ = desenhar_bloco(self.pal, self.est, self.W, self.H, visiveis=k)
        sai = c.get("saida", "fade")
        if sai and rest < 0.18:
            if sai == "fade":
                alfa *= rest / 0.18
            elif sai == "pop":
                esc *= 0.6 + 0.4 * (rest / 0.18)
                alfa *= rest / 0.18
        if esc != 1.0 or alfa < 1 or blur:
            im2 = transformar(img, round(esc, 2), alfa, blur)
            x0 += (img.size[0] - im2.size[0]) / 2
            y0 += (img.size[1] - im2.size[1]) / 2
            img = im2
        compor(quadro, img, x0, y0 + dy)


def _tracejado(img, caixa, raio, cor, px, traco):
    """Retângulo arredondado tracejado desenhado em `img` (RGBA)."""
    x0, y0, x1, y1 = caixa
    pts = []
    n_arco = 10
    cantos = [(x1 - raio, y0 + raio, -90, 0), (x1 - raio, y1 - raio, 0, 90), (x0 + raio, y1 - raio, 90, 180), (x0 + raio, y0 + raio, 180, 270)]
    pts.append((x0 + raio, y0))
    for cx, cy, a0, a1 in cantos:
        for k in range(n_arco + 1):
            a = math.radians(a0 + (a1 - a0) * k / n_arco)
            pts.append((cx + raio * math.cos(a), cy + raio * math.sin(a)))
    pts.append((x0 + raio, y0))
    d = ImageDraw.Draw(img)
    acc, on = 0.0, True
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        pos = 0.0
        while pos < L:
            passo = min(traco - acc, L - pos)
            if on:
                p0 = (ax + (bx - ax) * pos / L, ay + (by - ay) * pos / L)
                p1 = (ax + (bx - ax) * (pos + passo) / L, ay + (by - ay) * (pos + passo) / L)
                d.line([p0, p1], fill=cor, width=px)
            pos += passo
            acc += passo
            if acc >= traco - 1e-6:
                acc, on = 0.0, not on


def aberracao(img, px):
    """Franja RGB (aberração cromática): vermelho pra um lado, azul pro outro."""
    px = int(round(px))
    if px < 1:
        return img
    a = np.asarray(img).astype(np.int16)
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], -px, axis=1)
    out[..., 2] = np.roll(a[..., 2], px, axis=1)
    al = np.maximum(a[..., 3], np.maximum(np.roll(a[..., 3], -px, axis=1), np.roll(a[..., 3], px, axis=1)))
    out[..., 3] = al
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def _kf(v, t, dur):
    """número ou [[t, valor], ...] (t relativo à camada)."""
    if isinstance(v, (int, float)):
        return float(v)
    pts = sorted(v)
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease_in_out((t - t0) / max(t1 - t0, 1e-3))
    return pts[-1][1]


class ImagemTela:
    """Imagem/print na tela. Extras: "janela" (altura visível, fração da tela) + "rolar" [de, até] faz o print
    rolar dentro da janela (gravação de tela); "cobrir": true preenche a tela; x/y aceitam [[t, v], ...]."""

    def __init__(self, cam, W, H):
        self.c = cam
        self.W, self.H = W, H
        im = Image.open(cam["arquivo"]).convert("RGBA")
        if cam.get("cobrir"):
            s = max(W / im.size[0], H / im.size[1])
            im = im.resize((int(im.size[0] * s + 0.5), int(im.size[1] * s + 0.5)), Image.LANCZOS)
            x0, y0 = (im.size[0] - W) // 2, (im.size[1] - H) // 2
            im = im.crop((x0, y0, x0 + W, y0 + H))
            cam.setdefault("sombra", False)
            cam.setdefault("x", 0.5)
            cam.setdefault("y", 0.5)
        else:
            lw = cam.get("largura", 0.6) * W
            im = im.resize((int(lw), int(lw * im.size[1] / im.size[0])), Image.LANCZOS)
        self.full = im
        jw = im.size[0]
        jh = int(cam["janela"] * H) if cam.get("janela") else im.size[1]
        jh = min(jh, im.size[1])
        self.jw, self.jh = jw, jh
        r = int(cam.get("raio", 0) * H / 1920)
        self.mask = None
        if r:
            m = Image.new("L", (jw, jh), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, jw - 1, jh - 1], r, fill=255)
            self.mask = np.asarray(m)
        borda = cam.get("borda")  # {"cor": "#111", "px": 14}
        trac = cam.get("tracejado")  # {"cor": "#222", "px": 4, "folga": 22, "traco": 14, "raio": 26}
        self.pad = int(40 * H / 1920) if cam.get("sombra", True) or borda else 0
        if trac:
            self.pad = max(self.pad, int((trac.get("folga", 22) + trac.get("px", 4) + 6) * H / 1920))
        base = Image.new("RGBA", (jw + 2 * self.pad, jh + 2 * self.pad), (0, 0, 0, 0))
        if cam.get("sombra", True):
            sm = Image.new("RGBA", (jw, jh), (0, 0, 0, 110))
            if self.mask is not None:
                sm.putalpha(Image.fromarray((self.mask * (110 / 255)).astype(np.uint8)))
            base.alpha_composite(sm, (self.pad, self.pad + self.pad // 3))
            base = base.filter(ImageFilter.GaussianBlur(self.pad / 2.5))
        if borda:
            bp = int(borda.get("px", 12) * H / 1920)
            ImageDraw.Draw(base).rounded_rectangle([self.pad - bp, self.pad - bp, self.pad + jw + bp, self.pad + jh + bp],
                                                   r + bp, fill=_cor(borda.get("cor", "#111111")))
        if trac:
            f = trac.get("folga", 22) * H / 1920
            _tracejado(base, [self.pad - f, self.pad - f, self.pad + jw + f, self.pad + jh + f],
                       int(trac.get("raio", 26) * H / 1920), _cor(trac.get("cor", "#222222")),
                       max(1, int(trac.get("px", 4) * H / 1920)), trac.get("traco", 14) * H / 1920)
        self.base = base
        self._cache = {}

    def _quadro(self, desl):
        k = int(desl)
        if k in self._cache:
            return self._cache[k]
        crop = self.full.crop((0, k, self.jw, k + self.jh))
        if self.mask is not None:
            a = np.minimum(np.asarray(crop.split()[-1]), self.mask)
            crop.putalpha(Image.fromarray(a))
        img = self.base.copy()
        img.alpha_composite(crop, (self.pad, self.pad))
        ab = self.c.get("aberracao")
        if ab:
            img = aberracao(img, ab * self.H / 1920)
        if len(self._cache) > 64:
            self._cache.pop(next(iter(self._cache)))
        self._cache[k] = img
        return img

    def aplicar(self, quadro, t):
        c = self.c
        if not (c["ini"] <= t < c["fim"]):
            return
        dt, rest, dur = t - c["ini"], c["fim"] - t, c["fim"] - c["ini"]
        if c.get("fps"):  # animação "em degraus" (stop motion / baixo fps)
            dt = math.floor(dt * c["fps"] + 1e-6) / c["fps"]
        anim = c.get("anim", "pop")
        dur_e = c.get("dur_entrada", 0.3)
        esc, alfa, dy = 1.0, 1.0, 0.0
        esc_y = 1.0
        if anim == "abre_v":  # abre de uma linha fina pra cima e pra baixo
            esc_y = 0.02 + 0.98 * ease_out(dt / dur_e)
        if anim == "pop":
            esc = 0.6 + 0.4 * ease_out_back(dt / 0.22, 1.8)
            alfa = min(1, dt / 0.06)
        elif anim == "sobe":
            dy = (1 - ease_out(dt / 0.35)) * self.H * 0.6
        elif anim == "fade":
            alfa = ease_in_out(dt / 0.3)
        esc *= 1 + c.get("deriva", 0.0) * (dt / max(0.1, dur))
        for tc_ in c.get("cliques", []):  # afundadinha do clique (cursor)
            if 0 <= dt - tc_ < 0.16:
                esc *= 1 - 0.12 * math.sin(math.pi * (dt - tc_) / 0.16)
        if c.get("saida", "fade") == "fade" and rest < 0.15:
            alfa *= rest / 0.15
        rol = c.get("rolar")
        desl = 0
        dur = dur if not c.get("fps") else dur
        if rol and self.full.size[1] > self.jh:
            v = _kf(rol, dt, dur) if isinstance(rol[0], (list, tuple)) else rol[0] + (rol[1] - rol[0]) * ease_in_out(dt / dur)
            desl = v * (self.full.size[1] - self.jh)
        img = self._quadro(desl)
        if esc_y < 0.999:
            w0, h0 = img.size
            img = img.resize((w0, max(2, int(h0 * esc_y))), Image.BILINEAR)
            dy += 0  # centralizado pela altura nova
        if esc != 1.0 or alfa < 1:
            img = transformar(img, round(esc, 3), alfa)
        if c.get("rotacao"):
            img = img.rotate(c["rotacao"], resample=Image.BICUBIC, expand=True)
        x = _kf(c.get("x", 0.5), dt, dur)
        y = _kf(c.get("y", 0.4), dt, dur)
        compor(quadro, img, x * self.W - img.size[0] / 2, y * self.H - img.size[1] / 2 + dy)


class SetaTela:
    """Seta em arco que se desenha (contorna um objeto e aponta pra um texto).
    {"tipo": "seta", "ini", "fim", "centro": [x, y], "raio": [rx, ry] (fração da largura), "de": 160, "ate": 380 (graus),
     "cor": "#fff", "px": 5, "desenho": 0.25 (s pra desenhar), "fps": 12, "ponta": true}"""

    def __init__(self, cam, W, H):
        self.c, self.W, self.H = cam, W, H

    def aplicar(self, quadro, t):
        c = self.c
        if not (c["ini"] <= t < c["fim"]):
            return
        dt = t - c["ini"]
        if c.get("fps"):
            dt = math.floor(dt * c["fps"] + 1e-6) / c["fps"]
        p = ease_out(dt / max(c.get("desenho", 0.25), 1e-3))
        cx, cy = c["centro"][0] * self.W, c["centro"][1] * self.H
        rx, ry = c["raio"][0] * self.W, c["raio"][1] * self.W
        a0, a1 = c.get("de", 160), c.get("ate", 380)
        n = max(2, int(60 * p))
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * p * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * p * k / n)))
               for k in range(n + 1)]
        px = max(1, int(c.get("px", 5) * self.H / 1920))
        x0 = int(min(x for x, _ in pts)) - 40
        y0 = int(min(y for _, y in pts)) - 40
        x1 = int(max(x for x, _ in pts)) + 40
        y1 = int(max(y for _, y in pts)) + 40
        img = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cor = _cor(c.get("cor", "#ffffff"))
        d.line([(x - x0, y - y0) for x, y in pts], fill=cor, width=px, joint="curve")
        if c.get("ponta", True) and p > 0.9:
            (ax, ay), (bx, by) = pts[-2], pts[-1]
            ang = math.atan2(by - ay, bx - ax)
            L = 7 * px
            for s_ in (-1, 1):
                d.line([(bx - x0, by - y0), (bx - x0 - L * math.cos(ang + s_ * 0.5), by - y0 - L * math.sin(ang + s_ * 0.5))], fill=cor, width=px)
        if c.get("sombra", True):
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
            sh.putalpha(img.split()[-1].point(lambda v: v * 90 // 255))
            sh = sh.filter(ImageFilter.GaussianBlur(4))
            compor(quadro, sh, x0 + 2, y0 + 3)
        compor(quadro, img, x0, y0)
