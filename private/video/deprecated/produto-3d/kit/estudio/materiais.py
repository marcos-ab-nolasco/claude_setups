# SPDX-License-Identifier: GPL-3.0-or-later
"""Catálogo de materiais. Use pelo nome (mat='titanio') ou chame a função para mudar cor e acabamento (mat=anodizado('#20304a')).
O segredo de metal e vidro não parecerem computação: aspereza que varia um tico, risco fino no sentido certo e luz grande para refletir."""
import bpy, math, os
import numpy as np
from .tempo import limita

U = .01; AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = os.path.join(AQUI, 'cache'); FEITOS = {}
NOMES = dict(cor='Base Color', metal='Metallic', rug='Roughness', ior='IOR', alfa='Alpha', trans='Transmission Weight', verniz='Coat Weight', verniz_rug='Coat Roughness', verniz_cor='Coat Tint', ani='Anisotropic', ani_giro='Anisotropic Rotation', tangente='Tangent',
             pelo='Sheen Weight', pelo_rug='Sheen Roughness', pelo_cor='Sheen Tint', espec='Specular IOR Level', brilho_cor='Emission Color', brilho='Emission Strength', filme='Thin Film Thickness', filme_ior='Thin Film IOR', normal='Normal', sub='Subsurface Weight', sub_raio='Subsurface Radius', sub_esc='Subsurface Scale', dispersao='Transmission Dispersion Scale')


def cor(c):
    """'#RRGGBB' ou (r, g, b) linear → cor do Blender"""
    if isinstance(c, str): v = [int(c.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]; c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return (c[0], c[1], c[2], 1.)


class Nos:
    """monta um material sem repetir nome de nó. n.p(rug=.3) mexe no Principled; n.liga(a, b) conecta."""
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome)
        if s.m.node_tree is None: s.m.use_nodes = True
        s.t = s.m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s.saida = next(n for n in s.t.nodes if n.type == 'OUTPUT_MATERIAL')
    def novo(s, tipo, **k):
        n = s.t.nodes.new('ShaderNode' + tipo)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def liga(s, a, b): s.t.links.new(a, b); return b
    def poe(s, ent, v):
        if v is None or ent is None: return
        if isinstance(v, bpy.types.NodeSocket): s.liga(v, ent)
        elif isinstance(v, str) or (isinstance(v, (tuple, list)) and len(v) == 3 and ent.type == 'RGBA'): ent.default_value = cor(v)
        else: ent.default_value = v
    def p(s, **k):
        for a, v in k.items(): s.poe(s.b.inputs.get(NOMES[a]), v)
        return s
    def conta(s, op, *v):
        n = s.novo('Math', operation=op)
        for i, x in enumerate(v): s.poe(n.inputs[i], x)
        return n.outputs[0]
    def faixa(s, x, a, b, c, d):
        n = s.novo('MapRange')
        for i, v in enumerate((x, a, b, c, d)): s.poe(n.inputs[i], v)
        return n.outputs[0]
    def mistura(s, f, a, b):
        n = s.novo('Mix', data_type='RGBA'); s.poe(n.inputs[0], f)
        for i, v in ((6, a), (7, b)): n.inputs[i].default_value = cor(v) if not isinstance(v, bpy.types.NodeSocket) else n.inputs[i].default_value; isinstance(v, bpy.types.NodeSocket) and s.liga(v, n.inputs[i])
        return n.outputs[2]
    def coord(s, onde='objeto', esc=(1, 1, 1), giro=(0, 0, 0), desl=(0, 0, 0)):
        """coordenada em mm: 'objeto' (no espaço da peça) ou 'uv' (u corre em volta, v atravessa)"""
        if onde == 'uv': o = s.novo('UVMap').outputs[0]; k = 1
        else: o = s.novo('TexCoord').outputs['Object']; k = 1 / U
        m = s.novo('Mapping'); m.inputs['Scale'].default_value = [e * k for e in esc]; m.inputs['Rotation'].default_value = giro; m.inputs['Location'].default_value = desl; s.liga(o, m.inputs[0]); return m.outputs[0]
    def ruido(s, v, esc=1., detalhe=3., rug=.5):
        n = s.novo('TexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = detalhe; n.inputs['Roughness'].default_value = rug; s.liga(v, n.inputs['Vector']); return n.outputs[0]
    def imagem(s, arq, v, e_cor=False, fora='REPEAT'):
        n = s.novo('TexImage', extension=fora, interpolation='Cubic'); n.image = bpy.data.images.load(arq, check_existing=True); n.image.colorspace_settings.name = 'sRGB' if e_cor else 'Non-Color'; s.liga(v, n.inputs[0]); return n
    def relevo(s, h, mm, forca=1., normal=None):
        n = s.novo('Bump'); n.inputs['Strength'].default_value = forca; n.inputs['Distance'].default_value = mm * U; s.liga(h, n.inputs['Height']); normal is not None and s.liga(normal, n.inputs['Normal']); return n.outputs[0]
    def quina(s, mm, amostras=4):
        """arredonda a quina só na luz: salva malha sem chanfro (peça importada, por exemplo)"""
        n = s.novo('Bevel', samples=amostras); n.inputs['Radius'].default_value = mm * U; return n.outputs[0]
    def tangente_volta(s): n = s.novo('Tangent', direction_type='UV_MAP'); return n.outputs[0]


def guarda(f):
    """o mesmo pedido devolve o mesmo material"""
    def g(*a, **k):
        ch = (f.__name__, repr(a), repr(sorted(k.items())))
        if ch not in FEITOS or FEITOS[ch].name not in bpy.data.materials: FEITOS[ch] = f(*a, **k)
        return FEITOS[ch]
    g.__name__ = f.__name__; g.__doc__ = f.__doc__; return g


# ---------------------------------------------------------------- metais
@guarda
def metal(c=(.60, .59, .58), rug=.25, acabamento='jateado', veio='volta', ani=.6, quina=0., uso=.25):
    """acabamento: 'jateado' (fosco fino), 'escovado' (risco) ou 'polido'. veio: 'volta' (peça torneada), 'x', 'y' ou 'z' (peça reta). uso = irregularidade do brilho."""
    n = Nos('metal'); n.p(cor=c, metal=1., rug=rug); nb = n.quina(quina) if quina else None
    if acabamento == 'escovado':
        e = {'volta': (.02, 9, 1), 'x': (.035, 9, 9), 'y': (9, .035, 9), 'z': (9, 9, .035)}[veio]; h = n.ruido(n.coord('uv' if veio == 'volta' else 'objeto', e), 1., 5, .62); n.p(rug=n.faixa(h, .3, .7, rug * .7, rug * 1.4), normal=n.relevo(h, .006, .7, nb), ani=ani)
        if veio == 'volta': n.p(tangente=n.tangente_volta(), ani_giro=0.)
    elif acabamento == 'jateado':
        h = n.ruido(n.coord(esc=(7, 7, 7)), 1., 2, .5); g = n.ruido(n.coord(esc=(.09, .09, .09)), 1., 3, .55); n.p(rug=n.faixa(g, .3, .7, rug * (1 - uso * .5), rug * (1 + uso * .6)), normal=n.relevo(h, .010, .55, nb))
    else:
        g = n.ruido(n.coord(esc=(.06, .06, .06)), 1., 4, .6); n.p(rug=n.faixa(g, .35, .75, rug * (1 - uso * .6), rug * (1 + uso)), **({'normal': nb} if nb else {}))
    return n.m


def aluminio(rug=.34, **k): return metal((.71, .72, .73), rug, 'jateado', **k)
@guarda
def anodizado(c='#3b3c41', rug=.34, quina=0.):
    """alumínio colorido: celular, câmera, teclado. Preto de verdade some no escuro: use cinza bem escuro ('#2c2d31') e deixe o contorno de luz desenhar a peça"""
    m = metal(c if isinstance(c, str) else tuple(c), rug, 'jateado', quina=quina).copy(); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = rug * .8; return m
def escovado(c=(.56, .56, .57), rug=.24, veio='volta', **k): return metal(c, rug, 'escovado', veio, **k)
def titanio(veio='volta', rug=.27, **k): return metal((.33, .322, .312), rug, 'escovado', veio, **k)
def aco(veio='volta', rug=.2, **k): return metal((.58, .57, .56), rug, 'escovado', veio, ani=.5, **k)


# ---------------------------------------------------------------- plásticos, borracha, pintura
@guarda
def plastico(c='#1a1a1c', rug=.42, textura=.5, verniz=0., quina=0.):
    n = Nos('plastico'); n.p(cor=c, rug=rug, verniz=verniz, verniz_rug=.06); nb = n.quina(quina) if quina else None
    if textura: h = n.ruido(n.coord(esc=(5, 5, 5)), 1., 2, .5); g = n.ruido(n.coord(esc=(.1, .1, .1)), 1., 2); n.p(normal=n.relevo(h, .014 * textura, .6, nb), rug=n.faixa(g, .3, .7, rug * .88, rug * 1.14))
    elif nb: n.p(normal=nb)
    return n.m


def brilhante(c='#101012', **k):
    """plástico polido ou laca: reflexo nítido"""
    return plastico(c, .12, 0., 1., **k)
def borracha(c='#141415', **k): return plastico(c, .62, 1., **k)


@guarda
def silicone(c='#2b2c30'): n = Nos('silicone'); n.p(cor=c, rug=.55, sub=.12, sub_raio=(1., .8, .7), sub_esc=.012, pelo=.12); return n.m


@guarda
def tinta(c='#f2f2f0', brilho=0., rug=.55):
    """tinta de gravação, serigrafia, aviso. brilho > 0 acende."""
    n = Nos('tinta'); n.p(cor=c, rug=rug, espec=.3, brilho_cor=c, brilho=brilho); return n.m


@guarda
def laca(c='#0b2a6b', flocos=.5):
    """pintura automotiva: flocos metálicos debaixo do verniz"""
    n = Nos('laca'); v = n.novo('TexVoronoi'); v.inputs['Scale'].default_value = 1.; n.liga(n.coord(esc=(9, 9, 9)), v.inputs['Vector']); k = cor(c); cl = tuple(min(1, x * 1.8 + .02) for x in k[:3]); n.p(cor=k[:3]); n.p(cor=n.mistura(n.conta('MULTIPLY', v.outputs['Distance'], flocos), k[:3], cl), metal=.55, rug=.34, verniz=1., verniz_rug=.03); return n.m


# ---------------------------------------------------------------- vidro e líquido
def _passa_sombra(n, tinta_=(1, 1, 1)):
    """a luz atravessa o vidro: sem isso o miolo fica preto (o atalho que todo estúdio usa no lugar de cáustica)"""
    lp = n.novo('LightPath'); tr = n.novo('BsdfTransparent'); tr.inputs[0].default_value = cor(tinta_); mx = n.novo('MixShader'); n.liga(n.conta('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), mx.inputs[0]); n.liga(n.b.outputs[0], mx.inputs[1]); n.liga(tr.outputs[0], mx.inputs[2]); n.liga(mx.outputs[0], n.saida.inputs[0]); return n


@guarda
def vidro(c=(1, 1, 1), rug=0., ior=1.5, filme=0., dispersao=0.):
    """filme = espessura do tratamento em nanômetros (250 a 600): é o reflexo colorido de lente e óculos"""
    n = Nos('vidro'); n.p(cor=c, rug=rug, ior=ior, trans=1., filme=filme, filme_ior=1.38, dispersao=dispersao); return _passa_sombra(n, c if not isinstance(c, str) else cor(c)[:3]).m


def lente(tom='verde'):
    """vidro óptico com tratamento: 'verde', 'magenta', 'ambar', 'azul'"""
    return vidro((.985, .99, 1.), 0., 1.62, dict(verde=520., magenta=430., ambar=360., azul=290.)[tom])
def fume(c='#1b1c20'): return vidro(c, 0., 1.5)


@guarda
def vidro_preto(rug=.05): n = Nos('vidro_preto'); n.p(cor=(.004, .004, .005), rug=rug, verniz=1., verniz_rug=.02); return n.m


def agua(c=(.97, .99, 1.)): return vidro(c, 0., 1.333)


@guarda
def liquido(c='#9fb8ff', mm=60.):
    """perfume, bebida, óleo. c = a cor que se vê atravessando mm milímetros: mais fundo, mais escuro, como no copo de verdade"""
    n = Nos('liquido'); k = cor(c)[:3]; n.p(cor=(1, 1, 1), rug=0., ior=1.36, trans=1.); _passa_sombra(n, tuple(x ** .4 for x in k)); v = n.novo('VolumeAbsorption'); v.inputs['Color'].default_value = (*k, 1.); d = max(1e-4, 1 - min(k)); v.inputs['Density'].default_value = -math.log(max(min(k), 1e-3)) / d / (mm * U); n.liga(v.outputs[0], n.saida.inputs['Volume']); return n.m


@guarda
def impresso(imagem, l, a, rug=.4, metal_=0., verniz=0., textura=0., centro=True, fora='CLIP'):
    """a sua arte em cima da peça: rótulo, caixa, estampa. l x a = tamanho da arte em mm. metal_ = 1 deixa a tinta metálica (lata); verniz = 1 plastifica.
    centro = a arte fica no meio da face (peças retas); False = começa em 0 da volta (lata, garrafa)"""
    n = Nos('impresso'); v = n.novo('Mapping', vector_type='POINT'); v.inputs['Scale'].default_value = (1 / l, 1 / a, 1); v.inputs['Location'].default_value = (.5, .5, 0) if centro else (0, 0, 0); n.liga(n.novo('UVMap').outputs[0], v.inputs[0]); i = n.imagem(imagem, v.outputs[0], True, fora)
    n.p(cor=i.outputs[0], rug=rug, metal=metal_, verniz=verniz, verniz_rug=.05)
    if textura: n.p(normal=n.relevo(n.ruido(n.coord(esc=(2.4, 2.4, 2.4)), 1., 5, .6), .03 * textura, .7))
    return n.m


# ---------------------------------------------------------------- tecido, couro, madeira, papel
def _salva(a, nome, dezesseis=False):
    os.makedirs(TEX, exist_ok=True); f = os.path.join(TEX, nome); import OpenImageIO as oiio
    a = a[..., None] if a.ndim == 2 else a; s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], 'uint16' if dezesseis else 'uint8'); o = oiio.ImageOutput.create(f); o.open(f, s); o.write_image(np.clip(a, 0, 1).astype(np.float32)); o.close(); return f


def _trama(tipo):
    """altura e cor do fio, 16 x 16 fios por azulejo. tipo: 'tela' ou 'sarja'"""
    a, b = os.path.join(TEX, 'trama_%s_h.png' % tipo), os.path.join(TEX, 'trama_%s_c.png' % tipo)
    if os.path.exists(a) and os.path.exists(b): return a, b
    N, f = 1536, 16; y, x = np.mgrid[0:N, 0:N].astype(np.float32) / (N // f); i, j = np.floor(y).astype(int), np.floor(x).astype(int); v, u = y - i - .5, x - j - .5; mac = lambda s: s * s * (3 - 2 * s)
    def cima(i, j): i, j = i % f, j % f; return ((i + j) % 2 == 0) if tipo == 'tela' else ((j + i) % 4) < 2
    k = lambda di, dj: cima(i + di, j + dj).astype(np.float32); a0 = k(0, 0); s, t = mac(np.clip(np.abs(u) * 2, 0, 1)), mac(np.clip(np.abs(v) * 2, 0, 1)); zu = (a0 * (1 - .5 * s) + np.where(u < 0, k(0, -1), k(0, 1)) * .5 * s) * 2 - 1; zt = ((1 - a0) * (1 - .5 * t) + np.where(v < 0, 1 - k(-1, 0), 1 - k(1, 0)) * .5 * t) * 2 - 1
    cu, ct = np.sqrt(np.clip(1 - (v / .53) ** 2, 0, 1)), np.sqrt(np.clip(1 - (u / .5) ** 2, 0, 1)); fib = lambda ao, tr: .5 + .5 * np.sin((tr * 7 + ao * 1.5) * 6.2831853)
    hu, ht = .42 * zu + .62 * cu + .055 * fib(x, v) * cu, .42 * zt + .58 * ct + .055 * fib(y, u) * ct; h = np.maximum(hu, ht); h = (h - h.min()) / (h.max() - h.min()); r = np.random.default_rng(7).random((f, 2)); tom = np.where(hu > ht, r[i % f, 0], r[j % f, 1]); c = np.clip((h - .18) / .62, 0, 1) ** 1.1 * (.82 + .36 * tom)
    return _salva(h, os.path.basename(a), True), _salva(c / c.max(), os.path.basename(b))


@guarda
def tecido(c='#2a2b2e', fio=.8, tipo='tela', onde='uv'):
    """lona, algodão, alça, estofado. fio = largura do fio em mm. onde = 'uv' em fita; 'objeto' em peça reta."""
    n = Nos('tecido'); h, g = _trama(tipo); e = 1 / (16 * fio); v = n.coord(onde, (e, e, e)); ih, ic = n.imagem(h, v), n.imagem(g, v); k = cor(c)[:3]; es = tuple(x * .04 for x in k)
    n.p(cor=k, rug=.65); n.p(cor=n.mistura(ic.outputs[0], es, tuple(min(1, x * 1.25) for x in k)), normal=n.relevo(ih.outputs[0], fio * .48, 1.), rug=n.faixa(ih.outputs[0], .2, 1, .84, .5), pelo=.35, pelo_rug=.42, espec=.5); return n.m


@guarda
def couro(c='#3a2317', grao=1.1):
    n = Nos('couro'); v = n.novo('TexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = grao; n.liga(n.coord(), v.inputs['Vector']); r = n.ruido(n.coord(esc=(.15, .15, .15)), 1., 4); k = cor(c)[:3]; n.p(cor=k, rug=.5); n.p(cor=n.mistura(r, tuple(x * .55 for x in k), tuple(min(1, x * 1.35) for x in k)), normal=n.relevo(n.conta('SUBTRACT', 1., v.outputs['Distance']), .10, .8), rug=n.faixa(r, .3, .7, .40, .62), verniz=.12, verniz_rug=.3); return n.m


@guarda
def madeira(clara='#b98a5a', escura='#6b4426', veio='x', rug=.48):
    n = Nos('madeira'); e = {'x': (.012, .16, .16), 'y': (.16, .012, .16), 'z': (.16, .16, .012)}[veio]; a = n.ruido(n.coord(esc=e), 1., 6, .62); fi = {'x': (.05, 3, 3), 'y': (3, .05, 3), 'z': (3, 3, .05)}[veio]; f = n.ruido(n.coord(esc=fi), 1., 4, .6); w = n.conta('FRACT', n.conta('MULTIPLY', a, 7.)); g = n.conta('ADD', n.conta('MULTIPLY', w, .7), n.conta('MULTIPLY', f, .45))
    n.p(cor=clara, rug=rug); n.p(cor=n.mistura(n.conta('MINIMUM', g, 1.), clara, escura), normal=n.relevo(f, .03, .6), rug=n.faixa(f, .3, .7, rug * .85, rug * 1.2)); return n.m


@guarda
def papel(c='#efece6', textura=1.): n = Nos('papel'); h = n.ruido(n.coord(esc=(2.2, 2.2, 2.2)), 1., 6, .65); n.p(cor=c, rug=.85, espec=.25, normal=n.relevo(h, .035 * textura, .7)); return n.m


@guarda
def ceramica(c='#e9e6df', rug=.18): n = Nos('ceramica'); g = n.ruido(n.coord(esc=(.05, .05, .05)), 1., 3); n.p(rug=rug); n.p(cor=c, rug=n.faixa(g, .3, .7, rug * .7, rug * 1.5), verniz=.5, verniz_rug=.05, sub=.06, sub_raio=(1, .9, .8), sub_esc=.01); return n.m


@guarda
def pedra(c='#8d8b87', rug=.75): n = Nos('pedra'); a = n.ruido(n.coord(esc=(.12, .12, .12)), 1., 8, .62); b = n.ruido(n.coord(esc=(2, 2, 2)), 1., 6, .7); k = cor(c)[:3]; n.p(cor=k, rug=rug); n.p(cor=n.mistura(a, tuple(x * .6 for x in k), tuple(min(1, x * 1.25) for x in k)), rug=rug, normal=n.relevo(n.conta('ADD', a, n.conta('MULTIPLY', b, .4)), .25, .7)); return n.m


# ---------------------------------------------------------------- eletrônica e luz
def _trilhas():
    """azulejo de 40 x 40 mm: R = cobre debaixo da tinta, G = ouro exposto, B = serigrafia; e a altura"""
    a, b = os.path.join(TEX, 'placa_m.png'), os.path.join(TEX, 'placa_h.png')
    if os.path.exists(a) and os.path.exists(b): return a, b
    K, L = 44, 40; N = K * L; R = np.random.default_rng(11); M = np.zeros((N, N, 3), np.float32); oc = np.zeros((L * 5, L * 5), bool); D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    def traco(p, q, w, c):
        x0, x1, y0, y1 = [int(v * K) for v in (min(p[0], q[0]) - w - .1, max(p[0], q[0]) + w + .1, min(p[1], q[1]) - w - .1, max(p[1], q[1]) + w + .1)]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(N, x1 + 1), min(N, y1 + 1)
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) / K; dx, dy = q[0] - p[0], q[1] - p[1]; l2 = dx * dx + dy * dy or 1e-9; u = np.clip(((xx - p[0]) * dx + (yy - p[1]) * dy) / l2, 0, 1); d = np.hypot(xx - p[0] - u * dx, yy - p[1] - u * dy); M[y0:y1, x0:x1, c] = np.maximum(M[y0:y1, x0:x1, c], np.clip((w / 2 - d) * K + .5, 0, 1))
    for _ in range(900):
        p = [round(v * 5) / 5 for v in R.uniform(1, L - 1, 2)]; d = int(R.integers(8)); w = float(R.choice([.10, .10, .14, .22])); ini = None
        for _ in range(int(R.integers(2, 8))):
            d = (d + int(R.choice([0, 0, 1, -1]))) % 8; c = float(R.choice([.8, 1.2, 2., 3.2])); e = 1 / math.hypot(*D[d]); q = [p[0] + D[d][0] * c * e, p[1] + D[d][1] * c * e]; pts = [(int((p[1] + (q[1] - p[1]) * k / 12) * 5), int((p[0] + (q[0] - p[0]) * k / 12) * 5)) for k in range(2, 13)]
            if any(not (0 <= i < L * 5 and 0 <= j < L * 5) or oc[i, j] for i, j in pts): break
            for i, j in pts: oc[max(0, i - 1):i + 1, max(0, j - 1):j + 1] = True
            traco(p, q, w, 0); ini = ini or p; p = q
        if ini: traco(ini, ini, .34, 1); traco(p, p, .34, 1)
    for _ in range(26): p = R.uniform(2, L - 3, 2); l = R.uniform(.8, 2.2); traco(p, [p[0] + l, p[1]], .12, 2); traco([p[0], p[1] + .3], [p[0] + l * .6, p[1] + .3], .12, 2)
    return _salva(M, 'placa_m.png'), _salva(np.clip(.35 + .3 * M[..., 0] + .4 * M[..., 1], 0, 1), 'placa_h.png')


@guarda
def placa(mascara='#06080a'):
    """placa eletrônica; mascara = cor da tinta ('#0b3d1e' é o verde clássico)"""
    n = Nos('placa'); m, h = _trilhas(); v = n.coord('objeto', (1 / 40, 1 / 40, 1)); s = n.novo('SeparateColor'); n.liga(n.imagem(m, v).outputs[0], s.inputs[0]); k = cor(mascara)[:3]; n.p(cor=k, metal=0., rug=.34); c = n.mistura(s.outputs[0], k, tuple(min(1, x * 3.2 + .006) for x in k)); c = n.mistura(s.outputs[2], c, (.5, .5, .5)); n.p(cor=n.mistura(s.outputs[1], c, (1., .62, .24)), metal=s.outputs[1], rug=n.faixa(s.outputs[1], 0, 1, .34, .22), normal=n.relevo(n.imagem(h, v).outputs[0], .05, .9)); return n.m


@guarda
def led(c='#ffffff', forca=8.):
    """luz de verdade: ilumina em volta. Mude a força no filme com acende(material, valor)."""
    n = Nos('led'); n.p(cor=(.02, .02, .02), rug=.3, brilho_cor=c, brilho=forca); return n.m


@guarda
def tela(imagem, l, a, brilho=1.6, c=(1, 1, 1)):
    n = Nos('tela'); n.p(cor=(.002, .002, .002), rug=.08, verniz=1., verniz_rug=.015, brilho=brilho, brilho_cor=c)
    if imagem:
        v = n.novo('Mapping', vector_type='POINT'); v.inputs['Scale'].default_value = (1 / l, 1 / a, 1); v.inputs['Location'].default_value = (.5, .5, 0); n.liga(n.novo('UVMap').outputs[0], v.inputs[0]); i = n.imagem(imagem, v.outputs[0], True, 'CLIP'); n.liga(i.outputs[0], n.b.inputs['Emission Color'])
        g = n.novo('NewGeometry'); tc = n.novo('SeparateXYZ'); nt = n.novo('TexCoord'); n.liga(nt.outputs['Normal'], tc.inputs[0]); n.liga(n.conta('MULTIPLY', n.conta('GREATER_THAN', tc.outputs[2], .9), brilho), n.b.inputs['Emission Strength'])
    return n.m


def troca_tela(o, imagem):
    """muda a imagem da tela durante o filme (passe o quadro certo de uma sequência png)"""
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = bpy.data.images.load(imagem, check_existing=True); n.image.colorspace_settings.name = 'sRGB'


def acende(m, forca):
    """muda a força de um led ou de uma tinta que brilha (chame dentro de quadro)"""
    m = mat(m); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value = forca


CATALOGO = {
    'aluminio': aluminio, 'anodizado': anodizado, 'escovado': escovado, 'titanio': titanio, 'aco': aco, 'aco-polido': lambda: metal((.64, .63, .62), .07, 'polido'), 'cromo': lambda: metal((.72, .73, .74), .03, 'polido', uso=.1),
    'ouro': lambda: metal((1., .64, .27), .17, 'polido'), 'latao': lambda: metal((.83, .58, .25), .24, 'escovado', 'volta', ani=.5), 'cobre': lambda: metal((.94, .44, .25), .23, 'polido'), 'estanho': lambda: metal((.78, .77, .76), .25, 'polido'), 'ferro': lambda: metal((.12, .12, .125), .5, 'jateado'), 'lamina': lambda: metal((.17, .173, .182), .34, 'polido'),
    'plastico': plastico, 'brilhante': brilhante, 'borracha': borracha, 'silicone': silicone, 'fosco': lambda: plastico('#08080a', .7, .6),
    'tinta-branca': tinta, 'tinta-preta': lambda: tinta('#050506', 0., .8), 'laca': laca,
    'vidro': vidro, 'lente': lente, 'fume': fume, 'vidro-preto': vidro_preto, 'agua': agua,
    'tecido': tecido, 'forro': lambda: tecido('#161719', .34, 'tela'), 'linha': lambda: plastico('#34353a', .55, 0.), 'couro': couro, 'madeira': madeira, 'papel': papel, 'ceramica': ceramica, 'pedra': pedra,
    'placa': placa, 'chip': lambda: plastico('#141416', .46, .3), 'led': led,
}


def simplifica():
    """troca cada material pela versão que qualquer programa entende (cor, metal, aspereza, imagem). Os relevos e riscos calculados na hora só existem dentro do Blender. Use antes de exportar."""
    for m in list(bpy.data.materials):
        if m.node_tree is None: continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b is None: continue
        L = m.node_tree.links
        for e in b.inputs:
            for l in list(e.links):
                o = l.from_node
                while o.type in ('MAPPING', 'REROUTE') and o.inputs[0].links: o = o.inputs[0].links[0].from_node
                if l.from_node.type != 'TEX_IMAGE' and not (l.from_node.type == 'NORMAL_MAP' and l.from_node.inputs[1].links): L.remove(l)
        sai = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], sai.inputs[0]); t = b.inputs['Transmission Weight'].default_value
        for l in list(sai.inputs['Volume'].links): L.remove(l)
        if t > .5: b.inputs['Alpha'].default_value = .28; m.surface_render_method = 'BLENDED'                  # vidro: transparência simples, que abre em celular e navegador


def mat(x):
    """nome do catálogo ou material pronto → material"""
    if not isinstance(x, str): return x
    if x not in CATALOGO: raise KeyError('Não existe o material "%s". Tem: %s' % (x, ', '.join(CATALOGO)))
    ch = ('cat', x)
    if ch not in FEITOS or FEITOS[ch].name not in bpy.data.materials: FEITOS[ch] = CATALOGO[x](); FEITOS[ch].name = x
    return FEITOS[ch]
