"""Kit of build agent q2 (shots 05-08).   import kit_q2 as Q
splash(loc, f, ...) drops + crown + rings | drip(c, f0, f1) drops from the shoes | hang(c, f, bend, ...) hang me by the hood on a point | dirto(...) angles
sandwich(name) prop, W.. | pail(...) own bucket in local space (shot 06) | Chalk = strokes on the bucket wall that draw themselves (shot 08)
aim_arm(g, side, target, ...) giant's pinch point to a target | near_folk(...) moving townspeople
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import world as W
import toolkit as T, blocky as B, blocky_act as A
rad = math.radians; M = B.mat; sm = W.sm; fkey = W.fkey
def water_white(): return M('JetW', '#c8fbff', .08, emit=.25)
def foam(): return M('FoamQ', '#f4fffb', .5, emit=.22)

# ==================================================================================== WATER
def _crown(name, r, h, m, lobes=11, seed=1):
    """A flared cup of water with a wavy rim (origin at the water level)."""
    rnd = random.Random(seed); n = lobes * 6; bm = bmesh.new(); ph = [rnd.uniform(.35, .8) for _ in range(lobes)]; rows = []
    for t in (0, .3, .6, .85, 1.0):
        row = []
        for k in range(n): a = k * math.tau / n; lb = ph[(k // 6) % lobes]; w = .5 - .5 * math.cos((k % 6) / 6 * math.tau); top = .66 + .34 * w * lb; R = r * (.72 + .55 * t ** 1.8 * (.8 + .2 * w)); row.append(bm.verts.new((math.cos(a) * R, math.sin(a) * R, h * t * (top if t > .5 else lerp(1, top, t * 2)))))
        rows.append(row)
    [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rows, rows[1:]) for k in range(n)]; o = T.mesh_obj(name, bm, m, smooth=True); o.modifiers.new('s', 'SOLIDIFY').thickness = r * .05; return o
def lerp(a, b, t): return a + (b - a) * t
def torus(name, r, t, m, n=64, parent=None):
    o = W.sweep(name, [(math.cos(k * math.tau / n) * r * (1 + .03 * math.sin(k * 1.7)), math.sin(k * math.tau / n) * r * (1 + .03 * math.cos(k * 1.1)), 0) for k in range(n + 1)], t, m, 8, parent); return o
def splash(loc, f, s=1.0, n=46, up=5.2, g=.068, seed=2, crown=True, rings=3, far=5.0, floor=0.0, name='Spl'):
    """Ballistic drops (keys every 1.5 frames), a cup of water that rises and falls back, foam rings that run outward. g = metres / frame^2."""
    r = random.Random(seed); loc = Vector(loc); m, fo = water_white(), foam(); ob = []
    for k in range(n):
        a = r.uniform(0, math.tau); v = up * s * r.uniform(.45, 1.0) * .13; o_ = r.uniform(.2, .55) * s; vr = r.uniform(.03, .17) * s; q = T.sphere(f'{name}d{k}', r.uniform(.035, .10) * s, (0, 0, 0), m if k % 3 else fo, (1, 1, 1.25), 12, 8); ob.append(q); t0 = r.uniform(0, 3.0); T_ = 2 * v / (g * s)
        fkey(q, f + t0 - .6, scale=(.001,) * 3); fkey(q, f + t0, scale=(1, 1, 1.25)); st = max(1, int(T_ / 1.5))
        for j in range(st + 1): t = T_ * j / st; fkey(q, f + t0 + t, location=loc + Vector((math.cos(a) * (o_ + vr * t), math.sin(a) * (o_ + vr * t), max(floor - .1, v * t - .5 * g * s * t * t))))
        fkey(q, f + t0 + T_, scale=(1, 1, 1)); fkey(q, f + t0 + T_ + .5, scale=(.001,) * 3)
    if crown:
        for j, (rr, hh, d) in enumerate(((.55, 1.5, 0), (.9, .75, 1.5))):
            c = _crown(f'{name}c{j}', rr * s, hh * s, fo if j else m, 11 + 3 * j, seed + j); c.location = loc
            for ff, k, z in ((-1, .001, .001), (0, .75, .35), (2.5, 1.0, 1.0), (5, 1.25, .75), (8, 1.6, .22), (10, 1.8, .001), (10.5, .001, .001)): fkey(c, f + d + ff, scale=(k, k, z))
    for j in range(rings):
        q = torus(f'{name}r{j}', 1.0, .017, fo); q.location = loc + Vector((0, 0, .02))
        fkey(q, f + j * 5 - .5, scale=(.001,) * 3); fkey(q, f + j * 5, scale=(.4 * s, .4 * s, 1.0 * s)); fkey(q, f + j * 5 + 8, scale=(.4 * s + far * .45 * s,) * 2 + (.9 * s,)); fkey(q, f + j * 5 + 22, scale=(far * s,) * 2 + (.02,)); fkey(q, f + j * 5 + 23, scale=(.001,) * 3)
    return ob
def drip(pts, f0, f1, n=18, floor=0.0, g=.068, seed=4, size=.045):
    """Drops that let go of moving points: pts(f) -> [Vector] ."""
    r = random.Random(seed); m = water_white()
    for k in range(n):
        f = lerp(f0, f1, (k + r.random() * .6) / n); p = r.choice(pts(f)); q = T.sphere(f'Drip{k}', size * r.uniform(.7, 1.3), p, m, (1, 1, 1.5), 10, 7); T_ = math.sqrt(2 * max(.1, p.z - floor) / g); fkey(q, f - 1, scale=(.001,) * 3); fkey(q, f, scale=(1, 1, 1.5))
        for j in range(7): t = T_ * j / 6; fkey(q, f + t, location=p - Vector((0, 0, .5 * g * t * t)))
        fkey(q, f + T_, scale=(1, 1, 1.5)); fkey(q, f + T_ + .4, scale=(.001,) * 3)

# ==================================================================================== PEOPLE
def hang(c, f, point, rz, sway=(0, 0), pose=None, expr=None, **over):
    """Me hangs on the hood: c.hood ends exactly on `point`. sway = (rx, ry) deg of the whole body."""
    d = dict(la=(6, 14), ra=(4, 14), le=16, re=18, ll=(8, 4), rl=(-2, 4), lk=16, rk=10); d.update(over); c.root.rotation_euler = (rad(sway[0]), rad(sway[1]), rad(rz)); c.root.location = (0, 0, 0); c.pose(**d); bpy.context.view_layer.update()
    c.root.location = Vector(point) - c.hood.matrix_world.translation; c.key(f)
    if expr: c.face(f, expr)
    return c

# ==================================================================================== THE PAIL (shot 06: the bucket on his knees, own space so it can sit anywhere)
def pail(loc, r0=8.0, r1=9.2, h=14.0, n=30, name='Pail', water=.9):
    """Wooden bucket with gold hoops and a rope handle; origin = middle of its foot. Staves in three wood colours."""
    e = B.empty(name, loc); ws = [W.two(f'PailW{k}', a, b, .35, .75) for k, (a, b) in enumerate((('#d98f48', '#c47a38'), ('#eba95c', '#d58c42'), ('#c8743c', '#b06030')))]; G = M('Hoop', '#e8b04a', .32, .75); r_ = lambda z: r0 + (r1 - r0) * z / h; w = .9; bm = bmesh.new()
    for k in range(n):
        a0, a1 = (k + .02) * math.tau / n, (k + .98) * math.tau / n; am = (a0 + a1) / 2; top = h + .12 * math.sin(k * 2.7)
        P = lambda a, r, z: bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)); v = [[P(a, r_(z) + o_, z) for a in (a0, am, a1)] for z, o_ in ((0, 0), (h * .5, 0), (top, 0), (top, w), (h * .5, w), (0, w))]
        for i in range(6):
            for j in range(2): q = v[i]; p = v[(i + 1) % 6]; bm.faces.new((q[j], q[j + 1], p[j + 1], p[j])).material_index = (k * 7 + k // 3) % 3
        for j in (0, 2): bm.faces.new([v[i][j] for i in range(6)]).material_index = (k * 7 + k // 3) % 3
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name + 'st', bm, ws[0]); [o.data.materials.append(m) for m in ws[1:]]; o.parent = e
    for z in (h * .30, h * .80):
        for sd in (1, -1):
            bm = bmesh.new(); m_ = 72; f_ = (r_(z) + w if sd > 0 else r_(z)); q = [[bm.verts.new((math.cos(k * math.tau / m_) * (f_ + d * sd), math.sin(k * math.tau / m_) * (f_ + d * sd), z + zz)) for k in range(m_)] for d, zz in ((0, 0), (.16, .06), (.16, 1.1), (0, 1.16))]; [bm.faces.new((a[k], a[(k + 1) % m_], b[(k + 1) % m_], b[k])) for a, b in zip(q, q[1:]) for k in range(m_)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); T.mesh_obj(f'{name}h', bm, G, smooth=True).parent = e
    fl = T.cyl(name + 'fl', r0 + .5, r0 + .5, .3, (0, 0, .15), ws[0], seg=48); fl.parent = e; T.cyl(name + 'wt', r_(water) + .05, r_(water) + .05, .1, (0, 0, water), pool_mat(), seg=64, smooth=False).parent = e; return e
def pool_mat():
    """Turquoise water with a light net, object space (small set: cells of about 1.2 m)."""
    if 'PoolQ' in B._M: return B._M['PoolQ']
    g = W.mk('PoolQ'); Q = g.tc.outputs['Object']; vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = .8; g.L.new(Q, vo.inputs['Vector']); c = g.mix(g.rng(g.noise(Q, .22, 3), .35, .65), '#1fb0b8', '#4fdccb'); c = g.mix(g.rng(vo.outputs['Distance'], .48, .78, 0, .6), c, '#ddfff2'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .12; b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .10; b.inputs['Strength'].default_value = .4; g.L.new(g.noise(Q, 1.3, 3), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); B._M['PoolQ'] = g.m; return g.m

# ==================================================================================== FACES
def add_squint(c):
    """New expression 'squint': the right eye half shut under a low brow, the left one open. Call before any c.face()."""
    n = c.name; g = B.empty(f'{n}.f_eyes_squint', (0, 0, 0), c.head); B.FACE.add(g.name); c.faces['eyes_squint'] = g; g.scale = (.001,) * 3
    for src, sg in (('eyes', 1), ('eyes_chill', -1)):
        for o in list(c.faces[src].children):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * sg < 0], context='VERTS'); me = o.data.copy(); bm.to_mesh(me); bm.free(); q = o.copy(); q.data = me; q.animation_data_clear(); T.link(q); q.parent = g
            if '.iris' in o.name: c.irises.append(q)
    c.EXPR = dict(c.EXPR, squint=('flat', 'eyes_squint', 'brow_smirk'))

# ==================================================================================== CLOSE HAND (shot 06): pinch point = origin, comes in from screen left, seen from -Y
def close_hand(name='CloseHand', s=1.0):
    """The giant's right hand up close. .root (key loc), .open(f, 0..1) = the fingers let go."""
    Sk, Nl, Rd = B._M[f'skin{W.SKIN}'], M('GNail', '#ffdcc0', .4), M('CuffG', '#b8382e', .85); e = B.empty(name); e.scale = (s,) * 3
    def seg(p, q, w, par, o, ext=.42):
        p, q = Vector(p) - o, Vector(q) - o; d = q - p; r = d.to_track_quat('Z', 'Y').to_euler(); return B.rbox(name + 's', (w * .96, w, d.length + 2 * w * ext), (p + q) / 2, Sk, par, w * .44, r, seg=6)
    def finger(k, y, js, ws):
        o = Vector(js[0]) + Vector((0, y, 0)); r = B.empty(f'{name}f{k}', o, e); [seg(Vector(a) + Vector((0, y, 0)), Vector(b) + Vector((0, y, 0)), w, r, o) for a, b, w in zip(js, js[1:], ws)]; return r
    ix = finger(0, 0, ((-2.75, 0, 3.75), (-.85, 0, 3.45), (.10, 0, 2.05), (.16, 0, .52)), (1.30, 1.20, 1.08)); th = finger(1, 0, ((-3.3, 0, 1.55), (-1.75, 0, 1.35), (-.56, 0, .36)), (1.40, 1.12))
    for k, (dx, dz) in enumerate(((.25, .45), (.1, .55), (-.35, .5))): finger(2 + k, 1.25 * (k + 1), ((-2.75, 0, 3.6), (-.75 + dx, 0, 3.7 + dz * .4), (.45 + dx, 0, 2.6 + dz), (.75 + dx, 0, 1.4 + dz)), (1.28, 1.16, 1.02))
    B.rbox(name + 'nl', (.10, .70, .85), Vector((.63, 0, .66)) - Vector((-2.75, 0, 3.75)), Nl, ix, .04); q = B.rbox(name + 'nt', (.80, .74, .10), Vector((-.84, 0, .10)) - Vector((-3.3, 0, 1.55)), Nl, th, .04, (0, rad(40), 0))
    B.rbox(name + 'pm', (3.6, 5.0, 3.6), (-4.2, 1.9, 2.75), Sk, e, .9, (0, rad(8), 0), seg=6); B.rbox(name + 'fa', (12, 4.0, 3.5), (-11, 2.0, 3.3), Sk, e, .9, (0, rad(4), 0), seg=5); B.rbox(name + 'cu', (3.0, 5.0, 4.6), (-13.5, 2.0, 3.6), Rd, e, .5)
    def op(f, v): fkey(ix, f, rotation_euler=(0, rad(-22 * v), 0)); fkey(th, f, rotation_euler=(0, rad(13 * v), 0))
    import types; return types.SimpleNamespace(root=e, open=op)

# ==================================================================================== BUCKET SHOTS (07, 08)
FL = .02
def sandwich(name='Sand', s=1.0):
    """Big sandwich 34 cm wide, front = -Y, middle at the origin; crust, lettuce, cheese, tomato."""
    e = B.empty(name); e.scale = (s,) * 3; Br, Cr = M('Bread', '#ffe2a8', .85), M('Crust', '#c9803a', .8); L_, Ch, To = M('Lett', '#6fd04a', .6), M('Chee', '#ffc42e', .5), M('Toma', '#f2473a', .4)
    for z in (-.062, .062): B.rbox(name + 'c', (.34, .22, .058), (0, 0, z), Cr, e, .022); B.rbox(name + 'b', (.315, .226, .040), (0, 0, z), Br, e, .012)
    B.rbox(name + 'l', (.37, .25, .018), (0, 0, -.022), L_, e, .008, (0, rad(2), 0)); B.rbox(name + 'l2', (.35, .26, .014), (.01, 0, .030), L_, e, .006, (rad(2), rad(-3), 0)); B.rbox(name + 'h', (.33, .235, .016), (0, 0, .0), Ch, e, .005); [setattr(T.cyl(name + 't', .062, .062, .016, (x, -.055, .015), To, seg=20), 'parent', e) for x in (-.10, .02, .12)]; return e
def bill_in_fist(m, side='L', w=.62):
    bl = W.bill(w, 'MyBill'); bl.parent = m.el[side]; bl.location = (0, -.02, -.34); bl.rotation_euler = (rad(-90), 0, rad(90)); return bl
def townsfolk(spots, F, look=None, seed=1):
    """Living near people: spots = [(i, x, y, rz, kind)], kind idle | talk | wave | arms. Feet stay, heads and hands move, all out of step."""
    r = random.Random(seed); out = []
    for k, (i, x, y, rz, kind) in enumerate(spots):
        c = W.folk(i, f'near{k}'); f = -4 + r.uniform(0, 5); j = r.randrange(2); A.plant(c, -5, (x, y, FL), rz, 'idle', r.choice(('smile', 'smile', 'flat')))
        while f < F + 9:
            s_ = (-1) ** j; hd = (r.uniform(-7, 4), s_ * r.uniform(6, 22), s_ * 2); o = dict(head=hd, body=(0, s_ * 3, s_ * 1.2))
            if kind == 'talk': o.update(ra=(38 + 16 * (j % 2), 10), re=62 - 20 * (j % 2), la=(6, 8), le=16)
            elif kind == 'wave': o.update(ra=(12, 148 if j % 2 else 126), re=22 if j % 2 else 48)
            elif kind == 'arms': o.update(la=(38, -20), ra=(42, -22), le=84, re=78)
            else: o.update(la=(4 + 5 * (j % 2), 8), ra=(4 - 5 * (j % 2), 8), le=14, re=14)
            A.plant(c, f, (x, y, FL), rz, 'idle', None, **o); c.gaze(f - 1, .5 * s_, 0); f += r.uniform(5, 6.5) if kind == 'wave' else r.uniform(8, 14); j += 1
        if kind == 'talk': [c.face(1 + 7 * q + (k % 3) * 2, 'open' if q % 2 else 'smile') for q in range(F // 7 + 1)]
        out.append(c)
    return out
FAR = [(-9.5, 6.5, 40), (-7.4, 9.2, 25), (-4.8, 11.0, 14), (-1.8, 12.2, 4), (1.4, 11.6, -4), (4.4, 12.4, -10), (7.6, 9.8, -28), (9.8, 6.6, -42), (-3.0, 8.2, 18), (3.0, 8.6, -12), (.2, 9.4, 170), (6.0, 7.0, -40), (-6.0, 6.2, 60), (10.8, 3.2, -70), (-11.0, 2.6, 76), (-8.6, -1.4, 88), (9.4, -4.4, -96), (-1.0, 14.6, 0), (12.6, 4.6, -60)]
def far_crowd(skip=()):
    es = W.crowd([(x, y, FL, rz) for k, (x, y, rz) in enumerate(FAR) if k not in skip], ('stand', 'idle', 'point', 'idle'), ('smile', 'flat', 'open'), seed=5, kinds=12)
    for k, e in enumerate(es):                                                                                                                # a small shift of weight, never a jump
        z0 = e.rotation_euler.z
        for f in range(-4, 90, 11): e.rotation_euler = (0, rad(1.4 * math.sin(f * .19 + k)), z0 + rad(7 * math.sin(f * .11 + k * 1.7))); e.keyframe_insert('rotation_euler', frame=f)
    return es

# ==================================================================================== CHALK (shot 08)
def wall_pt(u, z, off=.03):
    """Point on the bucket's back wall: u = metres to the right along it, z = height, off = distance in front of the boards."""
    r = W.BR + 2.5 * z / W.BH - off; a = u / W.BR; return Vector((math.sin(a) * r, math.cos(a) * r, z))
class Chalk:
    """Strokes on the wall. add(pts [(u, z)], f0, f1) draws one line that grows from its first point to its last; tip(f) -> where the chalk is."""
    def __init__(self, w=.036, col='#ffffff'):
        self.w = w; self.st = []; self.r = random.Random(7); g = W.mk('ChalkQ'); n = g.noise(g.g.outputs['Position'], 26, 3); g.L.new(g.mix(g.rng(n, .30, .62), '#efe6da', col), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = 1; g.L.new(g.mix(g.rng(n, .30, .62), '#efe6da', col), g.p.inputs['Emission Color']); g.p.inputs['Emission Strength'].default_value = .42 * T.gain(); self.m = g.m
    def add(self, pts, f0, f1, w=None, smooth=True, wob=.012):
        P = [Vector(p) for p in pts]; L_ = [0.0]
        for a, b in zip(P, P[1:]): L_.append(L_[-1] + (b - a).length)
        n = max(6, int(L_[-1] / .07)); Q_ = []
        def at(d):
            i = max(j for j in range(len(P) - 1) if L_[j] <= d + 1e-9); t = (d - L_[i]) / max(1e-6, L_[i + 1] - L_[i])
            if not smooth or len(P) < 3: return P[i].lerp(P[i + 1], t)
            a, b, c, e = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
        for k in range(n + 1): q = at(L_[-1] * k / n); Q_.append((q.x + self.r.uniform(-1, 1) * wob, q.y + self.r.uniform(-1, 1) * wob))
        cu = bpy.data.curves.new('Chalk', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w or self.w; cu.bevel_resolution = 1; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(n); W3 = [wall_pt(u, z, .035) for u, z in Q_]
        for k, (sq, p) in enumerate(zip(sp.points, W3)): sq.co = (*p, 1); sq.radius = self.r.uniform(.72, 1.12)
        cu.materials.append(self.m); o = bpy.data.objects.new('Chalk', cu); T.link(o); cu.bevel_factor_mapping_end = 'SPLINE'
        for f, v in ((f0 - 1, 0), (f0, 0), (f1, 1), (f1 + 1, 1)): cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
        for f, h in ((f0 - 1, True), (f0 + .25, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
        self.st.append((f0, f1, W3)); return o
    def linear(self):
        for o in bpy.data.curves:
            if o.animation_data and o.animation_data.action:
                for fc in B._fcurves(o.animation_data.action): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    def tip(self, f, rest):
        """Chalk position at f; between strokes it lifts off and travels; rest(f) = where it waits when nothing is drawn for a while."""
        st = sorted(self.st, key=lambda t: t[0])
        for f0, f1, P in st:
            if f0 <= f <= f1: d = (f - f0) / max(.01, f1 - f0) * (len(P) - 1); i = min(int(d), len(P) - 2); return P[i].lerp(P[i + 1], d - i)
        a = [t for t in st if t[1] < f]; b = [t for t in st if t[0] > f]; p0, f0 = (a[-1][2][-1], a[-1][1]) if a else (rest(f), f - 4); p1, f1 = (b[0][2][0], b[0][0]) if b else (rest(f), f + 4)
        gap = f1 - f0; R = rest(f); lift = Vector((0, -.16, 0))
        if a and b and gap < 5: t = sm(f0, f1, f); return p0.lerp(p1, t) + lift * math.sin(math.pi * t)
        k0 = sm(0, 3.5, f - f0) if a else 1; k1 = sm(0, 3.5, f1 - f) if b else 1; return p0.lerp(R, k0) if (f - f0 < 3.5 and a) else p1.lerp(R, k1)
def circle(u, z, r, a0=90, n=14): return [(u + math.cos(rad(a0 - 372 * k / n)) * r, z + math.sin(rad(a0 - 372 * k / n)) * r) for k in range(n + 1)]

# ==================================================================================== HANDS ON A TARGET
def ik(c, sd, tgt, hint=(0, 0, -1)):
    """Two-bone arm: the hand's centre exactly on tgt (world), elbow towards hint. Use inside A.plant(post=...)."""
    bpy.context.view_layer.update(); U = c.U; a, b = .75 * U, .90 * U; S_ = c.sh[sd].matrix_world.translation; t = Vector(tgt); d = t - S_; L_ = max(abs(a - b) + .01 * U, min(a + b - .004 * U, d.length)); d = d.normalized(); x = (a * a - b * b + L_ * L_) / (2 * L_); h = math.sqrt(max(1e-9, a * a - x * x)); n = Vector(hint); n = (n - d * n.dot(d)).normalized()
    E_ = S_ + d * x + n * h; u = (E_ - S_).normalized(); f = (S_ + d * L_ - E_).normalized(); cs = max(-.9999, min(.9999, u.dot(f))); le = math.acos(cs); Ry = (u * cs - f) / math.sin(le); Rz = -u; Rx = Ry.cross(Rz); R = Matrix((Rx, Ry, Rz)).transposed(); P = c.pelvis.matrix_world.to_3x3().normalized()
    c.sh[sd].rotation_euler = (P.inverted() @ R).to_euler('XYZ', c.sh[sd].rotation_euler); c.el[sd].rotation_euler = (-le, 0, 0)
def duck(loc, rz=0, s=.5):
    e = B.empty('Duck', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; Y, O = M('DuckY', '#ffd428', .3), M('DuckO', '#ff7a2a', .4)
    for p, r, sc, m in (((0, 0, .32), .5, (.82, 1.1, .74), Y), ((0, -.34, .92), .30, (1, 1, 1), Y), ((0, .50, .50), .22, (.7, 1.0, .9), Y), ((0, -.64, .87), .13, (1.1, 1.2, .5), O), ((.38, .08, .40), .28, (.35, 1.0, .65), Y), ((-.38, .08, .40), .28, (.35, 1.0, .65), Y), ((.12, -.58, 1.00), .045, (1, 1, 1), M('FaceInk2', '#1a1420', .3)), ((-.12, -.58, 1.00), .045, (1, 1, 1), M('FaceInk2', '#1a1420', .3))): T.sphere('dk', r, p, m, sc, 24, 16).parent = e
    return e
def ring_buoy(loc, r=.42, rot=(0, 0, 0)):
    e = B.empty('Buoy', loc, None, [rad(v) for v in rot])
    for k in range(8): W.sweep('by', [(math.cos(t) * r, math.sin(t) * r, 0) for t in [(k + j / 6) * math.pi / 4 for j in range(7)]], r * .27, M('BuoyR', '#ff4a55', .4) if k % 2 else M('BuoyW', '#fff8ec', .4), 14, e)
    return e
def bob(o, F, a=.025, ph=0.0):
    z0, r0 = o.location.z, o.rotation_euler.copy()
    for f in range(-3, F + 6, 4): o.location.z = z0 + a * math.sin(f * .38 + ph); o.rotation_euler = (r0.x + rad(3) * math.sin(f * .31 + ph), r0.y + rad(3) * math.cos(f * .27 + ph), r0.z + rad(.5) * f); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== SAME AS SHOT 04: tall hood peak with a cloth knot, big note in the left fist
def hood(m):
    U = m.U; s_ = B._M[f'{m.name}_shirt']; T.sphere('HoodKnot', .17 * U, (0, -.02 * U, .02 * U), s_, (1.5, 1.25, .62), 20, 14).parent = m.hood; T.cyl('HoodC', .34 * U, .13 * U, .62 * U, (0, .03 * U, -.30 * U), s_, seg=20).parent = m.hood
def peak(m, f, v): fkey(m.snag, f, scale=(max(.001, 1.45 * v), max(.001, 1.3 * v), max(.001, 2.15 * v)))
def note(m, f0, f1, step=1.0, w=1.06, F=60):
    """The 100 note, print to the front, its left end closed in my left fist. Call after all of m's keys."""
    b = W.bill(w, 'MyBill'); W.flutter(b, F, amp=.6); s = bpy.context.scene; U = m.U; f = f0
    while f <= f1:
        s.frame_set(math.floor(f), subframe=f % 1); bpy.context.view_layer.update(); h = m.el['L'].matrix_world @ Vector((0, -.05 * U, -.98 * U)); rz = m.root.matrix_world.to_euler().z
        fkey(b, f, location=h + Matrix.Rotation(rz, 3, 'Z') @ (Vector((.44, .005, .13)) * w), rotation_euler=(rad(-6), rad(-4 + 4 * math.sin(f * .7)), rz + rad(5 * math.sin(f * .5)))); f += step
    return b
