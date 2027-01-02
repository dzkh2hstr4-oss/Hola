"""Sonido de «Too Polite». Uso: python sonido03.py salida.wav"""
import sys
from sintes import *
P = Pista(198, 3); put = P.put; H = (0, 9, 17, 24, 30, 35, 39, 43)
P.viento([(0, .05), (55, .02), (62, .05), (72, .10), (75, .03), (104, .04), (113, .08), (114, 0), (136, 0), (138, .06), (156, .04), (198, .05)])
P.latido([(60, 76), (102, 156)], [(84, 102), (156, 168)])
def voz(f0, f1, d=.2): t = t_(d); p = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d) * (1 + .02 * np.sin(2 * np.pi * 6 * t))) / SR; return fade(filt(sum(np.sin(k * p) / k for k in range(1, 8)), 350, 1500), .02, .05)
# peloteo: cada golpe sube un grado de la escala y el hueco se acorta
for i, (h, m) in enumerate(zip(H, (60, 64, 67, 69, 72, 74, 76, 79))):
    s = -.45 if i % 2 == 0 else .45; put(h, wood(m), .34, s, .35); put(h, thump(95, .16, 24), .5, s * .5, .1); put(h, kal(m, 1.2), .12, s, .4)
    if i < 7: d = (H[i + 1] - h) / FPS; put(h, woosh(d), .11, 0)
for f, a, b, s in ((1, 210, 290, -.4), (10, 290, 380, .4), (18, 230, 310, -.4), (25, 310, 400, .4), (31, 250, 330, -.4), (36, 330, 420, .4)): put(f, voz(a, b), .16, s, .3)
# reverencia doble y silencio incómodo
put(43, fade(gl(600, 1350, 9 / FPS, .01, 8, .2)), .09, .2, .4); put(52, fade(gl(1350, 700, 10 / FPS, .01, 8, .2)), .07, 0, .4); put(48, voz(280, 190, .45), .15, -.4, .3); put(49.5, voz(360, 250, .45), .15, .4, .3)
for f, m in ((46, 72), (49, 71), (52, 69), (55, 67)): put(f, kal(m), .13, .2 * (-1) ** f, .5)
put(62, fade(gl(1600, 260, 12 / FPS, .012, 8, .25, 1.2), .01, .01), .15, 0, .3); put(62, woosh(1., 300, 1800), .25); put(64, squeak(950, 1.5, .2), .15, -.4); put(65, squeak(1150, 1.5, .2), .15, .4)
# tetera: tintineo, tapa que baila y hervor
for fr, g in ((1180, .4), (1910, .25), (2760, .18)): t = t_(1.1); put(73.8, fade(np.sin(2 * np.pi * fr * t) * np.exp(-4.5 * t), .001), g * .5, 0, .5)
put(73.8, thump(80, .3, 12), .8); put(75, squeak(700, 1.3, .15), .10)
f = 80.
while f < 103: u = (f - 80) / 23; put(f, knock(1500 + 500 * (int(f * 3) % 3), .05), .07 + .20 * u, .2 * (-1) ** int(f * 2), .25); f += 1.25 - .85 * u
d = 24 / FPS; t = t_(d); x = np.zeros(len(t))
for b in np.sort(rng.uniform(0, 1, 90) ** .55) * (d - .09): i = int(b * SR); w = gl(260 + 400 * rng.random(), 620 + 500 * rng.random(), .06, 0, 1, 0) * np.hanning(int(.06 * SR)); x[i:i + len(w)] += w * (.3 + b / d)
put(79.5, x, .10, 0, .15); d = 11 / FPS; put(92, fade(gl(900, 2300, d, .012, 18, .15, .8) * np.linspace(0, 1, int(d * SR)) ** 1.5, .05, .01), .13, .2, .3)
for i, m in enumerate((48, 49, 50, 51, 52, 53)): put(81 + i * 3.6, kal(m + 12), .11, 0, .3)
d = 11 / FPS; put(103, fade(gl(2300, 3100, d, .02, 22, .2), .005, .02), .17, 0, .5); put(103, fade(filt(noise(d), 1200, 7000) * env(d, (0, 1), (d, .4)), .004, .02), .28); put(103, thump(52, .6, 7), 1., 0, .5)
P.dado(114)
# rescate: cabezas que chocan, cuernos que se enganchan
put(136, fade(gl(600, 1500, 9 / FPS, .01, 8, .2)), .10, 0, .4); put(145, fade(gl(1500, 800, 10 / FPS, .01, 8, .2)), .08, 0, .4)
put(149.8, wood(48), .6, -.15, .4); put(149.9, wood(55), .5, .15, .4); put(149.8, thump(70, .3, 11), .9); put(151, voz(300, 210, .25), .16, -.3); put(151.5, voz(380, 260, .25), .16, .3)
for k in range(4): put(154.6 + k * .7, knock(700 + 130 * k, .07), .22, .2 * (-1) ** k, .3)
put(155.8, thump(75, .3, 12), .7)
if P.roll == 1:
    for k in range(7): put(157 + k * .9, knock(1800 + 300 * k, .06), .3)
for i, m in enumerate((60, 64, 67, 72, 76, 74, 72)): put(157 + i * 2, kal(m, 2.2), .18, .2 * (-1) ** i, .5)
for f, k in ((170.5, 820), (175.5, 640)): d = .28; t = t_(d); put(f, fade(filt(np.sign(np.sin(2 * np.pi * np.cumsum(38 + 50 * t / d) / SR)), k, k * 2.4), .03, .06), .11, .2 * (1 if k > 700 else -1))
put(172, voz(300, 380, .25), .15, .4); put(177, voz(230, 300, .25), .15, -.4); put(182, squeak(900, 1.3, .15), .1, 0)
put(186, boing(260, .7, 5), .3); put(186, woosh(1.), .18); put(186, fade(gl(1100, 1700, 5.5 / FPS, .01, 8, .2)), .09); put(191.5, fade(gl(1700, 1000, 6.4 / FPS, .01, 8, .2), .01, .01), .09)
for f, m in ((188, 67), (191, 71), (194.5, 74)): put(f, kal(m), .13, 0, .4)
a = int(114 / FPS * SR); P.wet[a - int(.1 * SR):a] *= .2
P.fin(sys.argv[1])
