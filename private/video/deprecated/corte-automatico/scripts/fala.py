"""Ouve a gravação: onde há voz, que palavra foi dita em que instante, e onde cada som começa e termina de verdade."""
import sys

import numpy as np

from comum import SKILL, db, diz

JANELA = 512 / 16000          # passo do detector de voz
PASSO = 0.01                  # passo da curva de volume
PEDIDO = {                    # o modelo tende a "limpar" a fala; este começo pede que ele escreva os tropeços
    "pt": "Hã, é... então, eu, eu queria, é, queria falar, tipo, que a gente... que a gente vai começar.",
    "en": "Um, so, I, I wanted to, uh, wanted to say, like, that we... that we are about to start.",
    "es": "Eh, este... o sea, yo, yo quería, eh, quería decir que nosotros... que nosotros vamos a empezar.",
}
FANTASMAS = ("amara.org", "legendas pela", "legenda adriana", "subtitles by", "subtítulos", "thanks for watching", "inscreva-se no canal",
             "obrigado por assistir", "transcrição e legendas")
_modelo = {}


def voz(a16):
    """Chance de haver voz em cada janela de 32 ms."""
    import onnxruntime as ort
    o = ort.SessionOptions()
    o.intra_op_num_threads = o.inter_op_num_threads = 1
    o.log_severity_level = 4
    s = ort.InferenceSession((SKILL / "modelos/fala.onnx").read_bytes(), o, providers=["CPUExecutionProvider"])
    n = -(-len(a16) // 512)
    x = np.pad(a16.astype(np.float32), (0, n * 512 - len(a16))).reshape(-1, 512)
    ctx = np.vstack([np.zeros((1, 64), np.float32), x[:-1, -64:]])
    x = np.concatenate([ctx, x], 1)
    h = c = np.zeros((1, 1, 128), np.float32)
    sai = []
    for i in range(0, n, 8000):
        y, h, c = s.run(None, {"input": x[i:i + 8000], "h": h, "c": c})
        sai.append(np.asarray(y).reshape(-1))
    return np.concatenate(sai) if sai else np.zeros(0, np.float32)


def volume(a16):
    """Volume em dB a cada 10 ms (janela de 20 ms), sem o ronco abaixo de 90 Hz."""
    from scipy.signal import butter, sosfilt
    x = sosfilt(butter(2, 90, "high", fs=16000, output="sos"), a16).astype(np.float32)
    n = len(x) // 160
    q = np.add.reduceat(x[: n * 160] ** 2, np.arange(0, n * 160, 160)) / 160 if n else np.zeros(0)
    return db(np.sqrt(np.convolve(q, [0.25, 0.5, 0.25], "same")))


def regioes(p, liga=0.5, desliga=0.35, junta=0.25, minimo=0.1):
    r, ini = [], None
    for i, x in enumerate(p):
        if ini is None and x >= liga:
            ini = i
        elif ini is not None and x < desliga:
            r.append([ini * JANELA, i * JANELA])
            ini = None
    if ini is not None:
        r.append([ini * JANELA, len(p) * JANELA])
    j = []
    for a, b in r:
        if j and a - j[-1][1] < junta:
            j[-1][1] = b
        else:
            j.append([a, b])
    return [x for x in j if x[1] - x[0] >= minimo]


def blocos(regs, dur, alvo=14.0):
    """Pedaços curtos, sempre cortados em silêncio: em blocos longos o modelo junta duas tomadas iguais em uma."""
    b = []
    for a, z in regs:
        if b and z - b[-1][0] <= alvo and a - b[-1][1] < 2.5:
            b[-1][1] = z
        else:
            b.append([a, z])
    return [(max(0, a - 0.2), min(dur, z + 0.25)) for a, z in b]


def motor():
    import os
    if os.environ.get("CORTE_MOTOR") != "cpu":
        try:
            import mlx_whisper  # noqa: F401
            return "mlx"
        except Exception:
            pass
    return "ct2"


def _carrega():
    if "m" not in _modelo:
        from comum import MAC
        if MAC:  # o leitor de arquivo que vem junto briga com o OpenCV no Mac, e aqui o som já chega pronto
            import types
            sys.modules.setdefault("av", types.ModuleType("av"))
        from faster_whisper import WhisperModel
        import os
        try:
            import ctranslate2
            placa = ctranslate2.get_cuda_device_count() > 0
        except Exception:
            placa = False
        for disp, tipo in ([("cuda", "float16")] if placa else []) + [("cpu", "int8")]:
            try:
                m = WhisperModel("large-v3-turbo", device=disp, compute_type=tipo, cpu_threads=min(8, os.cpu_count() or 4))
                if disp == "cuda":  # placa sem as bibliotecas certas só falha na hora de usar
                    list(m.transcribe(np.zeros(16000, np.float32), language="pt")[0])
                _modelo["m"] = m
                break
            except Exception as e:
                if disp == "cpu":
                    raise
                diz(f"  a placa de vídeo não respondeu ({str(e)[:80]}); sigo no processador")
    return _modelo["m"]


def transcreve(x, idioma=None, pedido=None):
    """Devolve (idioma, palavras, confiança do pedaço)."""
    if motor() == "mlx":
        import mlx_whisper
        r = mlx_whisper.transcribe(x, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language=idioma, word_timestamps=True,
                                   condition_on_previous_text=False, initial_prompt=pedido, temperature=(0.0, 0.2, 0.4))
        segs = [(s["words"], s.get("no_speech_prob", 0), s.get("avg_logprob", 0)) for s in r["segments"]]
        ps = [{"t": w["word"], "ini": float(w["start"]), "fim": float(w["end"]), "conf": float(w["probability"]), "lp": lp} for ws, _, lp in segs for w in ws]
        return r["language"], ps
    segs, i = _carrega().transcribe(x, language=idioma, word_timestamps=True, condition_on_previous_text=False, initial_prompt=pedido,
                                    beam_size=5, temperature=[0.0, 0.2, 0.4])
    ps = [{"t": w.word, "ini": w.start, "fim": w.end, "conf": w.probability, "lp": s.avg_logprob} for s in segs for w in (s.words or [])]
    return i.language, ps


def _limpa(ps, a, z, p):
    """Junta pedaços de palavra, tira o que o modelo inventou em trecho sem voz."""
    r = []
    for w in ps:
        t = w["t"]
        if r and t and not t.startswith(" ") and t.strip(".,!?…:;\"'”’-") and (r[-1]["t"].endswith("-") or t.startswith("-") or t[0].isdigit()):
            r[-1]["t"] += t
            r[-1]["fim"] = a + w["fim"]
            continue
        if not any(c.isalnum() for c in t):
            if r:
                r[-1]["t"] += t.strip()
            continue
        r.append({"t": t.strip(), "ini": a + w["ini"], "fim": a + w["fim"], "conf": round(w["conf"], 2)})
    frase = " ".join(w["t"] for w in r).lower()
    if any(f in frase for f in FANTASMAS) and len(r) < 14 and np.mean([w["conf"] for w in r] or [1]) < 0.75:
        return []
    fica = []
    for w in r:
        i, f = int(w["ini"] / JANELA), int(w["fim"] / JANELA) + 1
        if p[max(0, i - 3):f + 3].max(initial=0) >= 0.3:
            fica.append(w)
    return fica


def palavras(a16, idioma=None, nomes=(), conta=lambda f: None):
    p, v = voz(a16), volume(a16)
    regs, dur = regioes(p), len(a16) / 16000
    if not regs:
        return idioma, [], [], p, v
    bl = blocos(regs, dur)
    if not idioma:
        am = np.concatenate([a16[int(a * 16000):int(z * 16000)] for a, z in bl[:4]])[:16000 * 28]
        idioma, _ = transcreve(am)
    pedido = PEDIDO.get(idioma, "") + (" " + ", ".join(nomes) + "." if nomes else "")
    tudo = []
    for k, (a, z) in enumerate(bl):
        _, ps = transcreve(a16[int(a * 16000):int(z * 16000)], idioma, pedido.strip() or None)
        tudo += _limpa(ps, a, z, p)
        conta((k + 1) / len(bl))
    tudo.sort(key=lambda w: w["ini"])
    ajusta(tudo, v, dur)
    # segunda escuta: voz clara sem nenhuma palavra em cima
    sobra = []
    for a, z in ilhas(tudo, p, dur):
        if z - a >= 0.35:
            _, ps = transcreve(a16[int(max(0, a - 0.15) * 16000):int((z + 0.15) * 16000)], idioma, pedido.strip() or None)
            novas = [w for w in _limpa(ps, max(0, a - 0.15), z + 0.15, p) if w["conf"] > 0.35 and w["fim"] > a - 0.05 and w["ini"] < z + 0.05]
            if novas and len(novas) <= (z - a) * 7 + 2:
                for w in novas:
                    w["ini"], w["fim"] = max(a, w["ini"]), min(z, max(w["fim"], w["ini"] + 0.05))
                tudo += novas
                continue
        sobra.append([round(a, 2), round(z, 2)])
    tudo.sort(key=lambda w: w["ini"])
    ajusta(tudo, v, dur)
    return idioma, tudo, sobra, p, v


def ilhas(ws, p, dur):
    """Trechos em que o detector ouve voz e a transcrição não tem palavra."""
    m = p >= 0.6
    for w in ws:
        m[max(0, int((w["ini"] - 0.06) / JANELA)):int((w["fim"] + 0.06) / JANELA) + 1] = False
    r, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]:
                j += 1
            if (j - i) * JANELA >= 0.18:
                r.append((i * JANELA, min(dur, j * JANELA)))
            i = j
        else:
            i += 1
    return r


def limiar(v):
    """Separa silêncio de fala para esta gravação, com este microfone."""
    if not len(v):
        return -50.0
    chao, fala = np.percentile(v, 8), np.percentile(v, 92)
    return float(chao + np.clip(0.4 * (fala - chao), 5, 18))


def ajusta(ws, v, dur):
    """O modelo erra a borda da palavra em até 0,3 s. Aqui a borda vai para onde o som realmente começa e acaba."""
    if not ws:
        return
    calado = v < limiar(v)
    n = len(v)
    q = lambda t: int(np.clip(round(t / PASSO), 0, max(0, n - 1)))

    def vaos(a, b):
        r, i = [], a
        while i < b:
            if calado[i]:
                j = i
                while j < b and calado[j]:
                    j += 1
                if j - i >= 5:
                    r.append((i, j))
                i = j
            else:
                i += 1
        return r

    for a, b in zip(ws, ws[1:]):
        if b["ini"] < a["fim"]:
            a["fim"] = b["ini"] = (a["fim"] + b["ini"]) / 2
        ma, mb = (a["ini"] + min(a["fim"], a["ini"] + 0.5)) / 2, (max(b["ini"], b["fim"] - 0.5) + b["fim"]) / 2
        z = vaos(q(ma), q(mb))
        if z:
            depois = [x for x in z if x[1] * PASSO > a["fim"] - 0.25] or z
            antes = [x for x in z if x[0] * PASSO < b["ini"] + 0.25] or z
            a["fim"], b["ini"] = depois[0][0] * PASSO, antes[-1][1] * PASSO
            if b["ini"] < a["fim"]:
                m = max(z, key=lambda x: x[1] - x[0])
                a["fim"], b["ini"] = m[0] * PASSO, m[1] * PASSO
        else:
            c = (a["fim"] + b["ini"]) / 2
            i, j = max(q(ma) + 1, q(c - 0.09)), min(q(mb), q(c + 0.09) + 1)
            if j > i:
                a["fim"] = b["ini"] = (i + int(np.argmin(v[i:j]))) * PASSO
    p, u = ws[0], ws[-1]
    z = vaos(q(max(0, p["ini"] - 0.4)), q((p["ini"] + p["fim"]) / 2))
    if z:
        p["ini"] = z[-1][1] * PASSO
    z = vaos(q((u["ini"] + u["fim"]) / 2), q(min(dur, u["fim"] + 0.6)))
    if z:
        u["fim"] = z[0][0] * PASSO
    for w in ws:
        if w["fim"] - w["ini"] < 0.04:
            w["fim"] = w["ini"] + 0.04
        w["ini"], w["fim"] = round(w["ini"], 3), round(w["fim"], 3)


if __name__ == "__main__":
    sys.exit("Use o corte.py")
