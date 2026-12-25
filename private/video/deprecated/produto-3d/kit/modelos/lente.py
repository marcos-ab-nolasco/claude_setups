# SPDX-License-Identifier: GPL-3.0-or-later
"""Lente de câmera. Produto TORNEADO com muitas peças: tudo nasce de perfis girados no eixo Z.
Serve de modelo para: relógio, fone, caneta, torneira, luminária, pote, lanterna, caixa de som redonda."""
from types import SimpleNamespace
from estudio import *


def rosca(r, z0, z1, passo=.75, prof=.45, dentro=False):
    """perfil dentado de rosca, de z0 a z1"""
    P = []; n = max(1, int(abs(z1 - z0) / passo)); p = (z1 - z0) / n; s = 1 if dentro else -1
    for i in range(n): P += [(r, z0 + i * p), (r + s * prof, z0 + (i + .5) * p)]
    return P + [(r, z1)]


def faz(pai=None, nome='CÂMERA', dados='50 mm  1:1.4  Ø58'):
    L = grupo('lente', pai); p = SimpleNamespace(g=L); preto = anodizado('#34353a', .34); fosco = mat('fosco'); branco = tinta('#f4f4f2'); g = lambda n, z=0: grupo('lente_' + n, L, (0, 0, z))
    # 1. baioneta de aço, com parafusos e contatos (é a parte de trás)
    p.baioneta = b = g('baioneta'); torno('flange', cantos([(21.5, 0, .25), (30, 0, .25), (30, 2.4, .25), (21.5, 2.4, .25)], 4), aco('volta', .22), b); torno('saia', cantos([(21.5, -4.6, .3), (24.2, -4.6, .3), (24.2, 0), (21.5, 0)], 4), aco('volta', .25), b)
    for k in range(3): torno('garra%d' % k, cantos([(24.2, -4.6, .25), (26.2, -4.6, .3), (26.2, -2.9, .3), (24.2, -2.9)], 3), aco('volta', .25), b, de=math.radians(120 * k + 10), ate=math.radians(120 * k + 62))
    for k in range(5): q = parafuso('pf%d' % k, 2.3, 'aco', b, 'cruz'); a = TAU * k / 5 + .5; poe(q, 27.6 * math.cos(a), 27.6 * math.sin(a), .0, gx=180)
    torno('contatos', cantos([(17.8, -2.6, .2), (21.6, -2.6, .2), (21.6, 1.6, .2), (17.8, 1.6, .2)], 3), fosco, b, de=math.radians(238), ate=math.radians(302))
    for k in range(9): a = math.radians(243 + 54 * k / 8); q = cilindro('ct%d' % k, .62, -2.95, -2.4, 'ouro', b, .12, 24); poe(q, 19.7 * math.cos(a), 19.7 * math.sin(a), 0)
    # 2. anel de abertura
    p.abertura = b = g('abertura'); serrilha('ab_pega', 31.6, 3, 9.6, 78, .75, preto, b, ri=27.2, cheio=.55); torno('ab_faixa', cantos([(27.2, 9.7, .2), (31.2, 9.7, .25), (31.2, 16, .25), (27.2, 16, .2)], 4), preto, b)
    for k, t in enumerate(('16', '11', '8', '5.6', '4', '2.8', '2', '1.4')): texto('ab' + t, t, 2.5, branco, b, no_cilindro(31.2, 11.4, -90 + (k - 5) * 17))
    # 3. corpo fixo, com a escala de foco
    p.corpo = b = g('corpo'); torno('co', cantos([(24.6, 2.6, .2), (27, 2.6, .2), (27, 16.2), (31, 16.2, .25), (31, 23.4, .25), (24.6, 23.4, .2)], 4), preto, b)
    for k, t in ((-38, '16'), (-25, '8'), (-13, '4'), (13, '4'), (25, '8'), (38, '16')): texto('co%d' % k, t, 1.9, branco, b, no_cilindro(31, 17.5, -90 + k)); texto('cr%d' % k, 'I', 1.5, branco, b, no_cilindro(31, 21.2, -90 + k))
    texto('co_i', 'I', 4.6, branco, b, no_cilindro(31, 17.6, -90), espaco=1)
    # 4. anel de foco: é o que se gira
    p.foco = b = g('foco'); serrilha('fo_pega', 33.2, 32.6, 47.4, 84, .95, borracha('#1d1d1f'), b, ri=29.2, cheio=.62); torno('fo_faixa', cantos([(29.2, 23.8, .2), (31.6, 23.8, .3), (32.1, 32.4, .25), (29.2, 32.4, .2)], 4), preto, b); torno('fo_aba', cantos([(29.2, 47.5, .2), (32.2, 47.5, .25), (31.8, 49.4, .3), (29.2, 49.4, .2)], 4), preto, b)
    for k, t in enumerate(('0.45', '0.5', '0.6', '0.7', '0.8', '1', '1.2', '1.5', '2', '3', '5', '∞', 'm')): texto('fo%d' % k, t, 2.5, branco, b, no_cilindro(31.85, 26.8, -90 + (k - 5) * 18))
    # 5. helicoide de latão: só aparece quando abre
    p.helicoide = b = g('helicoide'); torno('he', rosca(28.4, 24.5, 46, 1.3, .7)[::1] + cantos([(28.4, 46), (28.4, 48, .3), (25, 48, .3), (25, 24.5, .3)], 3, False)[1:], mat('latao'), b, liso=20)
    # 6. frente: boca com rosca de filtro
    p.frente = b = g('frente'); torno('fr', cantos([(27, 49.6, .2), (31.6, 49.6, .25), (31.2, 57.2, .45), (30, 57.2, .3)], 4, False) + rosca(29.6, 56.8, 53.2, .75, .38, True)[0:] + [(27, 53.0)], preto, b, liso=25)
    # 7. aro do nome
    p.aro = b = g('aro'); torno('ar', cantos([(18.7, 45.8, .2), (29.1, 49.8, .2), (29.1, 52.4, .25), (27.4, 52.4, .2), (19.4, 49.4, .25), (18.7, 49.0, .15)], 4), plastico('#101012', .5, .5), b); cone = 3. / 8
    sobe = lambda r: 49.4 + (r - 19.4) * cone; texto('ar_t', '%s   %s' % (nome, dados), 2.3, branco, b, na_face(24.3, sobe(24.3), 90, cone)); texto('ar_t2', 'Luz, câmera, prompt', 1.75, tinta('#b9bbc0'), b, na_face(22.4, sobe(22.4), -90, cone, dentro=True))
    # 8. vidros e diafragma
    p.vidros = []
    for k, (z, r, f, t, e, tom) in enumerate(((47.4, 18.6, 44, 160, 5.4, 'verde'), (40.2, 15.6, 26, -40, 5., 'magenta'), (36., 13.2, 60, -19, 2.4, 'ambar'), (22.2, 12.6, -20, None, 2.2, 'azul'), (16., 14.2, None, 34, 5.5, 'verde'), (8.6, 15.2, 70, 52, 4.6, 'magenta'))):
        b = g('vidro%d' % (k + 1), z); vidro_lente('vd%d' % (k + 1), r, f, t, e, lente(tom), b, fosco); p.vidros.append(b)
    p.iris_g = b = g('iris', 29); p.iris = iris('diafragma', 12.4, 20.4, 9, pai=b); anel('ir_aro', 20.2, 24.2, -1.2, 2.6, fosco, b); torno('ir_base', cantos([(13.2, -1.2, .1), (20.3, -1.2, .1), (20.3, -.5, .1), (13.2, -.5, .1)], 2), fosco, b)
    # 9. tubo preto que segura os vidros (sem ele, vaza luz por dentro)
    p.tubo = b = g('tubo'); torno('tb', cantos([(24.3, 3.4, .1), (24.5, 3.4, .1), (24.5, 45.4, .1), (24.3, 45.4, .1)], 2), fosco, b); torno('tb2', cantos([(15.5, 4.4, .2), (24.2, 4.4, .2), (24.2, 5.4, .2), (15.5, 5.4, .2)], 2), fosco, b)
    return p


ORDEM = ('frente', 'aro', 0, 'foco', 1, 2, 'helicoide', 'iris_g', 3, 'corpo', 'tubo', 4, 'abertura', 5, 'baioneta')          # de fora para dentro, para abrir no eixo


def abre_no_eixo(p, k, espaco=15., quem=None):
    """desmonta no eixo: k de 0 (montada) a 1 (aberta). Cada peça sai um pouco depois da vizinha."""
    n = len(ORDEM); z0 = dict(vidros=(47.4, 40.2, 36., 22.2, 16., 8.6), iris_g=29.)
    for i, nome in enumerate(ORDEM):
        o = p.vidros[nome] if isinstance(nome, int) else getattr(p, nome); base = z0['vidros'][nome] if isinstance(nome, int) else z0.get(nome, 0.); u = (n - 1) / 2 - i; q = k(i, n) if callable(k) else k; o.location.z = (base + u * espaco * q) * U
