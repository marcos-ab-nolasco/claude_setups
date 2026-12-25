# SPDX-License-Identifier: GPL-3.0-or-later
"""As outras ações do 3d.mjs: girar, comparar com a foto, trazer e entregar arquivos 3D, listar os sons do filme."""
import bpy, bmesh, json, math, os, sys, time
import numpy as np
from mathutils import Vector
from estudio import cena
from estudio import *

AQUI = os.path.dirname(os.path.abspath(__file__)); FORM = {'web': '.glb', 'ar': '.usdz', 'jogo': '.fbx', 'impressao': '.stl', 'blend': '.blend'}


def milhar(n): return format(int(n), ',d').replace(',', '.')
def malhas(g): return [o for o in [g, *g.children_recursive] if o.type == 'MESH']
def triangulos(L): return sum(len(p.vertices) - 2 for o in L for p in o.data.polygons)
def e_arquivo(x): return os.path.splitext(x)[1].lower() in ('.glb', '.gltf', '.fbx', '.obj', '.stl', '.ply', '.usd', '.usdz', '.usdc')


def caixa_de(L):
    """menor e maior ponto, em mm"""
    bpy.context.view_layer.update(); C = [o.matrix_world @ Vector(c) for o in L for c in o.bound_box]; return [min(c[i] for c in C) / U for i in range(3)], [max(c[i] for c in C) / U for i in range(3)]


def produto(nome, O):
    """um arquivo 3D, um modelo de modelos/ ou o filme inteiro: devolve o grupo com tudo dentro"""
    if e_arquivo(nome): return importa(os.path.abspath(nome), float(O['tam']) if 'tam' in O else None, gira=[float(x) for x in str(O.get('gira', '0,0,0')).split(',')])
    f = os.path.join(AQUI, 'modelos', nome + '.py')
    if not os.path.exists(f): sys.exit('Não existe modelos/%s.py. Modelos: %s' % (nome, ', '.join(sorted(x[:-3] for x in os.listdir(os.path.join(AQUI, 'modelos')) if x.endswith('.py')))))
    import importlib; m = importlib.import_module('modelos.' + nome); g = grupo(nome); m.faz(g); return g


def mesa(nome, O, seg=6., fps=60):
    """um filme feito na hora: o produto no meio do estúdio, girando uma volta que emenda"""
    tipo = O.get('estudio', 'preto'); F = type('F', (), {})(); F.FILME = dict(dur=seg, fps=fps)
    def monta(c):
        c.g = produto(nome, O); a, b = caixa_de(malhas(c.g)); c.meio = [(x + y) / 2 for x, y in zip(a, b)]; c.raio = math.dist(a, b) / 2; c.prato = grupo('prato'); c.g.parent = c.prato; c.g.location = (-c.meio[0] * U, -c.meio[1] * U, -a[2] * U); c.alt = b[2] - a[2]
        L = estudio(tipo, c.raio, (0, 0, c.alt / 2)); ch = chao('infinito' if tipo == 'branco' else 'espelho', 0, c='#030304' if tipo != 'branco' else None, rug=.2 if tipo != 'branco' else None, tam=c.raio * 60)
        if tipo != 'branco': [nao_ilumina(L[n], ch) for n in ('esq', 'dir', 'frente', 'sol', 'ceu') if n in L]
    def quadro(c, t): poe(c.prato, gz=360 * t / seg + float(O.get('az', 0))); c.cam.orbita((0, 0, c.alt * .48), c.cam.cabe(c.raio, 85, 1.08), 0, float(O.get('el', 12)), lente=85, f=11)
    F.monta, F.quadro = monta, quadro; return F


def gira(nome, O, abre, folha, fala):
    fps, seg = int(O.get('fps', 60)), float(O.get('seg', 6)); pasta = os.path.abspath(O['saida']); os.makedirs(pasta, exist_ok=True); c = cena.abre(mesa(nome, O, seg, fps), O.get('formato', '16x9'), escala=int(O.get('escala', 100)), amostras=int(O.get('amostras', 48)), final=not O.get('rapido'), transparente=bool(O.get('transparente')))
    N = round(seg * fps); fala('filme', N, fps, '%.3f' % seg); falta = [k for k in range(N) if not os.path.exists(os.path.join(pasta, '%05d.png' % k))]
    for i, k in enumerate(falta): t0 = time.time(); cena.renderiza(c, k / fps, os.path.join(pasta, '%05d.png' % k), fps, k + 10); fala('quadro', i + 1, len(falta), '%.2f' % (time.time() - t0))


def voltas(nome, O, abre, folha, fala):
    """quatro lados, de cima e de baixo, numa folha só: é como se confere um modelo"""
    if O.get('barro'): O.setdefault('estudio', 'branco')
    c = cena.abre(mesa(nome, O), O.get('formato', '1x1'), escala=45, amostras=int(O.get('amostras', 32)), borrao=0)
    if O.get('barro'):
        n = materiais.Nos('barro'); n.p(cor='#8d8b86', rug=.8, espec=.2)
        for o in malhas(c.g): o.data.materials.clear(); o.data.materials.append(n.m)
    sai = os.path.abspath(O.get('saida', os.path.join(AQUI, 'saida', os.path.splitext(os.path.basename(nome))[0] + '-voltas.jpg'))); os.makedirs(os.path.dirname(sai), exist_ok=True); A = []
    for i, (az, el) in enumerate(((0, 8), (90, 8), (180, 8), (270, 8), (35, 30), (20, 80))):
        c.filme.quadro = lambda c, t, az=az, el=el: (poe(c.prato, gz=-az), c.cam.orbita((0, 0, c.alt * .48), c.cam.cabe(c.raio, 85, 1.08), 0, el, lente=85)); f = '%s.%d.png' % (sai, i); cena.renderiza(c, 0, f); A.append(f)
    folha(A, [''] * 6, sai, 486, 3); [os.remove(f) for f in A]; a, b = caixa_de(malhas(c.g)); fala('medidas', '%.1f x %.1f x %.1f mm (largura, fundo, altura), %s triângulos' % (*[q - p for p, q in zip(a, b)], milhar(triangulos(malhas(c.g)))))


def compara(nome, O, abre, folha, fala):
    """foto | modelo em barro | os dois juntos: a proporção errada salta aos olhos"""
    import OpenImageIO as oiio
    b = oiio.ImageBuf(os.path.abspath(O['foto'])); b.read(0, 0, True, 'float'); w, h = b.spec().width, b.spec().height; m = 900 / max(w, h); w, h = round(w * m / 2) * 2, round(h * m / 2) * 2; r = oiio.ImageBuf(oiio.ImageSpec(w, h, b.spec().nchannels, 'float')); oiio.ImageBufAlgo.resize(r, b); foto = np.clip(r.get_pixels('float')[..., :3], 0, 1)
    F = cena.le(nome); F.FILME = {**getattr(F, 'FILME', {}), 'formatos': {'foto': (w, h)}}; c = cena.abre(F, 'foto', amostras=24, borrao=0, transparente=True); n = materiais.Nos('barro'); n.p(cor='#c9c7c2', rug=.8, espec=.2); bpy.context.view_layer.material_override = n.m; mundo('#d8dade', .9); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('chao')]
    sai = os.path.abspath(O.get('saida', os.path.join(AQUI, 'saida', 'compara.jpg'))); os.makedirs(os.path.dirname(sai), exist_ok=True); p = sai + '.png'; cena.renderiza(c, float(O.get('t', 0)), p); q = oiio.ImageBuf(p); q.read(0, 0, True, 'float'); k = q.get_pixels('float'); a = k[..., 3:]; barro = k[..., :3] * a + .12 * (1 - a); os.remove(p)
    g = np.abs(np.diff(a[..., 0], axis=0, prepend=0)) + np.abs(np.diff(a[..., 0], axis=1, prepend=0)); borda = np.clip(g + np.roll(g, 1, 0) + np.roll(g, 1, 1), 0, 1)[..., None]; junto = foto * .72 + foto * .28 * (1 - a) + a * .28 * np.array([.25, .55, 1.]); junto = junto * (1 - borda) + borda * np.array([1., .25, .2])
    S = np.concatenate([foto, np.full((h, 6, 3), .2), barro, np.full((h, 6, 3), .2), junto], 1).astype(np.float32); sp = oiio.ImageSpec(S.shape[1], h, 3, 'uint8'); sp.attribute('CompressionQuality', 90); o = oiio.ImageOutput.create(sai); o.open(sai, sp); o.write_image(np.clip(S, 0, 1).copy()); o.close(); fala('folha', sai, '%dx%d' % (S.shape[1], h))


def exame(L):
    """o que costuma dar errado em malha que vem de fora"""
    soltos = abertas = dobradas = 0
    for o in L:
        bm = bmesh.new(); bm.from_mesh(o.data); soltos += sum(not v.link_faces for v in bm.verts); abertas += sum(len(e.link_faces) == 1 for e in bm.edges); dobradas += sum(len(e.link_faces) > 2 for e in bm.edges); bm.free()
    return soltos, abertas, dobradas


def traz(nome, O, abre, folha, fala):
    """arruma um arquivo 3D vindo de fora (Higgsfield, loja, scanner) e guarda em modelos/ como .glb"""
    bpy.ops.wm.read_factory_settings(use_empty=True); f = os.path.abspath(nome); g = importa(f, float(O['tam']) if 'tam' in O else None, gira=[float(x) for x in str(O.get('gira', '0,0,0')).split(',')]); L = malhas(g); t0 = triangulos(L); s, a, d = exame(L)
    fala('antes', '%s triângulos em %d peças, %d materiais, medidas %s mm' % (milhar(t0), len(L), len({m.name for o in L for m in o.data.materials if m}), ' x '.join('%.1f' % x for x in g['medidas_mm']))); fala('exame', '%d pontos soltos, %s bordas abertas, %d encontros de 3 faces' % (s, milhar(a), d))
    for o in L:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(o.dimensions) / max(o.matrix_world.median_scale, 1e-9) * 1e-5); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        if not o.data.uv_layers or O.get('normais'): bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); alisa(o.data, float(O.get('liso', 40)))
    alvo = int(O.get('faces', 0))
    if alvo and triangulos(L) > alvo:
        k = alvo / triangulos(L)
        for o in L: m = o.modifiers.new('menos', 'DECIMATE'); m.ratio = k; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    sai = os.path.join(AQUI, 'modelos', O.get('nome', os.path.splitext(os.path.basename(f))[0]).replace(' ', '-').lower() + '.glb'); salva(sai, 'web'); fala('depois', '%s triângulos, %.1f MB em %s' % (milhar(triangulos(L)), os.path.getsize(sai) / 1e6, sai))


def salva(sai, para):
    """grava o que está na cena. 1 unidade daqui = 10 cm; fora, o arquivo sai em metros (ou em milímetros, na impressão)"""
    for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'EMPTY', 'CURVE') and not o.hide_render)
    r = [o for o in bpy.data.objects if o.parent is None and o.type in ('MESH', 'EMPTY')]; raiz = bpy.data.objects.new('produto', None); bpy.context.scene.collection.objects.link(raiz)
    for o in r: o.parent = raiz
    raiz.select_set(True); raiz.scale = (.1,) * 3 if para != 'impressao' else (100.,) * 3; bpy.context.view_layer.update()
    if para == 'web': bpy.ops.export_scene.gltf(filepath=sai, export_format='GLB', use_selection=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=88)
    elif para == 'ar': bpy.ops.wm.usd_export(filepath=sai, selected_objects_only=True, export_materials=True, generate_preview_surface=True, export_textures_mode='NEW', convert_orientation=True, export_global_forward_selection='NEGATIVE_Z', export_global_up_selection='Y', convert_scene_units='METERS', root_prim_path='/produto', export_lights=False, export_cameras=False, triangulate_meshes=True)
    elif para == 'jogo': bpy.ops.export_scene.fbx(filepath=sai, use_selection=True, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE', apply_scale_options='FBX_SCALE_ALL')
    elif para == 'impressao': bpy.ops.wm.stl_export(filepath=sai, export_selected_objects=True, apply_modifiers=True, global_scale=1.)


def exporta(nome, O, abre, folha, fala):
    para = O.get('para', 'web')
    if para not in FORM: sys.exit('--para: ' + ', '.join(FORM))
    base = os.path.splitext(os.path.basename(nome))[0]; sai = os.path.abspath(O.get('saida', os.path.join(AQUI, 'saida', base + FORM[para]))); os.makedirs(os.path.dirname(sai), exist_ok=True)
    if para == 'blend':
        c = abre(borrao=0) if not (e_arquivo(nome) or os.path.exists(os.path.join(AQUI, 'modelos', nome + '.py'))) else cena.abre(mesa(nome, O), '16x9'); c.filme.quadro(c, float(O.get('t', 0))); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sai, compress=True)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True); g = produto(nome, O); L = malhas(g)
        if para == 'impressao':
            rasas = [o for o in L if o.get('letra_rasa')]; L = [o for o in L if o not in rasas]; [setattr(o, 'hide_render', True) for o in rasas]
            if rasas: fala('aviso', 'deixei de fora %d textos sem espessura (para imprimir, use texto(..., esp=.6))' % len(rasas))
        s, a, d = exame(L); simplifica(); salva(sai, para); fala('modelo', '%s triângulos, %d peças' % (milhar(triangulos(L)), len(L)))
        if para == 'impressao': fala('aviso', 'malha fechada: pronta para fatiar' if not a and not d else '%s bordas abertas e %d encontros de 3 faces: o fatiador pode reclamar; passe o reparo dele' % (milhar(a), d))
    fala('salvo', sai, '%.2f MB' % (os.path.getsize(sai) / 1e6))


def sons(nome, O, abre, folha, fala):
    F = cena.le(nome); i = getattr(F, 'FILME', {}); S = getattr(F, 'SOM', None); fala('som', json.dumps(dict(dur=i.get('dur', 10.), efeitos=S() if callable(S) else S)))


def checa(nome, O, abre, folha, fala):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.engine = 'CYCLES'; fala('blender', bpy.app.version_string); fala('placa', cena.dispositivo())


def roda(acao, nome, O, abre, folha, fala):
    f = dict(gira=gira, voltas=voltas, compara=compara, importa=traz, exporta=exporta, sons=sons, checa=checa).get(acao)
    if f is None: sys.exit('Ação desconhecida: ' + acao)
    f(nome, O, abre, folha, fala)
