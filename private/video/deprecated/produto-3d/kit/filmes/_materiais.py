# SPDX-License-Identifier: GPL-3.0-or-later
"""Folha do catálogo: uma peça de prova por material. Gera references/materiais.jpg."""
from estudio import *
FILME = dict(dur=1, fps=30, formatos={'16x9': (1920, 1300)})
NOMES = ['aluminio', 'anodizado', 'escovado', 'titanio', 'aco', 'aco-polido', 'cromo', 'ouro',
         'latao', 'cobre', 'plastico', 'brilhante', 'borracha', 'silicone', 'laca', 'ceramica',
         'pedra', 'madeira', 'couro', 'papel', 'tecido', 'forro', 'placa', 'fosco',
         'vidro', 'lente', 'fume', 'vidro-preto', 'agua', 'lamina', 'chip', 'led']


def monta(c):
    mundo('#15161a', 1., False); C = (0, 0, 0)
    painel('topo', (-120, 420, 900), C, (900, 420), 5., borda=.7); painel('esq', (-900, 60, 420), C, (260, 900), 9., borda=.6); painel('dir', (900, 260, 380), C, (220, 900), 7., borda=.6); painel('frente', (-260, -980, 700), C, (900, 620), 2.2, borda=.8); chao('espelho', c='#17181b', rug=.42)
    for i, n in enumerate(NOMES):
        x, y = (i % 8 - 3.5) * 60, (1.5 - i // 8) * 84; m = mat(n); g = grupo('g%d' % i, em=(x, y, 0))
        if n == 'tecido': m = tecido('#4a4d56', .9, 'sarja', 'objeto')
        if n == 'forro': m = tecido('#7a6248', .7, 'tela', 'objeto')
        if n == 'led': m = led('#ffffff', 1.6)
        torno('base%d' % i, cantos([(0, 0), (17, 0, 1.5), (17, 4, 1.2), (14, 5.2, .8), (14, 6, .5), (0, 6)], 5, False), m, g, fecha=False)
        esfera('bola%d' % i, 17.5, m, g).location.z = 23.4 * U
        anel('aro%d' % i, 18.6, 20.4, 22.2, 24.6, m, g, ch=.5)
        texto('nome%d' % i, n, 4.6, tinta('#ffffff', .9), g, no_plano((0, -25, 1), (1, 0, 0), (0, .77, .64)))


def quadro(c, t): c.cam.olha((0, -1500, 1340), (0, -6, 6), lente=131)
