#!/usr/bin/env python3
"""Gera um kit de efeitos sonoros sintetizados (sem licença de terceiros) em ../sons/.

Uso: python sfx.py [--pasta saida]

whoosh_curto, whoosh_longo, swish, pop, pop_grave, clique, tick, impacto, boom, riser, flash, glitch, ding, digitar
Os efeitos com "ataque no fim" (whoosh, riser) têm o pico perto do final: no plano, use t = momento do corte − duração do pico
(o README gerado diz quanto antecipar cada um).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
RNG = np.random.default_rng(42)


def env_adsr(n, a, d, s, r, sl=0.6):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    s = max(0, n - a - d - r)
    e = np.concatenate([np.linspace(0, 1, a, endpoint=False) ** 2, np.linspace(1, sl, d, endpoint=False),
                        np.full(s, sl), np.linspace(sl, 0, r) ** 2])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def ruido(n, cor="branco"):
    x = RNG.normal(0, 1, n)
    if cor == "rosa":
        b, a = [0.049922035, -0.095993537, 0.050612699, -0.004408786], [1, -2.494956002, 2.017265875, -0.522189400]
        x = signal.lfilter(b, a, x)
    return x / (np.abs(x).max() + 1e-9)


def filtro_varre(x, f0, f1, q=1.2, tipo="bandpass"):
    """Filtro que varre de f0 a f1 Hz (em blocos)."""
    n = len(x)
    out = np.zeros(n)
    bloco = 512
    fs = np.geomspace(f0, f1, n // bloco + 1)
    zi = None
    for k, i in enumerate(range(0, n, bloco)):
        fc = fs[k]
        bw = fc / q
        if tipo == "bandpass":
            b, a = signal.butter(2, [max(20, fc - bw / 2), min(SR / 2 - 100, fc + bw / 2)], "bandpass", fs=SR)
        else:
            b, a = signal.butter(2, min(SR / 2 - 100, fc), tipo, fs=SR)
        if zi is None or len(zi) != max(len(a), len(b)) - 1:
            zi = signal.lfilter_zi(b, a) * 0
        out[i:i + bloco], zi = signal.lfilter(b, a, x[i:i + bloco], zi=zi)
    return out


def estereo(x, largura=0.3):
    d = int(0.012 * SR * largura)
    l = x
    r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    return np.stack([l, r], 1)


def norm(x, pico_db=-3):
    return x / (np.abs(x).max() + 1e-9) * 10 ** (pico_db / 20)


def whoosh(dur=0.55, f0=300, f1=4500, pico=0.75):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    e = np.where(t < pico, (t / pico) ** 2.5, ((1 - t) / (1 - pico)) ** 1.5)
    x = filtro_varre(ruido(n, "rosa"), f0, f1, 1.5) * e
    return estereo(norm(x), 0.8), pico * dur


def swish(dur=0.28):
    return whoosh(dur, 900, 7000, 0.6)


def pop(f=520, dur=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f * (1 + 1.6 * np.exp(-t * 60))
    x = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 38)
    x += 0.15 * ruido(n) * np.exp(-t * 300)
    return estereo(norm(x), 0.1), 0.0


def clique(dur=0.04, f=3200):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * 0.5 + ruido(n) * 0.5) * np.exp(-t * 180)
    return estereo(norm(x, -6), 0.05), 0.0


def impacto(dur=0.9, f=55):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f * (1 + 2.5 * np.exp(-t * 25))
    corpo = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 5)
    ataque = signal.lfilter(*signal.butter(2, 2500, "low", fs=SR), ruido(n)) * np.exp(-t * 60)
    x = np.tanh(2.2 * (corpo + 0.6 * ataque))
    return estereo(norm(x, -2), 0.2), 0.0


def riser(dur=1.6):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = filtro_varre(ruido(n, "rosa"), 200, 9000, 2.5) * t ** 2.2
    tom = np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 900, n)) / SR) * t ** 3 * 0.35
    x = x + tom
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return estereo(norm(x), 0.6), dur


def flash(dur=0.7):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = signal.lfilter(*signal.butter(2, 3000, "high", fs=SR), ruido(n)) * np.exp(-t * 9)
    x += 0.4 * np.sin(2 * np.pi * 3600 * t) * np.exp(-t * 14)
    return estereo(norm(x, -4), 0.7), 0.0


def glitch(dur=0.3):
    n = int(dur * SR)
    x = np.zeros(n)
    i = 0
    while i < n:
        k = int(RNG.integers(300, 2400))
        f = RNG.choice([180, 360, 720, 1400, 2800])
        t = np.arange(min(k, n - i)) / SR
        x[i:i + k] = np.sign(np.sin(2 * np.pi * f * t)) * RNG.uniform(0.3, 1) if RNG.random() > 0.3 else ruido(len(t))
        i += k
    x *= env_adsr(n, 0.005, 0.05, 0, 0.05, 0.8)
    return estereo(norm(x, -8), 0.4), 0.0


def ding(f=1320, dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (3 + 2 * m)) for m, a in ((1, 1), (2.76, 0.35), (5.4, 0.12)))
    return estereo(norm(x, -6), 0.3), 0.0


def digitar(dur=0.9, toques=9):
    n = int(dur * SR)
    x = np.zeros(n)
    for k in range(toques):
        i = int((k + RNG.uniform(-0.2, 0.2)) * n / toques)
        c, _ = clique(0.03, RNG.uniform(2200, 4200))
        c = c[:, 0] * RNG.uniform(0.5, 1)
        x[i:i + len(c)] += c[:n - i]
    return estereo(norm(x, -8), 0.2), 0.0


KIT = {
    "whoosh_curto": (lambda: whoosh(0.4, 500, 6000, 0.72), "transição rápida / whip"),
    "whoosh_longo": (lambda: whoosh(0.9, 200, 3500, 0.78), "transição lenta, troca de cena"),
    "swish": (swish, "texto ou elemento deslizando"),
    "pop": (pop, "legenda/título/ícone aparecendo"),
    "pop_grave": (lambda: pop(260, 0.16), "elemento maior aparecendo"),
    "clique": (clique, "clique de mouse/UI, foto aparecendo"),
    "tick": (lambda: clique(0.02, 5200), "contador, item de lista"),
    "impacto": (impacto, "corte forte, revelação, número grande"),
    "boom": (lambda: impacto(1.6, 38), "abertura / título principal"),
    "riser": (riser, "subida antes de uma virada (termina no corte)"),
    "flash": (flash, "clarão branco"),
    "glitch": (glitch, "transição glitch"),
    "ding": (ding, "acerto, check, notificação"),
    "digitar": (digitar, "texto sendo digitado"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", default=str(Path(__file__).resolve().parent.parent / "sons"))
    a = ap.parse_args()
    pasta = Path(a.pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    info = {}
    for nome, (fn, uso) in KIT.items():
        x, pico = fn()
        sf.write(pasta / f"{nome}.wav", x.astype(np.float32), SR, subtype="PCM_24")
        info[nome] = {"uso": uso, "pico_s": round(pico, 3), "duracao_s": round(len(x) / SR, 3)}
    (pasta / "sons.json").write_text(encoding="utf-8", data=json.dumps(info, ensure_ascii=False, indent=1))
    print(f"✔ {len(info)} efeitos em {pasta}")


if __name__ == "__main__":
    main()
