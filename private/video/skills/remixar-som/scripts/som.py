"""Ferramentas de som do remix: ler, gravar, esticar, afinar, sintetizar e medir. Só numpy e scipy."""
import json, os, re, shutil, subprocess, sys
from fractions import Fraction
import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR = 48000
rng = np.random.default_rng(7)
for _f in (sys.stdout, sys.stderr):
    try: _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

# ------------------------------------------------------------ arquivos
def ffmpeg():
    f = os.environ.get("REMIX_FFMPEG")
    if f: return f
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return shutil.which("ffmpeg") or sys.exit("Falta o ffmpeg: rode o instalador da skill.")

def roda(*a, entrada=None):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin" if entrada is None else "-y", *[str(x) for x in a]], input=entrada, capture_output=True)
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace")

def le(arq):
    """qualquer áudio ou vídeo -> (amostras, 2) em 48 kHz"""
    if not os.path.exists(arq): sys.exit("Não achei o arquivo: %s" % arq)
    c, b, e = roda("-v", "error", "-i", arq, "-vn", "-ac", 2, "-ar", SR, "-f", "f32le", "-")
    x = np.frombuffer(b, "<f4").reshape(-1, 2).astype(float)
    if c or len(x) < SR // 20: sys.exit("Não consegui ler som nesse arquivo. Ele tem áudio? " + e.strip()[-300:])
    return np.nan_to_num(x)

def video(arq):
    """(largura, altura, fps) se tiver imagem de verdade; capa de disco não conta"""
    for l in roda("-i", arq)[2].splitlines():
        if "Video:" in l and "attached pic" not in l:
            t, f = re.search(r"(\d{2,5})x(\d{2,5})", l), re.search(r"([\d.]+) fps", l)
            if t: return int(t[1]), int(t[2]), min(60., float(f[1])) if f else 30.
    return None

def grava(arq, x):
    import soundfile as sf; sf.write(arq, np.clip(x, -1, 1), SR, subtype="PCM_24")

pico = lambda x: 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12)

def comprimido(wav, saida, *entradas, mapa=(), teto=-1.):
    """mp3/m4a/mp4: o codificador sobe os picos, e cada sistema tem o seu. Codifica, mede o resultado e abaixa até caber."""
    g = 0.
    cod = ["-c:a", "libmp3lame", "-b:a", "320k"] if str(saida).endswith(".mp3") else ["-c:a", "aac", "-b:a", "320k"]
    for _ in range(5):
        c, _b, e = roda("-y", "-v", "error", "-i", wav, *entradas, *mapa, "-af", "volume=%.2fdB" % g, *cod, "-movflags", "+faststart", saida) if not str(saida).endswith(".mp3") else roda("-y", "-v", "error", "-i", wav, "-af", "volume=%.2fdB" % g, *cod, saida)
        if c: sys.exit("O ffmpeg não gravou %s: %s" % (saida, e[-400:]))
        p = pico(le(saida))
        if p <= teto + .05: break
        g -= p - teto + .1
    return p, g

# ------------------------------------------------------------ básico
db = lambda v: 10 ** (np.asarray(v) / 20)
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
est = lambda x: np.stack([x, x], 1) if x.ndim == 1 else x
def norma(x, p=.95): return x / (np.abs(x).max() + 1e-9) * p
def filt(x, f, tipo="low", o=2):
    f = np.clip(f, 15, SR * .49); return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x, axis=0)
def fade(x, a=.004, d=.02):
    x = est(x).copy(); n = len(x); i, j = min(int(a * SR), n // 2), min(int(d * SR), n // 2)
    if i: x[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None] ** 2
    if j: x[-j:] *= np.cos(np.linspace(0, np.pi / 2, j))[:, None] ** 2
    return x
def poe(canal, x, t, g=1., pan=0.):
    x = est(x); i = int(round(t * SR))
    if pan: x = x * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(canal) - i)
    if n > 0: canal[i:i + n] += x[:n] * g
def satura(x, g):
    y = np.tanh(resample_poly(x, 4, 1, axis=0) * g); return resample_poly(y, 1, 4, axis=0)[:len(x)] / np.tanh(g)
def sino(x, f, g, q=1.):
    """equalizador de sino"""
    A, w = 10 ** (g / 40), 2 * np.pi * f / SR; a = np.sin(w) / (2 * q); n = np.array([1 + a * A, -2 * np.cos(w), 1 - a * A]); d = np.array([1 + a / A, -2 * np.cos(w), 1 - a / A]); return lfilter(n / d[0], d / d[0], x, axis=0)
def prateleira(x, f, g):
    return x + (db(g) - 1) * filt(x, f, "high", 1)
def varre(x, fc, o=3, alto=False):
    """filtro que se move: fc é o corte em Hz, um valor por amostra (ou dois pontos)"""
    x = est(x); L, H = len(x), 1024; fc = np.interp(np.linspace(0, 1, L // H + 3), np.linspace(0, 1, len(fc)), fc); y = np.zeros((L + 4 * H, 2)); x2 = np.vstack([np.zeros((H, 2)), x, np.zeros((4 * H, 2))]); w = np.hanning(2 * H + 1)[:-1, None]; q = np.fft.rfftfreq(4 * H, 1 / SR); y = np.zeros_like(x2)
    for k, i in enumerate(range(0, L + H, H)):
        r = q / max(20., fc[min(k, len(fc) - 1)]); m = 1 / np.sqrt(1 + (1 / np.maximum(r, 1e-6) if alto else r) ** (2 * o)); b = np.fft.irfft(np.fft.rfft(x2[i:i + 2 * H] * w, 4 * H, axis=0) * m[:, None], 4 * H, axis=0); e = min(len(y), i + 4 * H); y[i:e] += b[:e - i]
    return y[H:H + L]
def sala(rt=2.4, pre=.02, lo=180, hi=6500, s=1):
    n = int(rt * 1.15 * SR); r = np.random.default_rng(s); t = np.arange(n) / SR; x = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]; x = filt(filt(x, hi), lo, "high"); l = filt(x, 1800); x = l * .8 + (x - l) * np.exp(-t / (rt * .22))[:, None]
    x = np.vstack([np.zeros((int(pre * SR), 2)), x]); return x / np.sqrt((x ** 2).sum(0).mean())
def ecoa(x, ir, g=.05): return np.stack([fftconvolve(est(x)[:, k], ir[:, k]) for k in (0, 1)], 1) * g

# ------------------------------------------------------------ tempo e tom
def estica(x, saida, fonte, nfft=4096):
    """Muda o tempo sem mudar o tom. saida/fonte: pontos em segundos que se correspondem (o andamento pode variar à vontade).
    Vocoder de fase com picos travados, fase igual nos dois lados e ataque preservado."""
    x = est(x); H = nfft // 4; w = np.hanning(nfft + 1)[:-1]; saida, fonte = np.asarray(saida, float), np.asarray(fonte, float)
    if np.allclose(np.diff(fonte), np.diff(saida), rtol=1e-5):
        i = int(round(fonte[0] * SR)); n = int(round((saida[-1] - saida[0]) * SR)); p = np.pad(x, ((max(0, -i), max(0, i + n - len(x))), (0, 0))); return p[max(i, 0):max(i, 0) + n]
    n = int(round((saida[-1] - saida[0]) * SR)); K = n // H + 5; pad = nfft + int(max(0, -fonte[0]) * SR); X = np.pad(x, ((pad, 2 * nfft + int(max(0, fonte[-1] * SR - len(x)))), (0, 0)))
    to = saida[0] + (np.arange(K) - 2) * H / SR; ts = np.interp(to, saida, fonte)
    fora = to < saida[0]; ts[fora] = fonte[0] + (to[fora] - saida[0]); fora = to > saida[-1]; ts[fora] = fonte[-1] + (to[fora] - saida[-1])
    y = np.zeros((K * H + nfft, 2)); soma = np.zeros(K * H + nfft); rot = None; amp0 = None; fl = []
    for k in range(K):
        c = int(round(ts[k] * SR)) + pad - nfft // 2; c = min(max(c, H), len(X) - nfft); q = X[c:c + nfft] * w[:, None]; Q = np.fft.rfft(q, axis=0); m = Q.sum(1); a = np.abs(m); ph = np.angle(m)
        f = np.maximum(0, np.log1p(a[8:] * 4) - np.log1p(amp0[8:] * 4)).mean() if amp0 is not None else 0.; fl.append(f); novo = rot is None or (len(fl) > 3 and f > .22 and f > 2.2 * np.median(fl[-24:]) and f >= max(fl[-3:]))
        if novo: rot = np.zeros(len(a)); fase = ph.copy()
        else:
            m0 = np.fft.rfft((X[c - H:c - H + nfft] * w[:, None]).sum(1)); av = ph - np.angle(m0); alvo = fase + av                 # quanto a fase anda em H amostras, medido direto na fonte
            pk = np.flatnonzero((a >= maximum_filter1d(a, 5)) & (a > a.max() * 1e-5))
            if len(pk): dono = pk[np.searchsorted((pk[1:] + pk[:-1]) / 2, np.arange(len(a)))]; rot = (alvo - ph)[dono]
            else: rot = alvo - ph
            fase = ph + rot
        amp0 = a; i = k * H; y[i:i + nfft] += np.fft.irfft(Q * np.exp(1j * rot)[:, None], nfft, axis=0) * w[:, None]; soma[i:i + nfft] += w * w
    y /= np.maximum(soma, .3)[:, None]; o = 2 * H + nfft // 2 - 0; return y[o:o + n] if len(y) >= o + n else np.pad(y[o:], ((0, o + n - len(y)), (0, 0)))
def fita(x, v):
    """mais rápido ou mais devagar com o tom indo junto, como fita"""
    f = Fraction(1 / v).limit_denominator(400); return resample_poly(est(x), f.numerator, f.denominator, axis=0)
def afina(x, st, nfft=2048):
    """muda o tom sem mudar o tempo"""
    if abs(st) < .02: return est(x)
    r = 2 ** (st / 12); d = len(x) / SR; y = fita(estica(x, [0, d * r], [0, d], nfft), r); return y[:len(x)] if len(y) >= len(x) else np.pad(y, ((0, len(x) - len(y)), (0, 0)))
def para_fita(x, i0, n, e=1.4):
    u = np.linspace(0, 1, n); p = np.minimum(i0 + np.cumsum((1 - u) ** e), len(x) - 2); i = p.astype(int); f = (p - i)[:, None]; return (x[i] * (1 - f) + x[i + 1] * f) * (1 - u ** 3)[:, None]

# ------------------------------------------------------------ medida e dinâmica
def _k():                                                                                   # curva K da norma BS.1770 em 48 kHz
    return (([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585]), ([1., -2., 1.], [1, -1.99004745483398, .99007225036621]))
def ouvido(x):
    for b, a in _k(): x = lfilter(b, a, x, axis=0)
    return x
def lufs(x, ativo=False):
    q = (ouvido(est(x)) ** 2).sum(1); n, h = int(.4 * SR), int(.1 * SR)
    if len(q) < n: return -.691 + 10 * np.log10(q.mean() + 1e-12)
    c = np.concatenate([[0], np.cumsum(q)]); i = np.arange(0, len(q) - n + 1, h); p = (c[i + n] - c[i]) / n; L = -.691 + 10 * np.log10(p + 1e-12); p = p[L > -70]
    if not len(p): return -120.
    g = -.691 + 10 * np.log10(p.mean()) - (6 if ativo else 10); return -.691 + 10 * np.log10(p[-.691 + 10 * np.log10(p) > g].mean())
def comprime(x, lim=-20., razao=3., ataque=.005, solta=.12):
    H = 48; n = len(x) // H + 1; p = np.pad(np.abs(est(x)).max(1), (0, n * H - len(x))).reshape(n, H).max(1); ka, ks = np.exp(-H / SR / ataque), np.exp(-H / SR / solta); e = np.zeros(n); v = 0.
    for i, q in enumerate(p): v = q + (v - q) * (ka if q > v else ks); e[i] = v
    g = np.minimum(0, (lim - 20 * np.log10(e + 1e-9)) * (1 - 1 / razao)); return est(x) * db(np.interp(np.arange(len(x)), np.arange(n) * H + H / 2, g))[:, None]
def limita(x, teto=-1., olha=.004, solta=.07):
    """limitador que olha para a frente, medindo o pico entre as amostras"""
    t = db(teto); p = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1); g = np.minimum(1, t / (p + 1e-9)); n = int(olha * SR); g = minimum_filter1d(g, 2 * n + 1); s = int(solta * SR) // 48; r = g[:len(g) // 48 * 48].reshape(-1, 48).min(1); e = np.zeros(len(r)); v = 1.; k = np.exp(-1 / s)
    for i, q in enumerate(r): v = min(q, q + (v - q) * k) if q < v else q + (v - q) * k; e[i] = v
    g = np.minimum(g, np.interp(np.arange(len(g)), np.arange(len(e)) * 48 + 24, e)) if len(e) else g; return x * uniform_filter1d(g, n)[:, None]
def faixas(x):
    X = np.abs(np.fft.rfft(est(x).mean(1) * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); b = [30, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]; r = np.array([10 * np.log10(X[(f >= a) & (f < c)].sum() + 1e-9) for a, c in zip(b, b[1:])]); return r - r.max()

# ------------------------------------------------------------ instrumentos (tudo sintetizado aqui, nenhum som de terceiro)
def serra(f, n, det=0.):
    f = np.broadcast_to(np.asarray(f, float), n) * 2 ** (det / 1200) / SR; ph = (np.cumsum(f) + rng.random()) % 1.; y = 2 * ph - 1; a = ph < f; y[a] -= 2 * ph[a] / f[a] - (ph[a] / f[a]) ** 2 - 1; c = ph > 1 - f; u = (ph[c] - 1) / f[c]; y[c] -= u * u + 2 * u + 1; return y
def _t(d): n = int(d * SR); return n, np.arange(n) / SR
def bumbo(tipo="seco", nota=33):
    if tipo == "hard":
        n, t = _t(.34); f = hz(nota) + 170 * np.exp(-t / .026) + 1100 * np.exp(-t / .0035); y = satura(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.55 + .45 * np.exp(-t / .05)) * 1.1 + .12, 9); y -= y.mean(); y = filt(satura(sino(sino(y, 330, 6, 1.1), 1500, 4) * .8, 3), 5200); y = .74 * norma(y) + .62 * np.sin(2 * np.pi * np.cumsum(hz(nota) + 120 * np.exp(-t / .03)) / SR) * np.exp(-t / .3); return fade(norma(y) + filt(rng.standard_normal(n), 2200, "high") * np.exp(-t / .0035) * .25, .0003, .035)
    f0, q, dr, cl, d, dec = dict(seco=(50, 120, 2.2, .25, .4, .13), grave=(47, 150, 3.2, .35, .5, .17), quatro=(49, 190, 2.4, .5, .42, .16), macio=(52, 70, 1.4, .08, .4, .12), curto=(56, 180, 2.8, .5, .22, .07), sujo=(48, 170, 6., .4, .5, .18))[tipo]
    n, t = _t(d); f = f0 + q * np.exp(-t / .03) + 600 * np.exp(-t / .004) * min(1, cl * 2); x = satura(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec), dr); return fade(norma(x + filt(rng.standard_normal(n), 2500, "high") * np.exp(-t / .004) * cl), .0003, .05)
def caixa(tipo="caixa"):
    n, t = _t(.5); e = lambda q: np.exp(-t / q)[:, None]
    def r(w=.3): c = rng.standard_normal(n)[:, None]; return (c + w * rng.standard_normal((n, 2))) / np.sqrt(1 + w * w)
    if tipo == "aro": return fade(norma(est(np.sin(2 * np.pi * 1720 * t) * np.exp(-t / .012) + .6 * np.sin(2 * np.pi * 830 * t) * np.exp(-t / .02)) + filt(r(), 3000, "high") * e(.005) * .3), .0003, .05)
    p = sum(np.where(t >= o, 1, 0) * np.exp(-np.maximum(0, t - o) / .006) for o in (0, .011, .021)); pal = filt(filt(r(.6), [900, 3400], "band") * p[:, None] + filt(r(.8), [1100, 6000], "band") * e(.07) * .35, 400, "high")
    if tipo == "palma": return fade(norma(pal), .0003, .1)
    q, g = (.06, .7) if tipo == "macia" else (.11, 1.); c = filt(filt(r(), 900, "high"), 9500 if g == 1 else 5200) * e(q); tom = np.sin(2 * np.pi * np.cumsum(180 + 140 * np.exp(-t / .012)) / SR) * np.exp(-t / .07); return fade(norma(satura(c * .5 * g + tom[:, None] * .9 + pal * .5, 1.6)), .0003, .1)
def chimbal(d=.035, o=7500):
    n, t = _t(max(.12, d * 5)); x = sum(np.sign(np.sin(2 * np.pi * f * t + rng.random() * 6)) for f in (3187, 4411, 5333, 6211, 7907, 9101)); return fade(norma(filt(x * .12 + rng.standard_normal(n) * .6, o, "high", 4) * np.exp(-t / d)), .0003, .03)
def percussao(tipo="conga", m=58):
    n, t = _t(.3); f = hz(m) * (1 + (.5 if tipo == "conga" else .05) * np.exp(-t / .012)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.09 if tipo == "conga" else .05))
    if tipo == "sino": x = .6 * np.sign(np.sin(2 * np.pi * 562 * t)) * np.exp(-t / .07) + .6 * np.sign(np.sin(2 * np.pi * 845 * t)) * np.exp(-t / .1); x = filt(x, [500, 4500], "band")
    return fade(norma(x + filt(rng.standard_normal(n), 1800, "high") * np.exp(-t / .004) * .3), .0003, .03)
def baixo(tipo, m, d, de=None):
    n, t = _t(max(.03, d))
    if tipo in ("808", "sujo"):
        f = np.full(n, float(hz(m))) if de is None else hz(m) * 2 ** ((de - m) / 12 * np.exp(-t / .045)); x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t / .016))) / SR) * np.exp(-t / (max(d, .2) * .9)); y = satura(x * 1.2, 4.2 if tipo == "808" else 7); y = .62 * y + .5 * filt(satura(y + .25 * x * x, 7), [95, 2200], "band")
    elif tipo == "reese": y = sum(serra(hz(m), n, q) + .6 * serra(hz(m + 12), n, -q) for q in (-22, -7, 9, 21)) / 5; y = .6 * satura(varre(y, 350 + 500 * (1 + np.sin(2 * np.pi * t * 1.7)), 2)[:, 0], 2.2) + .7 * np.sin(2 * np.pi * hz(m) * t)
    elif tipo == "acido": y = satura(varre(serra(hz(m + 12), n), 250 + 2600 * np.exp(-t / .09), 4)[:, 0] * 1.5, 3) * np.exp(-t / .22) + .5 * np.sin(2 * np.pi * hz(m) * t)
    elif tipo == "serra": y = filt(satura((serra(hz(m), n, -7) + .8 * serra(hz(m + 12), n, 7)) / 2, 2.4), 1300)
    else: y = np.sin(2 * np.pi * hz(m) * t) + .28 * np.sin(4 * np.pi * hz(m) * t) + .1 * np.sin(6 * np.pi * hz(m) * t)          # redondo
    return fade(norma(y), .003, min(.05, d * .3))
def acorde(tipo, notas, d):
    n, t = _t(d); x = np.zeros((n, 2))
    for j, m in enumerate(notas):
        f = float(hz(m))
        if tipo == "piano":                                                                   # elétrico, por FM
            e = np.exp(-t / 1.3); y = np.sin(2 * np.pi * f * t + (1.4 * np.exp(-t / .35)) * np.sin(2 * np.pi * f * t) + .5 * np.exp(-t / .06) * np.sin(2 * np.pi * 14 * f * t)) * e; x += est(y * .5) * np.stack([1 + .15 * np.sin(2 * np.pi * 4.6 * t), 1 - .15 * np.sin(2 * np.pi * 4.6 * t)], 1)
        else:
            for k, q in enumerate((-13, -6, 5, 12)): y = serra(f, n, q); x[:, k % 2] += y * .5; x[:, 1 - k % 2] += y * .22
    if tipo == "tapete": x = varre(x, 500 + 900 * np.sin(np.linspace(0, np.pi, 64)), 2) * np.minimum(1, t / .35)[:, None]; return fade(norma(x), .02, .25)
    if tipo == "estocada": x = varre(x, 500 + 5500 * np.exp(-t / .12), 2) * np.exp(-t / .22)[:, None]
    if tipo == "parede": x = filt(satura(x / 4, 1.8), 9000) * np.exp(-t / max(.6, d * 2))[:, None]
    if tipo == "dedilhado": x = varre(x, 300 + 3800 * np.exp(-t / .1), 3) * np.exp(-t / .25)[:, None]
    return fade(norma(x), .002, .03)
def impacto(m=28, d=3.):
    n, t = _t(d); s = satura(np.sin(2 * np.pi * np.cumsum(hz(m) * .9 + 95 * np.exp(-t / .09)) / SR) * np.exp(-t / .7), 2.6); r = rng.standard_normal((n, 2)); return norma(satura(est(s) + filt(r, 1400) * np.exp(-t / .16)[:, None] * 1.4 + filt(r, [1200, 7000], "band") * np.exp(-t / .5)[:, None] * .3, 1.6))
def subida(d, tom=45, forte=True):
    n = int(d * SR); u = np.linspace(0, 1, n); x = rng.standard_normal((n, 2)); fc = 250 * 34 ** (u ** 1.4); y = norma(varre(x, fc, 3) - .9 * varre(x, fc * .35, 2)) * (u ** 2)[:, None]
    if forte: y += varre(sum(serra(hz(tom) * 2 ** (2 * u ** 1.6), n, q) for q in (-9, 0, 9)) / 6, 300 + 4200 * u ** 2, 2) * (u ** 1.8)[:, None] * .5
    return fade(norma(y), .05, .006)

# ------------------------------------------------------------ equilíbrio de graves e agudos
BANDAS = [30, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]
# média de músicas comerciais mixadas (pop, eletrônica, rock e hip-hop), em dB de cada oitava em relação ao total
CURVA = [-5.0, -7.0, -9.9, -9.8, -11.2, -12.7, -14.7, -16.6, -18.0]
def bandas(x):
    m = est(x).mean(1); X = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); b = np.array([X[(f >= a) & (f < c)].sum() for a, c in zip(BANDAS, BANDAS[1:])]) + 1e-12
    return 10 * np.log10(b / b.sum())
def grave_shelf(x, f, g):
    """prateleira de graves (RBJ)"""
    A, w = 10 ** (g / 40), 2 * np.pi * f / SR; al = np.sin(w) / 2 * np.sqrt(2); c = np.cos(w); r = 2 * np.sqrt(A) * al
    b = [A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)]; a = [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
def _eq(x, ganhos):
    """o grave (até 120 Hz) muda junto, numa prateleira; do 120 para cima, um sino largo por oitava"""
    if abs(ganhos[0]) > .05: x = grave_shelf(x, 110, ganhos[0])
    for (a, c), g in list(zip(zip(BANDAS, BANDAS[1:]), ganhos))[3:]:
        if abs(g) > .05: x = sino(x, np.sqrt(a * c), g, .9)
    return x
def equilibra(x, trechos, ajuste=None, forca=.75, maximo=(-8., 6.)):
    """Mede o espectro médio dos trechos (os drops) e corrige a mixagem inteira em direção à curva de música mixada
    (com o ajuste do estilo). Devolve o som corrigido e os ganhos usados por oitava. Só corrige o que passa de 1 dB."""
    ref = np.concatenate([est(x)[a:b] for a, b in trechos if b - a > SR]) if any(b - a > SR for a, b in trechos) else est(x)
    alvo = np.array(CURVA) + np.array(ajuste if ajuste is not None else [0] * 9); g = np.zeros(9); r = ref[::2] if len(ref) > 60 * SR else ref
    w = 10 ** (np.array(CURVA[:3]) / 10)
    for _ in range(5):
        d = alvo - bandas(_eq(r, g)); d -= np.median(d)
        d[:3] = np.average(d[:3], weights=w)                                                                                             # o grave inteiro anda junto
        d[3:] = np.convolve(np.pad(d[3:], 1, mode="edge"), [.25, .5, .25], "valid")                                                       # sem dente entre oitavas vizinhas
        d[np.abs(d) < .75] = 0; g = np.clip(g + forca * d, -6., 4.5); g[:3] = np.clip(g[:3], -4.5, 3.)
    return _eq(x, g), [round(float(v), 1) for v in g]
def celular(x):
    """como soa no alto-falante de um celular: quase nada abaixo de 400 Hz, um pico perto de 2,5 kHz"""
    y = filt(filt(est(x), 420, "high", 4), 13000, o=2); return sino(y, 2500, 3, .9)

# ------------------------------------------------------------ sons gravados (pasta sons/, todos CC0: podem ir num produto pago)
SONS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sons"); _KIT = None; _AM = {}
def kit():
    global _KIT
    if _KIT is None: p = os.path.join(SONS, "kit.json"); _KIT = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    return _KIT
def tem(cat, var): return bool(var) and bool(kit().get(cat, {}).get(var))
def amostras(cat, var):
    """as gravações de um som do kit (várias batidas do mesmo golpe, para não soar repetido), em estéreo a 48 kHz, com a nota quando tem"""
    if (cat, var) not in _AM:
        import soundfile as sf; L = []
        for s in kit().get(cat, {}).get(var, []):
            x, sr = sf.read(os.path.join(SONS, s["arquivo"]), always_2d=True, dtype="float64"); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
            if sr != SR: x = resample_poly(x, SR, sr, axis=0)
            L.append((x, s.get("nota")))
        _AM[(cat, var)] = L
    return _AM[(cat, var)]
def afinado(x, n0, alvo, d=None, de=None, solto=.03):
    """toca a gravação em outra nota, como um sampler (mais rápido = mais agudo). Com `de`, desliza de `de` até `alvo` (o 808 que escorrega)"""
    x = est(x); n = int((d if d else len(x) / SR * 2 ** ((n0 - alvo) / 12)) * SR); t = np.arange(n) / SR
    s = np.full(n, float(alvo - n0)) + ((de - alvo) * np.exp(-t / .045) if de is not None else 0.); p = np.cumsum(2 ** (s / 12)) - 2 ** (s[0] / 12) if n else np.zeros(0)
    y = np.stack([np.interp(p, np.arange(len(x)), x[:, c], right=0.) for c in (0, 1)], 1)
    f = min(n // 2, int(solto * SR))
    if f > 0: y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y
# rev 736a9a0d8b
