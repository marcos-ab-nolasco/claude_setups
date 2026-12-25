# SPDX-License-Identifier: GPL-3.0-or-later
"""Folha das peças: tudo o que o kit sabe modelar. Gera references/pecas.jpg."""
from estudio import *
FILME = dict(dur=1, fps=30, formatos={'16x9': (1920, 1300)})


def monta(c):
    mundo('#15161a', 1., False); C = (0, 0, 0)
    painel('topo', (-120, 420, 900), C, (900, 420), 5., borda=.7); painel('esq', (-900, 60, 420), C, (260, 900), 9., borda=.6); painel('dir', (900, 260, 380), C, (220, 900), 7., borda=.6); painel('frente', (-260, -980, 700), C, (900, 620), 2.2, borda=.8); chao('espelho', c='#17181b', rug=.42)
    n = [0]
    def lugar(nome, **k):
        i = n[0]; n[0] += 1; g = grupo('L%d' % i, em=((i % 7 - 3) * 68, (1.5 - i // 7) * 88, 0)); texto('n%d' % i, nome, 4.6, tinta('#ffffff', .9), g, no_plano((0, -30, 1), (1, 0, 0), (0, .77, .64))); q = grupo('q%d' % i, g); poe(q, **k); return q
    g = lugar('torno', z=0); torno('a', cantos([(0, 0), (16, 0, 1), (16, 6, 1), (9, 9, 2), (9, 22, 2), (13, 28, 1.5), (13, 32, 1), (0, 32)], 6, False), 'aluminio', g, fecha=False)
    g = lugar('anel', z=0); anel('b', 14, 20, 0, 9, 'titanio', g, ch=.8); anel('b2', 9, 12.5, 0, 14, 'latao', g, ch=.6)
    g = lugar('serrilha', z=0); serrilha('c', 20, 0, 13, 72, .9, 'anodizado', g); serrilha('c2', 15, 13, 24, 64, .7, 'aco', g, 'diamante')
    g = lugar('chapa', z=0); chapa('d', ret(44, 30, 8), 0, 8, 'anodizado', g, 2.2, 1.2); chapa('d2', circulo(9, 64), 8, 9.2, 'vidro-preto', g, .5)
    g = lugar('chapa(dobra)', z=0); chapa('e', ret(50, 30, 6), 0, 5, 'titanio', g, 1.2, dobra=26); g.location.z = .1
    g = lugar('moldura', z=0); moldura('f', ret(40, 40, 11), ret(34, 34, 8.5), 0, 6, 'aco', g, .9); tela_acesa('f2', 33.6, 33.6, 8.3, None, g, 5, .5, '#9fb6ff')
    g = lugar('engrenagem', z=0); engrenagem('h', 24, 1.2, 4, 3.2, 'latao', g); o = engrenagem('h2', 12, 1.2, 4, 2.2, 'aco', g); poe(o, 21.6, 0, 0, gz=15)
    g = lugar('parafuso', z=0); [poe(parafuso('i%d' % k, 13, 'aco', g, t), (k - 1) * 16, 0, 0) for k, t in enumerate(('allen', 'cruz', 'fenda'))]
    g = lugar('mola_fio', z=1.2); mola_fio('j', 9, 28, 7, 2.2, 'aco', g)
    g = lugar('tubo', z=3); tubo('k', [(18 * math.cos(a) * (1 - a / 16), 18 * math.sin(a) * (1 - a / 16), a * 2.1) for a in [i * .12 for i in range(110)]], 2.1, 'cobre', g)
    g = lugar('vidro_lente', z=14, gx=62); vidro_lente('l', 17, 34, 60, 8, 'lente', g, 'fosco')
    g = lugar('iris', z=14, gx=48); i = iris('m', 12, 20, 9, pai=g); i.abre(.45); anel('m2', 20, 23, -1.4, 2.4, 'anodizado', g, ch=.5)
    cam = Caminho(elipse(17, 13), True); g = lugar('fita + costura', z=17); L = fita('o', cam, 20, 2.2, 'tecido', g); [costura('o%d' % k, cam, s * 8.4, 2.2, pai=g) for k, s in enumerate((-1, 1))]
    g = lugar('texto', z=9, gx=70); texto('p', 'Aa', 18, 'ouro', g, esp=4)
    g = lugar('placa_eletronica', z=2, gx=18); placa_eletronica('r', ret(48, 34, 4), [(-8, 3, 14, 14, 1.4), (11, 6, 8, 8, 1.1), (10, -8, 10, 6, 1.)], g, 80)
    g = lugar('bobina', z=3, gx=24); bobina('s', 42, 32, 10, 12, .8, 1., 'cobre', g)
    g = lugar('no_cilindro', z=0); torno('t', cantos([(14, 0, .6), (19, 0, .6), (19, 16, .8), (14, 16, .8)], 5), 'anodizado', g); texto('t1', '50 mm  1:1.4', 4, 'tinta-branca', g, no_cilindro(19, 6))
    g = lugar('na_face', z=8, gx=40); torno('u', cantos([(11, 0, .5), (21, 0, .5), (21, 5, .6), (11, 5, .6)], 5), 'anodizado', g); texto('u1', 'LUZ, CÂMERA, PROMPT', 3.6, 'tinta-branca', g, na_face(15, 5, 90))
    g = lugar('em_volta', z=0); anel('v', 8, 22, 0, 3, 'aluminio', g, ch=.5); em_volta(parafuso('v1', 5, 'aco', g), 8, 15, 3)
    g = lugar('raio_x', z=14, gx=62, gz=0); p = grupo('rx', g); serrilha('w', 20, -6, 6, 60, .9, 'anodizado', p); engrenagem('w2', 18, 1.4, 5, 3, 'latao', p); anel('w3', 4, 18, -5, -3, 'aco', p); raio_x(p, p, 'x').pos(0)
    g = lugar('corte', z=0); p = grupo('ct', g); torno('y', cantos([(8, 0, .6), (20, 0, .6), (20, 22, 1), (15, 22, .6), (15, 5, .6), (8, 5, .6)], 5), 'anodizado', p); torno('y2', cantos([(9, 6, .5), (14.5, 6, .5), (14.5, 20, .5), (9, 20, .5)], 4), 'latao', p); corte(p, p, 'y').pos(0)

    g = lugar('recipiente + líquido', z=0); d = ret(24, 15, 4, 10); recipiente('z', ret(32, 23, 6, 10), d, 30, 6, (4, 6), 5, 'vidro', g, 2.4, 2.4, 3.4); conteudo('z2', d, 6, 21, liquido('#ff9a3c', 14), g, 2.4)
    import numpy as np; from estudio.materiais import _salva; H, W = 256, 1024; A = np.ones((H, W, 3), np.float32) * np.array([.02, .02, .025]); yy, xx = np.mgrid[0:H, 0:W]; A[((xx + yy) // 64 % 2 == 0) & (yy > 60) & (yy < 196)] = (.9, .9, .88); arte = _salva(A, 'arte_exemplo.png')
    g = lugar('rotulo', z=0); torno('r0', cantos([(0, 0), (16, 0, 2), (16, 30, 3), (11, 33, 2), (0, 33)], 6, False), 'aluminio', g, fecha=False); rotulo('r1', 16, 4, 26, arte, g, rug=.35, verniz=.5)
    g = lugar('gotas', z=0); torno('go', cantos([(0, 0), (17, 0, 3), (17, 32, 3), (0, 32)], 8, False), laca('#12306e'), g, fecha=False); gotas('go1', lambda u, v: ((17 * math.cos(TAU * u), 17 * math.sin(TAU * u), 4 + 24 * v), (math.cos(TAU * u), math.sin(TAU * u), 0)), 420, (.7, 2.6), 'agua', g, altura=.6)
    g = lugar('caixa_aberta', z=0, gz=22); caixa_aberta('cx', 40, 34, 16, 1.6, papel('#d9d4c8'), g); o = caixa_aberta('cx2', 42, 36, 10, 1.6, papel('#3b3c40'), g, vira=True); poe(o, 4, 8, 15, gx=-8)
    g = lugar('fura', z=0, gz=24); o = caixa('fu', 40, 28, 18, 'aluminio', g, 4, 1.2); a = cilindro('fm1', 6, -2, 24, 'aco', None, .1, 64); b = chapa('fm2', ret(14, 5, 2.4), 0, 40, 'aco', None, .1); poe(a, -9, 0, 0); poe(b, 10, 0, 9, gx=90); fura(o, a, b)
    g = lugar('nasce', z=0); p = grupo('na', g); torno('n0', cantos([(0, 0), (15, 0, 2), (15, 20, 3), (8, 30, 3), (8, 36, 1), (0, 36)], 8, False), 'latao', p, fecha=False); nasce(p, p).pos(21)


def quadro(c, t): c.cam.olha((0, -1500, 1340), (0, -8, 6), lente=122)
