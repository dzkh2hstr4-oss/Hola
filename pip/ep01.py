"""Episodio 1: «Don't wake the giant». 12 fps, como el stop-motion.
Uso: python ep01.py SALIDA [--f 0,40,80 | --parte i/n] [--w 720] [--spp 24]"""
import sys, os, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelos as M
sc = M.reset()
from personajes import *
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--f'); ap.add_argument('--parte', default='0/1'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=24); ap.add_argument('--hilos', type=int, default=4)
A = ap.parse_args()
ROLL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep01_tirada.json')))['resultado']; CRACK = ROLL == 1
from corte import CORTE
# cortes (fotogramas a 12 fps)
S1, S2, S3, S4, S5, S6, S7, END = 0, 50, 92, 126, 182, 210, 244, 324
sin, cos, pi = math.sin, math.cos, math.pi
SKY, SN, DI = V((300, 0, 0)), V((500, 0, 0)), V((800, 0, 0))

gold = mat('oro', (1, .62, .16), rough=.25, metal=1, bump=0, emit=.35)
moss = Moss(); G = Giant(moss); pip = Pip(gold); mouse = Mouse(); snail = Snail(moss); die = Die()
die.o.location = DI; die.table.location = DI + V((0, 0, -.1))
rock = mat('roca', (.10, .16, .16), (.24, .30, .27), scale=.5, bump=.6, bscale=2)
sets = {'g': list(G.all), 'sky': [], 'sn': [snail.root], 'd': [die.o, die.table]}
# cañón alrededor del gigante
R = random.Random(11)
for i in range(16):
    a = R.uniform(-1, 1); d = R.uniform(30, 95); h = R.uniform(22, 50); w = R.uniform(5, 11)
    x = a * d * .55; o = obj('pilar', sph((w, w, h), sub=5, n=.28, ns=1.9, seed=i), rock, None, (x + (12 if x > 0 else -12), d, -h * .45 + R.uniform(-6, 8))); sets['g'].append(o); moss.cover(o, 60, 2.2, up=.55, thr=-.2, seed=i)
# nubes de algodón
cot = mat('algodon', (.50, .60, .58), (.64, .72, .68), scale=1, sheen=1, bump=.5, bscale=5); clouds = []
for i in range(22):
    o = fuse('nube', [dict(r=(R.uniform(1.6, 2.6), 1.5, R.uniform(1.1, 1.8)), c=(R.uniform(-3, 3), R.uniform(-.8, .8), R.uniform(-.7, .9))) for _ in range(6)], .28, cot, n=.3, ns=.9, smooth=3, seed=i)
    s = R.choice((-1, 1)); clouds.append((o, V((s * R.uniform(5, 17), R.uniform(8, 40), R.uniform(-40, 40))), R.uniform(.8, 1.6))); o.scale = [clouds[-1][2]] * 3; sets['sky'].append(o)
# repisa del caracol
ledge = fuse('repisa', [dict(r=(4.6, 5.5, 3.2), c=(.6, 2.2, -3.2)), dict(r=(3, 3, 2.6), c=(-2.4, 2, -3.6)), dict(r=(5, 6, 9), c=(3, 5, -11))], .16, rock, n=.3, ns=.7, loc=SN, seed=4); moss.cover(ledge, 900, .42, up=.6, thr=-.15, seed=8, ok=lambda c: abs(c.x - .3) > 1.0 or c.y > 5); sets['sn'].append(ledge)
for i in range(9):
    d = R.uniform(22, 70); x = R.choice((-1, 1)) * R.uniform(6, 22); h = R.uniform(18, 34); o = obj('pilar', sph((R.uniform(4, 8), 6, h), sub=5, n=.28, ns=1.9, seed=i + 40), rock, None, SN + V((x, d, -h * .55))); sets['sn'].append(o); moss.cover(o, 50, 2, up=.55, thr=-.2, seed=i)
# pelusa de musgo que se aspira / sale en el estornudo
motes = [obj('mota', moss.t[i % 6], None, smooth=False) for i in range(34)]

# luz, cielo y cámara
def sun(n, e, c, rot, ang): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new(n, l); M.sc.collection.objects.link(o); o.rotation_euler = rot; return o
key = sun('sol', 4.2, (1, .80, .56), (.75, 0, -.75), .25); rim = sun('contra', 1.5, (.55, .85, 1), (-1.05, 0, .5), .3)
sp = bpy.data.lights.new('foco', 'SPOT'); sp.energy = 2600; sp.color = (1, .86, .66); sp.spot_size = .62; sp.spot_blend = .9; sp.shadow_soft_size = .8; spo = bpy.data.objects.new('foco', sp); M.sc.collection.objects.link(spo); spo.location = DI + V((-4, -3, 13)); spo.rotation_euler = (DI - spo.location).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); M.sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); rp = N.new('ShaderNodeValToRGB'); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.2; ns.inputs['Detail'].default_value = 5; ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .35
L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(tc.outputs['Generated'], ns.inputs['Vector']); L.new(ns.outputs[0], ad.inputs[0]); L.new(sx.outputs[2], ad.inputs[2]); L.new(ad.outputs[0], rp.inputs[0])
rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[0].color = (.17, .32, .33, 1); rp.color_ramp.elements[1].position = .75; rp.color_ramp.elements[1].color = (.045, .15, .18, 1); e = rp.color_ramp.elements.new(.28); e.color = (.34, .48, .44, 1); L.new(rp.outputs[0], bg.inputs[0])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); M.sc.collection.objects.link(cam); M.sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 50; cam.data.clip_end = 400; cam.data.dof.use_dof = True

bpy.context.view_layer.update()
def nose_z(x, y):
    ok, p, n, _ = G.head.ray_cast(V((x, y, 9)), V((0, 0, -1))); return p.z if ok else 1.5
NY = -7.25; PZ = nose_z(0, NY) + .66; MY = -5.75; MZ = max(nose_z(.24, MY), nose_z(-.24, MY)) - .02
REST = V((0, NY, PZ))

def show(k, *on):
    for n, l in sets.items():
        for o in l:
            for q in [o, *o.children_recursive]: q.hide_render = n != k
    for o, v in ((mouse.root, 'mouse' in on), (pip.o, 'pip' in on)):
        for q in [o, *o.children_recursive]: q.hide_render = not v
    for m in motes: m.hide_render = True
    for tb, _ in pip.cracks: tb.o.hide_render = not (CRACK and 'pip' in on)
    sp.energy = 5200 if k == 'd' else 0; key.hide_render = rim.hide_render = k == 'd'; bg.inputs[1].default_value = .12 if k == 'd' else .7

def shot(target, off, f, lens=50, fstop=2.8, shake=.012, roll=0):
    """La cámara siempre mira a Pip: por eso queda en el centro."""
    n = lambda s: noise.noise(V((f * .13, s, 0))) * shake * off.length
    cam.location = target + off + V((n(1), n(2), n(3))); cam.rotation_euler = ((target - cam.location).to_track_quat('-Z', 'Y') @ Euler((0, 0, roll)).to_quaternion()).to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = (target - cam.location).length; cam.data.dof.aperture_fstop = fstop

def beat(f, per=9.): x = (f % per) / per; return math.exp(-((x - .12) / .07) ** 2) + .6 * math.exp(-((x - .36) / .07) ** 2)

def pose(f):
    breath = .07 * sin(f / 30 * 2 * pi); glow = 1 + .28 * beat(f, 9 if f < S2 else 6); pip.crack(0)
    if f >= 900:  # gancho: Pip ya se cae en el fotograma 0 y el ratón se lanza
        h = f - 900; show('g', 'pip', *(['mouse'] if h > 1 else [])); G.pose(z=.07 * sin(h / 30 * 2 * pi), jaw=.03)
        M.bpy.context.view_layer.update(); W = G.root.matrix_world.copy(); up = V((.13, MY - .12, MZ + 2.72)); tz = nose_z(1.15, -6.5)
        p = K(h, (0, REST + V((.12, 0, 0))), (3, REST + V((.75, 0, -.12)))) if h < 3 else {3: REST + V((.75, 0, -.12)), 4: REST + V((1.25, -.02, -.40)), 5: REST + V((1.75, -.06, -.85)), 6: REST + V((2.2, -.1, -1.5)), 7: REST + V((2.5, -.12, -2.3)), 8: REST + V((2.65, -.12, -2.95))}.get(h)
        hang = REST + V((2.6, -.1, -2.75))
        if p is None: p = K(h, (9, hang + V((0, 0, -.3))), (11, hang + V((0, 0, .12))), (13, hang), (16, hang + V((.1, 0, .9))), (20, up + V((0, 0, .15))), (22, up))
        ang = K(h, (0, .22), (3, .75), (8, 2.3), (9, 2.5), (11, 2.2), (14, 2.3), (20, -.1), (22, 0))
        ml = K(h, (1, (.2, MY + .9, MZ - 1.9)), (4, (.4, MY - .1, MZ + .75)), (8, (1.15, -6.5, tz + .02)), (14, (1.1, -6.45, tz + .02)), (20, (.05, MY, MZ + .12)), (22, (.13, MY, MZ)))
        ly = K(h, (3, .1), (8, 1.55), (14, 1.45), (20, 0)); pull = K(h, (14, 0), (20, 1))
        mr = Matrix.Translation(ml) @ Euler((0, ly, 0)).to_matrix().to_4x4()
        free = [mr @ V((x * .8, -.5, 1.7)) for x in (-1, 1)]; hold = [p + V((x * .47, .05, -.12 - .25 * pull)) if pull > .5 else p + V((-.25, .1 * x, .5)) for x in (-1, 1)]
        g = K(h, (5, 0), (8, 1)); hd = [a.lerp(b, g) for a, b in zip(free, hold)]
        mouse.pose(W @ ml, (0, ly, 0), [W @ q for q in hd], eyes=K(h, (0, 1.4), (14, 1.4), (20, 1)), ears=K(h, (2, 1), (14, 1), (22, 0)), head=(K(h, (14, 0), (22, -.2)), 0, K(h, (4, 0), (8, .45), (14, .45), (20, 0))), wind=(-.4, .2, .3), t=h)
        pip.pose(W @ p, (0, ang, 0), sq=1.06 if 5 <= h <= 8 else 1, glow=glow * 1.1)
        d = K(h, (0, 12), (8, 15), (14, 12), (23, 13)); shot(W @ p, V((K(h, (0, 2.), (9, .8), (23, -.3)) * d / 20, -d, d * K(h, (0, .2), (9, .08), (23, .05)))), f, fstop=3, shake=.02)
    elif f < S3:
        show('g', 'pip', 'mouse'); inh = K(f, (S2 + 10, 0), (S2 + 18, .35), (S2 + 21, .25), (S2 + 29, .7), (S2 + 32, .6), (S3 - 1, 1.))
        G.pose(tilt=-.14 * inh, z=breath, jaw=.03 + .55 * inh + .05 * sin(f / 30 * 2 * pi), brows=(.55 * inh,) * 2, squint=.5 * K(f, (S2 + 26, 0), (S3 - 2, 1)))
        M.bpy.context.view_layer.update(); W = G.root.matrix_world.copy()
        grab = K(f, (34, 0), (40, 1)); lift = K(f, (44, 0), (54, 1))
        amp = K(f, (0, .16), (10, .22), (22, .34), (33, .62), (36, .75)); ang = amp * sin(f * .48 + .9) * (1 - grab) + (.1 * (1 - lift) * grab)
        pl = REST + V((ang * .62, 0, -abs(ang) * .05)); rl = (0, ang, 0)
        up = V((0, MY - .12, MZ + 2.72)); pl = pl.lerp(up, lift) if lift < 1 else up + V((.05 * sin(f * 1.3), 0, .03 * sin(f * 1.9)))
        peek = K(f, (9, 0), (15, 1)); ml = V((K(f, (54, 0), (62, .5), (S2 + 20, .5), (S2 + 24, .15)) , MY + .9 * (1 - peek), MZ - 2.6 * (1 - peek)))
        pl.x += ml.x if lift > 0 else 0
        reach = K(f, (20, 0), (30, .55), (34, .7), (39, 1)); tremb = .03 * sin(f * 2.1) * reach
        hl = [(ml + V((x * .66, -.3, .9))).lerp(pl + V((x * .47, .18 * (1 - lift), -.12 - .3 * lift)), reach) + V((0, 0, tremb)) for x in (-1, 1)]
        frz = K(f, (S2 + 17, 0), (S2 + 20, 1)); relief = K(f, (48, 0), (54, 1), (S2 + 15, 1), (S2 + 18, 0))
        hd = (K(f, (16, .12), (34, .42), (44, .3), (52, -.28), (S2 + 15, -.2), (S2 + 20, .28)), 0, .18 * sin(f * .5) * (1 - frz) * (1 - reach))
        blink = .15 if (f % 31 in (12, 13)) or relief > .8 else 1
        mouse.pose(W @ ml, (G.root.rotation_euler.x, 0, 0), [W @ h for h in hl], head=hd, eyes=blink * (1 + .35 * frz), ears=.9 * reach * (1 - relief) + frz, sq=1 + .05 * sin(f * .5), t=f, look=(0, .25 * reach))
        pip.pose(W @ pl, rl, glow=glow)
        T = W @ pl; d = K(f, (0, 9.5), (8, 11), (20, 24), (30, 21), (46, 15), (S2 + 12, 12.5), (S2 + 20, 13.5), (S2 + 32, 22), (S3 - 1, 25)); shot(T + V((0, 0, 0)), V((K(f, (0, 2.), (26, -1.5), (S3, 2.5)) * d / 20, -d, d * K(f, (0, .22), (26, .05), (S3, .02)))), f, fstop=K(f, (0, 1.6), (26, 5)))
        if f >= S2 + 12:
            for i, m in enumerate(motes):
                R2 = random.Random(i); a = V((R2.uniform(-5, 5), R2.uniform(-15, -9), R2.uniform(-6, 4))); u = ((f - S2 - 12) / R2.uniform(12, 20) + R2.random()) % 1; b = W @ V((.85 * (1 if a.x > 0 else -1), -7.7, -1.1))
                m.hide_render = u < .05; m.location = a.lerp(b, u * u); m.scale = [.16 * (1 - u * .7)] * 3; m.rotation_mode = 'XYZ'; m.rotation_euler = (f * .4 + i, f * .3, i)
    elif f < S3 + 9:  # estornudo
        show('g', 'pip', 'mouse'); u = f - S3; sn = K(u, (0, 0), (2, 1), (5, .8), (9, .35)); G.pose(tilt=-.14 * (1 - sn) + .22 * sn, y=-1.6 * sn, jaw=.6 + .35 * sn, brows=(-.1, -.1), squint=1)
        p = V((0, -8.5, 4.2)) + V((0, -1.5 * u, 1.25 * u)); pip.pose(p, (u * .8, u * .35, 0), sq=1.12, glow=1.3)
        m = p + V((-.55 - .07 * u, .7, -2.35)); mouse.pose(m, (.1 + .03 * u, -.15 - .06 * u, 0), [m + V((-1.3, -.6, 1.7)), p + V((-.3, .1, -.5))], eyes=1.5, ears=1, wind=(0, .6, -.6), t=f, feet=[(-.5, -.2, .1), (.5, .1, 0)])
        shot(p, V((.6, -16, 2.2 - .2 * u)), f, fstop=5, shake=.05)
        for i, q in enumerate(motes):
            R2 = random.Random(i); dr = V((R2.uniform(-1, 1), -1.6, R2.uniform(-.7, 1.))); q.hide_render = False; q.location = V((0, -8, -1.5)) + dr * u * R2.uniform(.7, 1.3); q.scale = [.22] * 3; q.rotation_mode = 'XYZ'; q.rotation_euler = (u + i, u * 2, i)
    elif f < S4:  # vuelo
        show('sky', 'pip', 'mouse'); u = f - S3 - 9; n = S4 - S3 - 9; P = SKY.copy(); pip.pose(P, (u * .30, .5 * sin(u * .25), 0), sq=1.05, glow=1.15)
        v = K(u, (0, 3.2), (n * .5, .25), (n, -3.4)); z = sum(K(k, (0, 3.2), (n * .5, .25), (n, -3.4)) for k in range(u))
        for o, c, s in clouds: o.location = SKY + V((c.x, c.y, (c.z - z + 40) % 80 - 40))
        m = P + V((-.85 + .2 * cos(u * .17), 1.1, -2.1 + .6 * sin(u * .2))); mouse.pose(m, (.25 * sin(u * .5), .5 * sin(u * .3) - .2, -.15 + .35 * sin(u * .22)), [m + V((-1.05, -.7, 1.7 + .45 * sin(u * 1.3))), m + V((1.05, -.7, 1.7 + .45 * sin(u * 1.3 + 2)))], eyes=1.45, ears=1 if v > 0 else -.9, wind=(0, .2, -.7 if v > 0 else .9), t=f, feet=[(-.45, -.35, .15 + .2 * sin(u)), (.45, -.3, .15 - .2 * sin(u))], head=(.15, 0, -.2))
        shot(P, V((1.5 * sin(u * .08), -10.5, .8 + .05 * u)), f, fstop=3.5, roll=.16 * sin(u * .13))
    elif f < S6:  # caracol
        show('sn', 'pip', *(['mouse'] if S4 + 20 <= f <= S4 + 30 else [])); u = f - S4; yaw = .42; snail.root.location = SN; snail.root.rotation_euler = (0, 0, yaw); ry = Euler((0, 0, yaw)).to_matrix()
        dip = K(u, (4, 0), (6, 1), (9, -.3), (12, .28), (15, -.1), (18, 0)); g = .80; ry2 = lambda p: SN + ry @ V(p)
        lean = K(u, (26, 0), (36, .12), (42, -.08), (50, .25), (56, .6)) + (.03 * sin(u * 1.7) if 18 < u < 56 else 0)
        c = V((lean * .9, -1.45, 3.75 - .75 * dip - abs(lean) * .25)); rest = ry2(c)
        fall = max(0, u - (S5 - S4)); EY = V((.86, 0, .0))
        if u < 5: p = rest + V((0, 0, (5 - u) * 2.1)); r = (0, .9 - .18 * u, 0)
        elif u <= S5 - S4: p = rest; r = (0, lean * 1.1, 0)
        else: t = fall; zf = -.055 * t * t if t < 14 else -.055 * 196 - sum(K(j, (14, 1.5), (27, .55)) for j in range(14, t)); p = ry2((.54, -1.45, 3.6)) + V((.09 * t, -.16 * min(t, 12), zf)); r = (.07 * t, .66 + .16 * t, 0)
        follow = min(1, fall / 4); es = []
        for x in (-1, 1):
            q = V((x * g, -1.72, 3.42 - .75 * dip - (.35 * lean if x > 0 else -.1 * lean))) + V((lean * .5, 0, 0)); q = q.lerp(V((x * .55 + .4, -2.3, 2.9 - .25 * (x > 0))), follow); open_ = K(u, (0, 1), (5, 0)); q = q + V((x * .25 * open_, 0, .25 * open_)); es.append(q)
        cross = K(u, (5, 0), (8, 1)) * (1 - follow); lk = [(-.5 * (1 - cross) - .55 * follow, 0, -x * .55 * cross) for x in (-1, 1)]
        if u < 5: lk = [(-.75, 0, 0)] * 2
        snail.pose(es, lk, smile=K(u, (18, 0), (24, 1), (44, 1), (50, -.7)), blink=1)
        pip.pose(p, r, sq=1 - .22 * max(0, dip) + .1 * max(0, -dip), glow=glow * (1 if not fall else 1.25))
        if 20 <= u <= 30: m = SN + V((-1.55, 3.6, 12.5 - 1.75 * (u - 20))); mouse.pose(m, (.2, 0, -.35), [m + V((-1, -.5, 2.1)), m + V((1, -.5, 2.0 + .3 * sin(u * 2)))], eyes=1.5, ears=-1, wind=(0, 0, 1), t=f)
        if not fall: shot(p.lerp(rest, .6) if u < 5 else p, V((-1.6, -K(u, (0, 17), (8, 13), (40, 11), (56, 14)), K(u, (0, 1.), (30, -.3), (56, 1.2)))), f, fstop=3.2)
        else: shot(p, V((-1.2, -13 + .15 * fall, K(fall, (0, 1.2), (10, 7), (28, 9)))), f, fstop=4, roll=.02 * fall)
    elif f < S7:  # el dado, tirada real
        show('d'); u = f - S6; fin = die.face_up(ROLL); k = 1 - (1 - min(1, u / 17)) ** 2; hop = [(0, 5, 2.6), (5, 10, 1.3), (10, 14, .5), (14, 17, .15)]; h = 0
        for a, b, c in hop:
            if a <= u < b: x = (u - a) / (b - a); h = 4 * c * x * (1 - x)
        spin = (1 - k); q = Euler((spin * 7.5, spin * -6.2, .35 + spin * 2.5)).to_quaternion() @ fin; die.o.rotation_quaternion = q; ext = max(abs((q.to_matrix() @ V((a, b, c)) * .74).z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)) if u < 17 else .8
        die.o.location = DI + V((-4.4 * (1 - k), 3.4 * (1 - k), max(.8, ext) + h)); T = DI + V((0, 0, .8)); shot(T, V((0, -3.2, K(u, (0, 13), (20, 12), (34, 9.5)))), f, fstop=4, shake=.006)
    else:  # la mano del gigante y el bucle
        u = f - S7; show('g', 'pip', *(['mouse'] if 0 else [])); opn = K(u, (0, 1), (50, 1), (60, .0)); up = K(u, (30, 0), (48, 1)); put = K(u, (48, 0), (57, 1)); away = K(u, (60, 0), (74, 1))
        bl = 0 if u in (17, 18) else 1
        G.pose(tilt=K(u, (0, .05), (8, .1), (48, 0)), z=breath * K(u, (50, 0), (66, 1)) , jaw=.03 + .12 * K(u, (18, 0), (24, 1), (40, 1), (52, 0)), lids=(opn * bl, K(u, (0, .25), (10, .25), (16, 1), (50, 1), (60, 0)) * bl), brows=(K(u, (6, 0), (14, .6), (40, .5), (56, 0)), K(u, (0, 0), (20, .25), (56, 0))), look=(0, K(u, (0, .42), (30, .36), (50, .12))))
        M.bpy.context.view_layer.update(); W = G.root.matrix_world.copy(); rest = W @ REST
        hold = V((0, -11.2, -2.4)); catch = K(u, (4, 0), (6, 1), (10, -.25), (14, 0)); a = hold.lerp(rest + V((0, -1.9, .9)), up); p = a.lerp(rest, put) + V((0, 0, -.5 * catch))
        if u < 5: p = hold + V((0, 0, (5 - u) * 1.7)); hp = hold + V((0, 0, -.5))
        else: hp = p
        hnd = hp + V((0, .35, -1.35)); hnd = hnd.lerp(hnd + V((0, -1.4, -.55)), put) + V((1.5, -5, -11)) * away; G.hand.location = hnd; G.hand.rotation_euler = (K(u, (48, 0), (57, .35)), 0, .12 * sin(u * .1)); G.hand.scale = (1.0,) * 3
        ck = K(u, (5, 0), (12, .55), (22, 1)) if CRACK else 0; pip.crack(ck)
        wob = K(u, (57, .28), (62, -.22), (67, .2), (74, .14), (79, .16)) if u >= 57 else .12 * sin(u * .25); endang = .16 * sin(.9)
        an = wob if u < 74 else K(u, (74, .14), (79, endang)); q = p + V((an * .62, 0, 0)) if u >= 57 else p
        pip.pose(q, (0, an, 0), sq=1 - .16 * max(0, catch), glow=glow * (1 + (.5 * K(u, (5, 1), (14, 0)) if u >= 5 else 0)))
        d = K(u, (0, 12), (10, 13), (26, 20), (50, 20), (79, 12)); shot(q, V((K(u, (0, -1.), (79, 2.)) * d / 20, -d, d * K(u, (0, .3), (26, .16), (79, .22)))), f, fstop=K(u, (0, 2.5), (26, 5), (60, 4), (79, 1.6)))

r = M.sc.render; r.engine = 'CYCLES'; c = M.sc.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.adaptive_min_samples = 6; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = 'BALANCED'; c.max_bounces = 2; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3
r.use_persistent_data = True; r.resolution_x = A.w; r.resolution_y = A.w * 16 // 9; r.image_settings.file_format = 'PNG'; r.threads_mode = 'FIXED'; r.threads = A.hilos
M.sc.view_settings.view_transform = 'AgX'; M.sc.view_settings.look = 'AgX - Medium High Contrast'; M.sc.view_settings.exposure = .35
if __name__ == '__main__':
    import time
    i, n = map(int, A.parte.split('/')); fs = [int(x) for x in A.f.split(',')] if A.f else [f for k, f in enumerate(CORTE) if k % n == i]
    os.makedirs(A.out, exist_ok=True); print('objetos', len(bpy.data.objects), flush=True)
    for f in fs:
        p = os.path.join(A.out, f'{f:04d}.png')
        if not A.f and os.path.exists(p): continue
        t = time.time(); pose(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('F', f, round(time.time() - t, 1), flush=True)
