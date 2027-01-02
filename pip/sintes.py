"""Instrumentos sintetizados comunes a todos los episodios (sin muestras ni música de terceros)."""
import numpy as np, json, os
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; FPS = 12; rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    b = 'band' if lo and hi else ('high' if lo else 'low'); return sosfilt(butter(o, [lo, hi] if b == 'band' else (lo or hi), b, fs=SR, output='sos'), x)
def fade(x, a=.01, r=.05):
    k, m = max(1, int(a * SR)), max(1, int(r * SR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-m:] *= np.linspace(1, 0, m); return x
def env(d, *k): return np.interp(t_(d), [a for a, _ in k], [b for _, b in k])
def kal(m, d=1.8):
    f = 440 * 2 ** ((m - 69) / 12); t = t_(d); return fade(np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .28 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-6 * t) + .13 * np.sin(2 * np.pi * f * 5.42 * t) * np.exp(-16 * t) + .05 * filt(noise(d), 2000, 6000) * np.exp(-90 * t), .002)
def wood(m, d=.7):  # xilófono de caparazón
    f = 440 * 2 ** ((m - 69) / 12); t = t_(d); return fade(np.sin(2 * np.pi * f * t) * np.exp(-9 * t) + .5 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-22 * t) + .2 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-50 * t) + .25 * filt(noise(d), 800, 4000) * np.exp(-160 * t), .001)
def gl(f0, f1, d, vib=0, vr=6, h=.2, curve=1.):
    t = t_(d); f = f0 * (f1 / f0) ** ((t / d) ** curve) * (1 + vib * np.sin(2 * np.pi * vr * t)); p = 2 * np.pi * np.cumsum(f) / SR; return np.sin(p) + h * np.sin(2 * p) + h * .4 * np.sin(3 * p)
def thump(f=55, d=.28, k=14): t = t_(d); return fade(np.sin(2 * np.pi * (f * t + f * .09 * (1 - np.exp(-30 * t)))) * np.exp(-k * t), .003)
def knock(f, d=.16): t = t_(d); return fade((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.63 * t) + .3 * np.sin(2 * np.pi * f * 4.1 * t)) * np.exp(-38 * t) + .5 * filt(noise(d), 900, 5000) * np.exp(-130 * t), .001, .02)
def squeak(f, up=1.25, d=.13): return fade(gl(f, f * up, d, .03, 28, .35) * np.sin(np.pi * t_(d) / d), .01, .03)
def boing(f=190, d=.8, k=3.8): t = t_(d); p = 2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-3 * t) * np.sin(2 * np.pi * 9 * t))) / SR; return fade((np.sin(p) + .4 * np.sin(2 * p)) * np.exp(-k * t), .002)
def woosh(d, lo=350, hi=1900): return fade(filt(noise(d), lo, hi) * np.sin(np.pi * t_(d) / d) ** 1.5, .02, .03)
def hic(f=330, d=.26, g=1.):  # glotis que se cierra de golpe: subida rápida + chasquido
    t = t_(d); p = 2 * np.pi * np.cumsum(f * (1 + 1.3 * np.minimum(1, t / .07) ** 1.5) * (1 - .25 * np.clip((t - .1) / .15, 0, 1))) / SR; v = sum(np.sin(k * p) / k ** .9 for k in range(1, 9)); return np.tanh(1.5 * g * fade(filt(v, 180, 2600) * np.interp(t, [0, .015, .085, .1, .12, d], [0, .5, 1, .15, .35, 0]), .004, .04)) + .25 * filt(noise(d), 1500, 6000) * np.exp(-((t - .09) / .008) ** 2)


class Pista:
    def __init__(s, frames, ep):
        s.N = frames; s.T = frames / FPS; s.n = int(s.T * SR); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2)); s.roll = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'ep{ep:02d}_tirada.json')))['resultado']
    def put(s, f, x, g=1., pan=0., rev=.25):
        i = int(f / FPS * SR)
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, s.n - i)] * g; z = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.2; s.dry[i:i + len(x)] += z; s.wet[i:i + len(x)] += z * rev
    def latido(s, mute, loud=()):
        f = 0
        while f < s.N:
            if not any(a <= f < b for a, b in mute): g = .85 if any(a <= f < b for a, b in loud) else .42; s.put(f + .72, thump(58), g, 0, .1); s.put(f + 2.16, thump(50), g * .65, 0, .1)
            f += 6
    def viento(s, pts): w = filt(noise(s.T), 120, 700); s.put(0, w * np.interp(t_(s.T) * FPS, [a for a, _ in pts], [b for _, b in pts]), 1, 0, .1)
    def dado(s, a):
        for b, fr, g in ((0, 520, .5), (5, 430, .7), (10, 480, .5), (14, 560, .32), (17, 400, .6)): s.put(a + b, knock(fr), g, 0, .45); s.put(a + b, thump(95, .18, 24), g * .7)
        gap = min(2, 5 / max(1, s.roll))
        for i in range(s.roll): s.put(a + 18.3 + i * gap, kal(79 if s.roll > 1 else 54), .24, 0, .6)
    def fin(s, out):
        ir = np.stack([filt(rng.standard_normal(int(1.9 * SR)), 200, 5000) * np.exp(-3.6 * t_(1.9)) for _ in '12'], 1); ir /= np.sqrt((ir ** 2).sum(0)); m = s.dry + np.stack([fftconvolve(s.wet[:, c], ir[:, c])[:s.n] for c in (0, 1)], 1) * .8
        m[:48] *= np.linspace(0, 1, 48)[:, None]; m[-960:] *= np.linspace(1, 0, 960)[:, None]; m = np.tanh(m * 1.25); m *= .89 / np.abs(m).max(); wavfile.write(out, SR, (m * 32767).astype(np.int16)); print('ok', s.T)
