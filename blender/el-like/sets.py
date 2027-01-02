"""Sets and props."""
from kit import *
import numpy as np

R90 = math.pi / 2


class G:
    """Set container: bpy root in .o plus free attributes."""
    def __init__(s, name): s.o = empty(name=name)


def area(parent, loc, target, size, energy, col, name="a"):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = col
    o = link(bpy.data.objects.new(name, l), parent, loc)
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def point(parent, loc, energy, col, r=.15):
    l = bpy.data.lights.new("p", "POINT"); l.energy = energy; l.color = col; l.shadow_soft_size = r
    return link(bpy.data.objects.new("p", l), parent, loc)


def noshadow(o):
    o.visible_shadow = False
    for c in o.children:
        noshadow(c)


def wall_with_hole(m, g, x0, x1, h, y, hx, hz, hw, hh, th=.16):
    """Wall in XZ plane with rectangular hole centred hx,hz."""
    def b(a0, a1, z0, z1):
        if a1 - a0 > .01 and z1 - z0 > .01:
            box(m, g, ((a0 + a1) / 2, y, (z0 + z1) / 2), (a1 - a0, th, z1 - z0), bevel=0)
    b(x0, hx - hw / 2, 0, h); b(hx + hw / 2, x1, 0, h); b(hx - hw / 2, hx + hw / 2, 0, hz - hh / 2); b(hx - hw / 2, hx + hw / 2, hz + hh / 2, h)


def window(g, x, y, z, w, h, frame, open_=0.0, glass=True):
    """Frame + two casements hinged at the sides (swing to -Y)."""
    for sx in (-1, 1):
        box(frame, g, (x + sx * (w / 2 + .03), y, z), (.1, .24, h + .2), bevel=.02)
    for sz in (-1, 1):
        box(frame, g, (x, y, z + sz * (h / 2 + .03)), (w + .16, .24, .1), bevel=.02)
    box(frame, g, (x, y - .14, z - h / 2 - .05), (w + .34, .3, .07), bevel=.025)
    cs = []
    for sx in (-1, 1):
        j = empty(g, (x + sx * w / 2, y - .06, z), (0, 0, sx * open_))
        for a in (0, 1):
            box(frame, j, (-sx * (.03 + a * (w / 2 - .06)), 0, 0), (.055, .05, h), bevel=.012)
        for a in (-1, 0, 1):
            box(frame, j, (-sx * w / 4, 0, a * (h / 2 - .03)), (w / 2, .045, .05), bevel=.012)
        cs.append(j)
    return cs


def curtain(m, g, x, y, z, w, h, seed=0):
    bm = bmesh.new(); nx, nz = 48, 10; vs = []
    for i in range(nx + 1):
        u = i / nx; row = []
        for j in range(nz + 1):
            v = j / nz
            pinch = 1 - .42 * math.exp(-((v - .42) / .16) ** 2)
            row.append(bm.verts.new(((u - .5) * w * pinch, .05 * math.sin(u * 34 + seed) * (.5 + .5 * v) , -v * h)))
        vs.append(row)
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    return link(from_bm("curt", bm, m), g, (x, y, z))


def duvet(m, w, l, body=.3, fold=None):
    """Grid blanket; origin centre, head side +Y."""
    bm = bmesh.new(); nx, ny = 44, 40; vs = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            u = i / nx * 2 - 1; v = j / ny * 2 - 1
            x = u * w / 2; y = v * l / 2
            z = .1 + body * math.exp(-(x / .36) ** 2) + .018 * math.sin(x * 11 + y * 6) * math.cos(y * 8 - x * 3)
            ed = max(0, abs(u) - .86) / .14
            dz = .42 * ed ** 1.6; x = math.copysign(min(abs(x), w / 2 - .0), x)
            if v < -.9:
                dz = max(dz, .4 * ((-.9 - v) / .1) ** 1.6)
            z -= dz
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    o = from_bm("duv", bm, m)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .07; md.offset = 1
    return o


def pillow(m, g, loc, size=(.62, .4, .17), rot=(0, 0, 0)):
    o = box(m, g, loc, size, rot, bevel=min(size) * .47, seg=5)
    return o


def bed(g, x, y1, w, l, woodm, sheet, cover, pil):
    """Headboard at y1. Returns duvet object. Mattress top z=.72."""
    box(woodm, g, (x, y1 - .05, .75), (w + .16, .12, 1.2), bevel=.06)
    box(woodm, g, (x, y1 - l, .48), (w + .12, .09, .34), bevel=.04)
    for sx in (-1, 1):
        box(woodm, g, (x + sx * (w / 2 + .01), y1 - l / 2, .52), (.07, l, .16), bevel=.03)
        for yy in (y1 - .05, y1 - l):
            lathe(woodm, [(.045, 0), (.06, .1), (.06, .45)], g, (x + sx * (w / 2 - .02), yy, 0), seg=16)
    box(sheet, g, (x, y1 - l / 2, .6), (w, l - .1, .24), bevel=.09, seg=4)
    pillow(pil, g, (x, y1 - .36, .8), (w * .62, .46, .2), (math.radians(14), 0, 0))
    d = duvet(cover, w + .16, l * .7)
    link(d, g, (x, y1 - l * .7 / 2 - l * .29, .68))
    return d


def lamp(g, loc, shade, base, k=1.0):
    e = empty(g, loc); e.scale = (k,) * 3
    lathe(base, smooth_prof([(.01, 0), (.09, .0), (.09, .02), (.03, .05), (.05, .13), (.025, .2), (.015, .3)]), e, seg=24)
    sh = lathe(shade, [(.145, .24), (.15, .245), (.1, .44), (.095, .44)], e, seg=28)
    sh.visible_shadow = False
    return e


def skyline(g, y, zbase, seed=1, n=16, spread=14):
    rnd = random.Random(seed)
    cols = ["#2B2E66", "#343878", "#3E3F86", "#272A5C"]
    w1 = mat("#FFD27A", .5, emit=2.2); w2 = mat("#8FC7FF", .5, emit=1.2)
    for k in range(n):
        x = -spread / 2 + spread * (k + rnd.uniform(.2, .8)) / n; h = rnd.uniform(2.2, 6); w = rnd.uniform(.9, 1.5); yy = y + rnd.uniform(0, 2.5)
        box(mat(rnd.choice(cols), .8), g, (x, yy, zbase + h / 2), (w, 1, h), bevel=.03)
        for r in range(int(h / .5)):
            for q in range(3):
                if rnd.random() < .42:
                    box(w1 if rnd.random() < .8 else w2, g, (x + (q - 1) * w * .28, yy - .51, zbase + .35 + r * .5), (.13, .03, .2), bevel=0)


def sky(g, y, z=3, w=60, h=34, top="#141A4A", bot="#6B4FA0"):
    m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = .9
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["UV"], sp.inputs[0]); nt.links.new(sp.outputs[1], r.inputs[0])
    r.color_ramp.elements[0].color = hexc(bot); r.color_ramp.elements[0].position = .38
    r.color_ramp.elements[1].color = hexc(top); r.color_ramp.elements[1].position = .68
    nt.links.new(r.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    q = quad(m, w, h, g, (0, y, z))
    st = mat("#FFFFFF", .5, emit=3)
    rnd = random.Random(3)
    for k in range(46):
        sphere(st, g, (rnd.uniform(-9, 9), y - .3, rnd.uniform(z + 1, z + 11)), rnd.uniform(.02, .05), seg=8)
    return q


def moon(g, loc, r=.7):
    m = mat("#FFF0C4", .8, emit=1.7)
    sphere(m, g, loc, r)
    c = mat("#F2D58E", .8, emit=1.3)
    for a, b, k in ((-.3, .3, .2), (.35, -.1, .14), (-.05, -.4, .17), (.2, .45, .1)):
        sphere(c, g, (loc[0] + a * r, loc[1] - r * .88, loc[2] + b * r), (k * r, .12 * r, k * r), seg=16)


def poster(g, loc, rot, h1, h2, kind=0, s=1.0):
    e = empty(g, loc, rot); e.scale = (s,) * 3
    box(mat("#F7EFE0", .6), e, (0, 0, 0), (.56, .03, .74), bevel=.008)
    box(mat(h1, .6), e, (0, -.014, 0), (.5, .02, .68), bevel=.004)
    m = mat(h2, .6)
    if kind == 0:
        sphere(m, e, (0, -.025, .08), (.15, .012, .15)); box(m, e, (0, -.026, -.2), (.34, .012, .05), bevel=.005)
    elif kind == 1:
        for k in range(4):
            box(m, e, (-.15 + .1 * k, -.026, -.12 + .05 * (k % 3)), (.055, .012, .2 + .09 * k), bevel=.005)
    else:
        for sd in (-1, 1):
            sphere(m, e, (.065 * sd, -.025, .05), (.09, .012, .09))
        o = box(m, e, (0, -.026, -.02), (.128, .014, .128), (0, math.pi / 4, 0), bevel=.01)


def room_ex():
    g = G("R")
    wl = mat("#E79BB4", .8, bump=.06); fl = wood("#A9683F", "#BE7C4E", 1.2); wh = mat("#FFF4E8", .5); base = mat("#F9E3DC", .6)
    X0, X1, Y1, Y0, H = -2.9, 3.3, 2.4, -3.2, 3.3
    box(fl, g, (.2, -.4, -.05), (6.4, 5.8, .1), bevel=0)
    wall_with_hole(wl, g, X0, X1, H, Y1 + .08, -1.65, 1.5, 1.25, 1.4)
    box(base, g, (.2, Y1 - .02, .09), (6.2, .05, .18), bevel=.015)
    # left wall with door gap y in (-1.35,-.25)
    for a, b, z0, z1 in ((Y0, -1.45, 0, H), (-.35, Y1, 0, H), (-1.45, -.35, 2.35, H)):
        box(wl, g, (X0 - .08, (a + b) / 2, (z0 + z1) / 2), (.16, b - a, z1 - z0), bevel=0)
    box(wl, g, (X1 + .08, -.4, H / 2), (.16, 5.8, H), bevel=0)
    for yy in (-1.5, -.3):
        box(wh, g, (X0, yy, 1.2), (.24, .1, 2.4), bevel=.02)
    box(wh, g, (X0, -.9, 2.42), (.24, 1.3, .1), bevel=.02)
    g.door = empty(g, (X0, -.35, 0))
    dm = mat("#F5D9C8", .5, bump=.05)
    box(dm, g.door, (0, -.55, 1.18), (.07, 1.08, 2.32), bevel=.02)
    for z in (.65, 1.7):
        box(mat("#E9C3AF", .5), g.door, (.03, -.55, z), (.04, .7, .75), bevel=.015)
    sphere(mat("#FFC93C", .25, spec=.8), g.door, (.08, -.96, 1.1), .045)
    # hallway behind the door
    box(mat("#F3C77F", .8), g, (X0 - 1.5, -.9, 1.5), (.1, 4, 3.4), bevel=0)
    # window
    g.win = window(g, -1.65, Y1 + .06, 1.5, 1.25, 1.4, wh, 1.9)
    cu = mat("#FFE0A6", .8)
    g.curt = [curtain(cu, g, -1.65 + sx * .78, Y1 - .16, 2.5, .6, 1.95, sx) for sx in (-1, 1)]
    lathe(mat("#C98A4B", .4), [(.022, -1.1), (.022, 1.1)], g, (-1.65, Y1 - .16, 2.52), (0, R90, 0), seg=12)
    sky(g, 16, 2); skyline(g, 9, -5, 4); moon(g, (-2.6, 12, 5.6), .9)
    # bed etc
    wd = wood("#C77B45", "#DB9157", 1.5)
    g.duvet = bed(g, .85, Y1 - .05, 1.5, 2.45, wd, mat("#FFF1EA", .8), mat("#F26D8F", .85, bump=.25), mat("#FFF7F0", .85, bump=.2))
    box(wd, g, (-.42, 2.0, .32), (.56, .5, .62), bevel=.04)
    for z in (.2, .46):
        box(wh, g, (-.42, 1.745, z), (.44, .03, .2), bevel=.012); sphere(mat("#FFC93C", .3), g, (-.42, 1.715, z), .024, seg=14)
    lamp(g, (-.56, 2.1, .63), mat("#FFDE9A", .6, emit=2.6), mat("#5FB7B0", .4))
    g.lampL = point(g, (-.56, 2.0, 1.02), 34, (1, .68, .38), .14)
    # wardrobe
    wx = 2.45
    wm = wood("#7FB7B2", "#8CC5BF", .8); wi = mat("#5B3A2A", .8)
    for sx in (-1, 1):
        box(wm, g, (wx + sx * .66, 1.95, 1.3), (.08, .9, 2.55), bevel=.02)
    for z in (.06, 2.55):
        box(wm, g, (wx, 1.95, z), (1.42, .94, .12), bevel=.03)
    box(wi, g, (wx, 2.36, 1.3), (1.3, .04, 2.5), bevel=0)
    g.doors = []
    for sx in (-1, 1):
        j = empty(g, (wx + sx * .68, 1.5, 0))
        box(wm, j, (-sx * .335, 0, 1.3), (.66, .06, 2.4), bevel=.02)
        for z in (.75, 1.85):
            box(mat("#A4D6D0", .5), j, (-sx * .335, -.03, z), (.46, .03, .85), bevel=.014)
        sphere(mat("#FFC93C", .3), j, (-sx * .6, -.06, 1.3), .035, seg=14)
        g.doors.append((j, sx))
    clothes(g, wx, 2.15, 2.2, 1.1, 7)
    # rug + bits
    ru = empty(g, (-.7, -.5, 0))
    for r, c in ((.95, "#FFD166"), (.72, "#FFF1DE"), (.48, "#F26D8F"), (.24, "#FFF1DE")):
        lathe(mat(c, .95, bump=.3), [(r, 0), (r, .012 + (1 - r) * .012), (r * .98, .018 + (1 - r) * .012)], ru, seg=48)
    poster(g, (.15, Y1 - .03, 2.15), (0, 0, .05), "#6FC3C0", "#FFE08A", 0, .9); poster(g, (1.5, Y1 - .03, 2.2), (0, 0, 0), "#8E6BD0", "#FF9DB5", 2, .9)
    # fairy lights
    cs = [mat(c, .4, emit=3.5) for c in ("#FFD27A", "#FF8FA8", "#8FE3FF")]
    for k in range(17):
        u = k / 16; sphere(cs[k % 3], g, (-.3 + 2.1 * u, Y1 - .06, 2.85 - .25 * math.sin(u * math.pi * 3) ** 2), .03, seg=10)
    # plant
    lathe(mat("#E8743B", .6), [(.1, 0), (.15, .28), (.17, .28), (.17, .33), (.1, .33)], g, (-2.5, 1.95, 0), seg=24)
    for k in range(9):
        a = k * 2.4; o = sphere(mat("#4FA36A", .55), g, (-2.5 + .14 * math.cos(a), 1.95 + .14 * math.sin(a), .55 + .05 * (k % 4)), (.05, .1, .28), (.45 * math.sin(a) * -1, .45 * math.cos(a), a), seg=16)
    g.ceil = box(mat('#F7D3D6', .8), g, (.2, -.4, H + .05), (6.4, 5.8, .1), bevel=0); noshadow(g.ceil)
    # front wall for reverse angles
    g.front = empty(g)
    box(wl, g.front, (.2, Y0, H / 2), (6.4, .16, H), bevel=0)
    poster(g.front, (-.6, Y0 + .1, 1.9), (0, 0, math.pi), "#F2A65A", "#FFF1DE", 1, 1.3); poster(g.front, (1.2, Y0 + .1, 2), (0, 0, math.pi), "#5FB7B0", "#F26D8F", 2, 1.2)
    box(wd, g.front, (.3, Y0 + .35, .5), (1.9, .5, 1), bevel=.04)
    for k in range(5):
        lathe(mat(("#F26D8F", "#FFD166", "#8E6BD0", "#5FB7B0", "#FFF1DE")[k], .5), [(.05, 0), (.06, .18 + .03 * k), (.03, .24 + .03 * k)], g.front, (-.3 + .28 * k, Y0 + .35, 1.0), seg=16)
    noshadow(g.front)
    g.key = area(g, (-1.6, -3.4, 3.0), (.3, .6, .8), 2.2, 210, (.86, .8, 1)); g.rim = area(g, (-1.65, 2.9, 2.4), (0, 0, .8), 1.1, 110, (.5, .62, 1))
    g.hall = area(g, (X0 - 1.1, -.9, 2.0), (0, -.6, .8), 1.0, 0, (1, .75, .4))
    g.red = area(g, (-2.4, -2.6, 2.6), (.5, .8, .8), .8, 0, (1, .1, .12)); g.blue = area(g, (2.9, -2.6, 2.6), (.2, .8, .8), .8, 0, (.15, .3, 1))
    return g


def clothes(g, x, y, z, w, n, k=1.0):
    rnd = random.Random(n)
    lathe(mat("#C9CCD6", .25, spec=.8), [(.018, -w / 2), (.018, w / 2)], g, (x, y, z), (0, R90, 0), seg=10)
    out = []
    for i in range(n):
        c = ("#F2A65A", "#5FB7B0", "#F26D8F", "#FFF1DE", "#8E6BD0", "#FFD166", "#6A8FE0")[i % 7]
        xx = x - w / 2 + w * (i + .5) / n; L = rnd.uniform(.7, 1.15) * k
        e = empty(g, (xx, y, z))
        lathe(mat(c, .85, bump=.2), smooth_prof([(.01, -.04), (.05, -.06), (.2, -.16), (.17, -.4), (.2, -L), (.01, -L)]), e, scale=(.38, .95, 1), seg=20)
        out.append(e)
    return out


def room_p():
    g = G("A")
    wl = mat("#3F62B5", .8, bump=.06); wd = wood("#8A5236", "#A06541", 1.5)
    box(wood("#6B5A8E", "#7A68A0", 1), g, (0, -.6, -.05), (6, 6.4, .1), bevel=0)
    wall_with_hole(wl, g, -2.6, 2.6, 3.2, 2.48, 1.55, 1.65, 1.0, 1.2)
    for sx in (-1, 1):
        box(wl, g, (2.68 * sx, -.6, 1.6), (.16, 6.2, 3.2), bevel=0)
    window(g, 1.55, 2.46, 1.65, 1.0, 1.2, mat("#F2E6D8", .5), 0)
    sky(g, 16, 2); skyline(g, 9, -5, 9); moon(g, (2.6, 12, 4.2), .8)
    g.duvet = bed(g, -.2, 2.35, 1.5, 2.45, wd, mat("#DCE6F7", .8), mat("#F2A03D", .85, bump=.25), mat("#EAF0FA", .85, bump=.2))
    box(wd, g, (-1.4, 2.0, .32), (.56, .5, .62), bevel=.04)
    lamp(g, (-1.4, 2.0, .63), mat("#FFDE9A", .6, emit=1.0), mat("#E4574E", .4))
    g.lampL = point(g, (-1.4, 1.85, 1.05), 22, (1, .62, .3), .14)
    # alarm clock 2:00
    ck = empty(g, (-1.2, 1.82, .63), (0, 0, .35)); g.clock = ck
    box(mat("#E4574E", .45), ck, (0, 0, .09), (.3, .12, .17), bevel=.035); box(mat("#15161F", .3), ck, (0, -.058, .09), (.25, .02, .12), bevel=.01)
    dg = mat("#7CFFB2", .5, emit=5)
    def digit(ch, x):
        S = {"2": "abged", "0": "abcdef", ":": "", "1": "bc"}[ch]; w, h = .034, .036
        for s, (dx, dz, v) in dict(a=(0, h, 0), g=(0, 0, 0), d=(0, -h, 0), b=(w / 2, h / 2, 1), c=(w / 2, -h / 2, 1), f=(-w / 2, h / 2, 1), e=(-w / 2, -h / 2, 1)).items():
            if s in S:
                box(dg, ck, (x + dx, -.07, .09 + dz), (.007 if v else w * .85, .006, h * .8 if v else .007), bevel=0)
    digit("2", -.07); digit("0", .025); digit("0", .078)
    for z in (-.015, .015):
        box(dg, ck, (-.023, -.07, .09 + z), (.008, .006, .008), bevel=0)
    poster(g, (-.95, 2.37, 2.1), (0, 0, 0), "#F2A03D", "#3A2A5A", 1); poster(g, (.2, 2.37, 2.2), (0, 0, 0), "#D94F5C", "#FFE9C9", 0)
    noshadow(box(mat('#5C7BC8', .8), g, (0, -.6, 3.25), (6, 6.4, .1), bevel=0))
    # reverse wall
    g.front = empty(g)
    box(wl, g.front, (0, -3.1, 1.6), (6, .16, 3.2), bevel=0)
    box(wd, g.front, (.1, -2.75, .5), (2.2, .5, 1), bevel=.04)
    box(mat("#20222E", .35), g.front, (.1, -2.8, 1.45), (1.3, .08, .78), bevel=.02)
    poster(g.front, (-1.5, -3, 1.9), (0, 0, math.pi), "#5FB7B0", "#FFE08A", 2, 1.2); poster(g.front, (1.55, -3, 2), (0, 0, math.pi), "#D94F5C", "#FFF1DE", 1, 1.2)
    noshadow(g.front)
    g.key = area(g, (1.8, -2.9, 2.9), (-.2, 1, .9), 2, 120, (.62, .7, 1)); g.rim = area(g, (1.55, 2.9, 2.4), (-.2, .8, .9), 1, 90, (.5, .62, 1))
    g.scr = point(g, (-.2, .9, 1.55), 0, (.7, .82, 1), .08)
    return g


WZ = 4.3  # facade window centre


def facade():
    g = G("B")
    mort = mat("#F0C9A4", .9); cols = [mat(c, .75, bump=.2) for c in ("#D9824F", "#CF7646", "#E08E5B", "#C96D42")]
    wx, ww, wh = 0, 1.35, 1.5
    wall_with_hole(mort, g, -4, 4, 9, .1, wx, WZ, ww, wh, .2)
    rnd = random.Random(1); bw, bh = .46, .21
    for r in range(int(9 / bh)):
        for c in range(-9, 10):
            x = c * bw + (r % 2) * bw / 2; z = (r + .5) * bh
            if abs(x) > 4 or (abs(x - wx) < ww / 2 + bw / 2 + .05 and abs(z - WZ) < wh / 2 + bh / 2 + .06):
                continue
            m = cols[rnd.randrange(4)]; k = ("brick", m.name)
            if k not in _cache_b:
                o = box(m, g, (x, -.015, z), (bw - .035, .07, bh - .035), bevel=.014, seg=2); _cache_b[k] = o
            else:
                o = link(bpy.data.objects.new("b", _cache_b[k].data), g, (x, -.015, z))
    fr = mat("#C9502E", .5, bump=.05)
    g.win = window(g, wx, .02, WZ, ww, wh, fr, 1.9)
    box(mat("#3A2A5A", .9), g, (0, 1.4, WZ), (3, .1, 3), bevel=0)
    g.inL = point(g, (.2, .7, WZ + .2), 30, (1, .6, .35), .2)
    # drainpipe, ledge, flower box
    pm = mat("#7FA7B8", .35, spec=.6)
    lathe(pm, [(.06, 0), (.06, 9)], g, (1.15, -.12, 0), seg=18)
    for z in (1.2, 2.9, 4.6, 6.3):
        torus(pm, .065, .02, g, (1.15, -.12, z))
    box(mat("#F2DCC0", .7), g, (0, -.08, 2.75), (8, .25, .14), bevel=.03)
    box(mat("#F2DCC0", .7), g, (0, -.08, 6.2), (8, .25, .14), bevel=.03)
    for sx in (-1,):
        box(fr, g, (-2.3, -.02, WZ), (1.1, .1, 1.5), bevel=.02); box(mat("#FFD98C", .5, emit=.9), g, (-2.3, -.06, WZ), (.92, .07, 1.32), bevel=.01); box(fr, g, (-2.3, -.1, WZ), (.05, .05, 1.35), bevel=.01); box(fr, g, (-2.3, -.1, WZ), (.95, .05, .05), bevel=.01)
    gr = mat("#4C4F86", .9, bump=.1); box(gr, g, (0, -4, -.05), (26, 9, .1), bevel=0); box(mat("#8D88B8", .9), g, (0, -.9, .05), (26, 1.8, .14), bevel=.03)
    for x in (-3, 2.6):
        lathe(mat("#4FA36A", .8, bump=.4), smooth_prof([(.01, 0), (.4, .05), (.5, .35), (.35, .7), (.01, .8)]), g, (x, -.7, .1))
    # street lamp
    lathe(mat("#2A2D45", .5), [(.06, 0), (.045, 3.2)], g, (-1.9, -1.7, 0), seg=14); sphere(mat("#FFE3A0", .5, emit=5), g, (-1.9, -1.7, 3.3), .17)
    g.sl = point(g, (-1.9, -1.7, 3.3), 130, (1, .72, .4), .2); g.sl.location.y = -2.0
    # city behind the camera (for reverse shots)
    g.city = empty(g, rot=(0, 0, math.pi)); sky(g.city, 24, 5); skyline(g.city, 14, 0, 12, 22, 34); moon(g.city, (3, 20, 9), 1.3)
    sky(g, 12, 5, 70, 34); skyline(g, 5, 0, 21, 26, 40); moon(g, (5.2, 9, 8.6), .9)
    g.key = area(g, (3.5, -6, 9), (0, 0, 3.6), 2.5, 900, (.62, .7, 1))
    # dumpster for the landing
    dm = mat("#3E9A6B", .5, bump=.08); g.bin = empty(g, (.2, -2.1, 0))
    for sy in (-1, 1):
        box(dm, g.bin, (0, .42 * sy, .5), (1.7, .08, .9), bevel=.03)
    for sx in (-1, 1):
        box(dm, g.bin, (.82 * sx, 0, .5), (.08, .84, .9), bevel=.03)
    box(dm, g.bin, (0, 0, .15), (1.6, .8, .1));
    rn = random.Random(6)
    for k in range(9):
        sphere(mat(("#23242E", "#3A3C4C")[k % 2], .35, bump=.4, spec=.6), g.bin, (rn.uniform(-.6, .6), rn.uniform(-.22, .22), .72 + rn.uniform(0, .1)), (.27, .24, .2), seg=18)
    return g


_cache_b = {}


def closet():
    g = G("W")
    wm = wood("#8A4B34", "#A35C40", 1.4)
    box(wm, g, (0, 1.2, -.05), (2.2, 4, .1), bevel=0)
    for sx in (-1, 1):
        for k in range(7):
            box(wm, g, (1.1 * sx, -.6 + .56 * k, 1.5), (.08, .53, 3.1), bevel=.02)
    box(wm, g, (0, 3.1, 1.5), (2.3, .1, 3.1), bevel=0); box(wm, g, (0, 1.2, 3.0), (2.3, 4, .1), bevel=0)
    g.cl = clothes(g, 0, 2.3, 2.75, 1.95, 9, 1.35)
    sh = mat("#E8743B", .6)
    for k, c in enumerate(("#F2A65A", "#5FB7B0", "#F26D8F")):
        box(mat(c, .7), g, (-.72 + .05 * k, 1.5, .14 + .27 * k), (.5, .4, .25), bevel=.02)
    g.key = area(g, (-.3, -2.6, 2.6), (0, .3, 1.2), 1.0, 75, (1, .3, .2)); g.rim = area(g, (.7, 2.6, 2.8), (0, 0, 1.2), .9, 60, (.75, .2, .9))
    g.slit = area(g, (.9, -2.2, 1.0), (0, .2, 1.4), .5, 28, (1, .75, .45))
    g.ml = point(g, (0, -.05, 1.75), 0, (1, .55, .4), .2)
    g.front = empty(g); box(wm, g.front, (0, -1.7, 1.5), (2.3, .08, 3.1), bevel=0); box(mat('#FFD9A0', .5, emit=3), g.front, (0, -1.65, 1.4), (.03, .03, 2.6), bevel=0)
    return g


class Cubes:
    def __init__(s, n=190):
        rnd = random.Random(11); s.root = empty(name="cubes"); s.it = []
        ms = [mat(c, .4, emit=e) for c, e in (("#7A35C4", .15), ("#A56BE6", .2), ("#4C6BF0", .3), ("#5A229A", .1), ("#46B6FF", .3), ("#FFD21F", .5))]
        for k in range(n):
            a = rnd.uniform(0, 6.283); z = rnd.uniform(.1, 1.6); r = rnd.uniform(0, .45); sz = rnd.choice((.05, .07, .09, .12, .15))
            o = box(ms[rnd.choice((0, 0, 0, 1, 1, 2, 2, 3, 4, 5))], s.root, size=(sz,) * 3, bevel=sz * .14, seg=2)
            sp = rnd.uniform(1.2, 4.6); va = a + rnd.uniform(-.5, .5)
            s.it.append((o, V((r * math.cos(a), r * math.sin(a), z)), V((math.cos(va) * sp, math.sin(va) * sp * .8 - 1.0, rnd.uniform(1.2, 5.2))), V((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9))), sz))

    def pose(s, loc, t, floor=0, slow=1.0):
        for o, p, v, w, sz in s.it:
            q = V(loc) + p; vv = v.copy(); tt = max(t, 0); rot = w * tt
            # ballistic with two damped bounces
            z = q.z; vz = vv.z; g = 9.8; h = 1.0; rem = tt; bounces = 0
            while rem > 0:
                disc = vz * vz + 2 * g * max(z - floor - sz / 2, 0); th = (vz + math.sqrt(disc)) / g
                if th >= rem or bounces >= 3:
                    z = z + vz * rem - g * rem * rem / 2 if bounces < 3 else floor + sz / 2
                    break
                rem -= th; vz = (math.sqrt(disc)) * .38; z = floor + sz / 2; bounces += 1; h *= .6
            slide = (1 - math.exp(-tt * 1.6)) / 1.6
            x = max(-2.7, min(3.1, q.x + vv.x * slide)); y = max(-3.0, min(2.25, q.y + vv.y * slide))
            o.location = (x, y, max(z, floor + sz / 2)); o.rotation_euler = rot * (1 if bounces < 3 else 0) + (V((0, 0, w.x)) if bounces >= 3 else V((0, 0, 0)))
