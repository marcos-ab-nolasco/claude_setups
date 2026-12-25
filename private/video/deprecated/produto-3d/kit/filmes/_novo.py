# SPDX-License-Identifier: GPL-3.0-or-later
"""PRODUTO: 8 segundos, um plano só. Detalhe na sombra, a luz passa, a câmera recua, a tampa fecha, o produto posa."""
from estudio import *
from modelos import PRODUTO as modelo

FILME = dict(dur=8., fps=60, amostras=40)
A, R = modelo.ALT, modelo.ESCALA_RAIO


def monta(c):
    """roda uma vez: cria peças, luzes e chão"""
    c.p = modelo.faz(); c.ch = chao('espelho', 0, c='#030304', rug=.18); c.L = estudio('preto', R, (0, 0, A / 2))
    for n in ('esq', 'dir', 'frente'): nao_ilumina(c.L[n], c.ch)          # o chão reflete o produto, não a luz


def quadro(c, t):
    """roda em todo quadro: põe cada coisa no lugar do segundo t. Nada de sorteio nem de somar sobre o quadro anterior."""
    v = c.vertical
    # produto: gira devagar o tempo todo (nada fica congelado)
    poe(c.p.g, gz=kf(t, (0, -26), (3, 4), (8, 14)))
    if hasattr(c.p, 'tampa'): k = vai(t, 3.2, 4.8, 'macia'); poe(c.p.tampa, 0, 0, A * .42 * (1 - k), gz=-220 * (1 - k))
    # luz: um risco que atravessa no começo e depois assenta
    anda = kf(t, (0, -1.6), (1.6, .5), (3.4, 1.15), (8, .85))
    aponta(c.L['esq'], (-3.2 * R, anda * R, A * .62), (0, 0, A * .5)); acende_luz(c.L['esq'], kf(t, (0, 9), (1.2, 26), (3, 22), (8, 22)))
    acende_luz(c.L['dir'], kf(t, (0, 0), (1.6, 4), (3.4, 30), (8, 30))); acende_luz(c.L['frente'], kf(t, (0, .8), (3, 5.5), (8, 7))); acende_luz(c.L['topo'], kf(t, (0, 1), (3, 12), (8, 12)))
    # câmera: um movimento só, do detalhe até o produto inteiro
    alvo = kf(t, (0, (0, 0, A * .30)), (1.8, (0, 0, A * .52)), (4.0, (0, 0, A * .66)), (6.2, (0, 0, A * .5)), (8, (0, 0, A * .5)))
    r = kfz(t, (0, R * .30), (1.8, R * .38), (4.0, R * (.95 if v else 1.05)), (6.2, R * 1.04), (8, R * .98)); lado = 0 if v else .17 * vai(t, 4.6, 6.4)          # deitado, o produto vai para a direita e sobra lugar para o texto
    c.cam.orbita(alvo, c.cam.cabe(r, 85), kf(t, (0, -20), (4, -8), (8, 0)), kf(t, (0, 4), (4, 14), (8, 7)), lente=85, f=kfz(t, (0, 11), (4, 8), (8, 11)), desloca=(lado, 0))


# (segundo, som, ajustes): db = volume, pan = lado (-1 a 1), sala = eco. Sons disponíveis em references/render.md
SOM = [(0., 'fundo', dict(dur=8, db=-17, curva=[[0, .25], [3.2, .55], [4.8, 1], [8, .5]])),
       (.1, 'sopro', dict(dur=2.2, de=180, ate=900, db=-17, corre=1)), (3.2, 'sopro', dict(dur=1.6, de=260, ate=1300, meio=.8, db=-18)), (3.3, 'catraca', dict(dur=1.45, n=22, db=-21, pan=.1)),
       (4.8, 'encaixe', dict(db=-7)), (4.8, 'grave', dict(db=-11)), (4.85, 'nota', dict(dur=3.1, db=-14))]
