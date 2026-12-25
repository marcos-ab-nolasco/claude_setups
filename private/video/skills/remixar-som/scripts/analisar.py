#!/usr/bin/env python3
"""Ouve qualquer som e escreve o que encontrou: analise.json + RESUMO.md + mapa.png (e as faixas separadas em faixas/).
  analisar.py ARQUIVO --saida PASTA [--tipo musica|fala|som] [--bpm N] [--compasso 3|4] [--tempo1 SEG] [--tom "Am"] [--de SEG --ate SEG] [--sem-separar]"""
import argparse, json, os, subprocess, sys, warnings
import numpy as np, soundfile as sf
from scipy.ndimage import median_filter, uniform_filter1d
from som import SR, db, est, fade, filt, grava, le, lufs, video
warnings.filterwarnings("ignore"); os.environ.setdefault("HF_HUB_VERBOSITY", "error")  # o Demucs 4.1 baixa o modelo do Hugging Face: sem o aviso de "HF_TOKEN", que não faz falta
import librosa
NOTAS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]; H = 512

def separa(x, pasta):
    """voz, bateria, baixo e resto. Com Demucs; sem ele, uma separação simples (só bateria e harmonia)"""
    f = os.path.join(pasta, "faixas"); os.makedirs(f, exist_ok=True); nomes = ("voz", "bateria", "baixo", "resto")
    if all(os.path.exists(os.path.join(f, n + ".wav")) for n in nomes): return {n: est(sf.read(os.path.join(f, n + ".wav"))[0])[:len(x)] for n in nomes}, "guardado"
    try:
        import torch; from demucs.apply import apply_model; from demucs.pretrained import get_model
        m = get_model("htdemucs"); m.eval(); d = "cuda" if torch.cuda.is_available() else "mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu"
        y = librosa.resample(x.T.astype(np.float32), orig_sr=SR, target_sr=m.samplerate); r = y.mean(0); a, s = r.mean(), r.std() + 1e-6
        def vai(d):
            with torch.no_grad(): return apply_model(m, torch.tensor((y - a) / s, dtype=torch.float32)[None], device=d, shifts=1, split=True, overlap=.25, progress=False)[0].cpu().numpy() * s
        try: q = vai(d)
        except Exception: q = vai("cpu")
        ordem = {"vocals": "voz", "drums": "bateria", "bass": "baixo", "other": "resto"}; st = {ordem[n]: librosa.resample(q[i], orig_sr=m.samplerate, target_sr=SR).T.astype(float) for i, n in enumerate(m.sources)}; como = "demucs"
    except ImportError:
        st = {k: np.zeros_like(x) for k in nomes}
        for c in (0, 1): S = librosa.stft(x[:, c]); h, p = librosa.decompose.hpss(S, margin=(1, 2)); st["bateria"][:, c] = librosa.istft(p, length=len(x)); st["resto"][:, c] = librosa.istft(S - p, length=len(x))
        st["baixo"] = filt(st["resto"], 140); st["resto"] = st["resto"] - st["baixo"]; como = "simples"
    st = {k: np.pad(v[:len(x)], ((0, max(0, len(x) - len(v))), (0, 0))) for k, v in st.items()}
    for k, v in st.items(): sf.write(os.path.join(f, k + ".wav"), v, SR, subtype="FLOAT")
    return st, como

def ataque(x): return librosa.onset.onset_strength(y=x, sr=SR, hop_length=H, aggregate=np.median)
def batidas(x, bat, bpm=None):
    """tempos da música, acompanhando o andamento quando ele varia"""
    m = est(x).mean(1); b = est(bat).mean(1); usa = np.sqrt((b ** 2).mean()) > .12 * np.sqrt((m ** 2).mean()); env = ataque(b) + .35 * ataque(m) if usa else ataque(m); fps = SR / H
    if env.max() < 1e-6: return np.array([]), 0., False, env
    if bpm: guia = np.full(len(env), float(bpm)); aperto = 400
    else:
        geral = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=env, sr=SR, hop_length=H, ac_size=12))[0]); din = librosa.feature.tempo(onset_envelope=env, sr=SR, hop_length=H, aggregate=None, start_bpm=geral, std_bpm=.18, ac_size=10); guia = median_filter(din, int(12 * fps) | 1, mode="nearest"); aperto = 120
    _, f = librosa.beat.beat_track(onset_envelope=env, sr=SR, hop_length=H, bpm=guia, tightness=aperto, trim=False); t = []
    if len(f) < 4: return np.array([]), 0., False, env
    for i in f:                                                                              # encosta no ataque de verdade, com precisão menor que um quadro
        a, c = max(1, i - 2), min(len(env) - 2, i + 2); j = a + int(np.argmax(env[a:c + 1])); p, q, r = env[j - 1], env[j], env[j + 1]; den = p - 2 * q + r; t.append((j + (0.5 * (p - r) / den if den < -1e-9 else 0.)) / fps)
    t = np.maximum.accumulate(np.array(t)); n = np.arange(len(t)); peso = env[np.clip((t * fps).round().astype(int), 0, len(env) - 1)]; ok = peso > np.percentile(peso, 25)
    # reta robusta: se o andamento é constante, a grade vira matemática e não treme
    P = np.polyfit(n[ok], t[ok], 1)
    for _ in range(6):
        e = np.abs(t - np.polyval(P, n)); k = ok & (e < max(.012, 2.5 * np.median(e[ok])))
        if k.sum() > 4: P = np.polyfit(n[k], t[k], 1)
    e = t - np.polyval(P, n); fixo = np.median(np.abs(e[ok])) < .012 and np.percentile(np.abs(uniform_filter1d(e, 8)), 95) < .03
    if fixo: t = np.polyval(P, n)
    else:
        for i in np.flatnonzero(~ok): t[i] = (t[i - 1] + t[i + 1]) / 2 if 0 < i < len(t) - 1 else t[i]
        t = np.convolve(np.pad(t, 1, mode="reflect", reflect_type="odd"), [.2, .6, .2], "valid")
    g = np.interp(t, np.arange(len(env)) / fps, env); meio = np.interp((t[1:] + t[:-1]) / 2, np.arange(len(env)) / fps, env); ibi = np.diff(t)
    dentro = np.array([env[max(0, int(q * fps) - 2):int(q * fps) + 3].max() for q in t if 0 <= q and int(q * fps) < len(env) - 1] or [0.]); firme = float(np.median(dentro) / (np.median(env) + env.mean() + 1e-9)); reg = 1 - min(1, np.median(np.abs(np.diff(ibi))) / np.median(ibi) * 5)
    return t, float(firme * max(0, reg)), bool(fixo), env

def forma(t, st, x, comp=None, t1=None):
    """3 ou 4 tempos por compasso, e qual deles é o primeiro"""
    cr = librosa.feature.chroma_cqt(y=est(st["resto"] + st["baixo"]).mean(1), sr=SR, hop_length=H * 2); fps = SR / H / 2; i = np.clip((t * fps).astype(int), 0, cr.shape[1] - 1); C = np.stack([cr[:, a:max(a + 1, b)].mean(1) for a, b in zip(i, np.append(i[1:], cr.shape[1]))]); C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    gr = est(st["baixo"] + filt(st["bateria"], 120)).mean(1); ag = filt(est(st["bateria"]).mean(1), 1500, "high"); n = len(t); z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    e = lambda y, d=.09: np.array([np.sqrt((y[max(0, int((q - .02) * SR)):max(1, int((q + d) * SR))] ** 2).mean() + 1e-12) if q * SR < len(y) - 100 else 0. for q in t])
    nov = np.array([0.] + [1 - C[max(0, k - 2):k].mean(0) @ C[k:k + 2].mean(0) for k in range(1, n)]); s = z(nov) * 1.1 + z(np.log(e(gr) + 1e-4)) * .9 - z(np.log(e(ag) + 1e-4)) * .35; notas = {}
    for m in ([comp] if comp else [4, 3, 2]):
        f = [s[k::m].mean() for k in range(m)]; k = int(np.argmax(f)); ac = np.corrcoef(s[:-m], s[m:])[0, 1] if n > 3 * m else 0; notas[m] = (f[k] + ac * 1.3, k)
    forma.meio_tempo = bool(not comp and n > 16 and notas[2][0] > notas[4][0] + .1 and notas[2][0] > notas[3][0])     # o ciclo é de 2 batidas: a batida achada é a metade do tempo
    m = comp or (3 if notas[3][0] > notas[4][0] + .25 and notas[3][0] > notas[2][0] and notas[3][0] > .6 else 4); k = notas[m][1]
    if t1 is not None: k = int(np.argmin(np.abs(t - t1))) % m
    return m, k, C

def tom(y, forcado=None):
    cr = librosa.feature.chroma_cqt(y=est(y).mean(1), sr=SR, hop_length=2048); p = np.median(cr, 1) + cr.mean(1); p = p / (p.max() + 1e-9); M = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); m = np.array([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    r = sorted(((np.corrcoef(np.roll(q, k), p)[0, 1], k, n) for q, n in ((M, "maior"), (m, "menor")) for k in range(12)), reverse=True); c, k, n = r[0]; a = float(librosa.estimate_tuning(y=est(y).mean(1)[:SR * 90], sr=SR))
    if forcado: f = forcado.strip(); n = "menor" if f.endswith("m") else "maior"; k = NOTAS.index(f.rstrip("m").replace("Db", "C#").replace("Eb", "D#").replace("Gb", "F#").replace("Ab", "G#").replace("Bb", "A#")); c = 1.
    return int(k), n, float(c), a, p
def croma_grave(baixo, t):
    """a nota do baixo em cada tempo (croma só abaixo de 300 Hz): é ela que diz a raiz do acorde"""
    y = filt(est(baixo), 300).mean(1); cr = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=H * 2, fmin=librosa.note_to_hz("C1"), n_octaves=4); fps = SR / H / 2; i = np.clip((t * fps).astype(int), 0, cr.shape[1] - 1)
    return np.stack([cr[:, a:max(a + 1, b)].mean(1) for a, b in zip(i, np.append(i[1:], cr.shape[1]))])
def acordes(C, m, k0, raiz, modo, nb, Cb=None, dur=None):
    """o acorde de cada compasso: a tríade que melhor explica as notas, com a nota do baixo pesando na raiz.
    Se as duas metades do compasso têm acordes e baixos diferentes (música que troca de acorde a cada 2 tempos), guarda o segundo em "meio"."""
    esc = [0, 2, 3, 5, 7, 8, 10] if modo == "menor" else [0, 2, 4, 5, 7, 9, 11]; dia = {(raiz + s) % 12 for s in esc}; out = []
    if Cb is None: Cb = np.ones_like(C)
    def melhor(a, b):
        v = C[a:b]; v = v.mean(0) if len(v) else np.ones(12); v = v / (v.sum() + 1e-9); w = Cb[a:b]; w = w.mean(0) if len(w) else np.ones(12); w = w / (w.sum() + 1e-9); best = []
        for r in range(12):
            for q, i in (("", (0, 4, 7)), ("m", (0, 3, 7))): nt = [(r + j) % 12 for j in i]; best.append((v[nt] @ [1.1, .9, .9] + .08 * sum(j in dia for j in nt) + .35 * w[r], r, q, float(v[nt].sum()), int(w.argmax())))
        return max(best)
    for b in range(nb):
        a = k0 + b * m; s, r, q, c, bb = melhor(a, a + m); d = dict(raiz=r, tipo=q or "M", certeza=round(c, 2))
        if m >= 4 and m % 2 == 0:
            h1, h2 = melhor(a, a + m // 2), melhor(a + m // 2, a + m); mg = (h1[0] + h2[0]) / 2 - s
            if (h1[1], h1[2]) != (h2[1], h2[2]) and h1[4] != h2[4] and mg > (.02 if dur is not None and dur[b] > 2.2 else .1):
                d = dict(raiz=h1[1], tipo=h1[2] or "M", certeza=round(h1[3], 2), meio=dict(raiz=h2[1], tipo=h2[2] or "M", certeza=round(h2[3], 2)))
        out.append(d)
    return out

def trechos(e, lim, pausa):
    on = e > lim; k = int(pausa * 100); L = []; i = 0
    while i < len(on):
        if on[i]:
            j = i; s = 0
            while j < len(on) and s < k: s = 0 if on[j] else s + 1; j += 1
            f = j - s
            if f - i > 8: L.append([max(0, i - 2) / 100, f / 100 + .04])
            i = j
        i += 1
    return L
def frases(v, pausa=.22):
    """onde tem voz: pedaços separados por silêncio (frase longa é quebrada na menor pausa), e as sílabas fortes dentro deles"""
    h = SR // 100; m = est(v).mean(1); e = 10 * np.log10(uniform_filter1d(m ** 2, 3 * h)[::h] + 1e-10); lim = max(-58, np.percentile(e, 97) - 30); L = trechos(e, lim, pausa); fim = []
    while L:
        a, b = L.pop(0)
        if b - a <= 2.6: fim.append([a, b]); continue
        i, j = int(a * 100), int(b * 100); q = e[i:j]; parte = None
        for p, d in ((.12, 18), (.07, 14), (.05, 10), (.04, 6)):
            r = trechos(q, np.percentile(q, 97) - d, p)
            if len(r) > 1: parte = [[i / 100 + x, i / 100 + y] for x, y in r]; break
        if parte: L = parte + L
        else:
            c = i + 80 + int(np.argmin(uniform_filter1d(q, 5)[80:-80])) if j - i > 200 else (i + j) // 2; L = [[a, c / 100], [c / 100, b]] + L
    L = fim
    o = librosa.onset.onset_strength(y=m, sr=SR, hop_length=256); s = librosa.onset.onset_detect(onset_envelope=o, sr=SR, hop_length=256, units="time", backtrack=True, delta=.09, wait=12) if len(m) > SR // 4 else []
    return [dict(de=round(a, 3), ate=round(min(b, len(m) / SR), 3), forca=round(float(lufs(v[int(a * SR):int(b * SR)])), 1), silabas=[round(float(q), 3) for q in s if a - .03 <= q < b - .05]) for a, b in L]
def pedacos(x):
    """um som qualquer fatiado nos ataques: cada fatia com nota, brilho e duração"""
    m = est(x).mean(1); o = librosa.onset.onset_strength(y=m, sr=SR, hop_length=256) if len(m) > 2048 else np.zeros(1); t = list(librosa.onset.onset_detect(onset_envelope=o, sr=SR, hop_length=256, units="time", backtrack=True, delta=.07, wait=10)) if o.max() > 0 else []
    e0 = np.flatnonzero(np.abs(m) > np.abs(m).max() * .02); ini = e0[0] / SR if len(e0) else 0; t = [ini] + [q for q in t if q > ini + .06]; t = t[:60] + [len(m) / SR]; L = []
    for a, b in zip(t, t[1:]):
        y = m[int(a * SR):int(b * SR)]; y = y[:np.flatnonzero(np.abs(y) > np.abs(y).max() * .01)[-1] + 1] if len(y) and np.abs(y).max() > 1e-4 else y
        if len(y) < SR * .02: continue
        S = np.abs(np.fft.rfft(y[:SR] * np.hanning(len(y[:SR])))); f = np.fft.rfftfreq(len(y[:SR]), 1 / SR); cen = float((S * f).sum() / (S.sum() + 1e-9)); nota = None; cert = 0.
        if len(y) > 4096: f0, vd, pr = librosa.pyin(np.pad(y, 2048), fmin=45, fmax=2000, sr=SR, frame_length=4096); g = vd & ~np.isnan(f0); cert = float(g.mean()); nota = round(float(librosa.hz_to_midi(np.median(f0[g]))), 2) if g.sum() > 3 else None
        L.append(dict(de=round(a, 3), ate=round(a + len(y) / SR, 3), nota=nota, certeza=round(cert, 2), brilho=round(cen), pico=round(float(np.abs(y).max()), 3)))
    return L

def mapa(f, x, st, A):
    from PIL import Image, ImageDraw
    W, hh = 1800, 130; c = dict(voz=(255, 190, 90), bateria=(230, 230, 235), baixo=(120, 160, 255), resto=(120, 220, 190), tudo=(200, 200, 205)); L = [("tudo", x)] + [(k, st[k]) for k in st if np.abs(st[k]).max() > .01]; im = Image.new("RGB", (W, hh * len(L) + 46), (14, 14, 16)); d = ImageDraw.Draw(im); D = len(x) / SR; X = lambda t: t / D * W
    for j, (k, y) in enumerate(L):
        a = np.abs(est(y)).max(1); n = len(a) // W + 1; p = np.pad(a, (0, n * W - len(a))).reshape(W, n).max(1); p = p / (p.max() + 1e-9); y0 = 46 + j * hh + hh // 2
        for i, v in enumerate(p): d.line((i, y0 - v * hh * .42, i, y0 + v * hh * .42), fill=c[k])
        d.text((6, 46 + j * hh + 4), k, fill=(160, 160, 165))
    for i, t in enumerate(A.get("compassos", [])[:-1]):
        if i % 4 == 0: d.line((X(t), 30, X(t), im.height), fill=(70, 70, 80)); d.text((X(t) + 3, 30), str(i), fill=(170, 170, 175))
    for r in A.get("frases", []) + A.get("pedacos", []): d.line((X(r["de"]), 24, X(r["ate"]), 24), fill=c["voz"], width=3)
    d.text((6, 4), "0 s  ate  %.1f s  (numeros = compasso)" % D, fill=(200, 200, 205)); im.save(f)

def main():
    p = argparse.ArgumentParser(); p.add_argument("arquivo"); p.add_argument("--saida", required=True); p.add_argument("--tipo", choices=["musica", "fala", "som"]); p.add_argument("--bpm", type=float); p.add_argument("--compasso", type=int, choices=[3, 4]); p.add_argument("--tempo1", type=float); p.add_argument("--tom"); p.add_argument("--de", type=float, default=0); p.add_argument("--ate", type=float); p.add_argument("--sem-separar", action="store_true"); a = p.parse_args()
    os.makedirs(a.saida, exist_ok=True); x = le(a.arquivo); x = x[int(a.de * SR):int(a.ate * SR) if a.ate else None]; D = len(x) / SR; cop = os.path.join(a.saida, "original.wav"); chave = [os.path.abspath(a.arquivo), os.path.getsize(a.arquivo), a.de, a.ate]; sk = os.path.join(a.saida, "fonte.json")
    if not os.path.exists(sk) or json.load(open(sk, encoding="utf-8")) != chave:
        import shutil; shutil.rmtree(os.path.join(a.saida, "faixas"), ignore_errors=True); json.dump(chave, open(sk, "w", encoding="utf-8"))
    pk = np.abs(x).max(); x = x * (.9 / pk) if pk > 0 else sys.exit("O arquivo está em silêncio."); sf.write(cop, x, SR, subtype="FLOAT"); avisos = []; rms = lambda y: float(np.sqrt((y ** 2).mean()) + 1e-9)
    if D < 1.5 or a.sem_separar or a.tipo == "som": st = {k: np.zeros_like(x) for k in ("voz", "bateria", "baixo")}; st["resto"] = x.copy(); como = "não separado"
    else: st, como = separa(x, a.saida)
    if como == "simples": avisos.append("Sem o separador (Demucs): a voz não saiu sozinha. Rode o instalador sem --leve para um remix com a voz original.")
    tot = rms(x); viz = {k: round(rms(v) / tot, 3) for k, v in st.items()}; t, pulso, fixo, env = batidas(x, st["bateria"], a.bpm) if D > 4 else (np.array([]), 0., False, None)
    instr = np.sqrt(viz["bateria"] ** 2 + viz["baixo"] ** 2 + viz["resto"] ** 2); tipo = a.tipo or ("som" if D < 4 and viz["voz"] < .8 else "fala" if viz["voz"] > .75 and instr < .5 else "musica" if pulso > 1.1 and len(t) > 12 else "som" if como != "simples" and viz["resto"] < .5 and viz["voz"] < .5 and pulso < .6 else "musica" if len(t) > 12 and pulso > .5 else "som")
    if tipo == "musica" and len(t) < 8: tipo = "som"; avisos.append("Não achei pulso suficiente para tratar como música.")
    k, modo, cert, af, perfil = tom(st["resto"] + st["baixo"] if tipo == "musica" else x, a.tom)
    A = dict(arquivo=os.path.abspath(a.arquivo), de=a.de, duracao=round(D, 3), video=video(a.arquivo), tipo=tipo, separado=como, presenca=viz, lufs=round(float(lufs(x)), 1), tom=dict(raiz=k, modo=modo, nome=NOTAS[k] + ("m" if modo == "menor" else ""), certeza=round(cert, 2), afinacao=round(af, 2)))
    if tipo == "musica":
        m, f0, C = forma(t, st, x, a.compasso, a.tempo1)
        if forma.meio_tempo and not a.bpm and 60 / np.median(np.diff(t)) < 105:                 # batida em meio tempo (trap, música lenta de bateria dobrada): dobra a grade
            t = np.sort(np.concatenate([t, (t[1:] + t[:-1]) / 2])); m, f0, C = forma(t, st, x, a.compasso, a.tempo1); avisos.append("A batida parecia a metade do tempo: usei o dobro (%.1f BPM). Se estiver errado, rode com --bpm." % (60 / np.median(np.diff(t))))
        nb = (len(t) - f0) // m; cp = [float(v) for v in t[f0::m][:nb + 1]]
        while len(cp) <= nb: cp.append(cp[-1] + (cp[-1] - cp[-2]))
        bt = [float(v) for v in t[f0:f0 + nb * m]]; bpm = 60 / float(np.median(np.diff(t))); loc = 60 * m / np.diff(cp); ac = acordes(C, m, f0, k, modo, nb, croma_grave(st["baixo"], t) if np.abs(st["baixo"]).max() > 1e-4 else None, np.diff(cp))
        en = {q: [round(float(20 * np.log10(rms(v[max(0, int(p * SR)):max(1, int(r * SR))]) if r > 0 else 1e-9)), 1) for p, r in zip(cp, cp[1:])] for q, v in {**st, "tudo": x}.items()}
        A.update(bpm=round(bpm, 2), andamento="constante" if fixo else "varia de %.0f a %.0f" % (np.percentile(loc, 4), np.percentile(loc, 96)), pulso=round(pulso, 2), tempos_por_compasso=m, batidas=[round(v, 4) for v in bt], compassos=[round(v, 4) for v in cp], acordes=ac, energia=en)
        if pulso < 1.6: avisos.append("O pulso é fraco: confira a batida ouvindo o teste_batida.wav. Se estiver errada, rode de novo com --bpm e --tempo1.")
        if cert < .6: avisos.append("O tom não é claro: se os acordes soarem errados, use --tom ou tire a camada de acordes.")
        cl = x * .55                                                                         # a música com um estalo em cada tempo: é assim que se confere a grade de ouvido
        from som import percussao, poe
        for i, q in enumerate(bt): poe(cl, percussao("estalo", 91 if i % m == 0 else 79), q, .8 if i % m == 0 else .45)
        grava(os.path.join(a.saida, "teste_batida.wav"), cl)
    if tipo != "som": A["frases"] = frases(st["voz"] if tipo == "musica" or viz["voz"] > .6 else x) if tipo == "fala" or viz["voz"] > .08 else []
    if tipo == "som": A["pedacos"] = pedacos(x)
    A["avisos"] = avisos; json.dump(A, open(os.path.join(a.saida, "analise.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try: mapa(os.path.join(a.saida, "mapa.png"), x, st, A)
    except ImportError: pass
    R = ["# O que tem neste som", "", "- **Tipo:** %s, %.1f s%s" % (dict(musica="música", fala="fala", som="som solto")[tipo], D, ", com vídeo" if A["video"] else ""), "- **Tom:** %s (certeza %.2f), afinação %+.0f centésimos" % (A["tom"]["nome"], cert, af * 100), "- **Presença:** " + ", ".join("%s %.0f%%" % (q, v * 100) for q, v in viz.items()) + " (%s)" % como]
    if tipo == "musica":
        R += ["- **Andamento:** %.1f BPM, %s, %d tempos por compasso, pulso %.2f" % (A["bpm"], A["andamento"], A["tempos_por_compasso"], pulso), "", "| compasso | segundo | acorde | tudo | voz | bateria | baixo | resto |", "|---|---|---|---|---|---|---|---|"]
        R += ["| %d | %.1f | %s | %s |" % (i, A["compassos"][i], NOTAS[c["raiz"]] + c["tipo"].replace("M", "") + ("/" + NOTAS[c["meio"]["raiz"]] + c["meio"]["tipo"].replace("M", "") if "meio" in c else ""), " | ".join("%.0f" % A["energia"][q][i] for q in ("tudo", "voz", "bateria", "baixo", "resto"))) for i, c in enumerate(A["acordes"])]
    if A.get("frases"): R += ["", "## Frases de voz"] + ["- %d: %.2f a %.2f s (%.1f LUFS, %d sílabas fortes)" % (i, q["de"], q["ate"], q["forca"], len(q["silabas"])) for i, q in enumerate(A["frases"])]
    if A.get("pedacos"): R += ["", "## Pedaços"] + ["- %d: %.2f a %.2f s, %s, brilho %d Hz" % (i, q["de"], q["ate"], "nota %.1f (%.0f%%)" % (q["nota"], q["certeza"] * 100) if q["nota"] else "sem nota", q["brilho"]) for i, q in enumerate(A["pedacos"])]
    R += ["", "## Atenção"] + ["- " + q for q in avisos] if avisos else []
    open(os.path.join(a.saida, "RESUMO.md"), "w", encoding="utf-8").write("\n".join(R) + "\n"); print("\n".join(R[:7] + (["..."] + ["! " + q for q in avisos] if avisos else [])))
if __name__ == "__main__": main()
# v1.0.0+1b14260de7
