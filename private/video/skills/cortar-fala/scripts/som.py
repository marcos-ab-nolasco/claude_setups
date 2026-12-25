"""Som: escolhe o canal bom, casa o microfone separado, emenda sem estalo, limpa e entrega no volume das redes."""
import json
import re
import wave

import numpy as np

from comum import SR, Erro, audio_bruto, db, ff


def grava_wav(p, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = x[:, None]
    with wave.open(str(p), "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).round().astype("<i2").tobytes())


def le_wav(p):
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768


def escolhe(arq, inf):
    """Uma voz só, em mono: compara as faixas e os lados e fica com a mais limpa."""
    if not inf["audios"]:
        raise Erro(f"{arq} não tem som. O corte é feito pela fala: mande a gravação com áudio, ou o microfone separado com --microfone")
    from fala import limiar, volume
    op = []
    for a in inf["audios"][:4]:
        x = audio_bruto(arq, a["faixa"], 2)
        lados = [("mono", x.mean(1))] if np.abs(x[:, 0] - x[:, 1]).mean() < 0.02 * np.abs(x).mean() + 1e-7 else [("esquerdo", x[:, 0]), ("direito", x[:, 1]), ("mono", x.mean(1))]
        for nome, y in lados:
            v = volume(y[::3])
            if not len(v):
                continue
            alto, chao = np.percentile(v, 92), np.percentile(v, 10)
            estouro = float(np.mean(np.abs(y) > 0.985))
            op.append((min(alto - chao, 45) + 0.25 * min(0, alto + 24) - 3000 * estouro + (1.5 if nome == "mono" else 0), nome, a["faixa"], y))
    if not op:
        raise Erro("o som desta gravação está vazio")
    n, nome, faixa, y = max(op, key=lambda o: o[0])
    return y, f"faixa {faixa}, {nome}" if len(op) > 1 else "única"


def casa_microfone(mic, cam):
    """Alinha a gravação do microfone com o som da câmera: atraso e também a deriva de relógio em vídeo longo."""
    from scipy.signal import correlate
    from fala import volume
    a, b = volume(mic[::3]), volume(cam[::3])
    norm = lambda v: (np.clip(v, np.percentile(v, 10), None) - np.mean(np.clip(v, np.percentile(v, 10), None))) / (np.std(v) + 1e-6)
    c = correlate(norm(b), norm(a), "full", "fft")
    k = int(np.argmax(c))
    atraso = (k - (len(a) - 1)) * 0.01
    forca = c[k] / min(len(a), len(b))
    if forca < 0.25:
        raise Erro("o microfone separado não parece ser da mesma gravação (não consegui casar o som dos dois)")
    pontos, n = [], len(cam) / SR
    for t in np.linspace(0.08, 0.92, 9) * n:     # ajuste fino em vários pontos
        i, j = int((t - 2) * SR), int((t + 2) * SR)
        p, q = int((t - 2 - atraso - 0.05) * SR), int((t + 2 - atraso + 0.05) * SR)
        if i < 0 or p < 0 or j > len(cam) or q > len(mic):
            continue
        x, y = cam[i:j:3] - cam[i:j:3].mean(), mic[p:q:3] - mic[p:q:3].mean()
        e = correlate(y, x, "valid", "fft") / (np.sqrt(np.sum(x ** 2) * np.sum(y ** 2)) + 1e-9)
        m = int(np.argmax(np.abs(e)))
        if abs(e[m]) > 0.15:
            pontos.append((t, (p + m * 3) / SR - (t - 2)))
    if len(pontos) >= 2:
        T, D = np.array(pontos).T
        bom = np.abs(D - np.median(D)) < 0.06
        ang, base = np.polyfit(T[bom], D[bom], 1) if bom.sum() >= 4 and n > 120 else (0.0, float(np.median(D[bom])))
    else:
        ang, base = 0.0, -atraso
    onde = np.arange(len(cam)) * (1 + ang) + base * SR
    return np.interp(onde, np.arange(len(mic)), mic, left=0, right=0).astype(np.float32), -base, ang * n


def emenda(segs, sons, ws, fps, total):
    """Junta os trechos por cima um do outro em 12 ms: corte seco de som dá estalo."""
    sai = np.zeros(int(round(total * SR / fps)) + SR // 10, np.float32)
    x = int(0.006 * SR)
    junto = []
    for s in segs:
        if junto and junto[-1]["f"] == s["f"] and abs(junto[-1]["ini"] + junto[-1]["n"] / fps - s["ini"]) < 0.002:
            junto[-1]["n"] += s["n"]
            junto[-1]["ps"] = junto[-1]["ps"] + s["ps"]
        else:
            junto.append({k: s[k] for k in ("f", "ini", "n", "q0", "ps")})
    ganhos(junto, sons, ws)
    for s in junto:
        a, z = int(round(s["q0"] * SR / fps)), int(round((s["q0"] + s["n"]) * SR / fps))
        o, i = sons[s["f"]], int(round(s["ini"] * SR))
        u = s["ps"][-1]                              # a última sílaba termina de soar por baixo do plano seguinte
        livre = (ws[u + 1]["ini"] if u + 1 < len(ws) and ws[u + 1]["f"] == s["f"] else len(o) / SR) - ws[u]["fim"]
        rabo = int(SR * max(0.006, min(0.14, ws[u]["fim"] + livre - 0.03 - (s["ini"] + s["n"] / fps))))
        idx = np.arange(i - x, i + (z - a) + rabo)
        y = np.where((idx >= 0) & (idx < len(o)), o[np.clip(idx, 0, len(o) - 1)], 0) * 10 ** (s["ganho"] / 20)
        r, q = np.sin(np.linspace(0, np.pi / 2, 2 * x)), np.cos(np.linspace(0, np.pi / 2, rabo + x))
        if len(y) > len(r) + len(q):
            y[:len(r)] *= r
            y[len(y) - len(q):] *= q
        p = a - x
        c = max(0, -p)
        fim = min(len(sai), p + len(y))
        sai[p + c:fim] += y[c:fim - p]
    return sai[: int(round(total * SR / fps))]


def mede(p):
    t = ff("-i", p, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-")
    return {k: float(v) for k, v in json.loads(t[t.rindex("{"):t.rindex("}") + 1]).items() if re.match(r"^-?(\d|inf)", v)}


def trata(entra, sai, o, ruido, musica=None, dur=0):
    """Voz limpa, música por baixo e volume final. Duas passadas, para não bombear."""
    lufs = float(o.get("lufs", -14))
    fv = []
    if o.get("limpar", True):
        fv += ["highpass=f=75"]
        if ruido is not None and ruido > -66:      # chiado de fundo audível
            fv += [f"afftdn=nr={min(14, max(5, ruido + 72)):.0f}:nf={max(-75, min(-25, ruido)):.0f}:tn=1"]
        fv += ["acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:knee=6:makeup=1", "equalizer=f=3200:t=q:w=1.1:g=1.5"]
    meio = sai.with_name("_mistura.wav")
    if musica:
        if not info_som(musica):
            raise Erro(f"não consegui abrir a música: {musica}")
        base = sai.with_name("_voz.wav")
        ff("-i", entra, "-af", ",".join([*fv, "loudnorm=I=-16:TP=-2:LRA=11"]), "-ar", SR, "-ac", 1, base)
        vol = -16 - float(o.get("musica_abaixo", 18))
        ff("-i", base, "-stream_loop", -1, "-ss", float(o.get("musica_de", 0)), "-i", musica, "-filter_complex",
           f"[0:a]asplit[v][k];[1:a]aresample={SR},loudnorm=I={max(-60, vol + 4):.1f}:TP=-3:LRA=7,aresample={SR},atrim=0:{dur:.3f},afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 1.6):.2f}:d=1.6[m];"
           f"[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=450[b];[v]aformat=channel_layouts=stereo[v2];[v2][b]amix=inputs=2:duration=first:normalize=0[o]",
           "-map", "[o]", "-ar", SR, "-ac", 2, meio)
        base.unlink()
    else:
        ff("-i", entra, "-af", ",".join(fv or ["anull"]), "-ar", SR, "-ac", 2, meio)
    m = mede(meio)
    g = lufs - m["input_i"]
    if not np.isfinite(g):
        raise Erro("o vídeo cortado ficou mudo")
    ff("-i", meio, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=60:level=0,aresample={SR}", "-ac", 2, sai)
    r = mede(sai)
    if abs(r["input_i"] - lufs) > 0.4:            # o limitador comeu um pouco: devolve
        g += min(4, lufs - r["input_i"])
        ff("-i", meio, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=60:level=0,aresample={SR}", "-ac", 2, sai)
        r = mede(sai)
    meio.unlink()
    return {"lufs": r["input_i"], "pico": r["input_tp"]}


def info_som(p):
    import subprocess
    from comum import FFMPEG
    return b"Audio:" in subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-i", str(p)], capture_output=True).stderr


def ganhos(segs, sons, ws):
    """Iguala tomadas gravadas mais longe ou mais baixo, no máximo 6 dB."""
    r = []
    for s in segs:
        y = np.concatenate([sons[s["f"]][int(ws[k]["ini"] * SR):int(ws[k]["fim"] * SR)] for k in s["ps"]] or [np.zeros(1, np.float32)])
        r.append(float(db(np.sqrt(np.mean(y ** 2) + 1e-12))))
    if not r:
        return
    pes = [max(0.05, s["n"]) for s in segs]
    ordem = np.argsort(r)
    meio = np.array(r)[ordem][np.searchsorted(np.cumsum(np.array(pes)[ordem]), sum(pes) / 2)]
    for s, x in zip(segs, r):
        s["ganho"] = float(np.clip((meio - x) * 0.7, -6, 6)) if s["n"] > 8 else 0.0
