# SPDX-License-Identifier: GPL-3.0-or-later
"""Abre um filme, põe tudo no lugar do instante t (com borrão de movimento de verdade) e renderiza."""
import bpy, importlib.util, math, os, sys, time
from types import SimpleNamespace
from .luz import Camera, mundo
from .materiais import AQUI

FORMATOS = {'16x9': (1920, 1080), '9x16': (1080, 1920), '1x1': (1080, 1080), '4x5': (1080, 1350)}
PLACAS = ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI')


def dispositivo():
    """liga a melhor placa de vídeo; sem nenhuma, usa o processador"""
    if os.environ.get('BLENDER_CPU'): return 'CPU'
    pf = bpy.context.preferences.addons['cycles'].preferences
    for t in PLACAS:
        try: pf.compute_device_type = t; pf.get_devices()
        except TypeError: continue
        d = [x for x in pf.devices if x.type == t]
        if d:
            for x in pf.devices: x.use = x.type == t
            if t == 'METAL' and hasattr(pf, 'kernel_optimization_level'): pf.kernel_optimization_level = os.environ.get('BLENDER_METAL', 'OFF')      # no Mac, recompilar no meio do filme derruba o Blender
            return '%s (%s)' % (t, d[0].name)
    return 'CPU'


def prepara(W, H, escala=100, amostras=64, transparente=False, borrao=.5, final=False):
    """cena vazia com o render acertado para produto"""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; onde = dispositivo(); c.device = 'CPU' if onde == 'CPU' else 'GPU'
    def tenta(o, a, v):
        try: setattr(o, a, v)
        except (AttributeError, TypeError): pass
    c.samples = amostras; c.use_adaptive_sampling = True; c.adaptive_threshold = float(os.environ.get('RUIDO', .03 if final else .05)); c.adaptive_min_samples = 12; c.use_denoising = True; tenta(c, 'denoiser', 'OPENIMAGEDENOISE'); tenta(c, 'denoising_use_gpu', onde != 'CPU'); tenta(c, 'denoising_input_passes', 'RGB_ALBEDO_NORMAL'); tenta(c, 'denoising_prefilter', 'ACCURATE' if final else 'FAST'); tenta(c, 'denoising_quality', 'HIGH' if final else 'BALANCED')
    c.max_bounces = 12; c.glossy_bounces = 5; c.diffuse_bounces = 2; c.transmission_bounces = 12; c.transparent_max_bounces = 48; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 8; c.blur_glossy = .5
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, escala; r.film_transparent = transparente; c.film_transparent_glass = transparente; c.film_transparent_roughness = .1; r.use_motion_blur = borrao > 0; r.motion_blur_shutter = max(.01, borrao); r.use_persistent_data = False;                              # ligado, o Blender 5.3 cai no Mac quando uma peça entra ou sai de cena; desligado, o tempo é o mesmo
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if transparente else 'RGB'; r.image_settings.color_depth = '8'; r.dither_intensity = 1.
    v = s.view_settings; tenta(v, 'view_transform', 'AgX'); tenta(v, 'look', 'AgX - Medium High Contrast'); mundo((0, 0, 0)); return onde


def le(nome):
    """filmes/<nome>.py → módulo"""
    f = nome if nome.endswith('.py') else os.path.join(AQUI, 'filmes', nome + '.py')
    if not os.path.exists(f): sys.exit('Não existe %s. Filmes: %s' % (f, ', '.join(sorted(x[:-3] for x in os.listdir(os.path.join(AQUI, 'filmes')) if x.endswith('.py')))))
    if AQUI not in sys.path: sys.path.insert(0, AQUI)
    sp = importlib.util.spec_from_file_location('filme_' + os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


class Cena(SimpleNamespace):
    """o c que o filme recebe: c.W, c.H, c.vertical, c.fps, c.dur, c.cam e o que você quiser guardar nele"""


def abre(nome, formato='16x9', **k):
    F = le(nome) if isinstance(nome, str) else nome; info = getattr(F, 'FILME', {}); W, H = info.get('formatos', {}).get(formato) or FORMATOS[formato]; onde = prepara(W, H, **k)
    c = Cena(W=W, H=H, formato=formato, vertical=H > W, fps=info.get('fps', 60), dur=info.get('dur', 10.), filme=F, onde=onde); c.cam = Camera(W, H); t0 = time.time(); F.monta(c); c.montou = time.time() - t0
    if not hasattr(F, 'quadro'): F.quadro = lambda c, t: None
    return c


def _estado(): return {o.name: (tuple(o.location), tuple(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else tuple(o.rotation_euler), tuple(o.scale)) for o in bpy.data.objects}


def posiciona(c, t, fps=None, n=10):
    """põe a cena no instante t e grava, só nas peças que se mexem, onde elas estavam meio quadro antes e depois: é daí que sai o borrão"""
    q, d, s = c.filme.quadro, .5 / (fps or c.fps), bpy.context.scene
    for nome in getattr(c, '_andou', ()):
        if nome in bpy.data.objects: bpy.data.objects[nome].animation_data_clear()
    c._andou = []
    if s.render.use_motion_blur:
        q(c, t - d); a = _estado(); q(c, t + d); b = _estado(); q(c, t); m = _estado()
        for nome, v in m.items():
            if a.get(nome, v) == v and b.get(nome, v) == v: continue
            o = bpy.data.objects[nome]; gira = 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler'
            for x, f in ((a.get(nome, v), n - .5), (b.get(nome, v), n + .5), (v, n)):
                g = x[1]
                if len(g) == 4 and sum(p * w for p, w in zip(g, v[1])) < 0: g = [-p for p in g]
                for cam, val in (('location', x[0]), (gira, g), ('scale', x[2])): setattr(o, cam, val); o.keyframe_insert(cam, frame=f)
            c._andou.append(nome)
    else: q(c, t)
    s.frame_set(n)


def renderiza(c, t, arquivo, fps=None, n=10):
    posiciona(c, t, fps, n); s = bpy.context.scene; s.cycles.seed = n; s.render.filepath = arquivo + '.parte.png'; bpy.ops.render.render(write_still=True); os.replace(arquivo + '.parte.png', arquivo)
