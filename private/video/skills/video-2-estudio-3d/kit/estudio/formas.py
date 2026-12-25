# SPDX-License-Identifier: GPL-3.0-or-later
"""Contornos e caminhos em milímetros. Não dependem do Blender: são listas de pontos."""
import math
from .tempo import TAU, limita, entre


def arco(cx, cy, r, a0, a1, n=8): return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def circulo(r, n=128): return [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]
def elipse(a, b, n=180): return [(a * math.cos(TAU * i / n), b * math.sin(TAU * i / n)) for i in range(n)]


def ret(l, a, r, n=10, e=2.35):
    """retângulo de cantos arredondados com curvatura contínua (o canto "de celular"); e = 2 dá o canto circular comum"""
    r = min(r, l / 2 - 1e-4, a / 2 - 1e-4); k = 2 / e; P = []
    for cx, cy, a0 in ((l / 2 - r, a / 2 - r, 0), (-l / 2 + r, a / 2 - r, math.pi / 2), (-l / 2 + r, -a / 2 + r, math.pi), (l / 2 - r, -a / 2 + r, 1.5 * math.pi)):
        for i in range(n + 1):
            c, s = math.cos(a0 + math.pi / 2 * i / n), math.sin(a0 + math.pi / 2 * i / n)
            P.append((cx + r * math.copysign(abs(c) ** k, c), cy + r * math.copysign(abs(s) ** k, s)))
    return P


def cantos(pts, n=5, fecha=True):
    """polígono com raio em cada canto: [(x, y), (x, y, raio), ...]. É como se desenha o perfil de uma peça torneada."""
    R = []; N = len(pts)
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0.
        if r <= 0 or (not fecha and i in (0, N - 1)): R.append((p[0], p[1])); continue
        a, b = pts[i - 1], pts[(i + 1) % N]; u, v = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        if lu < 1e-6 or lv < 1e-6: R.append((p[0], p[1])); continue
        u, v = (u[0] / lu, u[1] / lu), (v[0] / lv, v[1] / lv); cosa = limita(u[0] * v[0] + u[1] * v[1], -1, 1); meio = math.acos(cosa) / 2
        if meio < 1e-3 or abs(meio - math.pi / 2) < 1e-3: R.append((p[0], p[1])); continue
        d = min(r / math.tan(meio), lu * .499, lv * .499); r = d * math.tan(meio); h = r / math.sin(meio); bx, by = u[0] + v[0], u[1] + v[1]; lb = math.hypot(bx, by)
        cx, cy = p[0] + bx / lb * h, p[1] + by / lb * h; a0 = math.atan2(p[1] + u[1] * d - cy, p[0] + u[0] * d - cx); a1 = math.atan2(p[1] + v[1] * d - cy, p[0] + v[0] * d - cx); da = (a1 - a0 + math.pi) % TAU - math.pi
        R += [(cx + r * math.cos(a0 + da * k / n), cy + r * math.sin(a0 + da * k / n)) for k in range(n + 1)]
    return R


def desloca(P, d):
    """engorda (d > 0) ou encolhe (d < 0) um contorno fechado, sempre pela normal"""
    n = len(P); area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); sg = 1 if area > 0 else -1; R = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; e, f = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1]); le, lf = math.hypot(*e) or 1e-9, math.hypot(*f) or 1e-9
        nx, ny = e[1] / le + f[1] / lf, -e[0] / le - f[0] / lf; l = math.hypot(nx, ny) or 1e-9; k = min(2 / l, 1.6) if l > 1e-6 else 1
        R.append((b[0] + sg * d * nx / l * k, b[1] + sg * d * ny / l * k))
    return R


class Caminho:
    """linha por onde corre uma fita, um tubo ou uma costura. em(s) devolve o ponto a s milímetros do começo, com a tangente e a normal para fora."""
    def __init__(s, pts, fecha=False, n=None):
        s.fecha = fecha; P = list(pts) + ([pts[0]] if fecha else []); S = [0.]
        for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist(a, b))
        s.comp = S[-1]; s.n = n or max(64, min(2400, int(s.comp / .35))); s.p = []; j = 0
        for k in range(s.n + 1):
            alvo = s.comp * k / s.n
            while j < len(S) - 2 and S[j + 1] < alvo: j += 1
            u = (alvo - S[j]) / ((S[j + 1] - S[j]) or 1e-9); s.p.append(entre(tuple(P[j]), tuple(P[j + 1]), limita(u)))

    def em(s, d):
        x = d / s.comp * s.n; x = x % s.n if s.fecha else limita(x, 0, s.n); i = min(int(x), s.n - 1); p = entre(s.p[i], s.p[i + 1], x - i); j = 3
        a, b = (s.p[(i - j) % s.n], s.p[(i + j) % s.n]) if s.fecha else (s.p[max(0, i - j)], s.p[min(s.n, i + j)]); l = math.dist(a, b) or 1e-9
        tg = tuple((q - w) / l for q, w in zip(b, a)); return p, tg, ((tg[1], -tg[0]) if len(p) == 2 else None)




def helice(r, altura, voltas, n=48): return [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), altura * i / (n * voltas)) for i in range(int(n * voltas) + 1)]
