#!/usr/bin/env python3
"""THE HIDDEN ECONOMY — piloto: música original + efectos de sonido sintetizados.

Todo se genera por síntesis (numpy), así que es obra propia: sin licencias de
terceros ni riesgo de Content ID.

    python3 audio_piloto.py --timing timing.json --out-music music.wav --out-sfx sfx.wav
"""
import argparse
import json
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(1215)


def secs(t):
    return int(round(t * SR))


def write(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def band(x, lo, hi):
    """Filtro paso banda por FFT (lo/hi en Hz)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def noise(n):
    return RNG.standard_normal(n)


def adsr(n, a, r):
    e = np.ones(n)
    na, nr = min(n, secs(a)), min(n, secs(r))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def place(buf, x, t, gain=1.0, pan=0.0):
    i = secs(t)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i : i + len(x), 0] += x * gain * l * 1.414
    buf[i : i + len(x), 1] += x * gain * r * 1.414


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------- instrumentos
def pad(freq, dur, bright=1800, detune=0.004):
    n = secs(dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for d in (-detune, 0, detune):
        ph = (t * freq * (1 + d) + RNG.random()) % 1
        x += 2 * ph - 1
    x = band(x / 3, 40, bright)
    return x * adsr(n, min(2.5, dur / 3), min(3, dur / 3))


def drum(depth=55, dur=1.6):
    n = secs(dur)
    t = np.arange(n) / SR
    f = depth * (1 + 1.5 * np.exp(-t * 18))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    skin = band(noise(n), 80, 900) * np.exp(-t * 25) * 0.5
    return (body + skin) * 0.9


def pluck(freq, dur=2.2, damp=0.996):
    """Karplus-Strong: cuerda pulsada (laúd/arpa)."""
    n = secs(dur)
    p = max(2, int(SR / freq))
    buf = band(noise(p * 4), 0, 6000)[:p]
    out = np.zeros(n)
    for i in range(n):
        v = buf[i % p]
        out[i] = v
        buf[i % p] = damp * 0.5 * (v + buf[(i + 1) % p])
    return out * adsr(n, 0.002, 0.3) * 0.6


def bell(freq, dur=3.0):
    n = secs(dur)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * d)
            for r, a, d in ((1, 1, 1.2), (2.76, 0.5, 2.5), (5.4, 0.25, 4), (8.93, 0.12, 6)))
    return x * adsr(n, 0.003, 0.5) * 0.4


def strings_trem(freq, dur, rate=11):
    n = secs(dur)
    t = np.arange(n) / SR
    x = pad(freq, dur, bright=2600, detune=0.006)
    return x * (0.6 + 0.4 * np.abs(np.sin(np.pi * rate * t)))


# ---------------------------------------------------------------- efectos
def wind(dur):
    n = secs(dur)
    t = np.arange(n) / SR
    x = band(noise(n), 250, 1100)
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + 1) * np.sin(2 * np.pi * 0.047 * t)
    return x * lfo * adsr(n, 2, 3)


def quill(dur, strokes_per_s=5):
    n = secs(dur)
    x = np.zeros(n)
    t = 0.0
    while t < dur - 0.25:
        L = RNG.uniform(0.07, 0.22)
        s = band(noise(secs(L)), 2500, 9000)
        e = np.sin(np.linspace(0, np.pi, len(s))) ** 1.5
        i = secs(t)
        x[i : i + len(s)] += (s * e * RNG.uniform(0.5, 1))[: n - i]
        t += L + RNG.uniform(0.03, 1 / strokes_per_s)
    return x


def crackle(dur, density=30):
    n = secs(dur)
    x = band(noise(n), 300, 3000) * 0.15
    k = int(density * dur)
    for _ in range(k):
        i = RNG.integers(0, n - 2000)
        L = RNG.integers(200, 1500)
        x[i : i + L] += noise(L) * np.exp(-np.arange(L) / (L / 5)) * RNG.uniform(0.3, 1)
    return band(x, 200, 7000) * adsr(n, 1.0, 0.8)


def pick_hit():
    n = secs(0.5)
    t = np.arange(n) / SR
    return band(noise(n), 600, 4000) * np.exp(-t * 40) + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 20) * 0.6


def rumble(dur):
    n = secs(dur)
    return band(noise(n), 20, 110) * np.linspace(0, 1, n) ** 2 * 3


def collapse(dur=4.0):
    n = secs(dur)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 0.8) + 25) / SR) * np.exp(-t * 1.2) * 1.4
    crash = band(noise(n), 60, 5000) * np.exp(-t * 1.6)
    debris = np.zeros(n)
    for _ in range(140):
        i = int(RNG.beta(1.2, 3) * (n - 3000))
        L = RNG.integers(300, 2500)
        debris[i : i + L] += band(noise(L), 800, 6000)[:L] * np.exp(-np.arange(L) / (L / 4)) * RNG.uniform(0.1, 0.6)
    return boom + crash * 0.9 + debris


def coin():
    x = np.zeros(secs(2.5))
    for k, (dt, g) in enumerate(((0, 1), (0.16, 0.55), (0.27, 0.35), (0.34, 0.2))):
        b = bell(2400 * (1 + 0.01 * k), 1.6) * g
        i = secs(dt)
        x[i : i + len(b)] += b[: len(x) - i]
    return x * 1.3


def whoosh(dur=1.0):
    n = secs(dur)
    t = np.linspace(0, 1, n)
    x = noise(n)
    # barrido: mezcla de bandas grave->aguda
    lo, hi = band(x, 200, 900), band(x, 1500, 6000)
    return (lo * (1 - t) + hi * t) * np.sin(np.pi * t) ** 2


def page_turn():
    n = secs(0.7)
    t = np.arange(n) / SR
    return band(noise(n), 1200, 8000) * np.sin(np.pi * t / 0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))


# ---------------------------------------------------------------- composición
def build(timing, total):
    T = {d["text"].split()[0] + str(i): d for i, d in enumerate(timing)}
    L = [d["start"] for d in timing]
    E = [d["end"] for d in timing]
    music = np.zeros((secs(total), 2))
    sfx = np.zeros((secs(total), 2))

    impact = E[10] + 0.2          # derrumbe justo tras "...bring a corner of the tower down."
    ident = E[15] + 0.7           # ident tras la gran pregunta
    ledger = L[16] - 0.4

    # --- Cue 1 "Siege": drone en Re menor que crece hasta el derrumbe
    D2, A2, F3, D3 = midi(38), midi(45), midi(53), midi(50)
    place(music, pad(D2, impact + 0.3, bright=600), 0.0, 0.42)
    place(music, pad(A2, impact - 6, bright=900), 6.0, 0.22, -0.3)
    place(music, pad(F3, impact - 14.5, bright=1200), 14.5, 0.12, 0.3)
    place(music, strings_trem(D3, impact - L[9]), L[9], 0.16, -0.2)
    place(music, strings_trem(midi(57), impact - L[10]), L[10], 0.10, 0.25)
    # tambor: latido que se acelera
    t = L[2]
    gap = 2.6
    while t < impact - 0.3:
        place(music, drum(), t, 0.35 + 0.45 * (t / impact) ** 2)
        t += gap
        gap = max(0.55, gap * 0.93)
    # silencio y golpe en el derrumbe
    place(music, drum(38, 3.5), impact, 1.0)

    # --- Cue 2 "Question": pad grave y campanas suaves
    q0 = L[12] - 0.5
    place(music, pad(midi(38), ident - q0 + 0.5, bright=700), q0, 0.22)
    for k, (n_, dt) in enumerate(((62, 0.0), (65, 3.8), (69, 7.4), (67, 10.6))):
        place(music, bell(midi(n_), 3.5), q0 + 0.6 + dt, 0.10, (-1) ** k * 0.3)

    # --- Cue 3 "Ident": acorde de marca (Re mayor) + campana
    for n_ in (50, 57, 62, 66):
        place(music, pad(midi(n_), 4.5, bright=2200), ident, 0.10)
    place(music, bell(midi(74), 4.0), ident + 0.05, 0.22)

    # --- Cue 4 "Ledger": arpegio pulsado, curioso, resuelve al final
    seq = [62, 65, 69, 72, 69, 65, 64, 67, 71, 74, 71, 67, 62, 65, 69, 74]
    step = 0.34
    for i, n_ in enumerate(seq):
        place(music, pluck(midi(n_)), ledger + i * step, 0.30, (-1) ** i * 0.25)
    place(music, pad(midi(50), total - ledger, bright=1500), ledger, 0.16)
    end_t = ledger + len(seq) * step
    for n_ in (50, 57, 62, 66, 69):
        place(music, pluck(midi(n_), 3.5, 0.998), end_t + 0.2, 0.28)

    # --- SFX
    place(sfx, wind(L[4] + 1), 0.0, 0.22)
    place(sfx, quill(E[6] - L[4] + 0.3), L[4] - 0.1, 0.20, 0.2)          # escritura de la orden
    place(sfx, whoosh(0.9), L[8] - 0.35, 0.45)                             # "To burn."
    place(sfx, crackle(1.6, 12), L[8] - 0.1, 0.35)
    for k in range(6):                                                     # picos en el túnel
        place(sfx, pick_hit(), L[9] + 0.3 + k * 0.75, 0.30, RNG.uniform(-0.4, 0.4))
    place(sfx, crackle(impact - L[10] + 0.4, 40), L[10], 0.40)             # puntales ardiendo
    place(sfx, rumble(impact - (L[10] + 1.5)), L[10] + 1.5, 0.6)
    place(sfx, collapse(4.5), impact, 0.9)
    place(sfx, wind(E[11] - impact + 5), impact + 1.0, 0.12)
    place(sfx, quill(E[15] - L[15] + 0.6), L[15] - 0.1, 0.18, -0.2)       # escribe la pregunta
    place(sfx, coin(), ident, 0.45)
    place(sfx, whoosh(1.2), ident + 0.55, 0.30)
    place(sfx, page_turn(), ledger, 0.40)
    place(sfx, quill(2.6), L[17] + 0.2, 0.18)
    return music, sfx


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", required=True)
    ap.add_argument("--total", type=float, required=True)
    ap.add_argument("--out-music", required=True)
    ap.add_argument("--out-sfx", required=True)
    a = ap.parse_args()
    m, s = build(json.load(open(a.timing)), a.total)
    write(a.out_music, m / max(1e-9, np.abs(m).max()) * 0.8)
    write(a.out_sfx, s / max(1e-9, np.abs(s).max()) * 0.8)
    print("ok")
