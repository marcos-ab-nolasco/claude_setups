"""Acha o que não deve ir para o vídeo: gaguejo, frase recomeçada, tomada repetida, muleta e aviso de gravação.
Devolve sugestões. Só 'certo' é cortado sozinho; 'duvida' espera a decisão de quem leu o texto."""
import re
import unicodedata
from difflib import SequenceMatcher

PEQUENAS = set("""a o as os e é de da do das dos em no na nos nas um uma uns umas que se pra para por com eu você ele ela a gente nós eles elas isso
isso aqui ali já mas ou me te lhe seu sua meu minha the an and or of to in on at for with i you he she it we they is are was be this that my your el la los las y
un una del al en con lo le su mi es yo tu""".split())
HESITA = {"hã", "ãh", "ahn", "ah", "han", "hum", "hmm", "hm", "hun", "eh", "éé", "ééé", "éh", "uh", "uhm", "uhh", "umm", "mmm", "aham", "ehh", "ãã", "ãn"}
SO_INGLES = {"um", "er", "erm"}
REFORCO = {"muito", "não", "sim", "bem", "mais", "nunca", "tudo", "very", "no", "yes", "really", "never", "muy", "sí", "vai", "calma", "olha", "gente",
           "tchau", "bye", "yeah", "ok", "okay", "right", "claro", "ha", "oi", "isso", "opa", "go", "todo", "todos", "cada", "dia", "passo", "pouco", "aos", "corre", "para"}
AVISOS = [r"\bcorta\b(?! o| a| os| as| em| um| uma)", r"^(?:de novo|outra vez)\W*$", r"\b(?:vamos|bora|faz|fazer|gravar|começar|falar) (?:isso )?de novo\b", r"\bvou (?:repetir|refazer|falar de novo|começar de novo)\b", r"\berrei\b", r"\bper[aá]\b", r"\bpera[ií]\b",
          r"\bespera a[ií]\b", r"\btá gravando\b", r"\besqueci\b", r"\bme perdi\b", r"\b(?:três|3),? (?:dois|2),? (?:um|1)\b", r"\bação\b", r"\bficou (?:ruim|bom)\b", r"\bmais uma vez\b",
          r"\b(?:let me|i'll) (?:start over|do that again|try again|redo)\b", r"\bone more time\b", r"\bscratch that\b", r"\bsorry\b", r"\bcut that\b", r"\btake two\b",
          r"\bis it recording\b", r"\botra vez\b", r"\bde nuevo\b", r"\bme equivoqu[eé]\b", r"\bperd[oó]n\b", r"\bcorta eso\b", r"\bmerda\b", r"\bcaralho\b", r"\bporra\b", r"\bshit\b", r"\bfuck\b"]


def simples(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^\w]", "", "".join(c for c in t if not unicodedata.combining(c)))


def so_letras(t):
    return re.sub(r"[^\wÀ-ÿ]", "", t.lower())


NUM = dict(zip("zero um uma dois duas tres quatro cinco seis sete oito nove dez one two three four five six seven eight nine ten dos cuatro siete ocho nueve diez".split(),
               "0 1 1 2 2 3 4 5 6 7 8 9 10 1 2 3 4 5 6 7 8 9 10 2 4 7 8 9 10".split()))


def igual(a, b):
    if a == b or NUM.get(a, a) == NUM.get(b, b):
        return bool(a)
    return len(a) > 3 and len(b) > 3 and SequenceMatcher(None, a, b).ratio() >= 0.8


def peso(t):
    return 0.35 if t in PEQ else 1.0


PEQ = {simples(x) for x in PEQUENAS}
REF = {simples(x) for x in REFORCO}


def casa(A, B):
    """Quanto de A (peso) aparece em B na mesma ordem, e o que de A ficou de fora."""
    n, m = len(A), len(B)
    d = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            d[i][j] = max(d[i + 1][j], d[i][j + 1], d[i + 1][j + 1] + peso(A[i]) if igual(A[i], B[j]) else 0)
    falta, i, j = [], 0, 0
    while i < n:
        if j < m and igual(A[i], B[j]) and d[i][j] == d[i + 1][j + 1] + peso(A[i]):
            i, j = i + 1, j + 1
        elif j < m and d[i][j] == d[i][j + 1]:
            j += 1
        else:
            falta.append(i)
            i += 1
    return d[0][0] / max(0.01, sum(map(peso, A))), falta


def sugere(ws, idioma="pt"):
    """ws: palavras em ordem, com f (arquivo), ini, fim, t. Devolve [{a, b, tipo, certeza, motivo}] com índices [a, b)."""
    s = [simples(w["t"]) for w in ws]
    n, r, usado = len(ws), [], [False] * len(ws)
    pausa = lambda i: 9.0 if i <= 0 or i >= n or ws[i]["f"] != ws[i - 1]["f"] else ws[i]["ini"] - ws[i - 1]["fim"]

    def poe(a, b, tipo, cert, motivo, volta=None):
        r.append({"a": a, "b": b, "tipo": tipo, "certeza": cert, "motivo": motivo, **({"volta": volta} if volta is not None else {})})
        for k in range(a, b):
            usado[k] = True

    # 1. hesitação solta
    for i in range(n):
        t = so_letras(ws[i]["t"])
        if t in HESITA or re.fullmatch(r"u+h+m*|h+u+m+|h*m{2,}|a+h+n+|h*ã+n?|é{2,}h*|e+h+", t) or (idioma == "en" and t in SO_INGLES):
            poe(i, i + 1, "muleta", "certo", "hesitação")
        elif t == "é" and pausa(i) > 0.12 and pausa(i + 1) > 0.12 and (ws[i]["fim"] - ws[i]["ini"] > 0.3 or ws[i]["t"].endswith(("...", "…"))) and i + 1 < n and not ws[i]["t"].endswith((".", "!", "?")) :
            poe(i, i + 1, "muleta", "certo", "“é…” de hesitação")
    vivo = [i for i in range(n) if not usado[i]]
    t = [s[i] for i in vivo]
    m = len(vivo)
    k = 0
    while k < m:
        achou = None
        # 2. gaguejo: de 1 a 3 palavras ditas duas vezes seguidas
        for tam in (3, 2, 1):
            A, B = t[k:k + tam], t[k + tam:k + 2 * tam]
            if tam and ws[vivo[k + min(tam, m - k) - 1]]["t"].endswith("?"):
                continue                            # pergunta e resposta: "Direito? Direito."
            if len(B) == tam and all(x and x == y for x, y in zip(A, B)):
                fim = ws[vivo[k + tam - 1]]["t"]
                intencao = any(x in REF for x in A) or fim.endswith((".", "!", "?")) and tam > 1 or tam == 1 and len(A[0]) > 5 and not fim.endswith(("-", "..."))
                achou = (k + tam, "gaguejo", "duvida" if intencao else "certo", "dito duas vezes seguidas" + (", talvez de propósito" if intencao else ""))
                break
        if not achou and k + 1 < m:  # palavra interrompida: "pro- projeto"
            bruto, prox = ws[vivo[k]]["t"], t[k + 1]
            if bruto.rstrip(",.").endswith(("-", "–")) or (bruto.endswith(("...", "…")) and 1 < len(t[k]) < len(prox) and prox.startswith(t[k])):
                achou = (k + 1, "gaguejo", "certo" if prox.startswith(t[k]) else "duvida", "palavra interrompida")
        # 3. recomeço e tomada repetida
        if not achou:
            melhor = None
            for j in range(k + 2, min(m, k + 90)):
                if not igual(t[k], t[j]):
                    continue
                mesmo = ws[vivo[j]]["f"] == ws[vivo[k]]["f"]
                if mesmo and ws[vivo[j]]["ini"] - ws[vivo[k]]["ini"] > 75:
                    break
                p = 0
                while k + p < j and j + p < m and igual(t[k + p], t[j + p]):
                    p += 1
                cont = sum(peso(x) for x in t[k:k + p])
                if p < 2 or cont < 1.3:
                    continue
                inicio = k == 0 or pausa(vivo[k]) > 0.2 or ws[vivo[k - 1]]["t"][-1] in ".!?…" or vivo[k] - vivo[k - 1] > 1
                respiro = pausa(vivo[j])
                fech = ws[vivo[j - 1]]["t"][-1] in ".!?"
                A, B = t[k:j], t[j:j + int((j - k) * 1.5) + 6]
                cob, falta = casa(A, B)
                perdeu = [ws[vivo[k + x]]["t"] for x in falta if peso(A[x]) == 1]
                nota = cob + 0.04 * min(p, 6) + (0.15 if respiro > 0.35 else 0) + (0.1 if inicio else 0) - 0.004 * (j - k)
                if melhor and nota <= melhor[0]:
                    continue
                if not perdeu and cob >= 0.8 and (respiro > 0.2 or not fech) and (inicio or p >= 3):
                    c = "certo"
                elif (cob >= 0.55 and (inicio or respiro > 0.1)) or (p >= 3 and cont >= 2 and inicio and respiro > 0.3) or (len(A) <= 8 and not fech and p >= 2 and respiro > 0.15):
                    c = "duvida"
                else:
                    continue
                tipo = "tomada repetida" if len(A) > 6 and cob > 0.7 else "recomeço"
                melhor = (nota, j, tipo, c, "dito de novo logo depois" + (f"; só aqui tem: {', '.join(perdeu[:6])}" if perdeu else ""))
            if melhor:
                achou = melhor[1:]
        if achou:
            j, tipo, cert, mot = achou
            poe(vivo[k], vivo[j - 1] + 1, tipo, cert, mot, vivo[j] if j < m else None)
            k = j
        else:
            k += 1
    # 4. tomada que mudou de palavras: frase inteira parecida com uma das seguintes
    fr = frases(ws)
    for x, (a, b) in enumerate(fr):
        if b - a < 4 or sum(usado[a:b]) > (b - a) * 0.4:
            continue
        for c, d in fr[x + 1:x + 7]:
            if d - c < 4 or ws[c]["f"] == ws[a]["f"] and ws[c]["ini"] - ws[a]["ini"] > 75:
                continue
            cob, falta = casa(s[a:b], s[c:d])
            conteudo = sum(1 for q in range(a, b) if peso(s[q]) == 1) - sum(1 for q in falta if peso(s[a + q]) == 1)
            if cob >= 0.6 and conteudo >= 3:
                poe(a, b, "tomada parecida", "duvida", "a mesma ideia volta em outras palavras", c)
                break
    # 5. avisos de gravação
    for a, b in fr:
        txt = " ".join(w["t"] for w in ws[a:b]).lower()
        hit = next((re.search(x, txt) for x in AVISOS if re.search(x, txt)), None)
        if hit and hit.group() in ("merda", "caralho", "porra", "shit", "fuck", "sorry", "ação", "corta") and b - a > 4:
            hit = None  # no meio de uma frase comprida é assunto, não aviso
        if hit and not all(usado[a:b]):
            poe(a, b, "aviso", "duvida", f"parece conversa de gravação: “{hit.group()}”")
    r.sort(key=lambda x: (x["a"], x["b"]))
    return r


def frases(ws, pausa=0.55, maximo=26):
    """Índices [a, b) de cada frase: quebra no ponto, na pausa, na troca de arquivo; frase longa quebra na vírgula."""
    r, a = [], 0
    for i in range(1, len(ws) + 1):
        if i < len(ws):
            g = 9 if ws[i]["f"] != ws[i - 1]["f"] else ws[i]["ini"] - ws[i - 1]["fim"]
            t = ws[i - 1]["t"]
            if not (g > pausa or (t[-1] in ".!?…" and (g > 0.08 or i - a >= 3)) or (i - a >= maximo * 0.6 and t[-1] in ",;:") or i - a >= maximo):
                continue
        r.append((a, i))
        a = i
    return r
