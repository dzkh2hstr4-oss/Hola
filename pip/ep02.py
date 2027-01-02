"""Episodio 2: «Hiccups». Pulpo de lana con hipo, erizo. 197 fotogramas a 12 fps."""
from escena import *
END = 197; HIC = (-1, 14, 28, 70, 196)      # hipos del pulpo; el último enlaza con el fotograma 0
S = Plato(2); pip = S.pip


class Octopus:
    def __init__(s):
        w = mat('lana', (.25, .17, .34), (.33, .23, .42), scale=4, sheen=.7, bump=.35, bscale=20, weave=True); w2 = mat('lana2', (.45, .36, .50), sheen=.6, bump=.35, bscale=20, weave=True)
        hatm = mat('gorro', (.66, .36, .015), (.78, .47, .03), sheen=.5, bump=.5, bscale=18, weave=True); blk = mat('cuenta', (.005, .006, .007), rough=.07, bump=0, coat=1); wh = mat('bola', (.72, .69, .58), rough=.3, bump=0, coat=.4); gl = mat('brillo', (1, 1, 1), bump=0, emit=1.3)
        s.root = empty('pulpo'); s.head = empty('cabeza', parent=s.root)
        h = fuse('craneo', [dict(r=(1.45, 1.35, 1.35), c=(0, 0, .55)), dict(r=(1.15, 1.1, .8), c=(0, -.05, -.45))], .07, w, parent=s.head); fuzz(h, 7000, .06, w)
        s.cheek = [obj('moflete', sph((.62, .5, .5), sub=4), w2, s.head, (x * .72, -.88, -.22)) for x in (-1, 1)]
        s.eyes = []
        for x in (-1, 1):
            e = empty('ojo', (x * .58, -1.08, .68), s.head); obj('b', sph((.40, .34, .44)), wh, e); g = empty('p', parent=e); obj('pu', sph((.20, .10, .23), c=(0, -.30, 0)), blk, g); obj('d', sph((.06,) * 3, c=(-.07, -.39, .09), sub=2), gl, g); s.eyes.append((e, g))
        s.mouth = obj('boca', sph((.26, .14, .26)), blk, s.head, (0, -1.16, -.22)); s.smile = Tube('sonrisa', 12, .04, blk, s.head)
        s.tip = [Tube(f't{i}', 18, lambda t: .33 * (1 - t) + .13, w, s.root) for i in range(8)]
        s.hat = empty('gorro'); import bmesh
        me = sph((.98, .98, 1.0), sub=5); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(me); bm.free()
        obj('copa', me, hatm, s.hat); br = Tube('vuelta', 33, .17, hatm, s.hat); br.set([V((cos(a) * .97, sin(a) * .97, .03)) for a in (i / 32 * 2 * pi for i in range(33))]); pm = obj('pompon', sph((.27,) * 3), hatm, s.hat, (0, 0, 1.15)); fuzz(pm, 1500, .09, hatm)

    def pose(s, f, hic, look, grabs, puff=0., mouth=(0, 0), smile=0., eye=1., lift=0., cover=0., lean=0.):
        q = 1 + .34 * hic; s.root.location = (0, 0, lift); s.head.location = (0, 0, 1.25 + .35 * hic); s.head.scale = (1 / q ** .5 * (1 + .16 * puff), 1 / q ** .5 * (1 + .12 * puff), q * (1 + .05 * puff)); s.head.rotation_euler = (0, lean, 0)
        for i, x in enumerate((-1, 1)):
            s.cheek[i].scale = [.75 + .62 * puff] * 3; s.cheek[i].location = (x * (.72 + .28 * puff), -.88 - .1 * puff, -.22); e, g = s.eyes[i]; e.scale = (eye, 1, eye); g.rotation_euler = (look[1], 0, look[0])
        s.mouth.scale = (max(.01, mouth[0]), 1 if mouth[0] > .05 else .01, max(.01, mouth[1])); s.smile.o.hide_render = mouth[0] > .05 or cover > .5
        s.smile.set([V((a * .34, -1.19 + .1 * a * a, -.25 + smile * (.2 * a * a - .08))) for a in (k / 5.5 - 1 for k in range(12))])
        for i, tb in enumerate(s.tip):
            a = (i + .5) / 8 * 2 * pi - pi / 2; d = V((cos(a), sin(a), 0)); b = d * .75 + V((0, 0, .55)); wv = .12 * sin(f * .5 + i * 1.7)
            rest = [b + d * (1.9 * t) + V((-d.y, d.x, 0)) * (.5 * t * t + wv * t) + V((0, 0, -.42 * sin(min(1, t * 1.6) * pi / 2) + .95 * max(0, t - .62) ** 1.3 * 2 + hic * .5 * t)) for t in (k / 17 for k in range(18))]
            if i in grabs:
                P, amt = grabs[i]; P = V(P) - V((0, 0, lift)); mid = (b + P) / 2 + d * .9 + V((0, 0, .35)); pts = []
                for k in range(18): t = k / 17; c = b * (1 - t) ** 2 + mid * 2 * t * (1 - t) + P * t * t; pts.append(rest[k].lerp(c, amt))
                rest = pts
            tb.set(rest)


class Hedgehog:
    """Origen en el centro del cuerpo. Mira a -Y."""
    def __init__(s):
        fel = mat('panza', (.55, .47, .34), (.64, .56, .42), scale=6, sheen=.8, bump=.4, bscale=30); blk = mat('cuenta3', (.005, .006, .007), rough=.07, bump=0, coat=1); gl = mat('brillo3', (1, 1, 1), bump=0, emit=1.3); pu = mat('pua', (.10, .07, .05), (.42, .34, .22), scale=2.5, bump=0, rough=.6)
        s.root = empty('erizo'); s.root.rotation_mode = 'QUATERNION'; b = obj('cuerpo', sph((.95, .85, 1.0)), fel, s.root); fuzz(b, 4500, .05, fel); back = obj('lomo', sph((1.04, .92, 1.09), c=(0, .14, .05)), pu, s.root)
        import bmesh
        bm = bmesh.new(); R = random.Random(2)
        for i in range(620):
            z = 1 - 2 * (i + .5) / 620; a = i * 2.39996; d = V(((1 - z * z) ** .5 * cos(a), (1 - z * z) ** .5 * sin(a), z))
            if d.y < -.12 + .35 * max(0, d.z) * 0 and not (d.z > .55 and d.y > -.55): continue
            p = V((d.x * 1.0, d.y * .9 + .14, d.z * 1.05 + .05)); dr = (d + V((R.uniform(-.25, .25), .25, R.uniform(-.1, .35)))).normalized(); u = dr.orthogonal().normalized(); v = dr.cross(u)
            c = [bm.verts.new(p + u * .055 * cos(k * 1.5708) + v * .055 * sin(k * 1.5708)) for k in range(4)]; t = bm.verts.new(p + dr * R.uniform(.42, .6)); [bm.faces.new((c[k], c[(k + 1) % 4], t)) for k in range(4)]
        me = bpy.data.meshes.new('puas'); bm.to_mesh(me); bm.free(); obj('puas', me, pu, s.root, smooth=False)
        s.face = empty('cara', (0, -.62, .42), s.root); sn = fuse('morro', [dict(r=(.52, .42, .44)), dict(r=(.24, .48, .22), c=(0, -.36, -.08))], .04, fel, parent=s.face); fuzz(sn, 2600, .04, fel, 3)
        obj('nariz', sph((.12, .1, .1), sub=3), blk, s.face, (0, -.84, -.02)); s.eyes = []
        for x in (-1, 1):
            g = empty('oj', (x * .24, -.34, .17), s.face); obj('o', sph((.115, .08, .14)), blk, g); obj('b', sph((.035,) * 3, c=(-.035, -.07, .05), sub=2), gl, g); s.eyes.append(g); obj('oreja', sph((.16, .07, .16), sub=3), fel, s.face, (x * .45, .02, .38))
        s.arms = [Tube('brz', 10, .13, fel, s.root) for _ in '12']; s.hand = [obj('mn', sph((.17,) * 3, sub=3), fel, s.root) for _ in '12']; s.feet = [obj('pie', sph((.2, .3, .14), sub=3), fel, s.root) for _ in '12']; s.mouth = Tube('bc', 8, .03, blk, s.face)

    def pose(s, loc, q, hands, eye=1., sq=1., smile=0., face=(0, 0, 0), feet=0.):
        s.root.location = loc; s.root.rotation_quaternion = q; s.root.scale = (1 / sq ** .5, 1 / sq ** .5, sq) if abs(q.x) < .3 else (1 / sq ** .5, sq, 1 / sq ** .5)
        s.face.rotation_euler = face; s.mouth.set([V((a * .14, -.66 + .05 * a * a, -.24 + smile * .08 * a * a)) for a in (k / 3.5 - 1 for k in range(8))])
        for i, x in enumerate((-1, 1)):
            s.eyes[i].scale = (eye,) * 3 if eye > .5 else (1.1, 1, eye + .1); a = V((x * .72, -.42, .05)); h = V((x * hands[0], hands[1], hands[2])); s.arms[i].set((a, (a + h) / 2 + V((x * .25, -.1, -.1)), h)); s.hand[i].location = h; s.feet[i].location = (x * .42, -.55 - .25 * feet, -.92 + .1 * feet)


O = Octopus(); H = Hedgehog(); S.add(O.root, O.hat, H.root)
HP = V((9.5, 1.0, -2.2))                                                             # cima del erizo
a = S.pillar((0, .2, .18), 3.1, 15, 2, 420, .42, lambda c: math.hypot(c.x, c.y) > 2.2); b = S.pillar(HP, 2.5, 15, 5, 380, .42, lambda c: math.hypot(c.x, c.y) > 1.5); S.canyon(4, 11)
bpy.context.view_layer.update()
g = b.ray_cast(V((0, 0, 9)), V((0, 0, -1))); HZ = HP + V((0, 0, g[1].z if g[0] else 0)); g = a.ray_cast(V((0, -1.3, 9)), V((0, 0, -1))); a.location.z -= (g[1].z + .18) if g[0] else 0
HEAD = V((0, -.15, 3.72)); CATCH = V((0, -2.15, 1.75)); BELLY = HZ + V((0, -.1, 1.72))


def pip_at(f):
    """Trayectoria de Pip: (posición, en_el_aire)."""
    L1, L2 = V((-2.2, -1.5, 3.1)), V((2.5, -1.4, 2.5))
    if f < 10: return arc(f, -1, CATCH, 10, L1, 2.6), 1
    if f < 14: return L1 + V((0, 0, K(f, (10, 0), (11, -.4), (13, .05), (14, 0)))), 0
    if f < 24: return arc(f, 14, L1, 24, L2, 2.9), 1
    if f < 28: return L2 + V((0, 0, K(f, (24, 0), (25, -.4), (27, .05), (28, 0)))), 0
    if f < 38: return arc(f, 28, L2, 38, HEAD, 3.), 1
    if f < 70: return HEAD + V((.07 * sin(f * .9) * K(f, (40, 1), (52, .3), (70, 1.3)), 0, K(f, (38, 0), (39, -.2), (41, 0)) + .24 * K(f, (46, 0), (62, 1)))), 0
    if f < 98: return arc(f, 70, HEAD + V((0, 0, 1.5)), 98, BELLY, 5.2), 1
    if f < 106: return arc(f, 98, BELLY, 106, BELLY, .95), 1
    if f < 127: return BELLY + V((0, 0, K(f, (106, 0), (107, -.15), (109, 0)) + .05 * sin(f * .5))), 0
    if f < 136: return BELLY + V((-.5 * (f - 127), 0, 1.25 * (f - 127) - .03 * (f - 127) ** 2)), 1
    if f < 168: return CATCH + V((.17 * (168 - f), 0, .95 * (168 - f) + .02 * (168 - f) ** 2)), 1
    if f < 196: return CATCH + V((0, 0, K(f, (168, 0), (169, -.5), (172, .08), (174, 0)) + .05 * sin(f * .45))), 0
    return CATCH, 0


def pose(f):
    if 136 <= f < 158: return S.dice(f - 136)
    S.show('m'); p, air = pip_at(f); v = pip_at(f + 1)[0] - p if f not in (135, 157) else V((0, 0, 1))
    # --- hipo: estirón y rebote
    hic = 0
    for t, g in zip(HIC, (1, 1, 1, 1.9, 1)):
        hic += g * K(f, (t - 3, 0), (t - 1, -.38), (t, 1), (t + 2, .75), (t + 4, -.3), (t + 7, .1), (t + 9, 0)) if t - 3 < f < t + 9 else 0
    puff = K(f, (41, 0), (47, .8), (60, 1.15), (68, 1.5), (70, 0)); tr = .035 * sin(f * 2.7) * K(f, (52, 0), (68, 1.6), (70, 0))
    mouth = max(0, K(f, (69, 0), (70, 1.9), (76, .8), (84, 0))) if 69 <= f < 84 else (1.2 if any(0 <= f - t < 4 for t in HIC) else 0) or (.55 if 158 <= f < 168 else 0) or (.8 * K(f, (186, 0), (190, 1)) if f >= 186 else 0)
    dr = p - V((0, -1, 1.9)); lk = (math.atan2(dr.x, 3.2) * .9, -max(-.5, min(.75, (p.z - 2.2) * .28))) if not 44 <= f < 70 else (K(f, (48, 0), (52, -.5), (57, -.5), (60, .6), (70, .6)), -.45 * K(f, (60, 1), (64, 0)))
    gr = {}
    def grab(i, P, a, b, c, d): k = K(f, (a, 0), (b, 1), (c, 1), (d, 0)); gr[i] = (P, k) if k > .01 else gr.get(i, (P, 0))
    und = lambda x=0: p + V((x, .1, -.72))
    if f < 20: grab(6, V((-2.2, -1.5, 2.4)) if f < 8 else und(.05), 0, 7, 14, 19); grab(0, V((.9, -2.3, 2.6)), -5, -1, 3, 10)
    elif f < 34: grab(1, V((2.5, -1.4, 1.8)) if f < 22 else und(-.05), 14, 21, 28, 33)
    if 8 < f < 24: grab(1, V((2.5, -1.4, 1.8)) if f < 22 else und(-.05), 13, 21, 28, 33)
    if 42 <= f < 76:
        for i, x in ((0, .22), (7, -.22)): grab(i, V((x, -1.72 - .15 * puff, 1.02 + tr)), 44, 49, 69, 72)
    if f >= 158 or f < 1:
        for i, x in ((0, .36), (7, -.36)): gr[i] = ((p if f >= 166 or f < 1 else V((0, -2.15, 2.6 + (168 - f) * .05))) + V((x, .15, -.52)), 1 if f >= 158 else .8)
    relief = K(f, (170, 0), (175, 1), (184, 1), (187, 0)) if f > 168 else 0
    O.pose(f, hic, lk, gr, puff=puff + .3 * relief, mouth=(mouth, mouth * 1.1), smile=relief, eye=(1 + .25 * (mouth > 0)) * (1 - .25 * puff / 1.5) if relief < .7 else .8, lift=K(f, (70, 0), (72, 1.1), (76, 0)) + .25 * max(0, hic) * (f < 60), cover=K(f, (44, 0), (48, 1), (69, 1), (70, 0)), lean=tr)
    # --- gorro: salta con cada hipo; en el tercero acaba sobre Pip
    top = V((0, 0, 1.25 + .35 * hic + 1.55 * (1 + .34 * hic))); hl, hr, hs = top, (-.12, .12, 0), 1.
    for t in (-1, 14):
        if t <= f < t + 9: u = (f - t) / 9; hl = top.lerp(top, u) + V((.2 * sin(u * 6), 0, 1.25 * 4 * u * (1 - u))); hr = (-.12 + .5 * sin(u * 6), .5 * sin(u * 7), u * 2)
    if 28 <= f < 41: hl = arc(f, 28, V((0, 0, 3.2)), 41, HEAD + V((0, 0, .30)), 4.6); hr = (.5 * sin(f), (f - 41) * .48, 0); hs = K(f, (30, 1), (40, .62))
    elif 41 <= f < 70: hl = p + V((0, 0, .26)); hr = (-.1, .1 + tr, 0); hs = .62
    elif 70 <= f < 92: hl = arc(f, 70, HEAD, 92, V((0, 0, 2.9)), 5); hr = (f * .5, f * .3, 0); hs = K(f, (72, .62), (80, 1))
    O.hat.location = hl + V((0, 0, O.root.location.z if not (28 <= f < 92) else 0)); O.hat.rotation_euler = hr; O.hat.scale = (hs,) * 3
    # --- erizo
    I = Euler((0, 0, 0)).to_quaternion(); back = Euler((0, 0, 1.15)).to_quaternion() @ Euler((-pi / 2, 0, 0)).to_quaternion(); turn = Euler((0, 0, pi * .96)).to_quaternion(); base = HZ + V((0, 0, .98)); eye, sm, sq, hn, fc, ft = 1., .6, 1., (.75, -.75, -.1), (0, 0, 0), 0; q = Euler((0, 0, -.9)).to_quaternion(); loc = base
    if 70 <= f < 127 or 127 <= f < 136:
        look = K(f, (70, 0), (78, 1)); q = Euler((0, 0, -.9)).to_quaternion().slerp(I, look); fc = (-.5 * look, 0, 0); eye = 1 + .4 * look; hn = (.85, -.5, .1 + 1.05 * look); sm = -look
        if f >= 83: k = ease((f - 83) / 4); q = I.slerp(turn, k); loc = base + V((.05 * sin(f * 3), 0, -.1 * k)); sq = 1 - .1 * k
        if f >= 91: k = ease((f - 91) / 5); q = turn.slerp(back, k); loc = base + V((0, 0, 1.1 * 4 * k * (1 - k) * .6)); hn = (.8, -.9, .3); ft = 1; eye = 1.4; fc = (-.2, 0, 0)
        if f >= 98:
            dip = K(f, (98, 1), (100, -.35), (102, .1), (104, 0), (106, .6), (108, -.1), (110, 0)); q = back; loc = base - V((0, 0, .12 * max(0, dip))); sq = 1 - .22 * dip; cm = K(f, (107, 0), (112, 1), (119, 1), (122, 0)); hn = (.55 - .05 * cm, -1.3, .1); sm = cm; eye = 1.3 - .3 * cm if cm < .8 else .1; fc = (-.35, 0, 0)
            if f >= 124: k = K(f, (124, 0), (126, -1), (127, 1.6), (129, .5), (133, 0)); sq = 1 + .3 * k; loc = base + V((0, 0, .25 * max(0, k))); eye = 1.5; sm = -1; hn = (.95, -1.1, .3)
    H.pose(loc, q, hn, eye, sq, sm, fc, ft)
    # --- Pip
    pip.crack(K(f, (168, 0), (176, .55), (184, 1)) if S.crack and f >= 168 else 0)
    st = min(1.12, 1 + .02 * v.length) if air else 1; rot = (0, 0, 0)
    for a0, b0, n in ((-1, 10, 1), (14, 24, -1), (28, 38, 1), (70, 98, 2), (98, 106, 0), (127, 140, .5), (158, 168, 0)):
        if a0 <= f < b0: t = (f - a0) / (b0 - a0); rot = (0, 2 * pi * n * t, 0)
    if 98 <= f < 127: rot = (0, .12 * sin(f * .5), 0)
    pip.pose(p, rot, sq=st if air and v.normalized().z ** 2 > .6 and abs(rot[1]) < .3 else 1, glow=(1 + .28 * beat(f)) * (1.2 if air else 1))
    # --- cámara: manda Pip, pero el pulpo no sale de cuadro
    if f < 70: T = V((0, -1, 2.9)).lerp(p, K(f, (0, .72), (40, .72), (44, .85))); d = K(f, (0, 13.5), (10, 15), (36, 15.5), (44, 13), (68, 9.8)); off = (K(f, (0, -1.5), (40, 1.5), (68, 0)), -d, K(f, (0, -.6), (40, 1.), (68, .3)))
    elif f < 98: T = p.lerp(V((0, 0, 3.4)), K(f, (70, .3), (76, 0))) if f < 77 else p.lerp(BELLY + V((0, 0, .6)), K(f, (77, .0), (84, .5), (93, .5), (98, .4))); d = K(f, (70, 15), (80, 18), (92, 17), (98, 11)); off = (K(f, (70, 0), (84, -3), (98, -1.5)), -d, K(f, (70, -1), (82, 2.5), (98, 1.6)))
    elif f < 136: T = BELLY.lerp(p, .8) if f >= 127 else p.lerp(BELLY, .4); off = (-1.5, -K(f, (98, 11), (118, 8.2), (127, 9), (136, 13)), K(f, (98, 1.6), (127, 1.8), (136, -2)))
    else: T = p if f < 168 else p.lerp(CATCH, .6); T = T + V((0, 0, -.0)); d = K(f, (158, 15), (168, 13), (184, 10), (196, 13.5)); off = (K(f, (158, 1.5), (196, -1.5)), -d, K(f, (158, 2), (168, .8), (196, -.6)))
    if f >= 190 or f < 1: T = p.lerp(V((0, -1, 2.9)).lerp(p, .72), K(f, (190, 0), (196, 1)) if f >= 190 else 1)
    S.shot(T, off, f, fstop=4 if f < 98 else 3, focus=p, shake=.012 + .03 * max(0, hic))


if __name__ == '__main__': run(pose, END)
