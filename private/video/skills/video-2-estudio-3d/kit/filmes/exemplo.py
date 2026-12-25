# SPDX-License-Identifier: GPL-3.0-or-later
"""Um plano só: um perfume vira lente, a lente abre e fecha, vira lata gelada, vira caixa, e a caixa mostra os três. Batida de 0,6 s (100 BPM)."""
from estudio import *
from modelos import frasco, lente, lata, caixa

FILME = dict(dur=16.8, fps=60, amostras=44, titulo='Luz, câmera, prompt')
TROCA = ((3.3, 3.95, 102), (9.3, 9.95, 158), (12.3, 13.0, 160))             # começo, fim e altura de cada transformação


def monta(c):
    c.zero = grupo('zero'); c.fr, c.le, c.la, c.cx = frasco.faz(), lente.faz(), lata.faz(), caixa.faz(); c.linha = [c.fr.g, c.le.g, c.la.g, c.cx.g]
    c.ida = [nasce(a, c.zero, some=True) for a in c.linha[:3]]; c.volta = [nasce(b, c.zero, chapado=b is not c.cx.g) for b in c.linha[1:]]                 # um some por cima enquanto o outro nasce por baixo
    c.ch = chao('espelho', 0, c='#030304', rug=.16); c.L = estudio('preto', 54, (0, 0, 44)); c.A = estudio('preto', 120, (0, 0, 46)); c.X = estudio('preto', 128, (0, 0, 40))
    c.rosto = painel('rosto', (-60, -330, 150), (0, -20, 40), (260, 200), 0., borda=.9); c.contra = painel('contra', (0, 60, 44), (0, 0, 44), (118, 132), 0., borda=1.); c.cima = painel('cima', (-130, 210, 520), (0, 0, 40), (520, 260), 0., borda=.8)
    for o in [x[n] for x in (c.L, c.A, c.X) for n in ('esq', 'dir', 'frente')] + [c.X['topo'], c.A['topo'], c.rosto, c.contra, c.cima]: nao_ilumina(o, c.ch)      # o chão só reflete o produto
    c.aro = tubo('aro_de_luz', [(54 * math.cos(a), 54 * math.sin(a), 0) for a in [TAU * i / 160 for i in range(160)]], .13, led('#ffffff', 7.).copy(), fecha=True)


def quadro(c, t):
    fr, le, la, cx = c.fr, c.le, c.la, c.cx; guardado = t >= 13.0; v = c.vertical; q = lambda deitado, em_pe: em_pe if v else deitado
    # ---- quem está em cena, e a linha de luz que transforma um no outro
    for g, (a, b) in zip(c.linha[:3], ((-1, 3.95), (3.3, 9.95), (9.3, 13.0))): mostra(g, a <= t < b or t > 13.02)          # some nos quadros em que muda de lugar: senão o borrão de movimento liga os dois
    mostra(cx.g, t > 12.3); c.aro.hide_render = True
    for i, (a, b, h) in enumerate(TROCA):
        z = -4 + (h + 8) * vai(t, a, b, 'suave'); c.ida[i].pos(-1e4 if t < a or guardado else z); c.volta[i].pos(1e4 if t >= b else z)
        if a - .02 <= t < b: c.aro.hide_render = False; poe(c.aro, 0, 0, z, tam=(2.6, 2.6, 1.) if i == 2 else (1., 1., 1.))
    # ---- 1. perfume: a tampa pousa no clique de 2,7 s
    poe(fr.g, *(caixa.LUGAR['frasco'] if guardado else (0, 0, 0, 0, 0, kf(t, (0, -34), (2.4, 4), (3.95, 16))))); poe(fr.tampa, 0, 0, 0 if guardado else 64 * (1 - vai(t, 1.5, 2.7, 'macia')))
    # ---- 2. lente: levanta, encara, pisca, abre no eixo, fecha peça por peça
    ergue = vai(t, 3.9, 4.8, 'suave') - vai(t, 8.75, 9.35, 'suave'); lado = vai(t, 5.5, 6.6, 'suave') - vai(t, 8.2, 9.2, 'suave')
    if guardado: poe(le.g, *caixa.LUGAR['lente']); lente.abre_no_eixo(le, 0); le.iris.abre(.55)
    else:
        poe(le.g, 0, entre(0, 24, ergue), entre(4.7, q(46, 46 + 26 * lado), ergue), gx=entre(90, q(90, 30), lado) * ergue, gz=entre(kf(t, (3.3, -40), (4.8, 0)), q(-50, -26), lado))
        lente.abre_no_eixo(le, lambda i, n: vai(t, 5.8 + i * .035, 6.9 + i * .035, 'chega') - vai(t, 8.0 + i * .05, 8.4 + i * .05, 'expo'), q(15., 17.))
        le.iris.abre(entre(.95, .16, pulso(t, 5.1, .09, .34))); poe(le.foco, 0, 0, le.foco.location.z / U, gz=kf(t, (3.9, 0), (5.2, 74), (6.2, 96), (8.2, 40), (9.2, 0)))
    # ---- 3. lata: gira rápido e assenta de frente
    poe(la.g, *(caixa.LUGAR['lata'] if guardado else (0, 0, 0, 0, 0, kf(t, (9.3, -250), (10.6, -30), (12.3, 4), (13.0, 10)))))
    # ---- 4. caixa: a tampa sobe e sai por cima da câmera
    poe(cx.tampa, 0, 420 * vai(t, 13.95, 15.1, 'suave'), 120 * vai(t, 13.6, 14.5, 'suave') + 60 * vai(t, 14.2, 15.1), gx=-10 * vai(t, 13.9, 14.9)); mostra(cx.tampa, 12.3 < t < 15.2)
    # ---- luz: cada cena com a sua, sempre andando um pouco
    ab = vai(t, 5.7, 6.7, 'suave') - vai(t, 8.3, 9.2, 'suave'); k = vai(t, 12.1, 12.9, 'suave'); f = (1 - k) * (1 - .75 * ab); anda = kf(t, (0, -60), (1.6, 30), (3.6, 60), (6, -40), (9, 30), (10.4, -50), (12.6, 30)); fim = vai(t, 13.9, 15.0)
    for n, x in (('esq', 17), ('dir', 15), ('topo', 7), ('frente', kf(t, (3.9, 2.6), (9.9, 2.6), (10.4, 4.2)))): acende_luz(c.L[n], x * f)
    for n, x in (('esq', 15), ('dir', 13), ('topo', 8), ('frente', q(4.6, 9))): acende_luz(c.A[n], x * ab)
    for n, x in (('esq', 12), ('dir', 10), ('topo', 9), ('frente', 4.6 + 2 * fim)): acende_luz(c.X[n], x * k)
    aponta(c.L['esq'], (-210, 70 + anda, 70), (0, 0, 44)); aponta(c.L['dir'], (212, 46 - anda * .7, 84), (0, 0, 44)); acende_luz(c.rosto, 9 * (vai(t, 4.2, 4.9) - vai(t, 5.7, 6.4))); acende_luz(c.cima, 9 * fim)
    az = kf(t, (0, -44), (1.3, -22), (2.7, -12), (3.7, -6), (5.0, 4), (5.6, 6), (7.0, 4), (8.0, -8), (9.2, -10), (10.0, -18), (11.2, -30), (12.2, -22), (13.2, -24), (14.9, 0), (16.8, 0))
    b = math.radians(az); x = kf(t, (0, -66), (1.2, 2), (3.3, 10)); acende_luz(c.contra, kf(t, (0, .95), (.9, .62), (2.4, .5)) * (1 - vai(t, 3.3, 3.8))); p = (-58 * math.sin(b) + x * math.cos(b), 58 * math.cos(b) + x * math.sin(b)); aponta(c.contra, (*p, 46), (p[0] + math.sin(b), p[1] - math.cos(b), 46))      # a luz passa rente, por trás do líquido
    # ---- câmera: um movimento só, do macro do vidro até a caixa vista de cima
    alvo = kf(t, (0, (-9, -15, 13)), (1.3, (-3, -14, 30)), (2.7, (0, 0, 46)), (3.7, (0, 0, 42)), (5.0, (0, -20, 46)), (5.6, (0, -16, 46)), (7.0, q((-12, 4, 44), (-6, 6, 112))), (8.0, q((-12, 6, 45), (-6, 8, 108))), (9.2, (0, 0, 34)), (10.0, (0, 0, 84)), (11.2, (0, -10, 100)), (12.2, (0, 0, 76)), (13.2, (0, 0, 44)), (14.9, (0, 2, 40)), (16.8, (0, 2, 40)))
    r = kfz(t, (0, 15), (1.3, 22), (2.7, q(60, 46)), (3.7, q(55, 44)), (5.0, q(38, 40)), (5.6, 40), (7.0, q(90, 86)), (8.0, q(84, 80)), (9.2, 46), (10.0, q(90, 58)), (11.2, q(46, 36)), (12.2, q(92, 60)), (13.2, q(142, 150)), (14.9, q(116, 138)), (16.8, q(107, 130)))
    el = kf(t, (0, 3), (1.3, 5), (2.7, 8), (3.7, 12), (5.0, 4), (5.6, 5), (7.0, q(13, 8)), (8.0, q(10, 6)), (9.2, 18), (10.0, 10), (11.2, 6), (12.2, 14), (13.2, 36), (14.9, 84), (16.8, 86))
    lm = kf(t, (0, 100), (2.7, 85), (5, 100), (7, 55), (9.2, 85), (12.2, 85), (14.8, 70)); c.cam.orbita(alvo, c.cam.cabe(r, lm, 1.), az, el, lente=lm, f=kfz(t, (0, 16), (1.3, 14), (2.7, 9), (5.0, 12), (7, 14), (9.2, 9), (11.2, 13), (13.2, 11)))


# ---- som: a batida cai de 0,6 em 0,6 s a partir de 0,3 s, e cada acontecimento do filme está em cima dela
_A = ((0, 2.7, (45, 52, 59, 60, 64)), (2.7, 2.4, (41, 48, 57, 60, 64)), (5.1, 2.4, (48, 52, 55, 59, 62)), (7.5, 2.4, (43, 50, 55, 59, 62)), (9.9, 2.4, (45, 52, 57, 60, 64)), (12.3, 2.4, (41, 48, 55, 57, 60)))
_N = ((69, 72, 76, 79), (69, 72, 77, 81), (67, 71, 76, 79), (67, 71, 74, 79), (69, 72, 76, 81), (65, 69, 72, 76))
SOM = [(a - .15 if a else 0, 'fundo', dict(dur=d + (.5 if a else .35), notas=n, db=-9 if not i else -12, curva=[[0, .35 + .1 * i], [d, .5 + .1 * i]])) for i, (a, d, n) in enumerate(_A)]
SOM += [(.3 + i * .3, 'corda', dict(nota=_N[min(5, i // 8)][(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]], db=-17 + 4 * vai(i, 0, 24), pan=.45 * (-1) ** i, sala=.35)) for i in range(40)]                       # dedilhado em colcheias
SOM += [(2.7, 'batida', dict(dur=9.6, bpm=100, tique=1.6, db=-15, sala=.05))]
SOM += [(0, 'sopro', dict(dur=2.4, de=160, ate=1100, meio=.45, db=-9, corre=1)), (1.5, 'sopro', dict(dur=1.2, de=240, ate=900, meio=.85, db=-20)), (2.7, 'encaixe', dict(db=-6, tom=1.25)), (2.7, 'vidro', dict(db=-17, tom=.9, dura=.35))]
SOM += [(a, 'varre', dict(dur=b - a, db=-9, tom=f)) for (a, b, _), f in zip(TROCA, (1, 1.122, .8909))] + [(b, 'grave', dict(db=g)) for (_, b, _), g in zip(TROCA, (-17, -13, -14))]
SOM += [(3.95, 'sopro', dict(dur=1., de=300, ate=1200, db=-19, corre=1)), (5.1, 'obturador', dict(db=-5, sala=.12)), (4.3, 'catraca', dict(dur=1.5, n=34, db=-24, pan=-.2)), (5.7, 'sopro', dict(dur=1.5, de=220, ate=1500, meio=.4, db=-15, corre=1)), (5.85, 'metal', dict(db=-25, tom=1.1))]
SOM += [(8.38 + i * .05, 'clique', dict(db=-19 + i * .45, tom=.8 + i * .03, peso=.4, pan=.5 - i / 15)) for i in range(15)] + [(9.1, 'encaixe', dict(db=-7))]                    # quinze peças, quinze cliques
SOM += [(9.95, 'gelado', dict(dur=2.2, db=-11)), (10.4, 'sopro', dict(dur=.9, de=500, ate=200, meio=.2, db=-20, corre=1)), (13.55, 'papel', dict(dur=1., db=-14)), (14.1, 'sopro', dict(dur=1.2, de=200, ate=1000, meio=.5, db=-16, corre=1)), (14.7, 'grave', dict(db=-10, dura=.5)), (14.7, 'nota', dict(dur=2.1, notas=(48, 55, 64, 67, 71, 76), db=-6, some=.55)), (14.72, 'vidro', dict(db=-22, tom=.75, dura=.8))]
