# SPDX-License-Identifier: GPL-3.0-or-later
"""Luz e câmera. Em produto, a luz é o que aparece refletido: pense em painéis grandes, não em lâmpadas."""
import bpy, math, os
from mathutils import Vector, Matrix
from .tempo import entre, limita
from .materiais import cor, mat

U = .01
KELVIN = {2700: (1., .57, .22), 3200: (1., .67, .36), 4000: (1., .78, .57), 5000: (1., .89, .78), 6500: (1., 1., 1.), 8000: (.83, .90, 1.), 10000: (.72, .83, 1.)}


def kelvin(k):
    """temperatura de luz: 2700 vela, 3200 lâmpada, 6500 dia, 9000 sombra azulada"""
    ks = sorted(KELVIN); k = limita(k, ks[0], ks[-1]); b = next(i for i, x in enumerate(ks) if x >= k); a = max(0, b - 1); return KELVIN[ks[b]] if a == b or ks[a] == ks[b] else entre(KELVIN[ks[a]], KELVIN[ks[b]], (k - ks[a]) / (ks[b] - ks[a]))


def aponta(o, em, alvo=(0, 0, 0), rolo=0.):
    """põe a luz (ou outra peça) num ponto, virada para o alvo. mm e graus."""
    a, b = Vector(em) * U, Vector(alvo) * U; o.location = a; o.rotation_mode = 'QUATERNION'; q = (b - a).to_track_quat('-Z', 'Y') @ Matrix.Rotation(math.radians(rolo), 4, 'Z').to_quaternion()
    if o.rotation_quaternion.dot(q) < 0: q.negate()
    o.rotation_quaternion = q; return o


def painel(nome, em, alvo=(0, 0, 0), tam=(100, 100), forca=6., c=(1, 1, 1), borda=.35, redondo=False, rolo=0.):
    """painel de luz com as bordas sumindo (o reflexo fica macio, sem cara de retângulo de computador).
    forca não depende do tamanho nem da distância: 1 a 3 preenche, 6 a 12 ilumina, 15 a 40 risca o contorno. borda: 0 dura, 1 toda em degradê."""
    l = bpy.data.lights.new(nome, 'AREA'); l.shape = 'ELLIPSE' if redondo else 'RECTANGLE'; l.size, l.size_y = tam[0] * U, tam[1] * U; l.color = (1, 1, 1)
    if l.node_tree is None: l.use_nodes = True
    o = bpy.data.objects.new(nome, l); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; nt = l.node_tree; L = nt.links; e = next(n for n in nt.nodes if n.type == 'EMISSION'); o['area'] = tam[0] * tam[1] * U * U * (math.pi / 4 if redondo else 1)
    if borda > 0:
        g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Parametric'], s.inputs[0])
        def conta(op, a, b=None):
            m = nt.nodes.new('ShaderNodeMath'); m.operation = op
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): m.inputs[i].default_value = v
                else: L.new(v, m.inputs[i])
            return m.outputs[0]
        def some(x): r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(conta('MINIMUM', x, conta('SUBTRACT', 1., x)), r.inputs[0]); r.inputs[1].default_value = 0.; r.inputs[2].default_value = borda * .5; return r.outputs[0]
        L.new(conta('MULTIPLY', some(s.outputs[0]), some(s.outputs[1])), e.inputs['Strength'])
    acende_luz(o, forca, c); return aponta(o, em, alvo, rolo)


def acende_luz(o, forca, c=None):
    """muda a força (e a cor) do painel durante o filme"""
    if 'area' in o: o.data.energy = max(0., forca) * math.pi * o['area']
    else: o.data.energy = max(0., forca)
    if c is not None: o.data.color = cor(c)[:3]


def nao_ilumina(o, *pecas):
    """tira peças do alcance de um painel. O uso de todo dia: o chão espelhado não reflete a luz de lado, só o produto."""
    c = o.light_linking.receiver_collection or bpy.data.collections.new(o.name + '_alcance')
    for p in pecas:
        if p.name not in c.objects: c.objects.link(p)
        next(x for x, q in zip(c.collection_objects, c.objects) if q == p).light_linking.link_state = 'EXCLUDE'
    o.light_linking.receiver_collection = c; return o


def sol(em=(-300, -300, 400), forca=4., c=None, abertura=2.):
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = forca; l.angle = math.radians(abertura); l.color = cor(c)[:3] if c else kelvin(4600); o = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(o); return aponta(o, em)


def mundo(c=(0, 0, 0), forca=1., visivel=True):
    """cor do vazio em volta. visivel = False ilumina sem aparecer atrás do produto"""
    w = bpy.context.scene.world or bpy.data.worlds.new('mundo'); bpy.context.scene.world = w
    if w.node_tree is None: w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); b, s = nt.nodes.new('ShaderNodeBackground'), nt.nodes.new('ShaderNodeOutputWorld'); b.inputs[0].default_value = cor(c); b.inputs[1].default_value = forca; _mundo(nt, b, s, visivel); return w


def _mundo(nt, b, s, visivel, fundo=(0, 0, 0)):
    if visivel: nt.links.new(b.outputs[0], s.inputs[0]); return
    lp, mx, p = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBackground'); p.inputs[0].default_value = cor(fundo); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(p.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], s.inputs[0])


def ambiente(nome='studio', forca=.6, gira=0., visivel=False, fundo=(0, 0, 0)):
    """lugar de verdade refletido no produto. nome: studio, interior, city, courtyard, forest, night, sunrise, sunset (já vêm com o Blender) ou um arquivo .exr/.hdr"""
    f = nome if os.path.exists(nome) else os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'studiolights', 'world', nome + '.exr'); w = mundo(); nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new
    t, m, e, b, s = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexEnvironment'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld'); e.image = bpy.data.images.load(f, check_existing=True); m.inputs['Rotation'].default_value = (0, 0, math.radians(gira)); b.inputs[1].default_value = forca
    nt.links.new(t.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], b.inputs[0]); _mundo(nt, b, s, visivel, fundo); return w


def chao(tipo='espelho', z=0., c=None, rug=None, tam=6000.):
    """'espelho' (preto que reflete), 'infinito' (fundo curvo de estúdio, sem linha do horizonte) ou 'sombra' (invisível, só recebe a sombra: use com fundo transparente)"""
    from .pecas import malha
    if tipo == 'infinito':
        r = tam * .18; P = [(-tam, 0.), (tam * .32, 0.)] + [(tam * .32 + r * math.sin(a), r * (1 - math.cos(a))) for a in [math.pi / 2 * i / 24 for i in range(1, 25)]] + [(tam * .32 + r, tam)]; V = [(x, y, z + h) for y, h in P for x in (-tam, tam)]
        from .materiais import Nos; n = Nos('infinito'); n.p(cor=c or '#e9e9ea', rug=rug or .6, espec=.2); return malha('chao', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], n.m, liso=60)
    from .materiais import Nos; n = Nos('chao'); so = tipo == 'sombra'; n.p(cor=c or ('#8c8c8c' if so else '#050506'), rug=(1. if so else .16) if rug is None else rug, espec=0. if so else .5); o = malha('chao', [(-tam, -tam, z), (tam, -tam, z), (tam, tam, z), (-tam, tam, z)], [(0, 1, 2, 3)], n.m, liso=None)
    if tipo == 'sombra': o.is_shadow_catcher = True
    return o


def estudio(tipo='preto', raio=50., centro=(0, 0, 0), forca=1., gira=0.):
    """luz pronta, na medida do produto (raio = metade da maior medida, em mm). Devolve os painéis pelo nome, para mexer durante o filme.
    'preto': contorno riscado no escuro | 'branco': catálogo claro | 'janela': sol quente de lado | 'noite': só as bordas, frias. gira = roda o conjunto em volta do produto (graus)."""
    r, L = raio, {}
    def P(n, az, el, d, a, b, f, **k):
        """painel em volta do produto: az 0 = atrás da câmera, 90 = direita, 180 = atrás do produto; el = altura em graus; d, a, b em raios"""
        A, E = math.radians(az + gira), math.radians(el); L[n] = painel(n, (centro[0] + r * d * math.cos(E) * math.sin(A), centro[1] - r * d * math.cos(E) * math.cos(A), centro[2] + r * d * math.sin(E)), centro, (a * r, b * r), f * forca, **k)
    if tipo == 'preto':
        mundo('#0a0b0d', 1., False); P('esq', -112, 8, 4.2, 1.3, 5.2, 17., borda=.7); P('dir', 104, 12, 4.2, .75, 5., 15., borda=.6); P('topo', 172, 68, 4.4, 4.6, 2.6, 7., borda=.8); P('frente', -38, 34, 5.2, 4., 4., 2.6, borda=.95)
    elif tipo == 'branco':
        mundo('#eff0f2', .9); P('topo', 180, 74, 4.6, 5., 4., 3.6, borda=.8); P('esq', -82, 16, 4.6, 2.4, 4.6, 2.2, borda=.8); P('dir', 96, 12, 4.6, 1., 4.4, 3.2, borda=.7)
    elif tipo == 'janela':
        mundo('#7d8694', .45, False); P('sol', -74, 34, 5.4, 1.5, 1.5, 30., c=kelvin(3600), borda=.2); P('ceu', 40, 36, 4.8, 4., 4., 2.6, c=kelvin(8000), borda=.9); P('dir', 118, 14, 4.2, .6, 4.4, 9., c=kelvin(5200), borda=.6)
    elif tipo == 'noite':
        mundo('#05070b', 1., False); P('esq', -122, 8, 4.2, .6, 5., 26., c=kelvin(9000), borda=.6); P('dir', 118, 10, 4.2, .45, 4.6, 20., c=kelvin(7500), borda=.6); P('topo', 180, 58, 4.4, 3.6, .9, 9., c=kelvin(8000), borda=.7); P('frente', -30, 30, 5.4, 4., 4., .7, c=kelvin(8000), borda=.95)
    else: raise ValueError('estudio: preto, branco, janela ou noite')
    return L


class Camera:
    """c.cam no filme. Posição em mm, ângulos em graus."""
    def __init__(s, W, H):
        s.W, s.H = W, H; d = s.d = bpy.data.cameras.new('cam'); s.o = bpy.data.objects.new('cam', d); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o; s.o.rotation_mode = 'QUATERNION'
        d.sensor_fit = 'AUTO'; d.sensor_width = 36; d.clip_start = .004; d.clip_end = 400; s.alvo = (0, 0, 0); s.em = (0, -300, 0)
    def olha(s, em, alvo=(0, 0, 0), lente=85, rolo=0., foco=None, f=None, desloca=(0, 0)):
        """lente em mm (35 aberta, 50 natural, 85 a 135 produto). foco = ponto, distância em mm ou None (no alvo). f = abertura: 2 desfoca muito, 11 pouco; None = tudo nítido.
        desloca = leva o produto para o lado sem girar a câmera: (.2, 0) põe ele 20% da tela à direita (sobra espaço para texto)."""
        aponta(s.o, em, alvo, rolo); s.em, s.alvo = em, alvo; d = s.d; d.lens = lente; m = max(s.W, s.H); d.shift_x, d.shift_y = -desloca[0] * s.W / m, -desloca[1] * s.H / m; d.dof.use_dof = f is not None
        if f is not None: p = foco if foco is not None else alvo; d.dof.focus_distance = (p if isinstance(p, (int, float)) else _prof(em, alvo, p)) * U; d.dof.aperture_fstop = f / 10                     # a cena está 10 vezes maior que o metro do Blender
    def orbita(s, alvo=(0, 0, 0), dist=300, az=0., el=10., **k):
        """gira em volta do alvo: az 0 = de frente, 90 = pela direita, 180 = por trás; el = altura (90 = de cima)"""
        a, e = math.radians(az), math.radians(el); s.olha((alvo[0] + dist * math.cos(e) * math.sin(a), alvo[1] - dist * math.cos(e) * math.cos(a), alvo[2] + dist * math.sin(e)), alvo, **k)
    def cabe(s, raio, lente=85, folga=1.18):
        """distância para uma bola deste raio (mm) caber inteira, em pé ou deitado"""
        m = min(s.W, s.H) / max(s.W, s.H); return raio * folga / math.sin(math.atan(18 * m / lente))
    def casa(s, cantos, larg, fundo, lente=None):
        """põe a câmera no lugar da câmera de uma FOTO ou vídeo, a partir de um retângulo de tamanho conhecido deitado na mesa (uma folha A4 tem 210 x 297 mm).
        cantos = onde estão os 4 cantos na foto, de 0 a 1 a partir do canto de cima à esquerda, na ordem: perto-esquerda, perto-direita, longe-direita, longe-esquerda.
        larg = lado da esquerda para a direita; fundo = lado que se afasta. O meio da folha vira o ponto (0, 0, 0). Devolve o erro em pixels: até 3 está ótimo, acima de 10 reveja os cantos."""
        import numpy as np
        P = [(-larg / 2, -fundo / 2), (larg / 2, -fundo / 2), (larg / 2, fundo / 2), (-larg / 2, fundo / 2)]; I = [((x - .5) * s.W, (y - .5) * s.H) for x, y in cantos]; A = []
        for (X, Y), (u, v) in zip(P, I): A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y, -u], [0, 0, 0, X, Y, 1, -v * X, -v * Y, -v]]
        H = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3); H = H if H[2, 2] > 0 else -H; a, b = H[:, 0], H[:, 1]; m = max(s.W, s.H)
        if lente: f = lente / 36 * m
        else:
            n1, d1 = -(a[0] * b[0] + a[1] * b[1]), a[2] * b[2]; n2, d2 = (a[0] ** 2 + a[1] ** 2) - (b[0] ** 2 + b[1] ** 2), b[2] ** 2 - a[2] ** 2; f2 = (n1 * d1 + n2 * d2) / ((d1 * d1 + d2 * d2) or 1e-12); f = math.sqrt(f2) if f2 > 0 else 1.1 * m
            f = min(max(f, .45 * m), 8 * m)
        K = np.diag([1 / f, 1 / f, 1.]); M = K @ H; e = 2 / (np.linalg.norm(M[:, 0]) + np.linalg.norm(M[:, 1])); r1, r2, tr = M[:, 0] * e, M[:, 1] * e, M[:, 2] * e; R = np.stack([r1, r2, np.cross(r1, r2)], 1); u_, _, vt = np.linalg.svd(R); R = u_ @ np.diag([1, 1, np.linalg.det(u_ @ vt)]) @ vt; em = -R.T @ tr
        q = Matrix([[*(R.T @ np.diag([1., -1., -1.]))[i]] for i in range(3)]).to_quaternion(); s.o.location = Vector(em.tolist()) * U; s.o.rotation_quaternion = q; s.d.lens = f / m * 36; s.d.shift_x = s.d.shift_y = 0; s.d.dof.use_dof = False; s.em, s.alvo = tuple(em.tolist()), (0, 0, 0); err = 0.
        for (X, Y), (u, v) in zip(P, I): c = R @ np.array([X, Y, 0.]) + tr; err = max(err, math.hypot(c[0] / c[2] * f - u, c[1] / c[2] * f - v))
        return round(err, 2)
    def na_tela(s, p):
        """onde um ponto (mm) cai na tela: (x, y) de 0 a 1, a partir do canto de cima à esquerda. Serve para prender texto numa peça."""
        from bpy_extras.object_utils import world_to_camera_view; bpy.context.view_layer.update(); v = world_to_camera_view(bpy.context.scene, s.o, Vector(p) * U); return v.x, 1 - v.y


def _prof(em, alvo, p): d = (Vector(alvo) - Vector(em)).normalized(); return max(1., (Vector(p) - Vector(em)).dot(d))
