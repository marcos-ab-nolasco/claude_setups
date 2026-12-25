# SPDX-License-Identifier: GPL-3.0-or-later
"""Peças. Medidas sempre em MILÍMETROS. Z é para cima; a frente do produto olha para -Y (é de lá que a câmera vê).
Toda peça aceita mat= (nome do catálogo ou material pronto) e pai= (um grupo). Mova o grupo, não os vértices."""
import bpy, bmesh, math, os, random
from mathutils import Matrix, Vector
from .tempo import TAU, limita, entre, rnd
from .formas import arco, circulo, ret, cantos, desloca, Caminho, helice

U = .01                                                                     # 1 mm em unidades do Blender (1 unidade = 10 cm)
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _liga(o, pai):
    bpy.context.scene.collection.objects.link(o)
    if pai is not None: o.parent = pai
    return o


def grupo(nome, pai=None, em=(0, 0, 0)):
    """um ponto invisível que carrega as peças: é o que se anima"""
    o = _liga(bpy.data.objects.new(nome, None), pai); o.empty_display_size = .05; o.location = [c * U for c in em]; return o


def malha(nome, V, F, mat='plastico', pai=None, uv=None, liso=35, mats=None, fm=None):
    """a peça crua: vértices em mm, faces, uv por canto de face (lista na ordem das faces)"""
    from .materiais import mat as pega
    me = bpy.data.meshes.new(nome); me.from_pydata([(x * U, y * U, z * U) for x, y, z in V], [], F)
    if uv is not None:
        la = me.uv_layers.new(name='UVMap'); k = 0; plano = [0.] * (2 * len(me.loops))
        for f in uv:
            for a, b in f: plano[k] = a; plano[k + 1] = b; k += 2
        la.data.foreach_set('uv', plano)
    for m in (mats or [mat]): me.materials.append(pega(m))
    if fm: me.polygons.foreach_set('material_index', fm)
    me.validate(); alisa(me, liso); return _liga(bpy.data.objects.new(nome, me), pai)


def alisa(me, graus=35):
    """liso por ângulo: curva fica curva, quina fica quina"""
    me.polygons.foreach_set('use_smooth', [graus is not None] * len(me.polygons))
    if graus is not None and hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(graus))
    me.update()


def casca(nome, aneis, mat='plastico', pai=None, fecha=False, tampas=(True, True), liso=35, mats=None, qual=None):
    """liga uma pilha de contornos (todos com o mesmo número de pontos 3D, no sentido anti-horário visto de cima), de baixo para fora e para cima.
    Um contorno de 1 ponto só é um bico. fecha = liga o último no primeiro. qual(i) = índice do material da faixa i."""
    V, ini = [], []
    for a in aneis: ini.append(len(V)); V += [tuple(p) for p in a]
    F, UV, fm, v = [], [], [], 0.; N = len(aneis); pares = [(i, i + 1) for i in range(N - 1)] + ([(N - 1, 0)] if fecha else [])
    volta = max((sum(math.dist(a[j], a[(j + 1) % len(a)]) for j in range(len(a))) for a in aneis if len(a) > 1), default=1.)
    for q, (i, k) in enumerate(pares):
        A, B = aneis[i], aneis[k]; na, nb = len(A), len(B); n = max(na, nb); m = qual(q) if qual else 0
        dv = sum(math.dist(A[j % na], B[j % nb]) for j in range(0, n, max(1, n // 8))) / len(range(0, n, max(1, n // 8)))
        if n == 1: continue
        for j in range(n):
            j2 = (j + 1) % n; u0, u1 = volta * j / n, volta * (j + 1) / n
            if na == 1: F.append((ini[i], ini[k] + j2, ini[k] + j)); UV.append(((u0, v), (u1, v + dv), (u0, v + dv)))
            elif nb == 1: F.append((ini[i] + j, ini[i] + j2, ini[k])); UV.append(((u0, v), (u1, v), (u0, v + dv)))
            else: F.append((ini[i] + j, ini[i] + j2, ini[k] + j2, ini[k] + j)); UV.append(((u0, v), (u1, v), (u1, v + dv), (u0, v + dv)))
            fm.append(m)
        v += dv
    if not fecha:
        for lado, a, i in ((0, aneis[0], ini[0]), (1, aneis[-1], ini[-1])):
            if tampas[lado] and len(a) > 2:
                idx = [i + j for j in range(len(a))]; idx = idx if lado else idx[::-1]; F.append(tuple(idx)); UV.append(tuple((V[q][0], V[q][1]) for q in idx)); fm.append(fm[-1 if lado else 0] if fm else 0)
    return malha(nome, V, F, mat, pai, UV, liso, mats, fm if mats else None)


def torno(nome, perfil, mat='aluminio', pai=None, n=200, fecha=True, de=0., ate=TAU, liso=35, mats=None, qual=None):
    """peça torneada: gira o perfil [(raio, z), ...] em volta do eixo Z. fecha = o perfil é um contorno fechado (anel, tampa com espessura).
    Com de/ate menores que uma volta, sai em corte, com as faces tampadas. Use cantos([(r, z, raio_do_canto), ...]) para desenhar o perfil."""
    P = list(perfil)
    if fecha:
        area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))); P = P if area > 0 else P[::-1]
    inteiro = abs(ate - de - TAU) < 1e-6; m = n if inteiro else max(8, int(n * (ate - de) / TAU)) + 1
    ang = [de + (ate - de) * j / (n if inteiro else m - 1) for j in range(m)]; cs = [(math.cos(a), math.sin(a)) for a in ang]
    if inteiro: return casca(nome, [[(r * c, r * s, z) for c, s in cs] if r > 1e-4 else [(0., 0., z)] for r, z in P], mat, pai, fecha, (False, False), liso, mats, qual)
    V = [(r * c, r * s, z) for r, z in P for c, s in cs]; F = []; UV = []; N = len(P); fm = []
    for i in range(N if fecha else N - 1):
        k = (i + 1) % N
        for j in range(m - 1): F.append((i * m + j, i * m + j + 1, k * m + j + 1, k * m + j)); UV.append([(ang[q] * max(P[w][0], .1), P[w][1]) for w, q in ((i, j), (i, j + 1), (k, j + 1), (k, j))]); fm.append(qual(i) if qual else 0)
    if fecha:
        for j, inv in ((0, False), (m - 1, True)):
            idx = [i * m + j for i in range(N)]; idx = idx[::-1] if inv else idx; F.append(tuple(idx)); UV.append([(P[q // m][0], P[q // m][1]) for q in idx]); fm.append(len(mats) - 1 if mats else 0)
    return malha(nome, V, F, mat, pai, UV, liso, mats, fm if mats else None)


def anel(nome, ri, re, z0, z1, mat='aluminio', pai=None, ch=.3, **k):
    """arruela, aro, trilho: furo de raio ri, por fora re, de z0 a z1, com as quatro quinas quebradas em ch"""
    ch = min(ch, (re - ri) * .45, (z1 - z0) * .45); return torno(nome, cantos([(ri, z0, ch), (re, z0, ch), (re, z1, ch), (ri, z1, ch)], 4), mat, pai, **k)


def cilindro(nome, r, z0, z1, mat='aluminio', pai=None, ch=.3, n=96): ch = min(ch, r * .45, (z1 - z0) * .45); return torno(nome, [(0, z0)] + cantos([(0, z0), (r, z0, ch), (r, z1, ch), (0, z1)], 4, False)[1:-1] + [(0, z1)], mat, pai, n, False)
def esfera(nome, r, mat='plastico', pai=None, n=96): return torno(nome, [(r * math.sin(math.pi * i / 48), -r * math.cos(math.pi * i / 48)) for i in range(49)], mat, pai, n, False)


def chapa(nome, contorno, z0, z1, mat='aluminio', pai=None, borda=.6, baixo=None, dobra=None, n=6, liso=35, mats=None):
    """corpo de contorno livre: capa de aparelho, botão, chip, bateria, sola. borda = raio do filete em cima; baixo = embaixo.
    dobra = raio em mm para curvar a peça inteira (tela curva, encosto, telha). mats = (corpo, tampa de cima)."""
    h = z1 - z0; b1 = min(borda, h * .49); b0 = min(borda if baixo is None else baixo, h * .49); C = contorno; A = []
    for i in range(n + 1 if b0 > 0 else 1): a = math.pi / 2 * i / n; A.append((b0 * (1 - math.sin(a)) if b0 > 0 else 0, z0 + b0 * (1 - math.cos(a)) if b0 > 0 else z0))
    for i in range(n + 1 if b1 > 0 else 1): a = math.pi / 2 * i / n; A.append((b1 * (1 - math.cos(a)) if b1 > 0 else 0, z1 - b1 + b1 * math.sin(a) if b1 > 0 else z1))
    aneis = [[(x, y, z) for x, y in (desloca(C, -d) if d > 1e-6 else C)] for d, z in A]
    o = casca(nome, aneis, mat, pai, liso=liso, mats=mats, qual=None)
    if mats and len(mats) > 1:
        for p in o.data.polygons: p.material_index = 1 if p.normal.z > .97 and p.center.z > (z1 - .02) * U else 0
    if dobra:                                                               # fatia a chapa reta em tiras finas e só depois curva: a face continua lisa no brilho
        bm = bmesh.new(); bm.from_mesh(o.data); f = abs(dobra) * math.radians(1.6); a, b = min(p[0] for p in C), max(p[0] for p in C)
        for k in range(math.ceil(a / f), int(b / f) + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k * f * U, 0, 0), plane_no=(1, 0, 0), dist=1e-6)
        for v in bm.verts: x, z = v.co.x / U, v.co.z / U; v.co.x, v.co.z = (dobra + z) * math.sin(x / dobra) * U, ((dobra + z) * math.cos(x / dobra) - dobra) * U
        bm.to_mesh(o.data); bm.free(); alisa(o.data, liso)
    return o


def moldura(nome, fora, dentro, z0, z1, mat='aluminio', pai=None, borda=.4, n=5, pontos=240):
    """chapa com uma abertura: moldura de tela, bisel, carcaça. fora e dentro são contornos."""
    def re(C): q = Caminho(C, True, 2400); return [q.em(q.comp * i / pontos)[0] for i in range(pontos)]
    def alinha(C, D): k = min(range(len(D)), key=lambda k: sum(math.dist(C[i], D[(i + k) % len(D)]) for i in range(0, len(D), 12))); return D[k:] + D[:k]
    f = re(fora); d = alinha(f, re(dentro)); b = min(borda, (z1 - z0) * .49); A = []; q = [math.pi / 2 * i / n for i in range(n + 1)]
    A += [(f, -b * (1 - math.sin(a)), z0 + b * (1 - math.cos(a))) for a in q] + [(f, -b * (1 - math.cos(a)), z1 - b + b * math.sin(a)) for a in q]
    A += [(d, b * (1 - math.sin(a)), z1 - b * (1 - math.cos(a))) for a in q] + [(d, b * (1 - math.cos(a)), z0 + b - b * math.sin(a)) for a in q]
    return casca(nome, [[(x, y, z) for x, y in desloca(c, e)] for c, e, z in A], mat, pai, fecha=True)


def caixa(nome, l, a, h, mat='plastico', pai=None, r=2., borda=.5, z=0.): return chapa(nome, ret(l, a, max(r, .02)), z, z + h, mat, pai, borda)


def serrilha(nome, r, z0, z1, n=90, prof=.8, mat='anodizado', pai=None, tipo='ranhura', cheio=.58, ri=None, ch=.35):
    """anel de pegada: 'ranhura' (blocos retos) ou 'diamante' (cruzado, de ferramenta). n = dentes na volta, prof = profundidade."""
    ri = ri if ri is not None else r - prof - 1.2; A = []
    if tipo == 'diamante':
        k = n * 6; p = TAU * r / n * 1.15; nz = max(8, int((z1 - z0) / p * 6)); tri = lambda x: 1 - abs(2 * (x % 1) - 1)
        for i in range(nz + 1):
            z = entre(z0, z1, i / nz); b = min(1, min(i, nz - i) / 2)
            A.append([(q * math.cos(TAU * j / k), q * math.sin(TAU * j / k), z) for j in range(k) for q in (r - prof + prof * b * limita(1.9 * min(tri(j / 6 + z / p), tri(j / 6 - z / p))),)])
    else:
        a, s = (1 - cheio) / 2, .06; X = [(0, 0), (a - s, 0), (a - s * .3, .14), (a + s * .3, .86), (a + s, 1), (1 - a - s, 1), (1 - a - s * .3, .86), (1 - a + s * .3, .14), (1 - a + s, 0)]
        for z, k in ((z0, 0), (z0 + ch * .12, .45), (z0 + ch * .5, .9), (z0 + ch, 1), (z1 - ch, 1), (z1 - ch * .5, .9), (z1 - ch * .12, .45), (z1, 0)):
            A.append([((r - prof + prof * h * k) * math.cos(TAU * (j + x) / n), (r - prof + prof * h * k) * math.sin(TAU * (j + x) / n), z) for j in range(n) for x, h in X])
    m = len(A[0]); dentro = lambda z: [(ri * math.cos(TAU * j / m), ri * math.sin(TAU * j / m), z) for j in range(m)]
    return casca(nome, A + [dentro(z1), dentro(z0)], mat, pai, fecha=True, liso=50)


def tubo(nome, pontos, r, mat='cobre', pai=None, fecha=False, lados=14):
    """cabo, fio, mangueira, aro de arame: um círculo correndo por pontos 3D. r pode ser função de 0..1 (afina)."""
    P = [Vector(p) for p in pontos]; N = len(P); tg = [((P[(i + 1) % N] if fecha or i < N - 1 else P[i]) - (P[i - 1] if fecha or i > 0 else P[i])).normalized() for i in range(N)]
    n = tg[0].orthogonal().normalized(); A = []; q = r if callable(r) else lambda u: r
    for i in range(N):
        if i: n = (tg[i - 1].rotation_difference(tg[i]) @ n); n = (n - tg[i] * n.dot(tg[i])).normalized()
        b = tg[i].cross(n); R = q(i / max(1, N - 1)); A.append([tuple(P[i] + (n * math.cos(TAU * j / lados) + b * math.sin(TAU * j / lados)) * R) for j in range(lados)])
    if not fecha:
        pontas = lambda a, c, d: [[tuple(c + (Vector(p) - c) * k + d * e) for p in a] for k, e in ((.45, .85), (.82, .5))]
        A = pontas(A[0], P[0], -tg[0] * q(0)) + A + pontas(A[-1], P[-1], tg[-1] * q(1))[::-1]
    return casca(nome, A, mat, pai, fecha=fecha, liso=60)


def mola_fio(nome, r, altura, voltas, fio=.5, mat='aco', pai=None): return tubo(nome, helice(r, altura, voltas), fio / 2, mat, pai)


def fita(nome, caminho, larg, esp, mat='tecido', pai=None, s0=0., s1=None, fora=0., forro=None, passo=.5):
    """alça de bolsa, cinto, cabo chato, etiqueta: uma tira que corre pelo Caminho (no plano XZ), com a largura em Y.
    fora = distância da linha até a face de dentro (número ou função de s). larg também pode ser função de s (afina na ponta)."""
    s1 = caminho.comp if s1 is None else s1; volta = caminho.fecha and abs(s1 - s0 - caminho.comp) < 1e-6; n = max(8, int((s1 - s0) / passo)); L = larg if callable(larg) else lambda s: larg; G = fora if callable(fora) else lambda s: fora; r = min(esp * .48, 1.)
    def secao(w):
        h = w / 2; q = lambda cy, cz, a: [(cy + r * math.cos(a + math.pi / 2 * i / 5), cz + r * math.sin(a + math.pi / 2 * i / 5)) for i in range(6)]
        return q(h - r, r, -math.pi / 2) + q(h - r, esp - r, 0) + [(h - r - (w - 2 * r) * i / 16, esp) for i in range(1, 16)] + q(-h + r, esp - r, math.pi / 2) + q(-h + r, r, math.pi) + [(-h + r + (w - 2 * r) * i / 16, 0) for i in range(1, 16)]
    V, F, UV, fm = [], [], [], []; m = n if volta else n + 1; S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for s in S[:m]:
        p, t, nn = caminho.em(s); g = G(s); V += [(p[0] + nn[0] * (g + d), y, p[1] + nn[1] * (g + d)) for y, d in secao(L(s))]
    C = secao(L(s0)); K = len(C); per = [0.]
    for a, b in zip(C, C[1:] + C[:1]): per.append(per[-1] + math.dist(a, b))
    for i in range(n):
        k = (i + 1) % m
        for j in range(K): j2 = (j + 1) % K; F.append((i * K + j, i * K + j2, k * K + j2, k * K + j)); UV.append(((S[i], per[j]), (S[i], per[j + 1]), (S[i + 1], per[j + 1]), (S[i + 1], per[j]))); fm.append(0 if 4 <= j < 32 else 1)
    if not volta:
        for i, inv in ((0, False), (n, True)): idx = [i * K + j for j in range(K)]; F.append(tuple(idx[::-1] if inv else idx)); UV.append([(0, 0)] * K); fm.append(0)
    return malha(nome, V, [f[::-1] for f in F], mat, pai, [tuple(u[::-1]) for u in UV], 50, [mat, forro or mat], fm)


def costura(nome, caminho, y, fora, mat='linha', pai=None, s0=0., s1=None, passo=2.6, comp=1.8, r=.17):
    """pespontos de verdade, um por um, na altura fora da linha do Caminho"""
    s1 = caminho.comp if s1 is None else s1; V, F = [], []; A, B = 8, 9
    for k in range(int((s1 - s0) / passo)):
        c = s0 + (k + .5) * passo; i0 = len(V)
        for i in range(B):
            u = i / (B - 1); p, t, n = caminho.em(c + (u - .5) * comp); al = r * math.sin(math.pi * limita(u, .05, .95)) ** .35; g = fora + .16 * math.sin(math.pi * u) - .1
            V += [(p[0] + n[0] * (g + al * math.sin(TAU * j / A)), y + al * math.cos(TAU * j / A), p[1] + n[1] * (g + al * math.sin(TAU * j / A))) for j in range(A)]
        F += [(i0 + i * A + j, i0 + i * A + (j + 1) % A, i0 + (i + 1) * A + (j + 1) % A, i0 + (i + 1) * A + j) for i in range(B - 1) for j in range(A)]
    return malha(nome, V, F, mat, pai, liso=80)


def engrenagem(nome, dentes=24, modulo=1., esp=2.5, furo=3., mat='latao', pai=None, ch=.12):
    """dentes com flanco curvo; raio primitivo = dentes * modulo / 2 (duas engrenagens casam quando a distância entre eixos é a soma dos raios)"""
    rp = dentes * modulo / 2; re, rf = rp + modulo, rp - 1.25 * modulo; C = []; x = [(0., rf), (.13, rf), (.2, rf + .3 * modulo), (.265, rp), (.34, re - .12 * modulo), (.385, re), (.615, re), (.66, re - .12 * modulo), (.735, rp), (.8, rf + .3 * modulo), (.87, rf)]
    C = [(r * math.cos(TAU * (i + a) / dentes), r * math.sin(TAU * (i + a) / dentes)) for i in range(dentes) for a, r in x]; m = len(C); o = lambda r, z: [(r * math.cos(TAU * j / m), r * math.sin(TAU * j / m), z) for j in range(m)]; e = lambda d, z: [(p, q, z) for p, q in desloca(C, -d)]
    rb, rr = furo + 1.6, rf - .9 * modulo; aneis = [e(ch, 0), e(0, ch), e(0, esp - ch), e(ch, esp)]
    if rr > rb + 1: aneis += [o(rr, esp), o(rr - .25, esp * .78), o(rb + .25, esp * .78), o(rb, esp)]
    aneis += [o(furo + ch, esp), o(furo, esp - ch), o(furo, ch), o(furo + ch, 0)]
    if rr > rb + 1: aneis += [o(rb, 0), o(rb + .25, esp * .22), o(rr - .25, esp * .22), o(rr, 0)]
    return casca(nome, aneis, mat, pai, fecha=True, liso=32)


def parafuso(nome, d=2., mat='aco', pai=None, tipo='allen', alt=None):
    """só a cabeça (é o que aparece): d = diâmetro. tipo: allen, cruz ou fenda. A base fica em z = 0."""
    r = d / 2; h = alt or d * .42; m = 72
    def forma(k):
        R = []
        for j in range(m):
            a = TAU * j / m
            if tipo == 'allen': b = (a % (math.pi / 3)) - math.pi / 6; q = r * .52 * math.cos(math.pi / 6) / math.cos(b)
            else:
                f = .16 * r; L = .62 * r; c, s = abs(math.cos(a)), abs(math.sin(a)); w1 = min(L / max(c, 1e-6), f / max(s, 1e-6)); w2 = min(L / max(s, 1e-6), f / max(c, 1e-6)); q = max(w1, w2) if tipo == 'cruz' else w1
            R.append((q * k * math.cos(a), q * k * math.sin(a)))
        return R
    o = lambda q, z: [(q * math.cos(TAU * j / m), q * math.sin(TAU * j / m), z) for j in range(m)]; c = r * .16; P = lambda k, z: [(x, y, z) for x, y in forma(k)]
    return casca(nome, [o(r, 0), o(r, h - c), o(r - c * .3, h - c * .3), o(r - c, h), P(1.08, h), P(1., h - .06 * r), P(1., h * .35), P(.05, h * .28)], mat, pai, liso=30)


def vidro_lente(nome, r, frente=None, tras=None, esp=4., mat='lente', pai=None, aba=None):
    """elemento óptico: raio de curvatura das duas faces (positivo = estufada para fora, negativo = cavada, None = plana). aba = material da borda pintada."""
    sag = lambda R, x: 0. if not R else math.copysign(abs(R) - math.sqrt(max(R * R - x * x, 0)), R); n = 40; ch = min(.25, esp * .1)
    xs = [(r - ch) * i / n for i in range(n + 1)]; t, f = [(x, -esp / 2 + sag(tras, x)) for x in xs], [(x, esp / 2 - sag(frente, x)) for x in xs]
    o = torno(nome, t + [(r, t[-1][1] + ch), (r, f[-1][1] - ch)] + f[::-1], mat, pai, 160, False, liso=30)
    if aba: anel(nome + '_aba', r + .02, r + .22, min(t[-1][1], f[-1][1]), max(t[-1][1], f[-1][1]), aba, o, ch=.05)
    return o


class iris:
    """diafragma de lâminas, como o de uma lente: i = iris('iris', 14, 22, 9); i.abre(1) aberto, i.abre(.1) quase fechado"""
    def __init__(s, nome, r, fora, n=9, mat='lamina', pai=None, inclina=1.1):
        s.g = grupo(nome, pai); s.r, s.fora, s.n = r, fora, n; rp = (r + fora) / 2; esp = .09; s.l = []; a1 = math.radians(168)
        ang = [a1 * i / 60 for i in range(61)]; arred = [math.pi * i / 10 for i in range(1, 10)]; me = (fora - r) / 2
        C = [(fora * math.cos(a), fora * math.sin(a)) for a in ang] + [(rp * math.cos(a1) + me * math.cos(a1 + b), rp * math.sin(a1) + me * math.sin(a1 + b)) for b in arred] + [(r * math.cos(a), r * math.sin(a)) for a in ang[::-1]] + [(rp + me * math.cos(math.pi + b), me * math.sin(math.pi + b)) for b in arred]
        C = [(x - rp, y) for x, y in C]; alto = lambda x, y: inclina * limita(math.hypot(x, y) / (2 * rp))
        base = None
        for i in range(n):
            v = grupo('%s_%d' % (nome, i), s.g); v.rotation_euler = (0, 0, TAU * i / n); p = grupo('%s_p%d' % (nome, i), v, (rp, 0, 0))
            if base is None: base = casca(nome + '_lam', [[(x, y, alto(x, y)) for x, y in C], [(x, y, alto(x, y) + esp) for x, y in C]], mat, p, liso=20); o = base
            else: o = _liga(bpy.data.objects.new(nome + '_lam%d' % i, base.data), p)
            s.l.append(p)
        s.abre(1)
    def abre(s, k):
        """k = raio do furo em relação ao máximo"""
        rp = (s.r + s.fora) / 2; alvo = limita(k, .02, 1) * s.r; a, b = 0., math.pi / 2                     # gira cada lâmina até a borda de dentro encostar no raio pedido
        for _ in range(30):
            m = (a + b) / 2; dx = rp - rp * math.cos(m); dy = rp * math.sin(m); a, b = (m, b) if s.r - math.hypot(dx, dy) > alvo else (a, m)
        for p in s.l: p.rotation_euler = (0, 0, (a + b) / 2)


# ---------------------------------------------------------------- texto
def fonte(nome='Inter'):
    f = nome if os.path.isabs(nome) else os.path.join(AQUI, 'fontes', nome + ('' if '.' in nome else '.ttf')); return bpy.data.fonts.load(f, check_existing=True)


def texto(nome, txt, tam, mat='tinta-branca', pai=None, mapa=None, alinha='centro', letra='Inter', esp=0., espaco=1.):
    """letras de verdade (malha), nítidas em qualquer macro. tam = altura da maiúscula em mm. mapa = onde assentar: no_cilindro, na_face, no_plano.
    esp = espessura em mm: letra em relevo, sem mapa; ponha no lugar com poe()."""
    cu = bpy.data.curves.new(nome, 'FONT'); cu.body = txt; cu.font = fonte(letra); cu.size = 1.; cu.align_x = dict(centro='CENTER', esquerda='LEFT', direita='RIGHT')[alinha]; cu.space_character = espaco; cu.resolution_u = 8
    if esp and not mapa: cu.extrude = esp / 2 / (tam / .727); cu.bevel_depth = min(.02, esp * .12 / tam); cu.bevel_resolution = 2
    t = bpy.data.objects.new(nome, cu); bpy.context.scene.collection.objects.link(t); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t); bpy.data.curves.remove(cu); e = tam / .727
    eixo = getattr(mapa, 'curva', None)
    if eixo:                                                                # corta a letra em tiras no sentido da curva: letra grande assenta no cilindro sem rachar
        bm = bmesh.new(); bm.from_mesh(me); q, fatia = 'xy'.index(eixo[0]), eixo[1] * math.radians(2.2) / e; vs = [v.co[q] for v in bm.verts]; no = (1, 0, 0) if q == 0 else (0, 1, 0)
        for k in range(math.ceil(min(vs) / fatia), int(max(vs) / fatia) + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=[k * fatia * n for n in no], plane_no=no)
        bm.to_mesh(me); bm.free()
    for v in me.vertices: x, y, z = v.co.x * e, v.co.y * e, v.co.z * e; p = mapa(x, y) if mapa else (x, y, z); v.co = (p[0] * U, p[1] * U, p[2] * U)
    from .materiais import mat as pega
    me.materials.clear(); me.materials.append(pega(mat)); alisa(me, 35 if esp else None); o = _liga(bpy.data.objects.new(nome, me), pai); o['letra_rasa'] = not (esp and not mapa); return o


def _curva(f, eixo, r): f.curva = (eixo, r); return f
def no_cilindro(r, z, ang=-90., sobe=.03):
    """gravação em volta de um corpo cilíndrico, lida de fora. ang em graus: -90 é a frente."""
    return _curva(lambda x, y: ((r + sobe) * math.cos(math.radians(ang) + x / r), (r + sobe) * math.sin(math.radians(ang) + x / r), z + y), 'x', r)
def no_cilindro_em_pe(r, z, ang=-90., sobe=.03):
    """texto de lado, subindo pelo corpo (lata, tubo, caneta). z = altura onde começa."""
    return _curva(lambda x, y: ((r + sobe) * math.cos(math.radians(ang) - y / r), (r + sobe) * math.sin(math.radians(ang) - y / r), z + x), 'y', r)
def na_face(r, z, ang=90., cone=0., sobe=.03, dentro=False):
    """texto em volta de um aro visto de cima (frente de lente, mostrador): a linha de base é o círculo de raio r. dentro = topo das letras para o centro."""
    s = 1 if dentro else -1
    return lambda x, y: ((r - s * y) * math.cos(math.radians(ang) + s * x / r), (r - s * y) * math.sin(math.radians(ang) + s * x / r), z - s * y * cone + sobe)
def no_plano(o=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0)): return lambda a, b: tuple(o[i] + x[i] * a + y[i] * b for i in range(3))
EM_PE = dict(x=(1, 0, 0), y=(0, 0, 1))                                     # no_plano(origem, **EM_PE): de pé, de frente para a câmera


# ---------------------------------------------------------------- recipiente, rótulo, líquido, gota, embalagem
def recipiente(nome, fora, dentro, altura, base=6., boca=None, alt_boca=0., mat='vidro', pai=None, borda=3., fundo=3., parede_cima=2.):
    """vidro com espessura de verdade (é a espessura que dá o brilho de frasco caro). fora e dentro = contornos; base = espessura do fundo; boca = (raio de dentro, raio de fora)."""
    pts = 200; re = lambda C: (lambda q: [q.em(q.comp * i / pts)[0] for i in range(pts)])(Caminho(C, True, 4000)); f, d = re(fora), re(dentro); k = min(range(pts), key=lambda k: sum(math.dist(f[i], d[(i + k) % pts]) for i in range(0, pts, 10))); d = d[k:] + d[:k]; a0 = math.atan2(f[0][1], f[0][0])
    def aro(r, z): return [(r * math.cos(math.atan2(y, x)), r * math.sin(math.atan2(y, x)), z) for x, y in f]
    n = 7; q = [math.pi / 2 * i / n for i in range(n + 1)]; e = lambda C, rec, z: [(x, y, z) for x, y in (desloca(C, -rec) if rec > 1e-6 else C)]; rb = min(borda, altura * .3); A = []
    A += [e(f, rb * (1 - math.sin(a)) * .6, rb * .6 * (1 - math.cos(a))) for a in q] + [e(f, rb * (1 - math.cos(a)), altura - rb + rb * math.sin(a)) for a in q]; topo = altura; rd = min(fundo, (altura - base) * .3); cima = altura - parede_cima
    if boca: ri, ro = boca; A += [aro(ro + 1.2, topo), aro(ro, topo + .8), aro(ro, topo + alt_boca - .5), aro(ro - .5, topo + alt_boca), aro(ri + .4, topo + alt_boca), aro(ri, topo + alt_boca - .4), aro(ri, cima + .6), aro(ri + .8, cima)]
    else: cima = altura
    if boca: A += [e(d, rd * (1 - math.cos(a)), cima - rd + rd * math.sin(a)) for a in q[::-1]]
    else: A += [e(d, .0, altura)]
    A += [e(d, rd * (1 - math.sin(a)), base + rd * (1 - math.cos(a))) for a in q[::-1]]
    return casca(nome, A, mat, pai, liso=40)


def conteudo(nome, dentro, base, nivel, mat='agua', pai=None, fundo=3., folga=.05):
    """o líquido dentro do recipiente: mesmo contorno de dentro, do fundo até o nível (entra um fio de cabelo no vidro, para não sobrar bolha de ar entre os dois)"""
    pts = 200; q = Caminho(dentro, True, 4000); d = [q.em(q.comp * i / pts)[0] for i in range(pts)]; n = 7; rd = min(fundo, (nivel - base) * .3); e = lambda rec, z: [(x, y, z) for x, y in desloca(d, folga - rec)]
    A = [e(rd * (1 - math.sin(math.pi / 2 * i / n)), base - folga + rd * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)] + [e(0, nivel - .5), e(.12, nivel - .22), e(.6, nivel)]
    return casca(nome, A, mat, pai, liso=40)


def rotulo(nome, r, z0, z1, imagem, pai=None, de=-180., ate=180., sobe=.06, **k):
    """a arte enrolada num corpo redondo. de/ate = ângulos (a frente é -90, e o meio da arte cai no meio do arco). k = acabamento (rug, metal_, verniz)."""
    from .materiais import impresso
    a, b = math.radians(de), math.radians(ate); n = max(24, int(128 * (b - a) / TAU)); R = r + sobe; l, h = R * (b - a), z1 - z0; V = [(R * math.cos(a + (b - a) * i / n), R * math.sin(a + (b - a) * i / n), z) for z in (z0, z1) for i in range(n + 1)]
    return malha(nome, V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], impresso(imagem, l, h, centro=False, **k), pai, [((l * i / n, 0), (l * (i + 1) / n, 0), (l * (i + 1) / n, h), (l * i / n, h)) for i in range(n)], 60)


def gotas(nome, onde, n=1200, tam=(.35, 2.2), mat='agua', pai=None, semente=5, escorre=0, altura=.42, aperta=.95):
    """gotas de gelado. onde(u, v) com u, v de 0 a 1 devolve (ponto, normal) na superfície em mm. Muitas pequenas, poucas grandes, sem uma em cima da outra."""
    R = random.Random(semente); V, F, P = [], [], []; cel = {}; g = tam[1] * 2.2; feitas = 0
    def livre(p, r):
        c = tuple(int(math.floor(x / g)) for x in p)
        for i in range(-1, 2):
            for j in range(-1, 2):
                for k in range(-1, 2):
                    for q, s in cel.get((c[0] + i, c[1] + j, c[2] + k), ()):
                        if math.dist(p, q) < (r + s) * aperta: return False
        cel.setdefault(c, []).append((p, r)); return True
    tams = sorted((tam[0] * (tam[1] / tam[0]) ** (R.random() ** 2.6) for _ in range(n)), reverse=True)
    for r in tams:
        for _ in range(14):
            p, nm = onde(R.random(), R.random()); p = tuple(p)
            if livre(p, r): break
        else: continue
        N = Vector(nm).normalized(); cima = Vector((0, 0, 1)) - N * N.z; T = (cima if cima.length > .1 else N.orthogonal()).normalized(); B = N.cross(T); i0 = len(V); m, an = (16, 6) if r > tam[1] * .4 else (10, 4); cai = escorre * R.random() if r > tam[1] * .55 else 0.; gordo = 1 + .12 * R.random()
        for a in range(an):
            h = a / an; rr = r * math.cos(math.asin(h)) if h < 1 else 0
            for j in range(m): t = TAU * j / m; al = math.sin(t); d = T * (al * rr * gordo * (1 + (cai if al > 0 else 0))) + B * (math.cos(t) * rr * (1 - .35 * cai * max(0, al))) + N * (r * altura * (h ** .85) * (1 - .25 * al)); V.append(tuple(Vector(p) + d - N * r * .03))
        V.append(tuple(Vector(p) + N * r * altura * 1.02)); F += [(i0 + a * m + j, i0 + a * m + (j + 1) % m, i0 + (a + 1) * m + (j + 1) % m, i0 + (a + 1) * m + j) for a in range(an - 1) for j in range(m)] + [(i0 + (an - 1) * m + j, i0 + (an - 1) * m + (j + 1) % m, len(V) - 1) for j in range(m)] + [tuple(i0 + j for j in range(m))[::-1]]; feitas += 1
    o = malha(nome, V, F, mat, pai, liso=80); o['gotas'] = feitas; return o


def caixa_aberta(nome, l, a, h, esp=2., mat='papel', pai=None, r=1.2, forro=None, vira=False):
    """tampa ou fundo de caixa rígida (de celular, de joia): paredes com espessura e quina de papel dobrado. vira = boca para baixo (tampa)."""
    n = 5; q = [math.pi / 2 * i / n for i in range(n + 1)]; b = min(.5, esp * .3); C = ret(l, a, r, 6, 2); D = ret(l - 2 * esp, a - 2 * esp, max(.3, r - esp), 6, 2); e = lambda K, d, z: [(x, y, z) for x, y in (desloca(K, -d) if d > 1e-6 else K)]; m = len(C)
    A = [e(C, b * (1 - math.sin(t)), b * (1 - math.cos(t))) for t in q] + [e(C, b * (1 - math.cos(t)), h - b + b * math.sin(t)) for t in q] + [e(D, -b * (1 - math.sin(t)), h - b * (1 - math.cos(t))) for t in q] + [e(D, 0, esp + .3), e(D, .3, esp)]
    o = casca(nome, A, mat, pai, liso=35, mats=[mat, forro or mat], qual=lambda i: 1 if i >= 3 * n + 2 else 0); o.data.polygons[-1].material_index = 1
    if vira: o.data.transform(Matrix.Diagonal((1, -1, -1, 1)) @ Matrix.Translation((0, 0, -h * U))); o.data.update()
    return o


def arte_na_face(nome, l, a, imagem, pai=None, em=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0), **k):
    """a sua arte plana colada numa face (tampa de caixa, frente de produto). em = centro; x e y = para onde a arte aponta."""
    from .materiais import impresso
    f = no_plano(em, x, y); V = [f(-l / 2, -a / 2), f(l / 2, -a / 2), f(l / 2, a / 2), f(-l / 2, a / 2)]; return malha(nome, V, [(0, 1, 2, 3)], impresso(imagem, l, a, **k), pai, [((-l / 2, -a / 2), (l / 2, -a / 2), (l / 2, a / 2), (-l / 2, a / 2))], None)


# ---------------------------------------------------------------- tela, eletrônica, repetição, importação
def tela_acesa(nome, l, a, r, imagem=None, pai=None, z=0., brilho=1.6, cor=(1, 1, 1)):
    """vidro aceso com a interface de verdade (png ou jpg, na proporção l x a). Deitada, olhando para +Z."""
    from .materiais import tela as m
    return chapa(nome, ret(l, a, r), z - .6, z, m(imagem, l, a, brilho, cor), pai, .12)


def placa_eletronica(nome, contorno, chips=(), pai=None, pequenos=90, semente=3, esp=.8, z=0.):
    """placa eletrônica: trilhas em relevo, contatos dourados, chips [(x, y, l, a, h)] e componentes miúdos onde couber. Origem no meio; topo em z + esp."""
    g = grupo(nome, pai, (0, 0, z)); chapa(nome + '_base', contorno, 0, esp, 'placa', g, .06); R = random.Random(semente); xs, ys = [p[0] for p in contorno], [p[1] for p in contorno]; ocupado = [(x, y, l / 2 + .7, a / 2 + .7) for x, y, l, a, h in chips]
    for i, (x, y, l, a, h) in enumerate(chips):
        o = caixa('%s_ci%d' % (nome, i), l, a, h, 'chip', g, .15, .08); o.location = (x * U, y * U, (esp + .05) * U); n = int(l / .9)
        for s in (-1, 1):
            for k in range(n): q = caixa('%s_p%d_%d_%d' % (nome, i, s, k), .34, .5, .1, 'ouro', g, .02, .02); q.location = ((x - l / 2 + (k + .5) * l / n) * U, (y + s * (a / 2 + .18)) * U, esp * U)
    def dentro(x, y, m=.9):
        c = False; n = len(contorno)
        for i in range(n):
            (x1, y1), (x2, y2) = contorno[i], contorno[i - 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
            if math.hypot(x - x1, y - y1) < m: return False
        return c
    feitos = 0; moldes = {}
    for _ in range(pequenos * 12):
        if feitos >= pequenos: break
        l, a, h, mt = R.choice(((1., .5, .45, 'ceramica'), (1., .5, .45, 'ceramica'), (.6, .32, .3, 'ceramica'), (1.6, .8, .7, 'ceramica'), (1.9, 1.2, .9, 'chip'))); gira = R.random() < .5; lx, ly = (a, l) if gira else (l, a); x, y = round(R.uniform(min(xs), max(xs)) * 4) / 4, round(R.uniform(min(ys), max(ys)) * 4) / 4
        if not dentro(x, y) or any(abs(x - ox) < lx / 2 + ow and abs(y - oy) < ly / 2 + oh for ox, oy, ow, oh in ocupado): continue
        ocupado.append((x, y, lx / 2 + .16, ly / 2 + .16)); feitos += 1; ch = (l, a, h, mt)
        if ch not in moldes: c = caixa('m', l * .56, a, h, mt, None, .03, .03); t = caixa('t', l * .26, a * 1.03, h * 1.03, 'estanho', None, .03, .04); moldes[ch] = (c.data, t.data); bpy.data.objects.remove(c); bpy.data.objects.remove(t)
        for k, (d, dx) in enumerate(((moldes[ch][0], 0), (moldes[ch][1], -l * .38), (moldes[ch][1], l * .38))): o = _liga(bpy.data.objects.new('%s_c%d_%d' % (nome, feitos, k), d), g); o.location = ((x + (0 if gira else dx)) * U, (y + (dx if gira else 0)) * U, (esp + .02) * U); o.rotation_euler = (0, 0, math.pi / 2 if gira else 0)
    return g


def bobina(nome, l, a, r, voltas=11, fio=.43, passo=.52, mat='cobre', pai=None, z=0.):
    """espiral chata de fio (carga sem fio, antena, alto-falante)"""
    Q = []; m = 4 * 14
    for k in range(voltas * m): rec = k / m * passo; c = ret(l - 2 * rec, a - 2 * rec, max(1.8, r - rec), 13); p = c[k % len(c)]; Q.append((p[0], p[1], z))
    return tubo(nome, Q, fio / 2, mat, pai, lados=8)


def fura(o, *moldes, junta=False):
    """tira de uma peça a forma das outras: furo, encaixe, entrada de cabo, respiro. Os moldes somem depois. junta = soma em vez de tirar. As peças precisam ser fechadas.
    O molde sem grupo é medido a partir do mesmo ponto que a peça."""
    for k, m in enumerate(moldes):
        if m.parent is None: m.parent = o.parent
        d = o.modifiers.new('furo%d' % k, 'BOOLEAN'); d.operation = 'UNION' if junta else 'DIFFERENCE'; d.object = m; d.solver = 'EXACT'
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; alisa(me, 35)
    for m in moldes: bpy.data.objects.remove(m)
    return o


def copia(o, pai=None, em=(0, 0, 0), gira=(0, 0, 0)):
    """outra peça com a mesma malha (não pesa nada a mais)"""
    n = _liga(bpy.data.objects.new(o.name + '_c', o.data), pai if pai is not None else o.parent); n.location = [c * U for c in em]; n.rotation_euler = [math.radians(g) for g in gira]; return n


def em_volta(o, n, raio=None, z=None, ang=0.):
    """repete a peça em círculo, com a primeira em ang graus"""
    r = raio if raio is not None else math.hypot(o.location.x, o.location.y) / U; h = z if z is not None else o.location.z / U; R = []
    for i in range(n):
        a = math.radians(ang) + TAU * i / n; q = o if i == 0 else _liga(bpy.data.objects.new('%s_%d' % (o.name, i), o.data), o.parent); q.location = (r * math.cos(a) * U, r * math.sin(a) * U, h * U); q.rotation_euler = (0, 0, a); R.append(q)
    return R


def poe(o, x=0., y=0., z=0., gx=0., gy=0., gz=0., tam=1.):
    """posição em mm, giro em graus (na ordem X, Y, Z), tamanho. É o que se chama dentro de quadro()."""
    o.rotation_mode = 'XYZ'; o.location = (x * U, y * U, z * U); o.rotation_euler = (math.radians(gx), math.radians(gy), math.radians(gz)); o.scale = (tam, tam, tam) if not isinstance(tam, (tuple, list)) else tam


def mostra(o, sim=True):
    """liga ou desliga o grupo inteiro"""
    o.hide_render = not sim
    for f in o.children: mostra(f, sim)


def importa(arquivo, tam=None, pai=None, nome=None, gira=(0, 0, 0), liso=35):
    """traz um arquivo 3D (glb, gltf, fbx, obj, stl, usd, usdz, ply), acerta escala, centro e base.
    tam = maior medida, em mm (sem ela, confia na escala do arquivo, em metros). Devolve o grupo, com a base em z = 0."""
    ext = os.path.splitext(arquivo)[1].lower(); antes = set(bpy.data.objects); W = bpy.ops.wm
    {'.glb': lambda: bpy.ops.import_scene.gltf(filepath=arquivo), '.gltf': lambda: bpy.ops.import_scene.gltf(filepath=arquivo), '.fbx': lambda: W.fbx_import(filepath=arquivo) if hasattr(W, 'fbx_import') else bpy.ops.import_scene.fbx(filepath=arquivo), '.obj': lambda: W.obj_import(filepath=arquivo),
     '.stl': lambda: W.stl_import(filepath=arquivo), '.ply': lambda: W.ply_import(filepath=arquivo), '.usd': lambda: W.usd_import(filepath=arquivo), '.usdz': lambda: W.usd_import(filepath=arquivo), '.usdc': lambda: W.usd_import(filepath=arquivo)}[ext]()
    novos = [o for o in bpy.data.objects if o not in antes]; g = grupo(nome or os.path.splitext(os.path.basename(arquivo))[0], pai); ajuste = grupo(g.name + '_ajuste', g)
    for o in [o for o in novos if o.type in ('CAMERA', 'LIGHT')]: novos.remove(o); bpy.data.objects.remove(o)
    for o in novos:
        if o.parent is None: o.parent = ajuste
    ajuste.rotation_euler = [math.radians(a) for a in gira]; bpy.context.view_layer.update(); inv = g.matrix_world.inverted(); C = [inv @ (o.matrix_world @ Vector(c)) for o in novos if o.type == 'MESH' for c in o.bound_box]
    mi, ma = [min(c[i] for c in C) for i in range(3)], [max(c[i] for c in C) for i in range(3)]; maior = max(b - a for a, b in zip(mi, ma)); e = (tam * U / maior) if tam else 1000 * U
    ajuste.scale = (e, e, e); ajuste.location = (-(mi[0] + ma[0]) / 2 * e, -(mi[1] + ma[1]) / 2 * e, -mi[2] * e)
    for o in novos:
        if o.type == 'MESH' and liso: alisa(o.data, liso)
    g['medidas_mm'] = [round((b - a) * e / U, 2) for a, b in zip(mi, ma)]; return g
