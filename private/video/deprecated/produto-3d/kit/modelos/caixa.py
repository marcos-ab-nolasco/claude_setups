# SPDX-License-Identifier: GPL-3.0-or-later
"""Caixa rígida com tampa e berço. EMBALAGEM: o que vende é a tampa subindo devagar e o produto encaixado.
Serve de modelo para: caixa de celular, de joia, kit, presente. Mude L, A e os encaixes."""
from types import SimpleNamespace
from estudio import *

L, A, H, ESP = 232., 184., 74., 2.6


def faz(pai=None, titulo='Luz, câmera, prompt', papel_='#2b2b2f', espuma='#0d0d0f', encaixes=None):
    """encaixes = lista de funções que devolvem o molde de cada produto (fechado); sem ela, usa os três do exemplo"""
    C = grupo('caixa', pai); p = SimpleNamespace(g=C); pp = papel(papel_, .7); es = papel(espuma, 1.6)
    p.base = grupo('cx_base', C); caixa_aberta('cx_fundo', L, A, H, ESP, pp, p.base, 1.4)
    berco = chapa('cx_berco', ret(L - 2 * ESP - .8, A - 2 * ESP - .8, 1.4, 6, 2), ESP + .2, 46, es, p.base, .7, .3); padrao = encaixes is None
    if padrao:
        ms = [chapa('m1', ret(53, 98, 8), 20, 80, es, None, .1), cilindro('m2', 35.4, 6, 80, es, None, .1, 120), chapa('m3', ret(61, 157, 12), 10, 80, es, None, .1)]
        for m, x in zip(ms, (-73, 0, 73)): poe(m, x, 0, 0)
    else: ms = [f() for f in encaixes]
    p.berco = fura(berco, *ms); p.tampa = grupo('cx_tampa', C); o = caixa_aberta('cx_tampa_c', L + 2.4, A + 2.4, 58, 2.2, pp, p.tampa, 1.6, forro=papel('#0a0a0b'), vira=True); o.location.z = (H + 2.6 - 58) * U
    texto('cx_titulo', titulo, 10.5, tinta('#f5f5f3', .1), p.tampa, no_plano((0, -4.6, H + 2.65)), espaco=1.); return p


LUGAR = dict(frasco=(-73, -46, 36, -90, 0, 0), lente=(0, 0, 10.8, 0, 0, 0), lata=(73, -76, 39.3, -90, 0, 0))       # x, y, z, giros: onde cada produto do exemplo encaixa, deitado de frente para cima
