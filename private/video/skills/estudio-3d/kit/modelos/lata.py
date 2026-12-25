# SPDX-License-Identifier: GPL-3.0-or-later
"""Lata de bebida gelada. Produto com RÓTULO e gotas: o que vende é o frio.
Serve de modelo para: garrafa, squeeze, tubo, spray, vela, qualquer corpo redondo com arte em volta."""
from types import SimpleNamespace
from estudio import *

PERFIL = [(0, 8.2), (12, 6.4), (19.5, 2.2, 1.4), (22.6, 0, .9), (24.4, .4, .6), (25.6, 5.2, 3.), (29, 12.5, 6.), (29, 131.5, 9.), (25.9, 146.2, 3.4), (25.9, 149, .5), (27.3, 149.6, .5), (27.3, 151.6, .7), (26, 151.8, .5)]


def raio(z):
    """raio do corpo na altura z (para assentar gota e rótulo)"""
    P = cantos(PERFIL, 8, False)[10:]; return next((entre(a[0], b[0], (z - a[1]) / ((b[1] - a[1]) or 1)) for a, b in zip(P, P[1:]) if a[1] <= z <= b[1]), 29.)


def faz(pai=None, nome='PROMPT', cor_='#1034F2', arte=None, n_gotas=1500, semente=5):
    """arte = png que dá a volta inteira (182 x 119 mm); sem ela, cor lisa com o nome em pé"""
    C = grupo('lata', pai); p = SimpleNamespace(g=C); al = metal((.80, .81, .82), .22, 'jateado', uso=.15); corpo = metal(cor_, .27, 'jateado', uso=.15).copy(); b = next(n for n in corpo.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .12
    P = cantos(PERFIL, 8, False); z0, z1 = 8., 144.6; p.corpo = torno('la_corpo', P, al, C, 220, False, mats=[al, corpo], qual=lambda i: 1 if z0 < P[i][1] < z1 and P[i][0] > 25 else 0)
    if arte: rotulo('la_arte', 29, 12.5, 131.5, arte, C, metal_=.8, rug=.3, verniz=.6)
    # tampa: prato, dobra e anel de abrir
    torno('la_tampa', cantos([(26, 151.8), (25.2, 151.4, .4), (24.2, 144.9, .8), (22.9, 144.5, .5), (22.2, 146.9, .7), (0, 146.9)], 6, False), al, C, fecha=False); torno('la_risco', cantos([(19.6, 146.8), (19.9, 147.3, .3), (20.4, 147.3, .3), (20.7, 146.8)], 3, False), al, C, fecha=False)
    boca = [(x, y) for x, y in elipse(8.4, 6.4, 60)]; o = chapa('la_boca', boca, 0, .28, al, C, .2); poe(o, 0, -10.4, 146.85); t = p.anel = grupo('la_anel', C, (0, -1, 147.4)); o = moldura('la_lacre', desloca(ret(13.4, 22, 6.4), 0), [(x, y + 4.6) for x, y in ret(8.2, 8.4, 3.8)], 0, 1., al, t, .42); poe(o, 0, 2.2, .1); cilindro('la_rebite', 2.1, 0, 1.75, al, t, .5)
    br = tinta('#ffffff', .22, .42); texto('la_nome', nome, 23, br, C, no_cilindro_em_pe(29, 17, -90 + math.degrees(11.5 / 29), .05), alinha='esquerda', espaco=1.02); texto('la_ml', '355 ml', 2.6, br, C, no_cilindro(29, 17, -90 + 33, .05), espaco=1.1)
    if n_gotas:
        def onde(u, v): z = 3 + 143 * v; a = TAU * u; r = raio(z); d = raio(z + .3) - raio(z - .3); n = (math.cos(a), math.sin(a), -d / .6); return (r * math.cos(a), r * math.sin(a), z), n
        p.gotas = gotas('la_gotas', onde, n_gotas, (.28, 2.5), 'agua', C, semente, .9)
    return p
