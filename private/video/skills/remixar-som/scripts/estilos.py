"""Estilos de destino. Batida em 16 passos por compasso: cada algarismo é a força (1 a 9) e o ponto é silêncio.
Vários padrões se revezam a cada compasso. Serve de modelo: um estilo novo é só outro dicionário (veja references/estilos.md)."""
BASE = dict(bpm=(90, 130), bumbo=["9.......9......."], caixa=["....9.......9..."], palma=[], chimbal=["5.3.5.3.5.3.5.3."], aberto=[], perc=[], som_bumbo="seco", som_caixa="caixa", som_perc="conga", baixo="redondo", notas_baixo=["9.......9......."], oitava_baixo=0,
            acorde="tapete", notas_acorde=["9..............."], progressao=[0, 5, 2, 6], modo="menor", bomba=.5, balanco=0., volume=-10., voz="limpa", sala=.5, grave=0., brilho=0., corte_topo=20000, mix={}, original=dict(harmonia=1., bateria=0.), curva=[0] * 9, kit={})
E = {
 "trap": dict(bpm=(130, 160), meio=1, bumbo=["9.....8...9.....", "9..6..9.......8."], caixa=["........9......."], chimbal=["8.5.8.5.8.5.8.5.", "8.5.8.5.8.5.5678"], aberto=["....4..........."], som_bumbo="grave", baixo="808", notas_baixo=["9.....9...9.....", "9..9..9.......9."], acorde="dedilhado", notas_acorde=["9..5..6...5..4.."], voz="dobrada", bomba=.45, volume=-9.5),
 "phonk": dict(bpm=(125, 145), bumbo=["9...9...9...9...", "9...9...9...9.7."], caixa=["....9.......9..."], palma=["....7.......7..."], chimbal=["..7...7...7...7."], perc=["9..6..8...6.7...", "9..6..8...9.7.6."], som_bumbo="sujo", som_perc="sino", baixo="sujo", notas_baixo=["9..9..9...9.9..."], acorde="", voz="monstro", bomba=.7, volume=-8.5, mix=dict(perc=3)),
 "house": dict(bpm=(120, 128), bumbo=["9...9...9...9..."], caixa=[], palma=["....9.......9..."], chimbal=["3.3.3.3.3.3.3.3."], aberto=["..8...8...8...8."], som_bumbo="quatro", baixo="redondo", notas_baixo=["..9..9....9..9..", "..9..9....9.9.9."], oitava_baixo=1, acorde="estocada", notas_acorde=["9..8..8...9.....", "..8..8....8..8.."], bomba=.65, volume=-9.5),
 "techno": dict(bpm=(128, 142), bumbo=["9...9...9...9..."], caixa=[], palma=["............7...", "....6.......7..."], chimbal=["4.4.4.4.4.4.4.4."], aberto=["..8...8...8...8."], perc=["...5..5...5..5.."], som_bumbo="grave", som_perc="estalo", baixo="acido", notas_baixo=["..9.99..9.9..99.", "..9.99.99.9..9.9"], acorde="estocada", notas_acorde=["......7........."], voz="picada", bomba=.75, sala=.8, volume=-9.),
 "hardstyle": dict(bpm=(148, 160), bumbo=["9...9...9...9...", "9...9...9...9.9."], caixa=[], palma=["....6.......6..."], chimbal=[], aberto=["..8...8...8...8."], som_bumbo="hard", baixo="serra", notas_baixo=["..9...9...9...9."], acorde="parede", notas_acorde=["9..9..9.9..9..9."], voz="monstro", bomba=.85, volume=-8.5, mix=dict(bumbo=1.5, acordes=1)),
 "drum and bass": dict(bpm=(170, 176), bumbo=["9.........8.....", "9.........8..5.."], caixa=["....9.......9...", "....9..3.3..9..."], chimbal=["7.5.7.5.7.5.7.5."], perc=["...2..2..2....2."], som_bumbo="curto", som_perc="estalo", baixo="reese", notas_baixo=["9.......9.......", "9.....9.....9..."], acorde="tapete", bomba=.4, volume=-9.),
 "funk": dict(bpm=(128, 136), bumbo=["9.....7.9.7.....", "9.....7.9.7...8."], caixa=["...8..8.....9...", "...8..8...6.9..."], chimbal=["..4...4...4...4."], perc=["...7..7...7.7...", "...7..7...7.7.77"], som_bumbo="sujo", baixo="808", notas_baixo=["9.....7.9.7....."], acorde="", voz="picada", bomba=.5, sala=.25, volume=-8.5, mix=dict(perc=2, voz=1.5)),
 "reggaeton": dict(bpm=(88, 102), bumbo=["9...9...9...9..."], caixa=["...9..9....9..9."], chimbal=["5.5.5.5.5.5.5.5."], som_bumbo="seco", baixo="redondo", notas_baixo=["9..9..9.9..9..9.", "9..9..9.9......."], acorde="dedilhado", notas_acorde=["9..7..7.9..7..7."], progressao=[0, 5, 2, 6], bomba=.45, volume=-9.5),
 "lofi": dict(bpm=(70, 90), bumbo=["9......6..8.....", "9.....5...8..4.."], caixa=["....8.......8..."], chimbal=["6.4.6.4.6.4.6.4."], som_bumbo="macio", som_caixa="macia", baixo="redondo", notas_baixo=["9......6..8....."], acorde="piano", notas_acorde=["9.........5.....", "9.....6........."], progressao=[3, 4, 2, 5], modo="maior", bomba=.35, balanco=.3, volume=-13., corte_topo=9500, sala=.35, chiado=1),
 "synthwave": dict(bpm=(96, 118), bumbo=["9...9...9...9..."], caixa=["....9.......9..."], chimbal=["6.4.6.4.6.4.6.4."], som_bumbo="seco", baixo="serra", notas_baixo=["9.7.7.7.9.7.7.7."], acorde="tapete", progressao=[0, 5, 2, 6], bomba=.5, sala=1., volume=-10.5),
 "disco": dict(bpm=(112, 124), bumbo=["9...9...9...9..."], caixa=["....8.......8..."], palma=["....5.......5..."], chimbal=["6.4.6.4.6.4.6.4."], aberto=["..8...8...8...8."], som_bumbo="quatro", baixo="redondo", notas_baixo=["9.7.9.7.9.7.9.7."], oitava_baixo=1, salto=1, acorde="estocada", notas_acorde=["..8.8...8..8...."], bomba=.4, original=dict(harmonia=1., bateria=.35)),
 "ambiente": dict(bpm=(60, 100), bumbo=[], caixa=[], chimbal=[], baixo="redondo", notas_baixo=["9..............."], acorde="tapete", voz="lenta", bomba=0., sala=1.6, volume=-16., corte_topo=11000),
 "trailer": dict(bpm=(70, 100), bumbo=["9.....9.9.......", "9.....9.9...99.."], caixa=["........9......."], chimbal=[], perc=["9.6.6.9.6.6.9.6."], som_bumbo="grave", som_perc="conga", baixo="serra", notas_baixo=["9...9...9...9..."], acorde="parede", notas_acorde=["9......."], voz="dobrada", bomba=.4, sala=1.5, volume=-10.),
 "lento com eco": dict(fita=.84, sala=1.6, volume=-13., grave=2., corte_topo=12000),
 "acelerado": dict(fita=1.25, sala=.25, volume=-10., brilho=1.5),
}
CURVA = {"trap": [1.5, 1, 0, 0, 0, 0, 0, 0, 0], "phonk": [1.5, 1, 0, 0, 0, 0, .5, .5, 0], "funk": [1.5, 1, 0, 0, 0, 0, .5, .5, 0], "reggaeton": [1, .5, 0, 0, 0, 0, 0, 0, 0],
         "house": [0, .5, 0, 0, 0, 0, 0, .5, .5], "techno": [0, .5, 0, -.5, 0, 0, 0, .5, .5], "disco": [0, 0, 0, 0, 0, 0, 0, .5, .5], "synthwave": [0, 0, 0, .5, 0, 0, 0, 0, .5],
         "hardstyle": [0, 0, 0, 0, 0, .5, 1, .5, 0], "drum and bass": [0, .5, 0, 0, 0, 0, 0, .5, 1], "trailer": [1, 1, 0, 0, 0, 0, 0, 0, 0],
         "lofi": [.5, 0, 0, 1, 1, 0, -2, -5, -9], "ambiente": [0, 0, 0, .5, .5, 0, -1, -2, -3]}
for _n, _c in CURVA.items(): E[_n]["curva"] = _c
# sons gravados de cada estilo (pasta sons/). Sem a pasta, ou com o valor "", o som é sintetizado como antes
KIT = {"trap": dict(bumbo="808", caixa="808", palma="palmas", chimbal="808", aberto="808"),
       "phonk": dict(bumbo="808", caixa="808", palma="808", chimbal="808", aberto="808", perc="sino"),
       "house": dict(bumbo="clube", caixa="acustica", palma="palmas", chimbal="acustico", aberto="acustico"),
       "techno": dict(bumbo="clube", caixa="seca", palma="808", chimbal="808", aberto="808", perc="estalo"),
       "hardstyle": dict(bumbo="", palma="palmas", chimbal="acustico", aberto="acustico"),
       "drum and bass": dict(bumbo="acustico", caixa="seca", palma="palmas", chimbal="acustico", aberto="acustico", perc="estalo"),
       "funk": dict(bumbo="808", caixa="808", palma="uma", chimbal="808", aberto="808", perc="estalo"),
       "reggaeton": dict(bumbo="808", caixa="808", palma="palmas", chimbal="808", aberto="808", perc="conga"),
       "lofi": dict(bumbo="soul", caixa="soul", palma="uma", chimbal="soul", aberto="soul"),
       "synthwave": dict(bumbo="acustico", caixa="grande", palma="palmas", chimbal="acustico", aberto="acustico"),
       "disco": dict(bumbo="acustico", caixa="acustica", palma="palmas", chimbal="acustico", aberto="acustico", perc="conga"),
       "ambiente": dict(), "trailer": dict(bumbo="orquestra", caixa="grande", chimbal="acustico", perc="tom")}
for _n, _k in KIT.items(): E[_n]["kit"] = _k
APELIDO = {"slowed": "lento com eco", "slowed reverb": "lento com eco", "slowed + reverb": "lento com eco", "nightcore": "acelerado", "sped up": "acelerado", "dnb": "drum and bass", "lo-fi": "lofi", "lo fi": "lofi", "funk brasileiro": "funk", "funk mandelao": "funk", "eletronica": "house", "edm": "house", "ambient": "ambiente", "cinematico": "trailer", "epico": "trailer", "anos 80": "synthwave"}
def pega(nome):
    import json, os, sys, unicodedata
    if isinstance(nome, dict): return {**BASE, **(pega(nome["base"]) if "base" in nome else {}), **nome}
    if str(nome).endswith(".json"):
        with open(nome, encoding="utf-8") as f: return pega(json.load(f))
    n = "".join(c for c in unicodedata.normalize("NFD", str(nome).lower().strip()) if unicodedata.category(c) != "Mn").replace("&", "and"); n = APELIDO.get(n, n)
    if n not in E: sys.exit("Não conheço o estilo '%s'. Prontos: %s. Para outro, escreva um .json como em references/estilos.md" % (nome, ", ".join(E)))
    return {**BASE, **E[n], "nome": n}
