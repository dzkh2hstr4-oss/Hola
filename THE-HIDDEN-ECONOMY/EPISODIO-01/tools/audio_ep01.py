"""Banda sonora completa del episodio 01 (≈20 min), 100 % sintetizada: sin licencias de terceros.

Genera tres stems a 48 kHz a partir de shots.json y timeline.json:
  music.wav  – partitura original por capítulos (pads, cuerdas, laúd, campanas, tambores) con silencios dramáticos
  fx.wav     – ambientes por escena + efectos sincronizados con la animación
  mix.wav    – voz + música (ducking) + fx, antes de la normalización de sonoridad

Uso: python3 audio_ep01.py <repo> <voice.wav> <outdir>
La normalización final (-14 LUFS, -1.5 dBTP) y el muxeado se hacen con ffmpeg (ver PRODUCCION.md).
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "PILOTO"))
import audio_piloto as A  # noqa: E402  (funciones de síntesis compartidas con el piloto)

SR = A.SR
RNG = np.random.default_rng(1173)
A.RNG = RNG
secs, band, noise, adsr, midi = A.secs, A.band, A.noise, A.adsr, A.midi

repo, voice_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
shots = json.load(open(os.path.join(repo, "src/HiddenEconomy/doc/shots.json")))["shots"]
tl = json.load(open(os.path.join(repo, "src/HiddenEconomy/doc/timeline.json")))
SEN = tl["sentences"]
TOTAL = tl["total"]
N = secs(TOTAL) + SR


def place(buf, x, t, gain=1.0, pan=0.0):
    i = secs(max(0.0, t))
    if i >= len(buf) or len(x) == 0:
        return
    x = (x[: len(buf) - i] * gain).astype(np.float32)
    l, r = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
    buf[i : i + len(x), 0] += x * l
    buf[i : i + len(x), 1] += x * r


def fades(x, a, r):
    return x * adsr(len(x), a, r)


# ============================================================== MÚSICA
_pl = {}


def pluck(f, dur=2.0):
    k = (round(f, 2), dur)
    if k not in _pl:
        _pl[k] = A.pluck(f, dur)
    return _pl[k]


def triad(root, minor):
    return [root, root + (3 if minor else 4), root + 7]


# Progresiones (grado en semitonos sobre la tónica, menor?)
PROG = {
    "dark": [(0, 1), (8, 0), (5, 1), (7, 0)],      # i VI iv V
    "epic": [(0, 1), (8, 0), (3, 0), (10, 0)],     # i VI III VII
    "warm": [(0, 0), (7, 0), (9, 1), (5, 0)],      # I V vi IV
    "curious": [(0, 1), (10, 0), (8, 0), (10, 0)],  # i VII VI VII
    "still": [(0, 1), (5, 1), (0, 1), (8, 0)],
}

# Secciones: (inicio, fin, tonalidad(MIDI de la tónica), progresión, s/acorde, capas, nivel)
# capas: pad, bass, pluck (notas/s), trem, drum ('pulse','march','sparse',None), bell
SECTIONS = [
    (0.0, 61.9, 50, "dark", 6.0, dict(pad=0.8, bass=1, trem=0.5, drum="pulse", bpm=66), 1.0),
    (61.9, 67.2, 50, "epic", 5.3, dict(pad=1, bass=1, trem=0.8, bell=1), 1.15),
    (67.2, 99.2, 53, "curious", 8.0, dict(pad=0.7, bass=0.6, pluck=2.0), 0.9),
    (99.2, 196.5, 50, "curious", 8.0, dict(pad=0.6, bass=0.5, pluck=1.5), 0.8),
    (196.5, 350.0, 48, "epic", 8.0, dict(pad=0.8, bass=0.8, pluck=1.0, drum="sparse", bpm=60, trem=0.25), 0.9),
    (350.0, 460.5, 53, "still", 9.0, dict(pad=0.6, bass=0.5, pluck=1.2, bell=0.3), 0.8),
    (460.5, 571.8, 50, "epic", 7.0, dict(pad=0.9, bass=1, trem=0.5, drum="march", bpm=72), 0.95),
    (571.8, 688.1, 55, "warm", 6.0, dict(pad=0.6, bass=0.7, pluck=3.0, drum="sparse", bpm=88), 0.85),
    (688.1, 852.5, 50, "curious", 8.0, dict(pad=0.7, bass=0.6, pluck=1.2), 0.85),
    (852.5, 867.6, 50, "still", 7.5, dict(pad=0.5, bass=0.4, bell=0.6), 0.7),
    (867.6, 992.1, 53, "warm", 7.0, dict(pad=0.6, bass=0.6, pluck=2.2), 0.85),
    (992.1, 1104.0, 48, "dark", 6.0, dict(pad=0.9, bass=1, trem=0.7, drum="pulse", bpm=70), 1.0),
    (1104.0, 1177.0, 50, "still", 8.0, dict(pad=0.7, bass=0.6, pluck=0.8, bell=0.4), 0.85),
    (1177.0, TOTAL, 50, "epic", 5.5, dict(pad=1, bass=1, trem=0.6, bell=1, pluck=1.5), 1.05),
]


def render_section(buf, t0, t1, tonic, prog, cd, L, lvl):
    dur = t1 - t0
    sec = np.zeros((secs(dur) + secs(4), 2), np.float32)
    nch = int(np.ceil(dur / cd))
    P = PROG[prog]
    for c in range(nch):
        deg, mi = P[c % len(P)]
        ct = c * cd
        notes = triad(tonic + deg, mi)
        d = cd + 2.0
        if L.get("pad"):
            for j, n in enumerate(notes):
                x = A.pad(midi(n), d, bright=1400 + 300 * j)
                place(sec, x, ct, 0.10 * L["pad"], pan=(j - 1) * 0.5)
            x = A.pad(midi(notes[0] + 12), d, bright=2200)
            place(sec, x, ct, 0.04 * L["pad"], pan=0.2)
        if L.get("bass"):
            n = secs(d)
            tt = np.arange(n) / SR
            f = midi(tonic + deg - 12 if tonic + deg - 12 >= 36 else tonic + deg)
            x = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * adsr(n, 1.2, 1.8)
            place(sec, x, ct, 0.16 * L["bass"])
        if L.get("trem"):
            x = A.strings_trem(midi(notes[1] + 12), d)
            place(sec, x, ct, 0.06 * L["trem"], pan=-0.3)
            x = A.strings_trem(midi(notes[2] + 12), d)
            place(sec, x, ct, 0.05 * L["trem"], pan=0.3)
        if L.get("pluck"):
            rate = L["pluck"]
            arp = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 24, notes[2] + 12]
            k = 0
            tt = 0.0
            while tt < cd:
                n = arp[k % len(arp)]
                place(sec, pluck(midi(n)), ct + tt, 0.16 * RNG.uniform(0.7, 1), pan=RNG.uniform(-0.5, 0.5))
                k += 1
                tt += 1.0 / rate * RNG.choice([1, 1, 1, 2]) if rate < 2 else 1.0 / rate
        if L.get("bell") and c % 2 == 0:
            place(sec, A.bell(midi(notes[0] + 24), 4.0), ct + 0.05, 0.07 * L["bell"], pan=0.25)
    dm = L.get("drum")
    if dm:
        beat = 60.0 / L["bpm"]
        tt, k = 0.0, 0
        while tt < dur:
            if dm == "pulse":
                place(sec, A.drum(48, 1.4), tt, 0.32 if k % 4 == 0 else 0.16)
            elif dm == "march":
                if k % 4 in (0, 2):
                    place(sec, A.drum(52, 1.2), tt, 0.30 if k % 4 == 0 else 0.18)
                if k % 2 == 1:
                    place(sec, A.drum(110, 0.4), tt, 0.08)
            elif dm == "sparse" and k % 8 == 0:
                place(sec, A.drum(45, 2.0), tt, 0.28)
            tt += beat
            k += 1
    # fundido de sección (las secciones se solapan 2 s)
    n = len(sec)
    env = np.ones(n, np.float32)
    a = secs(1.5)
    env[:a] = np.linspace(0, 1, a)
    end = secs(dur)
    rel = secs(2.5)
    env[end : end + rel] = np.linspace(1, 0, rel)[: n - end]
    env[end + rel :] = 0
    sec *= (env * lvl)[:, None]
    place2(buf, sec, t0)


def place2(buf, x, t):
    i = secs(t)
    m = min(len(x), len(buf) - i)
    buf[i : i + m] += x[:m]


def build_music():
    buf = np.zeros((N, 2), np.float32)
    for s in SECTIONS:
        print("  música", s[0], s[3], flush=True)
        render_section(buf, *s)
    # Silencios estratégicos: la música calla y vuelve con un golpe
    env = np.ones(N, np.float32)

    def hole(a, b, back=1.2):
        ia, ib = secs(a), secs(b)
        f = secs(0.35)
        env[ia - f : ia] = np.minimum(env[ia - f : ia], np.linspace(1, 0, f))
        env[ia:ib] = 0
        r = secs(back)
        env[ib : ib + r] = np.minimum(env[ib : ib + r], np.linspace(0, 1, r))

    S = lambda i: SEN[i]
    hole(S(8)["start"] - 0.4, S(8)["end"] + 1.0)        # "To burn."
    hole(S(11)["start"] - 0.6, S(11)["end"] + 0.5)      # "It works."
    hole(S(216)["start"] - 0.5, S(216)["end"] + 1.2)    # "The tower's corner fell."
    hole(S(228)["start"] - 1.2, S(229)["end"] + 0.4, 2.5)  # "No. Not from the castle."
    buf *= env[:, None]
    # acentos al volver
    place(buf, A.drum(42, 2.5), S(9)["start"] - 0.1, 0.45)
    place(buf, A.bell(midi(62), 4), S(11)["end"] + 0.5, 0.12)
    place(buf, A.drum(40, 3), S(217)["start"] - 0.2, 0.4)
    # fade final
    e = secs(TOTAL)
    f = secs(6)
    buf[e - f : e] *= np.linspace(1, 0, f)[:, None]
    buf[e:] = 0
    return buf


# ============================================================== AMBIENTES Y EFECTOS
def crowd(dur, voices=10):
    n = secs(dur)
    x = np.zeros(n)
    for _ in range(voices):
        v = band(noise(n), RNG.uniform(250, 500), RNG.uniform(1500, 2800))
        # sílabas: envolvente aleatoria suave 3–6 Hz
        k = max(4, int(dur * RNG.uniform(3, 6)))
        e = np.interp(np.arange(n), np.linspace(0, n, k), RNG.random(k) ** 2)
        x += v * e
    return x / voices * 1.6


def water(dur):
    n = secs(dur)
    x = band(noise(n), 300, 5000)
    k = int(dur * 18)
    e = np.interp(np.arange(n), np.linspace(0, n, k), 0.4 + RNG.random(k))
    return x * e * 0.5 + band(noise(n), 60, 400) * 0.4


def rain(dur):
    n = secs(dur)
    x = band(noise(n), 1500, 9000) * 0.35
    for _ in range(int(dur * 40)):
        i = RNG.integers(0, n - 600)
        x[i : i + 400] += band(noise(400), 2000, 8000)[:400] * np.exp(-np.arange(400) / 60) * RNG.uniform(0.2, 0.8)
    return x


def room(dur):
    return band(noise(secs(dur)), 50, 350) * 0.5


def anvil():
    n = secs(1.2)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1350, 1, 7), (2870, 0.6, 9), (4120, 0.35, 12), (620, 0.4, 10)))
    return x * 0.5 + band(noise(n), 1500, 7000) * np.exp(-t * 60) * 0.6


def thud(f=70, d=0.6):
    n = secs(d)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + band(noise(n), 100, 1200) * np.exp(-t * 30) * 0.5


def chisel():
    n = secs(0.25)
    t = np.arange(n) / SR
    return band(noise(n), 2000, 8000) * np.exp(-t * 50) + np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 40) * 0.3


def knock():
    n = secs(0.3)
    t = np.arange(n) / SR
    return band(noise(n), 500, 2500) * np.exp(-t * 45) + np.sin(2 * np.pi * 320 * t) * np.exp(-t * 30) * 0.5


def clop():
    n = secs(0.18)
    t = np.arange(n) / SR
    return band(noise(n), 300, 2200) * np.exp(-t * 55) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * 0.4


def step():
    n = secs(0.2)
    t = np.arange(n) / SR
    return band(noise(n), 150, 1500) * np.exp(-t * 35) * 0.6


def creak(d=0.7):
    n = secs(d)
    t = np.arange(n) / SR
    f = 520 + 180 * np.sin(np.pi * t / d)
    ph = np.cumsum(f) / SR
    saw = ((ph * 1) % 1) * 2 - 1
    return band(saw * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 31 * t))), 300, 3000) * np.sin(np.pi * t / d) * 0.4


def grunt():
    d = RNG.uniform(0.2, 0.45)
    n = secs(d)
    t = np.arange(n) / SR
    f0 = RNG.uniform(70, 110)
    ph = np.cumsum(f0 * (1 + 0.2 * np.sin(np.pi * t / d))) / SR
    pulse = (np.sin(2 * np.pi * ph) > 0.85).astype(float)
    return band(pulse + 0.3 * noise(n), 200, 1400) * np.sin(np.pi * t / d) ** 0.7


def throw_sfx():
    n = secs(1.6)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6)
    wh = np.zeros(n)
    w = A.whoosh(1.0)
    wh[secs(0.15) : secs(0.15) + len(w)] = w
    return thump * 0.9 + wh * 0.6


def tick():
    n = secs(0.06)
    t = np.arange(n) / SR
    return band(noise(n), 1500, 6000) * np.exp(-t * 120)


def sfx_hit():  # acento de capítulo
    x = A.drum(40, 3.0)
    w = A.whoosh(1.2)
    y = np.zeros(max(len(x), len(w) + secs(0.0)))
    y[: len(w)] += w * 0.8
    y[: len(x)] += x
    return y


def periodic(fx, f, t0, t1, period, gain, jitter=0.15, pan=0.0, start=0.2):
    t = t0 + start
    while t < t1 - 0.2:
        place(fx, f(), t, gain * RNG.uniform(0.75, 1.0), pan + RNG.uniform(-0.15, 0.15))
        t += period * RNG.uniform(1 - jitter, 1 + jitter)


def bed(fx, gen, t0, t1, gain, x=0.4):
    d = t1 - t0 + 0.8
    if d <= 0.3:
        return
    y = gen(d)
    place(fx, fades(y, max(0.3, x), 0.6), t0, gain)


def build_fx():
    fx = np.zeros((N, 2), np.float32)
    S = shots
    for i, sh in enumerate(S):
        k, p = sh["k"], sh["p"]
        t0 = sh["s"]
        t1 = S[i + 1]["s"] + S[i + 1].get("x", 0) if i + 1 < len(S) else TOTAL
        d = t1 - t0
        x = sh.get("x", 0.4) or 0.15
        tod = p.get("tod", "day")
        # ----- ambientes de fondo
        if k == "land" or k == "title" and p.get("land"):
            bed(fx, A.wind, t0, t1, 0.10 if tod in ("night", "grey", "dusk") else 0.06, x)
            if p.get("rain"):
                bed(fx, rain, t0, t1, 0.16, x)
            if p.get("fire") or tod == "fire":
                bed(fx, lambda dd: A.crackle(dd, 40), t0, t1, 0.25, x)
            if p.get("campfire"):
                bed(fx, lambda dd: A.crackle(dd, 15), t0, t1, 0.12, x)
            if p.get("siege"):
                per, ph = p.get("trePeriod", 5), p.get("trePh", 0)
                tt = (0.3 * per - ph) % per
                while tt < d - 0.2:
                    place(fx, throw_sfx(), t0 + tt, 0.22, -0.4)
                    place(fx, thud(55, 1.0), t0 + tt + 1.3, 0.18, 0.2)
                    tt += per
                bed(fx, lambda dd: crowd(dd, 6), t0, t1, 0.05, x)
            if p.get("collapse") is not None:
                c = p["collapse"]
                place(fx, A.rumble(1.2), t0 + c - 1.2, 0.25)
                place(fx, A.collapse(4.5), t0 + c, 0.55)
            if tod == "day" and not p.get("rain"):
                # pájaros lejanos: pequeños chirridos
                tt = 0.5
                while tt < d - 0.5:
                    nn = secs(0.08)
                    tt_ = np.arange(nn) / SR
                    ch = np.sin(2 * np.pi * (3200 + 1800 * tt_ / 0.08) * tt_) * np.sin(np.pi * tt_ / 0.08)
                    place(fx, ch, t0 + tt, 0.02, RNG.uniform(-0.8, 0.8))
                    tt += RNG.uniform(0.7, 2.5)
        elif k == "mine":
            ph = p.get("phase")
            bed(fx, room, t0, t1, 0.35, x)
            if ph in ("dig", "props"):
                periodic(fx, A.pick_hit, t0, t1, 0.7, 0.20, pan=-0.2)
            if ph == "props":
                periodic(fx, knock, t0, t1, 1.1, 0.18, pan=0.3, start=0.5)
            if ph == "fat":
                for g in range(4):
                    place(fx, grunt(), t0 + 0.4 + g * 0.6, 0.12, 0.3)
            if ph in ("fire", "collapse"):
                bed(fx, lambda dd: A.crackle(dd, 55), t0, t1, 0.35, x)
                place(fx, A.whoosh(1.4), t0 + 0.1, 0.25)
        elif k == "pigs":
            bed(fx, A.wind, t0, t1, 0.06, x)
            tt = 0.3
            while tt < d - 0.4:
                place(fx, grunt(), t0 + tt, 0.16, RNG.uniform(-0.6, 0.6))
                tt += RNG.uniform(0.35, 1.0)
            periodic(fx, step, t0, t1, 0.45, 0.10)
        elif k == "camp" or k == "king":
            bed(fx, lambda dd: A.crackle(dd, 12), t0, t1, 0.10, x)
            bed(fx, room, t0, t1, 0.25, x)
            if p.get("act") == "dictate":
                place(fx, A.quill(min(d, 3.5)), t0 + 0.8, 0.10)
        elif k == "writ":
            place(fx, A.page_turn(), t0 + 0.05, 0.18)
            place(fx, A.quill(min(d - 0.8, 4.0)), t0 + 0.6, 0.12)
            bed(fx, room, t0, t1, 0.2, x)
        elif k == "ledger":
            mode = p.get("mode", "open")
            if mode in ("open", "close"):
                place(fx, A.page_turn(), t0 + 0.1, 0.2)
                place(fx, thud(90, 0.5), t0 + (0.9 if mode == "close" else 0.4), 0.15)
            place(fx, A.quill(min(max(d - 1.2, 0.5), 3.0)), t0 + 0.8, 0.09)
            bed(fx, room, t0, t1, 0.2, x)
        elif k in ("coins",):
            mode = p.get("mode")
            if mode in ("rain", "pile", "flow", "scatter"):
                tt = 0.3
                while tt < min(d, 4.5):
                    place(fx, A.coin(), t0 + tt, 0.06, RNG.uniform(-0.6, 0.6))
                    tt += RNG.uniform(0.08, 0.3)
            else:
                place(fx, A.coin(), t0 + 0.4, 0.12)
                if d > 3:
                    place(fx, A.coin(), t0 + d * 0.6, 0.08, 0.3)
            bed(fx, room, t0, t1, 0.15, x)
        elif k == "exchequer":
            bed(fx, room, t0, t1, 0.3, x)
            bed(fx, lambda dd: crowd(dd, 4), t0, t1, 0.03, x)
            tt = 0.5
            while tt < d - 0.3:
                place(fx, knock(), t0 + tt, 0.07, RNG.uniform(-0.4, 0.4))
                if RNG.random() < 0.3:
                    place(fx, A.coin(), t0 + tt + 0.1, 0.04)
                tt += RNG.uniform(0.5, 1.2)
        elif k == "tally":
            stp = p.get("step")
            if stp in ("notch", "whole"):
                periodic(fx, chisel, t0, t1, 0.6, 0.14, start=0.6)
            if stp in ("split", "halves", "match"):
                place(fx, knock(), t0 + 0.8, 0.25)
                place(fx, creak(0.4), t0 + 0.6, 0.12)
            bed(fx, room, t0, t1, 0.2, x)
        elif k == "pipe":
            place(fx, A.page_turn(), t0 + 0.2, 0.2)
            place(fx, A.page_turn(), t0 + 0.9, 0.12, 0.3)
            bed(fx, room, t0, t1, 0.2, x)
        elif k == "charter":
            place(fx, A.page_turn(), t0 + 0.1, 0.18)
            bed(fx, room, t0, t1, 0.2, x)
        elif k == "map":
            place(fx, A.whoosh(1.2), t0 + 0.0, 0.10)
            place(fx, A.page_turn(), t0 + 0.2, 0.08)
            for pin in p.get("pins", []):
                if isinstance(pin, list) and len(pin) > 1 and isinstance(pin[1], (int, float)):
                    place(fx, knock(), t0 + pin[1], 0.08)
            bed(fx, A.wind, t0, t1, 0.03, x)
        elif k in ("bars", "calc", "units", "noconv", "scale", "three", "machine", "plan", "cutaway"):
            place(fx, A.whoosh(0.7), t0 + 0.05, 0.06)
            if k == "bars":
                for it in p.get("items", []):
                    if len(it) > 2:
                        place(fx, tick(), t0 + it[2] + 0.2, 0.15)
            if k == "scale":
                place(fx, creak(0.9), t0 + 1.0, 0.12)
                place(fx, thud(80, 0.6), t0 + 1.8, 0.15)
            if k == "machine":
                periodic(fx, knock, t0, t1, 0.5, 0.06)
                place(fx, A.coin(), t0 + 1.5, 0.08)
            if k == "plan":
                place(fx, A.quill(min(d, 2.5)), t0 + 0.3, 0.08)
            bed(fx, room, t0, t1, 0.15, x)
        elif k == "build":
            bed(fx, A.wind, t0, t1, 0.05, x)
            periodic(fx, chisel, t0, t1, 0.9, 0.07, pan=-0.5)
            periodic(fx, knock, t0, t1, 1.3, 0.07, pan=0.5, start=0.6)
            periodic(fx, lambda: creak(0.8), t0, t1, 3.0, 0.05, start=1.0)
            bed(fx, lambda dd: crowd(dd, 4), t0, t1, 0.03, x)
        elif k == "trades":
            who = p.get("who")
            bed(fx, lambda dd: crowd(dd, 4), t0, t1, 0.03, x)
            if who == "smith":
                bed(fx, lambda dd: A.crackle(dd, 20), t0, t1, 0.1, x)
                periodic(fx, anvil, t0, t1, 0.75, 0.10, jitter=0.05)
            elif who in ("quarry", "labour"):
                periodic(fx, A.pick_hit, t0, t1, 0.8, 0.16)
            elif who in ("hewer", "carver", "layer", "master"):
                periodic(fx, chisel, t0, t1, 0.45, 0.12)
            elif who in ("carpenter", "roof"):
                periodic(fx, knock, t0, t1, 0.55, 0.16)
            elif who == "lime":
                bed(fx, lambda dd: A.crackle(dd, 35), t0, t1, 0.18, x)
        elif k == "transport":
            mode = p.get("mode")
            bed(fx, A.wind, t0, t1, 0.05, x)
            if mode in ("cart", "both"):
                periodic(fx, lambda: creak(0.6), t0, t1, 1.2, 0.08, pan=-0.3)
                periodic(fx, clop, t0, t1, 0.55, 0.10, jitter=0.05)
                bed(fx, lambda dd: band(noise(secs(dd)), 40, 200) * 0.6, t0, t1, 0.12, x)
            if mode in ("boat", "both"):
                bed(fx, water, t0, t1, 0.12, x)
                periodic(fx, lambda: creak(1.0), t0, t1, 2.2, 0.05, pan=0.4)
        elif k == "seasons":
            sea = p.get("season")
            bed(fx, A.wind, t0, t1, 0.14 if sea == "winter" else 0.07, x)
            if sea == "autumn":
                bed(fx, rain, t0, t1, 0.08, x)
            if sea == "spring":
                periodic(fx, chisel, t0, t1, 0.8, 0.07)
        elif k == "garrison":
            roles = p.get("roles", [])
            bed(fx, A.wind, t0, t1, 0.08 if tod != "day" else 0.05, x)
            periodic(fx, step, t0, t1, 0.55, 0.10)
            if "beacon" in roles or tod == "night":
                bed(fx, lambda dd: A.crackle(dd, 20), t0, t1, 0.12, x)
            if "porter" in roles:
                place(fx, creak(1.4), t0 + 0.6, 0.12)
                place(fx, thud(70, 0.7), t0 + 2.0, 0.18)
            if "servants" in roles:
                bed(fx, lambda dd: crowd(dd, 4), t0, t1, 0.05, x)
            if "knight" in roles:
                periodic(fx, clop, t0, t1, 0.6, 0.08, jitter=0.05)
        elif k == "knight":
            mode = p.get("mode")
            bed(fx, A.wind, t0, t1, 0.05, x)
            if mode == "ride":
                periodic(fx, clop, t0, t1, 0.2, 0.12, jitter=0.15)
            else:
                periodic(fx, clop, t0, t1, 1.4, 0.07)
            if mode == "pay":
                place(fx, A.coin(), t0 + 1.0, 0.12)
        elif k == "manor":
            mode = p.get("mode")
            bed(fx, A.wind, t0, t1, 0.04, x)
            if mode in ("market", "toll", "village", "overview"):
                bed(fx, crowd, t0, t1, 0.09 if mode == "market" else 0.04, x)
            if mode in ("market", "toll"):
                periodic(fx, A.coin, t0, t1, 2.2, 0.04, start=0.8)
                periodic(fx, lambda: creak(0.6), t0, t1, 2.8, 0.04, start=1.2)
            if mode in ("mill", "millin"):
                bed(fx, water, t0, t1, 0.16, x)
                periodic(fx, lambda: creak(1.2), t0, t1, 2.5, 0.06)
            if mode == "quern":
                bed(fx, lambda dd: band(noise(secs(dd)), 80, 600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * np.arange(secs(dd)) / SR)), t0, t1, 0.12, x)
            if mode == "plough":
                periodic(fx, step, t0, t1, 0.8, 0.10)
                bed(fx, lambda dd: band(noise(secs(dd)), 100, 700), t0, t1, 0.05, x)
            if mode == "court":
                bed(fx, room, t0, t1, 0.3, x)
                bed(fx, lambda dd: crowd(dd, 5), t0, t1, 0.04, x)
                if d > 2.5:
                    place(fx, knock(), t0 + d * 0.5, 0.2)
            if mode in ("rents", "hall"):
                bed(fx, room, t0, t1, 0.25, x)
                place(fx, A.coin(), t0 + 0.8, 0.08)
                if mode == "hall":
                    bed(fx, lambda dd: A.crackle(dd, 12), t0, t1, 0.1, x)
                    bed(fx, lambda dd: crowd(dd, 6), t0, t1, 0.05, x)
        elif k == "armies":
            bed(fx, A.wind, t0, t1, 0.06, x)
            periodic(fx, step, t0, t1, 0.25, 0.08, jitter=0.3)
            periodic(fx, clop, t0, t1, 0.3, 0.06, jitter=0.3)
        elif k == "portrait":
            place(fx, A.whoosh(0.9), t0, 0.07)
            bed(fx, room, t0, t1, 0.2, x)
        elif k == "chapter":
            place(fx, sfx_hit(), t0 + 0.05, 0.35)
            place(fx, A.page_turn(), t0 + 0.6, 0.12)
        elif k == "title":
            place(fx, sfx_hit(), t0, 0.45)
            if p.get("land"):
                bed(fx, A.wind, t0, t1, 0.08, x)
        elif k in ("hold", "ident", "end"):
            bed(fx, A.wind, t0, t1, 0.05, x)
            if k == "ident":
                place(fx, A.bell(midi(74), 3), t0 + 0.3, 0.08)
    return fx


# ============================================================== MEZCLA
def load_voice(path):
    tmp = os.path.join(out, "voice48.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "1", tmp], check=True)
    with wave.open(tmp) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    y = np.zeros(N, np.float32)
    y[: min(N, len(v))] = v[:N]
    return y


def smooth_env(v, att=0.08, rel=0.6):
    """Envolvente de la voz para el ducking (ventanas de 10 ms)."""
    hop = SR // 100
    m = len(v) // hop
    r = np.sqrt((v[: m * hop].reshape(m, hop) ** 2).mean(1))
    act = (r > 0.01).astype(np.float32)
    e = np.zeros(m, np.float32)
    ka, kr = 1 / max(1, att * 100), 1 / max(1, rel * 100)
    for i in range(1, m):
        e[i] = e[i - 1] + (act[i] - e[i - 1]) * (ka if act[i] > e[i - 1] else kr)
    return np.pad(np.repeat(e, hop), (0, len(v) - m * hop), mode="edge")


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        for i in range(0, len(x), SR * 30):
            c = np.clip(x[i : i + SR * 30], -1, 1)
            w.writeframes((c * 32767).astype(np.int16).tobytes())


def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768


if __name__ == "__main__":
    os.makedirs(out, exist_ok=True)
    remix = os.environ.get("REMIX") and os.path.exists(os.path.join(out, "fx.wav"))
    if remix:  # sólo rehace la mezcla a partir de los stems ya generados
        mus, fx = read_wav(os.path.join(out, "music.wav")), read_wav(os.path.join(out, "fx.wav"))
    else:
        print("música…", flush=True)
        mus = build_music()
        mus /= max(1e-6, np.abs(mus).max()) / 0.9
        write_wav(os.path.join(out, "music.wav"), mus)
        print("efectos…", flush=True)
        fx = build_fx()
        fx /= max(1e-6, np.percentile(np.abs(fx), 99.99)) / 0.9
        write_wav(os.path.join(out, "fx.wav"), fx)
    print("voz…", flush=True)
    v = load_voice(voice_path)
    e = smooth_env(v)
    # niveles: la música nunca tapa la voz (−16 dB bajo voz, −6 dB en pausas)
    mg = (0.45 - 0.28 * e)[:, None]
    fg = (2.6 - 1.2 * e)[:, None]
    vpk = np.abs(v).max()
    mix = (v / vpk * 0.8)[:, None] + mus * mg * 0.9 + fx * fg * 0.8
    mix = mix[: secs(TOTAL)]
    write_wav(os.path.join(out, "mix.wav"), mix * 0.4)
    print("ok", flush=True)
