"""Materiales, modelado procedural y utilidades para «Don't Drop Pip» (Blender como módulo de Python)."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler, noise

V = Vector
FOG = (0.20, 0.36, 0.37)
sc = bpy.context.scene


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc
    sc = bpy.context.scene
    return sc


# ---------- materiales ----------
def mat(name, col, col2=None, rough=.85, scale=3., bump=.25, bscale=12., sheen=0., metal=0., emit=0., fog=True, coat=0., weave=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    p = N.new('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Coat Weight'].default_value = coat
    tc = N.new('ShaderNodeTexCoord')
    if col2:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3
        L.new(tc.outputs['Object'], n.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*col2, 1)
        L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = (*col, 1)
    if bump:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 3
        L.new(tc.outputs['Object'], n2.inputs['Vector'])
        h = n2.outputs[0]
        if weave:
            w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = bscale * .6; w.inputs['Distortion'].default_value = 2
            L.new(tc.outputs['Object'], w.inputs['Vector']); h = w.outputs[1]
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .08
        L.new(h, b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    last = p.outputs[0]
    if fog:  # niebla barata: mezcla con el color del aire según la distancia a cámara
        cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 30; mr.inputs['From Max'].default_value = 150; mr.inputs['To Max'].default_value = .92
        L.new(cd.outputs['View Distance'], mr.inputs['Value'])
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*FOG, 1)
        mx = N.new('ShaderNodeMixShader')
        L.new(mr.outputs[0], mx.inputs[0]); L.new(last, mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); last = mx.outputs[0]
    L.new(last, out.inputs[0])
    return m


def egg_mat():
    m = bpy.data.materials.new('pip'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    p = N.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (.85, .045, .012, 1); p.inputs['Roughness'].default_value = .28
    p.inputs['Coat Weight'].default_value = .6
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45
    r = N.new('ShaderNodeValToRGB')  # centro casi dorado, borde coral profundo
    r.color_ramp.elements[0].color = (1, .17, .05, 1); r.color_ramp.elements[1].color = (.62, .018, .006, 1)
    L.new(lw.outputs['Facing'], r.inputs[0])
    # silueta viva dentro del huevo
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'embrion'
    mp.inputs['Scale'].default_value = (3.4, .0, 2.9); mp.inputs['Location'].default_value = (0, 0, .25)
    g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], g.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = .55; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = .5
    L.new(g.outputs[1], mr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.name = 'brillo'; st.inputs[1].default_value = 1.1
    L.new(mr.outputs[0], st.inputs[0])
    L.new(r.outputs[0], p.inputs['Emission Color']); L.new(st.outputs[0], p.inputs['Emission Strength'])
    L.new(p.outputs[0], out.inputs[0])
    return m


# ---------- mallas ----------
def obj(name, me, m=None, parent=None, loc=(0, 0, 0), smooth=True):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc
    if smooth and hasattr(me, 'polygons') and me.polygons:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent
    return o


def sph(r=(1, 1, 1), sub=4, n=0., ns=1., c=(0, 0, 0), seed=0, rot=None):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    R = Euler(rot).to_matrix() if rot else None
    for v in bm.verts:
        d = v.co.copy(); k = 1 + (n * noise.fractal(d * ns + V((seed * 7.3, seed * 3.1, seed)), 1., 2., 4) if n else 0)
        q = V((d.x * r[0], d.y * r[1], d.z * r[2])) * k
        v.co = (R @ q if R else q) + V(c)
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); return me


def fuse(name, parts, voxel, m, n=0., ns=1., smooth=4, parent=None, loc=(0, 0, 0), seed=0):
    """Une elipsoides en una sola escultura continua."""
    import bmesh
    bm = bmesh.new()
    for p in parts:
        me = sph(**p); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, m, parent, loc)
    md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel
    md = o.modifiers.new('s', 'SMOOTH'); md.iterations = smooth; md.factor = .6
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2
    if n:
        import numpy as np
        k = len(me2.vertices); co = np.empty(k * 3, 'f'); nr = np.empty(k * 3, 'f'); me2.vertices.foreach_get('co', co)
        me2.vertex_normals.foreach_get('vector', nr); co = co.reshape(-1, 3); nr = nr.reshape(-1, 3); dv = np.empty(k, 'f')
        for i, p in enumerate(co.tolist()):
            q = V(p) * ns + V((seed * 9.1, 0, seed))
            dv[i] = n * noise.fractal(q, .9, 2.1, 5) - n * 4.5 * max(0, .14 - abs(noise.noise(q * .55)))
        me2.vertices.foreach_set('co', (co + nr * dv[:, None]).ravel())
        me2.update()
    me2.materials.clear(); me2.materials.append(m)
    me2.polygons.foreach_set('use_smooth', [True] * len(me2.polygons))
    return o


def box(size, bev=.1, seg=4):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect='EDGES')
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return me


class Tube:
    """Curva con grosor cuyos puntos se cambian en cada fotograma (brazos, cola, antenas)."""
    def __init__(s, name, n, r, m, parent=None):
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 4; c.use_fill_caps = True
        sp = c.splines.new('POLY'); sp.points.add(n - 1); c.materials.append(m)
        s.o = bpy.data.objects.new(name, c); sc.collection.objects.link(s.o); s.o.parent = parent; s.n = n; s.r = r; s.sp = sp

    def set(s, pts):
        """Interpola Bézier cuadrática (3 puntos) o usa los puntos dados."""
        if len(pts) == 3:
            a, b, c = map(V, pts); pts = [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in (i / (s.n - 1) for i in range(s.n))]
        for i, (p, q) in enumerate(zip(s.sp.points, pts)):
            p.co = (*q, 1); p.radius = s.r(i / (s.n - 1)) if callable(s.r) else s.r
        s.o.data.update_tag()


def fuzz(o, count, length, m, seed=1, thick=.0038):
    """Pelusa de fieltro."""
    o.data.materials.append(m)
    md = o.modifiers.new('pelo', 'PARTICLE_SYSTEM'); st = md.particle_system.settings; md.particle_system.seed = seed
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.hair_step = 2; st.render_step = 2
    st.material = len(o.data.materials)
    st.brownian_factor = length * .55; st.factor_random = length * .25
    st.root_radius = 1; st.tip_radius = .3; st.radius_scale = thick


# ---------- huevo ----------
def egg_r(t):  # t 0..pi (abajo a arriba)
    z = -math.cos(t); return .52 * math.sin(t) * (1 - .17 * z), z * .68


def egg_pt(t, a, k=1.):
    r, z = egg_r(t); return V((r * math.sin(a) * k, -r * math.cos(a) * k, z * k))


class Pip:
    def __init__(s, gold):
        vs, fs = [], []; A, T = 64, 40
        for i in range(T + 1):
            for j in range(A): vs.append(egg_pt(math.pi * i / T, 2 * math.pi * j / A))
        for i in range(T):
            for j in range(A): fs.append((i * A + j, i * A + (j + 1) % A, (i + 1) * A + (j + 1) % A, (i + 1) * A + j))
        me = bpy.data.meshes.new('pip'); me.from_pydata(vs, [], fs); me.update()
        s.o = obj('Pip', me, egg_mat()); s.o.rotation_mode = 'QUATERNION'; s.o.visible_shadow = False
        l = bpy.data.lights.new('pipluz', 'POINT'); l.color = (1, .22, .07); l.shadow_soft_size = .45; s.l = l
        lo = bpy.data.objects.new('pipluz', l); sc.collection.objects.link(lo); lo.parent = s.o
        s.cracks = []
        R = random.Random(4)
        def branch(t, a, da, dt, n):
            pts = []
            for i in range(n):
                pts.append(egg_pt(t, a, 1.008)); t += dt + R.uniform(-.13, .13); a += da + R.uniform(-.16, .16)
            return pts
        for spec in ((1.25, -.75, .17, .10, 10), (1.72, -.1, .05, .17, 6), (1.9, .25, .16, -.14, 6)):
            tb = Tube('grieta', spec[4], .016, gold, s.o); s.cracks.append((tb, branch(*spec)))
        s.crack(0)

    def crack(s, k):
        for tb, pts in s.cracks:
            tb.o.hide_render = k <= 0
            n = max(1e-3, k) * (len(pts) - 1); out = []
            for i in range(len(pts)):
                x = min(i, n); j = min(int(x), len(pts) - 2); out.append(pts[j].lerp(pts[j + 1], x - j))
            tb.set(out)

    def pose(s, loc, rot=(0, 0, 0), sq=1., glow=1.):
        s.o.location = loc; s.o.rotation_quaternion = Euler(rot).to_quaternion()
        s.o.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        s.o.active_material.node_tree.nodes['brillo'].inputs[1].default_value = .62 * glow; s.l.energy = 75 * glow


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def K(f, *ks):
    """Claves (fotograma, valor) con suavizado entre ellas."""
    if f <= ks[0][0]: return V(ks[0][1]) if hasattr(ks[0][1], '__len__') else ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if f <= b:
            t = ease((f - a) / (b - a))
            return V(x).lerp(V(y), t) if hasattr(x, '__len__') else x + (y - x) * t
    return V(ks[-1][1]) if hasattr(ks[-1][1], '__len__') else ks[-1][1]
