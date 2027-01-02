"""Banda sonora del episodio 1, sintetizada. Uso: python sonido.py salida.wav"""
import sys, json, os, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; FPS = 12; rng = np.random.default_rng(7)
S1, S2, S3, S4, S5, S6, S7, END = 0, 50, 92, 126, 182, 210, 244, 324
from corte import CORTE, idx
T = len(CORTE) / FPS; n = int(T * SR); dry = np.zeros((n, 2)); wet = np.zeros((n, 2))
ROLL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep01_tirada.json')))['resultado']
t_ = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    b = 'band' if lo and hi else ('high' if lo else 'low'); return sosfilt(butter(o, [lo, hi] if b == 'band' else (lo or hi), b, fs=SR, output='sos'), x)
def M(f): return f if f >= 900 else (idx(int(f)) + f % 1)
def dt(a, b): return (M(b) - M(a)) / FPS
def put(f, x, g=1., pan=0., rev=.25):  # f = fotograma de la historia; 900+ = posición directa en el montaje
    i = int((f - 900 if f >= 900 else M(f)) / FPS * SR); x = x[:max(0, n - i)] * g; s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.2; dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * rev
def fade(x, a=.01, r=.05):
    k, m = int(a * SR), int(r * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-m:] *= np.linspace(1, 0, m); return x
noise = lambda d: rng.standard_normal(int(d * SR))
def env(d, *k): t = t_(d); return np.interp(t, [a for a, _ in k], [b for _, b in k])
def kal(m, d=1.8):  # kalimba
    f = 440 * 2 ** ((m - 69) / 12); t = t_(d); return fade(np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .28 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-6 * t) + .13 * np.sin(2 * np.pi * f * 5.42 * t) * np.exp(-16 * t) + .05 * filt(noise(d), 2000, 6000) * np.exp(-90 * t), .002)
def gl(f0, f1, d, vib=0, vr=6, h=.2, curve=1.):  # silbido con glissando
    t = t_(d); f = f0 * (f1 / f0) ** ((t / d) ** curve) * (1 + vib * np.sin(2 * np.pi * vr * t)); p = 2 * np.pi * np.cumsum(f) / SR; return np.sin(p) + h * np.sin(2 * p) + h * .4 * np.sin(3 * p)
def thump(f=55, d=.28, k=14): t = t_(d); return fade(np.sin(2 * np.pi * (f * t + f * .09 * (1 - np.exp(-30 * t)))) * np.exp(-k * t), .003)
def knock(f, d=.16): t = t_(d); return fade((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.63 * t) + .3 * np.sin(2 * np.pi * f * 4.1 * t)) * np.exp(-38 * t) + .5 * filt(noise(d), 900, 5000) * np.exp(-130 * t), .001, .02)
def squeak(f, up=1.25, d=.13): return fade(gl(f, f * up, d, .03, 28, .35) * np.sin(np.pi * t_(d) / d), .01, .03)
# aire del valle
w = filt(noise(T), 120, 700) * (.6 + .4 * np.sin(2 * np.pi * .11 * t_(T))); put(900, w * np.interp(t_(T) * FPS, [0] + [M(k) for k in (S3, S3 + 9, S4, S4 + 3, S5, S5 + 4, S6 - 1, S6, S7, S7 + 3)] + [len(CORTE)], [.05, .05, .05, .05, .04, .04, .05, .07, 0, 0, .05, .05]), 1, 0, .1)
# latido de Pip: el mismo pulso que su luz
f = 0
while f < len(CORTE):
    per = 6 if f < M(S7) else 9; g = .85 if f < 12 or f > M(S7) + 30 else .42
    if not (M(S3) <= f < M(S4) + 4 or M(S6) <= f < M(S7)): put(900 + f + .12 * per, thump(58), g, 0, .1); put(900 + f + .36 * per, thump(50), g * .65, 0, .1)
    f += per
# ronquido del gigante
def snore(d, up): x = filt(noise(d), 55, 260) * 3.2 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(np.full(int(d * SR), 31 if up else 27)) / SR)) * .25; x = filt(x, hi=420); t = t_(d); return x * np.sin(np.pi * t / d) ** 1.3 * (1 + .35 * np.sin(2 * np.pi * 23 * t))
put(900, snore(1.0, 1), .17, 0, .35); put(M(S7 + 60) + 900, snore(1.1, 1), .15, 0, .35)
# gancho: Pip resbala, el ratón salta y lo caza en el aire
put(900, fade(filt(noise(.3), 300, 1800) * np.linspace(.3, 1, int(.3 * SR)), .004), .12)
put(902, squeak(1900, 1.5, .2), .17, -.1, .3); put(903.5, fade(gl(1500, 620, .42, .01, 8, .25) * env(.42, (0, .4), (.42, 1)), .01, .01), .13, .3)
put(903, fade(filt(noise(.45), 500, 3000) * env(.45, (0, 0), (.3, 1), (.45, 0))), .16)
put(908.6, thump(75, .35, 10), .8); put(908.6, fade(gl(240, 330, .4, .12, 13, .4) * np.exp(-7 * t_(.4)), .002), .22); put(909.5, squeak(1300, 1.2, .15), .12)
for i, m in enumerate((64, 67, 71, 76, 79)): put(914 + i * 1.6, kal(m), .17, .2 * (-1) ** i, .4)
put(915, fade(gl(700, 1250, .45, .02, 12, .3) * env(.45, (0, .2), (.3, 1), (.45, 0))), .07)
put(924, fade(filt(noise(.5), 900, 4200) * env(.5, (0, 0), (.08, 1), (.5, 0))), .10); put(924, kal(83), .17, -.2, .4); put(S2 + 20, squeak(2300, .8, .2), .13)
# aspiración en tres golpes y estornudo
for a, b, g in ((10, 18, .35), (20, 29, .6), (31, 41, 1.)):
    d = max(.2, dt(S2 + a, S2 + b)); t = t_(d); x = noise(d); lo = filt(x, 200, 900); hi = filt(x, 900, 3800); u = t / d; put(S2 + a, fade((lo * (1 - u) + hi * u * 1.3) * u ** 1.2 + .25 * gl(85, 150 + 60 * g, d, .01, 20, .6) * u, .03, .02), .30 * g, 0, .3)
d = 1.7; t = t_(d); x = filt(noise(d), 140, 5200) * np.exp(-4.2 * t) * 1.6 + 1.5 * gl(150, 42, d, 0, 1, .7, .35) * np.exp(-4 * t) + np.sin(2 * np.pi * 38 * t) * np.exp(-3 * t); put(S3, np.tanh(fade(x, .004, .3) * 1.5), .78, 0, .9)
# vuelo
d = dt(S3, S4) - .3; put(S3 + 5, fade(filt(noise(d), 350, 1900) * env(d, (0, 1), (d * .5, .25), (d, 1.)), .05, .05), .22, 0, .2)
put(S3 + 3, fade(gl(2300, 1700, 1.0, .05, 9, .4) * env(1., (0, .2), (.1, 1), (1, .2)), .02, .1), .085, -.3, .5); put(S3 + 21, fade(gl(1500, 2500, .95, .05, 9, .4) * env(.95, (0, .1), (.5, 1), (.95, .5)), .02, .05), .085, -.3, .5)
for i, m in enumerate((76, 79, 83, 88, 91, 88)): put(900 + M(S3) + 8 + i * 2.5, kal(m), .13, .3 * (-1) ** i, .6)
# caracol: muelle, sonrisa y vals
d = .9; t = t_(d); p = 2 * np.pi * np.cumsum(190 * (1 + .55 * np.exp(-3 * t) * np.sin(2 * np.pi * 9 * t))) / SR; put(S4 + 4.6, fade((np.sin(p) + .4 * np.sin(2 * p)) * np.exp(-3.6 * t), .002), .34, 0, .25); put(S4 + 5, thump(80), .6)
for i, m in enumerate((60, 67, 72, 59, 67, 71, 57, 64, 69)): put(900 + M(S4) + 9 + i * 2.6, kal(m), .19 if i % 3 == 0 else .12, .2, .4)
put(S4 + 18, fade(gl(300, 420, .45, .02, 6, .5) * env(.45, (0, 0), (.1, 1), (.45, 0))), .12, 0, .3)
put(S4 + 19, fade(gl(2600, 900, .5, .03, 9, .3)), .06, -.5, .4); put(S4 + 32, fade(filt(noise(.3), hi=900) * np.exp(-14 * t_(.3))), .5, -.5, .3)
d = dt(S4 + 28, S5); t = t_(d); cr = filt(np.sign(np.sin(2 * np.pi * np.cumsum(14 + 22 * (t / d) ** 2) / SR)) * .5, 500, 2600); put(S4 + 28, fade(cr * env(d, (0, 0), (d * .4, .3), (d * .6, .1), (d, 1)), .04), .13, 0, .2); put(S4 + 51, fade(gl(420, 300, .3, .03, 9, .5)), .12)
# caída y corte a silencio
d = dt(S5, S6); put(S5, fade(gl(1250, 260, d, .012, 7, .25, 1.1) * env(d, (0, .3), (.3, 1), (d, .7)), .03, .012), .15, 0, .25); put(S5, fade(filt(noise(d), 250, 1500) * env(d, (0, 0), (d, 1)) ** 1.5, .05, .012), .30, 0, .1)
# dado: golpes de madera y una nota por punto
for b, fr, g in ((0, 520, .5), (5, 430, .7), (10, 480, .5), (14, 560, .32), (17, 400, .6)): put(S6 + b, knock(fr) , g, 0, .45); put(S6 + b, thump(95, .18, 24), g * .7)
for i in range(ROLL): put(900 + M(S6) + 18.5 + i * 2, kal(79 if ROLL > 1 else 54), .26, 0, .7)
# mano, ojos de piedra y final que enlaza con el principio
put(S7 + 4.6, thump(62, .5, 9), .9, 0, .3); put(S7 + 5, knock(300), .25); d = .9
if ROLL == 1:
    for k in range(7): put(S7 + 5 + k * .9, knock(1800 + 300 * k, .06), .3)
put(S7 + 14, fade(filt(noise(d), 40, 300) * np.sin(np.pi * t_(d) / d), .05), .38, 0, .4); put(S7 + 24, fade(gl(74, 92, .8, .015, 5, .9) * np.sin(np.pi * t_(.8) / .8) ** .6, .05), .26, 0, .5)
for i, m in enumerate((60, 64, 67, 71, 72, 76, 79)): put(900 + M(S7) + 9 + i * 4, kal(m, 2.4), .2, .25 * (-1) ** i, .55)
for m in (60, 67, 76): put(S7 + 57, kal(m, 2.2), .16, 0, .5)
put(S7 + 57, knock(700), .14)
# sala
ir = np.stack([filt(rng.standard_normal(int(1.9 * SR)), 200, 5000) * np.exp(-3.6 * t_(1.9)) for _ in '12'], 1); ir /= np.sqrt((ir ** 2).sum(0)); m = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1) * .8
a = int(M(S6) / FPS * SR); m[a:a + int(.02 * SR)] *= .3
m[:48] *= np.linspace(0, 1, 48)[:, None]; m[-960:] *= np.linspace(1, 0, 960)[:, None]; m = np.tanh(m * 1.25) ; m *= .89 / np.abs(m).max(); wavfile.write(sys.argv[1], SR, (m * 32767).astype(np.int16)); print('ok', T, 's')
