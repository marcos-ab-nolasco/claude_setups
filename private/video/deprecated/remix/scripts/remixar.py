#!/usr/bin/env python3
"""Monta o remix a partir da análise.
  remixar.py PASTA_DA_ANALISE --estilo trap [--duracao 60] [--bpm N] [--transpor -2] [--so-plano]      escreve PASTA/plano.json e (sem --so-plano) toca
  remixar.py PASTA_DA_ANALISE --plano PASTA/plano.json                                                  toca um plano editado
Sai em PASTA/remix/: remix.wav, remix.mp3 (ou remix.mp4 se o original tinha vídeo), batidas.json, batidas.js, canais/ e RELATORIO.md"""
import argparse, json, math, os, sys
import numpy as np, soundfile as sf
from som import *
from som import rng
import estilos
NOTAS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
CAN = ["bumbo", "caixa", "palma", "chimbal", "aberto", "perc", "baixo", "acordes", "lead", "textura", "voz", "gancho", "harmonia", "bateria_original", "baixo_original", "fx"]
ALVO = dict(bumbo=-14, caixa=-17, palma=-19, chimbal=-25, aberto=-27, perc=-23, baixo=-16, acordes=-21, lead=-19, textura=-23, voz=-15, gancho=-15.5, harmonia=-18, bateria_original=-17, baixo_original=-18, fx=-20)
NIVEL = dict(intro=-6, subida=-4, drop=0, respiro=-7, final=-5, ponte=-5)
CEDE = ("baixo", "acordes", "harmonia", "textura", "lead", "baixo_original", "fx")         # o que abre espaço para o bumbo

# ======================================================================== plano
MODELO = dict(
 intro=dict(compassos=4, camadas=dict(harmonia=.9, chimbal=.45, textura=.8, acordes=.5), efeitos=dict(filtro=[350, 2600])),
 subida=dict(compassos=4, camadas=dict(harmonia=1, voz=1, chimbal=.7, perc=.5, acordes=.6, baixo=.5, textura=.5), efeitos=dict(subida=1, rufo=1, vacuo=1, gago=1)),
 drop=dict(compassos=8, camadas=dict(bumbo=1, caixa=1, palma=1, chimbal=1, aberto=1, perc=1, baixo=1, acordes=.7, lead=1, harmonia=.8, voz=1, gancho=1), efeitos=dict(impacto=1)),
 respiro=dict(compassos=4, camadas=dict(harmonia=.9, voz=1, acordes=.7, textura=1, lead=.5), efeitos=dict(impacto=.5, filtro=[1600, 900])),
 final=dict(compassos=4, camadas=dict(harmonia=.8, voz=.8, acordes=.6, textura=.8), efeitos=dict(impacto=1, filtro=[9000, 400])))
# formas de arranjo, em compassos (múltiplos de 4, como as músicas de verdade; 2 só nas bem curtas). Fica a mais perto da duração pedida
FORMAS = [[("intro", 2), ("subida", 2), ("drop", 4), ("final", 2)],
          [("intro", 2), ("subida", 2), ("drop", 4), ("respiro", 2), ("subida", 2), ("drop", 4), ("final", 2)],
          [("intro", 4), ("subida", 4), ("drop", 8), ("final", 4)],
          [("intro", 4), ("subida", 4), ("drop", 8), ("respiro", 2), ("drop", 4), ("final", 2)],
          [("intro", 4), ("subida", 4), ("drop", 8), ("respiro", 4), ("drop", 8), ("final", 4)],
          [("intro", 4), ("subida", 4), ("drop", 8), ("respiro", 4), ("subida", 4), ("drop", 8), ("final", 4)],
          [("intro", 4), ("subida", 4), ("drop", 8), ("respiro", 4), ("subida", 4), ("drop", 16), ("final", 4)],
          [("intro", 8), ("subida", 4), ("drop", 16), ("respiro", 8), ("subida", 4), ("drop", 16), ("final", 4)],
          [("intro", 8), ("subida", 8), ("drop", 16), ("respiro", 8), ("subida", 8), ("drop", 16), ("final", 8)],
          [("intro", 8), ("subida", 8), ("drop", 16), ("respiro", 8), ("subida", 8), ("drop", 16), ("respiro", 8), ("subida", 8), ("drop", 16), ("final", 8)]]
def escolhe_forma(nc):
    return min(FORMAS, key=lambda f: (abs(sum(c for _, c in f) - nc), -sum(c for _, c in f)))

def planeja(A, est_, dur, bpm=None, transpor=0):
    E = estilos.pega(est_); m = A.get("tempos_por_compasso", 4); P = dict(estilo=est_, transpor=transpor, tipo=A["tipo"])
    if E.get("fita"):
        v = E["fita"]; P.update(bpm=round(A.get("bpm", 120) * v, 2), compasso=m, fator=1, fita=v, tom=dict(raiz=A["tom"]["raiz"], modo=A["tom"]["modo"]), secoes=[]); return P
    lo, hi = E["bpm"]; alvo = (lo + hi) / 2
    if A["tipo"] == "musica":
        src = A["bpm"]
        if not bpm: _, k0 = min((abs(math.log(min(max(src * q, lo), hi) / (src * q))), q) for q in (.5, 1, 2)); bpm = round(min(max(src * k0, lo), hi), 2)
        k = min((.5, 1, 2), key=lambda q: abs(math.log(bpm / (src * q))))
    else: bpm = bpm or alvo; k = 1
    B = m * 60 / bpm; nb = A.get("compassos") and len(A["compassos"]) - 1
    S = []
    for n, c in escolhe_forma((dur or (nb * k if nb else 36) * B) / B): s = json.loads(json.dumps(MODELO[n])); s.update(nome=n, compassos=c); S.append(s)
    for i in range(len(S) - 1):                                                              # quem entra num drop sem ser a subida ganha o vácuo e um pouco de subida
        if S[i + 1]["nome"] == "drop" and S[i]["nome"] not in ("subida", "drop"): S[i]["efeitos"].update(vacuo=1, subida=.6)
    drops = [i for i, q in enumerate(S) if q["nome"] == "drop"]
    if A["tipo"] == "musica":
        e = {q: np.array(v) for q, v in A["energia"].items()}; z = lambda v: (v - v.mean()) / (v.std() + 1e-9); sc = z(e["tudo"]) + .6 * z(e["voz"]) + .3 * z(e["bateria"]); w = max(1, math.ceil(max(S[i]["compassos"] for i in drops) / k)); top = len(sc) - w
        if top < 0: sys.exit("A música é curta demais para esse arranjo: use --duracao menor.")
        cand = sorted(((sc[s:s + w].mean() + .25 * (sc[s] - sc[s - 1] if s else 0), s) for s in range(0, top + 1)), reverse=True); d1 = cand[0][1]; d2 = next((s for _, s in cand if abs(s - d1) >= w), d1)
        if d2 < d1: d1, d2 = d2, d1
        def antes(fim, n): return max(0, fim - math.ceil(n / k))
        for j, i in enumerate(drops):                                                       # o que vem antes de cada drop sai dos compassos logo antes dele
            S[i]["fonte"] = int(d1 if j == 0 else d2); f = S[i]["fonte"]
            for q in range(i - 1, (drops[j - 1] if j else -1), -1): f = antes(f, S[q]["compassos"]); S[q]["fonte"] = int(f)
        for q in range(drops[-1] + 1, len(S)): S[q]["fonte"] = int(min(top, S[q - 1]["fonte"] + math.ceil(S[q - 1]["compassos"] / k)))
        if len(S) > 1 and S[0]["fonte"] + math.ceil(S[0]["compassos"] / k) > S[1]["fonte"]: S[0]["fonte"] = int(d1)   # a intro não repete a subida: vira um aperitivo abafado do drop
        fr = [q for q in A.get("frases", []) if .25 < q["ate"] - q["de"] < 1.8 and A["compassos"][d1] - .3 <= q["de"] < A["compassos"][min(len(A["compassos"]) - 1, d1 + w)]]
        P["gancho"] = [max(fr, key=lambda q: q["forca"] - abs(q["ate"] - q["de"] - .8))[x] for x in ("de", "ate")] if fr else corta(A.get("frases", []))
    elif A["tipo"] == "fala":
        fr = A.get("frases", []); boas = [q for q in fr if .35 < q["ate"] - q["de"] < 1.7] or fr; g = max(boas, key=lambda q: q["forca"] - abs(q["ate"] - q["de"] - .9)) if boas else None
        P["gancho"] = [g["de"], min(g["ate"], g["de"] + 1.6)] if g else None
        for s in S: s["camadas"].pop("harmonia", None); s["camadas"].pop("lead", None)
        if not E["acorde"]: P["fundo"] = "tapete"                                             # fala não tem harmonia: sem um tapete, intro e respiro ficam mudos
        S[0]["camadas"]["voz"] = .8                                                          # sem harmonia, quem abre é a própria fala, abafada pelo filtro da intro
    else:
        for s in S: s["camadas"].pop("harmonia", None); s["camadas"].pop("voz", None); s["camadas"].pop("gancho", None); s["efeitos"].pop("gago", None)
        P["papeis"] = papeis(A)
        if not E["acorde"]: P["fundo"] = "tapete"
    k_ = A["tom"]; P.update(bpm=round(bpm, 2), compasso=m, fator=k, tom=dict(raiz=(k_["raiz"] + transpor) % 12, modo=k_["modo"] if A["tipo"] == "musica" else E["modo"] if k_["certeza"] < .7 else k_["modo"]), secoes=S)
    if A["tipo"] == "som" and P["papeis"].get("melodia") is not None: n = A["pedacos"][P["papeis"]["melodia"]]["nota"]; P["tom"]["raiz"] = int(round(n)) % 12
    return P

def corta(fr):
    """todas as frases são longas: recorta ~1 s da mais forte, começando numa sílaba e terminando na pausa entre duas"""
    if not fr: return None
    f = max(fr, key=lambda q: q["forca"]); s = f["silabas"] or [f["de"]]; a = s[0]; fim = [q for q in s if .6 <= q - a <= 1.3]
    return [round(a - .01, 3), round(min(f["ate"], fim[-1] - .02 if fim else a + 1.), 3)]
def papeis(A):
    """quem faz o quê quando o material é um som solto"""
    p = A["pedacos"]; R = {}
    if not p: return R
    i = range(len(p)); dur = lambda j: p[j]["ate"] - p[j]["de"]
    R["grave"] = min(i, key=lambda j: p[j]["brilho"] - 300 * p[j]["pico"]); R["brilho"] = max(i, key=lambda j: p[j]["brilho"] - 2000 * max(0, dur(j) - .4)); R["meio"] = sorted(i, key=lambda j: p[j]["brilho"])[len(p) // 2]
    ton = [j for j in i if p[j]["nota"] is not None and p[j]["certeza"] > .3 and dur(j) > .12]; R["melodia"] = max(ton, key=lambda j: p[j]["certeza"] + .2 * min(1, dur(j))) if ton else None; R["textura"] = max(i, key=dur); return R

# ======================================================================== motor
class Motor:
    def __init__(s, pasta, P):
        s.pasta, s.P = pasta, P; s.A = json.load(open(os.path.join(pasta, "analise.json"), encoding="utf-8")); s.E = estilos.pega(P["estilo"]); s.x = sf.read(os.path.join(pasta, "original.wav"))[0]
        f = os.path.join(pasta, "faixas"); s.st = {k: est(sf.read(os.path.join(f, k + ".wav"))[0]) for k in ("voz", "bateria", "baixo", "resto")} if os.path.isdir(f) and s.A["tipo"] != "som" else {"voz": s.x * 0, "bateria": s.x * 0, "baixo": s.x * 0, "resto": s.x}
        if s.A["tipo"] == "fala" and s.A["presenca"]["voz"] < .6: s.st["voz"] = s.x
        s.m = P["compasso"]; s.b = 60 / P["bpm"]; s.B = s.m * s.b; s.inicio = []; t = 0.
        for q in P["secoes"]: s.inicio.append(t); t += q["compassos"] * s.B
        s.fim = t; s.N = int((t + 4) * SR); s.C = {k: np.zeros((s.N, 2)) for k in CAN}; s.ev = {k: [] for k in ("bumbo", "caixa", "palma", "voz", "impacto", "subida")}; s.auto = []; s.vista = []; s.avisos = []; s.tom = P["tom"]; s.salas = (sala(.9, .01, 220, 8000, 2), sala(2.6, .025, 180, 6500, 1), sala(6., .04, 120, 4200, 3))
        s.esc = [0, 2, 3, 5, 7, 8, 10] if s.tom["modo"] == "menor" else [0, 2, 4, 5, 7, 9, 11]
    T = lambda s, sec, c: s.inicio[sec] + c * s.B
    def g(s, sec, k): return float(s.P["secoes"][sec]["camadas"].get(k, 0))

    # ---------------- harmonia: o acorde de cada compasso
    def acorde_de(s, sec, c, passo=0):
        q = s.P["secoes"][sec]
        if s.A["tipo"] == "musica" and "fonte" in q:
            p = q["fonte"] + (c + passo / (s.m * 4)) / s.P["fator"]; i = int(p + 1e-6); ac = s.A["acordes"]; a = ac[min(i, len(ac) - 1)]
            if "meio" in a and p - i >= .5 - 1e-6: a = a["meio"]                                   # acorde que troca no meio do compasso
            r = (a["raiz"] + s.P["transpor"]) % 12; return r, a["tipo"], a["certeza"] > .45
        pr = s.E["progressao"]; gr = pr[(sum(x["compassos"] for x in s.P["secoes"][:sec]) + c) // max(1, 1 if s.B > 2.2 else 2) % len(pr)]; r = (s.tom["raiz"] + s.esc[gr % 7]) % 12; ter = (s.esc[(gr + 2) % 7] - s.esc[gr % 7]) % 12; return r, "m" if ter == 3 else "M", True
    def notas(s, r, tp, certo, base=55):
        iv = (0, 3, 7) if tp == "m" else (0, 4, 7)
        if not certo: iv = (0, 7, 12)
        return sorted(base + (r + i - base) % 12 for i in iv)
    def raiz_grave(s, r): return 28 + (r - 4) % 12

    # ---------------- bateria e o que segue a grade
    def passos(s, lista, c):
        if not lista: return []
        p = lista[c % len(lista)][:s.m * 4]; return [(i, int(v) / 9) for i, v in enumerate(p) if v.isdigit() and v != "0"]
    def quando(s, sec, c, i):
        sw = s.E["balanco"] * (s.b / 4) / 3 if i % 2 else 0; return s.T(sec, c) + i * s.b / 4 + sw
    def golpes(s, nome, sint):
        """as gravações do kit que o estilo pede para este instrumento (várias batidas do mesmo golpe); sem kit, o som sintetizado"""
        var = s.E.get("kit", {}).get(nome); cat = "tom" if nome == "perc" and var == "tom" else nome
        if not tem(cat, var): return [sint]
        L = [x for x, _ in amostras(cat, var)]
        if nome == "bumbo" and s.E["som_bumbo"] == "sujo": L = [norma(satura(x * 2.2, 3.5)) for x in L]        # phonk e funk: o bumbo estourado
        return L
    def vez(s, nome, L, aleatorio=False):
        """qual gravação toca agora: em roda (bumbo, caixa) ou sorteada sem repetir a anterior (chimbal, percussão)"""
        if len(L) == 1: return L[0]
        if not hasattr(s, "_rr"): s._rr = {}
        k = s._rr.get(nome, -1); k = (k + 1 + (int(rng.integers(0, len(L) - 1)) if aleatorio else 0)) % len(L); s._rr[nome] = k; return L[k]
    def bateria(s, sec):
        q = s.P["secoes"][sec]; E = s.E; kb = s.golpes("bumbo", bumbo(E["som_bumbo"], s.raiz_grave(s.tom["raiz"]) if E["som_bumbo"] == "hard" else 33)); cx = s.golpes("caixa", caixa(E["som_caixa"])); pa = s.golpes("palma", caixa("palma")); hh, ho = s.golpes("chimbal", chimbal()), s.golpes("aberto", chimbal(.13, 6500)); pc = s.golpes("perc", percussao(E["som_perc"]) if E["som_perc"] != "estalo" else caixa("aro"))
        pp = s.P.get("papeis", {}); som = lambda k, f=None: s.pedaco(pp[k]) if s.A["tipo"] == "som" and pp.get(k) is not None else None
        sg, sb, sm = som("grave"), som("brilho"), som("meio")
        for c in range(q["compassos"]):
            for nome, lst, x, alt in (("bumbo", E["bumbo"], kb, sg), ("caixa", E["caixa"], cx, sm), ("palma", E["palma"], pa, None), ("chimbal", E["chimbal"], hh, sb), ("aberto", E["aberto"], ho, None), ("perc", E["perc"], pc, sm)):
                G = s.g(sec, nome)
                if not G: continue
                for i, v in s.passos(lst, c):
                    t = s.quando(sec, c, i)
                    if "rufo" in q["efeitos"] and c == q["compassos"] - 1 and nome == "caixa": continue
                    poe(s.C[nome], s.vez(nome, x, nome in ("chimbal", "aberto", "perc")), t, v * G, .25 * math.sin(i * 1.7) if nome in ("chimbal", "perc") else 0)
                    if alt is not None: poe(s.C["perc"], alt, t, v * G * .8)
                    if nome in ("bumbo", "caixa", "palma"): s.ev[nome].append(round(t, 4))
    def graves(s, sec):
        q = s.P["secoes"][sec]; G = s.g(sec, "baixo"); E = s.E
        if not G: return
        for c in range(q["compassos"]):
            ps = s.passos(E["notas_baixo"], c)
            for j, (i, v) in enumerate(ps):
                r, tp, ok = s.acorde_de(sec, c, i); m0 = s.raiz_grave(r) + 12 * E["oitava_baixo"]
                fim = ps[j + 1][0] if j + 1 < len(ps) else s.m * 4; d = (fim - i) * s.b / 4 * .95; mm = m0 + (12 if E.get("salto") and j % 2 else 0); de = None
                if E["baixo"] == "808" and j and i % 4 == 2: de = mm + 12
                poe(s.C["baixo"], s.oitocentos(mm, d, de) if E["baixo"] in ("808", "sujo") and tem("808", "808") else baixo(E["baixo"], mm, d, de), s.quando(sec, c, i), v * G)
    def oitocentos(s, m, d, de=None):
        """o 808 de verdade (a TR-808 gravada), afinado na nota como num sampler, com o mesmo tratamento do sintetizado para aparecer no celular"""
        x, n0 = amostras("808", "808")[0 if s.E["baixo"] == "808" else 1]; y = afinado(x, n0, m, max(.06, d), de, .02)
        y = .62 * satura(y * 1.3, 2.4 if s.E["baixo"] == "808" else 5.) + .45 * filt(satura(y * 3, 6), [95, 2200], "band"); return fade(norma(y), .002, min(.05, d * .3))
    def piano(s, notas, d):
        """acorde no piano gravado: cada nota sai da gravação mais perto dela"""
        L = amostras("piano", "piano"); y = None
        for m in notas:
            x, n0 = min(L, key=lambda q: abs(q[1] - m)); z = afinado(x, n0, m, d + .25, solto=.25); y = z if y is None else y[:len(z)] + z[:len(y)]
        return norma(y)
    def harmonias(s, sec):
        q = s.P["secoes"][sec]; G = s.g(sec, "acordes"); E = dict(s.E)
        if not E["acorde"] and s.P.get("fundo") and q["nome"] != "drop": E["acorde"] = s.P["fundo"]
        if not G or not E["acorde"]: return
        for c in range(q["compassos"]):
            r, tp, ok = s.acorde_de(sec, c); nt = s.notas(r, tp, ok); r2, tp2, ok2 = s.acorde_de(sec, c, s.m * 2)
            if E["acorde"] == "tapete":
                if (r2, tp2) == (r, tp): poe(s.C["acordes"], acorde("tapete", nt + [nt[0] - 12], s.B + .3), s.T(sec, c), G)
                else:
                    n2 = s.notas(r2, tp2, ok2); poe(s.C["acordes"], acorde("tapete", nt + [nt[0] - 12], s.B / 2 + .15), s.T(sec, c), G); poe(s.C["acordes"], acorde("tapete", n2 + [n2[0] - 12], s.B / 2 + .3), s.T(sec, c) + s.B / 2, G)
                continue
            ps = s.passos(E["notas_acorde"], c)
            for j, (i, v) in enumerate(ps):
                fim = ps[j + 1][0] if j + 1 < len(ps) else s.m * 4; nt = s.notas(*s.acorde_de(sec, c, i)); d = max(.12, (fim - i) * s.b / 4)
                poe(s.C["acordes"], s.piano(nt, d) if E["acorde"] == "piano" and tem("piano", "piano") else acorde(E["acorde"], nt, d), s.quando(sec, c, i), v * G)
    # ---------------- o material de quem pediu
    def pedaco(s, j):
        if not hasattr(s, "_pd"): s._pd = {}
        if j not in s._pd: p = s.A["pedacos"][j]; s._pd[j] = fade(norma(s.x[int(p["de"] * SR):int(p["ate"] * SR)]), .002, .02)
        return s._pd[j]
    def som_solto(s, sec):
        q = s.P["secoes"][sec]; pp = s.P.get("papeis", {})
        if s.g(sec, "lead") and pp.get("melodia") is not None:
            x = s.pedaco(pp["melodia"]); n0 = s.A["pedacos"][pp["melodia"]]["nota"]; cache = {}; ritmo = ["9.6.8.6.9.6.8.6.", "9.6.8...9.6.8.7."] if len(x) < SR * .35 else ["9.......8.......", "9...........7..."]
            for c in range(q["compassos"]):
                r, tp, ok = s.acorde_de(sec, c); nt = s.notas(r, tp, ok, 62)
                for j, (i, v) in enumerate(s.passos(ritmo, c)):
                    alvo = nt[j % len(nt)] + (12 if j % 4 == 3 else 0); d = alvo - n0; d -= 12 * round(d / 12) if abs(d) > 12 else 0
                    if d not in cache: cache[d] = fade(fita(x, 2 ** (d / 12))[:int(SR * 1.2)], .002, .03)
                    t = s.quando(sec, c, i); poe(s.C["lead"], cache[d], t, v * s.g(sec, "lead"), .3 * math.sin(i)); s.vista.append((t, s.A["pedacos"][pp["melodia"]]["de"], 1.))
        if s.g(sec, "textura") and pp.get("textura") is not None:
            x = s.pedaco(pp["textura"]); D = q["compassos"] * s.B; l = len(x) / SR; y = estica(x, [0, D], [0, l], 8192) if l > .08 else x; y = varre(y, [700, 2200, 700], 2); r = s.acorde_de(sec, 0)[0]; n = s.A["pedacos"][pp["textura"]]["nota"]
            if n is not None: y = afina(y, ((r - n + 6) % 12) - 6, 4096)
            poe(s.C["textura"], fade(y, .5, .8), s.T(sec, 0), s.g(sec, "textura"))
    def trecho(s, k, t0, t1):
        """pedaço da faixa original esticado para a grade: t0 e t1 em compassos da fonte"""
        cp = s.A["compassos"]; bt = s.A["batidas"]; m = s.m; nb = len(cp) - 1; xs = np.arange(t0 * m, t1 * m + 1e-9, 1.)
        lin = lambda v: np.interp(v, np.arange(len(bt)), bt) if 0 <= v <= len(bt) - 1 else bt[0] + v * (bt[1] - bt[0]) if v < 0 else bt[-1] + (v - len(bt) + 1) * (bt[-1] - bt[-2])
        return np.array([lin(v) for v in xs])
    def original(s, sec):
        q = s.P["secoes"][sec]
        if s.A["tipo"] != "musica" or "fonte" not in q: return
        k = s.P["fator"]; n = q["compassos"]; f0 = q["fonte"]; src = s.trecho(None, f0, f0 + n / k); out = s.T(sec, 0) + np.arange(len(src)) * s.b * k; mapa = (out - out[0], src)
        if abs(np.median(np.diff(src)) / (s.b * k) - 1) > .35: s.avisos.append("A seção %d (%s) estica o original em %.0f%%: ouça se não ficou artificial." % (sec, q["nome"], 100 * (np.median(np.diff(src)) / (s.b * k) - 1)))
        tr = 2 ** (s.P["transpor"] / 12) if s.P["transpor"] else 1
        for camada, faixas in (("harmonia", ["resto"] + ([] if s.g(sec, "baixo") else ["baixo"])), ("voz", ["voz"]), ("bateria_original", ["bateria"]), ("baixo_original", ["baixo"] if s.g(sec, "baixo") else [])):
            G = s.g(sec, camada) or (s.E["original"].get("bateria", 0) if camada == "bateria_original" and s.g(sec, "bumbo") else 0)
            if not G or not faixas: continue
            x = sum(s.st[f] for f in faixas)
            if np.abs(x).max() < 1e-3: continue
            y = estica(x, mapa[0], mapa[1], 2048 if camada == "bateria_original" else 4096)
            if s.P["transpor"]: y = afina(y, s.P["transpor"])
            if camada == "harmonia" and s.g(sec, "baixo"): y = filt(y, 170, "high")
            if camada == "voz": y = s.trata_voz(y, s.E["voz"])
            poe(s.C[camada], fade(y, .01, .03), out[0], G)
        for j in range(0, n, 1): s.vista.append((s.T(sec, j), float(np.interp((s.T(sec, j) - out[0]) / (s.b * k), np.arange(len(src)), src)), (s.b * k) / max(1e-3, np.interp(j * s.m / k + 1, np.arange(len(src)), src) - np.interp(j * s.m / k, np.arange(len(src)), src))))
    def trata_voz(s, y, modo, forte=False):
        y = comprime(filt(y, 110, "high"), -22, 3.5); y = sino(y, 3000, 2.5, .8)
        if modo in ("monstro", "dobrada") or forte:
            lo = afina(y, -12); ex = [(lo, .55 if modo == "monstro" else .3)] + ([(afina(y, -5), .3)] if modo == "monstro" else [])
            y = satura(y * 1.5, 2.2) if modo == "monstro" else y; y = y + sum(norma(satura(filt(v, 3800) * 2, 3), np.abs(y).max()) * a for v, a in ex)
        if modo == "picada":
            t = np.arange(len(y)) / SR; p = np.array([1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1.]); gg = p[(t / (s.b / 4)).astype(int) % 16]; k = int(.004 * SR); y = y * np.convolve(gg, np.ones(k) / k, "same")[:, None]
        if modo == "lenta": y = y + ecoa(y, s.salas[2], .12)[:len(y)]
        return y
    def falas(s, sec, cursor):
        """fala: as frases entram uma por compasso, sempre no tempo 1"""
        q = s.P["secoes"][sec]; G = s.g(sec, "voz"); fr = s.A.get("frases", [])
        if not G or not fr: return cursor
        c = 0
        while c < q["compassos"] and fr:
            f = fr[cursor % len(fr)]; x = s.st["voz"][int(f["de"] * SR):int(f["ate"] * SR)]; l = len(x) / SR; ocupa = max(1, math.ceil((l + .1) / s.B))
            if ocupa > 4: x = x[:int(4 * s.B * SR)]; ocupa = 4
            if c + ocupa > q["compassos"] and c: break
            a = f["silabas"][0] - f["de"] if f["silabas"] else 0.; t = s.T(sec, c) - min(a, .12); poe(s.C["voz"], fade(s.trata_voz(x, s.E["voz"]), .005, .04), t, G); s.ev["voz"].append(round(t, 4)); s.vista.append((t, f["de"], 1.)); c += ocupa; cursor += 1
        return cursor
    def gancho(s, sec):
        q = s.P["secoes"][sec]; G = s.g(sec, "gancho"); gg = s.P.get("gancho")
        if not G or not gg: return
        fonte = s.st["voz"] if np.abs(s.st["voz"]).max() > .01 else s.x; x = fade(fonte[int(gg[0] * SR):int(gg[1] * SR)], .003, .05); y = norma(s.trata_voz(x, "monstro", True))
        vezes = [0] if len(x) / SR > s.B * .45 else [0, s.m / 2]
        for c in range(0, q["compassos"], 4 if len(x) / SR > s.B * .45 else 2):
            for v in vezes: t = s.T(sec, c) + v * s.b - .012; poe(s.C["gancho"], y, t, G); poe(s.C["fx"], ecoa(y, s.salas[1], .05), t, .5 * G); s.ev["voz"].append(round(t, 4)); s.vista.append((t, gg[0], 1.))
    # ---------------- efeitos e transições
    def efeitos(s, sec):
        q = s.P["secoes"][sec]; e = q["efeitos"]; t0, t1 = s.T(sec, 0), s.T(sec, q["compassos"]); r = s.tom["raiz"]
        if e.get("impacto"):
            g = float(e["impacto"]); poe(s.C["fx"], impacto(28 + (r - 4) % 12, 3.), t0, g); s.ev["impacto"].append(round(t0, 4))
            if tem("bumbo", "orquestra"): poe(s.C["fx"], amostras("bumbo", "orquestra")[0][0], t0, .8 * g)          # bumbo de orquestra e prato gravados por cima do grave sintetizado
            if tem("prato", "ataque"): poe(s.C["fx"], s.vez("prato", [x for x, _ in amostras("prato", "ataque")]), t0, .5 * g, .2)
            if s.E.get("kit", {}).get("perc") == "tom" and tem("prato", "gongo"): poe(s.C["fx"], amostras("prato", "gongo")[0][0], t0, .45 * g)
        if e.get("subida"):
            d = min(2 * s.B, t1 - t0); g = .6 * float(e["subida"]); poe(s.C["fx"], subida(d, 40 + (r - 4) % 12), t1 - d, g); s.ev["subida"].append([round(t1 - d, 4), round(t1, 4)])
            if tem("subida", "prato"):                                                          # o prato de orquestra crescendo até o drop
                x = min((x for x, _ in amostras("subida", "prato")), key=lambda x: abs(len(x) / SR - d)); x = x[max(0, len(x) - int((d + .3) * SR)):]; poe(s.C["fx"], fade(x, .3, .01), t1 - len(x) / SR, .7 * g)
        if e.get("rufo"):
            cx = s.vez("caixa", s.golpes("caixa", caixa(s.E["som_caixa"]))); c = t1 - s.B; passo = [(0, .25), (.5, .125), (.75, .0625), (.875, .03125)]; u = 0.
            while u < .995: p = next(v for a, v in reversed(passo) if u >= a - 1e-9); poe(s.C["caixa"], filt(cx[:int(.16 * SR)], 300 + 1200 * u, "high"), c + u * s.B, .15 + .55 * u ** 1.5, .2 * math.sin(u * 40)); u += p
        if e.get("gago") and s.P.get("gancho"):
            fonte = s.st["voz"] if np.abs(s.st["voz"]).max() > .01 else s.x; a = s.P["gancho"][0]; x = fonte[int(a * SR):int(a * SR + .3 * SR)]; c = t1 - s.B; u = 0.; j = 0
            while u < .94: p = .25 if u < .5 else .125 if u < .75 else .0625; y = afina(fade(x[:int(min(len(x), p * s.B * SR * .95))], .002, .008), round(-7 + 12 * u)); poe(s.C["voz"], filt(y, 200 + 900 * u, "high"), c + u * s.B, .3 + .4 * u, .35 * (-1) ** j); u += p; j += 1
        if e.get("filtro"): s.auto.append(("filtro", t0, t1, e["filtro"]))
        if e.get("vacuo"): s.auto.append(("vacuo", t1 - s.B / 2, t1, None))
        if e.get("fita"): s.auto.append(("fita", t1 - s.b * 1.5, t1, None))

    # ---------------- monta, mixa, entrega
    def toca(s):
        cur = 0
        for i, q in enumerate(s.P["secoes"]):
            q.setdefault("efeitos", {}); q.setdefault("camadas", {})
            if isinstance(q["efeitos"], list): q["efeitos"] = {k: 1 for k in q["efeitos"]}
            s.bateria(i); s.graves(i); s.harmonias(i); s.original(i); s.gancho(i); s.efeitos(i)
            if s.A["tipo"] == "fala": cur = s.falas(i, cur)
            if s.A["tipo"] == "som": s.som_solto(i)
        for k in ("bumbo", "caixa", "palma"): s.ev[k] = sorted(set(s.ev[k]))
        return s.mixa()
    def mixa(s):
        E = s.E; nivel = {}
        for k in CAN:
            L = lufs(s.C[k], True)
            if L < -70: continue
            alvo = ALVO[k] + E["mix"].get(k, 0); s.C[k] *= db(alvo - L); nivel[k] = round(alvo, 1)
        for k in ("acordes", "harmonia", "textura"): s.C[k] += ecoa(s.C[k], s.salas[1], .045 * E["sala"])[:s.N]
        for k in ("caixa", "palma", "voz", "lead"): s.C[k] += ecoa(s.C[k], s.salas[0 if k != "voz" else 1], .03 * E["sala"])[:s.N]
        if E["bomba"] and s.ev["bumbo"]:
            h = np.ones(s.N); n = int(min(.6 * s.b, .24) * SR); u = np.linspace(0, 1, n); f = 1 - E["bomba"] * (1 - u ** 1.2)
            for t in s.ev["bumbo"]: i = int(t * SR); j = min(s.N, i + n); h[i:j] = np.minimum(h[i:j], f[:j - i])
            for k in CEDE: s.C[k] *= h[:, None]
            s.C["voz"] *= (.85 + .15 * h)[:, None]
        os.makedirs(os.path.join(s.saida, "canais"), exist_ok=True)
        for k in nivel: sf.write(os.path.join(s.saida, "canais", k + ".wav"), s.C[k][:int(s.fim * SR) + SR * 2].astype(np.float32), SR, subtype="FLOAT")
        m = sum(s.C[k] for k in CAN)
        for tipo, a, c, v in s.auto:
            i, j = int(a * SR), min(s.N, int(c * SR))
            if j <= i: continue
            if tipo == "filtro": m[i:j] = varre(m[i:j], np.geomspace(v[0], v[1], 64), 2)
            if tipo == "vacuo": m[i:j] = varre(m[i:j], np.geomspace(18000, 500, 64), 2) * np.linspace(1, .05, j - i)[:, None] ** 1.5
            if tipo == "fita": n = j - i; y = para_fita(m[i:], 0, n, 1.25); m[i:j] = y[:n]
        # graves e agudos na curva de música mixada (com o jeito do estilo), medidos nos drops
        dr = [(int(s.T(i, 0) * SR), int(s.T(i, q["compassos"]) * SR)) for i, q in enumerate(s.P["secoes"]) if q["nome"] == "drop"] or [(0, int(s.fim * SR))]
        s.tom_antes = bandas(np.concatenate([m[a:b] for a, b in dr])); m, s.eq = equilibra(m, dr, E.get("curva"))
        # cada seção no seu nível: o drop é a referência, o resto fica abaixo
        g = np.ones(s.N)
        refs = [lufs(m[int(s.T(i, 0) * SR):int(s.T(i, q["compassos"]) * SR)]) for i, q in enumerate(s.P["secoes"])]; ref = max([r for r, q in zip(refs, s.P["secoes"]) if q["nome"] == "drop"] or refs)
        for i, (q, r) in enumerate(zip(s.P["secoes"], refs)):
            if r < -70: continue
            alvo = ref + q.get("nivel", NIVEL.get(q["nome"], -4)); d = alvo - r; g[int(s.T(i, 0) * SR):int(s.T(i, q["compassos"]) * SR)] = db(d if d < 0 else .65 * d)
        n = int(.05 * SR); g = np.convolve(np.pad(g, n, mode="edge"), np.ones(n) / n, "same")[n:-n]; m *= g[:, None]
        cauda = int((s.fim + (2.5 if s.P["secoes"] else 0)) * SR); m = m[:cauda]; m *= np.interp(np.arange(len(m)), [0, int(s.fim * SR), len(m) - 1], [1, 1, 0])[:, None] ** 2 if s.P["secoes"] else 1
        m = filt(m, 25, "high"); m = prateleira(m, 7000, E["brilho"]); m = m + (db(E["grave"]) - 1) * filt(m, 110)
        if E["corte_topo"] < 19000: m = filt(m, E["corte_topo"], o=2)
        if E.get("chiado"): t = np.arange(len(m)); c = filt(rng.standard_normal((len(m), 2)), [800, 9000], "band") * .004 + (rng.random((len(m), 1)) > .99993) * rng.standard_normal((len(m), 2)) * .12; m += filt(c, 7000) * .5
        for _ in range(2): m *= db(E["volume"] - lufs(limita(m, -1.)))
        y = limita(m, -1.)
        # o limitador amassa mais o drop do que o resto: confere de novo e abaixa o que passou do lugar
        sec = [(int(s.T(i, 0) * SR), int(s.T(i, q["compassos"]) * SR), q) for i, q in enumerate(s.P["secoes"])]; L = [lufs(y[a:b]) for a, b, q in sec]
        ref = max([l for l, (a, b, q) in zip(L, sec) if q["nome"] == "drop"] or [max(L)]); g = np.ones(len(y))
        for l, (a, b, q) in zip(L, sec):
            d = ref + q.get("nivel", NIVEL.get(q["nome"], -4)) - l
            if d < -.5 and l > -70: g[a:b] = db(d)
        n = int(.05 * SR); g = np.convolve(np.pad(g, n, mode="edge"), np.ones(n) / n, "same")[n:-n]
        return limita(y * g[:, None], -1.)
    def fita_inteira(s):
        v = s.P["fita"]; y = fita(s.x, v); y = y + ecoa(y, s.salas[2], .05 * s.E["sala"])[:len(y)]; E = s.E; y = filt(y, 25, "high") + (db(E["grave"]) - 1) * filt(y, 120); y = filt(y, E["corte_topo"]) if E["corte_topo"] < 19000 else y; y = prateleira(y, 7000, E["brilho"])
        bt = s.A.get("batidas", []); s.ev["bumbo"] = [round(t / v, 4) for t in bt[::s.m]]; s.fim = len(y) / SR; s.vista = [(0., 0., v)]
        for _ in range(2): y *= db(E["volume"] - lufs(limita(y, -1.)))
        return limita(y, -1.)

def imagem(M, wav, saida):
    """o vídeo segue o som: cada trecho da imagem vem do mesmo ponto da fonte que o som"""
    w, h, fps = M.A["video"]; fps = round(fps); tmp = os.path.join(M.saida, "_video"); os.makedirs(tmp, exist_ok=True); org = M.A["arquivo"]; mez = os.path.join(tmp, "fonte.mp4"); esc = "scale='min(1080,iw)':-2" if h > w else "scale=-2:'min(1080,ih)'"
    if not os.path.exists(mez):
        c, _, e = roda("-y", "-v", "error", "-ss", M.A["de"], "-t", M.A["duracao"], "-i", org, "-an", "-vf", esc + ",fps=%d,format=yuv420p" % fps, "-c:v", "libx264", "-g", 1, "-crf", 16, "-preset", "veryfast", mez)
        if c: print("! não consegui preparar o vídeo: " + e[-300:]); return None
    v = sorted((t, a, r) for t, a, r in M.vista if t < M.fim) or [(0., 0., 1.)]; v[0] = (0., v[0][1], v[0][2]); lista = []; dur = M.A["duracao"]; total = int(round(M.fim * fps)) + int(2.5 * fps)
    q = [(int(round(t * fps)), a, r) for t, a, r in v]; q = [x for i, x in enumerate(q) if i + 1 == len(q) or q[i + 1][0] > x[0]]
    for i, (f0, a, r) in enumerate(q):
        f1 = q[i + 1][0] if i + 1 < len(q) else total; n = f1 - f0
        if n <= 0: continue
        a = min(a, max(0, dur - .2)); arq = os.path.join(tmp, "%04d.mp4" % i); pts = "setpts=%.6f*(PTS-STARTPTS)" % (1 / max(.25, min(4, r)))
        c, _, e = roda("-y", "-v", "error", "-ss", "%.4f" % a, "-i", mez, "-vf", pts + ",fps=%d,tpad=stop_mode=clone:stop=-1" % fps, "-frames:v", n, "-an", "-c:v", "libx264", "-crf", 18, "-preset", "veryfast", "-pix_fmt", "yuv420p", arq)
        if c: print("! trecho de vídeo falhou: " + e[-200:]); return None
        lista.append("file '%s'" % arq.replace("\\", "/").replace("'", "'\\''"))
    open(os.path.join(tmp, "lista.txt"), "w").write("\n".join(lista)); mudo = os.path.join(tmp, "mudo.mp4")
    c, _, e = roda("-y", "-v", "error", "-f", "concat", "-safe", 0, "-i", os.path.join(tmp, "lista.txt"), "-c", "copy", mudo)
    if c: print("! juntar o vídeo falhou: " + e[-200:]); return None
    p, g = comprimido(wav, saida, "-i", mudo, mapa=("-map", "1:v", "-map", "0:a", "-c:v", "copy", "-shortest")); import shutil; shutil.rmtree(tmp, ignore_errors=True); return p

def main():
    p = argparse.ArgumentParser(); p.add_argument("pasta"); p.add_argument("--estilo"); p.add_argument("--duracao", type=float, default=60); p.add_argument("--bpm", type=float); p.add_argument("--transpor", type=int, default=0); p.add_argument("--plano"); p.add_argument("--so-plano", action="store_true"); p.add_argument("--saida"); p.add_argument("--sem-video", action="store_true"); a = p.parse_args()
    A = json.load(open(os.path.join(a.pasta, "analise.json"), encoding="utf-8"))
    if a.plano: P = json.load(open(a.plano, encoding="utf-8"))
    else:
        if not a.estilo: sys.exit("Diga o estilo (--estilo trap, house, funk, lofi...) ou passe um --plano.")
        P = planeja(A, a.estilo, a.duracao, a.bpm, a.transpor); json.dump(P, open(os.path.join(a.pasta, "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("plano: %s" % os.path.join(a.pasta, "plano.json"))
        if a.so_plano: return
    M = Motor(a.pasta, P); M.saida = a.saida or os.path.join(a.pasta, "remix"); os.makedirs(M.saida, exist_ok=True)
    json.dump(P, open(os.path.join(M.saida, "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # cada remix guarda o plano que tocou (o da pasta da análise é sempre o último)
    y = M.fita_inteira() if P.get("fita") else M.toca(); wav = os.path.join(M.saida, "remix.wav"); grava(wav, y)
    sec = [dict(nome=q["nome"], de=round(M.inicio[i], 3), ate=round(M.inicio[i] + q["compassos"] * M.B, 3)) for i, q in enumerate(P["secoes"])]
    J = dict(bpm=P["bpm"], tempos_por_compasso=M.m, compasso=round(M.B, 6), duracao=round(len(y) / SR, 3), secoes=sec, compassos=[round(i * M.B, 4) for i in range(int(M.fim / M.B) + 1)] if not P.get("fita") else [], **{k: v for k, v in M.ev.items()})
    json.dump(J, open(os.path.join(M.saida, "batidas.json"), "w", encoding="utf-8"), indent=1); open(os.path.join(M.saida, "batidas.js"), "w", encoding="utf-8").write("window.BATIDAS = " + json.dumps(J) + ";\n")
    fim = None
    if A.get("video") and not a.sem_video: fim = os.path.join(M.saida, "remix.mp4"); pk = imagem(M, wav, fim)
    if not fim or pk is None: fim = os.path.join(M.saida, "remix.mp3"); pk, _ = comprimido(wav, fim)
    cel = [(q["nome"], lufs(celular(y[int(q["de"] * SR):int(q["ate"] * SR)]))) for q in sec]; cd = [v for n, v in cel if n == "drop"]; cq = [v for n, v in cel if n in ("intro", "respiro")]
    if cd and cq and max(cd) - max(cq) < 3: M.avisos.append("No alto-falante do celular o drop cresce só %.1f LU sobre intro e respiro: o peso está quase todo no grave. Suba caixa, palma, chimbal ou a voz no drop (mix no estilo) ou abaixe o grave." % (max(cd) - max(cq)))
    L = lufs(y); R = ["# Remix", "", "- Estilo **%s**, %.1f BPM, %d tempos por compasso, %.1f s" % (P["estilo"] if isinstance(P["estilo"], str) else P["estilo"].get("nome", "próprio"), P["bpm"], M.m, len(y) / SR), "- Volume %.1f LUFS, pico %.1f dB no wav e %.1f dB em %s" % (L, pico(y), pk, os.path.basename(fim)), ""]
    R += ["| seção | de | até | volume |", "|---|---|---|---|"] + ["| %s | %.1f s | %.1f s | %.1f LUFS |" % (q["nome"], q["de"], q["ate"], lufs(y[int(q["de"] * SR):int(q["ate"] * SR)])) for q in sec]
    R += ["", "Graves e agudos (dB, 0 = faixa mais forte): " + " ".join("%d" % v for v in faixas(y)) + "  (30 60 120 250 500 1k 2k 4k 8k Hz)"] + (["Ajuste automático de tom nos drops (dB por oitava, mesma ordem): " + " ".join("%+.1f" % v for v in M.eq) + ". Para mudar o jeito, `curva` no estilo (references/estilos.md)."] if getattr(M, "eq", None) else []) + ["No alto-falante do celular (sem graves): " + ", ".join("%s %.1f" % c for c in cel) + " LUFS", ""] + (["## Atenção"] + ["- " + q for q in M.avisos] + [""] if M.avisos else [])
    R += ["## Ouça antes de entregar", "Os números dizem se está alto, limpo e no tempo; se ficou bom, só o ouvido diz. Ouça de fone e no alto-falante do celular: a entrada de cada drop, a voz por cima da batida e o fim."]
    open(os.path.join(M.saida, "RELATORIO.md"), "w", encoding="utf-8").write("\n".join(R) + "\n"); print("\n".join(R[:4])); print("pronto: " + fim)
if __name__ == "__main__": main()
# build 9511ff4fd8
