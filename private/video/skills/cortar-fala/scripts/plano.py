"""Do texto para os cortes: junta sugestões e decisões, calcula cada trecho e o zoom de cada plano."""
import re

from comum import Erro, fps_de_saida
from erros import frases, simples

# limite: pausa maior que isso é cortada · meio/fim: quanto sobra dela no meio e no fim da frase (segundos)
RITMOS = {"calmo": (0.90, 0.45, 0.60), "natural": (0.42, 0.20, 0.30), "rapido": (0.20, 0.07, 0.13)}
ZOOM = {"aberto": (1.0, 1.0), "medio": (1.13, 1.13), "fechado": (1.28, 1.28), "aproxima": (1.0, 1.12), "afasta": (1.14, 1.0)}
PADRAO = {"ritmo": "natural", "formato": "original", "tirar": [], "manter": [], "gancho": "", "pausas": {}, "corrigir": {}, "zoom": {"modo": "auto"},
          "legenda": {"estilo": "destaque", "destacar": []}, "som": {"limpar": True, "lufs": -14}, "cor": {}}


def numero(t):
    m = re.fullmatch(r"(\d+)(?:-(\d+))?(?::(\d+)(?:-(\d+))?)?", t)
    if not m:
        raise Erro(f"não entendi “{t}”. Use 12 (frase), 12-15 (frases), 12:3 (palavra 3 da frase 12), 12:3-6, D4 ou C2")
    return [int(x) if x else None for x in m.groups()]


def alvo(pj, t):
    """Índices de palavra que um código aponta."""
    t = t.strip()
    if re.fullmatch(r"[DC]\d+", t, re.I):
        s = next((s for s in pj["sugestoes"] if s["id"] == t.upper()), None)
        if not s:
            raise Erro(f"não existe a sugestão {t}")
        return set(range(s["a"], s["b"]))
    a, b, p, q = numero(t)
    fr = pj["frases"]
    if not 1 <= a <= len(fr) or b and not a <= b <= len(fr):
        raise Erro(f"não existe a frase {t}: o roteiro vai de 1 a {len(fr)}")
    if p is None:
        return set(range(fr[a - 1][0], fr[(b or a) - 1][1]))
    if b:
        raise Erro(f"“{t}”: escolha palavras de uma frase por vez")
    i, f = fr[a - 1]
    if not 1 <= p <= f - i or q and not p <= q <= f - i:
        raise Erro(f"a frase {a} tem {f - i} palavras")
    return set(range(i + p - 1, i + (q or p)))


def fora(pj, dec):
    """Palavras que não entram, e as dúvidas que ninguém resolveu. O que a pessoa manda vale mais que a sugestão."""
    tira, fica = set(), set()
    for t in dec["tirar"]:
        tira |= alvo(pj, t)
    for t in dec["manter"]:
        fica |= alvo(pj, t)
    resolv = {x.upper() for x in dec["tirar"] + dec["manter"]}
    auto, abertas = set(), []
    for s in pj["sugestoes"]:
        r = set(range(s["a"], s["b"]))
        if s["certeza"] == "certo":
            auto |= r
        elif s["id"] not in resolv and not r <= tira and not r <= fica:
            abertas.append(s)
    return ((auto - fica) | tira), abertas


def compoe(pj, dec, previa=1.0, apara=None):
    ws, fr, fontes = pj["palavras"], pj["frases"], pj["fontes"]
    if dec["ritmo"] not in RITMOS:
        raise Erro(f"ritmo desconhecido: {dec['ritmo']} (use calmo, natural ou rapido)")
    limite, meio, fimf = RITMOS[dec["ritmo"]]
    sai, abertas = fora(pj, dec)
    da = {}
    for n, (a, b) in enumerate(fr, 1):
        for k in range(a, b):
            da[k] = n
    ordem = [k for k in range(len(ws)) if k not in sai]
    if not ordem:
        raise Erro("não sobrou nenhuma palavra: veja o que foi tirado")
    if dec.get("gancho"):
        g = sorted(k for k in alvo(pj, str(dec["gancho"])) if k not in sai)
        if not g:
            raise Erro("o gancho aponta para uma fala que foi tirada")
        ordem = g + [k for k in ordem if k not in g]
    v = [f["video"] for f in fontes]
    fps = float(dec.get("fps") or fps_de_saida(v[0]["fps"]))
    W, H = tamanho(dec["formato"], v[0])
    W, H = (2 * round(x * previa / 2) for x in (W, H))
    pausas = {int(k): float(x) for k, x in dec["pausas"].items()}

    def folga(k, lado):
        """Silêncio real entre esta palavra e a vizinha da gravação."""
        j = k + lado
        if not 0 <= j < len(ws) or ws[j]["f"] != ws[k]["f"]:
            return ws[k]["ini"] if lado < 0 else fontes[ws[k]["f"]]["video_dur"] - ws[k]["fim"]
        return max(0.0, ws[j]["ini"] - ws[k]["fim"] if lado > 0 else ws[k]["ini"] - ws[j]["fim"])

    cru, ini = [], ws[ordem[0]]["ini"] - min(0.08, folga(ordem[0], -1))
    grupo = [ordem[0]]
    for a, b in zip(ordem, ordem[1:] + [None]):
        fecha = ws[a]["t"][-1] in ".!?…"
        quer = pausas.get(da[a]) if b is None or da[a] != da.get(b) else None
        if b is None:
            cru.append({"f": ws[a]["f"], "ini": ini, "fim": ws[a]["fim"] + min(quer or 0.45, folga(a, 1)), "ps": grupo})
            break
        if b == a + 1 and ws[a]["f"] == ws[b]["f"]:
            g = ws[b]["ini"] - ws[a]["fim"]
            if (quer is None and g <= limite) or (quer is not None and abs(g - quer) < 0.05):
                grupo.append(b)
                continue
        sobra = quer if quer is not None else fimf if fecha else meio
        if b != a + 1 and not fecha and quer is None:
            sobra = min(sobra, 0.12)                # emenda no meio da frase: sem buraco
        tras = min(0.62 * sobra, folga(a, 1))
        frente = min(max(0.38 * sobra, 0.03), folga(b, -1))
        if quer is not None:                        # pausa pedida: usa o silêncio que existir dos dois lados
            tras = min(max(tras, sobra - frente), folga(a, 1))
        cru.append({"f": ws[a]["f"], "ini": ini, "fim": ws[a]["fim"] + tras, "ps": grupo})
        ini, grupo = ws[b]["ini"] - frente, [b]
    aparados = apara(cru) if apara else 0
    segs = planos(cru, ws, da, dec)
    q0, resto = 0, 0.0
    for s in segs:
        d = (s["fim"] - s["ini"]) * fps + resto
        s["n"] = max(1, round(d))
        resto = max(-0.5, min(0.5, d - s["n"]))
        s["q0"], s["fps"] = q0, fps
        q0 += s["n"]
    ps = []
    for s in segs:
        for k in s["ps"]:
            t0 = s["q0"] / fps - s["ini"]
            t = dec["corrigir"].get(f"{da[k]}:{k - fr[da[k] - 1][0] + 1}", ws[k]["t"])
            ps.append({"t": t, "ini": max(s["q0"] / fps, ws[k]["ini"] + t0), "fim": min((s["q0"] + s["n"]) / fps, ws[k]["fim"] + t0), "frase": da[k], "k": k})
    ps = corrige(ps, dec["corrigir"])
    for a, b in zip([None] + ps, ps):           # o corte pode ter deixado a frase sem maiúscula
        if (a is None or a["t"][-1] in ".!?") and b["t"][0].islower() and b["t"] not in dec["corrigir"].values():
            b["t"] = b["t"][0].upper() + b["t"][1:]
    return {"W": W, "H": H, "fps": fps, "n": q0, "segs": segs, "ps": ps, "abertas": abertas, "fora": sai, "da": da, "aparados": aparados}


def corrige(ps, mapa):
    """Trocas de texto que valem no vídeo todo: {"estudio nort": "Estúdio Norte"}. O tempo das palavras se mantém."""
    for de, para in mapa.items():
        if re.fullmatch(r"\d+:\d+", de):
            continue
        d = [simples(x) for x in de.split()]
        i = 0
        while d and i + len(d) <= len(ps):
            g = ps[i:i + len(d)]
            if [simples(p["t"]) for p in g] == d:
                cauda = re.search(r"[.,!?…;:]*$", g[-1]["t"])[0]
                novo = {**g[0], "t": para.rstrip(".,!?…;:") + cauda, "fim": g[-1]["fim"]}
                ps[i:i + len(d)] = [novo] if para else []
            i += 1
    return [p for p in ps if p["t"].strip()]


def tamanho(formato, v):
    f = str(formato).lower()
    if f == "original":
        w, h = v["largura"], v["altura"]
        k = min(1.0, 1920 / max(w, h)) if max(w, h) < 2400 else 1920 / max(w, h)
        return 2 * round(w * k / 2), 2 * round(h * k / 2)
    t = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080), "4k": (3840, 2160), "4k-9:16": (2160, 3840)}
    if f not in t:
        raise Erro(f"formato desconhecido: {formato} (use original, {', '.join(t)})")
    return t[f]


def planos(cru, ws, da, dec):
    """Divide nos pontos em que o enquadramento muda. Trocar o tamanho no corte esconde o pulo da cabeça."""
    z = dec["zoom"]
    modo, forca = z.get("modo", "auto"), float(z.get("forca", 1))
    pedido = {int(k): x for k, x in z.items() if str(k).isdigit()}
    for x in pedido.values():
        if x not in ZOOM:
            raise Erro(f"zoom desconhecido: {x} (use {', '.join(ZOOM)})")
    if modo not in ("auto", "nenhum"):
        raise Erro("zoom.modo é auto ou nenhum")
    segs = []
    for s in cru:
        g, ini = [], s["ini"]
        for a, b in zip(s["ps"], s["ps"][1:] + [None]):
            g.append(a)
            if b is None:
                segs.append({**s, "ini": ini, "ps": g, "corte": ini == s["ini"]})
            elif da[a] != da[b] and (pedido.get(da[a]) != pedido.get(da[b]) or modo == "auto" and ws[a]["fim"] - ini > 5.5 and ws[a]["t"][-1] in ".!?"):
                m = (ws[a]["fim"] + ws[b]["ini"]) / 2
                segs.append({**s, "segura": 0, "ini": ini, "fim": m, "ps": g, "corte": ini == s["ini"]})
                ini, g = m, []
    nivel, desde, total = "aberto", 0.0, 0.0
    for i, s in enumerate(segs):
        d = s["fim"] - s["ini"]
        p = pedido.get(da[s["ps"][0]])
        if p:
            z0, z1 = ZOOM[p]
            if p in ("aproxima", "afasta"):
                j = i
                fr = [x for x in segs if da[x["ps"][0]] == da[s["ps"][0]]]
                dd = sum(x["fim"] - x["ini"] for x in fr)
                ja = sum(x["fim"] - x["ini"] for x in segs[:j] if da[x["ps"][0]] == da[s["ps"][0]])
                z0, z1 = z0 + (z1 - z0) * ja / dd, z0 + (z1 - z0) * (ja + d) / dd
            nivel, desde = ("aberto" if z1 < 1.07 else "medio"), total
        elif modo == "nenhum":
            z0 = z1 = 1.0
        else:
            if i and total - desde >= 1.6 and d >= 0.5:
                nivel, desde = ("medio" if nivel == "aberto" else "aberto"), total
            z0, z1 = ZOOM[nivel]
            if d > 4:                               # plano comprido respira: 3% ao longo dele
                z1 = z0 + 0.03
        s["z0"], s["z1"] = 1 + (z0 - 1) * forca, 1 + (z1 - 1) * forca
        total += d
    return segs


def refaz_frases(ws):
    return [list(x) for x in frases(ws)]
# build d5d2dff53f
