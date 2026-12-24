"""Kit of build agent q2 (shots 04, 05): my real open door, sky of white clouds, petals, cloud puffs, milk streams."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import world as W
import toolkit as T, blocky as B, blocky_act as A
M, put, join, sm, lerp, rad, box = W.M, W.put, W.join, W.sm, W.lerp, W.rad, W.box
HW, Z0, Z1 = .76, .34, 2.72                     # half width / floor / top of the door hole (house space)

# ------------------------------------------------------------------ my house with a doorway you can walk through
def open_house():
    """Cut the painted door out of my coral house (after W.town) and build frame, hall and a leaf. Returns the leaf pivot: rotation z 0 = shut, 1.6 = open (swings in)."""
    o = next(q for q in bpy.data.objects if q.type == 'MESH' and abs(q.location.x - W.MYX) < .01 and abs(q.location.y - 5.2) < .01 and q.data.name.startswith('P_casa'))
    me = o.data.copy(); o.data = me; bm = bmesh.new(); bm.from_mesh(me); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        isl, st_ = [], [v]; seen.add(v)
        while st_:
            u = st_.pop(); isl.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen: seen.add(w); st_.append(w)
        if all(abs(u.co.x) < .75 and -.4 < u.co.y < .3 and .15 < u.co.z < 2.85 for u in isl): kill += isl
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    f = max((f for f in bm.faces if f.normal.y < -.99 and abs(f.calc_center_median().y) < .001), key=lambda f: f.calc_area()); mi = f.material_index
    x0, x1 = min(v.co.x for v in f.verts), max(v.co.x for v in f.verts); zt = max(v.co.z for v in f.verts); bmesh.ops.delete(bm, geom=[f], context='FACES_ONLY')
    for a, b, c, d in ((x0, 0, -HW, zt), (HW, 0, x1, zt), (-HW, Z1, HW, zt)):
        q = bm.faces.new([bm.verts.new(p) for p in ((a, 0, b), (c, 0, b), (c, 0, d), (a, 0, d))]); q.material_index = mi
    bm.to_mesh(me); bm.free()
    R = B.empty('MyDoor', (W.MYX, 5.2, .05), None, (0, 0, rad(90))); Wh = M('TrimW', '#fffaf0', .55); Hw = M('HallW', '#ffd9a0', .9, emit=.22); Hs = M('HallS', '#ffc27a', .9, emit=.16); Fl = W.two('HallF', '#c98a52', '#b5743e', 3, .6)
    parts = [box('fr', (.13, .16, Z1 - Z0 + .02), (s * (HW + .06), -.03, (Z0 + Z1) / 2), Wh) for s in (-1, 1)] + [box('fr', (2 * HW + .36, .20, .16), (0, -.035, Z1 + .09), Wh)]
    parts += [box('hb', (2.8, .06, 2.7), (0, 2.5, 1.7), Hw), box('hs', (.06, 2.42, 2.7), (-1.35, 1.29, 1.7), Hs), box('hs', (.06, 2.42, 2.7), (1.35, 1.29, 1.7), Hs), box('hc', (2.8, 2.42, .06), (0, 1.29, 3.05), Hw), box('hf', (2.7, 2.5, .04), (0, 1.27, Z0 - .01), Fl), box('rg', (1.1, 1.7, .02), (0, 1.3, Z0 + .02), M('HallR', '#1fa8a0', .9))]
    parts += [box('pf', (.70, .05, .56), (-.35, 2.45, 2.0), Wh), box('pp', (.58, .06, .44), (-.35, 2.44, 2.0), M('HallP', '#3fa9e0', .8)), T.sphere('ps', .10, (-.25, 2.41, 2.05), M('BushY', '#ffd83a', .6), (1, .1, 1), 16, 10), box('tb', (.7, .4, .06), (.85, 2.2, 1.12), Wh), box('tl', (.08, .3, .75), (.85, 2.2, .75), Wh)]
    put(join(parts, 'DoorSet'), (0, 0, 0), parent=R)
    L = B.empty('Leaf', (HW, .05, Z0), R); Sh = M('Shut#1fa8a0', '#1fa8a0', .6); w = 2 * HW - .02; h = Z1 - Z0 - .03; Dk = M('LeafD', '#168a86', .6); G = M('CrownG', '#ffb41c', .28, .8)
    lp = [box('l', (w, .07, h), (-w / 2, 0, h / 2), Sh), box('lg', (.9, .09, .62), (-w / 2, 0, h * .76), M('HGlass', '#6fc4ea', .1, .1)), box('lm', (.06, .10, .62), (-w / 2, 0, h * .76), Wh), box('lm', (.9, .10, .06), (-w / 2, 0, h * .76), Wh)] + [box('lp', (.50, .09, .85), (-w / 2 + s * .32, 0, h * .30), Dk) for s in (-1, 1)] + [T.sphere('lk', .06, (-w + .13, y, h * .46), G, seg=14, ring=10) for y in (-.10, .10)]
    put(join(lp, 'DoorLeaf'), (0, 0, 0), parent=L); W.light('HallL', (W.MYX - 1.1, 5.2, 2.6), 45, '#ffd8a0', .4); return L
def key_leaf(L, f, a): L.rotation_euler = (0, 0, rad(-a)); L.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ petals, blades, puffs
COLS = ('#ffffff', '#ff7ab8', '#ffd22e', '#ff6a5a')
def bits():
    """Small falling things: 4 blossoms + 2 grass blades + 1 sod clump (about 1 unit wide)."""
    if 'P_bit0' in W._P: return [W._P[f'P_bit{k}'] for k in range(7)]
    for k in range(4):
        bm = bmesh.new(); c = bm.verts.new((0, 0, 0))
        for j in range(5):
            a = j * 1.2566; P = lambda r, d, z: bm.verts.new((math.cos(a + d) * r, math.sin(a + d) * r, z)); bm.faces.new((c, P(.28, -.45, .03), P(.50, -.28, .08), P(.54, 0, .06), P(.50, .28, .08), P(.28, .45, .03)))
        o = T.mesh_obj('bt', bm, M(f'Bit{k}', COLS[k], .6), smooth=False); s = T.sphere('bc', .13, (0, 0, .03), M('BushY', '#ffd83a', .6) if k != 2 else M('BitO', '#ff9a3c', .6), (1, 1, .5), 10, 6); W._P[f'P_bit{k}'] = join([o, s], f'P_bit{k}')
    for k in range(2):
        bm = bmesh.new(); r = [(bm.verts.new((x, -.055 * w, .10 * math.sin(x * 3 + k))), bm.verts.new((x, .055 * w, .10 * math.sin(x * 3 + k)))) for x, w in ((-.5, .5), (-.2, 1), (.15, .9), (.5, .1))]; [bm.faces.new((a[0], b[0], b[1], a[1])) for a, b in zip(r, r[1:])]; W._P[f'P_bit{4 + k}'] = join([T.mesh_obj('bl', bm, M(f'BitG{k}', ('#4fbf3e', '#8fe04c')[k], .8), smooth=True)], f'P_bit{4 + k}')
    r = random.Random(3); o = [T.sphere('so', .30, (0, 0, 0), M('BitG0', '#4fbf3e', .8), (1, 1, .6), 10, 7)]
    for j in range(16): a = r.uniform(0, 6.28); d = Vector((math.cos(a) * r.uniform(.2, .6), math.sin(a) * r.uniform(.2, .6), r.uniform(.3, .6))); o.append(T.cyl('sb', .06, .004, d.length, d / 2, M(f'BitG{j % 2}', ('#4fbf3e', '#8fe04c')[j % 2], .8), seg=5)); o[-1].rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    W._P['P_bit6'] = join(o, 'P_bit6'); return [W._P[f'P_bit{k}'] for k in range(7)]
def fling(p0, v, g, f0, f1, s, k, r, flutter=0.0, floor=None, drag=0.0):
    """One bit thrown at f0 with speed v (m per key frame), gravity g; tumbles; scale in at f0. Linear keys. Stops flat on `floor`."""
    o = put(bits()[k], p0, (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)), .001); w = Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.4, .4))); r0 = Vector(o.rotation_euler); ph = r.uniform(0, 6.28); p0, v = Vector(p0), Vector(v); f = f0; dn = False
    for ff in (-2, f0): W.fkey(o, ff, scale=(.001,) * 3)
    W.fkey(o, f0 + .8, scale=(s,) * 3); W.fkey(o, f1 + 2, scale=(s,) * 3)
    while f <= f1 + 1:
        t = f - f0; q = (1 - math.exp(-drag * t)) / drag if drag else t; p = p0 + Vector((v.x * q, v.y * q, v.z * q - (g * t * t / 2 if not drag else g * (t - q) / drag))) + Vector((math.sin(ph + t * .45), math.cos(ph + t * .38), 0)) * flutter; rt = r0 + w * t
        if floor is not None and p.z <= floor and not dn: p.z = floor; rt = Vector((0, 0, rt.z)); dn = True
        W.fkey(o, f, location=p, rotation_euler=tuple(rt))
        if dn: W.fkey(o, f1 + 3, location=p, rotation_euler=tuple(rt)); break
        f += 1.5
    W.H.setdefault('linear', []).append(o); return o
def puff_ring(c, R0, R1, f, n=16, s=9.0, life=12, seed=1, flat=.6):
    """White cloud lumps burst out of the rim of a meadow and melt away."""
    r = random.Random(seed); m = W.cloud_mat()
    for k in range(n):
        a = k / n * math.tau + r.uniform(-.15, .15); d = Vector((math.cos(a), math.sin(a) * flat, 0)); q = s * r.uniform(.6, 1.3); o = put(W.S.puff(k, m), Vector(c) + d * R0, (0, 0, r.uniform(0, 6)), .001); o.color = (0, 0, 0, 1)
        for df, t, sc in ((-1, 0, .001), (0, .05, .35), (2.5, .55, 1.0), (6, .85, .85), (life, 1, .001)): W.fkey(o, f + df, location=Vector(c) + d * lerp(R0, R1, t) + Vector((0, 0, s * (1.6 * t - 1.2 * t * t))), scale=(q * sc,) * 3)

# ------------------------------------------------------------------ clouds that become meadows
def bright_clouds(k=.16):
    """The shaded undersides of W.meadow clouds are grey-blue against a blue sky: a little own light in their own colour keeps them white."""
    m = W.cloud_mat(); p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); l = p.inputs['Base Color'].links; m.node_tree.links.new(l[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = k * T.gain()
def turn(m, f, dur=6, el=20, drop=.10, seed=0):
    """Cloud m turns into a meadow: green pours over it from f to f + dur while it dips, rolls its top over to us (el = how high it hangs, deg) and swings back."""
    e = m.root; p = e.location.copy(); r = random.Random(seed); s = m.s; tz_ = r.uniform(-.10, .10); a1, a2, yw = el + 34, el + 7, math.atan2(-p.x, p.y); e.rotation_mode = 'YXZ'
    W.grass(m, -2, 0); W.grass(m, f, 0); W.grass(m, f + dur * .5, .55); W.grass(m, f + dur, 1); W.grass(m, f + 90, 1)
    for ff, dz, rx, sq in ((-2, 0, 0, 1), (f - 1.5, 0, 0, 1), (f + dur * .3, .6, -7, .90), (f + dur, -1.0, a1, 1.10), (f + dur + 4, .4, a2 - 5, .96), (f + dur + 8, 0, a2 + 2, 1), (f + dur + 13, 0, a2, 1), (f + 90, 0, a2, 1)):
        W.fkey(e, ff, location=p + Vector((0, 0, dz * drop * s)), rotation_euler=(rad(rx), tz_ * rx / a2, yw * min(1, max(0, rx / a2))), scale=(1 + (1 - sq) * .5, 1 + (1 - sq) * .5, sq))
def shed(m, f, n=9, seed=0, size=.045):
    """Clumps and blossoms drop off the front rim."""
    r = random.Random(seed + 70); p = m.root.location
    for k in range(n): a = r.uniform(3.5, 5.9); fling(p + Vector((math.cos(a) * m.s * .95, math.sin(a) * m.s * .72, -.03 * m.s)), (math.cos(a) * .02 * m.s, -.02 * m.s, r.uniform(.01, .04) * m.s), .011 * m.s, f + r.uniform(1, 6), f + 34, m.s * size * r.uniform(.7, 1.3), (6, 0, 1, 6, 2, 3)[k % 6], r)

# ------------------------------------------------------------------ SHOT 05: milk
def _drop():
    """Fat milk drop, 1 long (z 0..1), pointed tail up."""
    if 'P_mdrop' not in W._P:
        bm = bmesh.new(); rg = [[bm.verts.new((math.cos(a) * R, math.sin(a) * R, z)) for a in [i * math.tau / 10 for i in range(10)]] for z, R in ((0, .02), (.05, .09), (.14, .13), (.26, .12), (.5, .06), (1, .008))]; [bm.faces.new((p[i], p[(i + 1) % 10], q[(i + 1) % 10], q[i])) for p, q in zip(rg, rg[1:]) for i in range(10)]
        W._P['P_mdrop'] = join([T.mesh_obj('md', bm, M('Milk', '#ffffff', .25, emit=.25), smooth=True)], 'P_mdrop'); W._P['P_mdrop'].shade_smooth()
    return W._P['P_mdrop']
def drip(top, z1, F, l=.22, w=.22, g=.068, v0=0.0, gap=3.0, f0=-9.0, f1=None, r=random):
    """One drop that falls again and again from `top` to height z1 (g metres per key frame squared)."""
    o = put(_drop(), top, (0, 0, r.uniform(0, 6)), .001); o.visible_shadow = False; h = top[2] - z1; n = (-v0 + math.sqrt(v0 * v0 + 2 * g * h)) / g if g else h / v0; f = f0; f1 = F + 4 if f1 is None else f1; hid = (.001,) * 3; W.fkey(o, -12, scale=hid)
    while f < f1:
        W.fkey(o, f - .02, scale=hid); W.fkey(o, f, scale=(w, w, l * .5)); W.fkey(o, f + n, scale=(w, w, l)); W.fkey(o, f + n + .02, scale=hid)
        for t in [n * i / 5 for i in range(6)]: W.fkey(o, f + t, location=(top[0], top[1], top[2] - v0 * t - g * t * t / 2))
        f += n + gap * r.uniform(.6, 1.4)
    W.H.setdefault('linear', []).append(o); return o
def streams(c, R, F, n=26, seed=1, ry=.72, zt=-30, z1=-10):
    """Milk pours off a far meadow: long white drops under its front rim."""
    r = random.Random(seed)
    for k in range(n): a = r.uniform(3.35, 6.07); q = R * r.uniform(.55, .95); drip((c[0] + math.cos(a) * q, c[1] + math.sin(a) * q * ry, c[2] + zt * r.uniform(.7, 1.1)), z1, F, R * r.uniform(.13, .22), R * .075, .10, R * .035, 1.0, r.uniform(-14, 0), None, r)
def gutter(x, y0, y1, w=.34, seed=0):
    """Wavy strip of milk along the kerb."""
    bm = bmesh.new(); n = int((y1 - y0) * 3); s = 1 if x < 0 else -1; a, b = [], []
    for i in range(n + 1): y = y0 + (y1 - y0) * i / n; k = w * (1 + .45 * math.sin(y * 1.7 + seed) + .25 * math.sin(y * 4.1 + 2 * seed)); a.append(bm.verts.new((x, y, .024))); b.append(bm.verts.new((x + s * k, y, .010)))
    [bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]) if s > 0 else (a[i], a[i + 1], b[i + 1], b[i])) for i in range(n)]; return T.mesh_obj('Gutter', bm, M('MilkP', '#fffdf6', .10), smooth=True)
def brolly(cols=('#ff5a7a', '#fffaf0'), R=.62, name='Brolly'):
    """Umbrella, origin at the hand; canopy 1.0 above."""
    key = 'P_br' + cols[0]
    if key not in W._P:
        o = [T.cyl('st', .014, .014, 1.10, (0, 0, .42), M('BrSt', '#fff6e8', .4), seg=8), T.sphere('tp', .03, (0, 0, 1.17), M('BrSt', '#fff6e8', .4), seg=10, ring=8)]
        for k in range(8):
            bm = bmesh.new(); g = [[bm.verts.new((math.cos(a) * R * t * (1 - .10 * math.sin(math.pi * j / 4) * t), math.sin(a) * R * t * (1 - .10 * math.sin(math.pi * j / 4) * t), .84 + .32 * math.sqrt(max(0, 1 - (t * .96) ** 2)))) for j, a in enumerate([(k + i / 4) * math.tau / 8 for i in range(5)])] for t in (.02, .3, .55, .78, 1)]
            [bm.faces.new((p[j], p[j + 1], q[j + 1], q[j])) for p, q in zip(g, g[1:]) for j in range(4)]; o.append(T.mesh_obj('pn', bm, M('Br' + cols[k % 2], cols[k % 2], .6), smooth=True))
        W._P[key] = join(o, key)
    return put(W._P[key], (0, 0, 0), name=name)
def spoon(name='Spoon'):
    """Origin at the hand (grip), bowl of the spoon at +Z .25 with milk and one loop."""
    Me = M('PlM', '#dfe6ee', .25, .7); e = put(join([box('h', (.020, .012, .24), (0, 0, .07), Me), T.sphere('b', .050, (0, 0, .235), Me, (.8, .45, 1), 14, 10)], name + 'M'), (0, 0, 0), name=name); e['food'] = 1; q = put(join([T.sphere('m', .040, (0, -.010, .235), M('Milk', '#ffffff', .25, emit=.25), (.8, .45, 1), 12, 8), T.cyl('lo', .026, .026, .018, (0, -.03, .24), M('Loop#e8574a', '#e8574a', .7), seg=12, rot=(1.2, 0, 0))], name + 'F'), (0, 0, 0), parent=e, name=name + 'Food'); return e
def _wm(o): return (_wm(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis
def reach(c, side, tgt, **pose):
    """Like A.reach_grid but with plain matrix maths (no scene updates: 1000x faster in a big scene). Root stays. Returns ((fwd, out), bend)."""
    ka, ke = ('la', 'le') if side == 'L' else ('ra', 're'); tgt = Vector(tgt); hand = Vector((0, 0, -.9 * c.U)); best = (9, 90, 0, 30)
    def go(fs, os_, bs):
        nonlocal best
        for b in bs:
            for o in os_:
                for f in fs:
                    c.pose(**dict(pose, **{ka: (f, o), ke: b})); m = (_wm(c.el[side]) @ hand - tgt).length
                    if m < best[0]: best = (m, f, o, b)
    go(range(0, 181, 12), range(-60, 61, 12), range(0, 141, 20)); _, f, o, b = best; go(range(f - 8, f + 9, 4), range(o - 8, o + 9, 4), range(max(0, b - 15), b + 16, 5)); _, f, o, b = best; go(range(f - 3, f + 4), range(o - 3, o + 4), range(max(0, b - 4), b + 5, 2))
    print('reach', c.name, side, round(best[0], 3), best[1:]); return (best[1], best[2]), best[3]
def fatten(o, k=1.5):
    """W.milk drops are thin on a phone: widen every drop (16 vertices each) round its own axis."""
    v = o.data.vertices
    for i in range(0, len(v) - 15, 16):
        g = [v[i + j] for j in range(16)]; cx, cy = sum(q.co.x for q in g) / 16, sum(q.co.y for q in g) / 16
        for q in g: q.co.x = cx + (q.co.x - cx) * k; q.co.y = cy + (q.co.y - cy) * k
