# SPDX-License-Identifier: GPL-3.0-or-later
"""Tempo e movimento. Tudo aqui é função de t (segundos): o mesmo t dá sempre o mesmo quadro."""
import math

TAU = math.tau


def limita(x, a=0., b=1.): return a if x < a else b if x > b else x
def entre(a, b, k):
    """mistura dois números, pontos ou cores: k = 0 dá a, k = 1 dá b"""
    return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k


CURVAS = dict(
    linear=lambda x: x,
    suave=lambda x: x * x * (3 - 2 * x),
    macia=lambda x: x * x * x * (x * (x * 6 - 15) + 10),                 # sai e chega parada: a padrão
    entra=lambda x: x * x * x,
    sai=lambda x: 1 - (1 - x) ** 3,
    chega=lambda x: 1 - (1 - x) ** 5,                                   # rápida no começo, assenta devagar
    expo=lambda x: 1. if x >= 1 else 1 - 2 ** (-10 * x),
    passa=lambda x: 1 + 2.1 * (x - 1) ** 3 + 1.1 * (x - 1) ** 2,         # ultrapassa um pouco e volta
)


def passo(t, a, b): return limita((t - a) / (b - a)) if b != a else float(t >= b)


def vai(t, a, b, curva='macia'):
    """0 antes de a, 1 depois de b, com a curva escolhida no meio"""
    return (CURVAS[curva] if isinstance(curva, str) else curva)(passo(t, a, b))


def pulso(t, t0, sobe=.06, desce=.5):
    """acende em t0 e apaga devagar: 0 → 1 → 0"""
    return 0. if t < t0 else vai(t, t0, t0 + sobe, 'sai') if t < t0 + sobe else 1 - vai(t, t0 + sobe, t0 + sobe + desce, 'sai')


def mola(t, t0, freq=2.4, amort=.5):
    """0 → 1 como uma mola solta em t0 (freq em Hz; amort 1 = não passa do ponto)"""
    if t <= t0: return 0.
    w, s = freq * TAU, t - t0
    if amort >= 1: return 1 - (1 + w * s) * math.exp(-w * s)
    d = w * math.sqrt(1 - amort * amort)
    return 1 - math.exp(-amort * w * s) * (math.cos(d * s) + amort * w / d * math.sin(d * s))


def _pchip(xs, ys, x):
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = max(j for j in range(n - 1) if xs[j] <= x); u = (x - xs[i]) / h[i]
    return (2 * u**3 - 3 * u**2 + 1) * ys[i] + (u**3 - 2 * u**2 + u) * h[i] * m[i] + (-2 * u**3 + 3 * u**2) * ys[i + 1] + (u**3 - u**2) * h[i] * m[i + 1]


def kf(t, *chaves):
    """trilha que passa por todas as chaves (tempo, valor) sem ultrapassar e sem tranco. O valor pode ser número ou ponto (x, y, z)."""
    xs = [float(c[0]) for c in chaves]; v = chaves[0][1]
    if isinstance(v, (tuple, list)): return tuple(_pchip(xs, [float(c[1][k]) for c in chaves], t) for k in range(len(v)))
    return _pchip(xs, [float(c[1]) for c in chaves], t)


def kfz(t, *chaves):
    """igual a kf, para distância e zoom: anda em proporção (de 2 a 4 leva o mesmo tempo que de 4 a 8)"""
    return math.exp(kf(t, *[(a, math.log(b)) for a, b in chaves]))


def rnd(i, s=0):
    """sorteio fixo entre 0 e 1: o mesmo i dá sempre o mesmo número"""
    x = math.sin(i * 127.1 + s * 311.7 + 74.7) * 43758.5453; return x - math.floor(x)


def ruido(t, s=0):
    """vaivém macio entre -1 e 1, sem repetição visível"""
    i = math.floor(t); f = t - i; f = f * f * f * (f * (f * 6 - 15) + 10); return 2 * (rnd(i, s) * (1 - f) + rnd(i + 1, s) * f) - 1


def flutua(t, s=0, amp=1., freq=.25):
    """o que está "parado" deriva um tico: some com a cara de imagem congelada"""
    return amp * (math.sin(TAU * freq * t + s * 2.1) * .7 + math.sin(TAU * freq * .61 * t + s * 4.7) * .3)
