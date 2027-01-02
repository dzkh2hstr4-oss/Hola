"""Sonido de «Hiccups». Uso: python sonido02.py salida.wav"""
import sys
from sintes import *
P = Pista(197, 2); put = P.put
P.viento([(0, .05), (68, .01), (70, .06), (98, .05), (135, .06), (136, 0), (158, 0), (160, .07), (168, .05), (197, .05)])
P.latido([(70, 98), (126, 168)], [(44, 70), (186, 197)])
# hipos del pulpo
put(0, hic(300, .28)[int(.03 * SR):], .62, 0, .4)
for f, g in ((13.6, .55), (27.6, .6)): put(f, hic(320 if f < 20 else 360), g, 0, .4)
put(69.4, hic(210, .42, 1.8), .8, 0, .8); put(69.6, thump(48, .6, 7), .9, 0, .5); put(69.6, fade(filt(noise(.5), 150, 4000) * np.exp(-9 * t_(.5))), .35, 0, .6)
put(195.6, hic(300, .1), .5, 0, .2)
# lanzamientos, silbidos y capturas
for a, b, lo, hi in ((0, 10, 620, 1150), (14, 24, 600, 1200), (28, 38, 640, 1400)):
    d = (b - a) / FPS; n = t_(d) / d; p = 2 * np.pi * np.cumsum(lo + (hi - lo) * 4 * n * (1 - n)) / SR; put(a, fade((np.sin(p) + .2 * np.sin(2 * p)) * (.35 + .65 * n), .02, .01), .10, .2 * (-1) ** a); put(a, woosh(d), .12)
    put(b - .2, thump(85, .25, 16), .6); put(b - .2, fade(gl(260, 200, .18, .05, 30, .4) * np.exp(-14 * t_(.18)), .002), .28)
put(41, woosh(.15, 500, 2500), .15); put(41.2, knock(260, .1), .15); put(36, fade(gl(1300, 800, .4, .01, 8, .2)), .05)
# música: marcha torpe de pulpo
for f, m in ((2, 60), (5, 67), (8, 64), (10.5, 72), (13, 71), (16, 62), (19, 69), (22, 66), (24.5, 74), (27, 73), (30, 64), (33, 71), (36, 76)): put(f, kal(m), .16, .25 * (-1) ** int(f), .4)
# aguantar la respiración
put(42, fade(filt(noise(.5), 700, 3500) * env(.5, (0, 0), (.45, 1), (.5, 0)), .02, .01), .2); d = 25 / FPS; t = t_(d); put(44.5, fade(filt(np.sign(np.sin(2 * np.pi * np.cumsum(11 + 30 * (t / d) ** 2.2) / SR)), 300, 1700) * (t / d) ** 1.4, .05, .01), .13); put(46, fade(gl(95, 210, 23.3 / FPS, .03, 14, .8, 2.) * np.linspace(.1, 1, int(23.3 / FPS * SR)) ** 1.5, .05, .01), .20)
for f in (48, 52.5): put(f, kal(59 if f < 50 else 60), .10)
for f in (53, 60, 64): put(f, squeak(900, .8, .09), .05)
# gran vuelo hacia las púas
d = 27 / FPS; put(71, fade(gl(700, 1900, 12 / FPS, .01, 8, .2)), .11, -.3, .4); put(83, fade(gl(1900, 420, 14.6 / FPS, .012, 8, .25, 1.2), .01, .01), .14, .2, .3); put(71, fade(filt(noise(d), 300, 1700) * env(d, (0, .8), (d * .4, .3), (d, 1)), .03, .01), .22)
for i, m in enumerate((72, 76, 79, 84, 83, 79)): put(72 + i * 2, kal(m), .12, .3 * (-1) ** i, .6)
put(79, squeak(1150, 1.6, .2), .16, .4); put(83, squeak(1500, 1.4, .16), .15, .4)
for i in range(9): put(83 + i * .45, knock(1900 + 90 * i, .04), .10, .4)
for i in range(6): put(91 + i * .6, knock(2400 - 120 * i, .04), .09, .4)
put(97.7, boing(170, .9), .42); put(97.7, thump(70, .35, 11), .9); put(105.7, boing(210, .6, 6), .22); put(105.7, thump(75), .4)
# ternura y contagio
for i, m in enumerate((60, 64, 67, 72, 71, 67)): put(107 + i * 2.6, kal(m, 2.2), .18, .2, .5)
put(109, fade(gl(330, 440, .4, .02, 6, .4) * env(.4, (0, 0), (.1, 1), (.4, 0))), .11, .2, .3)
d = .55; put(118.5, fade(filt(noise(d), 60, 260) * (1 + np.sin(2 * np.pi * 17 * t_(d))) * np.sin(np.pi * t_(d) / d)), .55, .1); put(124, squeak(1250, .75, .15), .13); put(126.6, hic(620, .22), .6, .1, .5); put(127, woosh(.7), .25); put(127, fade(gl(700, 2100, 8.7 / FPS, 0, 1, .2), .01, .01), .12, 0, .3)
P.dado(136)
# vuelta a casa
put(158, fade(gl(1700, 520, 10 / FPS, .01, 8, .25), .01, .01), .13); put(167.7, thump(72, .4, 10), .9); put(167.7, fade(gl(250, 190, .2, .05, 30, .4) * np.exp(-12 * t_(.2)), .002), .25)
if P.roll == 1:
    for k in range(7): put(168.5 + k * .9, knock(1800 + 300 * k, .06), .3)
for i, m in enumerate((60, 64, 67, 72, 76)): put(169 + i * 2.4, kal(m, 2.2), .19, .2 * (-1) ** i, .5)
put(173, fade(filt(noise(.7), 500, 2600) * env(.7, (0, 0), (.1, 1), (.7, 0))), .10); put(187, squeak(700, 1.3, .2), .10); put(191, squeak(800, 1.4, .2), .12)
a = int(136 / FPS * SR); P.wet[a - int(.1 * SR):a] *= .2
P.fin(sys.argv[1])
