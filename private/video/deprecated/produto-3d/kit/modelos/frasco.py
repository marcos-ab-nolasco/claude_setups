# SPDX-License-Identifier: GPL-3.0-or-later
"""Frasco de perfume. Produto de VIDRO com líquido: o que vende é a espessura do vidro e a luz que atravessa.
Serve de modelo para: garrafa, sérum, esmalte, vela, copo, pote de creme."""
from types import SimpleNamespace
from estudio import *


def faz(pai=None, nome='LUZ', linha='eau de parfum   50 ml', cor_liquido='#cfdaff', tampa=None):
    F = grupo('frasco', pai); p = SimpleNamespace(g=F); fora, dentro = ret(50, 31, 7.5, 12), ret(39, 20, 4.6, 12); aco_ = escovado((.60, .60, .61), .2)
    p.vidro = recipiente('fr_vidro', fora, dentro, 62, 11, (5.6, 7.6), 6, 'vidro', F, 3.2, 3.4, 4.5)
    p.liquido = conteudo('fr_liquido', dentro, 11, 45, liquido(cor_liquido, 40.), F, 3.4)
    tubo('fr_cano', [(1.2 * math.sin(i / 20 * 1.9), 0, 62 - i / 20 * 48.5) for i in range(21)], 1.15, plastico('#dfe3ea', .25, 0.), F, lados=20)
    g = p.bico = grupo('fr_bico', F); anel('fr_anel', 5.8, 10.6, 62.6, 68.2, aco_, g, ch=.35); cilindro('fr_haste', 2.6, 68, 71.5, aco_, g, .2); torno('fr_botao', cantos([(0, 71.5), (5.6, 71.5, .4), (5.6, 78.5, .9), (0, 77.6)], 5, False), aco_, g, fecha=False); q = cilindro('fr_furo', .9, 0, .5, 'fosco', g, .1, 24); poe(q, 0, -5.35, 75.4, gx=90)
    p.tampa = grupo('fr_tampa', F); chapa('fr_tampa_c', ret(27, 27, 5.4, 12), 63, 92, tampa or brilhante('#0b0b0d'), p.tampa, 1.1, .5)
    tn = tinta('#ffffff', .95); y = -15.5; texto('fr_nome', nome, 6.4, tn, F, no_plano((0, y - .05, 29.4), **EM_PE), espaco=1.45); texto('fr_linha', linha, 1.35, tn, F, no_plano((0, y - .05, 25.2), **EM_PE), espaco=1.12)
    return p
