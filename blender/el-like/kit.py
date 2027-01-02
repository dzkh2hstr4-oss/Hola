"""Clay-toon character + prop kit for Blender (bpy). Everything procedural."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

V = Vector
MATS = {}


def hexc(h):
    h = h.lstrip("#"); h = "".join(c * 2 for c in h) if len(h) == 3 else h
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


def mat(h, rough=.55, emit=0, name=None, spec=.35, bump=0, alpha=1):
    k = (h, rough, emit, spec, bump, alpha)
    if k in MATS:
        return MATS[k]
    m = bpy.data.materials.new(name or h)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(h)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = hexc(h)
        b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9
        n.inputs["Detail"].default_value = 1
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = .05
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    MATS[k] = m
    return m


def stripes(h1, h2, scale=6, axis=0, rough=.7):
    """Hard stripes along an object axis (scarf, wood, curtain)."""
    m = bpy.data.materials.new("stripes")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV" if axis == 3 else "Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = scale
    nt.links.new(sep.outputs[0 if axis == 3 else axis], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .5
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = hexc(h1); mx.inputs[7].default_value = hexc(h2)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def wood(h1, h2, scale=3):
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale * 4, scale * 4, scale * .35)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Detail"].default_value = 1
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = hexc(h1)
    r.color_ramp.elements[1].position = .65; r.color_ramp.elements[1].color = hexc(h2)
    nt.links.new(n.outputs["Fac"], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m


def img_mat(img, emit=1.0):
    m = bpy.data.materials.new("screen")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = emit
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- objects
def link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.context.scene.collection.objects.link(o)
    o.parent = getattr(parent, "o", parent)
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    return o


def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), name="e"):
    return link(bpy.data.objects.new(name, None), parent, loc, rot)


_cache = {}


def from_bm(name, bm, material, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(material)
    return bpy.data.objects.new(name, me)


def sphere(material, parent=None, loc=(0, 0, 0), scale=1, rot=(0, 0, 0), seg=32):
    k = ("s", material.name, seg)
    if k not in _cache:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1)
        _cache[k] = from_bm("sph", bm, material).data
    return link(bpy.data.objects.new("sph", _cache[k]), parent, loc, rot, scale)


def box(material, parent=None, loc=(0, 0, 0), size=(1, 1, 1), rot=(0, 0, 0), bevel=.03, seg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bevel = min(bevel, min(size) * .48)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect="EDGES")
    o = from_bm("box", bm, material, smooth=False)
    if bevel > 0:
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        md = o.modifiers.new("wn", "WEIGHTED_NORMAL"); md.keep_sharp = False
    return link(o, parent, loc, rot)


def lathe(material, prof, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, seg=40, sy=1.0):
    """prof = [(radius,z)...] revolve around Z; sy flattens y."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((max(r, 1e-4) * math.cos(a * 2 * math.pi / seg), max(r, 1e-4) * sy * math.sin(a * 2 * math.pi / seg), z)) for a in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return link(from_bm("lathe", bm, material), parent, loc, rot, scale)


def smooth_prof(pts, n=6):
    """Catmull-Rom subdivide a profile."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def capsule(material, r1, r2, L, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=24):
    """Tapered capsule from origin down -Z to length L."""
    p = [(r1 * math.sin(a), r1 * math.cos(a)) for a in [i * math.pi / 2 / 6 for i in range(7)]]
    p += [(r2 * math.cos(a), -L - r2 * math.sin(a)) for a in [i * math.pi / 2 / 6 for i in range(7)]]
    return lathe(material, p[::-1], parent, loc, rot, seg=seg)


def torus(material, R, r, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, seg=40, mseg=14):
    bm = bmesh.new()
    vs = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
           for b in [j * 2 * math.pi / mseg for j in range(mseg)]] for a in [i * 2 * math.pi / seg for i in range(seg)]]
    uv = bm.loops.layers.uv.new()
    for i in range(seg):
        for j in range(mseg):
            f = bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % mseg], vs[i][(j + 1) % mseg]))
            for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uv].uv = (u / seg, v / mseg)
    return link(from_bm("tor", bm, material), parent, loc, rot, scale)


def cone(material, r, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=16, r2=0.0):
    return lathe(material, [(r * .9, -h * .03), (r, 0), (r * .55 + r2 * .5, h * .5), (max(r2, r * .1), h * .95), (r * .03 + r2 * .8, h)], parent, loc, rot, seg=seg)


def quad(material, w, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), curve=0):
    """XZ plane facing -Y with UVs; rounded corners via curve radius."""
    bm = bmesh.new()
    pts = []
    if curve:
        for cx, cz, a0 in ((w / 2 - curve, h / 2 - curve, 0), (-w / 2 + curve, h / 2 - curve, 90), (-w / 2 + curve, -h / 2 + curve, 180), (w / 2 - curve, -h / 2 + curve, 270)):
            for k in range(7):
                a = math.radians(a0 + 15 * k)
                pts.append((cx + curve * math.cos(a), cz + curve * math.sin(a)))
    else:
        pts = [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)]
    f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts][::-1])
    uv = bm.loops.layers.uv.new()
    for l in f.loops:
        l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.z / h + .5)
    f.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    return link(from_bm("quad", bm, material, False), parent, loc, rot)


def aim(o, a, b, roll=0):
    """Place o at a with local -Z pointing to b (parent space)."""
    d = V(b) - V(a)
    q = d.to_track_quat("-Z", "Y")
    o.location = a
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q


def two_bone(a, t, l1, l2, pole):
    """elbow position + clamped end"""
    a = V(a); t = V(t); d = t - a
    L = max(min(d.length, (l1 + l2) * .999), abs(l1 - l2) + .01)
    n = d.normalized() if d.length > 1e-5 else V((0, 0, -1))
    t = a + n * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    p = V(pole); p = p - n * p.dot(n)
    p = p.normalized() if p.length > 1e-4 else V((0, 1, 0))
    return a + n * x + p * h, t


def show(root, on):
    root.hide_render = not on
    for c in root.children:
        show(c, on)


# ---------------------------------------------------------------- hands
class Hand:
    """Blocky segmented clay hand. Local: fingers along -Z, palm facing -Y (front)."""

    def __init__(s, skin, parent, side, k=1.0, claw=None):
        s.root = empty(parent, name="hand")
        s.side = side
        e = empty(s.root); e.scale = (k,) * 3
        box(skin, e, (0, 0, -.06), (.125, .055, .12), bevel=.022)
        s.f = []
        for i, x in enumerate((-.045, -.015, .015, .045)):
            j = empty(e, (x, 0, -.115))
            L = (.05, .058, .056, .045)[i]
            box(skin, j, (0, 0, -L / 2), (.027, .036, L), bevel=.011)
            j2 = empty(j, (0, 0, -L))
            box(skin, j2, (0, 0, -L / 2 + .003), (.025, .033, L), bevel=.011)
            if claw:
                cone(claw, .013, .05, j2, (0, 0, -L), (math.pi, 0, 0), seg=10)
            s.f.append((j, j2))
        th = empty(e, (.06 * side, -.01, -.035), (0, -math.radians(38) * side, 0))
        box(skin, th, (0, 0, -.03), (.032, .036, .062), bevel=.013)
        t2 = empty(th, (0, 0, -.06))
        box(skin, t2, (0, 0, -.018), (.028, .033, .045), bevel=.012)
        s.th = (th, t2)

    def pose(s, curl=.3, point=0, spread=0, thumb=0):
        for i, (a, b) in enumerate(s.f):
            c = curl
            if point and i == (3 if s.side > 0 else 0):
                c = curl * (1 - point)
            a.rotation_euler = (-c * 1.3, spread * (i - 1.5) * -.16, 0)
            b.rotation_euler = (-c * 1.45, 0, 0)
        s.th[0].rotation_euler = (-thumb * .8, -math.radians(38 - 25 * thumb) * s.side, 0)


# ---------------------------------------------------------------- person
class Person:
    """Root at the floor, faces -Y. Height ~1.95 (big toon head)."""

    def __init__(s, cfg):
        s.c = c = dict(skin="#F2B48C", nose="#F0826A", top="#E39A22", pants="#3E8294", shoes="#D8352F", hair="#5E2A22", iris="#2E6E73",
                       belly=1.0, leg=.78, torso=.56, head=1.0, width=1.0, ears=True, mouthc="#4A1418")
        c.update(cfg)
        sk = s.skin = mat(c["skin"], .5, bump=.12)
        top = mat(c["top"], .72, bump=.15)
        pan = mat(c["pants"], .7, bump=.12)
        sh = mat(c["shoes"], .5)
        hair = s.hair = mat(c["hair"], .5, bump=.1)
        w = c["width"]
        s.root = empty(name="person")
        s.hips = empty(s.root, (0, 0, c["leg"] + .06))
        s.legL = c["leg"] / 2
        b = c["belly"]; T = s.T = c["torso"]
        s.spine = empty(s.hips)
        prof = smooth_prof([(.02, -.07), (.17 * b, -.065), (.2 * b, -.02), (.205 * b, .06), (.212 * b, .2), (.205 * (b * .6 + .4), .36), (.17, .48), (.1, .55), (.05, .565)])
        lathe(top, [(r * w, z * T / .56) for r, z in prof], s.spine, sy=.78)
        torus(top, .2 * b * w, .022, s.spine, (0, 0, -.02), scale=(1, .8, 1.2))
        lathe(pan, smooth_prof([(.02, -.16), (.13, -.14), (.185 * b * w, -.06), (.19 * b * w, .02), (.1, .04)]), s.hips, sy=.8)
        # legs
        s.legs = []
        for sd in (-1, 1):
            up = capsule(pan, .1 * w, .078 * w, s.legL, s.root)
            lo = capsule(pan, .078 * w, .062 * w, s.legL - .03, s.root)
            torus(pan, .066 * w, .014, lo, (0, 0, -s.legL + .04))
            ft = empty(s.root)
            white = mat("#F4EDE4", .5)
            lathe(sh, smooth_prof([(.02, .0), (.09, .0), (.1, .03), (.085, .08), (.05, .11), (.01, .12)]), ft, (0, -.055, -.055), scale=(.85, 1.45, 1))
            lathe(white, [(.02, -.006), (.1, -.006), (.105, .01), (.1, .026), (.02, .026)], ft, (0, -.055, -.062), scale=(.87, 1.47, 1))
            sphere(white, ft, (0, -.165, -.03), (.06, .04, .035))
            s.legs.append((up, lo, ft, sd))
        # arms
        s.arms = []
        s.ua, s.fa = .265, .235
        s.shx = .2 * w + .012
        for sd in (-1, 1):
            up = capsule(top, .088, .072, s.ua, s.spine)
            lo = capsule(top, .072, .056, s.fa - .05, s.spine)
            torus(top, .05, .019, lo, (0, 0, -s.fa + .03))
            h = Hand(sk, s.spine, sd)
            s.arms.append((up, lo, h, sd))
        # head
        s.neck = empty(s.spine, (0, 0, .55 * T / .56))
        capsule(sk, .075, .08, .1, s.neck, (0, 0, .09))
        s.head = empty(s.neck, (0, 0, .06))
        hk = c["head"]
        H = s.H = empty(s.head); H.scale = (hk,) * 3
        # egg: jaw narrower, centre z=.27
        lathe(sk, smooth_prof([(.01, 0), (.1, .012), (.175, .07), (.215, .17), (.232, .29), (.215, .41), (.15, .5), (.07, .54), (.01, .55)], 5), H, sy=.9, seg=48)
        if c["ears"]:
            for sd in (-1, 1):
                sphere(sk, H, (.226 * sd, .02, .25), (.028, .04, .055))
        # eyes
        s.eyes = []
        whi = mat("#FBF8F2", .18, spec=.6)
        iris = mat(c["iris"], .2); pup = mat("#0B0B10", .12, spec=.8); hi = mat("#FFFFFF", .3, emit=1.2)
        lid = mat(c.get("lid", c["skin"]), .5)
        for sd in (-1, 1):
            e = empty(H, (.083 * sd, -.168, .335))
            sphere(whi, e, scale=(.066, .058, .066))
            g = empty(e)
            gi = empty(g, (0, -.0555, 0))
            sphere(iris, gi, (0, .004, 0), (.03, .008, .03), seg=24)
            sphere(pup, gi, (0, 0, 0), (.017, .0065, .017), seg=20)
            sphere(hi, gi, (.009, -.005, .011), (.0062, .003, .0062), seg=12)
            # lids: half shells
            lids = []
            for up in (1, -1):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=1)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context="VERTS")
                o = from_bm("lid", bm, lid)
                md = o.modifiers.new("so", "SOLIDIFY"); md.thickness = .06; md.offset = 1
                p = empty(e)
                link(o, p, scale=(.0685, .061, .0685))
                lids.append(p)
            if c.get("lashes"):
                for k in (-1, 0, 1):
                    l = cone(pup, .006, .035, lids[0], (.05 * sd + .016 * k * sd, -.046 + .008 * abs(k), .004), (math.radians(75), 0, math.radians(35 * sd + 18 * k * sd)), seg=8)
            s.eyes.append((e, g, lids, sd))
        # brows: clay beads
        s.brows = []
        for sd in (-1, 1):
            b0 = empty(H, (.088 * sd, -.212, .43))
            for k in range(5):
                u = (k - 2) / 2
                box(hair, b0, (u * .048, abs(u) * .012, -.011 * u * u), (.03, .03, .03 - .004 * abs(u)), rot=(0, -.15 * u, .2 * u * sd), bevel=.011)
            s.brows.append((b0, sd))
        # nose
        nk = c.get("nosek", 1)
        nm = mat(c["nose"], .45, bump=.1)
        s.nose = sphere(nm, H, (0, -.245, .262), (.06 * nk, .058 * nk, .058 * nk))
        for sd in (-1, 1):
            sphere(nm, H, (.04 * sd * nk, -.222, .245), .026 * nk, seg=20)
        # mouth
        s.mouth = empty(H, (0, -.202, .135), (math.radians(-14), 0, 0))
        s.mo = empty(s.mouth)
        mc = mat(c["mouthc"], .6)
        lip = mat(c.get("lip", c["nose"]), .5)
        sphere(lip, s.mo, (0, .01, 0), (.064, .016, .036))
        sphere(mc, s.mo, (0, .0, 0), (.055, .017, .028))
        s.teeth = sphere(mat("#FFFDF5", .3), s.mo, (0, -.002, .0145), (.04, .016, .0095), seg=20)
        s.tongue = sphere(mat("#D9565A", .5), s.mo, (0, -.003, -.016), (.03, .016, .011), seg=20)
        s.extra = {}
        s.P = {}

    # ---- parts
    def bubbles(s, spots, r, material=None, parent=None):
        g = empty(parent or s.H)
        rnd = random.Random(4)
        for p in spots:
            k = r * (p[3] if len(p) > 3 else 1) * rnd.uniform(.92, 1.1)
            sphere(material or s.hair, g, p[:3], (k, k, k), seg=24)
        return g

    def pose(s, **k):
        """All pose params. Hands in spine space, feet in root space."""
        d = dict(loc=(0, 0, 0), rot=(0, 0, 0), hips=(0, 0, 0), hrot=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0), look=(0, 0), blink=0, lidlow=0, brow=0, browin=0,
                 mouth=0, wide=1, smile=0, lh=(-.3, -.1, -.02), rh=(.3, -.1, -.02), lhr=None, rhr=None, lcurl=.62, rcurl=.62, lpoint=0, rpoint=0,
                 lf=(-.1, 0, .065), rf=(.1, 0, .065), lfr=(0, 0, 0), rfr=(0, 0, 0), stretch=1, eyek=1, elbow=(0, .6, -.5), knee=(0, -1, 0), pupil=1, spread=0)
        d.update(k)
        s.P = d
        r = s.root
        r.location = d["loc"]; r.rotation_euler = d["rot"]
        st = d["stretch"]
        r.scale = (1 / math.sqrt(st), 1 / math.sqrt(st), st)
        hz = s.c["leg"] + .04
        hp = V((d["hips"][0], d["hips"][1], hz + d["hips"][2]))
        s.hips.location = hp; s.hips.rotation_euler = d["hrot"]
        s.spine.rotation_euler = d["spine"]
        HM = Matrix.Translation(hp) @ Euler(d["hrot"]).to_matrix().to_4x4()
        for (up, lo, ft, sd), f, fr in zip(s.legs, (d["lf"], d["rf"]), (d["lfr"], d["rfr"])):
            a = HM @ V((.1 * sd * s.c["width"], 0, -.03))
            kn, t = two_bone(a, V(f), s.legL, s.legL, d["knee"])
            aim(up, a, kn); aim(lo, kn, t)
            ft.location = t; ft.rotation_euler = fr
        for (up, lo, h, sd), t, hr, cu, po in zip(s.arms, (d["lh"], d["rh"]), (d["lhr"], d["rhr"]), (d["lcurl"], d["rcurl"]), (d["lpoint"], d["rpoint"])):
            a = V((s.shx * sd, 0, .44 * s.T / .56))
            # hands are given relative to the chest centre
            tt = V(t) + V((0, 0, .44 * s.T / .56))
            kk = min(1.4, max(1, (tt - a).length / ((s.ua + s.fa) * .985))); up.scale.z = lo.scale.z = kk
            el, t2 = two_bone(a, tt, s.ua * kk, s.fa * kk, (d["elbow"][0] + .5 * sd, d["elbow"][1], d["elbow"][2]))
            aim(up, a, el); aim(lo, el, t2)
            h.root.location = t2
            if hr is None:
                h.root.rotation_mode = "QUATERNION"; h.root.rotation_quaternion = (t2 - el).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), 1.1 * sd)
            else:
                h.root.rotation_mode = "XYZ"; h.root.rotation_euler = hr
            h.pose(cu, po, d["spread"])
        hr = d["head"]
        s.neck.rotation_euler = (hr[0] * .4, hr[1] * .4, hr[2] * .4)
        s.head.rotation_euler = (hr[0] * .6, hr[1] * .6, hr[2] * .6)
        lx, lz = d["look"]
        for e, g, lids, sd in s.eyes:
            e.scale = (d["eyek"],) * 3
            g.rotation_euler = (-lz * .5, 0, lx * .55)
            for c in g.children:
                c.scale = (d["pupil"],) * 3
            bl = d["blink"]
            lids[0].rotation_euler = (math.radians(-62 + 0) + math.radians(86) * max(bl, d["lidlow"] * .8), 0, 0)
            lids[1].rotation_euler = (math.radians(180 + 68 - 46 * bl), 0, 0)
        for b0, sd in s.brows:
            b0.location = (.088 * sd, -.212 + .0, .432 + s.c.get("browz", 0) + d["brow"] * .035 * s.c.get("browk", 1))
            b0.rotation_euler = (0, d["browin"] * .5 * sd, .32 * sd)
        m = d["mouth"]
        s.mo.scale = ((.72 + .28 * d["wide"]) * (1 - .18 * m), 1, .2 + 1.35 * m)
        s.mouth.location = (0, -.202 + .006 * m, .135 - .014 * m)


def curls(extra_low=True):
    """Curly afro like the reference: dome of balls around crown + sides."""
    out = []
    for ring, (z, n, off) in enumerate(((.5, 11, 0), (.575, 7, .3), (.62, 2, .5))):
        rad = (.208, .125, .045)[ring]
        for i in range(n):
            a = (i + off) * 2 * math.pi / n + .28
            out.append((rad * math.cos(a), rad * .95 * math.sin(a) + .02, z, 1.05))
    for i in range(9):  # back & sides
        a = math.radians(-8 + i * 196 / 8)
        out.append((.235 * math.cos(a), .215 * math.sin(a) + .035, .4, 1))
        out.append((.235 * math.cos(a), .215 * math.sin(a) + .045, .29, .95))
        if extra_low:
            out.append((.2 * math.cos(a), .19 * math.sin(a) + .05, .185, .8))
    return out


def moustache(p):
    g = empty(p.H, (0, -.238, .182))
    for sd in (-1, 1):
        for k in range(6):
            u = k / 5
            box(p.hair, g, (sd * (.014 + .088 * u), .008 + .04 * u * u, -.006 + .01 * math.sin(u * 3) - .034 * u * u), (.028, .03, .04 - .017 * u), rot=(0, sd * (.35 + .5 * u), sd * .5 * u), bevel=.012)
    return g


def freckles(p, col="#D9694F"):
    m = mat(col, .5)
    for sd in (-1, 1):
        for x, z in ((.118, .245), (.142, .232), (.128, .215), (.152, .25)):
            y = -math.sqrt(max(0, 1 - (x / .228) ** 2)) * .9 * .226
            sphere(m, p.H, (x * sd, y, z), .0062, seg=10)


def balaclava(p, h, pom=None):
    """Knit ski mask with an oval face opening; returns group (toggle with show)."""
    m = mat(h, .85, bump=.35)
    g = empty(p.H, (0, .008, 0))
    bm = bmesh.new()
    prof = smooth_prof([(.12, -.02), (.19, .05), (.232, .17), (.25, .29), (.232, .425), (.165, .52), (.08, .565), (.001, .575)], 6)
    seg = 72
    rings = [[bm.verts.new((r * math.cos(a * 2 * math.pi / seg), r * .92 * math.sin(a * 2 * math.pi / seg), z)) for a in range(seg)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    cz, rx, rz = .262, .172, .186
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0 and (f.calc_center_median().x / rx) ** 2 + ((f.calc_center_median().z - cz) / rz) ** 2 < 1], context="FACES")
    o = from_bm("bal", bm, m)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .012; md.offset = 1
    link(o, g)
    # rolled trim following the surface
    def R(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
        return .1
    bm = bmesh.new(); N = 64; M = 10; vs = []
    def pt(a):
        x = rx * 1.01 * math.cos(a); z = cz + rz * 1.01 * math.sin(a); r = R(z) + .006
        return V((x, -.92 * math.sqrt(max(r * r - x * x, 1e-5)), z))
    for i in range(N):
        a = i * 2 * math.pi / N; c = pt(a); t = (pt(a + .02) - pt(a - .02)).normalized()
        n = V((c.x, c.y, (c.z - .27) * .6)).normalized(); bi = t.cross(n).normalized()
        vs.append([bm.verts.new(c + .019 * (n * math.cos(b) + bi * math.sin(b))) for b in [j * 2 * math.pi / M for j in range(M)]])
    for i in range(N):
        for j in range(M):
            bm.faces.new((vs[i][j], vs[(i + 1) % N][j], vs[(i + 1) % N][(j + 1) % M], vs[i][(j + 1) % M]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    link(from_bm("trim", bm, m), g)
    torus(m, .135, .028, g, (0, 0, -.02), scale=(1, .92, 1.2))
    if pom:
        pm = mat(pom, .9, bump=.5)
        pg = empty(g, (0, 0, .6))
        rnd = random.Random(2)
        for k in range(26):
            z = 1 - 2 * (k + .5) / 26; a = k * 2.4; q = math.sqrt(1 - z * z)
            sphere(pm, pg, (.045 * q * math.cos(a), .045 * q * math.sin(a), .03 + .045 * z), .03 * rnd.uniform(.8, 1.15), seg=14)
        p.pom = pg
    return g


def protagonist():
    p = Person(dict())
    p.curl = p.bubbles(curls(), .068)
    p.nape = p.bubbles([(x, .2 - abs(x) * .35, .0 + abs(x) * .1, .75) for x in (-.15, -.075, 0, .075, .15)], .062)
    moustache(p); freckles(p)
    sc = stripes("#E4574E", "#F7E6D8", 13, 3)
    p.ring = torus(sc, .108, .055, p.spine, (0, 0, .56), scale=(1, .95, 1.05))
    st2 = stripes("#E4574E", "#F7E6D8", 22, 0)
    t = empty(p.spine, (.085, -.165, .5), (math.radians(-9), math.radians(-5), 0)); p.tail = t
    box(st2, t, (0, 0, -.14), (.1, .03, .3), bevel=.014)
    box(mat("#E39A22", .72, bump=.15), p.spine, (0, -.158, .1), (.21, .03, .12), rot=(math.radians(3), 0, 0), bevel=.014)
    p.mask = balaclava(p, "#23242E")
    return p


def accomplice():
    p = Person(dict(skin="#DE9A6C", nose="#E07A52", top="#4E9A5B", pants="#6A4B8A", shoes="#F0B429", hair="#D9A03C", iris="#5A3A1E", belly=1.28, leg=.62, torso=.54, head=1.04, width=1.04, nosek=1.12, lid="#C98659"))
    g = empty(p.H, (0, -.2, .05))
    for x in (-.04, 0, .04):
        sphere(p.hair, g, (x, .01 + abs(x) * .3, abs(x) * .4), (.03, .03, .042))
    box(mat("#4E9A5B", .72, bump=.15), p.spine, (0, -.2, .1), (.25, .035, .13), bevel=.014)
    torus(mat("#438650", .75, bump=.15), .12, .045, p.spine, (0, .02, .53), (math.radians(12), 0, 0), scale=(1.1, 1, 1))
    cr = mat("#F7EFE0", .7)
    for sd in (-1, 1):
        capsule(cr, .009, .009, .13, p.spine, (.045 * sd, -.17, .47), (math.radians(-12), 0, 0), seg=10)
    p.mask = balaclava(p, "#D7322E", "#FBF6EE")
    return p


def ex():
    p = Person(dict(skin="#F6C3A3", nose="#F08E7E", top="#B79BE0", pants="#B79BE0", shoes="#FF8FB1", hair="#8E2F4E", iris="#4A7F3F", belly=.9, leg=.74, torso=.52, head=1.0, width=.92, nosek=.62, lashes=True, lip="#D9485F", lid="#E9A7C0"))
    # bob of bubbles + top bun
    sp = []
    for z, n, r, k in ((.5, 11, .2, 1.05), (.57, 7, .12, 1.05), (.61, 2, .04, 1)):
        for i in range(n):
            a = (i + .5) * 2 * math.pi / n + math.pi / 2
            sp.append((r * math.cos(a), r * .95 * math.sin(a) + .025, z, k))
    for z, k in ((.41, 1.05), (.31, 1.05), (.21, 1.08), (.11, 1.1), (.02, 1.0)):
        for i in range(9):
            a = math.radians(-14 + i * 208 / 8)
            sp.append((.235 * math.cos(a), .215 * math.sin(a) + .05, z, k))
    p.bubbles(sp, .07)
    p.bun = p.bubbles([(.05 * math.cos(a), .05 + .05 * math.sin(a), .7 + b, 1) for a in (0, 2.1, 4.2) for b in (0, .05)], .065)
    # sleep mask pushed up on the forehead
    sm = mat("#FFD166", .6, bump=.1)
    torus(sm, .243, .012, p.H, (0, .018, .5), (math.radians(-8), 0, 0), scale=(.98, .95, 1.6))
    for sd in (-1, 1):
        sphere(sm, p.H, (.066 * sd, -.215, .505), (.066, .025, .047), rot=(math.radians(-22), 0, .25 * sd))
    # cheeks + polka dots
    for sd in (-1, 1):
        sphere(mat("#F59A92", .6), p.H, (.14 * sd, -.157, .215), (.03, .012, .024), rot=(0, 0, .75 * sd))
    dots = mat("#FFF3E2", .6)
    rnd = random.Random(5)
    for k in range(34):
        a = rnd.uniform(0, 2 * math.pi); z = rnd.uniform(.02, .42); r = (.187 if z < .3 else .187 - .22 * (z - .3)) * .9 / .9
        sphere(dots, p.spine, (r * .9 * math.cos(a), r * .7 * math.sin(a), z * .93), .014, seg=10)
    torus(mat("#F4E9FF", .7), .095, .022, p.spine, (0, -.01, .5), (math.radians(8), 0, 0))
    return p


def cop():
    p = Person(dict(skin="#E8A27C", nose="#E5705C", top="#3564B0", pants="#22355E", shoes="#1B1B22", hair="#8C8A90", iris="#3A4F86", belly=1.2, leg=.8, torso=.6, head=1.02, width=1.1, nosek=1.05, browz=-.022, browk=.3))
    moustache(p)
    p.bubbles([(.235 * math.cos(a), .2 * math.sin(a) + .04, z, .7) for a in [math.radians(-5 + i * 19) for i in range(11)] for z in (.33, .25)], .06)
    nv = mat("#22355E", .6, bump=.1); gd = mat("#FFC93C", .3, spec=.7); bk = mat("#17171D", .35, spec=.6)
    cap = empty(p.H, (0, .01, .44), (math.radians(4), 0, 0))
    lathe(nv, smooth_prof([(.01, -.01), (.235, -.01), (.24, .02), (.238, .07), (.29, .12), (.3, .155), (.22, .19), (.1, .205), (.01, .207)]), cap, sy=.95)
    torus(bk, .243, .018, cap, (0, 0, .03), scale=(1, .95, 1.6))
    lathe(bk, [(.01, 0), (.2, 0), (.215, .008), (.2, .016), (.01, .016)], cap, (0, -.13, .0), (math.radians(14), 0, 0), scale=(.95, .9, 1))
    for k in range(6):
        a = k * math.pi / 3
        cone(gd, .018, .038, cap, (.0 + 0, -.262, .1), (0, a, 0), seg=4)
    sphere(gd, cap, (0, -.262, .1), (.03, .016, .03))
    sphere(gd, p.spine, (.1, -.19, .36), (.04, .016, .045), rot=(0, 0, .25))
    torus(bk, .242, .024, p.spine, (0, 0, .0), scale=(1.09, .86, 1.5))
    box(gd, p.spine, (0, -.222, .0), (.075, .025, .06), bevel=.01)
    box(nv, p.spine, (-.0, -.168, .36), (.045, .03, .2), rot=(math.radians(-10), 0, 0), bevel=.012)
    # toy blaster in right hand
    g = p.gun = empty(p.arms[1][2].root, (0, -.03, -.1))
    gm = mat("#39404F", .35, spec=.6); og = mat("#FF7A2E", .4)
    box(gm, g, (0, -.035, -.11), (.05, .062, .26), bevel=.014)
    box(gm, g, (0, .03, -.01), (.042, .12, .06), bevel=.012)
    lathe(og, [(.02, 0), (.03, 0), (.03, .05), (.02, .05)], g, (0, -.035, -.285), seg=18)
    p.flash = empty(g, (0, -.035, -.32))
    fm = mat("#FFD84A", .5, emit=9); fo = mat("#FF8A1E", .5, emit=5)
    for k in range(7):
        a = k * 2 * math.pi / 7
        cone(fm, .016, .06 + .03 * (k % 2), p.flash, (0, 0, 0), (math.radians(125), 0, a), seg=6)
    sphere(fo, p.flash, scale=.026, seg=12)
    cone(fm, .03, .15, p.flash, (0, 0, 0), (math.pi, 0, 0), seg=8)
    return p


# ---------------------------------------------------------------- monster
class Monster:
    def __init__(s):
        pu = mat("#7A35C4", .5, bump=.25); dk = mat("#5A229A", .5, bump=.2); ins = mat("#4A0D26", .6); tt = mat("#FFF8E6", .3, spec=.5)
        ye = mat("#FFD21F", .25, emit=.55); pup = mat("#120818", .15); tng = mat("#E0517A", .45)
        s.root = empty(name="monster")
        s.body = empty(s.root)
        lathe(pu, smooth_prof([(.02, 0), (.42, .0), (.52, .12), (.54, .4), (.5, .75), (.44, 1.0), (.3, 1.1), (.02, 1.12)]), s.body, sy=.85, seg=48)
        sphere(mat("#A56BE6", .6, bump=.2), s.body, (0, -.2, .48), (.36, .3, .4))
        for sd in (-1, 1):
            lathe(dk, smooth_prof([(.02, 0), (.17, 0), (.18, .05), (.12, .14), (.02, .17)]), s.root, (.24 * sd, -.16, 0), scale=(1, 1.4, 1))
            for k in (-1, 0, 1):
                cone(tt, .03, .09, s.root, (.24 * sd + .07 * k, -.38, .04), (math.radians(100), 0, 0), seg=10)
        # head: two hinged bowls, hinge at the back
        s.head = empty(s.body, (0, 0, 1.0))
        R = .5
        s.jaw = empty(s.head, (0, .3, .14)); s.top = empty(s.head, (0, .3, .14))
        def bowl(up, m, k, parent, zk=None):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -.02], context="VERTS")
            o = from_bm("bowl", bm, m)
            return link(o, parent, (0, -.3, 0), scale=(R * k, R * k * .95, R * k * (zk or (.95 if up > 0 else .62))))
        bowl(1, pu, 1, s.top); bowl(1, ins, .93, s.top, .6); bowl(-1, pu, 1, s.jaw); bowl(-1, ins, .93, s.jaw)
        torus(pu, R * .965, .035, s.top, (0, -.3, 0), scale=(1, .95, 1)); torus(pu, R * .965, .035, s.jaw, (0, -.3, 0), scale=(1, .95, 1))
        for up, par, n in ((1, s.top, 13), (-1, s.jaw, 11)):
            for k in range(n):
                a = math.radians(-180 + 180 * (k + .5) / n)
                h = .15 if k % 2 else .105
                cone(tt, .05, h, par, (R * .93 * math.cos(a), -.3 + R * .89 * math.sin(a), 0), (math.pi if up > 0 else 0, 0, 0), seg=10)
        s.tongue = sphere(tng, s.jaw, (0, -.38, -.1), (.22, .33, .08))
        # eyes
        s.eyes = []
        for x, z, r in ((-.17, .36, .125), (.17, .36, .125), (0, .47, .085)):
            e = empty(s.top, (x, -.3 - math.sqrt(max(0, 1 - (x / .5) ** 2 - (z / .5) ** 2 * .95)) * .44 - .03, z))
            sphere(ye, e, scale=r)
            g = empty(e); sphere(pup, g, (0, -r * .93, 0), (r * .2, r * .12, r * .62), seg=20)
            s.eyes.append(g)
            if r > .1:
                b = box(dk, e, (0, -r * .6, r * .85), (r * 2.3, .09, .06), rot=(.2, (.42 if x < 0 else -.42), 0), bevel=.025)
        rnd = random.Random(8)
        for par, n, zr in ((s.top, 26, 1), (s.body, 30, 0)):
            for k in range(n):
                if zr:
                    a = rnd.uniform(-.25, math.pi + .25); ph = rnd.uniform(.15, 1.35)
                    nrm = V((math.cos(a) * math.cos(ph), math.sin(a) * math.cos(ph), math.sin(ph))); pos = V((0, -.3, 0)) + V((nrm.x * R, nrm.y * R * .95, nrm.z * R * .95)) * .96
                else:
                    a = rnd.uniform(-.5, math.pi + .5); z = rnd.uniform(.15, .95)
                    nrm = V((math.cos(a), math.sin(a), .25)).normalized(); pos = V((math.cos(a) * .5, math.sin(a) * .43, z))
                cone(dk, .055, rnd.uniform(.14, .24), par, pos, nrm.to_track_quat("Z", "Y").to_euler(), seg=10)
        for sd in (-1, 1):
            h = cone(mat("#F2D6A2", .4), .075, .3, s.top, (.3 * sd, -.24, .4), (0, math.radians(32) * sd, 0), seg=16)
        s.arms = []
        for sd in (-1, 1):
            up = capsule(pu, .115, .085, .42, s.body); lo = capsule(pu, .085, .07, .36, s.body)
            h = Hand(pu, s.body, sd, 1.75, claw=tt)
            s.arms.append((up, lo, h, sd))

    def pose(s, loc=(0, 0, 0), rot=(0, 0, 0), open=0, lh=(-.62, -.2, .35), rh=(.62, -.2, .35), look=(0, 0), stretch=1, squash=1, lean=0, scale=1, curl=.35, lhr=None, rhr=None, spread=.6, headx=0, jaw=9, lift=0):
        s.head.location = (0, 0, 1.0 + lift)
        s.root.location = loc; s.root.rotation_euler = rot
        q = math.sqrt(stretch) / squash
        s.root.scale = (scale / q, scale / q, scale * stretch)
        s.body.rotation_euler = (lean, 0, 0)
        s.head.rotation_euler = (headx, 0, 0)
        s.top.rotation_euler = (-open * .85, 0, 0); s.jaw.rotation_euler = (min(jaw, open * .5), 0, 0)
        for g in s.eyes:
            g.rotation_euler = (-look[1] * .5, 0, look[0] * .5)
        for (up, lo, h, sd), t, hr in zip(s.arms, (lh, rh), (lhr, rhr)):
            a = V((.44 * sd, 0, .88)); el, t2 = two_bone(a, V(t), .42, .36, (.7 * sd, .5, -.3))
            aim(up, a, el); aim(lo, el, t2)
            h.root.location = t2
            if hr is None:
                h.root.rotation_mode = "QUATERNION"; h.root.rotation_quaternion = (t2 - el).to_track_quat("-Z", "Y")
            else:
                h.root.rotation_mode = "XYZ"; h.root.rotation_euler = hr
            h.pose(curl, 0, spread)


class Phone:
    """Origin at centre, screen facing -Y, 0.2 x 0.42."""

    def __init__(s, img):
        s.root = empty(name="phone")
        s.g = empty(s.root)
        box(mat("#2B2D3A", .3, spec=.6), s.g, (0, .012, 0), (.2, .024, .42), bevel=.011)
        s.screen = quad(img_mat(img, 1.15), .184, .404, s.g, (0, -.0006, 0), curve=.018)
