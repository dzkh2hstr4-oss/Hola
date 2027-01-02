"""Episodio 3: «Too Polite». Dos ciervos demasiado educados y una tetera viva. 198 fotogramas a 12 fps."""
from escena import *
END = 198; HITS = (0, 9, 17, 24, 30, 35, 39, 43); END0 = END - 1      # golpes alternos izq/der; END enlaza con 0
S = Plato(3); pip = S.pip
bez = lambda n, a, b, c, d: [a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3 for t in (k / (n - 1) for k in range(n))]


class Deer:
    """Origen en el suelo, mira a +X local. lado=-1: a la izquierda; +1: a la derecha (girado)."""
    def __init__(s, side, c1, c2, bow):
        s.side = side; fel = mat(f'pelo{side}', c1, c2, scale=5, sheen=.8, bump=.4, bscale=30); lt = mat(f'claro{side}', (.62, .54, .40), sheen=.7, bump=.4, bscale=30); blk = mat('cuenta', (.005, .006, .007), rough=.07, bump=0, coat=1)
        wh = mat('bola', (.72, .69, .58), rough=.3, bump=0, coat=.4); gl = mat('brillo', (1, 1, 1), bump=0, emit=1.3); wd = mat('asta', (.30, .22, .13), (.42, .32, .20), scale=4, bump=.5, bscale=12); hf = mat('pezuna', (.10, .08, .07), rough=.5); bw = mat(f'lazo{side}', bow, sheen=.5, bump=.4, bscale=24, weave=True)
        s.root = empty('ciervo'); s.root.rotation_euler = (0, 0, 0 if side < 0 else pi); s.fel = fel
        s.body = fuse('cuerpo', [dict(r=(1.35, .74, .82)), dict(r=(.72, .66, .85), c=(.95, 0, .22)), dict(r=(.75, .7, .78), c=(-.9, 0, .05))], .07, fel, parent=s.root, loc=(0, 0, 2.25)); fuzz(s.body, 7000, .07, fel); obj('cola', sph((.3, .2, .24), c=(-1.65, 0, .5)), lt, s.body)
        for x in (-.95, .95):
            for y in (-.42, .42): t = Tube('pata', 8, lambda t: .24 - .09 * t, fel, s.root); t.set((V((x, y, 2.0)), V((x + .06, y, 1.0)), V((x, y, .2)))); obj('pz', sph((.21, .18, .17), sub=3), hf, s.root, (x + .03, y, .13))
        s.neck = Tube('cuello', 14, lambda t: .56 - .22 * t, fel, s.root); s.bow = empty('lazo', parent=s.root)
        for k in (-1, 1): obj('l', sph((.16, .34, .25), c=(0, k * .32, 0)), bw, s.bow); obj('l2', sph((.30, .12, .22), c=(k * .25, -.42, 0)), bw, s.bow)
        obj('nudo', sph((.15,) * 3, c=(0, -.45, 0)), bw, s.bow)
        s.head = empty('cabeza', parent=s.root); h = fuse('craneo', [dict(r=(.58, .50, .52)), dict(r=(.52, .33, .30), c=(.58, 0, -.14))], .045, fel, parent=s.head); fuzz(h, 5500, .05, fel, 2); obj('hocico', sph((.24, .28, .22), c=(.92, 0, -.14)), lt, s.head); obj('nariz', sph((.13, .16, .11), c=(1.13, 0, -.06), sub=3), blk, s.head)
        s.eyes = []; s.lash = []
        for y in (-1, 1):
            e = empty('ojo', (.20, y * .43, .16), s.head); obj('b', sph((.23, .15, .26)), wh, e); g = empty('p', parent=e); obj('pu', sph((.14, .07, .17), c=(0, y * .115, 0)), blk, g); obj('d', sph((.04,) * 3, c=(-.04, y * .175, .07), sub=2), gl, g); s.eyes.append((e, g))
            l = Tube('cerrado', 9, .035, blk, s.head); l.set([V((.20 + a * .2, y * (.53 - .05 * a * a), .12 - .10 * (1 - a * a))) for a in (k / 4 - 1 for k in range(9))]); s.lash.append(l)
            o = empty('oreja', (-.25, y * .42, .30), s.head); o.rotation_euler = (-y * 1.05, 0, 0); obj('o', sph((.17, .1, .42), c=(0, 0, .36), sub=3), fel, o); obj('o2', sph((.11, .05, .30), c=(.09, 0, .36), sub=3), lt, o)
            a = Tube('asta', 12, lambda t: .10 - .05 * t, wd, s.head); a.set(bez(12, V((-.05, y * .20, .42)), V((-.45, y * .42, 1.05)), V((-.05, y * .75, 1.75)), V((.60, y * .50, 1.80))))
            for p, q, r in (((-.17, .40, .90), (.28, .46, 1.10), (.55, .42, 1.32)), ((.05, .60, 1.38), (-.25, .68, 1.72), (-.30, .62, 2.0))): b = Tube('punta', 7, lambda t: .075 - .035 * t, wd, s.head); b.set([V((x0, y * y0, z0)) for x0, y0, z0 in (p, q, r)])
        s.smile = Tube('sonrisa', 9, .03, blk, s.head)

    def pose(s, x, head, pitch, look=(0, 0), eye=1., closed=False, smile=.5, dip=0., z=0.):
        """x: centro del cuerpo; head: cabeza en coordenadas de mundo (x, z)."""
        d = -s.side; s.root.location = (x, 0, z); h = V(((head[0] - x) * d, 0, head[1] - z)); s.head.location = h; s.head.rotation_euler = (0, pitch, 0); s.body.location.z = 2.25 - dip
        a = V((1.05, 0, 2.55 - dip)); b = h + V((-.22, 0, -.12)); s.neck.set((a, a.lerp(b, .5) + V((.10, 0, -.14)), b)); s.bow.location = a.lerp(b, .42) + V((.12, 0, -.05))
        for i, y in enumerate((-1, 1)):
            e, g = s.eyes[i]; s.lash[i].o.hide_render = not closed or s.root.hide_render; e.scale = (eye,) * 3
            for q in e.children_recursive: q.hide_render = closed
            g.location = (.09 * look[0], 0, .10 * look[1])
        s.smile.set([V((.78 + .17 * a, -.30 + .03 * a * a, -.27 - .05 * smile + .09 * smile * a * a)) for a in (k / 4 - 1 for k in range(9))])


class Teapot:
    def __init__(s):
        cer = mat('loza', (.10, .25, .26), (.16, .33, .33), scale=2, rough=.28, bump=.12, bscale=5, coat=.6); crm = mat('crema', (.64, .57, .42), rough=.35, bump=.1, coat=.5); blk = mat('cuenta', (.005, .006, .007), rough=.07, bump=0, coat=1); wh = mat('bola', (.72, .69, .58), rough=.3, bump=0, coat=.4); gl = mat('brillo', (1, 1, 1), bump=0, emit=1.3); cot = mat('algodon', (.80, .80, .76), sheen=.8, bump=.5, bscale=8)
        s.root = empty('tetera'); obj('panza', sph((1.5, 1.4, 1.25), c=(0, 0, 1.25), sub=5), cer, s.root); obj('pie', sph((1.0, .95, .22), c=(0, 0, .12)), crm, s.root)
        r = Tube('borde', 33, .11, crm, s.root); r.set([V((cos(a) * .82, sin(a) * .78, 2.32)) for a in (i / 32 * 2 * pi for i in range(33))])
        t = Tube('pitorro', 14, lambda t: .40 - .20 * t, cer, s.root); t.set(bez(14, V((1.1, 0, .95)), V((2.1, 0, 1.0)), V((1.8, 0, 2.3)), V((2.6, 0, 2.45)))); t = Tube('asa', 16, .17, crm, s.root); t.set(bez(16, V((-1.2, 0, 1.95)), V((-2.5, 0, 2.5)), V((-2.6, 0, .7)), V((-1.3, 0, .65))))
        s.lid = empty('tapa', parent=s.root); obj('t', sph((.84, .80, .26)), cer, s.lid); r = Tube('bt', 25, .07, crm, s.lid); r.set([V((cos(a) * .82, sin(a) * .78, 0)) for a in (i / 24 * 2 * pi for i in range(25))])
        s.eyes = []
        for x in (-1, 1):
            e = empty('ojo', (x * .48, -1.20, 1.55), s.root); obj('b', sph((.34, .20, .38)), wh, e); g = empty('p', parent=e); obj('pu', sph((.17, .08, .20), c=(0, -.17, 0)), blk, g); obj('d', sph((.05,) * 3, c=(-.06, -.24, .08), sub=2), gl, g); s.eyes.append((e, g))
        s.mouth = obj('boca', sph((.22, .12, .22)), blk, s.root, (0, -1.38, .88)); s.puff = [obj('humo', sph((.5,) * 3, sub=3, n=.25, ns=2.2, seed=i), cot, s.root) for i in range(14)]

    def pose(s, f, hot, look, eye, mouth, rot=(0, 0, 0), sq=1., lid=(0, 0), jet=0.):
        s.root.scale = (1 / sq ** .5, 1 / sq ** .5, sq); s.root.rotation_euler = rot; s.lid.location = (0, 0, 2.42 + lid[0]); s.lid.rotation_euler = (lid[1], lid[1] * .7, 0)
        for e, g in s.eyes: e.scale = (eye,) * 3; g.location = (.10 * look[0], 0, .12 * look[1])
        s.mouth.scale = (mouth[0], 1, mouth[1])
        for i, p in enumerate(s.puff):
            if i < 7: u = ((f * .09 + i / 7) % 1); p.location = (2.6 + .9 * u + .15 * sin(i * 9), .1 * sin(i * 5), 2.5 + 2.4 * u); k = hot * sin(pi * min(1, u * 1.1)) * (.5 + .7 * u)
            else: u = ((f * .17 + i / 7) % 1); p.location = (.35 * sin(i * 7.3), .3 * cos(i * 4.1), 2.3 + u * (1 + 5 * jet)); k = jet * sin(pi * min(1, u * .9 + .08)) * (.8 + .8 * u)
            p.scale = (max(.001, k),) * 3; p.hide_render = k < .03 or s.root.hide_render


A = Deer(-1, (.40, .25, .13), (.52, .34, .19), (.06, .30, .31)); B = Deer(1, (.30, .25, .22), (.40, .34, .30), (.66, .40, .03)); T = Teapot(); S.add(A.root, B.root, T.root)
TP = V((0, .1, -11.)); G = []
for x, sd in ((-5.5, 2), (5.5, 7)):
    o = S.pillar((x, .2, 0), 3.1, 24, sd, 420, .42, lambda c: math.hypot(c.x * .55, c.y * 1.3) > 1.3); bpy.context.view_layer.update(); g = o.ray_cast(V((0, 0, 9)), V((0, 0, -1))); o.location.z -= (g[1].z if g[0] else 0) - .05
o = S.pillar(TP, 2.5, 15, 5, 320, .42, lambda c: math.hypot(c.x, c.y) > 1.9); bpy.context.view_layer.update(); g = o.ray_cast(V((0, -.5, 9)), V((0, 0, -1))); T.root.location = TP + V((0, 0, (g[1].z if g[0] else 0) - .05)); S.canyon(6, 12)
BX = 5.05; HX = 2.35; HZ = 4.25; CX = .85; CZ = 4.55                                    # cuerpo, cabeza en reposo, contacto de Pip
LIDZ = T.root.location.z + 2.42 + .88; NEST = V((0, -.05, 5.62))
side = lambda i: -1 if i % 2 == 0 else 1
hit = lambda i: V((side(i) * CX, -.05, CZ))


def pip_at(f):
    if f < HITS[-1]:
        i = max(k for k, t in enumerate(HITS) if t <= f); return arc(f, HITS[i], hit(i), HITS[i + 1], hit(i + 1), .035 * (HITS[i + 1] - HITS[i]) ** 2 * .9 + .25), 1
    if f < 62: return arc(f, 43, hit(7), 62, V((0, -.05, 4.3)), 3.1), 1                  # globo alto: los dos ceden el paso
    if f < 74: u = (f - 62) / 12; return V((0, -.05, 4.3 + (LIDZ - 4.3) * (.45 * u + .55 * u * u))), 1
    if f < 104: j = K(f, (80, 0), (92, .5), (103, 1)); return V((.10 * sin(f * 1.1) * j, 0, LIDZ + K(f, (74, 0), (75, -.22), (77, .10), (79, 0)) + .24 * j * abs(sin(f * 1.9)))), 0
    if f < 114: return V((0, 0, LIDZ + 1.55 * (f - 104) + .03 * (f - 104) ** 2)), 1
    if f < 136: return NEST, 0
    if f < 156: return arc(f, 136, (0, -.05, 1.2), 156, NEST, 4.4), 1
    if f < 186:
        tug = .22 * (K(f, (170, 0), (172, 1), (175, 0)) - K(f, (175, 0), (177, 1), (180, 0))); return NEST + V((tug, 0, K(f, (156, 0), (157, -.28), (159, .1), (161, 0)))), 0
    return arc(f, 186, NEST, END, hit(0), 1.3), 1


def deer(D, f, p):
    sd = D.side; x, hx, hz, pt = BX, HX, HZ, .05; eye, closed, sm, dip = 1., False, .7, 0.; look = (max(-1, min(1, (p.x * -sd + 2.7) / 3 - .3)), max(-1, min(1, (p.z - hz) * .35)))
    mine = [t for i, t in enumerate(HITS) if side(i) == sd] + ([END] if sd < 0 else [])
    for t in mine:                                                                      # cabezazo cortés: recoge, golpea, saluda
        if t - 4 < f < t + 6: k = K(f, (t - 4, 0), (t - 2, -1), (t, .9), (t + 2, .35), (t + 6, 0)); hz += .32 * k; hx -= .14 * max(0, k); pt -= .42 * k
    if 43 <= f < 76:                                                                    # «usted primero»: reverencia con ojos cerrados
        k = K(f, (46, 0), (52, 1), (59, 1), (63, 0)); hx += .62 * k; hz -= 1.25 * k; pt += .55 * k; x += .5 * k; closed = .6 < k and f < 62; dip = .25 * k
        if f >= 60: q = K(f, (61, 0), (66, 1)); hx -= .53 * q; hz -= .7 * q; pt += .75 * q; eye = 1 + .35 * q; sm = .7 - 1.6 * q; look = (.2, -1)
    if 136 <= f < 186:
        look = (.3, 1 if f < 152 else .6); eye = 1.3 if f < 158 else 1.; q = K(f, (136, 0), (144, .15), (150, 1)); ck = K(f, (149, 0), (150, 1), (152, -.5), (155, 0)); hx += -.91 * q + .25 * ck; hz += -.55 * (1 - q) - .18 * q - .1 * ck; x -= .45 * q; pt += -.25 * (1 - q) + .22 * q; dip = .12 * q; sm = -.8 if f < 158 else .9
        if 162 <= f < 169: look = (.9, -.1)
        if 160 <= f < 162 or 165 <= f < 167: closed = True
        t = .22 * (K(f, (170, 0), (172, 1), (175, 0)) - K(f, (175, 0), (177, 1), (180, 0))); hx += sd * t; x += sd * t * .5; lg = K(f, (180, 0), (184, .35), (186, 1)); hx += .15 * lg; pt -= .1 * lg
    if f >= 186:
        q = K(f, (186, 1), (190, -.15), (194, 0)); hx += -.76 * q; x -= .45 * q; pt += .12 * q; hz += -.18 * q; eye = 1.15
    D.pose(sd * x, (sd * hx, hz), pt, look, eye, closed, sm, dip)


def pose(f):
    if 114 <= f < 136: return S.dice(f - 114)
    S.show('m'); p, air = pip_at(f); q, _ = pip_at(f + 1); v = q - p if f not in (113, END0) else V((0, 0, .5)); deer(A, f, p); deer(B, f, p)
    hot = K(f, (76, 0), (86, .5), (103, 1.1)); ld = K(f, (80, 0), (92, .12), (103, .24)) * abs(sin(f * 1.9)); jet = K(f, (102, 0), (105, 1), (114, 1))
    sq = 1 + K(f, (73, 0), (74, -.16), (76, .08), (79, 0)) + .03 * hot * sin(f * 2.6) + K(f, (99, 0), (102, -.17), (104, .2), (108, .04)); lk = (.4 * sin(f * .5), 1) if f < 80 or f > 103 else (K(f, (80, 0), (84, .9), (89, .9), (93, 0)), K(f, (80, 1), (84, .3), (89, .3), (93, 1)))
    T.pose(f, hot, lk, 1 + .25 * (f < 78 or f > 98), (1.3, 1.5) if 73 < f < 79 or f > 101 else (.55 + .5 * hot, .35 + .6 * hot), (.0, .035 * hot * sin(f * 2.3), 0), sq, (ld if f < 104 else min(4., (f - 104) * 1.1), .25 * ld * sin(f) * 3), jet)
    pip.crack(K(f, (156, 0), (164, .55), (172, 1)) if S.crack and f >= 156 else 0); ry = 0
    for i in range(7):
        if HITS[i] <= f < HITS[i + 1]: ry = -side(i) * 2 * pi * (f - HITS[i]) / (HITS[i + 1] - HITS[i]) * (1 if i < 4 else .5) + (0 if i < 4 else pi * ((i - 4) % 2) * -side(i))
    if 43 <= f < 62: ry = 2 * pi * (f - 43) / 19
    if 136 <= f < 156: ry = 2 * pi * (f - 136) / 20
    if f >= 186: ry = -2 * pi * (f - 186) / 12
    st = 1.1 if 64 <= f < 74 or 104 <= f < 114 else 1; pip.pose(p, (0, ry, 0), sq=st, glow=(1 + .28 * beat(f)) * (1.2 if air else 1))
    mid = V((0, 0, 4.55))
    if f < 62: t = mid.lerp(p, K(f, (0, .35), (43, .35), (52, .5), (62, .9))); d = K(f, (0, 14.5), (30, 16.5), (43, 16.5), (52, 20), (62, 16.5)); off = (K(f, (0, -1.2), (43, 1.2), (62, 0)), -d, K(f, (0, -.5), (43, -1.2), (62, 1.5)))
    elif f < 114: t = p.lerp(V((0, 0, LIDZ - .7)), K(f, (68, 0), (76, .75), (103, .7), (106, .15), (114, 0))); d = K(f, (62, 17), (74, 14), (92, 12), (103, 10), (113, 16)); off = (K(f, (62, 0), (74, 1.5), (103, -1)), -d, K(f, (62, 1.5), (70, 3.), (78, 1.2), (103, .6), (113, -3)))
    else: t = mid.lerp(p, .5 if f < 156 else K(f, (156, .5), (162, .8), (186, .6), (197, .35))); d = K(f, (136, 20), (150, 18), (164, 14), (180, 14.5), (197, 14.5)); off = (K(f, (136, 1.), (197, -1.2)), -d, K(f, (136, -2), (156, -.6), (180, .5), (197, -.5)))
    S.shot(t, off, f, fstop=4, focus=p, shake=.012 + .02 * (98 < f < 114))


if __name__ == '__main__': run(pose, END)
