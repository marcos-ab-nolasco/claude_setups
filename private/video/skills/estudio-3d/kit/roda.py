# SPDX-License-Identifier: GPL-3.0-or-later
# Roda dentro do Blender (quem chama é o 3d.mjs): blender -b --factory-startup --python-exit-code 3 -P roda.py -- <ação> <filme> [--opção valor]
import bpy, json, math, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
if bpy.app.version < (5, 0, 0): sys.exit('Este é o Blender %s. O kit precisa do 5 ou mais novo (é grátis): atualize em blender.org, ou aponte a variável BLENDER para o novo.' % bpy.app.version_string)
import numpy as np
from estudio import cena
from estudio import *

A = sys.argv[sys.argv.index('--') + 1:]; ACAO, FILME = A[0], (A[1] if len(A) > 1 and not A[1].startswith('--') else 'exemplo'); O = {}; i = 1
while i < len(A):
    if A[i].startswith('--'):
        v = A[i + 1] if i + 1 < len(A) and not A[i + 1].startswith('--') else True; O[A[i][2:]] = v; i += 1 if v is True else 2
    else: i += 1
num = lambda k, d: float(O.get(k, d)); fala = lambda *a: print('@', *a, flush=True)


def le_png(f):
    import OpenImageIO as oiio; b = oiio.ImageBuf(f); b.read(0, 0, True, 'float'); return b


LETRA = dict(zip('0123456789.:-s%', ('0E11131519110E', '040C040404040E', '0E11010204081F', '1F02040201110E', '02060A121F0202', '1F101E0101110E', '0608101E11110E', '1F010204080808', '0E11110E11110E', '0E11110F01020C', '00000000000C0C', '000C0C000C0C00', '0000001F000000', '00000F100E011E', '18190204081303')))


def escreve(S, x, y, txt, c=(1., .82, .2), e=2):
    """número em pontinhos, desenhado direto na imagem (não depende de fonte nenhuma)"""
    larg = sum(3 if ch == ' ' else 6 for ch in txt) * e; S[y - 4:y + 7 * e + 4, x - 4:x + larg + 2] *= .25
    for ch in txt:
        if ch in LETRA:
            for i in range(7):
                b = int(LETRA[ch][i * 2:i * 2 + 2], 16)
                for j in range(5):
                    if b >> (4 - j) & 1: S[y + i * e:y + (i + 1) * e, x + j * e:x + (j + 1) * e] = c
        x += (3 if ch == ' ' else 6) * e


def folha(arqs, rotulos, saida, larg, col):
    """junta as fotos numa folha só, com o tempo escrito em cada uma"""
    import OpenImageIO as oiio
    col = min(col, len(arqs)); B = [le_png(f) for f in arqs]; w, h = int(larg), round(larg * B[0].spec().height / B[0].spec().width); lin = -(-len(B) // col); g = 6; S = np.full((lin * (h + g) - g, col * (w + g) - g, 3), .16, np.float32)
    for k, (b, r) in enumerate(zip(B, rotulos)):
        d = oiio.ImageBuf(oiio.ImageSpec(w, h, b.spec().nchannels, 'float')); oiio.ImageBufAlgo.resize(d, b); a = d.get_pixels('float')
        if a.shape[2] == 4: a = a[..., :3] * a[..., 3:] + (1 - a[..., 3:]) * .06
        y, x = k // col * (h + g), k % col * (w + g); S[y:y + h, x:x + w] = np.clip(a[..., :3], 0, 1)
        if r: escreve(S, x + 10, y + 10, str(r))
    sp = oiio.ImageSpec(S.shape[1], S.shape[0], 3, 'uint8'); sp.attribute('CompressionQuality', 88); sp.attribute('oiio:ColorSpace', 'sRGB'); o = oiio.ImageOutput.create(saida); o.open(saida, sp); o.write_image(S); o.close(); fala('folha', saida, '%dx%d' % (S.shape[1], S.shape[0]))


def barro():
    """tudo da mesma massa cinza: mostra a forma sem o material para distrair"""
    n = materiais.Nos('barro'); n.p(cor='#b9b7b2', rug=.75, espec=.25); bpy.context.view_layer.material_override = n.m


def abre(**k):
    c = cena.abre(FILME, O.get('formato', '16x9'), **k); fala('placa', c.onde); fala('montou', '%.1f s, %d peças, %s triângulos' % (c.montou, sum(o.type == 'MESH' for o in bpy.data.objects), format(sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons), ',d').replace(',', '.')))
    if O.get('barro'): barro()
    return c


def tempos(c):
    if 't' in O: return [float(x) for x in str(O['t']).split(',')]
    a, b, n = num('de', 0), num('ate', c.dur), int(num('n', 12)); return [a + (b - a) * k / max(1, n - 1) for k in range(n)]


def fotos():
    larg = int(num('largura', 480)); W = cena.FORMATOS.get(O.get('formato', '16x9'), (1920, 1080))[0]; c = abre(escala=max(5, min(100, round(larg / W * 100))), amostras=int(num('amostras', 32)), borrao=0 if O.get('nitido') else .5, transparente=bool(O.get('transparente')))
    sai = os.path.abspath(O.get('saida', os.path.join(AQUI, 'saida', 'fotos.jpg'))); pasta = os.path.splitext(sai)[0] + '_fotos'; os.makedirs(pasta, exist_ok=True); T = tempos(c); arqs = []
    for k, t in enumerate(T): f = os.path.join(pasta, '%02d.png' % k); t0 = time.time(); cena.renderiza(c, t, f, n=k + 10); arqs.append(f); fala('foto', k + 1, len(T), 't=%.2f' % t, '%.1f s' % (time.time() - t0))
    folha(arqs, ['%.2f s' % t for t in T], sai, larg, int(num('colunas', 4 if larg < 400 else 3)))


def quadros():
    info = getattr(cena.le(FILME), 'FILME', {}); fps = num('fps', info.get('fps', 60)); pasta = os.path.abspath(O['saida']); os.makedirs(pasta, exist_ok=True); c = abre(escala=int(num('escala', 100)), amostras=int(num('amostras', info.get('amostras', 64))), final=not O.get('rapido'), transparente=bool(O.get('transparente'))); N = round(c.dur * fps); a, b = round(num('de', 0) * fps), round(num('ate', c.dur) * fps); feitos = 0
    fala('filme', N, fps, '%.3f' % c.dur)
    falta = [k for k in range(a, min(b, N)) if not os.path.exists(os.path.join(pasta, '%05d.png' % k))]
    for k in falta: t0 = time.time(); cena.renderiza(c, k / fps, os.path.join(pasta, '%05d.png' % k), fps, k + 10); feitos += 1; fala('quadro', feitos, len(falta), '%.2f' % (time.time() - t0))


if __name__ == '__main__':
    {'fotos': fotos, 'quadros': quadros}[ACAO]() if ACAO in ('fotos', 'quadros') else __import__('acoes').roda(ACAO, FILME, O, abre, folha, fala)
