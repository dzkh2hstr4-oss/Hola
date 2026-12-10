"""NEXORA background music engine (numpy only, 100% original, royalty-free).

Modern short-form styles: reggaeton (dembow), trap, house, lofi, synthwave,
pop, phonk and afro. Each track has an intro with a riser, a drop with an
impact, a catchy 2-bar hook melody, sidechained chords, 808/sub bass,
reverb and a soft-clip master.

    from music import make_track
    stereo = make_track(seconds=26.0, style='reggaeton', key=57, seed=1)
"""
import math
import numpy as np

SR = 44100
MINOR = [0, 2, 3, 5, 7, 8, 10]
MAJOR = [0, 2, 4, 5, 7, 9, 11]

STYLES = {
    #            bpm  scale   progression (scale degrees)   swing
    'reggaeton': (95, MINOR, [0, 5, 2, 6], 0.0),
    'trap':      (140, MINOR, [0, 5, 3, 4], 0.0),
    'house':     (124, MINOR, [0, 5, 2, 6], 0.0),
    'lofi':      (84, MAJOR, [1, 4, 0, 5], 0.18),
    'synthwave': (108, MINOR, [0, 5, 2, 6], 0.0),
    'pop':       (116, MAJOR, [0, 4, 5, 3], 0.0),
    'phonk':     (128, MINOR, [0, 0, 5, 4], 0.0),
    'afro':      (106, MINOR, [0, 3, 5, 4], 0.1),
}


# ---------------------------------------------------------------- helpers
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(n):
    return np.arange(n, dtype=np.float32) / SR


def fft_filter(x, lo=None, hi=None, order=2):
    """Zero-phase Butterworth-shaped band filter in the frequency domain."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * g, n).astype(np.float32)


def add(buf, start, sig, gain=1.0):
    if start >= len(buf):
        return
    e = min(len(buf), start + len(sig))
    buf[start:e] += sig[: e - start] * gain


def reverb(x, seconds=1.6, seed=0, wet=0.25):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    ir = rng.standard_normal(n).astype(np.float32) * np.exp(-t_(n) * (6.9 / seconds))
    ir = fft_filter(ir, lo=200, hi=7000)
    ir[: int(0.012 * SR)] = 0  # pre-delay
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
    y = y / (np.abs(y).max() + 1e-9) * (np.abs(x).max() + 1e-9)
    return (x + wet * y).astype(np.float32)


# ---------------------------------------------------------------- instruments
def pluck(f, dur, bright=1.0):
    n = int(dur * SR); t = t_(n)
    out = np.zeros(n, np.float32)
    K = int(min(24, 15000 / f))
    for k in range(1, K + 1):
        out += (1 / k) * np.sin(2 * np.pi * k * f * t) * np.exp(-t * (3 + k * 2.2 / bright))
    a = int(0.003 * SR); out[:a] *= np.linspace(0, 1, a)
    return out * 0.6


def bell(f, dur):
    n = int(dur * SR); t = t_(n)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 4)
    return (np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.5) * 0.5).astype(np.float32)


def keys(f, dur):  # electric-piano (FM)
    n = int(dur * SR); t = t_(n)
    mod = np.sin(2 * np.pi * f * t) * 1.3 * np.exp(-t * 3)
    s = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.6)
    s += 0.15 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
    r = int(0.05 * SR); s[-r:] *= np.linspace(1, 0, r)
    return (s * 0.45).astype(np.float32)


def supersaw(f, dur, voices=5, spread=0.012, attack=0.08):
    n = int(dur * SR); t = t_(n)
    rng = np.random.default_rng(int(f))
    out = np.zeros(n, np.float32)
    for v in range(voices):
        d = (v - (voices - 1) / 2) / ((voices - 1) / 2) * spread
        ph = (f * (1 + d)) * t + rng.random()
        out += 2 * (ph % 1) - 1
    e = np.ones(n, np.float32)
    a = int(attack * SR); e[:a] = np.linspace(0, 1, a)
    r = int(0.08 * SR); e[-r:] *= np.linspace(1, 0, r)
    return out / voices * e


def sub808(f, dur, glide_from=None, drive=1.8):
    n = int(dur * SR); t = t_(n)
    f0 = glide_from or f
    freq = f + (f0 - f) * np.exp(-t * 18) + f * 1.6 * np.exp(-t * 60)
    s = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    s = np.tanh(drive * s) / np.tanh(drive)
    e = np.exp(-t * (1.2 / max(dur, 0.2)))
    r = int(0.03 * SR); e[-r:] *= np.linspace(1, 0, r)
    return (s * e * 0.9).astype(np.float32)


def kick(punch=1.0):
    n = int(0.45 * SR); t = t_(n)
    f = 48 + 140 * punch * np.exp(-t * 35)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    s[: int(0.004 * SR)] += np.random.default_rng(1).standard_normal(int(0.004 * SR)) * 0.4
    return np.tanh(1.6 * s).astype(np.float32)


def snare(rng, tone=185):
    n = int(0.3 * SR); t = t_(n)
    nz = fft_filter(rng.standard_normal(n).astype(np.float32), lo=1500, hi=9000)
    nz /= np.abs(nz).max() + 1e-9
    return (0.75 * nz * np.exp(-t * 16) + 0.5 * np.sin(2 * np.pi * tone * t) * np.exp(-t * 28)).astype(np.float32)


def clap(rng):
    n = int(0.3 * SR); t = t_(n)
    nz = fft_filter(rng.standard_normal(n).astype(np.float32), lo=900, hi=5000)
    nz /= np.abs(nz).max() + 1e-9
    e = np.exp(-t * 20)
    for k in (0.0, 0.011, 0.022):
        s = int(k * SR); e[s:] += 0.6 * np.exp(-t[: n - s] * 180)
    return (nz * e * 0.7).astype(np.float32)


def hat(rng, open_=False):
    n = int((0.25 if open_ else 0.05) * SR); t = t_(n)
    nz = fft_filter(rng.standard_normal(n).astype(np.float32), lo=7000)
    nz /= np.abs(nz).max() + 1e-9
    return (nz * np.exp(-t * (14 if open_ else 90))).astype(np.float32)


def rim():
    n = int(0.08 * SR); t = t_(n)
    return ((np.sin(2 * np.pi * 820 * t) + 0.6 * np.sin(2 * np.pi * 1650 * t)) * np.exp(-t * 55) * 0.6).astype(np.float32)


def shaker(rng):
    n = int(0.07 * SR); t = t_(n)
    nz = fft_filter(rng.standard_normal(n).astype(np.float32), lo=5000)
    nz /= np.abs(nz).max() + 1e-9
    e = np.minimum(t / 0.015, 1) * np.exp(-t * 40)
    return (nz * e * 0.5).astype(np.float32)


def cowbell(f, dur=0.35):
    n = int(dur * SR); t = t_(n)
    s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
    s = fft_filter(s.astype(np.float32), lo=400, hi=4000)
    return (s / (np.abs(s).max() + 1e-9) * np.exp(-t * 6) * 0.55).astype(np.float32)


def riser(dur, rng):
    n = int(dur * SR); t = t_(n)
    nz = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32)
    segs = 16
    for i in range(segs):
        a, b = i * n // segs, (i + 1) * n // segs
        lo = 300 * 2 ** (i / segs * 4.5)
        out[a:b] = fft_filter(nz[a:b], lo=lo, hi=lo * 3)
    out /= np.abs(out).max() + 1e-9
    return out * (t / dur) ** 2 * 0.5


def impact():
    n = int(1.2 * SR); t = t_(n)
    f = 35 + 90 * np.exp(-t * 12)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3)
    return np.tanh(2 * s).astype(np.float32) * 0.8


# ---------------------------------------------------------------- composition
def chord_notes(root, deg, scale, seventh=False):
    idx = [0, 2, 4] + ([6] if seventh else [])
    return [root + scale[(deg + i) % 7] + 12 * ((deg + i) // 7) for i in idx]


def hook(rng, scale, length=16):
    """2-bar catchy motif on a 16th grid: (step, scale_degree, len_steps)."""
    rhythms = [
        [0, 3, 6, 8, 10, 14], [0, 2, 4, 7, 10, 12], [0, 3, 6, 10, 12, 14],
        [0, 4, 6, 7, 10, 13], [2, 4, 6, 8, 11, 14],
    ]
    r = rhythms[rng.integers(len(rhythms))]
    contour = [0, 2, 4, 2, 1, 0, 4, 5, 4, 2, 1, 0]
    start = int(rng.integers(0, 4))
    notes = []
    for bar in range(2):
        for j, s in enumerate(r):
            deg = contour[(start + j + bar * 3) % len(contour)] + (7 if (bar == 1 and j == 0) else 0)
            if bar == 1 and j == len(r) - 1:
                deg = 0  # resolve
            nxt = r[j + 1] if j + 1 < len(r) else 16
            notes.append((bar * 16 + s, deg, max(1, nxt - s)))
    return notes


def deg_to_midi(root, deg, scale):
    return root + scale[deg % 7] + 12 * (deg // 7)


def make_track(seconds, style='house', key=57, seed=1):
    bpm, scale, prog, swing = STYLES[style]
    rng = np.random.default_rng(seed)
    if style in ('lofi', 'pop'):
        pass
    step = 60 / bpm / 4  # 16th note
    bar_s = step * 16
    n = int((seconds + 2.5) * SR)
    drums = np.zeros(n, np.float32); bass = np.zeros(n, np.float32)
    chords = np.zeros(n, np.float32); lead = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    duck = np.ones(n, np.float32)

    def at(bar, st):
        sw = swing * step if (st % 2 == 1) else 0.0
        return int((bar * bar_s + st * step + sw) * SR)

    intro_bars = 1
    bars = int(math.ceil((seconds + 2.5) / bar_s))
    motif = hook(rng, scale)
    K, S, C, H, HO, R, SH = kick(1.1 if style != 'lofi' else 0.7), snare(rng), clap(rng), hat(rng), hat(rng, True), rim(), shaker(rng)
    root = key - 12 if key > 60 else key

    for b in range(bars):
        deg = prog[b % len(prog)]
        ch = chord_notes(root, deg, scale, seventh=style in ('lofi', 'afro', 'pop'))
        intro = b < intro_bars
        fill = (b % 8 == 7)  # small break every 8 bars
        # ---------------- drums
        if not intro:
            if style == 'reggaeton':
                kicks, snares, hats = [0, 4, 8, 12], [3, 6, 11, 14], range(0, 16, 2)
            elif style == 'trap':
                kicks, snares, hats = [0, 7, 10] if b % 2 == 0 else [0, 3, 10], [8], range(16)
            elif style == 'house':
                kicks, snares, hats = [0, 4, 8, 12], [4, 12], [2, 6, 10, 14]
            elif style == 'lofi':
                kicks, snares, hats = [0, 7, 10], [4, 12], range(0, 16, 2)
            elif style == 'synthwave':
                kicks, snares, hats = [0, 8, 10], [4, 12], range(0, 16, 2)
            elif style == 'pop':
                kicks, snares, hats = [0, 6, 8, 11], [4, 12], range(0, 16, 2)
            elif style == 'phonk':
                kicks, snares, hats = [0, 3, 8, 10], [4, 12], range(0, 16, 2)
            else:  # afro
                kicks, snares, hats = [0, 6, 10], [4, 12], range(16)
            if fill:
                kicks = [k for k in kicks if k < 8]
            for k in kicks:
                p = at(b, k); add(drums, p, K, 0.95)
                d = int(step * 3 * SR)
                if p < n:
                    seg = duck[p:p + d]
                    duck[p:p + d] = np.minimum(seg, 1 - 0.6 * np.exp(-np.arange(len(seg)) / SR * 10))
            for s in snares:
                if style in ('house', 'pop', 'phonk'):
                    add(drums, at(b, s), C, 0.75)
                elif style == 'reggaeton':
                    add(drums, at(b, s), S, 0.55); add(drums, at(b, s), R, 0.25)
                elif style == 'afro':
                    add(drums, at(b, s), R, 0.5)
                else:
                    add(drums, at(b, s), S, 0.7)
                    if style == 'trap':
                        add(drums, at(b, s), C, 0.5)
            if style == 'afro':
                for s in [3, 7, 11, 14]:
                    add(drums, at(b, s), R, 0.3)
            for h in hats:
                g = 0.16 if h % 4 == 0 else 0.1
                if style == 'house':
                    add(drums, at(b, h), HO, 0.18); continue
                if style == 'afro':
                    add(drums, at(b, h), SH, 0.22 if h % 2 else 0.12); continue
                add(drums, at(b, h), H, g)
            if style == 'trap' and b % 2 == 1:  # hi-hat roll
                for r in range(6):
                    add(drums, at(b, 12) + int(r * step * 2 / 3 * SR), H, 0.09 + r * 0.01)
            if style in ('lofi',):
                add(drums, at(b, 14), H, 0.06)
        # ---------------- bass
        bnote = hz(ch[0] - 12 if ch[0] - 12 > 30 else ch[0])
        if not intro:
            if style in ('trap', 'phonk', 'reggaeton'):
                pts = {'trap': [0, 7, 10], 'phonk': [0, 3, 8, 10], 'reggaeton': [0, 3, 8, 11]}[style]
                for j, s in enumerate(pts):
                    nxt = pts[j + 1] if j + 1 < len(pts) else 16
                    gl = bnote * 1.5 if (style == 'trap' and j == len(pts) - 1) else None
                    add(bass, at(b, s), sub808(bnote, (nxt - s) * step, glide_from=gl, drive=2.6 if style == 'phonk' else 1.8), 0.85)
            elif style == 'house':
                for s in [2, 6, 10, 14]:
                    add(bass, at(b, s), sub808(bnote * 2, step * 1.6, drive=2.2), 0.6)
            elif style == 'synthwave':
                for s in range(0, 16, 2):
                    f = bnote * (2 if s % 4 == 2 else 1)
                    add(bass, at(b, s), pluck(f, step * 1.8, bright=0.6), 0.9)
            else:
                for s in ([0, 10] if style == 'lofi' else [0, 6, 10]):
                    add(bass, at(b, s), sub808(bnote, step * 5, drive=1.2), 0.7)
        # ---------------- chords
        cf = [hz(m) for m in ch]
        if style in ('house', 'pop', 'reggaeton'):
            stabs = [2, 5, 8, 10, 13] if style != 'reggaeton' else [0, 3, 6, 8, 11, 14]
            for s in stabs:
                for f in cf:
                    add(chords, at(b, s), pluck(f, step * 2.5, bright=1.4), 0.35)
        elif style == 'lofi':
            for s in (0, 9):
                for f in cf:
                    add(chords, at(b, s), keys(f, bar_s * 0.55), 0.45)
        elif style == 'afro':
            for s in (0, 3, 6, 10, 12):
                for f in cf[:3]:
                    add(chords, at(b, s), keys(f * 2, step * 2), 0.25)
        else:  # trap, synthwave, phonk: lush pad
            for f in cf:
                add(chords, at(b, 0), supersaw(f, bar_s + 0.02, attack=0.25 if style != 'synthwave' else 0.05), 0.22)
        # ---------------- hook melody (plays every bar pair after intro, rests on fills)
        if not intro and not fill:
            half = (b - intro_bars) % 2
            for (st, deg_m, ln) in motif:
                if st // 16 != half:
                    continue
                m = deg_to_midi(root + 12, deg_m, scale)
                f = hz(m)
                dur = ln * step * 1.1
                if style == 'phonk':
                    sig = cowbell(f, max(0.2, dur))
                elif style in ('trap',):
                    sig = bell(f, max(0.4, dur + 0.3))
                elif style in ('lofi', 'afro'):
                    sig = keys(f, max(0.3, dur))
                elif style == 'synthwave':
                    sig = supersaw(f, dur, voices=3, spread=0.006, attack=0.01) * 0.6
                else:
                    sig = pluck(f, max(0.25, dur + 0.15), bright=2.0)
                add(lead, at(b, st % 16), sig, 0.42)
        # ---------------- fx
        if b == intro_bars - 1:
            r = riser(bar_s, rng); add(fx, at(b, 0), r, 0.7)
        if b == intro_bars or (b > intro_bars and b % 8 == 0):
            add(fx, at(b, 0), impact(), 0.55)
        if fill:
            add(fx, at(b, 8), riser(bar_s / 2, rng), 0.5)

    # ---------------- mix
    if style == 'lofi':
        chords = fft_filter(chords, hi=2600); lead = fft_filter(lead, hi=3000)
        crackle = np.zeros(n, np.float32)
        pos = rng.integers(0, n, int(seconds * 25))
        crackle[pos] = rng.standard_normal(len(pos)) * 0.5
        fx += fft_filter(crackle, lo=1000, hi=6000) * 0.6 + fft_filter(rng.standard_normal(n).astype(np.float32), lo=2000, hi=8000) * 0.008
    intro_n = int(intro_bars * bar_s * SR)
    sweep = np.ones(n, np.float32)
    # intro: filtered chords (lowpass emulated with crossfade to filtered copy)
    filt = fft_filter(chords, hi=700)
    w = np.clip(np.arange(n) / max(1, intro_n), 0, 1).astype(np.float32)
    chords = filt * (1 - w) + chords * w

    chords = reverb(chords * duck, 1.8, seed, 0.35)
    lead = reverb(lead, 1.4, seed + 1, 0.3)
    bass = fft_filter(bass, hi=900) * duck
    drums = reverb(drums, 0.6, seed + 2, 0.08)
    mono = 0.85 * drums + 0.8 * bass
    L = mono + 0.5 * chords + 0.45 * lead + 0.5 * fx
    R = mono.copy() + 0.5 * chords + 0.45 * lead + 0.5 * fx
    # widen chords/lead with short Haas delays
    d1, d2 = int(0.011 * SR), int(0.017 * SR)
    R[d1:] += 0.18 * chords[:-d1]; L[d2:] += 0.14 * lead[:-d2]
    st = np.stack([L, R], 1)
    st = fft_filter(st[:, 0], lo=30), fft_filter(st[:, 1], lo=30)
    st = np.stack(st, 1)[: int(seconds * SR)]
    st /= np.abs(st).max() + 1e-9
    st = np.tanh(1.5 * st) / np.tanh(1.5)  # glue / loudness
    fo = int(1.2 * SR); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    fi = int(0.05 * SR); st[:fi] *= np.linspace(0, 1, fi)[:, None]
    return (st * 0.9).astype(np.float32)


if __name__ == '__main__':
    import sys, soundfile as sf
    out = sys.argv[1] if len(sys.argv) > 1 else 'demo'
    for i, s in enumerate(STYLES):
        sf.write(f'{out}-{s}.wav', make_track(20, s, 57, i + 1), SR)
        print(s)
