"""Helpers of pigeon-02 shots 06-10: unc's hairs one by one, hand mirror, growing lightning bolt, rain, light beam, flying pigeon."""
import math, numpy as np, bpy, world as W
from world import *
import shapely, shapely.geometry as sg, lp2d
from kit_q6 import fowl, pt
def hairs(gone=(), bend=lambda j: 0, squash=lambda j: 1):
    """unc's eleven hairs as in world.unc_hair, but every hair j can bend (degrees) and be pressed down (squash 0..1)"""
    def f(F, r):
        for j, (a, b, an, l) in enumerate(UNC_HAIR):
            F.draw(M('uh%.1f' % l, [(-.17, .8), (-.2, -l * .5), (.1, -l), (.2, -l * .5), (.17, .8)], '#f6f6fa', puff=.25, rings=1), chain(r['head'], T(a, b), Rot(an + bend(j)), S(1.5, squash(j)) if j not in gone else S(.01)))
    return f
def comb(tools, d=6):
    """cuffs: join several over= functions"""
    def f(F, r):
        for q in tools: q(F, r)
    return f
def hand_mirror(F, H, r=0, w=.62):
    """round hand mirror held in the hand H, seen half from the side: gold rim, bright glass, handle in the palm"""
    m = H @ T(0, .5) @ Rot(r); ov = lambda a, b, y: [(a * math.cos(j * .5236), y + b * math.sin(j * .5236)) for j in range(12)]
    F.draw(M('k2mh', [(-.9, -3), (.9, -3), (.7, 5), (-.7, 5)], '#d9a02c', puff=1, rings=1), m)
    F.draw(M('k2mr%.2f' % w, ov(7.6 * w, 7.8, 11.8), lambda a, b: mix('#ffe27a', '#b9811c', min(1, max(0, (b - 5) / 14))), puff=1.2, rings=2), m)
    F.draw(M('k2mg%.2f' % w, ov(6.1 * w, 6.4, 11.8), lambda a, b: mix('#eef8ff', '#8fb8d8', min(1, max(0, (b - 5 + a) / 14))), puff=.2, rings=1), m)
def loose_hair(n, x, y, z, r, h, l=6.8):
    F = Fig('lh%d' % n); F.draw(M('k2lh', [(-.17, .8), (-.2, -l * .5), (.1, -l), (.2, -l * .5), (.17, .8)], '#f6f6fa', puff=.25, rings=1), chain(Rot(r), T(0, l / 2), S(1.7, 1))); F.build('lh%d' % n, (x, y, z), h)
def turned(H, des):
    """hand matrix turned so that a held thing points to the fixed angle des (0 down, 180 up, -90 right on the picture)"""
    return H @ Rot(des - math.degrees(math.atan2(H[1, 0], H[0, 0])))
def finger_gun(F, H, skin='#84563c', des=None):
    """pointing finger and thumb on a folk hand"""
    m = H if des is None else turned(H, des); f = lambda a, b: mix(skin, '#ffffff', .08)
    F.draw(M('k2fg' + skin, [(-.9, 0), (.7, 0), (.6, 6.4), (-.1, 7), (-.8, 6.4)], f, puff=.9, rings=1), m); F.draw(M('k2ft' + skin, [(.4, -1), (1.4, .2), (4.6, -.8), (4.4, -1.9)], f, puff=.8, rings=1), m)
BOLT = [(-1.6, -15.6), (.9, -15.9), (-.7, -12.9), (1.2, -13.1), (-3.6, -7.2), (-2.1, -11.2), (-4, -10.9)]
def bolt_cut(k, glint=-9, col='#f3c59c', key='bc', dx=-1.1):
    """over= for the boy: the lightning bolt, cut from the top down to k (0..1); glint 0..1 = white band running down over it"""
    def f(F, r):
        P = sg.Polygon(BOLT); m = chain(r['head'], T(dx, .2))
        def put(g, c, pf):
            tr = []                                                                       # small cells: they follow every facet of the hair
            for x in range(-5, 3):
                for y in range(-17, -6):
                    q = g.intersection(sg.box(x, y, x + 1, y + 1))
                    for w in getattr(q, 'geoms', [q]):
                        if w.geom_type == 'Polygon' and w.area > .004: tr += [[(a, b, pf) for a, b in list(u.exterior.coords)[:3]] for u in shapely.constrained_delaunay_triangles(w).geoms]
            if tr: F.draw(lp2d.Mesh(np.array(tr), np.array([rgb(c)] * len(tr))), m, decal=True)
        y1 = -16 + 9 * k; put(P.intersection(sg.box(-9, -17, 9, y1)), col, .25)
        if 0 < glint < 1: y = -18 + 13 * glint; put(P.intersection(sg.Polygon([(-9, y + 1.6), (9, y - 1.6), (9, y + .8), (-9, y + 4)])), '#ffffff', .35)
    return f
# ---- light and weather (shot 10)
def shine(name, tris, cols, loc=(0, 0, 0), power=1.0):
    """see-through light: tris = list of 3 world points, cols = brightness colour of each corner (0 = nothing). Adds light, casts no shadow."""
    v = np.array(tris, float).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist()); c = np.ones((len(v), 4), 'f'); c[:, :3] = np.array(cols, float).reshape(-1, 3)
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', c.ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = power; tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); L.new(a.outputs[0], e.inputs[0]); L.new(e.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs[0])
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.visible_shadow = False; return o
def halo(name, p, r, col, power, n=28):
    T3, C3 = [], []; col = np.array(col, float); rs = (0, .25, .5, .75, 1.0); f = lambda q: (1 - q) ** 2.2
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = lambda q, an: (p[0] + r * q * math.cos(an), p[1], p[2] + r * q * math.sin(an))
        for q0, q1 in zip(rs, rs[1:]): T3 += [[P(q0, a), P(q1, a), P(q1, b)], [P(q0, a), P(q1, b), P(q0, b)]]; C3 += [[col * f(q0), col * f(q1), col * f(q1)], [col * f(q0), col * f(q1), col * f(q0)]]
    return shine(name, T3, C3, power=power)
def beam(name, p, th, ln, w, col, power, n=8):
    """lighthouse beam from p, turning round the upright axis (th degrees: 0 right, 90 away, 180 left)"""
    col = np.array(col, float); d = np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), .10]); p = np.array(p, float); T3, C3 = [], []; f = lambda q: (1 - q) ** 1.4
    for i in range(n):
        q0, q1 = i / n, (i + 1) / n
        for s in (1, -1):
            A, B = p + d * ln * q0, p + d * ln * q1; u0, u1 = np.array([0, 0, s * (.03 + w * q0)]), np.array([0, 0, s * (.03 + w * q1)])
            T3 += [[A, B, B + u1], [A, B + u1, A + u0]]; C3 += [[col * f(q0), col * f(q1), col * 0], [col * f(q0), col * 0, col * 0]]
    return shine(name, T3, C3, power=power)
def rain(t, n=150, x=(-1.3, 1.3), y=(1.2, 5), z=(0, 3.6), v=7.5, slant=.16, seed=2, ln=.17, w=.0022, power=.5):
    rr = np.random.RandomState(seed); T3, C3 = [], []; H = z[1] - z[0]
    for _ in range(n):
        yy = rr.uniform(*y); k = yy / y[1]; x0 = rr.uniform(*x) * (.4 + .9 * k); h = (rr.uniform(0, H) - v * rr.uniform(.85, 1.15) * t) % H + z[0]; x0 -= slant * (H - h) * .5 - .2; a, b = (x0, yy, h), (x0 + slant * ln, yy, h + ln * rr.uniform(.7, 1.2)); g = w * (.5 + k)
        T3 += [[(a[0] - g, yy, a[2]), (a[0] + g, yy, a[2]), (b[0] + g, yy, b[2])], [(a[0] - g, yy, a[2]), (b[0] + g, yy, b[2]), (b[0] - g, yy, b[2])]]; c0, c1 = (.75, .85, 1), (.2, .25, .32); C3 += [[c0, c0, c1], [c0, c1, c1]]
    return shine('rain', T3, C3, power=power)
def tint_world(col):
    """multiply the photo world with a colour (call inside props)"""
    w = bpy.context.scene.world.node_tree; bg = w.nodes['Background']; l = bg.inputs[0].links[0]; src = l.from_socket; mu = w.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = col; w.links.new(src, mu.inputs[0]); w.links.new(mu.outputs[0], bg.inputs[0])
def front(name):
    """nearest depth (world y) of a built object"""
    o = bpy.data.objects[name]; return min(v.co.y for v in o.data.vertices) + o.location.y
