"""Gigante, ratón, caracol y dado."""
from modelos import *
import modelos as M


def tuft(seed):
    import bmesh
    R = random.Random(seed); bm = bmesh.new()
    for _ in range(26):
        d = V((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(.6, .6)))).normalized(); ln = R.uniform(.7, 1.15); s = d.orthogonal().normalized(); t = d.cross(s)
        b = V((R.uniform(-.3, .3), R.uniform(-.3, .3), 0)); w = .07
        a = [bm.verts.new(b + s * w * math.cos(k * 2.094) + t * w * math.sin(k * 2.094)) for k in range(3)]; top = bm.verts.new(b + d * ln + V((R.uniform(-.15, .15), 0, 0)))
        for k in range(3): bm.faces.new((a[k], a[(k + 1) % 3], top))
    me = bpy.data.meshes.new('mata'); bm.to_mesh(me); bm.free(); return me


class Moss:
    def __init__(s):
        cs = [((.10, .17, .045), (.20, .27, .07)), ((.16, .22, .06), (.30, .33, .10)), ((.06, .13, .06), (.13, .20, .08))]
        s.t = []
        for i in range(6):
            me = tuft(i); me.materials.append(mat(f'musgo{i}', *cs[i % 3], scale=1, bump=0, sheen=.4)); s.t.append(me)

    def put(s, parent, p, nrm, size, R):
        o = obj('m', R.choice(s.t), None, parent, p, smooth=False); o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = nrm.to_track_quat('Z', 'Y') @ Euler((0, 0, R.uniform(0, 6.28))).to_quaternion(); o.scale = [size * R.uniform(.7, 1.3)] * 3

    def cover(s, o, count, size, up=.45, seed=0, thr=.0, ok=None):
        R = random.Random(seed); ps = [p for p in o.data.polygons if p.normal.z > up and noise.noise(p.center * .6 + V((seed, 0, 0))) > thr and (not ok or ok(p.center))]
        if not ps: return
        w = [p.area for p in ps]
        for p in R.choices(ps, w, k=count): s.put(o, p.center, p.normal, size, R)


class Giant:
    """Cara mirando a -Y. Pip se apoya en la punta de la nariz."""
    def __init__(s, moss):
        stone = mat('piedra', (.13, .185, .18), (.27, .32, .29), scale=.9, bump=.55, bscale=3.2)
        dark = mat('hueco', (.012, .02, .02), bump=0)
        s.root = empty('gigante')
        S = dict
        s.head = fuse('cabeza', [S(r=(6, 5, 6.6), c=(0, 0, 1.6)), S(r=(2.1, 2.7, 1.75), c=(0, -6, 0)), S(r=(1.25, 1.7, 2.6), c=(0, -4.5, 1.9)),
            S(r=(1.25, 1.5, 1.05), c=(-1.55, -5.6, -.45)), S(r=(1.25, 1.5, 1.05), c=(1.55, -5.6, -.45)),
            S(r=(2.1, 1.5, 1.5), c=(-3.5, -3.9, -1.)), S(r=(2.1, 1.5, 1.5), c=(3.5, -3.9, -1.)),
            S(r=(2.9, 1.2, .8), c=(0, -4.75, -2.35)), S(r=(1.1, 1.6, 2.1), c=(-6.1, .6, .8)), S(r=(1.1, 1.6, 2.1), c=(6.1, .6, .8))],
            .13, stone, n=.16, ns=.9, parent=s.root)
        s.jaw = fuse('mandibula', [S(r=(4.6, 4.0, 2.2), c=(0, .2, -1.2)), S(r=(2.5, 1.15, .7), c=(0, -4.1, -.1)), S(r=(2.1, 1.5, 1.4), c=(0, -3.3, -1.7))],
            .14, stone, n=.15, ns=.9, parent=s.root, loc=(0, 0, -3.3), seed=2)
        obj('boca', sph((3.3, 3.6, 2.2)), dark, s.root, (0, -.7, -3.3))
        for x in (-1, 1): obj('fosa', sph((.55, .45, .5), c=(0, 0, 0)), dark, s.root, (x * .85, -7.55, -1.0))
        s.brow, s.eye, s.lid, s.iris = [], [], [], []
        white = mat('ojo', (.62, .60, .50), (.52, .50, .40), rough=.25, bump=0, coat=.5); iri = mat('iris', (.02, .17, .17), (.07, .33, .28), scale=9, rough=.2, bump=0, coat=1)
        blk = mat('negro', (.004, .006, .006), rough=.08, bump=0, coat=1)
        for x in (-1, 1):
            e = empty('ojo', (x * 2.75, -3.95, 1.95), s.root); ball = obj('globo', sph((1.2,) * 3), white, e)
            g = empty('mirada', parent=e); obj('iris', sph((.66, .22, .66), c=(0, -1.07, 0)), iri, g); obj('pupila', sph((.34, .16, .36), c=(0, -1.22, 0)), blk, g)
            s.iris.append(obj('destello', sph((.1, .05, .1), c=(-.2, -1.36, .24), sub=2), mat('dest', (1, 1, 1), bump=0, emit=1.5), g))
            l = sph((1.42, 1.42, 1.42), sub=5, n=.045, ns=3, seed=x + 3)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(l); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -.45), plane_no=(0, 0, -1), clear_outer=True); bm.to_mesh(l); bm.free()
            lid = obj('parpado', l, stone, e); low = obj('ojera', sph((1.5, 1.3, .62), sub=4, n=.05, seed=5), stone, e, (0, -.25, -.98))
            b = obj('ceja', sph((1.95, .95, .62), sub=4, n=.12, ns=1.6, seed=x + 8), stone, s.root, (x * 2.8, -4.75, 3.75))
            R = random.Random(int(x + 5))
            for _ in range(95):
                a = R.uniform(-1, 1); q = V((a * 1.85, -.35 + R.uniform(-.5, .35), .42 * (1 - a * a) + R.uniform(0, .2))); moss.put(b, q, V((a * .5, -.7, .7)).normalized(), .4, R)
            s.brow.append(b); s.eye.append(g); s.lid.append(lid)
        moss.cover(s.head, 900, .42, up=.42, thr=-.12, ok=lambda c: c.z > 4.2 or abs(c.x) > 5)
        moss.cover(s.head, 90, .24, up=.5, thr=.12, seed=3, ok=lambda c: c.z < 1 and abs(c.x) > 2.2)
        s.sh = fuse('hombros', [S(r=(13, 6, 5), c=(0, 3, -11)), S(r=(5, 5, 4.6), c=(-10, 1, -10.5)), S(r=(5, 5, 4.6), c=(10, 1, -10.5)), S(r=(4, 4, 4), c=(0, 2.5, -6.5))], .35, stone, n=.4, ns=.4, seed=6)
        moss.cover(s.sh, 800, .6, up=.5, thr=-.05, seed=5)
        # mano, palma hacia arriba
        s.hand = empty('mano')
        fuse('palma', [S(r=(1.9, 1.75, .75)), S(r=(1.3, 2.4, .95), c=(.3, 2.4, -.7), rot=(.35, 0, 0)), S(r=(.52, 1.25, .5), c=(-1.95, -.35, .55), rot=(.3, -.3, .7)), S(r=(.44, .7, .42), c=(-2.45, -1.2, 1.15), rot=(.8, 0, .4))]
            + [S(r=(.47, 1.15, .45), c=(x, -1.95 - .25 * (1 - abs(x) / 1.5), .2), rot=(-.25, 0, -x * .08)) for x in (-1.3, -.42, .46, 1.32)]
            + [S(r=(.43, .8, .42), c=(x * 1.02, -2.95 - .3 * (1 - abs(x) / 1.5), .85), rot=(-.95, 0, 0)) for x in (-1.3, -.42, .46, 1.32)], .07, stone, n=.06, ns=1.4, smooth=3, parent=s.hand, seed=9)
        s.all = [s.root, s.sh, s.hand]

    def pose(s, tilt=0., z=0., y=0., jaw=0., lids=(0, 0), brows=(0, 0), look=(0, 0), squint=0.):
        s.root.rotation_euler = (tilt, 0, 0); s.root.location = (0, y, z)
        s.jaw.location = (0, .25 * jaw, -3.3 - 1.9 * jaw); s.jaw.rotation_euler = (.16 * jaw, 0, 0)
        for i, x in enumerate((-1, 1)):
            s.lid[i].rotation_euler = (-1.25 * lids[i] , 0, 0)
            for q in s.eye[i].children: q.hide_render = lids[i] < .06
            s.iris[i].hide_render = lids[i] < .22
            s.brow[i].location = (x * (2.8 - .25 * squint), -4.75, 3.75 + brows[i] - .45 * squint); s.brow[i].rotation_euler = (0, x * (.10 - .32 * squint + .2 * brows[i]), 0)
            s.eye[i].rotation_euler = (look[1], 0, look[0])


class Mouse:
    """Origen entre los pies. Mira a -Y."""
    def __init__(s):
        fel = mat('fieltro', (.50, .40, .26), (.60, .49, .33), scale=6, sheen=.8, bump=.5, bscale=30)
        inn = mat('oreja', (.42, .30, .25), sheen=.6, bscale=30); blk = mat('cuenta', (.005, .006, .007), rough=.07, bump=0, coat=1)
        wool = mat('bufanda', (.66, .36, .015), (.78, .47, .03), sheen=.5, bump=.35, bscale=26, weave=True); wht = mat('brillo', (1, 1, 1), bump=0, emit=1.3)
        s.root = empty('raton'); s.root.rotation_mode = 'QUATERNION'
        s.body = obj('cuerpo', sph((.50, .45, .62), c=(0, 0, 0)), fel, s.root, (0, 0, .78)); s.head = empty('cab', (0, -.03, 1.42), s.root)
        h = fuse('craneo', [dict(r=(.54, .48, .47), c=(0, 0, .22)), dict(r=(.25, .36, .22), c=(0, -.42, .10))], .035, fel, parent=s.head)
        obj('nariz', sph((.085, .07, .065), sub=3), blk, s.head, (0, -.79, .15)); s.ears = []; s.eyes = []
        for x in (-1, 1):
            e = empty('orj', (x * .40, .08, .55), s.head); obj('o1', sph((.36, .08, .38), c=(0, 0, .24)), fel, e); obj('o2', sph((.26, .05, .28), c=(0, -.065, .24)), inn, e); fuzz(e.children[0], 1600, .045, fel); s.ears.append(e)
            g = empty('oj', (x * .235, -.43, .30), s.head); obj('ojo', sph((.10, .07, .12)), blk, g); obj('b', sph((.03, .02, .03), c=(-.03, -.066, .045), sub=2), wht, g); s.eyes.append(g)
        fuzz(s.body, 6500, .06, fel); fuzz(h, 7000, .055, fel, 2)
        s.scarf = Tube('buf', 25, .135, wool, s.root); s.end = Tube('buf2', 10, lambda t: .11 + .03 * t, wool, s.root)
        s.arms = [Tube('brazo', 10, lambda t: .10 if t < .8 else .125, fel, s.root) for _ in '12']; s.legs = [Tube('pierna', 8, .11, fel, s.root) for _ in '12']
        s.mano = [obj('mano_r', sph((.155, .15, .15), sub=3), fel, s.root) for _ in '12']
        s.feet = [obj('pie', sph((.15, .25, .09), sub=3), fel, s.root) for _ in '12']
        s.tail = Tube('cola', 16, lambda t: .055 * (1 - .7 * t), inn, s.root)
        s.scarf.set([V((math.sin(a) * .40, math.cos(a) * .37, 1.24 + .03 * math.sin(3 * a))) for a in (i / 24 * 6.3 for i in range(25))])

    def pose(s, loc, rot=(0, 0, 0), hands=None, head=(0, 0, 0), eyes=1., ears=0., sq=1., feet=None, wind=(0, 0, 0), look=(0, 0), t=0):
        q = Euler(rot).to_quaternion(); s.root.location = loc; s.root.rotation_quaternion = q; s.root.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        inv = Matrix.LocRotScale(V(loc), q, s.root.scale).inverted(); s.head.rotation_euler = head
        for i, x in enumerate((-1, 1)):
            s.ears[i].rotation_euler = (-.5 * ears, x * (.25 + .5 * ears), 0); s.eyes[i].scale = (eyes,) * 3 if eyes > .6 else (1.1, 1.15, eyes + .06); s.eyes[i].rotation_euler = (look[1], 0, look[0])
            a = V((x * .42, -.10, 1.02)); h = inv @ V(hands[i]) if hands else V((x * .62, -.25, .6))
            if (h - a).length > 1.75: h = a + (h - a).normalized() * 1.75
            mid = (a + h) / 2 + V((x * .22, .05, -.16)); s.arms[i].set((a, mid, h)); s.mano[i].location = h
            ft = V(feet[i]) if feet else V((x * .24, -.10, .08)); s.feet[i].location = ft; s.legs[i].set((V((x * .22, 0, .42)), V((x * .28, -.06, .25)), ft + V((0, .06, .02))))
        w = V(wind); s.tail.set((V((0, .38, .45)), V((.3, 1.0, .25)) + w * .5, V((.75 + .15 * math.sin(t * .5), 1.0, .85)) + w))
        s.end.set((V((.22, -.36, 1.2)), V((.34, -.52, .95)) + w * .3, V((.30, -.50, .66)) + w * .8))


class Snail:
    def __init__(s, moss):
        sk = mat('babosa', (.47, .42, .28), (.57, .52, .36), scale=3, rough=.45, bump=.3, bscale=14, coat=.25, sheen=.3)
        shl = mat('concha', (.08, .22, .24), (.20, .37, .35), scale=2.2, rough=.4, bump=.4, bscale=9, coat=.4); blk = mat('cuenta2', (.005, .006, .007), rough=.07, bump=0, coat=1); wht = mat('bola', (.72, .69, .58), rough=.3, bump=0, coat=.4)
        s.root = empty('caracol'); S = dict
        fuse('cuerpo', [S(r=(.75, 2.5, .42), c=(0, .9, .32)), S(r=(.62, .8, .9), c=(0, -1.0, .95), rot=(.25, 0, 0)), S(r=(.66, .62, .62), c=(0, -1.35, 1.65)), S(r=(.35, 1.3, .2), c=(0, 3.1, .18))], .06, sk, n=.02, ns=2, smooth=6, parent=s.root)
        n = 110; pts = []; T = Tube('espiral', n, 1, shl, s.root)
        for i in range(n):
            u = i / (n - 1); a = u * 4.6 * math.pi; r = 1.25 * (1 - u) ** .85 + .02
            p = V(((.0 + .55 * u), 1.25 + r * math.cos(a + 2.6), 1.75 + r * math.sin(a + 2.6))); T.sp.points[i].co = (*p, 1); T.sp.points[i].radius = .62 * (1 - u) ** .8 + .07
        obj('tapa', sph((.55, 1.0, 1.0)), shl, s.root, (-.05, 1.25, 1.75))
        s.st = [Tube('antena', 12, lambda t: .16 - .06 * t, sk, s.root) for _ in '12']; s.eyes = []
        for x in (-1, 1):
            e = empty('ojo', parent=s.root); obj('bola', sph((.33,) * 3), wht, e); g = empty('pup', parent=e); obj('p', sph((.17, .09, .19), c=(0, -.28, 0)), blk, g); obj('d', sph((.045,) * 3, c=(-.05, -.37, .07), sub=2), mat('d2', (1, 1, 1), bump=0, emit=1.3), g); s.eyes.append((e, g))
        s.mouth = Tube('sonrisa', 12, .035, blk, s.root)

    def pose(s, eyes, look, smile=0., blink=1.):
        for i, x in enumerate((-1, 1)):
            p = V(eyes[i]); s.st[i].set((V((x * .25, -1.35, 2.05)), V((x * .45, -1.2, 2.6)), p)); e, g = s.eyes[i]; e.location = p; e.scale = (1, 1, blink); g.rotation_euler = look[i]
        s.mouth.set([V((a * .3, -1.955 + .22 * a * a * .5, 1.56 + smile * (.13 * a * a - .05))) for a in (k / 5.5 - 1 for k in range(12))])


class Die:
    def __init__(s):
        s.o = obj('dado', box((1.6,) * 3, .22, 6), mat('hueso', (.62, .55, .40), (.70, .64, .50), scale=5, rough=.4, bump=.12, fog=False, coat=.2)); s.o.rotation_mode = 'QUATERNION'
        ink = mat('tinta', (.01, .05, .055), rough=.5, bump=0, fog=False); q = .42
        L = {1: [(0, 0)], 2: [(-q, -q), (q, q)], 3: [(-q, -q), (0, 0), (q, q)], 4: [(-q, -q), (q, q), (-q, q), (q, -q)], 5: [(-q, -q), (q, q), (-q, q), (q, -q), (0, 0)], 6: [(-q, -q), (-q, 0), (-q, q), (q, -q), (q, 0), (q, q)]}
        s.N = {1: V((0, 0, 1)), 6: V((0, 0, -1)), 2: V((0, -1, 0)), 5: V((0, 1, 0)), 3: V((1, 0, 0)), 4: V((-1, 0, 0))}
        for k, nrm in s.N.items():
            u = nrm.orthogonal().normalized(); v = nrm.cross(u)
            for a, b in L[k]:
                o = obj('punto', sph((.17, .17, .035), sub=3), ink, s.o, nrm * .80 + u * a + v * b); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = nrm.to_track_quat('Z', 'Y')
        s.table = obj('mesa', box((60, 60, .2), 0), mat('madera', (.035, .07, .07), (.06, .11, .105), scale=1.2, rough=.85, bump=.5, bscale=5, fog=False), None, (0, 0, 0))

    def face_up(s, n): return s.N[n].rotation_difference(V((0, 0, 1)))
