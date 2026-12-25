#!/usr/bin/env python3
"""Narração de um vídeo (videos/<nome>/roteiro.txt) + o tempo de cada palavra.

Uso: python3 reels.py narrar <nome> [arquivo.mp3]
Sem arquivo: voz grátis (edge-tts, pela internet), uma linha por vez, com cache em audio/linhas/. Boa para ensaiar.
Com arquivo: narração contínua (a sua voz, ou uma voz paga numa tomada só), bem mais natural. O texto falado tem que
ser o do roteiro (python3 reels.py texto <nome> mostra). O Whisper acha o tempo de cada palavra.
No roteiro, uma frase por linha. "@4.2" no começo: a frase começa nesse segundo. "[0.8]" no fim: pausa depois dela.
Saída, em audio/: narracao.wav (-14 LUFS), palavras.json e voz.js (os tempos que o filme lê com fala()).
"""
import asyncio, difflib, hashlib, json, os, re, subprocess, sys, unicodedata
import numpy as np

MOTOR = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(MOTOR)
sys.path.insert(0, MOTOR)
MARCA = json.load(open(os.path.join(KIT, "marca.json"), encoding="utf-8"))
NOME = sys.argv[1]
HERE = os.path.join(KIT, "videos", NOME)
from caminhos import FF  # noqa: E402
OUT = os.path.join(HERE, "audio")
VOZ = MARCA.get("voz_gratis") or "pt-BR-ThalitaMultilingualNeural"
RATE = MARCA.get("ritmo") or "+0%"
SR = 48000
INICIO = 0.08  # respiro antes da primeira palavra



def le_roteiro():
    """[(fala, pausa depois ou None, hora marcada ou None)]"""
    arq = os.path.join(HERE, "roteiro.txt")
    if not os.path.isfile(arq):
        sys.exit(f"não achei videos/{NOME}/roteiro.txt. Crie o vídeo primeiro: python3 reels.py novo {NOME}")
    num, saida = lambda v: float(v.replace(",", ".")) if v else None, []
    for l in open(arq, encoding="utf-8-sig").read().splitlines():
        if l.strip() and not l.lstrip().startswith("#"):
            hora, fala, pausa = re.match(r"^\s*(?:@\s*([\d.,]+)\s+)?(.*?)(?:\s*\[\s*([\d.,]+)\s*s?\s*\])?\s*$", l).groups()
            saida.append((fala, num(pausa), num(hora)))
    return saida or sys.exit("o roteiro.txt está vazio: escreva uma frase por linha")


# Como a voz deve ler palavras que ela erra (marca.json → pronuncia); na tela continua a grafia do roteiro.
PRONUNCIA = MARCA.get("pronuncia") or {}
LINHAS = le_roteiro()
PAUSA = 0.26


def transcrever(wav, prompt):
    """Palavras com tempo: mlx-whisper no Mac com chip Apple; faster-whisper no resto."""
    try:
        import mlx_whisper
        r = mlx_whisper.transcribe(wav, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="pt",
                                   word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt)
        return [w for seg in r["segments"] for w in seg["words"]], r["text"]
    except ImportError:
        # o leitor do modelo não abre pasta com acento no Windows: guarda o modelo na pasta pública
        if os.name == "nt" and not os.path.expanduser("~").isascii():
            os.environ.setdefault("HF_HOME", os.path.join(os.environ.get("PUBLIC") or os.path.join(os.environ.get("SystemDrive", "C:") + os.sep, "Users", "Public"), "luz-camera-prompt", "modelos"))
        from faster_whisper import WhisperModel
        segs = None
        for onde, conta in ((("cuda", "float16"),) if placa_nvidia() else ()) + (("cpu", "int8"),):
            try:
                segs = list(WhisperModel("large-v3-turbo", device=onde, compute_type=conta).transcribe(
                    wav, language="pt", word_timestamps=True, condition_on_previous_text=False, initial_prompt=prompt)[0])
                break
            except Exception:
                if onde == "cpu":
                    raise
        return ([{"word": w.word, "start": w.start, "end": w.end} for s in segs for w in s.words],
                " ".join(s.text for s in segs))


def placa_nvidia():
    """A placa NVIDIA só serve com as bibliotecas dela instaladas; sem elas, o programa fecha no meio da transcrição."""
    import ctypes
    try:
        import ctranslate2
        if not ctranslate2.get_cuda_device_count():
            return False
        for lib in ("cublas64_12.dll", "cudnn_ops64_9.dll") if os.name == "nt" else ("libcublas.so.12", "libcudnn_ops.so.9"):
            ctypes.CDLL(lib, winmode=0)
        return True
    except Exception:
        return False


async def tts(texto, mp3, js):
    import edge_tts
    com = edge_tts.Communicate(texto, VOZ, rate=RATE, boundary="WordBoundary")
    palavras = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                palavras.append({"text": ch["text"], "start": ch["offset"] / 1e7,
                                 "end": (ch["offset"] + ch["duration"]) / 1e7})
    json.dump(palavras, open(js, "w", encoding="utf-8"), ensure_ascii=False)


def decodifica(mp3):
    raw = subprocess.check_output([FF, "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(SR),
                                   "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32)


def pontas(x, limiar_db=-42):
    """Primeira e última amostra audível (janela de 10 ms)."""
    w = SR // 100
    n = len(x) // w
    rms = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12)
    on = np.where(20 * np.log10(rms) > limiar_db)[0]
    return on[0] * w, (on[-1] + 1) * w


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^\w,]", "", "".join(c for c in s if not unicodedata.combining(c))).strip(",")


def alinha(toks, ouvidas, fim_audio):
    """Tempo de cada palavra do roteiro (toks) a partir das palavras ouvidas [{word, start, end}].
    Palavras ouvidas diferente (ex.: a marca lida em duas partes) dividem o tempo pelas letras."""
    sm = difflib.SequenceMatcher(a=[norm(t) for t in toks], b=[norm(w["word"]) for w in ouvidas], autojunk=False)
    ini, fim = [None] * len(toks), [None] * len(toks)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for a_, b_ in zip(range(i1, i2), range(j1, j2)):
                if op == "equal" or difflib.SequenceMatcher(None, norm(toks[a_]), norm(ouvidas[b_]["word"])).ratio() >= 0.6:
                    ini[a_], fim[a_] = ouvidas[b_]["start"], ouvidas[b_]["end"]
        elif op == "replace" and i2 - i1 == 1:  # uma palavra do roteiro ouvida como várias
            ini[i1], fim[i1] = ouvidas[j1]["start"], ouvidas[j2 - 1]["end"]
    k = 0
    while k < len(toks):
        if ini[k] is not None:
            k += 1
            continue
        j = k
        while j < len(toks) and ini[j] is None:
            j += 1
        t0, t1 = (fim[k - 1] if k else 0.0), (ini[j] if j < len(toks) else fim_audio)
        letras = [max(1, len(norm(toks[m]))) for m in range(k, j)]
        t = t0
        for m, n in zip(range(k, j), letras):
            d = (t1 - t0) * n / sum(letras)
            ini[m], fim[m] = t, t + d
            t += d
        k = j
    return ini, fim


def de_take(arquivo, pausa_max=0.38, pausa_virgula=0.24):
    """Narração contínua → (amostras, duração, linhas, palavras) no formato do palavras.json."""
    x = decodifica(arquivo)
    a, b = pontas(x)
    x = x[max(0, a - int(0.03 * SR)):min(len(x), b + int(0.08 * SR))]
    tmp = os.path.join(OUT, "_take.wav")
    np.clip(x, -1, 1).astype(np.float32).tofile(tmp + ".f32")
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i",
                    tmp + ".f32", tmp], check=True)
    os.remove(tmp + ".f32")
    roteiro = " ".join(t for t, _, _ in LINHAS)
    ouvidas, texto_ouvido = transcrever(tmp, roteiro)
    os.remove(tmp)
    toks = [(i, tok) for i, (texto, _, _) in enumerate(LINHAS) for tok in texto.split()]
    sm = difflib.SequenceMatcher(a=[norm(t) for _, t in toks], b=[norm(w["word"]) for w in ouvidas],
                                 autojunk=False)
    ini, fim = [None] * len(toks), [None] * len(toks)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for a_, b_ in zip(range(i1, i2), range(j1, j2)):  # "baixa" ouvido como "baixe" vale
                if op == "equal" or difflib.SequenceMatcher(None, norm(toks[a_][1]),
                                                            norm(ouvidas[b_]["word"])).ratio() >= 0.6:
                    ini[a_], fim[a_] = ouvidas[b_]["start"], ouvidas[b_]["end"]
        elif op == "replace" and i2 - i1 == 1:  # "1,6" ouvido como "1" + ",6"
            junto = "".join(norm(w["word"]).replace(",", "") for w in ouvidas[j1:j2])
            if junto == norm(toks[i1][1]).replace(",", ""):
                ini[i1], fim[i1] = ouvidas[j1]["start"], ouvidas[j2 - 1]["end"]
    casadas = sum(v is not None for v in ini)
    # palavras que o Whisper ouviu diferente (ex.: um nome de marca): tempo dividido pelas letras
    k = 0
    while k < len(toks):
        if ini[k] is not None:
            k += 1
            continue
        j = k
        while j < len(toks) and ini[j] is None:
            j += 1
        t0 = fim[k - 1] if k else 0.0
        t1 = ini[j] if j < len(toks) else len(x) / SR
        letras = [max(1, len(norm(toks[m][1]))) for m in range(k, j)]
        t = t0
        for m, n in zip(range(k, j), letras):
            d = (t1 - t0) * n / sum(letras)
            ini[m], fim[m] = t, t + d
            t += d
        k = j
    # o Whisper às vezes gruda a pausa (ou a respiração antes da frase) numa palavra:
    # aproxima início/fim de onde a voz está; no começo de frase o limiar é mais alto
    # pra não confundir respiração com fala
    comeco = {k for k in range(len(toks)) if k == 0 or toks[k][0] != toks[k - 1][0]}
    w10 = SR // 100
    n10 = len(x) // w10
    db = 20 * np.log10(np.sqrt((x[:n10 * w10].reshape(n10, w10) ** 2).mean(1) + 1e-12))
    for k in range(len(toks)):
        f, lim = int(ini[k] * 100), int(min(fim[k], ini[k] + 0.35) * 100)
        while f < min(lim, n10 - 1) and db[f] < (-32 if k in comeco else -42):
            f += 1
        g, lim0 = int(fim[k] * 100) - 1, int(max(f / 100, fim[k] - 0.35) * 100)
        while g > lim0 and g < n10 and db[g] < -42:
            g -= 1
        ini[k], fim[k] = f / 100, max(f / 100 + 0.05, min(fim[k], (g + 1) / 100))
    # pausas: encurta as longas, respeita as pedidas no roteiro e as horas marcadas
    ops, acum = [], max(0.0, (LINHAS[0][2] or 0) - ini[0]) or INICIO  # (posição no take, delta em s)
    comeca = acum
    for k in range(len(toks) - 1):
        gap = ini[k + 1] - fim[k]
        mesma_linha = toks[k][0] == toks[k + 1][0]
        alvo = min(gap, pausa_virgula if mesma_linha else pausa_max)
        if not mesma_linha and LINHAS[toks[k][0]][1] is not None:
            alvo = LINHAS[toks[k][0]][1]
        if not mesma_linha and LINHAS[toks[k + 1][0]][2] is not None:
            alvo = max(0.06, gap + LINHAS[toks[k + 1][0]][2] - (ini[k + 1] + acum))
        if abs(alvo - gap) > 0.02:
            ops.append(((fim[k] + ini[k + 1]) / 2, alvo - gap))
            acum += alvo - gap
    partes, pos, desloc = [np.zeros(int(comeca * SR), np.float32)], 0, []
    for centro, delta in ops:
        if delta < 0:
            c0, c1 = int((centro + delta / 2) * SR), int((centro - delta / 2) * SR)
            partes.append(x[pos:c0])
            pos = c1
        else:
            c = int(centro * SR)
            partes += [x[pos:c], np.zeros(int(delta * SR), np.float32)]
            pos = c
        desloc.append((centro, delta))
    partes.append(x[pos:])
    novo = lambda t: comeca + t + sum(d for c, d in desloc if c < t)
    palavras, linhas = [], []
    for k, (i, tok) in enumerate(toks):
        palavras.append({"text": tok, "start": round(novo(ini[k]), 3), "end": round(novo(fim[k]), 3),
                         "linha": i})
    for i, (texto, _, _) in enumerate(LINHAS):
        ws = [p for p in palavras if p["linha"] == i]
        linhas.append({"i": i, "texto": texto, "start": ws[0]["start"], "end": ws[-1]["end"]})
    y = np.concatenate(partes)
    print(f"take: {len(x) / SR:.2f}s → {len(y) / SR:.2f}s, {casadas}/{len(toks)} palavras casadas, "
          f"{len(ops)} pausas ajustadas")
    print("whisper:", texto_ouvido.strip())
    return y, len(y) / SR, linhas, palavras


def grava(y, dur, linhas, palavras):
    bruto = os.path.join(OUT, "_bruto.f32")
    np.asarray(y, np.float32).tofile(bruto)
    wav = os.path.join(OUT, "narracao.wav")
    entrada = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", bruto]
    medida = subprocess.run([FF, "-hide_banner"] + entrada + [
                            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    bloco_json = medida[medida.rindex("{"):]
    m = json.loads(bloco_json[:bloco_json.index("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:"
          f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run([FF, "-v", "error", "-y"] + entrada + ["-af", af, "-ar", str(SR),
                                                          "-c:a", "pcm_s24le", wav], check=True)
    os.remove(bruto)
    json.dump({"duracao": round(dur, 3), "linhas": linhas, "palavras": palavras},
              open(os.path.join(OUT, "palavras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    limpa = lambda t: re.sub(r"[.,;:…]+$", "", t).strip("\"“”()") or t  # na tela, a frase vai sem ponto final
    voz = {"duracao": round(dur, 3), "linhas": [{"t": l["texto"], "s": l["start"], "e": l["end"]} for l in linhas],
           "p": [{"l": p["linha"], "t": limpa(p["text"]), "s": p["start"], "e": p["end"]} for p in palavras]}
    open(os.path.join(OUT, "voz.js"), "w", encoding="utf-8").write("window.VOZ = " + json.dumps(voz, ensure_ascii=False) + ";\n")
    print(f"narração: {dur:.2f}s, {len(palavras)} palavras")
    for l in linhas:
        ws = [p for p in palavras if p["linha"] == l["i"]]
        print(f"linha {l['i']}  {l['start']:6.2f} a {l['end']:6.2f}  " +
              " ".join(f"{p['text']}@{p['start']:.2f}" for p in ws))


def main():
    os.makedirs(OUT, exist_ok=True)
    if "--texto" in sys.argv:  # o texto pra colar no ElevenLabs (uma tomada só)
        fala = " ".join(t for t, _, _ in LINHAS)
        for orig, alt in PRONUNCIA.items():
            fala = fala.replace(orig, alt)
        print(fala)
        return
    if "--take" in sys.argv:
        grava(*de_take(sys.argv[sys.argv.index("--take") + 1]))
        return
    os.makedirs(os.path.join(OUT, "linhas"), exist_ok=True)
    pedacos, palavras, linhas, t = [], [], [], INICIO
    for i, (texto, pausa, hora) in enumerate(LINHAS):
        fala = texto
        for orig, alt in PRONUNCIA.items():
            fala = fala.replace(orig, alt)
        h = hashlib.sha1(f"{VOZ}|{RATE}|{fala}".encode()).hexdigest()[:10]
        mp3 = os.path.join(OUT, "linhas", f"{i:02d}_{h}.mp3")
        js = mp3[:-4] + ".json"
        if not os.path.exists(js):
            asyncio.run(tts(fala, mp3, js))
        x = decodifica(mp3)
        a, b = pontas(x)
        a = max(0, a - int(0.02 * SR))
        b = min(len(x), b + int(0.04 * SR))
        ouvidas = [{"word": p["text"], "start": p["start"], "end": p["end"]} for p in json.load(open(js, encoding="utf-8"))]
        toks = texto.split()
        ini, fim = alinha(toks, ouvidas, b / SR)
        if hora is not None:  # a primeira palavra cai na hora marcada, se a frase de antes já terminou
            t = max(t - PAUSA * 0.6 if linhas else 0.0, hora - ini[0] + a / SR)
        for tok, s0, s1 in zip(toks, ini, fim):
            palavras.append({"text": tok, "start": round(t + s0 - a / SR, 3), "end": round(t + s1 - a / SR, 3), "linha": i})
        linhas.append({"i": i, "texto": texto, "start": palavras[-len(toks)]["start"], "end": palavras[-1]["end"]})
        pedacos.append((int(t * SR), x[a:b]))
        t += (b - a) / SR + (PAUSA if pausa is None else pausa)
    total = max(p + len(x) for p, x in pedacos)
    y = np.zeros(total, np.float32)
    for p, x in pedacos:
        y[p:p + len(x)] += x
    grava(y, total / SR, linhas, palavras)


if __name__ == "__main__":
    main()
