"""World for 'If You Saw a Fishing Hook Hanging From the Sky' (Roblox-style: golden wheat, a warm lake on top of the clouds, a giant's bucket).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). W.P = shadow-walked-out kit, W.S = stolen-sun kit, W.V = volcano kit, W.K = ocean kit: reuse their CODE, never their places.

START  s = W.setup(look, spp, pct) -> sets -> cast -> T.anim_setup(F) -> keys -> camera -> W.finish() -> A.render_block(...)
LOOK   'field' (1, 2, 4) | 'street' (3, night) | 'lake' (5, 6, 14, 15) | 'bucket' (7-11) | 'sunset' (12, 13 and the end of 11)
STATE  W.state(f, night=0..1): 0 = the day palette, 1 = SUNSET (looks field / lake / bucket). W.sun(f, elev, azim) turns the sun lamp (low sun = 12-16).
AXES   A Blocky faces -Y at rot_z 0; to +X = 90; to +Y = 180. Sun light travels to +Y and down (azim turns it).
SETS   W.field(F) golden wheat, path along Y (x = 0, 2.4 m wide), red barn, windmill, far patchwork hills; W.fz(x, y) ground height; the camera belongs at y < 0 looking +Y
       W.lake(F, eye=) turquoise water z = 0 (radius W.LR), giant lily pads + reeds, peach cloud banks and towers all round | W.pad(loc, r) W.reeds(pts)
       W.bucket(F) inside of the wooden bucket: floor z 0 (ankle-deep water at .10), radius W.BR = 19 at the foot, 21.5 at the rim, rim at z = W.BH = 45, sky above | W.camp() its lived-in props
       W.farland(F) land far below (z = 0, 12 km wide): patchwork fields, river, tiny villages; hang the camera at z 300-900 | W.cloud(loc, s, k) one puffy peach cloud, W.puffs(pts)
PROPS  h = W.hook(size, line=400, bill=True) origin = the EYE at the top, hook hangs down -Z, opens to +X; h.root (key loc/rot), h.bill (empty on the point; W.flutter(b, F)), h.tip / h.bend local points (metres, from the eye)
       b = W.bill(w) green 100 note (free one, for a hand: BT.hold) | W.boat(L, Wd, Hh, col, ...) open rowboat, bow at -Y, keel z 0 | W.jet(loc, h) water squirt (key .scale) | W.couch(tag=True) | W.line(a, b, r)
CAST   W.me(party=False) purple hoodie, lime belt bag, orange shoes; c.snag + W.snag(c, f, v) = the hood pulled up to a point (0..1); c.hood = empty at that point (where the hook sits)
       W.mailman() | W.lady() | W.folk(i) | W.crowd(spots, poses, faces) cheap still copies [(x, y, z, rz)]
       g = W.giant(h=60) kind old giant; W.hand(g, f, 'R', curl=0..1, pinch=0..1); g.pinch['R'] = empty between thumb and finger tips; W.rod(g, 'R') -> r.tip empty
       W.big_boat() his patched leaky boat (140 m), W.seat() = bench point (boat space); W.fisher() = boat + giant sitting + rod: returns .root .boat .g .rod (key .root)
       W.face_light(loc, power) soft warm lamp near faces
"""
import bpy, bmesh, math, random, os, sys, importlib.util, types
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('shadowkit', os.path.join(HERE, '..', '..', 'shadow-walked-out', 'blender', 'world.py')); P = importlib.util.module_from_spec(_sp); sys.modules['shadowkit'] = P; _sp.loader.exec_module(P)
S, V, K = P.S, P.V, P.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; NT, mk, light, st, state, boxes = V.NT, V.mk, V.light, S.st, S.state, S._boxes
_person0 = B.person
def _person(i, name=None, h=None, **kw):
    """Nobody but me wears purple."""
    if ['#e8505a', '#3f8fe8', '#ffb52e', '#2fb58a', '#8a5cf0', '#ff7ab0', '#f4efe2', '#2f4a7f', '#ff8a3d'][(i * 4 + i // 7) % 9] == '#8a5cf0': c = ('#1fa8b8', '#e86a3a', '#6fbf4a')[i % 3]; kw = dict(dict(shirt=c, **({} if i % 7 in (0, 2, 4) else dict(sleeves=c))), **kw)
    return _person0(i, name, h, **kw)
B.person = _person
H, _P = V.H, V._P; face_light, folk, crowd, finish = P.face_light, P.folk, P.crowd, P.finish

# ==================================================================================== SKY
#  top, mid, horizon, low | ambient colour, amount | key (energy, colour), elev, azim | haze (colour, start, full, max) | stars | cloud colour, amount
_SET = ('#4650b8', '#d8749c', '#ffb45e', '#ff9460', '#c2a0dc', .70, (5.2, (1.0, .64, .36)), 14, -34, ('#ffb084', 160, 3400, .55), .10, '#ffd2a0', 1.0)
P.PAL.update(
    field=('#1b78dc', '#5cb4f4', '#d2edfc', '#cfe9fb', '#a6c8f2', .82, (5.8, (1.0, .92, .74)), 44, -34, ('#cfe6fb', 160, 3400, .50), 0, '#ffffff', .95),
    lake=('#2272d6', '#74c4f2', '#ffe4c4', '#ffcaa2', '#bccbf4', .84, (5.2, (1.0, .90, .72)), 40, -34, ('#ffe2c8', 260, 3200, .55), 0, '#fff2e0', .9),
    skyset=_SET,
    farset=('#4a5cc4', '#e08a9c', '#ffc474', '#ffa468', '#b4b4e8', .78, (5.0, (1.0, .78, .54)), 20, -34, ('#ffc49c', 500, 5200, .42), .06, '#ffe0bc', 1.0))
P.LOOKS.update(field=('field', 'skyset'), lake=('lake', 'skyset'), bucket=('lake', 'skyset'), sunset=('farset', 'farset'), street=('night', 'night'))
def setup(look='field', spp=16, pct=100):
    s = P.setup(look, spp, pct); H['F'] = 60
    if look == 'street': state(None, 1.0, 0.0, 1.0)
    return s
def sun(f=None, elev=44, azim=-34):
    o = H['sun']; o.rotation_euler = (rad(90 - elev), 0, rad(azim))
    if f is not None: o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== SMALL HELPERS
def sweep(name, pts, rs, m, seg=20, parent=None):
    """Smooth tapered tube through points with a radius each (hook, rod, handle, horn...)."""
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []; up = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = (up - d * up.dot(d)).normalized() if up else d.orthogonal().normalized(); up = u; w = d.cross(u); r = rs[i] if isinstance(rs, (list, tuple)) else rs
        rings.append([bm.verts.new(p + (u * math.cos(k * math.tau / seg) + w * math.sin(k * math.tau / seg)) * r) for k in range(seg)])
    for a, b in zip(rings, rings[1:]): [bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])) for k in range(seg)]
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); o = T.mesh_obj(name, bm, m, smooth=True); o.data.set_sharp_from_angle(angle=rad(50))
    if parent: o.parent = parent
    return o
def line(a, b, r=.02, parent=None, name='Line'):
    m = M('FishLine', '#ffffff', .35, emit=.35, haze=False); return sweep(name, [a, b], r, m, 8, parent)
def steel(): return M('HookSteel', '#e6eef8', .16, .92)
def lerp(a, b, t): return a + (b - a) * t
def fkey(o, f, **kw): [setattr(o, k, v) or o.keyframe_insert(k, frame=f) for k, v in kw.items()]
def _grid(name, xs, ys, h, m):
    w = len(xs); me = bpy.data.meshes.new(name); me.from_pydata([(x, y, h(x, y)) for y in ys for x in xs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); T.link(o); return o
def _swayers(name, meshes, F, amp=.10, per=22):
    """Collections of wind-blown clumps: one evaluated mesh per kind, hundreds of cheap instances."""
    out = []
    for k, me in enumerate(meshes):
        o = bpy.data.objects.new(f'{name}{k}', me); col = bpy.data.collections.new(f'{name}C{k}'); col.objects.link(o); o.shape_key_add(name='Basis'); q = o.shape_key_add(name='w'); q.slider_min = -2; q.value = 0; zt = max(v.co.z for v in me.vertices)
        for v, d in zip(me.vertices, q.data): t = max(0, v.co.z / zt) ** 1.7; d.co = v.co + Vector((amp * t, amp * .35 * t, -amp * .2 * t))
        for f in range(-2, F + 8, 3): q.value = .5 + .8 * math.sin((f / per + k * .19) * math.tau) + .25 * math.sin(f / per * 14 + k); q.keyframe_insert('value', frame=f)
        out.append(col)
    return out
def inst(col, loc, rz=0.0, s=1.0, parent=None):
    e = bpy.data.objects.new(col.name + 'i', None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; e.empty_display_size = .01; T.link(e); e.parent = parent; return e

# ==================================================================================== WHEAT FIELD
def fz(x, y): return 0.0 if y < 70 and abs(x) < 90 else sm(70, 260, max(y, abs(x) * .8)) * (7 + 15 * n2(x, y, 150.0, 2.0) + 5 * n2(x, y, 52.0, 5.0)) + 46 * sm(500, 2600, y) * (1 + n2(x, y, 420.0, 7.0))
FIELDS = [(0, '#efb83c'), (.2, '#8ccf4c'), (.36, '#f6cf5a'), (.52, '#5cb24e'), (.66, '#e8a636'), (.80, '#b7dc62'), (.92, '#f0c848')]
GREENS = [(0, '#5cb84e'), (.2, '#8fd24c'), (.36, '#f2cc50'), (.50, '#3fa050'), (.66, '#b4dc58'), (.80, '#4fb45e'), (.92, '#eebc48')]
def patch_mat(name='Patch', cell=150.0, path=True, river=False):
    """Fields seen from above or far away: big cells in gold and green with furrows and dark hedges; near x = 0 the dirt path."""
    if name in B._M: return B._M[name]
    g = mk(name); Q = g.g.outputs['Position']; q = g.xyz(Q); wn = g.noise(Q, 1.6 / cell, 2)
    def vor(feat):
        v = g.N.new('ShaderNodeTexVoronoi'); v.feature = feat; v.voronoi_dimensions = '2D'; v.distance = 'EUCLIDEAN'; v.inputs['Scale'].default_value = 1 / cell; v.inputs['Randomness'].default_value = .8; g.L.new(Q, v.inputs['Vector']); return v
    c1, ed = vor('F1'), vor('DISTANCE_TO_EDGE'); r = g.xyz(c1.outputs['Color']); c = g.ramp(r['X'], GREENS if river else FIELDS, 'CONSTANT'); an = g.math('MULTIPLY', r['Y'], 6.28)
    fu = g.math('SINE', g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', q['X'], g.math('COSINE', an)), g.math('MULTIPLY', q['Y'], g.math('SINE', an))), 62.0 / cell)); c = g.mix(g.rng(fu, -.2, .9, 0, .26), c, '#a8742a'); c = g.mix(g.rng(g.noise(Q, 3.2 / cell, 4), .35, .7, 0, .30), c, '#fff0a0')
    c = g.mix(g.rng(g.math('ADD', ed.outputs['Distance'], g.math('MULTIPLY', wn, .02)), .040, .022), c, '#2f8a48')
    if river: d = g.math('ABSOLUTE', g.math('ADD', q['X'], g.math('ADD', g.math('MULTIPLY', g.math('SINE', g.math('DIVIDE', q['Y'], 310.0)), 190.0), g.math('MULTIPLY', g.math('SUBTRACT', wn, .5), 300.0)))); k = g.rng(d, 34, 27); c = g.mix(g.rng(d, 52, 44), c, '#f2dfa6'); c = g.mix(k, c, '#2fb6dc'); g.L.new(g.rng(k, 0, 1, .9, .12), g.p.inputs['Roughness'])
    else: g.p.inputs['Roughness'].default_value = .9
    if path: near = g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', q['X']), 92, 78), g.rng(q['Y'], 78, 62)); c = g.mix(near, c, g.mix(g.rng(g.noise(Q, .8, 4), .35, .65), '#b98430', '#d9a440')); c = g.mix(g.math('MULTIPLY', near, g.rng(g.math('ADD', g.math('ABSOLUTE', q['X']), g.math('MULTIPLY', g.noise(Q, 1.1, 3), .5)), 1.62, 1.36)), c, g.mix(g.rng(g.noise(Q, 2.4, 5), .35, .65), '#c98d56', '#edc48c'))
    g.L.new(c, g.p.inputs['Base Color']); b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .05 if path else 2.0; g.L.new(g.noise(Q, 4.0 if path else .05, 4), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def _wheat(k):
    r = random.Random(k + 3); bm = bmesh.new(); ms = [M('WheatS', '#d8a83a', .8), M('WheatH', '#f7c94e', .75), M('WheatH2', '#ffdc7a', .75), M('WheatG', '#a9b84a', .85)]
    for i in range(34):
        x, y = r.uniform(-.5, .5), r.uniform(-.5, .5); h = r.uniform(.70, .98); a = r.uniform(0, 6.28); ln = r.uniform(.03, .14); t = Vector((x + math.cos(a) * ln, y + math.sin(a) * ln, h)); w = Vector((-math.sin(a), math.cos(a), 0)) * .010; f = bm.faces.new([bm.verts.new(q) for q in (Vector((x, y, 0)) - w, Vector((x, y, 0)) + w, t + w, t - w)]); f.material_index = 3 if i % 6 == 0 else 0
        if i % 3 == 0: p0 = Vector((x, y, 0)).lerp(t, .45); e = p0 + Vector((math.cos(a + 2) * .16, math.sin(a + 2) * .16, .05)); bm.faces.new([bm.verts.new(q) for q in (p0 - w, p0 + w, (p0 + e) / 2 + w + Vector((0, 0, .07)), e)]).material_index = 3
        d = Vector((math.cos(a) * .45, math.sin(a) * .45, 1)).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); L_ = r.uniform(.17, .24); mi = 1 + (i % 3 == 0); rg = []
        for tt, rr in ((0, .010), (.25, .030), (.6, .027), (1, .004)): rg.append([bm.verts.new(t + d * L_ * tt + (u * math.cos(j * 1.2566) + v * math.sin(j * 1.2566)) * rr) for j in range(5)])
        for p_, n_ in zip(rg, rg[1:]): [setattr(bm.faces.new((p_[j], p_[(j + 1) % 5], n_[(j + 1) % 5], n_[j])), 'material_index', mi) for j in range(5)]
    me = bpy.data.meshes.new(f'wheat{k}'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; return me
def sunflower(k=0):
    key = f'P_sunf{k % 2}'
    if key not in _P:
        G, Y, Br = M('SunfG', '#4f9f3f', .8), M('SunfY', '#ffcf1f', .7), two('SunfB', '#6a3a1c', '#4a2612', 30, .9); o = [T.cyl('s', .028, .022, 1.35, (0, 0, .675), G, seg=7)]
        for j, z in enumerate((.45, .75, 1.0)): o.append(T.sphere('l', 1, (.17 * (-1) ** j, 0, z), G, (.17, .09, .02), 10, 6)); o[-1].rotation_euler = (0, rad(-20 * (-1) ** j), 0)
        for ring, (n, R_, L_) in enumerate(((15, .17, .115), (13, .14, .09))):
            for j in range(n): a = (j + .5 * ring) * math.tau / n; q = T.sphere('p', 1, (math.sin(a) * R_, -.045 - .018 * ring, 1.42 + math.cos(a) * R_), Y, (.036, .014, L_), 8, 6); q.rotation_euler = (0, a, 0); o.append(q)
        o.append(T.sphere('c', .125, (0, -.045, 1.42), Br, (1, .42, 1), 16, 10)); _P[key] = join(o, key)
    return _P[key]
def barn(loc, rz=0, s=1.0):
    R = BT.tex_mat('BarnRed', '#d8392f', '#cc3129', '#a3241f', scale=1.0, bw=40.0, rh=.42, msize=.03, rough=.75); Wh, Rf = M('BarnW', '#fff8ea', .6), two('BarnRoof', '#5c6a8c', '#495676', 1.2, .6); w, d, h = 12.0, 17.0, 6.0; bm = bmesh.new(); pr = [(-w / 2, 0), (-w / 2, h), (-w * .34, h + 3.0), (0, h + 4.6), (w * .34, h + 3.0), (w / 2, h), (w / 2, 0)]
    a, b = [bm.verts.new((x, -d / 2, z)) for x, z in pr], [bm.verts.new((x, d / 2, z)) for x, z in pr]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])) for i in range(6)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = [T.mesh_obj('bw', bm, R)]
    for i in (1, 2, 3, 4):
        p, q = Vector((pr[i][0], 0, pr[i][1])), Vector((pr[i + 1][0], 0, pr[i + 1][1])); c = (p + q) / 2; L_ = (q - p).length + .5; an = -math.atan2(q.z - p.z, q.x - p.x); n = Vector((-(q.z - p.z), 0, q.x - p.x)).normalized(); o.append(T.box('rf', (L_, d + 1.4, .28), c + n * .14, Rf, rot=(0, an, 0))); o.append(T.box('rt', (L_, .22, .42), c + n * .14 + Vector((0, -d / 2 - .72, 0)), Wh, rot=(0, an, 0)))
    y = -d / 2 - .06
    def bar(x0, z0, x1, z1, t=.28): L_ = math.hypot(x1 - x0, z1 - z0); o.append(T.box('tr', (L_, .12, t), ((x0 + x1) / 2, y, (z0 + z1) / 2), Wh, rot=(0, -math.atan2(z1 - z0, x1 - x0), 0)))
    for x0, x1 in ((-2.6, 0), (0, 2.6)): bar(x0, .1, x1, .1); bar(x0, 4.2, x1, 4.2); bar(x0, 0, x0, 4.3); bar(x1, 0, x1, 4.3); bar(x0, .1, x1, 4.2); bar(x0, 4.2, x1, .1)
    bar(-1, 6.4, 1, 6.4); bar(-1, 8.2, 1, 8.2); bar(-1, 6.3, -1, 8.3); bar(1, 6.3, 1, 8.3); o.append(T.box('hl', (2, .1, 1.8), (0, y + .04, 7.3), M('BarnHole', '#5a2a22', .9))); bar(-6, 0, -6, 6); bar(6, 0, 6, 6)
    o += [T.box('win', (.1, 1.4, 1.4), (s_ * (w / 2 + .03), yy, 3.2), Wh) for s_ in (-1, 1) for yy in (-5, 0, 5)] + [T.box('wing', (.14, 1.1, 1.1), (s_ * (w / 2 + .04), yy, 3.2), M('BarnGl', '#8fd4f4', .15)) for s_ in (-1, 1) for yy in (-5, 0, 5)]
    return put(join(o, 'Barn'), loc, (0, 0, rad(rz)), s)
def windmill(loc, rz=0, s=1.0, F=60):
    Wh, Bd, Wo = two('MillW', '#fff6e4', '#f3e2c4', .6, .8), M('MillB', '#3f7fd8', .6), M('MillWood', '#a8683a', .7); e = B.empty('Mill', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3
    o = [T.cyl('t', 3.6, 2.4, 11, (0, 0, 5.5), Wh, seg=24), T.cyl('b', 3.75, 3.7, .8, (0, 0, .4), Bd, seg=24), T.cyl('r', 2.9, .3, 2.8, (0, 0, 12.4), Bd, seg=24), T.box('d', (1.5, .3, 2.6), (0, -3.45, 1.4), Wo), T.box('w', (1.1, .3, 1.2), (0, -3.05, 6.6), Bd), T.box('w', (.8, .34, .9), (0, -3.05, 6.6), M('BarnGl', '#8fd4f4', .15))]; put(join(o, 'MillT'), (0, 0, 0), parent=e)
    hub = B.empty('MillHub', (0, -3.3, 10.6), e); o = [T.cyl('h', .5, .4, .9, (0, .2, 0), Bd, seg=16, rot=(rad(90), 0, 0))]
    for k in range(4):
        a = k * math.pi / 2; c, s_ = math.cos(a), math.sin(a); f = lambda x, z: (x * c + z * s_, -.15, -x * s_ + z * c); o.append(T.box('a', (.22, .16, 8.2), f(0, 4.1), Wo, rot=(0, a, 0))); o.append(T.box('sl', (1.7, .06, 6.0), f(.9, 4.9), M('MillSail', '#fffaf0', .7), rot=(0, a, 0))); o += [T.box('sb', (1.8, .10, .10), f(.9, 2.2 + j * 1.05), Wo, rot=(0, a, 0)) for j in range(6)]
    put(join(o, 'MillS'), (0, 0, 0), parent=hub)
    for f in (-2, F + 6): fkey(hub, f, rotation_euler=(0, rad(f * 3.2), 0))
    H.setdefault('linear', []).append(hub); return e
def bale(loc, rz=0, s=1.0):
    if 'P_bale' not in _P: m = two('Hay', '#efc65a', '#d49a34', 5, .95); _P['P_bale'] = join([T.cyl('b', .75, .75, 1.3, (0, 0, .75), m, seg=28, rot=(0, rad(90), 0))] + [sweep('sp', [(sd * .66, math.cos(t) * (.70 - t * .034), .75 + math.sin(t) * (.70 - t * .034)) for t in [k * .35 for k in range(54)]], .022, M('Hay2', '#b87f2a', .95), 5) for sd in (-1, 1)], 'P_bale')
    return put(_P['P_bale'], loc, (0, 0, rad(rz)), s)
def field(F=60, near=(-15, 15, -7, 46), clear=lambda x, y: abs(x) < 1.45, sunf=True):
    H['F'] = F; _grid('Land', K._lines(-2600, 2600, -60, 60, 6.0, 1.10, 60.0), K._lines(-260, 4200, -60, 90, 6.0, 1.07, 60.0), fz, patch_mat()); r = random.Random(5); cols = _swayers('Wh', [_wheat(k) for k in range(5)], F); x0, x1, y0, y1 = near
    y = y0
    while y < 76:
        st_ = .62 if y < 16 else .62 + (y - 16) * .030; wd = max(x1, .42 * y + 9); x = -wd
        while x < wd:
            px, py = x + r.uniform(-.3, .3) * st_, y + r.uniform(-.3, .3) * st_; x += st_
            if not clear(px, py): inst(cols[r.randrange(5)], (px, py, 0), r.uniform(0, 6), r.uniform(.92, 1.14) * (1 if y < 30 else 1 + (y - 30) * .006))
        y += st_
    barn((-17, 62, 0), 24, 1.15); windmill((23, 92, fz(23, 92) - .2), -14, 1.25, F); [bale((x, y, 0), rz, 1.25) for x, y, rz in ((8.5, 40, 20), (11.5, 46, -30), (-7.0, 50, 70), (14, 33, 60))]
    for x, y, k, s_ in ((-30, 74, 0, 2.2), (-33, 66, 2, 1.8), (-6, 82, 2, 2.0), (34, 96, 0, 2.3), (12, 100, 2, 2.0), (30, 70, 0, 1.8), (-44, 90, 2, 2.4), (6, 96, 0, 1.7)): put(V.tree_mesh(k), (x, y, fz(x, y) - .2), (0, 0, x), s_)
    for k in range(240):
        y = 130 + 2100 * r.random() ** 1.7; x = r.uniform(-.55, .55) * (y + 180); z = fz(x, y)
        if k % 4 == 0: put(V.cottage(r.randrange(8), 1), (x, y, z - .3), (0, 0, r.uniform(-.7, .7)), 1 + y / 900)
        else: put(V.tree_mesh(r.choice((0, 2))), (x, y, z), (0, 0, r.uniform(0, 6)), r.uniform(1.4, 2.4) * (1 + y / 700))
    if sunf: [put(sunflower(), (x, y, 0), (rad(r.uniform(-4, 4)), 0, rad(r.uniform(-35, 35))), s_) for x, y, s_ in ((-1.75, -2.6, .92), (-2.15, -1.9, 1.05), (-2.6, -2.9, .85), (1.9, -1.5, .95), (2.4, -2.3, 1.05), (-1.8, 1.3, 1.0), (2.0, 2.6, 1.1), (2.6, 1.2, .95), (-2.3, 4.6, 1.1), (2.1, 6.5, 1.1), (-2.0, 9.5, 1.1), (1.9, 12, 1.1))]
    V.PAL = getattr(V, 'PAL', None); [put(_poppy(), (sx * r.uniform(1.4, 5), r.uniform(-4, 16), 0), (0, 0, k), r.uniform(.8, 1.15)) for k, sx in enumerate([-1, 1] * 24)]; [put(_stone(k), (r.choice((-1, 1)) * r.uniform(.9, 1.4), -4 + k * 1.3, .0), (0, 0, k), .10) for k in range(12)]
    for k, (x, y, z, s_) in enumerate(((-260, 900, 210, 70), (180, 1100, 300, 90), (-60, 1500, 420, 100), (420, 1000, 180, 70), (-520, 1300, 300, 110), (60, 760, 150, 38))): cloud((x, y, z), s_, k, white=True)
def _stone(k):
    k %= 3; key = f'P_stone{k}'
    if key not in _P: m = K.rock_mesh(k).copy(); m.materials.clear(); m.materials.append(M(f'Stone{k}', ('#c9b79c', '#b39f86', '#dccbb0')[k], .9)); _P[key] = m
    return _P[key]
def _poppy():
    if 'P_poppy' not in _P: R = M('Poppy', '#ff4a3c', .6); _P['P_poppy'] = join([T.cyl('s', .010, .010, .8, (0, 0, .4), M('SunfG', '#4f9f3f', .8), seg=5)] + [T.sphere('p', .075, (math.cos(a) * .055, math.sin(a) * .055, .83), R, (1, 1, .55), 9, 6) for a in (0, 1.57, 3.14, 4.71)] + [T.sphere('c', .032, (0, 0, .87), M('PopC', '#2a1a28', .6), seg=8, ring=6)], 'P_poppy')
    return _P['P_poppy']

# ==================================================================================== CLOUDS + LAKE
def cloud_mat(white=False):
    n = 'CloudW' if white else 'CloudPeach'
    if n in B._M: return B._M[n]
    g = mk(n); p = g.p; p.inputs['Roughness'].default_value = 1; p.inputs['Specular IOR Level'].default_value = 0; z = g.xyz(g.tc.outputs['Generated'])['Z']; nt = st(g.m.node_tree)['Night']; day = g.ramp(z, [(.05, '#b9cdee'), (.55, '#ffffff')] if white else [(.08, '#ff9f86'), (.42, '#ffcfae'), (.80, '#fff6e6')]); dus = g.ramp(z, [(.08, '#a868b0'), (.45, '#ff9e86'), (.85, '#ffdca0')]); c = g.mix(nt, day, dus); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .17 * T.gain(); T.add_haze(g.N, g.L, p); return g.m
def cloud(loc, s=40.0, k=0, white=False, tall=.75, n=8):
    """Puffy cumulus, s = half width."""
    r = random.Random(k * 17 + 3); e = B.empty(f'Cl{k}', loc); m = cloud_mat(white)
    for j in range(n):
        t = j / max(1, n - 1); w = 1 - t * .75; q = put(S.puff(r.randrange(5), m), (r.uniform(-1, 1) * s * .8 * w, r.uniform(-.4, .4) * s * w, s * (.05 + t * tall)), (0, 0, r.uniform(0, 6)), 1, e); q.scale = Vector((1.15, 1, .80)) * s * (.52 - .20 * t) * r.uniform(.85, 1.2)
    return e
def puffs(pts, white=False): return [put(S.puff(k, cloud_mat(white)), p, (0, 0, k * 1.7), (s * 1.2, s * 1.05, s * .8)) for k, (p, s) in enumerate(pts)]
LR = 430.0
def shore(a): return LR * (1 + .10 * math.sin(3 * a + 1) + .06 * math.sin(5 * a + 2.4))
def lake_mat():
    if 'LakeW' in B._M: return B._M['LakeW']
    g = mk('LakeW'); p = g.p; Q = g.g.outputs['Position']; q = g.xyz(Q); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .30; R = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y'])))
    c = g.mix(g.rng(g.noise(Q, .011, 3, .4), .35, .65), '#0fa3b4', '#35d6c8'); c = g.mix(g.rng(R, LR * .70, LR * 1.02), c, '#a4f2dc'); c = g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .40), c, '#c8fff0'); tm = g.val('LakeT', 0.0)
    cb = g.N.new('ShaderNodeCombineXYZ'); g.L.new(q['X'], cb.inputs[0]); g.L.new(q['Y'], cb.inputs[1]); g.L.new(tm, cb.inputs[2]); vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = .075; wv = g.N.new('ShaderNodeVectorMath'); nn = g.N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .05; g.L.new(cb.outputs[0], nn.inputs['Vector']); sc = g.N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 26.0; g.L.new(nn.outputs['Color'], sc.inputs[0]); g.L.new(cb.outputs[0], wv.inputs[0]); g.L.new(sc.outputs[0], wv.inputs[1]); g.L.new(wv.outputs[0], vo.inputs['Vector']); c = g.mix(g.rng(vo.outputs['Distance'], .52, .80, 0, .55), c, '#eafff4')      # light ripple net
    g.L.new(g.mix(st(g.m.node_tree)['Night'], c, g.mix(.42, c, '#ff9a6a')), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .12; h = g.math('ADD', g.noise(cb.outputs[0], .16, 3), g.math('MULTIPLY', g.noise(cb.outputs[0], .9, 3), .16)); b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = 1.6; b.inputs['Strength'].default_value = .40; g.L.new(h, b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def pad(loc, r=9.0, rz=0.0, flower=None):
    """Lily pad sized for a giant's lake; flower = colour or None."""
    if 'P_pad' not in _P:
        bm = bmesh.new(); n = 44; a = [rad(16 + 328 * k / n) for k in range(n + 1)]; c0 = bm.verts.new((0, 0, .02)); rs = [(.55, .015), (.94, .02), (1.0, .10), (1.015, .10)]; rg = [[bm.verts.new((math.cos(t) * q * (1 + .015 * math.sin(9 * t)), math.sin(t) * q, z)) for t in a] for q, z in rs]
        for k in range(n):
            bm.faces.new((c0, rg[0][k], rg[0][k + 1])); [setattr(bm.faces.new((rg[j][k], rg[j + 1][k], rg[j + 1][k + 1], rg[j][k + 1])), 'material_index', int(j >= 1)) for j in range(3)]
        g = mk('PadG'); q = g.xyz(g.tc.outputs['Object']); an = g.math('ARCTAN2', q['Y'], q['X']); v = g.math('ABSOLUTE', g.math('SINE', g.math('MULTIPLY', an, 6.5))); g.L.new(g.mix(g.rng(v, .10, .02, 0, .7), g.mix(g.rng(g.noise(g.tc.outputs['Object'], 3, 3), .35, .65), '#3f9e4a', '#74c94f'), '#c9ee7c'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .4; T.add_haze(g.N, g.L, g.p); o = T.mesh_obj('pad', bm, g.m, smooth=True); o.data.materials.append(M('PadR', '#a6d84f', .5)); _P['P_pad'] = o.data; o.data.use_fake_user = True; bpy.data.objects.remove(o)
        for c in ('#ff7ab8', '#fff4e0', '#ffb03a'):
            q = []
            for ring, (m_, R_, tl, ln) in enumerate(((10, .24, 62, .30), (8, .16, 38, .28), (6, .08, 16, .24))): q += [T.sphere('p', 1, (math.cos(t) * R_, math.sin(t) * R_, .12 + .05 * ring), M('Lily' + c, c, .55), (.085, .035, ln * .62), 12, 8, ) for t in [(k + .5 * ring) * math.tau / m_ for k in range(m_)]]; [setattr(o_, 'rotation_euler', Euler((rad(tl), 0, math.atan2(o_.location.y, o_.location.x) + math.pi / 2))) for o_ in q[-m_:]]
            q.append(T.sphere('c', .075, (0, 0, .20), M('LilyC', '#ffd23f', .5), seg=12, ring=8)); _P['P_lily' + c] = join(q, 'P_lily' + c)
    e = put(_P['P_pad'], loc, (0, 0, rz), r)
    if flower: put(_P['P_lily' + flower], Vector(loc) + Vector((math.cos(rz + 3) * r * .3, math.sin(rz + 3) * r * .3, .1 * r)), (0, 0, rz), r * .95)
    return e
def reeds(pts, F=60, s=1.0):
    """Giant bulrushes, about 26 m tall x s."""
    if 'reedC' not in H:
        ms = []
        for k in range(3):
            r = random.Random(k); G = M(f'Reed{k}', ['#4fa84a', '#7cc452', '#3a8f58'][k], .7); Br = M('ReedB', '#8a4a26', .9); o = []
            for j in range(9): a = r.uniform(0, 6.28); b_ = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.5, 3.5); t = b_ * r.uniform(1.4, 2.6) + Vector((0, 0, r.uniform(15, 26))); o.append(sweep('b', [b_, b_.lerp(t, .5) + Vector((0, 0, 2.5)), t], [.55, .42, .05], G, 5))
            for j in range(3): a = r.uniform(0, 6.28); b_ = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.5, 2.5); z = r.uniform(21, 28); o += [sweep('s', [b_, b_ * 1.3 + Vector((0, 0, z))], .22, G, 6), T.cyl('c', .85, .85, 4.6, b_ * 1.3 + Vector((0, 0, z - 1.6)), Br, seg=12), T.sphere('c', .85, b_ * 1.3 + Vector((0, 0, z + .7)), Br, seg=12, ring=8)]
            ms.append(join(o, f'reed{k}'))
        H['reedC'] = _swayers('Reed', ms, F, 2.2, 30)
    return [inst(H['reedC'][k % 3], p, k * 1.3, s * (.8 + .4 * ((k * .37) % 1))) for k, p in enumerate(pts)]
def lake(F=60, pads=True, towers=True, seed=4, keep=lambda x, y: True):
    """The lake on top of the clouds. keep(x, y) -> False leaves pads / reeds out there."""
    bm = bmesh.new(); n = 160; c0 = bm.verts.new((0, 0, 0)); prev = None
    for q in (.25, .5, .75, 1.04):
        ring = [bm.verts.new((math.cos(k * math.tau / n) * shore(k * math.tau / n) * q, math.sin(k * math.tau / n) * shore(k * math.tau / n) * q, 0)) for k in range(n)]; [bm.faces.new((prev[k], ring[k], ring[(k + 1) % n], prev[(k + 1) % n]) if prev else (c0, ring[k], ring[(k + 1) % n])) for k in range(n)]; prev = ring
    m = lake_mat(); T.mesh_obj('Lake', bm, m); [V.key_val(m, 'LakeT', f, f * .55) for f in (-200, F + 200)]; r = random.Random(seed); pf = []
    for k in range(150): a = (k + r.uniform(-.4, .4)) * math.tau / 150; q = shore(a); s_ = r.uniform(16, 34); pf.append(((math.cos(a) * (q + s_ * .5), math.sin(a) * (q + s_ * .5), -2), s_))
    for k in range(90): a = r.uniform(0, math.tau); q = shore(a) + r.uniform(50, 170); s_ = r.uniform(34, 70); pf.append(((math.cos(a) * q, math.sin(a) * q, r.uniform(0, 14)), s_))
    puffs(pf)
    if towers: [cloud((math.sin(a) * d, math.cos(a) * d, 0), s_, 40 + k, tall=1.5, n=12) for k, (a, d, s_) in enumerate([(math.tau * (k + r.uniform(-.3, .3)) / 18, r.uniform(680, 1100), r.uniform(110, 210)) for k in range(18)])]
    if pads:
        for k in range(120):
            a = r.uniform(0, math.tau); q = shore(a) * r.uniform(.45, .96) ** .6; x, y = math.cos(a) * q, math.sin(a) * q
            if keep(x, y): pad((x, y, .1), r.uniform(6, 15), r.uniform(0, 6), r.choice((None, None, '#ff7ab8', '#fff4e0', '#ffb03a')))
        reeds([(math.cos(a) * shore(a) * q, math.sin(a) * shore(a) * q, -1) for a, q in [(r.uniform(0, math.tau), r.uniform(.86, .98)) for _ in range(110)] if keep(math.cos(a) * shore(a) * q, math.sin(a) * shore(a) * q)], F)

# ==================================================================================== HOOK, BILL, BOATS
def _bend_bill(x, z, ph): return .10 * math.sin(x * 5.2 + ph) + .05 * math.sin(z * 7 - ph * 1.3 + x * 3)
def bill(w=1.0, name='Bill', mode='wave'):
    """A green 100 note, w metres wide, facing -Y (same print on the back), middle at the origin. Numbers only. Shape keys w1 w2 = flutter (W.flutter)."""
    G, D, L_, C = M('BillG', '#58c46a', .8), M('BillD', '#1f7f48', .8), M('BillL', '#c9f2b8', .8), M('BillC', '#e8ffd6', .8); o = []; h = .46
    def slab(x, z, a, b, m, y):
        bm = bmesh.new(); nx, nz = max(2, int(a * 26)), max(2, int(b * 26)); vs = [[bm.verts.new((x - a / 2 + a * i / nx, y, z - b / 2 + b * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]; [bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])) for j in range(nz) for i in range(nx)]; o.append(T.mesh_obj('s', bm, m, smooth=True))
    for sd in (-1, 1):
        y = lambda k: sd * (.003 + .003 * k); slab(0, 0, 1.0, h, G, y(0)); slab(0, 0, .93, h - .07, D, y(1)); slab(0, 0, .90, h - .10, L_, y(2)); k0 = len(o)
        for s_, m, k in ((.140, D, 3), (.120, C, 4)): bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=s_); q = T.mesh_obj('c', bm, m); q.rotation_euler = (rad(90), 0, 0); q.scale = (.86, 1, 1); q.location = (sd * .315, y(k), 0); o.append(q)
        for x, z, s_ in ((-sd * .135, .0, .335),): t = BT.text('t', '100', (x, y(4), z), (90, 0, 0 if sd < 0 else 180), s_, D, extrude=0); q = bpy.data.objects.new('tm', bpy.data.meshes.new_from_object(t)); q.data.materials.clear(); q.data.materials.append(D); T.link(q); q.location, q.rotation_euler = t.location, t.rotation_euler; bpy.data.objects.remove(t); o.append(q)
        o += [T.box('hd', (.095, .002, .10), (sd * .315, y(6), .033), D), T.box('bd', (.15, .002, .06), (sd * .315, y(6), -.055), D)]
    me = join(o, name); q = bpy.data.objects.new(name, me); T.link(q); q.scale = (w,) * 3; bs = q.shape_key_add(name='Basis'); keys = [q.shape_key_add(name=f'w{k}') for k in (1, 2)]; base = [v.co.copy() for v in me.vertices]
    for d, c in zip(bs.data, base): d.co = c + Vector((0, _bend_bill(c.x, c.z, 0) * .35, 0))
    for k, kk in enumerate(keys):
        kk.value = 0
        for d, c in zip(kk.data, base): d.co = c + Vector((0, _bend_bill(c.x, c.z, 2.1 + 2.1 * k), 0))
    return q
def flutter(b, F, per=7.0, amp=.8):
    for f in range(-2, F + 6): [setattr(k, 'value', amp * max(0, math.sin((f / per + i * .33) * math.tau))) or k.keyframe_insert('value', frame=f) for i, k in enumerate(b.data.shape_keys.key_blocks[1:])]
def hook(size=2.4, line_=400.0, bill_=True, name='Hook', lr=None, m=None):
    """See docstring. size = eye to the bottom of the bend."""
    k = size / .86; R = .175; m = m or steel(); root = B.empty(name); pts, rs = [(0, 0, -.05), (0, 0, -.30), (0, 0, -.56), (0, 0, -.645)], [.026, .028, .030, .031]
    for j in range(1, 17): a = math.pi * j / 16; pts.append((R - R * math.cos(a), 0, -.655 - R * math.sin(a))); rs.append(.031)
    pts += [(2 * R + .004, 0, -.60), (2 * R + .004, 0, -.53), (2 * R, 0, -.47), (2 * R - .006, 0, -.40)]; rs += [.030, .027, .016, .002]; q = sweep(name + 'b', [Vector(p) * k for p in pts], [r * k for r in rs], m, 28, root); q = sweep(name + 'barb', [Vector(p) * k for p in ((2 * R - .008, 0, -.505), (2 * R - .045, 0, -.545), (2 * R - .082, 0, -.590))], [.020 * k, .013 * k, .001 * k], m, 14, root)
    q = sweep(name + 'eye', [(math.sin(a) * .042 * k, 0, (-.022 + math.cos(a) * .042) * k) for a in [rad(j * 15) for j in range(25)]], .017 * k, m, 14, root)
    c = M('HookWrap', '#ff4f5e', .6); [sweep(f'{name}w{j}', [(0, 0, (-.095 - j * .026) * k), (0, 0, (-.115 - j * .026) * k)], .036 * k, c if j % 2 == 0 else M('HookWrap2', '#fff2d8', .6), 20, root) for j in range(3)]
    ln = line((0, 0, .01 * k), (0, 0, line_), lr or max(.012, .0065 * k), root, name + 'ln'); h = types.SimpleNamespace(root=root, line=ln, tip=Vector((2 * R, 0, -.40)) * k, bend=Vector((R, 0, -.83)) * k, k=k, bill=None)
    if bill_: h.bill = bill(.56 * k, name + 'Bill'); h.bill.parent = root; h.bill.location = Vector((2 * R + .155, -.062, -.60)) * k; h.bill.rotation_euler = (0, rad(9), rad(-6))
    return h
def boat(name='Boat', L=140.0, Wd=62.0, Hh=19.0, top='#ff7a4a', low='#2f8fae', stripe='#fff3d8', wood=('#c98a4c', '#a86c38'), benches=(-.24, .10, .32), n=28, new=False, oars=True):
    """Open rowboat, bow at -Y, keel z 0. root.seat = local middle of the main bench top, root.floor = inner floor z."""
    root = B.empty(name); bm = bmesh.new(); rows = []; fl = .20 * Hh
    for i in range(n + 1):
        t = i / n; w = (1 - (1 - min(1.0, t / .46)) ** 2.3) * (1 - .20 * sm(.66, 1.0, t)); w = max(w, .015) * Wd / 2; zt = Hh * (1 + .34 * (1 - t) ** 3 + .10 * sm(.7, 1, t)); kz = Hh * .55 * (1 - sm(0, .24, t)); y = -L / 2 + L * t; f0 = max(fl, kz + .10 * Hh)
        pr = [(0, kz), (.55 * w, kz + .07 * Hh), (.86 * w, lerp(kz, zt, .30)), (.95 * w, lerp(kz, zt, .58)), (.985 * w, lerp(kz, zt, .72)), (w, zt), (.93 * w, zt), (.86 * w, lerp(f0, zt, .45)), (.72 * w, f0), (0, f0)]; yy = lambda z: y - .10 * L * (z / Hh) * (1 - sm(0, .3, t)); rows.append([[bm.verts.new((s_ * a, yy(z), z)) for a, z in pr] for s_ in (1, -1)])
    mi = [0, 0, 0, 1, 2, 3, 4, 4, 4]
    for i in range(n):
        for s_ in (0, 1): [setattr(bm.faces.new((rows[i][s_][k], rows[i + 1][s_][k], rows[i + 1][s_][k + 1], rows[i][s_][k + 1])), 'material_index', mi[k]) for k in range(9)]
    for s_ in (0, 1): e = rows[n][s_]; bm.faces.new([e[k] for k in range(6)] + [rows[n][s_][6], e[7], e[8], e[9]]).material_index = 2
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008 * L); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name + 'h', bm, None, smooth=True); o.data.set_sharp_from_angle(angle=rad(24)); o.parent = root; q = L / 140; tx = lambda nm, a, b_, mo: BT.tex_mat(nm, a, b_, mo, scale=1 / q, bw=60, rh=3.4, msize=.10, rough=.35 if new else .7)
    for m in ((M(name + 'low', low, .3), M(name + 'str', stripe, .3), M(name + 'top', top, .22), M(name + 'rim', '#fff6e0', .3), two(name + 'wood', *wood, .10 / q, .5)) if new else (two(name + 'low', low, '#267a98', .06, .7), M(name + 'str', stripe, .7), two(name + 'top', top, '#e8663a', .05, .7), two(name + 'rim', '#d9a05c', '#b97c3e', .10, .7), two(name + 'wood', *wood, .10, .75))): o.data.materials.append(m)
    zb = Hh * .84
    for k, t in enumerate(benches): w = Wd * (.90 if t > -.2 else .70); b_ = B.rbox(f'{name}bn{k}', (w, L * .085, Hh * .09), (0, L * t, zb), two(name + 'bench', '#e0a860', '#c4874a', .12 / q, .7), root, .4 * q)
    if oars: [setattr(T.tube(f'{name}o{s_}', [(s_ * Wd * .30, L * .05, Hh * 1.10), (s_ * Wd * .95, -L * .18, Hh * .25)], .9 * q, M('OarW', '#f0cf96', .7), root), 'name', f'{name}oar{s_}') or setattr(B.rbox(f'{name}ob{s_}', (.8 * q, 7 * q, 20 * q), (s_ * Wd * 1.02, -L * .205, Hh * .10), M('OarB', '#ff5d6c', .5), root, .3 * q, (0, rad(-s_ * 58), rad(s_ * 20))), 'name', f'{name}blade{s_}') for s_ in (-1, 1)]
    return root
def seat(L=140.0, Hh=19.0, bench=.10): return Vector((0, L * bench, Hh * .84 + Hh * .045))
def jet(loc, h=9.0, parent=None, name='Jet', r=.55):
    """A thin fountain of water from a hole: goes up, bends over, droplets. Origin at the hole: key .scale 0.001 -> 1."""
    m = M('JetW', '#c8fbff', .08, emit=.25); e = B.empty(name, loc, parent); rnd = random.Random(int(h * 10)); w = h * .34; pt = lambda t: (w * t, 0, h * 4 * t * (1 - t) * (1 if t < .5 else 1) if t < 1 else 0)
    sweep(name + 's', [pt(t / 14) for t in range(12)], [r * (1 + .05 * t) * (1 if t < 10 else .6) for t in range(12)], m, 10, e)
    for k in range(16): t = rnd.uniform(.45, 1.1); p = pt(min(t, .99)); T.sphere(f'{name}d{k}', r * rnd.uniform(.35, .85), (p[0] + rnd.uniform(-1, 1) * r * 2.5, rnd.uniform(-1, 1) * r * 3, max(.2, p[2] + rnd.uniform(-1, 1) * r * 3)), m, (1, 1, 1.3), 10, 7).parent = e
    return e
def big_boat(name='OldBoat', leaks=True):
    """The giant's old boat: patches with nails, three leaks (returns root, [jets])."""
    e = boat(name); js = []
    for k, (y, z, w, c, rz) in enumerate(((-18, 10.5, 15, '#ffd23f', 6), (16, 9.5, 12, '#7ee0c0', -8), (42, 11, 11, '#ff8fb8', 5))):
        for s_ in (-1, 1):
            p = B.empty(f'{name}pt{k}{s_}', (s_ * 30.6 * (1.0 if y < 25 else .93), y * s_, z), e, (0, rad(-s_ * 9), rad(rz * s_))); B.rbox(f'{name}pb{k}{s_}', (.7, w, w * .62), (0, 0, 0), two(f'Patch{c}', c, S_shade(c), .3, .8), p, .2); [setattr(T.sphere('n', .5, (s_ * .45, a * w * .42, b * w * .24), M('Nail', '#8a93a8', .3, .7), (1, 1, 1), 10, 7), 'parent', p) for a in (-1, 1) for b in (-1, 1)]
    if leaks: js = [jet((x, y, 3.9), h, e, f'{name}jet{k}') for k, (x, y, h) in enumerate(((-13, -30, 17), (11, -18, 14), (-9, 30, 12)))]
    return e, js
def S_shade(c): return B.LK.mixc(c, '#a05a2a', .22)

# ==================================================================================== GIANT
SKIN = '#f0bd92'
def giant(h=60.0, name='Giant'):
    """Kind old fisherman: straw hat with fishing flies, white beard, red checked shirt, patched dungarees, five-part hands."""
    c = B.Blocky(name, h, shirt='#d8483c', sleeves=SKIN, pants='#3f6fb0', skin=SKIN, shoes='#6a4a34', hair='#f4f1ea', hair_style='short', hat=('beanie', '#e8c06a'), eyes='#3a7fc0', straps='#3f6fb0', belly=.35, outfit='shirt'); U = c.U; Wh = M('BeardW', '#f7f3ea', .95); St, S2 = BT.tex_mat('StrawHat', '#efc873', '#dba850', '#b9833a', scale=8 / U, bw=.8, rh=.3, msize=.04, offset=.5, rough=.9), M('HatBand', '#2f8fae', .7)
    [bpy.data.objects.remove(o) for o in list(c.head.children) if o.name.endswith('.cap')]; bm = bmesh.new(); n = 48; rg = [[bm.verts.new((math.cos(a) * r * U, math.sin(a) * r * U, (z + .07 * math.cos(2 * a) * (r / 1.55) ** 2) * U)) for a in [k * math.tau / n for k in range(n)]] for r, z in ((.60, 1.16), (1.1, 1.13), (1.5, 1.05), (1.55, 1.00), (1.5, 1.00), (1.1, 1.06), (.60, 1.09))]; [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rg, rg[1:]) for k in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); T.mesh_obj(name + 'brim', bm, St, smooth=True).parent = c.head
    q = T.cyl(name + 'crown', .76 * U, .62 * U, .62 * U, (0, 0, 1.40 * U), St, seg=40); q.parent = c.head; T.cyl(name + 'hband', .79 * U, .77 * U, .17 * U, (0, 0, 1.20 * U), S2, seg=40).parent = c.head
    for k, (a, col) in enumerate(((-52, '#ff4f8a'), (-20, '#ffd23f'), (24, '#7ee05a'), (56, '#ff8a3d'))):        # fishing flies
        f_ = B.empty(f'{name}fly{k}', (math.sin(rad(a)) * .80 * U, -math.cos(rad(a)) * .80 * U, 1.24 * U), c.head, (0, rad(20 * (-1) ** k), rad(a))); [setattr(T.sphere('ft', 1, (j * .05 * U, -.02 * U, .13 * U), M('Fly' + cc, cc, .7), (.032 * U, .018 * U, .13 * U), 12, 8), 'parent', f_) or setattr(f_.children[-1], 'rotation_euler', (0, rad(j * 24), 0)) for j, cc in ((-1, col), (0, '#ffffff'), (1, col))]; T.sphere('fb', .05 * U, (0, -.03 * U, 0), M('Nail', '#8a93a8', .3, .7), seg=12, ring=8).parent = f_
    ht = c.hat = B.empty(name + 'hat', (0, .06 * U, 1.12 * U), c.head, (rad(-17), 0, 0))                                                     # hat tilted back: his eyes stay free
    for o in [o for o in c.head.children if any(o.name.startswith(name + k) for k in ('brim', 'crown', 'hband', 'fly'))]: o.parent = ht; o.location.z -= 1.05 * U
    r = random.Random(3)
    for row, (z, w, s_, n_) in enumerate(((.24, 74, .17, 9), (.06, 66, .21, 8), (-.16, 48, .23, 6), (-.38, 28, .22, 4), (-.56, 8, .17, 2))):   # beard: rows of soft locks
        for j in range(n_): a = rad((-1 + 2 * j / (n_ - 1)) * w); R_ = .60 + .05 * row; q = put(S.puff(j, Wh), (math.sin(a) * R_ * U, (-math.cos(a) * R_ - .02 * row) * U, z * U), (0, 0, a), 1, c.head); q.scale = Vector((1, .72, 1.30)) * s_ * U * .92
    for s_ in (-1, 1): q = put(S.puff(1, Wh), (s_ * .15 * U, -.72 * U, .445 * U), (0, rad(s_ * 20), 0), 1, c.head); q.scale = Vector((.19, .10, .085)) * U; q = T.sphere(f'{name}ck{s_}', 1, (s_ * .42 * U, -.50 * U, .52 * U), M('OldCheek', '#f29a80', .8), (.12 * U, .05 * U, .08 * U), 16, 10); q.parent = c.head
    B.rbox(name + 'kp', (.62 * U, .06 * U, .5 * U), (-.05 * U, -.50 * U, -.72 * U), M('KneeP', '#ffb03a', .85), c.hip['L'], .04 * U); [setattr(T.sphere(f'{name}bt{s_}', .10 * U, (s_ * .50 * U, -.80 * U, 1.0 * U), M('GoldBt', '#ffcf4a', .3, .5), (1, .5, 1), 16, 10), 'parent', c.pelvis) for s_ in (-1, 1)]; [B.rbox(f'{name}cf{sd}', (1.02 * U, 1.02 * U, .22 * U), (0, 0, -.80 * U), M('CuffG', '#b8382e', .85), c.sh[sd], .06 * U) for sd in 'LR']
    Sk = B._M[f'skin{SKIN}']; Nl = M('GNail', '#ffdcc0', .4); c.fing, c.thumb, c.pinch = {}, {}, {}
    for sd, sx in (('L', 1), ('R', -1)):
        fs = []
        for j in range(4): x = (-.33 + .22 * j) * U; ln = (.38, .44, .42, .34)[j if sx < 0 else 3 - j]; a = B.empty(f'{name}f{sd}{j}', (x, .16 * U, -.98 * U), c.el[sd]); B.rbox(f'{name}fa{sd}{j}', (.205 * U, .24 * U, (ln + .10) * U), (0, 0, -ln * .5 * U), Sk, a, .09 * U, seg=5); b = B.empty(f'{name}g{sd}{j}', (0, 0, -ln * U), a); B.rbox(f'{name}fb{sd}{j}', (.195 * U, .225 * U, .38 * U), (0, 0, -.13 * U), Sk, b, .09 * U, seg=5); B.rbox(f'{name}fn{sd}{j}', (.13 * U, .03 * U, .15 * U), (0, .105 * U, -.21 * U), Nl, b, .03 * U); fs.append((a, b))
        c.fing[sd] = fs; t = B.empty(f'{name}t{sd}', (-sx * .22 * U, -.34 * U, -.86 * U), c.el[sd]); B.rbox(f'{name}ta{sd}', (.26 * U, .26 * U, .66 * U), (0, 0, -.28 * U), Sk, t, .11 * U, seg=5); B.rbox(f'{name}tn{sd}', (.16 * U, .03 * U, .18 * U), (0, -.125 * U, -.46 * U), Nl, t, .03 * U); c.thumb[sd] = t; c.pinch[sd] = B.empty(f'{name}pin{sd}', (-sx * .22 * U, -.17 * U, -1.42 * U), c.el[sd]); hand(c, None, sd, .25, 0)
    return c
def hand(c, f, sd='R', curl=.25, pinch=0.0):
    """Fingers: curl 0 flat .. 1 fist; pinch 1 = thumb and first finger tips meet at c.pinch[sd]."""
    for j, (a, b) in enumerate(c.fing[sd]):
        first = j == (2 if sd == 'R' else 1); k = curl * (1 - pinch) + pinch * (.30 if first else .55); a.rotation_euler = (rad(-72 * k - (6 if first else 0) * pinch), 0, 0); b.rotation_euler = (rad(-88 * k), 0, 0); [o.keyframe_insert('rotation_euler', frame=f) for o in (a, b) if f is not None]
    t = c.thumb[sd]; t.rotation_euler = (rad(-22 + 40 * pinch + 34 * curl * (1 - pinch)), 0, 0)
    if f is not None: t.keyframe_insert('rotation_euler', frame=f)
def rod(c, sd='R', L=92.0, tilt=96, rz=0):
    """Fishing rod in the fist, up and forward: .root .tip .line (line hangs 400 m from the tip; delete or key it)."""
    U = c.U; e = B.empty('Rod', (0, -.05 * U, -.92 * U), c.el[sd], (rad(tilt), 0, rad(rz))); pts = [(0, -.16 * L * (t ** 2.4), (-.14 + 1.06 * t) * L) for t in [k / 16 for k in range(17)]]; sweep('RodS', pts, [lerp(1.0, .16, k / 16) for k in range(17)], two('RodW', '#b5442e', '#8f3324', .4, .4), 14, e); G = M('GoldBt', '#ffcf4a', .3, .5)
    sweep('RodG', [(0, 0, -.15 * L), (0, 0, -.02 * L)], 1.5, two('Cork', '#e2b27a', '#c08a52', .8, .9), 16, e); [setattr(T.cyl(f'RodR{k}', 1.35 - .07 * k, 1.35 - .07 * k, .8, pts[k], G, seg=16), 'parent', e) for k in (3, 6, 9, 12)]; [setattr(T.cyl('Reel', r_, r_, w_, (0, -3.0, .06 * L), m_, seg=28, rot=(0, rad(90), 0)), 'parent', e) for r_, w_, m_ in ((3.0, .6, G), (2.0, 3.2, M('FishLine', '#ffffff', .35, emit=.35, haze=False)), (.5, 5.2, G))]
    tip = B.empty('RodTip', pts[-1], e); return types.SimpleNamespace(root=e, tip=tip)
def fisher(loc=(0, 0, -5.0), rz=0, rod_=True, leaks=True):
    """Boat + sitting giant (faces the bow, -Y) + rod in the right hand."""
    e = B.empty('Fisher', loc, None, (0, 0, rad(rz))); b, js = big_boat(leaks=leaks); b.parent = e; g = giant(); g.sit_at(seat(), 0, 'sit', None, 'smile', ra=(48, 10), re=42, la=(24, 14), le=40, lk=78, rk=78); g.root.parent = e; r = None; hand(g, None, 'L', .35)
    if rod_: hand(g, None, 'R', .95); r = rod(g)
    return types.SimpleNamespace(root=e, boat=b, jets=js, g=g, rod=r)

# ==================================================================================== BUCKET
BR, BH = 19.0, 45.0
def stave_mat():
    g = mk('Staves'); q = g.xyz(g.g.outputs['Position']); a = g.math('MULTIPLY', g.math('ARCTAN2', q['Y'], q['X']), 40 / math.tau); fr = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', a), .5)); w = g.N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '1D'; g.L.new(g.math('FLOOR', a), w.inputs['W']); cb = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('MULTIPLY', a, 3.0), cb.inputs[0]); g.L.new(g.math('MULTIPLY', q['Z'], .14), cb.inputs[1]); g.L.new(g.math('FLOOR', a), cb.inputs[2]); gr = g.noise(cb.outputs[0], 1.6, 5, .6)
    c = g.mix(g.rng(gr, .32, .68), '#c9803e', '#efb468'); c = g.mix(g.math('MULTIPLY', w.outputs['Value'], .45), c, '#d8683e'); wet = g.rng(g.math('ADD', q['Z'], g.math('MULTIPLY', g.noise(g.g.outputs['Position'], .35, 4), 3.0)), 5.4, 3.6); c = g.mix(g.math('MULTIPLY', wet, .62), c, '#6a3424'); gap = g.rng(fr, .468, .492); c = g.mix(gap, c, '#5a2c1c'); g.L.new(c, g.p.inputs['Base Color']); g.L.new(g.rng(wet, 0, 1, .7, .28), g.p.inputs['Roughness'])
    b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .16; b.inputs['Strength'].default_value = .8; g.L.new(g.math('SUBTRACT', g.math('MULTIPLY', gr, .5), gap), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def bucket_water():
    g = mk('BucketW'); Q = g.g.outputs['Position']; tm = g.val('BT', 0.0); mp = g.N.new('ShaderNodeVectorMath'); cb = g.N.new('ShaderNodeCombineXYZ'); g.L.new(tm, cb.inputs[2]); g.L.new(Q, mp.inputs[0]); g.L.new(cb.outputs[0], mp.inputs[1]); vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = .8; g.L.new(mp.outputs[0], vo.inputs['Vector']); c = g.mix(g.rng(g.noise(Q, .16, 3), .35, .65), '#1fb0b8', '#4fdccb'); c = g.mix(g.rng(vo.outputs['Distance'], .48, .78, 0, .6), c, '#ddfff2'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .10; b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .10; b.inputs['Strength'].default_value = .4; g.L.new(g.noise(mp.outputs[0], 1.3, 3), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); [V.key_val(g.m, 'BT', f, f * .03) for f in (-200, 300)]; return g.m
def bucket(F=60, fill=True):
    Wd = stave_mat(); G = M('Hoop', '#e8b04a', .32, .75); r_ = lambda z: BR + 2.5 * z / BH
    def ring(name, prof, m, n=96):
        bm = bmesh.new(); rg = [[bm.verts.new((math.cos(k * math.tau / n) * r, math.sin(k * math.tau / n) * r, z)) for k in range(n)] for r, z in prof]; [bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n])) for a, b in zip(rg, rg[1:]) for k in range(n)]; o = T.mesh_obj(name, bm, m, smooth=True); o.data.set_sharp_from_angle(angle=rad(40)); return o
    ring('BWall', [(r_(0), 0), (r_(BH), BH), (r_(BH) + 1.5, BH), (r_(0) + 1.5, 0)], Wd); [ring(f'BHoop{k}', [(r_(z), z), (r_(z) - .28, z + .1), (r_(z + 2.2) - .28, z + 2.1), (r_(z + 2.2), z + 2.2)], G) for k, z in enumerate((12.5, 38.5))]
    [T.sphere(f'BRiv{k}', .30, (math.cos(a) * (r_(z) - .30), math.sin(a) * (r_(z) - .30), z + 1.1), G, seg=12, ring=8) for z in (12.5, 38.5) for k, a in enumerate([j * math.tau / 20 for j in range(20)])]; T.cyl('BWater', r_(.1), r_(.1), .10, (0, 0, .05), bucket_water(), seg=96, smooth=False)
    sweep('BHandle', [(math.cos(a) * 23.5, 4 + 9 * math.sin(a), BH - 1 + math.sin(a) * 26) for a in [math.pi * k / 24 for k in range(25)]], .8, M('RopeW', '#fff2d8', .9), 14); BT.area('BucketL', (0, 0, 40), 9000 if fill else .001, 26, (1.0, .92, .80)); light('BucketW', (-7, -9, 9), 2600 if fill else .001, '#ffd2a0', 3.0)
def couch(tag=True, name='Couch', c='#ff6f91'):
    """Pink half-price couch 2.3 m wide, faces -Y, seat top z .48. Price tag shows numbers only."""
    e = B.empty(name); m, m2, Wo = two(name + 'm', c, '#f0557c', 2, .9), M(name + 'c', '#ff8fa8', .9), M('CouchLeg', '#8a5530', .5); parts = (((2.3, .95, .30), (0, 0, .25), m), ((2.3, .28, .75), (0, .42, .62), m), ((.30, .95, .42), (-1.05, 0, .52), m), ((.30, .95, .42), (1.05, 0, .52), m), ((.88, .70, .17), (-.45, -.08, .42), m2), ((.88, .70, .17), (.45, -.08, .42), m2), ((.86, .18, .48), (-.45, .24, .72), m2), ((.86, .18, .48), (.45, .24, .72), m2)); [B.rbox(f'{name}{k}', s_, l, mm, e, .08) for k, (s_, l, mm) in enumerate(parts)]; [B.rbox(f'{name}l{x}{y}', (.09, .09, .14), (x, y, .06), Wo, e, .02) for x in (-1, 1) for y in (-.36, .36)]
    if tag: t = B.empty(name + 'tag', (1.13, -.50, .66), e, (0, rad(10), 0)); B.rbox(name + 'tg', (.34, .02, .24), (0, 0, -.22), M('TagY', '#ffe14a', .6), t, .02); BT.text(name + 'tt', '50%', (0, -.013, -.22), (90, 0, 0), .13, M('TagR', '#e8303c', .6), t); T.tube(name + 'ts', [(0, 0, -.11), (0, .01, .06)], .007, M('TagS', '#ffffff', .8), t)
    return e
def tent(loc, c='#ffb52e', rz=0, s=1.0):
    e = B.empty('Tent', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; m, d = M('Tent' + c, c, .85), M('TentD', '#5a3a4a', .9); bm = bmesh.new(); v = [bm.verts.new(p) for p in ((-1.1, -1.2, 0), (0, -1.2, 1.6), (1.1, -1.2, 0), (-1.1, 1.2, 0), (0, 1.2, 1.6), (1.1, 1.2, 0))]; [bm.faces.new([v[k] for k in q]) for q in ((0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 5))]; bm.faces.new([bm.verts.new(p) for p in ((-1.02, -1.0, 0), (0, -1.0, 1.52), (1.02, -1.0, 0))]).material_index = 1; o = T.mesh_obj('tent', bm, m); o.data.materials.append(d); o.parent = e; o.modifiers.new('s', 'SOLIDIFY').thickness = .04; return e
def bobber(loc, s=3.0, rot=(12, 8, 0)):
    e = B.empty('Bobber', loc, None, [rad(a) for a in rot]); e.scale = (s,) * 3
    for sg, m in ((1, M('BobR', '#ff3f4a', .15)), (-1, M('BobW', '#fffaf0', .15))): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * sg < -.01], context='VERTS'); T.mesh_obj(f'bob{sg}', bm, m, smooth=True).parent = e
    T.cyl('bobs', .10, .10, .7, (0, 0, 1.2), M('BobW', '#fffaf0', .15), seg=16).parent = e; T.cyl('bobb', 1.012, 1.012, .10, (0, 0, 0), M('BobB', '#2a2a48', .3), seg=48).parent = e; return e
def camp(seed=2):
    """What people live with down there: tents, laundry line, lanterns, giant bobber, crates. The middle (|x| < 6, y < 6) stays free."""
    [tent((x, y, 0), c, rz, 1.35) for x, y, c, rz in ((-12.5, 7, '#ffb52e', 40), (12.5, 8.5, '#8a5cf0', -40), (-7.5, 14.5, '#ff6f91', 18), (6.5, 15.2, '#3f8fe8', -14))]; bobber((11.5, -1.5, 1.2), 3.0); bobber((-14.5, -2, .7), 1.8, (-20, 14, 0)); a, b = Vector((-13.5, 11.5, 5.0)), Vector((12.5, 12.5, 5.2)); sweep('Laundry', [a.lerp(b, t) - Vector((0, 0, 1.2 * 4 * t * (1 - t))) for t in [k / 14 for k in range(15)]], .03, M('RopeW', '#fff2d8', .9), 6)
    for k, c in enumerate(('#ff5a6a', '#ffd23f', '#ffffff', '#5fd0ff', '#ff8a3d', '#8fe08a', '#ff8fc8', '#ffffff')): t = (k + 1.0) / 9; p = a.lerp(b, t) - Vector((0, 0, 1.2 * 4 * t * (1 - t))); B.rbox(f'Cl{k}', (1.1, .05, 1.0 + .3 * (k % 2)), p - Vector((0, 0, .6)), M('Cloth' + c, c, .9), None, .02, (rad(6 * (-1) ** k), 0, 0))
    r = random.Random(seed); [B.rbox(f'Crate{k}', (.9, .9, .9), (x, y, .45 + z), two('CrateW', '#d99a56', '#b97a3c', 3, .8), None, .05, (0, 0, r.uniform(0, 1))) for k, (x, y, z) in enumerate(((9, 11, 0), (9.6, 12, 0), (9.2, 11.4, .9), (-10, 11, 0), (-15.5, 4, 0)))]

# ==================================================================================== LAND FAR BELOW
def farland(F=60, clouds=True, seed=8):
    H['F'] = F; h = lambda x, y: 14 * n2(x, y, 420.0, 3.0) + 260 * sm(3200, 7000, math.hypot(x, y)) * (.6 + n2(x, y, 900.0, 1.0)); v = K._lines(-7500, 7500, -900, 900, 60.0, 1.09, 240.0); _grid('Far', v, v, h, patch_mat('PatchFar', 260.0, False, True)); r = random.Random(seed)
    for k in range(620):
        a, d = r.uniform(0, math.tau), 2600 * r.random() ** .6; x, y = math.cos(a) * d, math.sin(a) * d
        if n2(x, y, 260.0, 9.0) < .10: put(V.tree_mesh(r.choice((0, 2))), (x, y, h(x, y)), (0, 0, r.uniform(0, 6)), r.uniform(3, 5))
    vil = [(150, 210), (-250, 330), (70, -190), (-190, -120)] + [(math.cos(a) * d, math.sin(a) * d) for a, d in [(r.uniform(0, math.tau), r.uniform(450, 2500)) for _ in range(24)]]
    for vx, vy in vil:                                                                                   # villages: rings of houses round a green, trees between
        for ring_, (n_, R_) in enumerate(((6, 26), (11, 52))):
            for j in range(n_): a = j * math.tau / n_ + ring_ * .3 + r.uniform(-.1, .1); x, y = vx + math.cos(a) * R_, vy + math.sin(a) * R_; put(V.cottage(r.choice((0, 3, 7, 1, 3, 0)), 1), (x, y, h(x, y) - .3), (0, 0, a - math.pi / 2 + (0 if ring_ else math.pi)), 1.7); a += .5 * math.tau / n_; x, y = vx + math.cos(a) * R_ * 1.12, vy + math.sin(a) * R_ * 1.12; put(V.tree_mesh(0 if j % 2 else 2), (x, y, h(x, y)), (0, 0, j), r.uniform(1.8, 2.8))
    if clouds: [cloud((math.cos(a) * d, math.sin(a) * d, r.uniform(170, 330)), r.uniform(45, 110), 80 + k, white=False) for k, (a, d) in enumerate([(r.uniform(0, math.tau), r.uniform(260, 2600)) for _ in range(44)])]

# ==================================================================================== CAST
def me(name='me', party=False):
    """NARRATOR: 1.64 m, purple hoodie with a pink pocket, cream trousers, orange shoes, brown quiff, LIME BELT BAG with a gold coin zip (nobody else has one)."""
    c = B.Blocky(name, 1.64, shirt='#7a4cf0', sleeves='#7a4cf0', accent='#ff6ab0', pants='#f4ead6', skin='#f0c49a', shoes='#ff6a3c', hair='#6b3f24', hair_style='quiff', eyes='#2f8a5a', outfit='hoodie'); U = c.U; L_ = M('BagL', '#c4f03a', .6)
    B.rbox(name + 'belt', (2.14 * U, 1.16 * U, .15 * U), (0, 0, .13 * U), M('BagB', '#2f3a5a', .7), c.pelvis, .04 * U); B.rbox(name + 'bag', (1.10 * U, .36 * U, .50 * U), (.18 * U, -.68 * U, .10 * U), L_, c.pelvis, .15 * U, seg=5); B.rbox(name + 'zip', (.80 * U, .02 * U, .05 * U), (.18 * U, -.865 * U, .20 * U), M('BagB', '#2f3a5a', .7), c.pelvis, .01 * U); T.cyl(name + 'coin', .10 * U, .10 * U, .04 * U, (-.18 * U, -.875 * U, .10 * U), M('CoinG', '#ffcf3a', .25, .7), seg=20, rot=(rad(90), 0, 0)).parent = c.pelvis
    c.snag = B.empty(name + '.snag', (0, .62 * U, 1.95 * U), c.pelvis); q = T.cyl(name + 'snagc', .42 * U, .05 * U, .95 * U, (0, .04 * U, .42 * U), B._M[f'{name}_shirt'], seg=20); q.parent = c.snag; c.hood = B.empty(name + '.hood', (0, .06 * U, .88 * U), c.snag); c.snag.scale = (.001,) * 3
    if party: h_ = B.empty(name + '.party', (.10 * U, 0, c.hh + .20 * U), c.head, (0, rad(10), 0)); T.cyl(name + 'ph', .46 * U, .02 * U, .95 * U, (0, 0, .47 * U), M('PartyH', '#ff5a8a', .5), seg=28).parent = h_; [setattr(T.cyl(f'{name}ps{k}', (.42 - .44 * z) * U, (.36 - .44 * z) * U, .10 * U, (0, 0, (z + .06) * U), M('PartyS', '#ffe14a', .5), seg=28), 'parent', h_) for k, z in enumerate((.12, .38, .62))]; T.sphere(name + 'pp', .12 * U, (0, 0, .97 * U), M('PartyP', '#5fe0ff', .8), seg=16, ring=10).parent = h_
    return c
def snag(c, f, v): fkey(c.snag, f, scale=(max(.001, v),) * 3)
def mailman(name='mail'):
    c = B.Blocky(name, 1.80, shirt='#2f6fd8', accent='#ffd23f', pants='#27406f', skin='#8d5a3a', shoes='#3a2a24', hair='#2a1d18', hair_style='short', hat=('cap', '#2f6fd8'), eyes='#4a2a18', outfit='polo'); U = c.U; Lt = two('MailBag', '#b5713a', '#935628', 5, .7)
    for o in c.head.children:
        if o.name.endswith('.brim'): o.location.z += .10 * U
    T.tube(name + 'ms', [(-.24 * U, -c.hr - .03 * U, .38 * U), (0, -c.hr - .07 * U, .44 * U), (.24 * U, -c.hr - .03 * U, .38 * U)], .065 * U, B._M.get('hair#2a1d18') or M('Must', '#2a1d18', .7), c.head); B.rbox(name + 'bag', (.42 * U, 1.0 * U, .85 * U), (2.18 * U * .56, .10 * U, .05 * U), Lt, c.pelvis, .08 * U); q = B.rbox(name + 'str', (.20 * U, 1.10 * U, 2.75 * U), (.05 * U, 0, 1.02 * U), Lt, c.pelvis, .04 * U, (0, rad(-38), 0)); q.scale = (1, 1, .98); return c
def lady(name='lady'): return B.Blocky(name, 1.66, shirt='#1fa89a', sleeves='#1fa89a', accent='#fff0c8', pants='#f2a03a', skin='#f5d3b0', shoes='#d8304a', hair='#c8c4d0', hair_style='bun', eyes='#5a3a80', outfit='jacket')
