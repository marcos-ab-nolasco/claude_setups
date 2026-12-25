# SPDX-License-Identifier: GPL-3.0-or-later
"""PRODUTO. Troque esta linha pelo que o produto é. Começa como uma garrafa térmica só para você ver funcionando: apague e desenhe o seu."""
from types import SimpleNamespace
from estudio import *

# FICHA em milímetros. Escreva o que foi MEDIDO e o que é CHUTE: é daqui que sai a proporção certa.
ALT, R = 226., 35.                    # altura total e raio do corpo
ESCALA_RAIO = math.hypot(ALT / 2, R)  # raio da bola que envolve o produto: a luz e a câmera usam isto


def faz(pai=None, nome='ROTULO', cor='#3a6353'):
    """monta tudo e devolve as partes pelo nome: é o que o filme anima"""
    P = grupo('PRODUTO', pai); p = SimpleNamespace(g=P); pintura = plastico(cor, .46, .9, 0.); aco = escovado((.60, .60, .61), .22)
    # corpo: um perfil girado. (raio, altura, raio do canto)
    p.corpo = torno('corpo', cantos([(0, 2), (30, 2, 2), (R, 6, 3), (R, 168, 16), (25.5, 186, 5), (25.5, 190, .4), (0, 190)], 10, False), pintura, P, fecha=False)
    torno('base', cantos([(0, 0), (R - 1.2, 0, 1.6), (R + .8, 3, 1.6), (R + .8, 15, 1.2), (R - .4, 15.4)], 8, False), silicone('#1b1c1f'), P, fecha=False)
    anel('gargalo', 20, 24, 188, 198, aco, P, ch=.5)
    # tampa: sobe e desce no filme
    p.tampa = T = grupo('tampa', P); serrilha('tampa_pega', 26.4, 193, 214, 64, .8, plastico('#1c1d20', .4), T, ri=20)
    torno('tampa_topo', cantos([(0, 214), (25.6, 214, .5), (25.6, 222, 4), (17, ALT, 3), (0, ALT)], 8, False), plastico('#1c1d20', .4), T, fecha=False); anel('tampa_aro', 25.2, 26.9, 190.6, 192.8, aco, T, ch=.35)
    # gravação: letra de verdade, em pé no corpo
    texto('marca', nome, 13, tinta('#f2f3ee', .12), P, no_cilindro_em_pe(R, 34, -90 + math.degrees(6.5 / R)), alinha='esquerda', espaco=1.03)
    texto('dado', '750 ml', 3, tinta('#f2f3ee', .12), P, no_cilindro(R, 24, -90 + math.degrees(2 / R)), espaco=1.06)
    return p
