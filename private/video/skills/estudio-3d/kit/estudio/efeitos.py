# SPDX-License-Identifier: GPL-3.0-or-later
"""Efeitos que entram nos materiais do produto: raio X, corte e nascimento. Todos obedecem a um número em mm, que você muda em quadro()."""
import bpy
from .materiais import cor, mat
U = .01


def _malhas(x):
    if not isinstance(x, (list, tuple)): x = [x]
    R = []
    for o in x:
        if o.type in ('MESH', 'CURVE'): R.append(o)
        R += _malhas(list(o.children))
    return R


def _mundo(o):
    """onde o objeto está agora, sem esperar o Blender atualizar a cena"""
    m = o.matrix_basis.copy(); return _mundo(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m


class _Efeito:
    """troca cada material das peças por uma cópia com o efeito dentro; um controle só manda em todas"""
    def __init__(s, pecas, ref, eixo, so=None):
        s.ref, s.eixo = ref, 'xyz'.index(eixo.lower()); s.ctl = bpy.data.node_groups.new('controle', 'ShaderNodeTree'); s.ctl.interface.new_socket('pos', in_out='OUTPUT', socket_type='NodeSocketFloat'); s.ctl.interface.new_socket('forca', in_out='OUTPUT', socket_type='NodeSocketFloat'); s.ctl.interface.new_socket('eixo', in_out='OUTPUT', socket_type='NodeSocketVector')
        go = s.ctl.nodes.new('NodeGroupOutput'); s.v = [s.ctl.nodes.new('ShaderNodeValue') for _ in range(2)]
        for i, v in enumerate(s.v): s.ctl.links.new(v.outputs[0], go.inputs[i])
        s.e = s.ctl.nodes.new('ShaderNodeCombineXYZ'); s.ctl.links.new(s.e.outputs[0], go.inputs[2])
        feitos = {}
        for o in _malhas(pecas):
            if so and not so(o): continue
            if o.data.users > 1 and not o.data.get('_fx'): pass
            for i, ms in enumerate(o.material_slots):
                m = ms.material
                if m is None: continue
                if m.name not in feitos: n = m.copy(); n.name = m.name + '_fx'; feitos[m.name] = n; s.veste(n, o)
                ms.link = 'OBJECT'; ms.material = feitos[m.name]
    def base(s, m):
        """devolve (árvore, ligar, shader atual, entrada da saída, distância ao plano em mm, forca)"""
        nt = m.node_tree; L = nt.links; sai = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); de = sai.inputs[0].links[0].from_socket; g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = s.ctl
        tc = nt.nodes.new('ShaderNodeTexCoord'); tc.object = s.ref; sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
        def c(op, a, b=None):
            n = nt.nodes.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        return nt, L, de, sai.inputs[0], c('SUBTRACT', c('DIVIDE', sp.outputs[s.eixo], U), g.outputs[0]), g.outputs[1], c
    def pos(s, mm):
        s.v[0].outputs[0].default_value = mm
        for i, x in enumerate(_mundo(s.ref).col[s.eixo].xyz.normalized()): s.e.inputs[i].default_value = x
    def forca(s, k): s.v[1].outputs[0].default_value = k


class raio_x(_Efeito):
    """x = raio_x(produto, ref=produto, eixo='x'); x.pos(mm): de um lado do plano, o produto vira vidro aceso nas bordas e mostra o miolo. x.forca(0..2)"""
    CORES = {'cobre': ((1., .52, .22), 2.2), 'ouro': ((1., .70, .34), 1.8), 'latao': ((1., .70, .34), 1.6), 'placa': ((.7, .86, 1.), .7), 'chip': ((.8, .9, 1.), .5)}
    def __init__(s, pecas, ref, eixo='x', tom=(.80, .90, 1.), linha=.9): s.tom, s.linha = tom, linha; super().__init__(pecas, ref, eixo); s.pos(-1e4); s.forca(1.)
    def veste(s, m, o):
        nt, L, de, sai, d, f, c = s.base(m); N = nt.nodes.new; k, g = s.CORES.get(m.name.split('_fx')[0].split('.')[0], (s.tom, .5)); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; borda = c('MULTIPLY', c('POWER', lw.outputs['Facing'], 2.6), g); risca = c('MULTIPLY', c('POWER', c('MAXIMUM', c('SUBTRACT', 1., c('DIVIDE', c('ABSOLUTE', d), 1.4)), 0.), 2.), s.linha)
        e = N('ShaderNodeEmission'); e.inputs[0].default_value = cor(k); L.new(c('MULTIPLY', f, c('ADD', borda, risca)), e.inputs[1]); t, a, mx = N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeMixShader'); L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1])
        L.new(c('LESS_THAN', d, 0.), mx.inputs[0]); L.new(de, mx.inputs[1]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], sai)


class corte(_Efeito):
    """c = corte(produto, ref=produto, eixo='y'); c.pos(mm): some tudo que está antes do plano, e o miolo aparece cortado, com a face do corte pintada.
    forca(0) desliga. Deixe inteiras as peças que devem aparecer completas (vidros, parafusos): passe só as outras."""
    def __init__(s, pecas, ref, eixo='y', c='#8e9196', menor=True, luz=.55): s.c, s.menor, s.luz = c, menor, luz; super().__init__(pecas, ref, eixo); s.pos(-1e4); s.forca(1.)
    def veste(s, m, o):
        nt, L, de, sai, d, f, c = s.base(m); N = nt.nodes.new; g = N('ShaderNodeNewGeometry'); pinta = N('ShaderNodeEmission'); pinta.inputs[0].default_value = cor(s.c); pinta.inputs[1].default_value = s.luz
        a, b, t = N('ShaderNodeMixShader'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'); L.new(c('MULTIPLY', g.outputs['Backfacing'], f), a.inputs[0]); L.new(de, a.inputs[1]); L.new(pinta.outputs[0], a.inputs[2]); L.new(c('MULTIPLY', c('LESS_THAN' if s.menor else 'GREATER_THAN', d, 0.), f), b.inputs[0]); L.new(a.outputs[0], b.inputs[1]); L.new(t.outputs[0], b.inputs[2]); L.new(b.outputs[0], sai)


class nasce(_Efeito):
    """n = nasce(peca, ref=peca, eixo='z'); n.pos(mm): a peça existe só até ali, com a borda acesa enquanto cresce. É o "impresso no ar".
    some = True faz o contrário (a peça existe só dali para a frente). Os dois juntos, com o mesmo pos, transformam um produto no outro.
    Face chata e paralela ao plano (fundo de caixa, tampo) não acende, senão vira um clarão de um quadro; chapado = True deixa acender."""
    def __init__(s, pecas, ref, eixo='z', c=(1., 1., 1.), largura=.8, desfia=.6, some=False, chapado=False): s.c, s.l, s.desfia, s.some, s.chapado = c, largura, desfia, some, chapado; super().__init__(pecas, ref, eixo); s.pos(-1e4 if some else 1e4); s.forca(6.)
    def veste(s, m, o):
        nt, L, de, sai, d, f, c = s.base(m); N = nt.nodes.new; tx = N('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 60.; tc = N('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], tx.inputs['Vector']); d = c('ADD', d, c('MULTIPLY', c('SUBTRACT', tx.outputs[0], .5), 4 * s.desfia)); d = c('MULTIPLY', d, -1.) if s.some else d; e, t, a, b = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeMixShader')
        if not s.chapado:
            g = N('ShaderNodeNewGeometry'); dp = N('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; L.new(g.outputs['True Normal'], dp.inputs[0]); L.new(f.node.outputs[2], dp.inputs[1]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
            for i, x in enumerate((.8, .97, 1., 0.), 1): mr.inputs[i].default_value = x
            L.new(c('ABSOLUTE', dp.outputs['Value']), mr.inputs[0]); f = c('MULTIPLY', f, mr.outputs[0])
        e.inputs[0].default_value = cor(s.c); L.new(c('MULTIPLY', f, c('POWER', c('MAXIMUM', c('ADD', 1., c('DIVIDE', d, s.l)), 0.), 3.)), e.inputs[1]); L.new(de, a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(c('GREATER_THAN', d, 0.), b.inputs[0]); L.new(a.outputs[0], b.inputs[1]); L.new(t.outputs[0], b.inputs[2]); L.new(b.outputs[0], sai)
