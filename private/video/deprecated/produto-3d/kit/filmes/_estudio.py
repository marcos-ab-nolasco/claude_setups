# SPDX-License-Identifier: GPL-3.0-or-later
"""Os três produtos num dos estúdios prontos (variável ESTUDIO). Quatro destas fotos formam references/estudios.jpg."""
from estudio import *
from modelos import frasco, lata, lente
FILME = dict(dur=1, fps=30)
E = os.environ.get('ESTUDIO', 'preto')


def monta(c):
    f, a, l = frasco.faz(), lata.faz(), lente.faz(); poe(f.g, -66, -14, 0, gz=18); poe(a.g, 10, 26, 0, gz=-6); poe(l.g, 62, -30, 31, gx=78, gz=-24); R = 104
    ch = chao('espelho', 0, c='#040405', rug=.2) if E in ('preto', 'noite') else chao('infinito', 0, c='#d9cdbb' if E == 'janela' else None, tam=9000); L = estudio(E, R, (0, 0, 60))
    if E in ('preto', 'noite'): [nao_ilumina(L[n], ch) for n in ('esq', 'dir', 'frente')]


def quadro(c, t): c.cam.orbita((2, 0, 66), c.cam.cabe(96, 70, 1.), 4, 9, lente=70, f=14)
