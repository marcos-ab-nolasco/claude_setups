#!/usr/bin/env python3
"""Monta o vídeo a partir de um plano.json (lista de cortes + estilo).

Uso:
  python montar.py plano.json [--previa] [--ate SEG] [--quadros "1.0,3.5"]

--previa       metade da resolução, rápido (pra conferir)
--ate 8        só os primeiros 8 s
--quadros ...  não renderiza: salva esses quadros numa folha (conferência rápida)

O formato do plano está em references/plano.md.
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import FFMPEG, caminho_filtro, info, rodar  # noqa: E402
from cor import lut_do_clipe  # noqa: E402
from textos import ImagemTela, Legenda, SetaTela, TextoTela, agrupar, estilo  # noqa: E402

SR = 48000


# ----------------------------------------------------------------------------- utilidades
def ease(nome, t):
    t = min(max(t, 0.0), 1.0)
    if nome == "linear":
        return t
    if nome == "entra":
        return t * t * t
    if nome == "sai":
        return 1 - (1 - t) ** 3
    return t * t * (3 - 2 * t)  # suave


def valor_no_tempo(v, t, dur, curva="suave"):
    """v: número, [ini, fim] ou [[t, valor], ...] (tempos relativos ao clipe)."""
    if isinstance(v, (int, float)):
        return float(v)
    if len(v) == 2 and not isinstance(v[0], (list, tuple)):
        return v[0] + (v[1] - v[0]) * ease(curva, t / max(dur, 1e-3))
    pts = sorted(v)
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease(curva, (t - t0) / max(t1 - t0, 1e-3))
    return pts[-1][1]


def maior_zoom(c):
    z = c.get("zoom", 1.0)
    if isinstance(z, (int, float)):
        m = z
    elif z and isinstance(z[0], (list, tuple)):
        m = max(p[1] for p in z)
    else:
        m = max(z)
    return max(m, 1.0) * (1.04 if c.get("tremor") else 1.0)


def ruido_suave(seed, n, passo=8):
    rng = np.random.default_rng(seed)
    k = rng.normal(0, 1, n // passo + 3)
    x = np.arange(n) / passo
    return np.interp(x, np.arange(len(k)), k)


# ----------------------------------------------------------------------------- vídeo de um clipe
class LeitorClipe:
    def __init__(self, c, W, H, fps, cache, alvo_cor, cor_cfg):
        self.c = c
        self.W, self.H, self.fps = W, H, fps
        arq = c["arquivo"]
        inf = info(arq)
        self.inf = inf
        vel = c.get("vel", 1.0)
        self.dur = (c["fim"] - c["ini"]) / vel
        self.n = max(1, int(round(self.dur * fps)))
        modo = c.get("enquadrar", "cobrir")
        self.modo = modo
        zmax = maior_zoom(c)
        W0, H0 = inf["largura"], inf["altura"]
        girar = int(c.get("girar", 0)) % 360      # 90 = vídeo horizontal deitado no vertical (o topo da imagem vai pra direita)
        if girar not in (0, 90, 180, 270):
            raise ValueError(f"girar: use 90, 180 ou 270 (veio {c.get('girar')})")
        if girar in (90, 270):
            W0, H0 = H0, W0
        if modo == "cobrir":
            s = max(W / W0, H / H0) * zmax
        else:
            s = min(W / W0, H / H0) * zmax
        self.dw, self.dh = int(round(W0 * s / 2) * 2), int(round(H0 * s / 2) * 2)
        self.zmax = zmax
        filtros = []
        if vel != 1.0:
            filtros.append(f"setpts=PTS/{vel}")
        filtros.append(f"fps={fps}")
        if girar:
            filtros.append({90: "transpose=1", 180: "transpose=1,transpose=1", 270: "transpose=2"}[girar])
        cfg = dict(cor_cfg or {})
        cfg.update(c.get("cor", {}))
        if cfg.get("lut"):
            filtros.append(f"lut3d={caminho_filtro(cfg['lut'])}")
        if alvo_cor is not None or cfg:
            lut = lut_do_clipe(cache, arq, c["ini"], c["fim"], cfg, alvo_cor if cfg.get("casar", True) else None)
            if lut:
                filtros.append(f"lut3d={caminho_filtro(lut)}")
        filtros.append(f"scale={self.dw}:{self.dh}:flags=lanczos")
        hw = ["-hwaccel", "videotoolbox"] if sys.platform == "darwin" else []
        cmd = [FFMPEG, "-v", "error", "-nostdin", *hw, "-ss", f"{c['ini']:.4f}", "-t", f"{c['fim'] - c['ini'] + 0.2:.4f}",
               "-i", str(arq), "-vf", ",".join(filtros), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.ultimo = None
        foco = c.get("foco", [0.5, 0.5])
        self.foco = foco
        self.tremor = c.get("tremor", 0)
        if self.tremor:
            sd = int(hashlib.md5(json.dumps(c, sort_keys=True, default=str).encode()).hexdigest()[:6], 16)
            self.tx = ruido_suave(sd, self.n + 2)
            self.ty = ruido_suave(sd + 1, self.n + 2)

    def quadro(self, i):
        tam = self.dw * self.dh * 3
        buf = self.p.stdout.read(tam)
        if len(buf) == tam:
            self.ultimo = np.frombuffer(buf, np.uint8).reshape(self.dh, self.dw, 3)
        src = self.ultimo
        if src is None:
            return np.zeros((self.H, self.W, 3), np.uint8)
        t = i / self.fps
        z = valor_no_tempo(self.c.get("zoom", 1.0), t, self.dur, self.c.get("curva", "suave"))
        foco = self.c.get("foco", [0.5, 0.5])
        if foco and isinstance(foco[0], (list, tuple)):
            fx = valor_no_tempo([[p[0], p[1]] for p in foco], t, self.dur)
            fy = valor_no_tempo([[p[0], p[2]] for p in foco], t, self.dur)
        else:
            fx, fy = foco
        k = z / self.zmax
        W, H = self.W, self.H
        if self.modo == "cobrir":
            cx, cy = fx * self.dw, fy * self.dh
            hw, hh = W / (2 * k), H / (2 * k)
            cx = min(max(cx, hw), self.dw - hw)
            cy = min(max(cy, hh), self.dh - hh)
            if self.tremor:
                amp = self.tremor * H / 1920
                cx += self.tx[i] * amp / k
                cy += self.ty[i] * amp / k
            M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
            return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # conter: fundo desfocado (ou cor) + vídeo inteiro no meio
        if self.modo == "conter_desfocado":
            s = max(W / src.shape[1], H / src.shape[0]) * 1.1
            pq = cv2.resize(src, (max(8, int(src.shape[1] * s / 8)), max(8, int(src.shape[0] * s / 8))), interpolation=cv2.INTER_AREA)
            pq = cv2.GaussianBlur(pq, (0, 0), 6)
            fundo = cv2.resize(pq, (int(src.shape[1] * s), int(src.shape[0] * s)), interpolation=cv2.INTER_LINEAR)
            y0, x0 = (fundo.shape[0] - H) // 2, (fundo.shape[1] - W) // 2
            fundo = (fundo[y0:y0 + H, x0:x0 + W] * 0.55).astype(np.uint8)
        else:
            from textos import _cor
            fundo = np.full((H, W, 3), _cor(self.c.get("cor_fundo", "#000000"))[:3], np.uint8)
        ox = W / 2 + (self.c.get("posicao", [0.5, 0.5])[0] - 0.5) * W
        oy = H / 2 + (self.c.get("posicao", [0.5, 0.5])[1] - 0.5) * H
        M = np.float32([[k, 0, ox - k * fx * self.dw], [0, k, oy - k * fy * self.dh]])
        frente = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        mask = cv2.warpAffine(np.full(src.shape[:2], 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
        raio = self.c.get("raio", 0)
        if raio:
            m2 = np.zeros_like(mask)
            ys, xs = np.where(mask > 0)
            if len(xs):
                r = int(raio * H / 1920)
                cv2.rectangle(m2, (xs.min() + r, ys.min()), (xs.max() - r, ys.max()), 255, -1)
                cv2.rectangle(m2, (xs.min(), ys.min() + r), (xs.max(), ys.max() - r), 255, -1)
                for cx_, cy_ in ((xs.min() + r, ys.min() + r), (xs.max() - r, ys.min() + r), (xs.min() + r, ys.max() - r), (xs.max() - r, ys.max() - r)):
                    cv2.circle(m2, (cx_, cy_), r, 255, -1, lineType=cv2.LINE_AA)
                mask = np.minimum(mask, m2)
        a = (mask.astype(np.float32) / 255)[..., None]
        return (frente * a + fundo * (1 - a)).astype(np.uint8)

    def fechar(self):
        try:
            self.p.stdout.close()
            self.p.kill()
        except Exception:
            pass


# ----------------------------------------------------------------------------- transições
def _borrao_direcional(img, dx, dy):
    n = int(max(abs(dx), abs(dy)))
    if n < 2:
        return img
    k = np.zeros((2 * n + 1, 2 * n + 1), np.float32)
    cv2.line(k, (n - int(dx / 2), n - int(dy / 2)), (n + int(dx / 2), n + int(dy / 2)), 1.0, 1)
    k /= max(k.sum(), 1)
    pq = cv2.resize(img, (img.shape[1] // 2, img.shape[0] // 2), interpolation=cv2.INTER_AREA)
    k2 = cv2.resize(k, (n + 1 | 1, n + 1 | 1)) if n > 3 else k
    k2 /= max(k2.sum(), 1e-6)
    pq = cv2.filter2D(pq, -1, k2)
    return cv2.resize(pq, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)


def _deslocar(img, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)


DIRS = {"whip_esq": (-1, 0), "whip_dir": (1, 0), "whip_cima": (0, -1), "whip_baixo": (0, 1)}


def transicao_entrada(tipo, quadro, i, W, H, fps):
    """Efeito nos primeiros quadros do clipe novo (i = índice do quadro dentro do clipe)."""
    if tipo in (None, "corte"):
        return quadro
    n = max(2, int(round(fps * 0.15)))
    if tipo == "flash":
        if i < n:
            a = 0.95 * (1 - i / n) ** 1.6
            return (quadro * (1 - a) + 255 * a).astype(np.uint8)
    elif tipo in DIRS:
        if i < n:
            dx, dy = DIRS[tipo]
            p = 1 - ease("sai", (i + 1) / n)
            desl = p * 0.35
            q = _deslocar(quadro, -dx * desl * W, -dy * desl * H)
            return _borrao_direcional(q, dx * p * W * 0.25, dy * p * H * 0.25)
    elif tipo == "zoom":
        if i < n:
            p = 1 - ease("sai", (i + 1) / n)
            s = 1 + 0.18 * p
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
            q = cv2.warpAffine(quadro, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            if p > 0.2:
                pq = cv2.resize(q, (W // 4, H // 4))
                pq = cv2.GaussianBlur(pq, (0, 0), 3 * p)
                q = cv2.addWeighted(q, 1 - p * 0.6, cv2.resize(pq, (W, H)), p * 0.6, 0)
            return q
    elif tipo == "glitch":
        if i < 3:
            q = quadro.copy()
            d = int(W * 0.02 * (3 - i))
            q[..., 0] = np.roll(quadro[..., 0], d, axis=1)
            q[..., 2] = np.roll(quadro[..., 2], -d, axis=1)
            rng = np.random.default_rng(i)
            for _ in range(6):
                y = rng.integers(0, H - 40)
                h = rng.integers(8, 40)
                q[y:y + h] = np.roll(q[y:y + h], rng.integers(-d * 3, d * 3 + 1), axis=1)
            return q
    elif tipo == "escuro":
        if i < n:
            a = 1 - (i + 1) / n
            return (quadro * (1 - a)).astype(np.uint8)
    return quadro


def transicao_saida(tipo, buffer, W, H, fps):
    """Mexe nos últimos quadros do clipe anterior (já no buffer) quando o próximo entra com whip/fade/flash."""
    if tipo in DIRS:
        dx, dy = DIRS[tipo]
        n = len(buffer)
        for j in range(n):
            p = ease("entra", (j + 1) / (n + 1))
            q = _deslocar(buffer[j], dx * p * 0.35 * W, dy * p * 0.35 * H)
            buffer[j] = _borrao_direcional(q, dx * p * W * 0.25, dy * p * H * 0.25)
    elif tipo == "flash":
        n = len(buffer)
        for j in range(n):
            a = 0.8 * ((j + 1) / n) ** 3
            buffer[j] = (buffer[j] * (1 - a) + 255 * a).astype(np.uint8)
    elif tipo == "escuro":
        n = len(buffer)
        for j in range(n):
            a = (j + 1) / (n + 1)
            buffer[j] = (buffer[j] * (1 - a)).astype(np.uint8)


# ----------------------------------------------------------------------------- acabamento
class Acabamento:
    def __init__(self, cfg, W, H):
        self.vinheta = cfg.get("vinheta", 0)
        self.grao = cfg.get("grao", 0)
        self.bordas = cfg.get("desfoque_bordas", 0)
        self.difusao = cfg.get("difusao", 0)   # brilho suave nas luzes + menos nitidez digital (filtro tipo Pro-Mist); 0,3–0,6 é sutil
        self.W, self.H = W, H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        if self.vinheta:
            self.mv = (1 - self.vinheta * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.8)[..., None].astype(np.float32)
        if self.bordas:
            self.mb = (np.clip((r - 0.45) / 0.55, 0, 1) ** 1.5 * min(1, self.bordas))[..., None].astype(np.float32)
        if self.grao:
            rng = np.random.default_rng(7)
            self.tiles = [rng.normal(0, self.grao * 255, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

    def aplicar(self, q, i):
        if not (self.vinheta or self.grao or self.bordas or self.difusao):
            return q
        f = q.astype(np.float32)
        if self.difusao:
            d = self.difusao
            pq = cv2.resize(q, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
            sig = 0.010 * self.H / 4
            luz = np.clip(pq - 140, 0, None) * (255 / 115)                 # só o que é claro brilha
            halo = cv2.GaussianBlur(luz, (0, 0), sig * 2.5) * 0.6 + cv2.GaussianBlur(luz, (0, 0), sig) * 0.4
            macio = cv2.GaussianBlur(pq, (0, 0), sig * 0.5)
            cheio = lambda a: cv2.resize(a, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
            f = f * (1 - 0.2 * d) + cheio(macio) * 0.2 * d                 # amacia a nitidez digital
            g = np.clip(cheio(halo) * 0.35 * d, 0, 255)
            f = 255 - (255 - f) * (1 - g / 255)                            # tela: o halo clareia sem estourar
        if self.bordas:
            pq = cv2.resize(q, (self.W // 6, self.H // 6), interpolation=cv2.INTER_AREA)
            bl = cv2.resize(cv2.GaussianBlur(pq, (0, 0), 3), (self.W, self.H)).astype(np.float32)
            f = f * (1 - self.mb) + bl * self.mb
        if self.vinheta:
            f *= self.mv
        if self.grao:
            g = cv2.resize(self.tiles[(i // 2) % len(self.tiles)], (self.W, self.H), interpolation=cv2.INTER_LINEAR)
            f += g[..., None]
        return np.clip(f, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- legenda automática
def palavras_do_bruto(arquivo):
    """Lê a transcrição gerada pelo preparar.py (arquivo.palavras.json)."""
    nome = Path(arquivo).name + ".palavras.json"
    for p in (Path(str(arquivo) + ".palavras.json"), Path.cwd() / "transcricoes" / nome,
              Path(arquivo).parent / "transcricoes" / nome):
        if p.exists():
            break
    else:
        return None
    return json.loads(p.read_text(encoding="utf-8"))["palavras"]


def montar_palavras(plano, inicios):
    leg = plano.get("legenda", {})
    if leg.get("palavras"):
        return leg["palavras"]
    corr = leg.get("correcoes", {})
    destacar = set(w.lower() for w in leg.get("destacar", []))
    out = []
    for c, t0 in zip(plano["clipes"], inicios):
        if c.get("sem_legenda") or c.get("mudo"):
            continue
        ws = palavras_do_bruto(c["arquivo"])
        if not ws:
            continue
        vel = c.get("vel", 1.0)
        for w in ws:
            meio = (w["inicio"] + w["fim"]) / 2
            if c["ini"] <= meio < c["fim"]:
                txt = corr.get(w["texto"], w["texto"])
                if not txt:
                    continue
                out.append({"texto": txt, "ini": t0 + (max(w["inicio"], c["ini"]) - c["ini"]) / vel,
                            "fim": t0 + (min(w["fim"], c["fim"]) - c["ini"]) / vel,
                            "destaque": txt.strip(".,!?").lower() in destacar})
    return out


# ----------------------------------------------------------------------------- áudio
def ler_audio(arq, ini=None, dur=None, vel=1.0):
    cmd = [FFMPEG, "-v", "error", "-nostdin"]
    if ini is not None:
        cmd += ["-ss", f"{ini:.4f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-i", str(arq), "-vn"]
    if vel != 1.0:
        cmd += ["-af", f"atempo={vel}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    a = np.frombuffer(r.stdout, np.float32)
    return a.reshape(-1, 2) if len(a) else np.zeros((0, 2), np.float32)


def db(x):
    return 10 ** (x / 20)


def montar_audio(plano, inicios, total, tmp, cortes_tipo):
    au = plano.get("audio", {})
    n = int(total * SR) + SR
    voz = np.zeros((n, 2), np.float32)
    for c, t0 in zip(plano["clipes"], inicios):
        if c.get("mudo"):
            continue
        vel = c.get("vel", 1.0)
        a = ler_audio(c["arquivo"], c["ini"], c["fim"] - c["ini"], vel)
        if not len(a):
            continue
        a = a * db(c.get("volume_db", 0))
        f = min(len(a) // 2, int(0.008 * SR))
        if f:
            rampa = np.linspace(0, 1, f, dtype=np.float32)[:, None]
            a[:f] *= rampa
            a[-f:] *= rampa[::-1]
        i0 = int(t0 * SR)
        m = min(len(a), n - i0)
        voz[i0:i0 + m] += a[:m]
    mix = voz.copy()
    # música com ducking
    mu = au.get("musica")
    if mu:
        a = ler_audio(mu["arquivo"], mu.get("ini", 0), total + 1)
        if mu.get("abaixo_da_voz") is not None and np.abs(voz).max() > 0:
            # acerta o ganho pra música ficar X dB abaixo da voz (mesma medida do analisar.py: RMS mediano com voz ativa)
            hop = 1024
            def rms_db(x):
                m = len(x) // hop
                r = np.sqrt((x[:m * hop].mean(axis=1).reshape(m, hop) ** 2).mean(axis=1))
                return 20 * np.log10(np.maximum(r, 1e-7))
            rv = rms_db(voz)
            rm = rms_db(a[:len(voz)] if len(a) >= len(voz) else np.pad(a, ((0, len(voz) - len(a)), (0, 0))))
            ativo = rv > rv.max() - 30
            ganho = float(np.median(rv[ativo]) - mu["abaixo_da_voz"] - np.median(rm[ativo]))
            print(f"  música: ganho {ganho:+.1f} dB → {mu['abaixo_da_voz']} dB abaixo da voz")
            a = a * db(ganho)
        else:
            a = a * db(mu.get("db", -18))
        if mu.get("duck_db"):
            env = np.abs(voz).max(axis=1)
            k = int(0.05 * SR)
            env = np.convolve(env, np.ones(k) / k, "same")
            ativo = (env > db(-38)).astype(np.float32)
            # ataque 40 ms / soltura 300 ms
            g = np.zeros_like(ativo)
            at, rl = 1 - math.exp(-1 / (0.04 * SR)), 1 - math.exp(-1 / (0.3 * SR))
            v = 0.0
            dec = ativo[::64]
            gs = np.zeros_like(dec)
            at64, rl64 = 1 - math.exp(-64 / (0.04 * SR)), 1 - math.exp(-64 / (0.3 * SR))
            for j, x in enumerate(dec):
                v += (x - v) * (at64 if x > v else rl64)
                gs[j] = v
            g = np.interp(np.arange(len(ativo)), np.arange(len(dec)) * 64, gs)
            ganho = db(-mu["duck_db"] * g)[:, None].astype(np.float32)
            m = min(len(a), n)
            a = a[:m] * ganho[:m]
        fo = mu.get("fade_out", 1.5)
        m = min(len(a), int(total * SR))
        a = a[:m]
        if fo and m > fo * SR:
            a[-int(fo * SR):] *= np.linspace(1, 0, int(fo * SR), dtype=np.float32)[:, None]
        fi = mu.get("fade_in", 0)
        if fi:
            a[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR), dtype=np.float32)[:, None]
        mix[:m] += a
    # efeitos
    sfx = list(au.get("sfx", []))
    auto = au.get("sfx_auto", {})
    for t, tipo in cortes_tipo:
        chave = tipo if auto.get(tipo) else ("todo_corte" if auto.get("todo_corte") else None)
        if chave:
            sfx.append({"arquivo": auto[chave], "t": t - auto.get("antecipar", {}).get(chave, 0.0), "db": auto.get("db", -16)})
    for s in sfx:
        a = ler_audio(s["arquivo"])
        if not len(a):
            print(f"  ⚠ efeito não encontrado: {s['arquivo']}")
            continue
        a = a * db(s.get("db", -14))
        i0 = int(max(0, s["t"]) * SR)
        m = min(len(a), n - i0)
        if m > 0:
            mix[i0:i0 + m] += a[:m]
    mix = mix[:int(total * SR)]
    wav = tmp / "mix.wav"
    import soundfile as sf
    sf.write(wav, mix, SR, subtype="FLOAT")
    alvo = au.get("lufs", -14)
    out = tmp / "mix_norm.wav"

    def medir(arq):
        m = rodar([FFMPEG, "-nostdin", "-i", str(arq), "-af", f"loudnorm=I={alvo}:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"])
        return json.loads(m[m.rfind("{"):m.rfind("}") + 1])

    js = medir(wav)
    ganho = alvo - float(js["input_i"])
    if float(js["input_tp"]) + ganho > -1.0:
        # chegar no volume pedido estouraria os picos: sobe o volume e segura os picos num limitador antes
        pre = tmp / "mix_lim.wav"
        rodar([FFMPEG, "-v", "error", "-nostdin", "-y", "-i", str(wav), "-af",
               f"volume={ganho:.2f}dB,alimiter=limit={10 ** (-1.5 / 20):.4f}:attack=3:release=60:level=disabled",
               "-ar", str(SR), "-c:a", "pcm_f32le", str(pre)])
        wav, js = pre, medir(pre)
    filt = (f"loudnorm=I={alvo}:TP=-1.0:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
            f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    rodar([FFMPEG, "-v", "error", "-nostdin", "-y", "-i", str(wav), "-af", filt, "-ar", str(SR), str(out)])
    return out


# ----------------------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano")
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--ate", type=float)
    ap.add_argument("--quadros")
    ap.add_argument("--saida")
    args = ap.parse_args()
    plano_p = Path(args.plano).resolve()
    plano = json.loads(plano_p.read_text(encoding="utf-8"))
    base = plano_p.parent

    def caminho(p):
        if p is None:
            return None
        q = Path(p).expanduser()
        return str(q if q.is_absolute() else (base / q).resolve())

    for c in plano["clipes"]:
        c["arquivo"] = caminho(c["arquivo"])
    sons_dir = Path(__file__).resolve().parent.parent / "sons"
    sons_info = json.loads((sons_dir / "sons.json").read_text(encoding="utf-8")) if (sons_dir / "sons.json").exists() else {}

    def som(nome):
        """Aceita caminho ou o nome de um efeito do kit (ex.: "whoosh_curto")."""
        if nome and not Path(nome).suffix and (sons_dir / f"{nome}.wav").exists():
            return str(sons_dir / f"{nome}.wav")
        return caminho(nome)

    def pico(arq):
        return sons_info.get(Path(arq).stem, {}).get("pico_s", 0.0) if Path(arq).parent == sons_dir else 0.0

    au = plano.get("audio", {})
    if au.get("musica"):
        au["musica"]["arquivo"] = caminho(au["musica"]["arquivo"])
    for s in au.get("sfx", []):
        s["arquivo"] = som(s["arquivo"])
        if s.get("alinhar", "pico") == "pico":  # o pico do whoosh/riser cai no tempo pedido
            s["t"] = s["t"] - pico(s["arquivo"])
    if au.get("sfx_auto"):
        ant = {}
        for k, v in list(au["sfx_auto"].items()):
            if isinstance(v, str) and k not in ("antecipar",):
                au["sfx_auto"][k] = som(v)
                ant[k] = pico(au["sfx_auto"][k])
        au["sfx_auto"]["antecipar"] = ant
    for cam in plano.get("camadas", []):
        if cam.get("arquivo"):
            cam["arquivo"] = caminho(cam["arquivo"])
    cache = base / ".cache_montar"
    cache.mkdir(exist_ok=True)
    cor_cfg = dict(plano.get("cor", {}))
    if cor_cfg.get("lut"):
        cor_cfg["lut"] = caminho(cor_cfg["lut"])
    alvo = None
    if cor_cfg.get("casar_com"):
        alvo_p = Path(caminho(cor_cfg["casar_com"]))
        if alvo_p.suffix.lower() in (".mp4", ".mov", ".m4v", ".webm", ".mkv"):
            # casa com um trecho escolhido do vídeo de referência (ex.: só o rosto, sem prints)
            from analisar import analisar_cor
            a0, a1 = cor_cfg.get("trecho", [0, info(alvo_p)["duracao"]])
            corte = cache / f"ref_trecho_{a0:.2f}_{a1:.2f}.mp4"
            if not corte.exists():
                rodar([FFMPEG, "-v", "error", "-y", "-ss", str(a0), "-i", str(alvo_p), "-t", str(a1 - a0), "-an",
                       "-c:v", "libx264", "-crf", "12", str(corte)])
            cor_ref = analisar_cor(corte, info(corte))
            print(f"  cor: casando com {alvo_p.name} {a0}–{a1}s (meio {cor_ref['meio_L50']}, preto {cor_ref['preto_L2']})")
        else:
            cor_ref = json.loads(alvo_p.read_text(encoding="utf-8"))["cor"]
        alvo = dict(cor_ref, **cor_ref["camera"]) if cor_ref.get("camera") else cor_ref
        if not cor_ref.get("camera"):
            print("  ⚠ a referência quase não tem câmera; casando com a imagem inteira (confira a cor)")

    sd = plano.get("saida", {})
    W, H, fps = sd.get("largura", 1080), sd.get("altura", 1920), sd.get("fps", 30)
    if args.previa:
        W, H = W // 2 // 2 * 2, H // 2 // 2 * 2
    saida = Path(args.saida or caminho(sd.get("arquivo", "final.mp4")))
    if args.previa:
        saida = saida.with_name(saida.stem + "_previa.mp4")

    # linha do tempo
    inicios, t = [], 0.0
    for c in plano["clipes"]:
        inicios.append(t)
        t += (c["fim"] - c["ini"]) / c.get("vel", 1.0)
    total = t
    if args.ate:
        total = min(total, args.ate)
    cortes_tipo = [(t0, c.get("entrada", "corte")) for c, t0 in zip(plano["clipes"][1:], inicios[1:]) if t0 < total]

    # textos
    estilos = plano.get("estilos", {})
    camadas = []
    leg = plano.get("legenda")
    if leg and leg.get("ativa", True):
        pal = montar_palavras(plano, inicios)
        ag = leg.get("agrupar", {})
        grupos = agrupar(pal, ag.get("max_palavras", 3), ag.get("max_chars", 18), ag.get("quebra_pausa", 0.35), ag.get("segurar", 0.5))
        est = estilo(estilos.get(leg.get("estilo", "legenda")), **leg.get("estilo_extra", {}))
        lg = Legenda(grupos, est, leg.get("anim", "pop"), W, H, leg.get("antecipar", 0.0), leg.get("limpar", r"[,.;:]+$"))
        lg.ocultar = leg.get("ocultar", [])  # [[ini, fim], ...] sem legenda (ex.: durante prints)
        camadas.append(lg)
        print(f"  legenda: {len(pal)} palavras em {len(grupos)} grupos")
    for cam in sorted(plano.get("camadas", []), key=lambda c: c.get("z", 0)):
        if cam["tipo"] == "texto":
            est = estilo(estilos.get(cam.get("estilo", "titulo")), **cam.get("estilo_extra", {}))
            camadas.append(TextoTela(cam, est, W, H))
        elif cam["tipo"] == "imagem":
            camadas.append(ImagemTela(cam, W, H))
        elif cam["tipo"] == "seta":
            camadas.append(SetaTela(cam, W, H))
    # a legenda fica por cima de tudo
    camadas.sort(key=lambda c: 1 if isinstance(c, Legenda) else 0)
    acab = Acabamento(plano.get("acabamento", {}), W, H)
    flashes = plano.get("flashes", [])  # clarões por cima de tudo: [{"t", "dur": 0.12, "forca": 0.9, "cor": "#ffffff"}]

    def clarao(q, tt):
        for f in flashes:
            d = tt - f["t"]
            dur = f.get("dur", 0.12)
            if -0.5 / fps <= d < dur:
                a = f.get("forca", 0.9) * (1 - max(0.0, d) / dur) ** 1.5
                from textos import _cor
                rgb = np.array(_cor(f.get("cor", "#ffffff"))[:3], np.float32)
                q = (q * (1 - a) + rgb * a).astype(np.uint8)
        return q

    tmp = Path(tempfile.mkdtemp(prefix="montar_"))
    quadros_pedidos = None
    if args.quadros:
        quadros_pedidos = sorted(float(x) for x in args.quadros.split(","))
    video_tmp = tmp / "video.mp4"
    enc = None
    if quadros_pedidos is None:
        enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                                "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if args.previa else "medium",
                                "-crf", "23" if args.previa else str(sd.get("crf", 17)), "-maxrate", f"{sd.get('mbps_max', 30)}M",
                                "-bufsize", f"{2 * sd.get('mbps_max', 30)}M", "-pix_fmt", "yuv420p", str(video_tmp)],
                               stdin=subprocess.PIPE)
    buffer = deque()
    nbuf = max(2, int(round(fps * 0.12)))
    capturas = []
    gi = 0
    n_total = int(round(total * fps))

    def emitir(q):
        nonlocal gi
        tt = gi / fps
        q = np.ascontiguousarray(q)
        for cam in camadas:
            cam.aplicar(q, tt)
        q = clarao(q, tt)
        q = acab.aplicar(q, gi)
        if enc:
            enc.stdin.write(q.tobytes())
        gi += 1

    print(f"▶ {saida.name}: {W}×{H} {fps} fps, {len(plano['clipes'])} clipes, {total:.1f} s")
    for k, (c, t0) in enumerate(zip(plano["clipes"], inicios)):
        if t0 >= total:
            break
        precisa = quadros_pedidos is None or any(t0 <= x < t0 + (c["fim"] - c["ini"]) / c.get("vel", 1.0) for x in quadros_pedidos)
        if not precisa:
            continue
        lc = LeitorClipe(c, W, H, fps, cache, alvo, cor_cfg)
        entrada = c.get("entrada", "corte") if k > 0 else c.get("entrada_inicio")
        if enc and k > 0 and entrada in list(DIRS) + ["flash", "escuro"]:
            transicao_saida(entrada, buffer, W, H, fps)
        i0 = int(round(t0 * fps))
        i1 = int(round((t0 + lc.dur) * fps))
        for i in range(i1 - i0):
            if i0 + i >= n_total:
                break
            q = lc.quadro(i)
            q = transicao_entrada(entrada, q, i, W, H, fps)
            if quadros_pedidos is not None:
                tt = (i0 + i) / fps
                for x in quadros_pedidos:
                    if -0.5 / fps <= tt - x < 0.5 / fps:
                        qq = np.ascontiguousarray(q.copy())
                        for cam in camadas:
                            cam.aplicar(qq, tt)
                        capturas.append((x, acab.aplicar(clarao(qq, tt), i0 + i)))
                continue
            buffer.append(q)
            while len(buffer) > nbuf:
                emitir(buffer.popleft())
        lc.fechar()
        print(f"  {k + 1}/{len(plano['clipes'])} {Path(c['arquivo']).name} {c['ini']:.2f}–{c['fim']:.2f}", end="\r", flush=True)
    if quadros_pedidos is not None:
        from PIL import ImageDraw
        from comum import fonte_padrao
        capturas.sort(key=lambda c: c[0])
        cols = min(6, len(capturas))
        tw, th = (W // 3, H // 3) if H > W else (W // 2, H // 2)
        linhas = math.ceil(len(capturas) / cols)
        folha = Image.new("RGB", (cols * (tw + 10), linhas * (th + 40)), "white")
        d = ImageDraw.Draw(folha)
        for j, (x, q) in enumerate(capturas):
            cx, cy = (j % cols) * (tw + 10), (j // cols) * (th + 40)
            folha.paste(Image.fromarray(q).resize((tw, th)), (cx, cy))
            d.text((cx + 6, cy + th + 8), f"{x:.2f}s", fill="black", font=fonte_padrao(22))
        out = saida.with_name(saida.stem + "_quadros.jpg")
        folha.save(out, quality=88)
        print(f"\n✔ {out}")
        return
    while buffer:
        emitir(buffer.popleft())
    while gi < n_total:  # completa se faltar quadro
        emitir(np.zeros((H, W, 3), np.uint8))
    enc.stdin.close()
    enc.wait()
    print("\n  áudio…")
    wav = montar_audio(plano, inicios, total, tmp, cortes_tipo)
    saida.parent.mkdir(parents=True, exist_ok=True)
    rodar([FFMPEG, "-v", "error", "-y", "-i", str(video_tmp), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
           "-shortest", "-movflags", "+faststart", str(saida)])
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"✔ {saida}")


if __name__ == "__main__":
    main()
# rev 9a063a38eb
