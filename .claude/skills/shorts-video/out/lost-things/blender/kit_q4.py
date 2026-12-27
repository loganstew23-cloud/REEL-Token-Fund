"""q4 kit of Lost Things (shots 10, 11).   import kit_q4 as Q
Q.atlantis(loc, rz, s) the whole lost city on its rock: front to -Y at rz 0, 13 m radius, 40 m high at s 1, origin = middle of the rock on the ground. Windows follow W.state(lit=). Any size (s .02 = toy).
Q.plane(loc, rz) small propeller plane | Q.ship(loc, rz, roll) pirate ship (bow -Y) | Q.lighthouse(loc) lamp follows lit | Q.car(loc, rz) tiny car + Q.blink(car, frames)
Q.mug(c), Q.keys(c) held props | Q.living_parts() swinging picture frames | Q.crumbs(f, ...) ceiling dust | Q.blanket() | Q.render(...) like A.render_block, also takes '10.5' and '5,20,40' (several stills, one scene build)
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, noise
import world as W
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
rad = math.radians; M, two, join, put, sm, mk, st, _once, light = B.mat, W.two, W.join, W.put, W.sm, W.mk, W.st, W._once, W.light

# ==================================================================================== MATERIALS
def strata(name, a, b, c, top, sc=1.0):
    """Sea rock: two mottled tones in bands, a third in the cracks, algae on everything that looks up."""
    if name in B._M: return B._M[name]
    g = mk(name); P = g.tc.outputs['Object']; q = g.xyz(P); n = g.noise(P, .55 * sc, 5, .4); band = g.math('FRACT', g.math('ADD', g.math('MULTIPLY', q['Z'], .42 * sc), g.math('MULTIPLY', n, 1.3))); col = g.mix(g.rng(band, .35, .65), a, b); col = g.mix(g.rng(g.noise(P, 1.7 * sc, 4), .60, .44), col, c)
    up = g.xyz(g.tc.outputs['Normal'])['Z']; col = g.mix(g.math('MULTIPLY', g.rng(up, .35, .75), g.rng(g.noise(P, 1.1 * sc, 3), .30, .55, .35, 1)), col, top); g.L.new(col, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .55
    b_ = g.N.new('ShaderNodeBump'); b_.inputs['Distance'].default_value = .25 / sc; b_.inputs['Strength'].default_value = .7; g.L.new(g.noise(P, 2.2 * sc, 5), b_.inputs['Height']); g.L.new(b_.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def night_glow(m, c, k):
    """A little light of its own once `lit` is on (gold and marble never go dead at night)."""
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; nt.links.new(st(nt)['Lit'], n.inputs[0]); n.inputs[1].default_value = k * T.gain(); p.inputs['Emission Color'].default_value = (*B.lin(c), 1); nt.links.new(n.outputs[0], p.inputs['Emission Strength']); return m
def courses(name, a, b, dk, h=.9, glow=.0, gc='#2fd0b8'):
    """Big smooth stone blocks in rings (cylinder walls): thin dark joint lines."""
    if name in B._M: return B._M[name]
    g = mk(name); P = g.tc.outputs['Object']; q = g.xyz(P); v = g.math('DIVIDE', q['Z'], h); fv = g.math('FRACT', v); an = g.math('MULTIPLY', g.math('ARCTAN2', q['X'], q['Y']), 7.0); u = g.math('ADD', an, g.math('MULTIPLY', g.math('MODULO', g.math('FLOOR', v), 2.0), .5)); fu = g.math('FRACT', u)
    ln = g.math('MAXIMUM', g.rng(fv, .07, .02), g.rng(fu, .035, .010)); c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', u), c.inputs[0]); g.L.new(g.math('FLOOR', v), c.inputs[1]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector'])
    side = g.rng(g.math('ABSOLUTE', g.xyz(g.tc.outputs['Normal'])['Z']), .7, .5); g.L.new(g.mix(g.math('MULTIPLY', ln, side), g.mix(w.outputs['Value'], a, b), dk), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .35; T.add_haze(g.N, g.L, g.p); m = g.m
    return night_glow(m, gc, glow) if glow else m
def scales(name, a, b, glow=.05):
    """Fish-scale roof."""
    if name in B._M: return B._M[name]
    g = mk(name); P = g.tc.outputs['Object']; q = g.xyz(P); v = g.math('DIVIDE', q['Z'], .34); fv = g.math('FRACT', v); g.L.new(g.mix(g.rng(fv, .05, .75), b, a), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .25; T.add_haze(g.N, g.L, g.p); return night_glow(g.m, a, glow)
def fall_mat():
    """Falling water: white streaks on aqua running down the V of the strip; T moves with the frame."""
    if 'AtlFall' in B._M: return B._M['AtlFall']
    g = mk('AtlFall'); q = g.xyz(g.tc.outputs['UV']); t = g.val('FallT', 0.0); c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('MULTIPLY', q['X'], 9.0), c.inputs[0]); g.L.new(g.math('ADD', g.math('MULTIPLY', q['Y'], .55), t), c.inputs[1]); n = g.noise(c.outputs[0], 1.0, 3, .5)
    edge = g.math('MAXIMUM', g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', q['X'], .5)), .34, .5), g.rng(q['Y'], 1.6, .2)); f = g.math('MAXIMUM', g.rng(n, .44, .60), g.math('MULTIPLY', edge, .75)); col = g.mix(f, '#35c4e0', '#f2ffff'); g.L.new(col, g.p.inputs['Base Color']); g.L.new(col, g.p.inputs['Emission Color']); g.p.inputs['Emission Strength'].default_value = .20 * T.gain(); g.p.inputs['Roughness'].default_value = .15; T.add_haze(g.N, g.L, g.p)
    F = bpy.context.scene.frame_end; o = g.N['FallT'].outputs[0]
    for f_ in range(-2, F + 8, 3): o.default_value = f_ * .16; o.keyframe_insert('default_value', frame=f_)
    return g.m
def foam_mat():
    m = M('AtlFoam', '#eaffff', .8); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*B.lin('#9ff0ff'), 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .12 * T.gain(); return m
def mats():
    if 'AtlWin' not in B._M:
        for n, c, k in (('AtlWin', '#ffc048', 1.15), ('AtlWinB', '#5ff0e0', 1.0)):
            g = mk(n); g.p.inputs['Base Color'].default_value = (*B.lin('#bff4ee' if n == 'AtlWinB' else '#ffe6a8'), 1); g.p.inputs['Emission Color'].default_value = (*B.lin(c), 1); g.L.new(g.math('MULTIPLY', st(g.m.node_tree)['Lit'], k * T.gain()), g.p.inputs['Emission Strength']); T.add_haze(g.N, g.L, g.p)
        night_glow(M('AtlPearl', '#fff6e4', .35), '#ffe8c0', .10); night_glow(M('AtlGold', '#ffc02e', .28, .35), '#ffae1a', .26)
    return dict(rock=strata('AtlRock', '#2a7f8c', '#3aa79a', '#4a4f9a', '#58c86a'), wall=courses('AtlWall', '#7fe8d0', '#a8f5e0', '#3a9a94', .9, .07), wall2=courses('AtlWall2', '#d8fbea', '#effff4', '#6fc8b8', .8, .09, '#a8f0d8'), pearl=B._M['AtlPearl'], gold=B._M['AtlGold'], roof=scales('AtlRoof', '#19c0b8', '#0f7f92'), roofc=scales('AtlRoofC', '#ff7f6a', '#d84a62', .07), win=B._M['AtlWin'], winb=B._M['AtlWinB'], dark=M('AtlDark', '#1c3a5a', .7), whale=two('AtlWhale', '#2fb8a8', '#46d6bc', .9, .3), weed=two('AtlWeed', '#2f9a4a', '#6fd05a', 1.5, .7))

# ==================================================================================== ATLANTIS
def lathe(name, prof, m, seg=32, loc=(0, 0, 0), smooth=True):
    """Turn a profile [(r, z)] round Z."""
    bm = bmesh.new(); rows = [[bm.verts.new((max(r, .001) * math.cos(a), max(r, .001) * math.sin(a), z)) for a in [i * math.tau / seg for i in range(seg)]] for r, z in prof]
    [bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])) for a, b in zip(rows, rows[1:]) for i in range(seg)]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name, bm, m, smooth); o.location = loc; return o
DOME = [(1.0, 0), (1.10, .16), (1.10, .34), (1.0, .56), (.80, .78), (.52, .97), (.24, 1.12), (.09, 1.28), (.03, 1.55), (.0, 1.6)]
ONION = [(.80, 0), (1.06, .22), (1.16, .46), (1.05, .74), (.76, 1.0), (.42, 1.24), (.17, 1.5), (.05, 1.85), (0, 2.2)]
def _ring(n, r, a0=0): return [(r * math.cos(a), r * math.sin(a), a) for a in [a0 + k * math.tau / n for k in range(n)]]
def _archwin(o, x, y, z, a, w, h, m, G):
    """Tall arched window on a wall whose outward direction is angle a (radians)."""
    rz = a + math.pi / 2; d = Vector((math.cos(a), math.sin(a), 0))
    for k, (ww, dep, mm, dz) in enumerate(((w + .22, .10, G, .06), (w, .18, m, 0))):
        bm = bmesh.new(); pts = [(-ww / 2, 0), (ww / 2, 0)] + [(ww / 2 * math.cos(t), h * .68 + ww / 2 * math.sin(t) * (1.2)) for t in [i * math.pi / 8 for i in range(9)]]; f = [bm.verts.new((px, -dep, pz - (dz if pz == 0 else -dz))) for px, pz in pts]; b_ = [bm.verts.new((px, .1, pz - (dz if pz == 0 else -dz))) for px, pz in pts]; bm.faces.new(f); [bm.faces.new((f[i], b_[i], b_[(i + 1) % len(f)], f[(i + 1) % len(f)])) for i in range(len(f))]
        q = T.mesh_obj('aw', bm, mm); q.location = (x, y, z); q.rotation_euler = (0, 0, rz); o.append(q)
def _column(o, x, y, z, h, r, P, G):
    o += [T.cyl('c', r, r * .84, h, (x, y, z + h / 2), P, seg=12), T.cyl('cb', r * 1.35, r * 1.2, r * .7, (x, y, z + r * .35), G, seg=12), T.cyl('ct', r * 1.0, r * 1.5, r * .8, (x, y, z + h - r * .4), G, seg=12)]
def _shell_tower(o, x, y, z, h, r, m, seed=0, cap=None):
    """Slim round tower with a ribbon that winds up it, lit windows and an onion or shell top."""
    k = m; o.append(lathe('tw', [(r * 1.18, 0), (r * 1.05, .5), (r, 1), (r * .84, h), (r * 1.12, h + .25), (r * 1.12, h + .55), (r * .8, h + .55)], k['wall2'], 20, (x, y, z)))
    pts = []; n = 40
    for i in range(n + 1): t = i / n; a = seed + t * math.tau * (h / 6.5); rr = r * (1.03 - .17 * t) + .02; pts.append((x + rr * math.cos(a), y + rr * math.sin(a), z + .8 + (h - 1.2) * t))
    o.append(T.tube('rb', pts, r * .10, k['gold']))
    for j in range(int(h / 2.1)):
        for q in range(3): a = seed + .9 * j + q * math.tau / 3 + math.pi / 6; zz = z + 1.5 + j * 2.1; rr = r * (1.0 - .16 * (zz - z) / h); _archwin(o, x + rr * math.cos(a), y + rr * math.sin(a), zz, a, r * .42, r * .95, k['win'] if (j + q) % 3 else k['winb'], k['pearl'])
    o.append(lathe('on', [(q * r * 1.0, w * r * 1.25) for q, w in ONION], cap or k['roof'], 24, (x, y, z + h + .55))); o.append(T.sphere('ob', r * .15, (x, y, z + h + .55 + 2.8 * r), k['gold'], seg=10, ring=7))
def _whale(k, s=1.0):
    """Jolly leaping whale statue, nose to -Y and up, on a gold wave."""
    pr = [((0, 0), .05), ((.35, .10), .85), ((1.1, .22), 1.28), ((2.2, .30), 1.45), ((3.4, .20), 1.25), ((4.6, -.15), .85), ((5.6, -.70), .48), ((6.4, -1.30), .22)]; bm = bmesh.new(); rows = []
    for (y, z), r in pr: rows.append([bm.verts.new((r * math.cos(a) * 1.05, y, z + r * math.sin(a) * .92)) for a in [i * math.tau / 20 for i in range(20)]])
    [bm.faces.new((a[i], a[(i + 1) % 20], b[(i + 1) % 20], b[i])) for a, b in zip(rows, rows[1:]) for i in range(20)]; bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = [T.mesh_obj('wb', bm, k['whale'], True)]
    o.append(T.sphere('bel', 1.0, (0, 1.75, -.42), k['pearl'], (1.12, 1.75, .92), 20, 12))
    for s_ in (-1, 1): o += [T.sphere('e', .30, (s_ * 1.16, 1.0, .22), k['pearl'], (.55, 1, 1), 16, 10), T.sphere('p', .19, (s_ * 1.27, .94, .20), k['dark'], (.5, 1, 1), 14, 9), T.tube('mo', [(s_ * .72, .18, -.12), (s_ * 1.12, .75, -.34), (s_ * 1.26, 1.4, -.30)], .06, k['dark']), T.sphere('fl', .5, (s_ * 1.55, 2.5, -.5), k['whale'], (1.5, .75, .22), 12, 8), T.sphere('tl', .5, (s_ * .62, 6.75, -1.25), k['whale'], (1.6, .8, .26), 12, 8)]
    for a in (-1, 0, 1): o.append(T.tube('sp', [(0, 1.5, 1.4), (a * .15, 1.45, 2.1), (a * .55, 1.45, 2.55), (a * .85, 1.45, 2.35)], .10, k['gold']))
    for q in o: q.scale = [v * s for v in q.scale]; q.location = Vector(q.location) * s
    return o
def _strip(name, pts, w, m, bulge=.0):
    """Ribbon of water through points [(centre, side vector)], width w; V = metres run."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rows = []; d = 0
    for i, (p, sd) in enumerate(pts):
        if i: d += (Vector(p) - Vector(pts[i - 1][0])).length
        ww = w * (1 + .12 * math.sin(i * 1.1)); rows.append((d, [bm.verts.new(Vector(p) + Vector(sd) * ww * (u - .5) + Vector((0, 0, 0))) for u in (0, .2, .4, .6, .8, 1)]))
    for (d0, a), (d1, b) in zip(rows, rows[1:]):
        for j in range(5):
            f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            for l, (u, v) in zip(f.loops, ((j / 5, d0), ((j + 1) / 5, d0), ((j + 1) / 5, d1), (j / 5, d1))): l[uv].uv = (u, v)
    return T.mesh_obj(name, bm, m, True)
def rock_r(a, z, R=12.6):
    """Radius of the island rock at angle a, height z (0..6)."""
    t = z / 6.0; return R * (.86 + .15 * math.sin(min(1, max(0, t)) * 2.3)) * (1 + .055 * math.sin(a * 5 + z * .5) + .035 * math.sin(a * 11 + 1.3 - z * .8)) + .5 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, z * .5)))
def atlantis(loc=(0, 0, 0), rz=0, s=1.0, gate=True, falls=True):
    """The lost city of Atlantis on its torn-off rock. Returns its root empty (move / turn / scale that)."""
    e = B.empty('Atlantis', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; k = mats(); P, G, Wn, Wb = k['pearl'], k['gold'], k['win'], k['winb']; r = random.Random(4); BK = lambda a: math.sin(a) > .55; k['rock'].node_tree.nodes['Bump'].inputs['Distance'].default_value = .25 * s      # BK = far side, nobody sees it
    def add(key, objs): put(_once('P_atl_' + key, lambda: objs), (0, 0, 0), (0, 0, 0), 1, e)
    # ---- the rock
    if 'P_atl_rock' not in W._P or True:
        bm = bmesh.new(); na, nz = 96, 16; rows = [[bm.verts.new(((q := rock_r(a, z)) * math.cos(a), q * math.sin(a), z + (.35 * noise.noise(Vector((a * 4, z, 2))) if 0 < j < nz else 0))) for a in [i * math.tau / na for i in range(na)]] for j, z in enumerate([6.0 * j / nz - (.3 if j == 0 else 0) for j in range(nz + 1)])]
        for a, b in zip(rows, rows[1:]): [bm.faces.new((a[i], a[(i + 1) % na], b[(i + 1) % na], b[i])) for i in range(na)]
        inner = [bm.verts.new((9.6 * math.cos(a), 9.6 * math.sin(a), 6.35)) for a in [i * math.tau / na for i in range(na)]]; [bm.faces.new((rows[-1][i], rows[-1][(i + 1) % na], inner[(i + 1) % na], inner[i])) for i in range(na)]; bm.faces.new(inner); o = [T.mesh_obj('rk', bm, k['rock'], True)]
        def boulder(x, y, z, q, sd):
            b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0)
            for v in b.verts: v.co *= 1 + .34 * noise.noise(v.co * 1.1 + Vector((sd * 7.0, 0, 0))) + .12 * noise.noise(v.co * 3 + Vector((sd, 3, 0)))
            u = T.mesh_obj('bo', b, k['rock'], True); u.location = (x, y, z); u.scale = q; u.rotation_euler = (0, 0, sd); o.append(u)
        for j in range(22):
            a = -math.pi / 2 + (j - 10.5) * .25; q = rock_r(a, 0) + r.uniform(-.2, 1.0); z = r.uniform(.6, 1.5)
            if gate and abs(q * math.cos(a)) < 3.0 and math.sin(a) < 0: continue
            boulder(q * math.cos(a), q * math.sin(a), z * .45, (z * 1.3, z * 1.2, z), j)
        if gate:   # two rock legs and a lintel: the front door of the city, a cave under the stairs
            for s_ in (-1, 1): boulder(s_ * 2.95, -13.0, 1.4, (1.2, 1.9, 2.3), 31 + s_); boulder(s_ * 3.3, -14.6, .3, (.8, .8, .8), 41 + s_)
            boulder(0, -13.0, 4.0, (3.7, 1.8, 1.05), 52)
        W._P.pop('P_atl_rock', None); add('rock', o)
    # ---- sea life on the rock: coral, weed, starfish, barnacles
    o = []; cc = [M('AtlCoral%d' % i, c, .6) for i, c in enumerate(('#ff5d8f', '#ff8a3d', '#b45cf0', '#ffd23f'))]
    for j in range(46):
        a = -math.pi / 2 + r.uniform(-1.9, 1.9); z = r.choice((r.uniform(.4, 5.4), 6.2)); q = rock_r(a, min(z, 6)) - (.1 if z < 6 else r.uniform(.7, 2.2)); x, y = q * math.cos(a), q * math.sin(a); c = cc[j % 4]; t = j % 4
        if y < 0 and abs(x) < (4.2 if gate and z < 6 else 2.9): continue
        if t == 0:
            for _ in range(6): b = Vector((math.cos(a) * (.5 if z < 6 else 0) + r.uniform(-.6, .6), math.sin(a) * (.5 if z < 6 else 0) + r.uniform(-.6, .6), r.uniform(.6, 1.2))); o.append(T.tube('co', [(x, y, z), Vector((x, y, z)) + b * .5, Vector((x, y, z)) + b + Vector((0, 0, .3))], .11, c))
        elif t == 1: o += [T.sphere('br', r.uniform(.3, .55), (x + r.uniform(-.3, .3), y + r.uniform(-.3, .3), z), c, (1, 1, .8), 14, 9) for _ in range(3)]
        elif t == 2:
            for q_ in range(5): u = q_ * math.tau / 5; tg = Vector((-math.sin(a), math.cos(a), 0)); p0 = Vector((x, y, z)) + Vector((math.cos(a), math.sin(a), 0)) * .15; o.append(T.tube('sf', [p0, p0 + (tg * math.cos(u) + Vector((0, 0, 1)) * math.sin(u)) * .62], .13, c))
        else:
            for _ in range(4): dx = r.uniform(-.5, .5); o.append(T.tube('wd', [(x + dx, y, z), (x + dx + .15, y, z + .5), (x + dx - .15, y, z + 1.0), (x + dx + .1, y, z + 1.5)], .09, k['weed']))
    add('life', o)
    # ---- ring wall, gate, stairs
    o = [lathe('w1', [(10.3, 0), (10.1, .3), (10.0, 3.6), (10.5, 3.7), (10.5, 4.3), (9.6, 4.3), (9.6, 3.9)], k['wall'], 72, (0, 0, 6.2)), T.cyl('w1t', 9.7, 9.7, .2, (0, 0, 10.1), k['wall2'], seg=64), lathe('w1g', [(10.12, 0), (10.30, .12), (10.12, .24)], G, 72, (0, 0, 8.9))]
    for x, y, a in _ring(30, 10.05, math.pi / 30):
        if BK(a) or (abs(x) < 2.0 and y < 0): continue
        _archwin(o, x, y, 7.0, a, .85, 1.7, Wn if int(a * 9) % 4 else Wb, P)
    for x, y, a in _ring(36, 10.05):
        if not BK(a): o.append(T.box('ba', (.9, .55, .7), (x, y, 10.75), k['wall2'], rot=(0, 0, a + math.pi / 2)))
    for x, y, a in _ring(12, 10.05, math.pi / 12):
        if not BK(a): o += [T.cyl('bp', .26, .2, .5, (x, y, 11.2), G, seg=10), T.sphere('bl', .34, (x, y, 11.7), Wn, seg=12, ring=8)]
    for s_ in (-1, 1): _column(o, s_ * 1.75, -10.6, 6.2, 4.6, .36, P, G); _column(o, s_ * 2.75, -10.4, 6.2, 4.6, .30, P, G)
    bm = bmesh.new(); f = [[bm.verts.new((x, y, z)) for x, z in ((-3.5, 0), (3.5, 0), (0, 1.9))] for y in (-11.1, -9.6)]; bm.faces.new(f[0]); bm.faces.new(f[1][::-1]); [bm.faces.new((f[0][i], f[1][i], f[1][(i + 1) % 3], f[0][(i + 1) % 3])) for i in range(3)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); u = T.mesh_obj('pd', bm, k['roofc']); u.location = (0, 0, 11.2); o += [u, T.box('pb', (7.2, 1.7, .45), (0, -10.35, 11.0), P), T.cyl('pm', .55, .55, .16, (0, -11.15, 11.9), G, seg=20, rot=(rad(90), 0, 0)), T.sphere('pl', .30, (0, -11.2, 11.9), Wb, (1, .5, 1), 14, 9)]
    _archwin(o, 0, -10.12, 6.25, -math.pi / 2, 2.2, 3.9, Wn, G); o += [T.box('gb', (.09, .1, 3.0 + .75 * (x == 0)), (x, -10.34, 7.75 + .37 * (x == 0)), G) for x in (-.6, 0, .6)] + [T.box('gc', (2.2, .1, .09), (0, -10.34, z), G) for z in (7.3, 8.6)] + [T.cyl('gr', .34, .34, .12, (0, -10.38, 8.6), G, seg=20, rot=(rad(90), 0, 0)), T.sphere('gj', .20, (0, -10.42, 8.6), Wb, (1, .5, 1), 12, 8)]; o += [T.box('sr', (3.0, .42, .30), (0, -11.0 - .40 * j, 6.2 - .24 * j), P) for j in range(2)]
    add('ring', o)
    # ---- houses and domes on the first terrace
    o = []
    for j, (x, y, a) in enumerate(_ring(13, 8.35, -math.pi / 2 + .24)):
        if BK(a): continue
        h = 2.4 + 1.7 * ((j * 7) % 3) / 2; w = 1.05 + .2 * (j % 2); o.append(lathe('hd', [(w * 1.08, 0), (w, .2), (w, h), (w * 1.15, h + .1), (w * 1.15, h + .3), (w, h + .3)], (k['wall2'], k['wall'])[j % 2], 20, (x, y, 10.2))); o.append(lathe('dm', [(q * w * .98, z * w) for q, z in DOME], (G, k['roof'], k['roofc'])[j % 3], 24, (x, y, 10.5 + h)))
        for q in (-.62, .62, 0): _archwin(o, x + w * math.cos(a + q), y + w * math.sin(a + q), 10.2 + (.5 if q else h * .48), a + q, .42, .95, Wn if (j + (q > 0)) % 4 else Wb, P)
    add('houses', o)
    # ---- second terrace: colonnade with a glowing hall behind it
    o = [T.cyl('b2', 6.9, 6.7, 1.6, (0, 0, 10.9), k['wall'], seg=56), T.cyl('i2', 5.5, 5.5, 5.2, (0, 0, 14.2), Wn, seg=48), T.cyl('t2', 7.0, 7.1, .55, (0, 0, 16.6), P, seg=56), lathe('t2g', [(7.05, 0), (7.25, .14), (7.05, .3)], G, 56, (0, 0, 16.9)), T.cyl('t2b', 6.9, 6.6, .6, (0, 0, 17.3), k['wall'], seg=56)]
    for x, y, a in _ring(26, 6.25, math.pi / 26): _column(o, x, y, 11.7, 4.7, .30, P, G) if not BK(a) else None
    for x, y, a in _ring(13, 5.55): o.append(T.box('pi', (1.2, .25, 5.0), (x, y, 14.2), k['wall'], rot=(0, 0, a + math.pi / 2))) if not BK(a) else None
    add('hall', o)
    # ---- the temple with the great gold dome and the trident
    o = [T.cyl('b3', 5.1, 4.9, .8, (0, 0, 17.9), k['wall2'], seg=48), T.cyl('i3', 3.6, 3.6, 5.0, (0, 0, 20.6), Wb, seg=40), T.cyl('t3', 4.7, 4.9, .6, (0, 0, 23.0), P, seg=48), lathe('t3g', [(4.85, 0), (5.1, .15), (4.85, .3)], G, 48, (0, 0, 23.3)), T.cyl('dr', 4.1, 4.0, 1.1, (0, 0, 24.1), k['wall'], seg=48), lathe('dome', [(q * 4.0, z * 3.9) for q, z in DOME], G, 56, (0, 0, 24.6))]
    for x, y, a in _ring(18, 4.3, math.pi / 18): _column(o, x, y, 18.3, 4.5, .28, P, G) if not BK(a) else None
    for x, y, a in _ring(9, 3.65): o.append(T.box('pi', (1.15, .25, 5.0), (x, y, 20.6), k['wall2'], rot=(0, 0, a + math.pi / 2))) if not BK(a) else None
    for x, y, a in _ring(16, 4.05): o.append(T.sphere('dw', .24, (x, y, 24.15), Wn, (1, 1, 1.3), 12, 8)) if not BK(a) else None
    for j in range(12): a = j * math.tau / 12; o.append(T.tube('rib', [(q * 4.04 * math.cos(a), q * 4.04 * math.sin(a), 24.6 + z * 3.93) for q, z in DOME[:-2]], .10, P))
    o += [T.cyl('ts', .16, .13, 5.4, (0, 0, 32.6), G, seg=10), T.sphere('tb', .5, (0, 0, 30.2), Wb, seg=16, ring=10)] + [T.tube('tr', p, .15, G) for p in ([(-1.35, 0, 37.2), (-1.35, 0, 35.9), (-.9, 0, 35.2), (0, 0, 35.0), (.9, 0, 35.2), (1.35, 0, 35.9), (1.35, 0, 37.2)], [(0, 0, 35), (0, 0, 38.0)])] + [T.cyl('tt', .34, .01, .85, (x, 0, z), G, seg=8) for x, z in ((-1.35, 37.5), (1.35, 37.5), (0, 38.4))]
    add('temple', o)
    # ---- towers
    o = []
    for a, q, z, h, w, c in ((-155, 8.2, 10.2, 13.5, 1.05, G), (-122, 9.0, 10.2, 8.5, .85, k['roofc']), (-56, 8.8, 10.2, 10.0, .95, k['roof']), (-22, 8.4, 10.2, 15.5, 1.15, G), (14, 8.2, 10.2, 9, .9, k['roofc']), (-138, 6.0, 17.3, 7.5, .70, k['roofc']), (-42, 6.0, 17.3, 9.0, .75, k['roof']), (166, 8.2, 10.2, 10, .95, k['roof'])): _shell_tower(o, q * math.cos(rad(a)), q * math.sin(rad(a)), z, h, w, k, a, c)
    add('towers', o)
    # ---- whale statue leaping over the right side of the gate, on a gold wave
    wh = put(_once('P_atl_whale', lambda: _whale(k)), (-2.0, -10.2, 14.9), (0, 0, 0), .84, e); wh.rotation_euler = (Matrix.Rotation(rad(78), 3, 'Z') @ Matrix.Rotation(rad(-27), 3, 'X') @ Matrix.Rotation(rad(-32), 3, 'Y')).to_euler()      # rolled so its eye looks down at the street
    o = [T.cyl('wp', 1.0, .7, 1.5, (0, 0, .5), k['wall2'], seg=20)] + [T.tube('wv', [(-.9 + .45 * j, -.5 + .2 * j, .9), (-.7 + .4 * j, -.2, 1.8), (-.2 + .3 * j, .1, 2.2), (.2 + .2 * j, 0, 1.8)], .17, G) for j in range(4)]
    put(_once('P_atl_plinth', lambda: o), (.2, -10.0, 13.1), (0, 0, 0), .8, e)
    # ---- waterfalls
    if falls:
        Fm, Fo = fall_mat(), foam_mat(); o, o2 = [], []
        def fall(a, r0, z0, w, r1, z1):
            a = rad(a); d = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-math.sin(a), math.cos(a), 0)); o2.append(lathe('sp', [(w * .5, 0), (w * .62, .25), (w * .62, .5), (w * .52, .5)], G, 20, d * (r0 - w * .1) + Vector((0, 0, z0 - .45))))
            o.append(_strip('f', [(d * (r0 + (r1 - r0) * min(1, (t * 1.5)) ** .7) + Vector((0, 0, z0 + .12 - (z0 - z1) * t ** 1.7)), sd) for t in [i / 14 for i in range(15)]], w, Fm)); q = random.Random(int(z0 * 10 + r1))
            for _ in range(int(34 * w)): u = q.uniform(-1, 1); o2.append(T.sphere('fo', q.uniform(.07, .24) * min(1, w * .7), d * (r1 + q.gauss(.12, .22)) + sd * u * .72 * w + Vector((0, 0, z1 + q.uniform(-.05, .22) * (1 - u * u))), Fo, (1.2, 1.2, .7), 9, 6))
        for a, w, r1 in ((-128, 2.2, 13.9), (-52, 2.4, 13.9), (-22, 2.0, 13.9), (-160, 2.0, 13.9), (-103.5, 1.25, 15.4), (-76.5, 1.25, 15.4)): fall(a, 10.5, 9.3, w, r1, .05)
        for a, w in ((-110, 1.3), (-68, 1.3), (-30, 1.2), (-150, 1.2)): fall(a, 6.9, 17.2, w, 7.6, 10.4)
        add('falls', o); add('foam', o2)
    return e

# ==================================================================================== BIG LOST THINGS
def plane(loc, rz=0, s=1.0):
    """Little red and cream propeller plane, nose to -Y, 6 m long, on its wheels."""
    def mk_():
        R, C, Gl, Bk, Mt, Y = M('LpRed', '#ff4a4a', .3), M('LpCream', '#fff4dc', .35), M('LpGlass', '#7fd4f4', .08), M('LostBlack', '#2c2838', .4), M('LostSteel', '#d8e0ea', .25, .8), M('LpYel', '#ffc62e', .35)
        body = lathe('b', [(.02, -.05), (.34, 0), (.60, .35), (.68, 1.0), (.68, 2.4), (.52, 3.6), (.26, 5.0), (.12, 5.6), (0, 5.65)], R, 28); body.rotation_euler = (rad(-90), 0, 0); body.location = (0, -2.4, 1.35)
        st_ = lathe('bs', [(.700, 1.05), (.705, 1.5), (.700, 1.95)], C, 28); st_.rotation_euler = body.rotation_euler; st_.location = body.location
        o = [body, st_, T.sphere('sp', .20, (0, -2.5, 1.35), Y, (1, 1.5, 1), 16, 10), T.sphere('ck', .52, (0, -.6, 1.95), Gl, (.85, 1.5, .85), 20, 12)] + [B.rbox('wg', (7.0, 1.15, .13), (0, -1.0, 1.05), C, None, .05), B.rbox('wt', (7.02, .22, .15), (0, -1.5, 1.05), R, None, .05), B.rbox('tw', (2.3, .7, .1), (0, 2.8, 1.5), C, None, .04), B.rbox('fi', (.12, .85, 1.1), (0, 2.8, 2.0), R, None, .05, (rad(-12), 0, 0))]
        o += [T.box('pr', (.16, .05, 2.3), (0, -2.62, 1.35), Bk, rot=(0, rad(28), 0))]
        for s_ in (-1, 1): o += [T.tube('lg', [(s_ * .35, -1.2, .95), (s_ * .95, -1.35, .35)], .06, Mt), T.cyl('wh', .34, .34, .2, (s_ * 1.0, -1.35, .34), Bk, seg=20, rot=(0, rad(90), 0)), T.cyl('hc', .16, .16, .22, (s_ * 1.0, -1.35, .34), Y, seg=14, rot=(0, rad(90), 0)), T.cyl('rd', .36, .36, .15, (s_ * 2.6, -1.0, 1.06), Y, seg=20)]
        return o + [T.cyl('tl', .13, .13, .1, (0, 3.0, .98), Bk, seg=12, rot=(0, rad(90), 0)), T.tube('ts', [(0, 2.9, 1.3), (0, 3.0, 1.0)], .04, Mt)]
    return put(_once('P_lplane', mk_), loc, (0, 0, rad(rz)), s)
def ship(loc, rz=0, roll=38, s=1.0):
    """Old pirate ship, bow to -Y, 15 m long, lying over on its side (roll in degrees, + = masts lean to its left)."""
    e = B.empty('Ship', loc, None, (0, rad(roll), rad(rz))); e.scale = (s,) * 3
    def mk_():
        Wd, Dk, Go, Sl, Bk, Wn = two('ShipWood', '#a8623a', '#c47a48', 1.6, .7), two('ShipDark', '#6a3a2a', '#7f4a34', 1.6, .7), M('Brass', '#ffc24a', .25, .7), two('ShipSail', '#fff2d8', '#f4dcb4', .7, .95), M('LostBlack', '#2c2838', .4), W.win_mat()
        o = [W.K.hull('sh', 14, 4.6, 3.6, '#8a4a32', '#c47a48', '#ffc24a', .30, .2, 18, '#d89a5a'), B.rbox('cs', (3.7, 3.2, 1.9), (0, 5.2, 4.2), Wd, None, .1), B.rbox('cr', (4.0, 3.5, .22), (0, 5.2, 5.2), Go, None, .06), B.rbox('fc', (2.6, 2.0, .9), (0, -4.6, 4.2), Wd, None, .1)] + [T.box('sw', (.7, .16, .8), (x, 6.86, 4.3), Wn) for x in (-1.1, 0, 1.1)] + [T.box('sd', (.16, .6, .6), (s_ * 1.88, y, 4.3), Wn) for s_ in (-1, 1) for y in (4.4, 5.8)]
        for s_ in (-1, 1): o += [B.rbox('gp', (.12, .62, .55), (s_ * 2.27, -2.6 + 1.7 * j, 2.15), Dk, None, .04) for j in range(4)] + [T.cyl('gn', .16, .19, .7, (s_ * 2.45, -2.6 + 1.7 * j, 2.15), Bk, seg=12, rot=(0, rad(90), 0)) for j in range(4)]
        for y, h, w in ((-2.8, 9.0, 3.4), (1.4, 11, 4.2)):
            o += [T.cyl('ms', .17, .12, h, (0, y, 3 + h / 2), Dk, seg=10), T.cyl('cn', .5, .4, .5, (0, y, 3 + h * .88), Wd, seg=14)]
            for z, q in ((3 + h * .28, 1.0), (3 + h * .62, .74)):
                hh = h * .26; bm = bmesh.new(); g = [[bm.verts.new(((u - .5) * w * q * (1 - .06 * v), y - .2 - .85 * math.sin(v * math.pi) * (1 - (2 * u - 1) ** 2 * .6), z + v * hh)) for v in [i / 8 for i in range(9)]] for u in [i / 10 for i in range(11)]]; [bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])) for i in range(10) for j in range(8)]
                o += [T.mesh_obj('sl', bm, Sl, True), T.cyl('yd', .09, .09, w * q * 1.1, (0, y - .1, z + hh), Dk, seg=8, rot=(0, rad(90), 0)), T.cyl('yd', .07, .07, w * q * 1.05, (0, y - .1, z), Dk, seg=8, rot=(0, rad(90), 0))]
            bm = bmesh.new(); v = [bm.verts.new((0, y + a, 3 + h + b)) for a, b in ((0, 0), (0, .7), (1.5, .45), (1.5, -.1))]; bm.faces.new(v); o.append(T.mesh_obj('fg', bm, M('ShipFlag', '#e8303c', .8)))
        return o + [T.tube('bs', [(0, -6.6, 4.4), (0, -9.4, 5.8)], .13, Dk), T.sphere('fh', .34, (0, -7.5, 4.1), Go, (1, 1, 1.3), 14, 9), T.tube('rg', [(0, -9.3, 5.8), (0, -2.8, 11.4), (0, 1.4, 13.6), (0, 6.6, 5.4)], .035, Dk)]
    put(_once('P_lship', mk_), (0, 0, 0), (0, 0, 0), 1, e); return e
def lighthouse(loc, s=1.0, rz=0):
    """Red and white lighthouse, 17 m; its lamp comes on with `lit`."""
    def mk_():
        R, Wh, D, Wn = M('LhRed', '#ff4a3f', .5), M('LhWhite', '#fffaf0', .5), M('LhNavy', '#2b3f7a', .5), W.win_mat(); o = [T.cyl('b', 3.0, 2.7, .7, (0, 0, .35), two('LhStone', '#b8a8c0', '#d0c0cc', .8, .9), seg=28)]
        for j in range(6): a, b = 2.3 - .2 * j, 2.3 - .2 * (j + 1); o.append(T.cyl('s', a, b, 2.2, (0, 0, .7 + 1.1 + 2.2 * j), Wh if j % 2 else R, seg=28))
        o += [T.cyl('g', 1.75, 1.75, .25, (0, 0, 14.0), D, seg=28), T.cyl('l', .82, .82, 1.6, (0, 0, 15.0), B._M['LampBall'], seg=18), lathe('r', [(1.35, 0), (1.05, .5), (.4, 1.05), (.08, 1.3), (.05, 1.9), (0, 1.9)], R, 24, (0, 0, 15.8))] + [T.cyl('p', .04, .04, .8, (1.62 * math.cos(a), 1.62 * math.sin(a), 14.5), Wh, seg=6) for a in [j * math.tau / 14 for j in range(14)]] + [lathe('rl', [(1.62, 0), (1.68, .05), (1.62, .1)], Wh, 28, (0, 0, 14.88))]
        for j, (z, a) in enumerate(((4.0, -90), (7.4, -60), (10.6, -100), (6.0, 10), (9.4, 170))): q = 2.3 - .2 * (z - .7) / 2.2; o.append(T.box('w', (.6, .3, 1.0), (q * math.cos(rad(a)), q * math.sin(rad(a)), z), Wn, rot=(0, 0, rad(a + 90))))
        return o + [B.rbox('d', (1.1, .4, 1.9), (0, -2.25, 1.6), D, None, .06)]
    return put(_once('P_llh', mk_), loc, (0, 0, rad(rz)), s)
def car(loc, rz=0, s=.8, c='#ffd23f'):
    """My tiny round car, nose to -Y, 2.7 m at s 1. Lamps = own materials: see blink()."""
    e = B.empty('MyCar', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; C_, Cr, Gl, Bk, Ch = M('McBody', c, .28), M('McCream', '#fff6e0', .35), M('McGlass', '#6fc4ea', .08), M('LostBlack', '#2c2838', .4), M('LostSteel', '#d8e0ea', .25, .8)
    for n, sz, l, m, b in (('a', (1.5, 2.6, .62), (0, 0, .62), C_, .22), ('b', (1.34, 1.35, .62), (0, .22, 1.15), Gl, .22), ('r', (1.30, 1.15, .16), (0, .24, 1.47), Cr, .07), ('bm', (1.56, .16, .18), (0, -1.32, .42), Ch, .06), ('bk', (1.56, .16, .18), (0, 1.32, .42), Ch, .06)): B.rbox('mc' + n, sz, l, m, e, b)
    for s_ in (-1, 1):
        for y in (-.82, .82): T.cyl('mcw', .32, .32, .24, (s_ * .70, y, .32), Bk, seg=20, rot=(0, rad(90), 0)).parent = e; T.cyl('mch', .15, .15, .26, (s_ * .70, y, .32), Ch, seg=14, rot=(0, rad(90), 0)).parent = e
        T.box('mcp', (.05, .05, .5), (s_ * .60, -.40, 1.15), Cr, rot=(rad(-14), 0, 0)).parent = e
    if 'McLamp' not in B._M:
        for n, b, h, k in (('McLamp', '#fff6d8', '#fff0b0', 5.0), ('McTurn', '#ffb04a', '#ff8a1a', 5.0)): g = mk(n); g.p.inputs['Base Color'].default_value = (*B.lin(b), 1); g.p.inputs['Emission Color'].default_value = (*B.lin(h), 1); v = g.val('On', .05); g.L.new(g.math('MULTIPLY', v, k * T.gain()), g.p.inputs['Emission Strength'])
    for s_ in (-1, 1): T.sphere('mcl', .19, (s_ * .48, -1.27, .74), B._M['McLamp'], (1, .5, 1), 18, 12).parent = e; T.sphere('mct', .10, (s_ * .48, -1.30, .50), B._M['McTurn'], (1.5, .5, .8), 12, 8).parent = e
    e['lamp'] = 1; return e
def blink(car_, beats, power=140, F=60):
    """beats = [(on frame, off frame)]: head + turn lamps flash, with a real light in front of the nose."""
    l = light('McBeam', (0, -2.1, .8), 0, '#ffd88a', .35, car_); ks = [(1, 0)]
    for a, b in beats: ks += [(a - .5, 0), (a, 1), (b, 1), (b + 1, .0)]
    for f, v in ks:
        for n in ('McLamp', 'McTurn'): o = B._M[n].node_tree.nodes['On'].outputs[0]; o.default_value = .05 + v; o.keyframe_insert('default_value', frame=f)
        l.data.energy = power * v; l.data.keyframe_insert('energy', frame=f)
    return l

def spill(loc, size, keys=None, seed=1):
    """Wobbly puddle of sea water; keys = [(frame, share of its size)] makes it creep out."""
    bm = bmesh.new(); n = 72; v = [bm.verts.new((q * math.cos(a), q * math.sin(a), 0)) for a in [i * math.tau / n for i in range(n)] for q in [1 + .32 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, seed))) + .12 * noise.noise(Vector((math.cos(a) * 4.5, math.sin(a) * 4.5, seed)))]]; bm.faces.new(v); o = T.mesh_obj('spill', bm, B.water_mat('Spill', '#1f7f98', '#7fe8e8', .05)); o.location = loc; o.scale = (*size, 1)
    for f, k in keys or []: o.scale = (size[0] * k, size[1] * k, 1); o.keyframe_insert('scale', frame=f)
    return o

# ==================================================================================== HAND PROPS
def mug(c, side='L', col='#ffd23f'):
    """Coffee mug with a hot drink in the fist; upright when the forearm is level."""
    U = c.U; e = B.empty('Mug'); m = M('MyMug', col, .35); o = [T.cyl('a', .075, .085, .17, (0, 0, 0), m, seg=22), T.cyl('i', .068, .068, .006, (0, 0, .085), M('Cocoa', '#6a3a22', .3), seg=18), T.tube('h', [(-.08, 0, .05), (-.145, 0, .045), (-.145, 0, -.045), (-.08, 0, -.05)], .015, m), T.cyl('st', .083, .085, .03, (0, 0, -.01), M('MugStripe', '#ff5d6d', .4), seg=22)]
    put(join(o, 'mugM'), (0, 0, 0), (0, 0, 0), 1, e); BT.hold(c, e, side, (0, 0, -1.02), (rad(90), 0, 0)); return e
def keys(c, side='R', s=1.0):
    """Car key fob + key on a ring, sticking out of the fist."""
    e = B.empty('Keys'); Bk, Go, Y = M('LostBlack', '#2c2838', .4), M('LostSteel', '#d8e0ea', .25, .8), M('FobBtn', '#ff4f5e', .4); o = [B.rbox('f', (.10, .055, .16), (0, 0, .0), M('LostWhite', '#fffaf0', .5), None, .02), T.sphere('b', .034, (0, -.03, .03), Y, seg=10, ring=7), T.box('k', (.035, .014, .15), (0, 0, .14), Go), T.box('k2', (.03, .014, .03), (.025, 0, .19), Go), T.tube('r', [(.055 * math.cos(q), 0, -.12 + .055 * math.sin(q)) for q in [j * math.tau / 14 for j in range(15)]], .009, M('Brass', '#ffc24a', .25, .7)), T.sphere('ch', .05, (.0, 0, -.22), M('Duck', '#ffd83a', .4), seg=12, ring=8)]
    put(join(o, 'keyM'), (0, 0, 0), (0, 0, 0), s, e); BT.hold(c, e, side, (0, 0, -1.22), (rad(180), 0, 0)); return e

# ==================================================================================== LIVING ROOM, KNOCKED ON (shot 11)
def kick(f, knocks, w=1.5, d=.16):
    """Swing after knocks [(frame, strength)]: decaying sines added up, 0 before the first."""
    return sum(a * math.sin((f - k) * w) * math.exp(-(f - k) * d) for k, a in knocks if f > k)
def hop(f, knocks, n=2.6):
    """Little jump on each knock, 0..strength."""
    return max([a * math.sin((f - k) / n * math.pi) for k, a in knocks if 0 < f - k < n] + [0])
def living_parts():
    """Hang the three picture frames of W.living() on nails: list of empties to turn round Y."""
    ob = [o for o in bpy.data.objects if o.name.split('.')[0] in ('pf', 'pi')]; out = []
    for a in [o for o in ob if o.name.startswith('pf')]:
        p = a.location.copy(); e = B.empty('Nail', (p.x, p.y, p.z + .13)); out.append(e)
        for o in ob:
            if not o.parent and abs(o.location.x - p.x) < .01 and abs(o.location.z - p.z) < .01: o.parent = e; o.location = o.location - e.location
    return out
def crumbs(f0, F, k=1.0, seed=1, area=(-1.5, 1.5, -1.0, 1.4), z=2.99, n=80, at=None):
    """One knock's worth of ceiling: plaster crumbs that fall and bounce to rest on the rug, and a thin stream of powder under the crack at (x, y)."""
    r = random.Random(seed); G = .068
    ms = [M('Plaster%d' % i, c, .9) for i, c in enumerate(('#fff0d8', '#f0d8b4', '#e0c49c'))]
    for i in range(int(n * k)):
        x, y = r.uniform(*area[:2]), r.uniform(*area[2:]); q = r.uniform(.004, .012) if i % 4 else r.uniform(.014, .028); o = put(_once('P_crumb%d' % (i % 3), lambda: [T.sphere('c', 1, (0, 0, 0), ms[i % 3], (1, .8, .65), 7, 5)]), (x, y, z + .2), (0, 0, 0), q, None, 'crumb'); g = f0 + r.uniform(0, 3.2); fl = .75 if y > .75 and abs(x) < 1.1 else .03; T_ = math.sqrt(2 * (z - fl) / G); vx = r.uniform(-.015, .015); sp = r.uniform(-60, 60)
        A.key_obj(o, g - .3, None, None, .0001); A.key_obj(o, g, None, None, q)
        for t in [-.3, 0] + [T_ * j / 5 for j in range(1, 6)]: A.key_obj(o, g + t, (x + vx * t, y, (z + .2) if t < 0 else z - .5 * G * t * t), (sp * t, sp * t * .7, 0))
        A.key_obj(o, g + T_ + 1.2, (x + vx * T_ * 1.5, y, fl + .06)); A.key_obj(o, g + T_ + 2.4, (x + vx * T_ * 2, y, fl))
    cx, cy = at or (0, 0)
    for i in range(int(110 * k)):                                         # a thin stream of powder out of the crack
        x, y = cx + r.gauss(0, .11), cy + r.gauss(0, .09); q = r.uniform(.003, .0075); o = put(bpy.data.meshes.get('P_crumb%d' % (i % 3)) or _once('P_crumb%d' % (i % 3), lambda: [T.sphere('c', 1, (0, 0, 0), ms[i % 3], (1, .8, .65), 7, 5)]), (x, y, z), (0, 0, 0), .0001, None, 'powder'); o.visible_shadow = False; g = f0 + r.expovariate(.32); v = r.uniform(.12, .20); fl = .75 if y > .75 else .03; T_ = (z - fl) / v; dx = r.gauss(0, .012)
        A.key_obj(o, g - .3, None, None, .0001); A.key_obj(o, g, (x, y, z), None, q); A.key_obj(o, g + 2, (x + dx * 2, y, z - v * 1.2)); A.key_obj(o, g + T_, (x + dx * T_, y, fl), None, q); A.key_obj(o, g + T_ + .5, None, None, .0001)
def crack(x, y, f, seed, z=2.992):
    """Dark crack in the ceiling that jumps open at frame f."""
    r = random.Random(seed); e = B.empty('Crack', (x, y, z)); m = M('CrackD', '#8a5a4a', .9)
    for j in range(5):
        a = j * math.tau / 5 + r.uniform(-.4, .4); p = Vector((0, 0, 0)); pts = [p.copy()]
        for _ in range(5): p = p + Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.025, .075); a += r.choice((-1, 1)) * r.uniform(.2, .75); pts.append(p.copy())
        u = T.tube('cr', pts, .0045, m); u.data.splines[0].order_u = 2; u.parent = e
    for f_, k in ((1, .001), (f, .001), (f + 1, 1)): A.key_obj(e, f_, None, None, k)
    return e
def quilt_mat():
    if 'Quilt' in B._M: return B._M['Quilt']
    g = mk('Quilt'); q = g.xyz(g.tc.outputs['UV']); u, v = g.math('MULTIPLY', q['X'], 9.0), g.math('MULTIPLY', q['Y'], 6.0); c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', u), c.inputs[0]); g.L.new(g.math('FLOOR', v), c.inputs[1]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); col = g.ramp(w.outputs['Value'], [(0, '#ffb02e'), (.2, '#3f7fe0'), (.4, '#fff0d0'), (.55, '#33b8a8'), (.72, '#ff7a5a'), (.88, '#8f6af0')], 'CONSTANT')
    ed = lambda x: g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', x), .5)); e = g.math('MAXIMUM', ed(u), ed(v)); g.L.new(g.mix(g.rng(e, .455, .475), col, '#fff8ea'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .95
    b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .02; g.L.new(g.rng(e, .5, .30), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def blanket(top, x0=-1.0, x1=.98, front=.22, low=.26, back=lambda x: .80):
    """Patchwork quilt over laps: top(x, y) = height of what is under it, back(x) = where it starts, falls over the front edge to z = low."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); nx, ny = 60, 40; g = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx; b = back(x); row = []; zf = top(x, front + .10)
        for j in range(ny + 1):
            t = j / ny; wv = .012 * math.sin(x * 14 + 1.5 * math.sin(x * 5))
            if t < .55: y = b + (front + .06 - b) * t / .55; z = top(x, y) + .012 * noise.noise(Vector((x * 5, y * 5, 0)))
            else:
                u = (t - .55) / .45; y = front + .06 - .10 * sm(0, .25, u) - (.035 * math.sin(x * 17) + .02 * math.sin(x * 31)) * u; z = zf - .02 * sm(0, .2, u) - (zf - low - .02 * math.sin(x * 9)) * max(0, u - .08) / .92
            row.append(bm.verts.new((x, y + wv, z)))
        g.append(row)
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
            for l, (a, c) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uv].uv = (a / nx, c / ny)
    o = T.mesh_obj('quilt', bm, quilt_mat(), True); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .03; md.offset = 1; return o

# ==================================================================================== RENDER
def render(s, mode, KEYF, script_file):
    """A.render_block, plus half frames ('10.5') and lists ('5,20,40'): several stills from one scene build -> renders/tmp/."""
    if mode == 'anim' or mode in KEYF: return A.render_block(s, mode, KEYF, script_file)
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]; c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2); c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, .04); c.adaptive_min_samples = 4
    os.makedirs(os.path.join(D, 'renders', 'tmp'), exist_ok=True)
    for q in mode.split(','): f = float(q); s.frame_set(int(f), subframe=f - int(f)); T.render(os.path.join(D, 'renders', 'tmp', f'shot{NN}-f{q}.jpg')); print('wrote', q, flush=True)
