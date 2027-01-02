"""Plató común: luz, cielo, cámara centrada en Pip, dado y bucle de render."""
import sys, os, json, math, argparse
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
import modelos as M
sc = M.reset()
from personajes import *
sin, cos, pi = math.sin, math.cos, math.pi
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--f'); ap.add_argument('--parte', default='0/1'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=24); ap.add_argument('--hilos', type=int, default=4)
DI = V((800, 0, 0))


class Plato:
    def __init__(s, ep):
        s.roll = json.load(open(os.path.join(DIR, f'ep{ep:02d}_tirada.json')))['resultado']; s.crack = s.roll == 1
        s.moss = Moss(); s.pip = Pip(mat('oro', (1, .62, .16), rough=.25, metal=1, bump=0, emit=.35)); s.die = Die(); s.die.o.location = DI; s.die.table.location = DI + V((0, 0, -.1))
        s.rock = mat('roca', (.10, .16, .16), (.24, .30, .27), scale=.5, bump=.6, bscale=2); s.sets = {'d': [s.die.o, s.die.table], 'm': []}
        def sun(n, e, c, rot, ang): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new(n, l); M.sc.collection.objects.link(o); o.rotation_euler = rot; return o
        s.key = sun('sol', 4.2, (1, .80, .56), (.75, 0, -.75), .25); s.rim = sun('contra', 1.5, (.55, .85, 1), (-1.05, 0, .5), .3)
        s.sp = bpy.data.lights.new('foco', 'SPOT'); s.sp.color = (1, .86, .66); s.sp.spot_size = .62; s.sp.spot_blend = .9; s.sp.shadow_soft_size = .8; o = bpy.data.objects.new('foco', s.sp); M.sc.collection.objects.link(o); o.location = DI + V((-4, -3, 13)); o.rotation_euler = (DI - o.location).to_track_quat('-Z', 'Y').to_euler()
        w = bpy.data.worlds.new('w'); M.sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links; s.bg = N['Background']
        tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); rp = N.new('ShaderNodeValToRGB'); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.2; ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .35
        L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(tc.outputs['Generated'], ns.inputs['Vector']); L.new(ns.outputs[0], ad.inputs[0]); L.new(sx.outputs[2], ad.inputs[2]); L.new(ad.outputs[0], rp.inputs[0])
        rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[0].color = (.17, .32, .33, 1); rp.color_ramp.elements[1].position = .75; rp.color_ramp.elements[1].color = (.045, .15, .18, 1); e = rp.color_ramp.elements.new(.28); e.color = (.34, .48, .44, 1); L.new(rp.outputs[0], s.bg.inputs[0])
        s.cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); M.sc.collection.objects.link(s.cam); M.sc.camera = s.cam; c = s.cam.data; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 50; c.clip_end = 400; c.dof.use_dof = True

    def add(s, *o): s.sets['m'] += o

    def pillar(s, loc, r, h, seed, moss=60, size=.45, flat=None, bg=False):
        """Columna de roca; loc es el centro de la cima."""
        if bg: o = obj('pilar', sph((r, r, h), sub=5, n=.28, ns=1.9, seed=seed), s.rock, None, (loc[0], loc[1], loc[2] - h))
        else: o = fuse('pilar', [dict(r=(r, r * .95, 1.1), c=(0, 0, -1.1)), dict(r=(r * .86, r * .8, h * .5), c=(.1, .2, -h * .5)), dict(r=(r * .7, r * .8, h * .6), c=(-.3, .3, -h))], .13, s.rock, n=.16, ns=.8, loc=loc, seed=seed)
        s.moss.cover(o, moss, size, up=.5, thr=-.15, seed=seed, ok=flat); s.add(o); return o

    def canyon(s, seed=3, n=11, near=20):
        R = random.Random(seed)
        for i in range(n): x = R.choice((-1, 1)) * R.uniform(4, 24); s.pillar((x, R.uniform(near, 75), R.uniform(-4, 14)), R.uniform(3, 7), R.uniform(20, 34), i + seed * 10, 50, 2., bg=True)

    def show(s, k, **vis):
        for n, l in s.sets.items():
            for o in l:
                for q in [o, *o.children_recursive]: q.hide_render = n != k
        for q in [s.pip.o, *s.pip.o.children_recursive]: q.hide_render = k != 'm'
        for tb, _ in s.pip.cracks: tb.o.hide_render = not (s.crack and k == 'm')
        s.sp.energy = 5200 if k == 'd' else 0; s.key.hide_render = s.rim.hide_render = k == 'd'; s.bg.inputs[1].default_value = .12 if k == 'd' else .7

    def shot(s, target, off, f, fstop=3.5, shake=.012, roll=0, focus=None):
        target = V(target); off = V(off); n = lambda a: noise.noise(V((f * .13, a, 0))) * shake * off.length; c = s.cam
        c.location = target + off + V((n(1), n(2), n(3))); c.rotation_euler = ((target - c.location).to_track_quat('-Z', 'Y') @ Euler((0, 0, roll)).to_quaternion()).to_euler()
        c.data.dof.focus_distance = ((V(focus) if focus else target) - c.location).length; c.data.dof.aperture_fstop = fstop

    def dice(s, u):
        """Plano del dado, u = fotograma dentro del plano (cae en el 17)."""
        s.show('d'); o = s.die.o; k = 1 - (1 - min(1, u / 17)) ** 2; h = 0
        for a, b, c in [(0, 5, 2.6), (5, 10, 1.3), (10, 14, .5), (14, 17, .15)]:
            if a <= u < b: x = (u - a) / (b - a); h = 4 * c * x * (1 - x)
        sp = 1 - k; q = Euler((sp * 7.5, sp * -6.2, .35 + sp * 2.5)).to_quaternion() @ s.die.face_up(s.roll); o.rotation_quaternion = q
        ext = max(abs((q.to_matrix() @ V((a, b, c)) * .74).z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)) if u < 17 else .8
        o.location = DI + V((-4.4 * sp, 3.4 * sp, max(.8, ext) + h)); s.shot(DI + V((0, 0, .8)), (0, -3.2, K(u, (0, 13), (20, 11.5), (34, 9.5))), u, fstop=4, shake=.006)


def beat(f, per=6.): x = (f % per) / per; return math.exp(-((x - .12) / .07) ** 2) + .6 * math.exp(-((x - .36) / .07) ** 2)


def arc(f, a, p, b, q, h):
    """Parábola de p (fotograma a) a q (fotograma b) con altura extra h."""
    t = (f - a) / (b - a); return V(p).lerp(V(q), t) + V((0, 0, 4 * h * t * (1 - t)))


def run(pose, total):
    import time
    A = ap.parse_args(); r = M.sc.render; r.engine = 'CYCLES'; c = M.sc.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.adaptive_min_samples = 6; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = 'BALANCED'; c.max_bounces = 2; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3
    r.use_persistent_data = True; r.resolution_x = A.w; r.resolution_y = A.w * 16 // 9; r.image_settings.file_format = 'PNG'; r.threads_mode = 'FIXED'; r.threads = A.hilos
    v = M.sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = .35
    i, n = map(int, A.parte.split('/')); os.makedirs(A.out, exist_ok=True)
    for f in ([int(x) for x in A.f.split(',')] if A.f else range(i, total, n)):
        p = os.path.join(A.out, f'{f:04d}.png')
        if not A.f and os.path.exists(p): continue
        t = time.time(); pose(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('F', f, round(time.time() - t, 1), flush=True)
