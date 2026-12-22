"""Kit for shots 02-04 of Basement City.   import kit_q1 as Q
carry()  a prop that hangs from a fist with a real pendulum swing (baked every half frame, so it is exact at 24 fps)
cam_path()  one smooth Catmull-Rom camera move through a few points | key_light / key_glow  switch lamps and their glass together
bake_char()  a posed Blocky as one cheap mesh (optional second pose = shape key 'B', loop_shape animates it)
KITCHEN  table_mesh, chair_mesh, oven_mesh ... | OLD  room modules of the 18-floor cutaway"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W, toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
rad = math.radians; V, K, M, two, join, put, H = W.V, W.K, W.M, W.two, W.join, W.put, W.H; _P = {}

# ==================================================================================== CAMERA
def catmull(P):
    """P = [(frame, loc, target, lens)] -> path(f): one smooth move, no stops."""
    def path(f):
        i = max(0, min(len(P) - 2, next((k for k in range(len(P) - 1) if P[k][0] <= f <= P[k + 1][0]), 0 if f < P[0][0] else len(P) - 2))); f0, f1 = P[i][0], P[i + 1][0]; t = (f - f0) / (f1 - f0); q = [P[max(0, min(len(P) - 1, i + k))] for k in (-1, 0, 1, 2)]; ts = [p[0] for p in q]
        def g(j):
            v = [Vector(p[j]) if j < 3 else Vector((p[3], 0, 0)) for p in q]; m0 = (v[2] - v[0]) / max(1, ts[2] - ts[0]) * (f1 - f0); m1 = (v[3] - v[1]) / max(1, ts[3] - ts[1]) * (f1 - f0)
            return v[1] * (2 * t ** 3 - 3 * t * t + 1) + m0 * (t ** 3 - 2 * t * t + t) + v[2] * (3 * t * t - 2 * t ** 3) + m1 * (t ** 3 - t * t)
        return g(1), g(2), g(3)[0]
    return path
def cam_path(P, F):
    path = catmull(P); l, t, le = path(1); cam = T.camera(l, t, le)
    for f in range(1, F + 3): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    return cam

# ==================================================================================== KEYS
def key_light(o, keys):
    """keys = [(frame, factor of the start energy)]"""
    v = o.data.energy
    for f, k in keys: o.data.energy = v * k; o.data.keyframe_insert('energy', frame=f)
def key_glow(name, keys):
    n = next(x for x in B._M[name].node_tree.nodes if x.type in ('EMISSION', 'BSDF_PRINCIPLED')); s = n.inputs['Strength' if n.type == 'EMISSION' else 'Emission Strength']; v = s.default_value
    for f, k in keys: s.default_value = v * k; s.keyframe_insert('default_value', frame=f)
def frame(f): s = bpy.context.scene; s.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update()

def carry(e, c, side, f0, f1, rest=None, off=(0, 0, -.06), swing=1.0, L=.42, damp=.90, blend=2.0, yaw=None):
    """e hangs from c's fist from f0 to f1 (straight down + pendulum). Before f0 it stays at `rest` (loc) and glides onto the fist over `blend` frames."""
    e.parent = None; off = Vector(off); fs = [f0 + k * .5 for k in range(int((f1 - f0) * 2) + 1)]; P = []; Y = []
    for f in fs: frame(f); P.append(c.hand_world(side) + off); Y.append(c.root.matrix_world.to_euler().z)
    if rest is not None: rest = Vector(rest); A.key_obj(e, 1, rest, (0, 0, 0)); A.key_obj(e, f0 - .5, rest, (0, 0, 0)); d0 = rest - P[0]; P = [p + d0 * max(0, 1 - (f - f0) / blend) for f, p in zip(fs, P)]
    ax = ay = vx = vy = 0.0; dt = 1 / 24
    for i, f in enumerate(fs):
        a = (P[min(i + 1, len(P) - 1)] - 2 * P[i] + P[max(i - 1, 0)]) / dt ** 2 if 0 < i < len(P) - 1 else Vector(); a = a * swing; a = a if a.length < 14 else a.normalized() * 14
        vx += (-9.8 * ax - a.x) / L * dt; vy += (-9.8 * ay - a.y) / L * dt; vx *= damp; vy *= damp; ax += vx * dt; ay += vy * dt; ax = max(-.55, min(.55, ax)); ay = max(-.55, min(.55, ay))
        z = Y[i] if yaw is None else yaw; R = Euler((ay, -ax, 0)).to_matrix() @ Euler((0, 0, z)).to_matrix(); e.location = P[i]; e.rotation_euler = R.to_euler('XYZ', e.rotation_euler); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)

def ground_at(o, f, z): o.location.z = z; o.keyframe_insert('location', frame=f)
def burst_done(w, **kw):
    """The hole as shot 1 left it: bricks already on the floor (W.burst with a past f0 keys the rest pose at frame 1: drop those keys)."""
    W.burst(w, -40, 60, 1.0, **kw); bpy.data.objects.remove(w['plug'])
    for o, _ in w['loose']:
        fr = max((k.co.x, k.co.y) for k in B._fcurves(o.animation_data.action)[0].keyframe_points if k.co.x < 1)[0]; v = {}
        for fc in B._fcurves(o.animation_data.action): v[(fc.data_path, fc.array_index)] = fc.evaluate(fr)
        o.animation_data_clear()
        for (p, i), x in v.items(): getattr(o, p)[i] = x
def settle(w, G=.055, seed=2, avoid=()):
    """Fallen bricks lie flat on the floor (or squarely on one other brick), never tilted in the air. avoid = [(x, y, r)] kept free."""
    r = random.Random(seed); done = []
    def push(x, y):
        for ax, ay, ar in avoid:
            d = math.hypot(x - ax, y - ay)
            if d < ar: x += (x - ax) / max(d, .01) * (ar - d); y += (y - ay) / max(d, .01) * (ar - d)
        return x, y
    for o, _ in sorted(w['loose'], key=lambda q: -q[0].scale.x):
        s = o.scale.x
        if o.location.z < -.5: continue
        x, y = push(o.location.x, max(.42, o.location.y)); z = G + .1075 * s; a = r.uniform(0, 3.14)
        if s > .5:
            for _ in range(60):
                near = [q for q in done if math.hypot(x - q[0], y - q[1]) < .52]
                if not near: break
                if len(near) == 1 and not near[0][3] and r.random() < .35: q = near[0]; x, y, z, a = q[0] + r.uniform(-.06, .06), q[1] + r.uniform(-.05, .05), z + .215, q[2] + r.uniform(-.5, .5); done.remove(q); done.append((*q[:3], True)); break
                x, y = push(x + r.uniform(-.35, .35), max(.42, y + r.uniform(-.2, .35)))
            done.append((x, y, a, z > .3))
        o.location = (x, y, z); o.rotation_euler = (0, 0, a)

def chunk(s, seed=0, m=None, loc=(0, 0, 0), sq=(1, 1, 1), sub=3):
    """Angular broken rock (flat facets), about s metres in radius."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); r = random.Random(seed); pl = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.58, .86)) for _ in range(13)]
    for v in bm.verts:
        for n, d in pl:
            q = v.co.dot(n) - d
            if q > 0: v.co -= n * q
        v.co *= 1 + .05 * noise.noise(v.co * 5 + Vector((seed, 0, 0)))
    o = T.mesh_obj('ck', bm, m or W.stone()); o.location = loc; o.scale = tuple(s * x for x in sq); return o
def leaf(m, L=.13, w=.05):
    bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, 0, 0), (w, -.012, -L * .4), (0, -.03, -L), (-w, -.012, -L * .4), (0, .012, -L * .45))]; [bm.faces.new((v[a], v[b], v[4])) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]; return T.mesh_obj('lf', bm, m)
def vines(spots, seed=1, name='Vines'):
    """Hanging ivy: spots = [(x, y, z top, length, rot_z)]."""
    r = random.Random(seed); o = []; ms = [M(f'Ivy{k}', c, .6) for k, c in enumerate(('#2f8f5a', '#58c06a', '#1f7f7a'))]
    for k, (x, y, z, L, rz) in enumerate(spots):
        ph = r.uniform(0, 6); P = lambda t: Vector((x + math.sin(t * 5 + ph) * .05 * t, y - .02, z - L * t)); o.append(T.tube('vs', [P(j / 7) for j in range(8)], .010, ms[2])); n = int(L / .055)
        for j in range(n): s = -1 if j % 2 else 1; l = leaf(ms[r.randrange(3)], .15 * r.uniform(.7, 1.15) * (1 - .4 * j / n), .055); l.location = P((j + .5) / n); l.rotation_euler = (r.uniform(-.5, .1), s * r.uniform(.5, 1.1), rz + r.uniform(-.5, .5)); o.append(l)
    return put(join(o, name), (0, 0, 0))

def cliff_above():
    """Rock face round and above the brick patch, seen from the city side: small lit windows, ivy. (He never sees them.)"""
    S = W.stone(); o = []
    for x, w_, z, h, k in ((-.4, 9.4, 3.05, 8, 3), (8.2, 9, -.2, 11.5, 5), (-9.0, 9, -.2, 11.5, 8)): q = W.slab(w_, h, S, k, .7, 22, 18, .25); q.location = (x, 0, z); q.rotation_euler = (0, 0, math.pi); o.append(q)
    r = random.Random(6)
    for k in range(17): x = -4.8 + k * .56 + r.uniform(-.08, .08); o.append(chunk(r.uniform(.30, .42), k, S, (x, .20 + r.uniform(0, .10), 3.18 + r.uniform(-.04, .06)), (1.15, .75, .52)))
    for k in range(12): sx = 3.9 if k % 2 else -4.7; o.append(chunk(r.uniform(.34, .5), k + 40, S, (sx + r.uniform(-.08, .08), .2, .15 + (k // 2) * .55), (.8, .7, 1)))
    Vs = [Vector((q.location.x - v.co.x, -v.co.y, q.location.z + v.co.z)) for q in o[:3] for v in q.data.vertices]; put(join(o, 'CliffA'), (0, 0, 0)); G = W.tint_glow(); out = []
    for k, (x, z, q, c, f) in enumerate(((-2.25, 3.92, .20, '#ffc04a', 1), (-1.05, 3.80, .17, '#ff9a3c', 1), (.35, 3.95, .21, '#ffd25a', 1), (1.55, 3.80, .17, '#ff6fa8', .9), (2.6, 3.95, .2, '#3fe0c8', .9), (-3.4, 3.8, .2, '#ffc04a', 1), (-.4, 4.7, .24, '#5fb8ff', .8), (4.8, 2.4, .24, '#ffc04a', 1), (-5.5, 2.4, .24, '#8fe86a', .8))):
        p = put(join([T.cyl('r', q * 1.32, q * 1.32, .5, (0, 0, 0), W.wood(), seg=26, rot=(rad(90), 0, 0)), T.cyl('g', q, q, .54, (0, 0, 0), G, seg=26, rot=(rad(90), 0, 0)), T.box('m', (.03, .57, q * 2), (0, 0, 0), W.wood()), T.box('m', (q * 2, .57, .03), (0, 0, 0), W.wood())], f'cw{k}'), (x, max(v.y for v in Vs if math.hypot(v.x - x, v.z - z) < .5) - .19, z)); p.color = (*[v * f for v in B.lin(c)], 1); out.append(p)
    vines([(-4.4 + k * .37 + r.uniform(-.12, .12), .56, 3.22 + r.uniform(-.1, .15), r.uniform(.25, 1.0) if not -.9 < -4.4 + k * .37 < 1.7 else r.uniform(.2, .42), math.pi) for k in range(22)], 4); return out

# ==================================================================================== KITCHEN HALL (shot 04)
Cu = lambda: M('Copper', '#e8783c', .24, .75)
Cl = lambda c: M(f'Clay{c}', c, .55)
def loft(prof, m, seg=24, name='lf'):
    """Turned shape from a profile [(r, z)] (pots, bowls, jars)."""
    bm = bmesh.new(); R = [[bm.verts.new((math.cos(k * math.tau / seg) * r, math.sin(k * math.tau / seg) * r, z)) for k in range(seg)] for r, z in prof]
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj(name, bm, m, smooth=True)
def at(o, loc, rot=(0, 0, 0), s=1.0): o.location = loc; o.rotation_euler = tuple(rad(a) for a in rot); o.scale = (s,) * 3 if isinstance(s, (int, float)) else s; return o
def bowl(c='#2f9ec0', soup='#ff8a2a', r=.17):
    """Deep bowl full of soup, bottom at z 0."""
    return [loft([(.0, .0), (r * .55, .0), (r * .9, r * .35), (r, r * .62), (r * .93, r * .62), (r * .84, r * .45), (0, r * .45)], Cl(c)), T.cyl('so', r * .86, r * .86, .012, (0, 0, r * .48), M(f'Soup{soup}', soup, .18, emit=.25), seg=24)]
def moved(L, d, rz=0.0):
    R = Matrix.Translation(Vector(d)) @ Matrix.Rotation(rz, 4, 'Z')
    for o in L: q = R @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); o.location, r_, o.scale = q.decompose(); o.rotation_euler = r_.to_euler()
    return L
def candle(h=.22): return [T.cyl('cb', .07, .055, .03, (0, 0, .015), W.Br(), seg=14), T.cyl('cc', .028, .028, h, (0, 0, .03 + h / 2), M('Wax', '#fff0d0', .5, emit=.35), seg=12), T.sphere('cf', .022, (0, 0, h + .075), B.glow('Flame', '#ffb050', 1.7), (1, 1, 1.9), 10, 8)]
def bread(): return [T.sphere('br', .15, (0, 0, .07), two('Bread', '#e09a4a', '#b9682c', 5, .8), (1.35, .8, .62), 18, 12)] + [T.sphere('bs', .1, (x, 0, .150 - abs(x) * .10), M('BreadC', '#ffd9a0', .8), (.12, .85, .14), 10, 6) for x in (-.09, 0, .09)]
def spoon(): return [T.cyl('sh', .010, .013, .24, (0, .05, .06), W.wood('Spn', '#e8b06a', '#b9783c'), seg=8, rot=(rad(62), 0, 0)), T.sphere('sb', .036, (0, -.06, .0), W.wood('Spn'), (.8, 1.2, .35), 12, 8)]
def mug(c): return [loft([(0, 0), (.055, 0), (.06, .12), (.05, .12), (.046, .03), (0, .03)], Cl(c), 16), T.tube('mh', [(.055 + math.sin(t) * .045, 0, .06 + math.cos(t) * .04) for t in [math.pi * j / 6 for j in range(7)]], .011, Cl(c))]
def cheese():
    """Wheel with a wedge cut out, red rind, holes."""
    m = two('Cheese', '#ffc84a', '#f0a62e', 9, .6); rn = M('Rind', '#c8402e', .5); bm = bmesh.new(); pts = [(0, 0)] + [(math.cos(a) * .16, math.sin(a) * .16) for a in [rad(35 + j * 290 / 20) for j in range(21)]]; lo = [bm.verts.new((x, y, 0)) for x, y in pts]; hi = [bm.verts.new((x, y, .11)) for x, y in pts]; bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((lo[i], lo[j], hi[j], hi[i])).material_index = 0 if i in (0, len(pts) - 1) else 1
    o = T.mesh_obj('cz', bm, m); o.data.materials.append(rn); return [o] + [T.cyl('ch', q, q, .004, (x, y, .111), M('ChHole', '#c97a1e', .8), seg=12) for x, y, q in ((-.07, .05, .022), (.02, .09, .016), (-.05, -.07, .018), (-.11, -.02, .012), (.0, -.1, .012))]
def fruit(r):
    L = [loft([(0, 0), (.12, 0), (.2, .08), (.19, .08), (.11, .02), (0, .02)], Cl('#c94f7a'), 20)]
    for k in range(7): a = k * 1.05; q = .10 if k < 6 else 0; c = ['#e5383b', '#7fc241', '#ff9f1c', '#8a4fd0'][k % 4]; L.append(T.sphere('fr', .055, (math.cos(a) * q, math.sin(a) * q, .09 if k < 6 else .15), M(f'Frt{c}', c, .4), seg=12, ring=9))
    return L
BOWLS = ['#2f9ec0', '#d9443f', '#f2e2c0', '#2fa87a', '#7a5cf0']
def table_mesh(k=0, L=3.6, W_=1.3, rich=True, clear=None):
    """Long oak table laid for a meal that nobody is eating (top z .78, along Y, centred). clear = (y, r) left empty for a real prop."""
    key = f'q_tab{k}{L}{clear}'
    if key in _P: return _P[key]
    r = random.Random(k + 3); Wd = W.wood('TblW', '#b9723e', '#8a4f2c'); o = [B.rbox('tp', (W_, L, .09), (0, 0, .735), Wd, None, .02)] + [T.box('pl', (.012, L * .98, .004), (x, 0, .782), M('PlkD', '#5c3320', .9)) for x in (-.29, 0, .29)] + [B.rbox('lg', (.13, .13, .70), (sx * (W_ / 2 - .14), sy * (L / 2 - .25), .35), Wd, None, .02) for sx in (-1, 1) for sy in (-1, 1)] + [T.box('st', (.08, L - .6, .08), (0, 0, .2), Wd)]
    rc = ['#c8323c', '#1f8e9a', '#d98a2a', '#6a4ac0'][k % 4]; o += [T.box('rn', (.36, L * .96, .006), (0, 0, .785), M(f'Run{rc}', rc, .9)), T.box('rn', (.30, L * .96, .008), (0, 0, .785), M(f'RunB{rc}', '#f2d9a0', .9)), T.box('rn', (.24, L * .96, .010), (0, 0, .785), M(f'Run{rc}', rc, .9))]
    n = int(L / .62)
    for i in range(n):
        y = -L / 2 + (i + .5) * L / n
        for sx in (-1, 1):
            if clear and sx > 0 and abs(y - clear[0]) < clear[1]: continue
            j = r.uniform(-.05, .05); o += moved(bowl(r.choice(BOWLS), r.choice(['#ff8a2a', '#e5502a', '#ffc03a']), .145), (sx * .37, y + j, .785)); o += moved(spoon(), (sx * .575, y + j, .797), r.uniform(-.12, .12)) if r.random() < .5 else []
            if r.random() < .6: o += moved(mug(r.choice(BOWLS)), (sx * .27, y + .25, .785), r.uniform(0, 6))
        q = (i + k) % 4; o += moved([candle(r.uniform(.16, .30)), bread(), fruit(r), cheese()][q], (r.uniform(-.03, .03), y, .79), r.uniform(-.4, .4))
        if rich and q: o += moved(candle(r.uniform(.12, .2)), (0, y + .30, .79))
    _P[key] = join(o, key); return _P[key]
def chair_mesh(k=0):
    """Simple painted chair, seat z .45, back at -Y side (so at rz 0 a sitter faces +Y)."""
    key = f'q_ch{k % 4}'
    if key in _P: return _P[key]
    c = [('#c8323c', '#a02832'), ('#1f8e9a', '#17707c'), ('#b9723e', '#8a4f2c'), ('#d98a2a', '#b06a1c')][k % 4]; m = two(f'ChW{k % 4}', *c, 2, .7); o = [B.rbox('s', (.46, .44, .06), (0, 0, .45), m, None, .02)] + [T.box('l', (.055, .055, .45), (sx * .19, sy * .18, .22), m) for sx in (-1, 1) for sy in (-1, 1)] + [T.box('p', (.055, .055, .55), (sx * .19, -.19, .74), m) for sx in (-1, 1)] + [B.rbox('b', (.44, .045, .13), (0, -.19, z), m, None, .015) for z in (.70, .93)] + [T.cyl('cu', .19, .19, .05, (0, .01, .50), M(f'Cush{k % 4}', ['#f2d9a0', '#ff8a5a', '#3fa8b0', '#c8323c'][k % 4], .9), seg=18)]
    _P[key] = join(o, key); return _P[key]
def pan(c=None, r=.2): return [loft([(0, 0), (r * .85, 0), (r, .07), (r * .93, .07), (r * .8, .015), (0, .015)], c or Cu(), 20), T.box('h', (.035, r * 1.7, .02), (0, r * 1.75, .06), W.Ir())]
def ham(): return [T.sphere('h', .16, (0, 0, -.35), two('Ham', '#c8503c', '#8f2f30', 6, .5), (.8, .7, 1.45), 16, 12), T.cyl('b', .025, .03, .16, (0, 0, -.62), M('Bone', '#fff0d8', .5), seg=10), T.cyl('r', .010, .010, .2, (0, 0, -.08), W.M('Rope', '#e8c890', .9), seg=5)]
def garlic():
    L = [T.cyl('r', .012, .012, .7, (0, 0, -.35), W.M('Rope', '#e8c890', .9), seg=5)]
    for k in range(9): a = k * 2.4; L.append(T.sphere('g', .055, (math.cos(a) * .05, math.sin(a) * .05, -.14 - k * .065), M('Garl', '#fff2e0', .5), (1, 1, .9), 10, 8))
    return L
def chili():
    L = [T.cyl('r', .010, .010, .6, (0, 0, -.3), W.M('Rope', '#e8c890', .9), seg=5)]
    for k in range(12): a = k * 2.1; c = T.cyl('c', .022, .003, .15, (math.cos(a) * .05, math.sin(a) * .05, -.16 - k * .04), M('Chil', '#e0281e', .35), seg=8, rot=(rad(180 + 25 * math.sin(a)), rad(25 * math.cos(a)), 0)); L.append(c)
    return L
def rack_mesh(k=0, L=3.0):
    """Iron rail full of hanging food and copper pans (rail at z 0, along Y)."""
    key = f'q_rack{k}'
    if key in _P: return _P[key]
    r = random.Random(k); o = [T.cyl('rl', .03, .03, L, (0, 0, 0), W.Ir(), seg=10, rot=(rad(90), 0, 0))] + [T.cyl('up', .012, .012, 9, (0, s * L * .45, 4.5), W.Ir(), seg=6) for s in (-1, 1)]; n = int(L / .30)
    for i in range(n):
        y = -L / 2 + (i + .5) * L / n; q = (i * 2 + k) % 5
        if q in (0, 3): p = pan(None, r.uniform(.13, .2)); [setattr(x, 'location', x.location) for x in p]; o += hang(p, (0, y, -.02), r.uniform(0, 3))
        else: o += moved([ham, garlic, chili][{1: 0, 2: 1, 4: 2}[q]](), (0, y, -.02), r.uniform(0, 6))
    _P[key] = join(o, key); return _P[key]
def hang(L, d, rz):
    """Pan hanging by its handle."""
    R = Matrix.Translation(Vector(d)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X') @ Matrix.Translation(Vector((0, -.52, 0)))
    for o in L: q = R @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); o.location, r_, o.scale = q.decompose(); o.rotation_euler = r_.to_euler()
    return L
def fire_mat(name='Fire', z0=0.0, sc=1.0):
    """Moving cartoon fire, hottest at object z = z0, sc = size."""
    if name in B._M: return B._M[name]
    g = V.mk(name); P = g.tc.outputs['Object']; mp = g.N.new('ShaderNodeMapping'); mp.name = 'Flow'; g.L.new(P, mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1, 1, .55); z = g.math('SUBTRACT', g.xyz(P)['Z'], z0); n = g.noise(mp.outputs[0], 2.6 / sc, 3, .8); h = g.math('ADD', g.math('MULTIPLY', z, .36 / sc), g.math('MULTIPLY', g.math('SUBTRACT', n, .5), 1.5)); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(h, [(0, '#fff2a8'), (.18, '#ffc02e'), (.38, '#ff7a14'), (.62, '#d8321a'), (.95, '#4a1420')]), em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * 1.25; T.add_haze(g.N, g.L, em); return g.m
def oven_mesh(k=0):
    """Big brick bread oven, 5 m wide, 5.2 m high, mouth faces -Y; copper pots on the shelf, logs below."""
    key = f'q_ov{k % 3}'
    if key in _P: return _P[key]
    S = kstone(); r = random.Random(k); c = [('#c8553c', '#a43f34'), ('#d98a4a', '#b0643a'), ('#a8483f', '#7f3440')][k % 3]; Bk = two(f'OvB{k % 3}', *c, 3, .85); o = [B.rbox('b', (4.6, 1.6, 1.05), (0, .3, .52), Bk, None, .05), B.rbox('sh', (5.0, 1.9, .16), (0, .2, 1.10), two('Edge2', '#e0ac6c', '#b27a4a', .8, .8), None, .04), W.arch(3.9, 2.9, .5, Bk, (0, .1, 1.18)), W.arch(2.5, 2.05, .56, M('OvIn', '#3a1418', .9), (0, .1, 1.18)), W.arch(2.1, 1.75, .60, fire_mat('FireO', 1.2, 1.0), (0, .1, 1.18))]
    for j in range(13): a = math.pi * (j + .5) / 13; o.append(B.rbox('vs', (.36, .22, .44), (math.cos(a) * 1.55, -.42, 1.18 + 1.05 + math.sin(a) * 1.35 - .15), W.B._M.get(f'OvV{j % 2}') or two(f'OvV{j % 2}', *[('#e8b070', '#c98a50'), ('#c8703c', '#a4502e')][j % 2], 3, .85), None, .03, rot=(0, -a + math.pi / 2, 0)))
    o += [T.cyl('fl', .95, .55, 7, (0, .5, 7.2), Bk, seg=16), W.arch(1.5, .8, .06, M('OvIn', '#3a1418', .9), (0, -.48, .05))] + [T.cyl('lg', .10, .10, .5, (-.45 + j * .225, -.42, .16), W.wood('Log', '#a8683c', '#6f452a'), seg=9, rot=(rad(90), 0, 0)) for j in range(5)] + [T.cyl('lg', .10, .10, .5, (-.33 + j * .225, -.42, .35), W.wood('Log'), seg=9, rot=(rad(90), 0, 0)) for j in range(4)]
    for x, s in ((-2.0, .34), (1.9, .30), (2.25, .2)): o += moved(pot(s), (x, -.35, 1.18))
    _P[key] = join(o, key); return _P[key]
def pot(r=.5, lid=True):
    L = [loft([(0, 0), (r * .8, 0), (r * .98, r * .18), (r, r * .9), (r * 1.05, r * 1.25), (r * 1.09, r * 1.27), (r * 1.09, r * 1.32), (r * .98, r * 1.32), (r * .92, r * .9), (0, r * .9)], Cu(), 28), T.tube('rm', [(math.cos(k * math.tau / 28) * r * 1.07, math.sin(k * math.tau / 28) * r * 1.07, r * 1.3) for k in range(29)], r * .045, W.Br())]
    for s in (-1, 1): L.append(T.tube('hd', [(s * (r * 1.04 + math.sin(t) * r * .28), math.cos(t) * r * .28, r * .98) for t in [math.pi * j / 8 for j in range(9)]], r * .06, W.Ir()))
    return L + (pot_lid(r, r * 1.33) if lid else [])
def pot_lid(r=.5, z=0.0): return [loft([(r * 1.12, z), (r * 1.10, z + r * .05), (r * .7, z + r * .20), (r * .2, z + r * .27), (0, z + r * .28)], Cu(), 28), loft([(0, z), (r * 1.12, z)], M('LidIn', '#b9582c', .4, .5), 28), T.cyl('ks', r * .05, r * .05, r * .14, (0, 0, z + r * .33), W.Br(), seg=10), T.sphere('kn', r * .13, (0, 0, z + r * .45), W.Br(), seg=16, ring=12)]
def kstone():
    """Kitchen rock: warm near the fires, blue-violet high up in the vault."""
    if 'KStone' in B._M: return B._M['KStone']
    g = V.mk('KStone'); P = g.g.outputs['Position']; z = g.xyz(P)['Z']; f = g.noise(P, 1.5, 5); w = g.noise(P, .25, 3, .6); lo = g.mix(g.rng(w, .4, .6), '#8a4c4a', '#b8744e'); hi = g.mix(g.rng(w, .4, .6), '#38408e', '#5c4a9e'); c = g.mix(g.rng(g.math('ADD', z, g.math('MULTIPLY', w, 6)), 5.5, 14), lo, hi); c = g.mix(g.rng(f, .35, .65, .55, 0), c, '#241a3c'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .88
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = .14; g.L.new(f, b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def hall_floor():
    """Worn stone flags, warm with a few glazed green ones, dark joints, drops and flour (one shader)."""
    if 'HallF' in B._M: return B._M['HallF']
    g = V.mk('HallF'); P = g.g.outputs['Position']; b = g.N.new('ShaderNodeTexBrick'); b.offset = .5; b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = 1.05; b.inputs['Row Height'].default_value = .78; b.inputs['Mortar Size'].default_value = .025; b.inputs['Mortar Smooth'].default_value = .5; b.inputs['Color1'].default_value = (0, 0, 0, 1); b.inputs['Color2'].default_value = (1, 1, 1, 1); b.inputs['Mortar'].default_value = (.5, .5, .5, 1); g.L.new(P, b.inputs['Vector']); w = g.N.new('ShaderNodeSeparateColor'); g.L.new(b.outputs['Color'], w.inputs[0])
    c = g.ramp(w.outputs[0], [(0, '#8a4f3c'), (.28, '#c07a4a'), (.52, '#9a5a4a'), (.72, '#d09458'), (.93, '#2f8a86')], 'CONSTANT'); c = g.mix(g.rng(g.noise(P, 1.6, 5), .35, .7, 0, .55), c, '#5a2f34'); c = g.mix(b.outputs['Fac'], c, '#2a1620'); g.L.new(c, g.p.inputs['Base Color']); g.L.new(g.rng(g.noise(P, .7, 3), .4, .6, .55, .22), g.p.inputs['Roughness'])
    bp = g.N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .04; g.L.new(g.math('SUBTRACT', g.noise(P, 3, 4), g.math('MULTIPLY', b.outputs['Fac'], 1.2)), bp.inputs['Height']); g.L.new(bp.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def steam_mat():
    """Soft see-through vapour: solid-ish heart, edges fade to nothing. Colour + alpha = object colour."""
    if 'Steam' in B._M: return B._M['Steam']
    g = V.mk('Steam'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; oi = g.N.new('ShaderNodeObjectInfo'); em = g.N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = T.gain() * .85; tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); z = g.xyz(g.tc.outputs['Generated'])['Z']; g.L.new(g.mix(g.rng(z, .15, .85), g.mix(.35, oi.outputs['Color'], '#ff7a2a'), oi.outputs['Color']), em.inputs['Color'])
    f = g.math('POWER', g.rng(lw.outputs['Facing'], .92, .12), 1.6); g.L.new(g.math('MULTIPLY', f, oi.outputs['Alpha']), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def soft_puff(k):
    key = f'q_sp{k % 4}'
    if key not in _P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for v in bm.verts: v.co *= 1 + .30 * noise.noise(v.co * 1.3 + Vector((k * 9.0, 0, 0))) + .10 * noise.noise(v.co * 2.8 + Vector((k * 4.0, 2, 0)))
        o = T.mesh_obj(key, bm, steam_mat(), smooth=True); _P[key] = join([o], key); _P[key].shade_smooth()
    return _P[key]
def steam(loc, F, n=5, size=.12, rise=.9, period=26.0, c=('#ffe6c8', '#ffd0a0'), alpha=.24, f0=-30, seed=1, parent=None):
    """Soft rising wisps, loop from f0."""
    r = random.Random(seed)
    for k in range(n):
        o = put(soft_puff(k), loc, (0, 0, r.uniform(0, 6)), .001, parent, f'stm{seed}_{k}'); o.visible_shadow = False; o.color = (*B.lin(c[k % len(c)]), alpha); f = f0 + k * period / n; dx = r.uniform(-.12, .12)
        while f < F + 2:
            for t, s in ((0, .15), (.35, .7), (.7, 1.0), (.99, .02)): q = size * s * r.uniform(.85, 1.15); A.key_obj(o, f + t * period, Vector(loc) + Vector((dx * t + .04 * math.sin(6 * t + k), .03 * math.cos(5 * t + k), rise * t)), None, (q, q, q * 1.35))
            f += period

def wall_bay(k=0, w=6.4, h=20.0):
    """One bay of the hall side wall (front faces -Y, z 0 floor): big oven, two tiers of smaller glowing ovens with railings, buttress, torch."""
    key = f'q_bay{k % 3}'
    if key in _P: return _P[key]
    S = kstone(); r = random.Random(k + 11); Bk = two(f'OvB{k % 3}', *[('#c8553c', '#a43f34'), ('#d98a4a', '#b0643a'), ('#a8483f', '#7f3440')][k % 3], 3, .85); Ed = two('Edge2', '#e0ac6c', '#b27a4a', .8, .8); s = W.slab(w + .1, h, S, k + 3, .5, 12, 26, .9); o = [s, B.rbox('bt', (1.0, 1.5, h), (-w / 2, .5, h / 2), S, None, .15), B.rbox('bc', (1.4, 1.9, .5), (-w / 2, .5, 6.1), Ed, None, .06), B.rbox('bc', (1.4, 1.9, .7), (-w / 2, .5, .35), Ed, None, .06)]
    ov = bpy.data.objects.new('ov', oven_mesh(k)); T.link(ov); o.append(ov)
    for z in (6.6, 12.0):
        o += [B.rbox('dk', (w - .9, 1.9, .3), (.1, .0, z), Ed, None, .05)] + [q for q in W.rail((-w / 2 + .6, -.85), (w / 2 - .5, -.85), z + .15, W.wood(), 9, .9)]
        for x in (-1.35, 1.45): o += [W.arch(2.1, 3.0, .4, Bk, (x, .5, z + .15)), W.arch(1.45, 2.4, .46, fire_mat(f'Fire{int(z)}', z + .2, 1.2), (x, .5, z + .15)), T.box('lp', (2.3, .8, .14), (x, .1, z + 1.0), Ed)] + moved(pot(.26), (x + r.uniform(-.5, .5), -.05, z + 1.07))
    _P[key] = join(o, key); return _P[key]

def kitchen_hall(y0=-3.0, bays=13, half=11.5, far=80.0, seed=2, clear=()):
    """Huge cave kitchen along +Y: side bays of ovens, 100+ laid tables with pulled-out chairs, vault, chandeliers, a furnace like a face at the end.
    clear = [(x, y, r)] kept free of tables and chairs. Returns the number of tables."""
    r = random.Random(seed); S = kstone(); Ed = two('Edge2', '#e0ac6c', '#b27a4a', .8, .8); T.box('Floor', (30, far + 12, .2), (0, far / 2 - 4, -.1), hall_floor())
    for k in range(bays):
        for sx in (-1, 1): put(wall_bay(k + (sx > 0)), (sx * half, y0 + 3.2 + k * 6.4, 0), (0, 0, rad(-90 * sx)), name=f'bay{k}{sx}')
    v = []                                                                                                   # vault + ribs
    for k in range(bays + 1): y = y0 + k * 6.4; v.append(T.tube('rib', [(math.cos(a) * (half - .4), y, 17 + math.sin(a) * 8) for a in [math.pi * j / 14 for j in range(15)]], .55, S))
    bm = bmesh.new(); g = [[bm.verts.new((math.cos(math.pi * j / 20) * (half + .3), y0 - 2 + i * (far + 8) / 30, 17 + math.sin(math.pi * j / 20) * 8.6 + .5 * noise.noise(Vector((i, j * .6, 2))))) for j in range(21)] for i in range(31)]
    for i in range(30):
        for j in range(20): bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
    v.append(T.mesh_obj('vlt', bm, S, smooth=True)); W.camera_only(put(join(v, 'Vault'), (0, 0, 0)))
    F = fire_mat('FireF', .3, 3.4); G = B.glow('FaceEye', '#ff9a2a', 1.5); o = [T.box('fw', (26, 1.2, 27), (0, far, 13), S), W.arch(10.5, 8.2, .8, two('OvB0', '#c8553c', '#a43f34', 3, .85), (0, far - .6, 0)), W.arch(8.2, 6.6, 1.0, F, (0, far - .6, 0))]
    o += [T.box('tooth', (.35, .4, 6.8 - abs(x) * .42), (x, far - 1.75, 3.2), W.Ir()) for x in (-3.2, -1.9, -.65, .65, 1.9, 3.2)] + [T.box('tb', (8.4, .3, .4), (0, far - 1.75, 2.2), W.Ir())]
    for sx in (-1, 1): o += [T.cyl('er', 1.75, 1.75, .8, (sx * 3.9, far - .7, 12.6), Ed, seg=26, rot=(rad(90), 0, 0)), T.cyl('eg', 1.25, 1.25, .9, (sx * 3.9, far - .75, 12.6), G, seg=26, rot=(rad(90), 0, 0)), T.box('em', (.25, 1.0, 2.6), (sx * 3.9, far - .8, 12.6), W.Ir()), T.box('em', (2.6, 1.0, .25), (sx * 3.9, far - .8, 12.6), W.Ir())]
    put(join(o, 'Furnace'), (0, 0, 0)); n = 0
    ok = lambda x, y, q=0: all(math.hypot(x - a, y - b) > c + q for a, b, c in clear)
    for i in range(17):
        y = 1.8 + i * 4.5
        for x in (-8.4, -5.7, -3.1, 0, 3.1, 5.7, 8.4):
            if x == 0 and y < 13: continue
            if not ok(x, y, 1.6): continue
            n += 1; k = r.randrange(6); a = r.uniform(-.03, .03); put(table_mesh(k, rich=i < 6), (x, y, 0), (0, 0, a + (math.pi if r.random() < .5 else 0)))
            for sx in (-1, 1):
                for j in range(3):
                    if r.random() < .12: continue
                    cx, cy = x + sx * (.92 + (r.uniform(.12, .42) if r.random() < .55 else 0)), y - 1.15 + j * 1.15 + r.uniform(-.1, .1)
                    if ok(cx, cy): put(chair_mesh(r.randrange(4)), (cx, cy, 0), (0, 0, rad(90 * sx) + r.uniform(-.5, .5) * (abs(cx - x) > 1)))
    if 'q_wheel' not in _P:
        c = [T.tube('w', [(math.cos(k * math.tau / 28) * 1.3, math.sin(k * math.tau / 28) * 1.3, 0) for k in range(29)], .09, W.wood())] + [T.box('sp', (2.6, .1, .1), (0, 0, 0), W.wood(), rot=(0, 0, a)) for a in (0, rad(60), rad(120))] + [T.cyl('c', .035, .035, 12, (0, 0, 6), W.Ir(), seg=6)]
        for k in range(10): c += moved(candle(.30), (math.cos(k * .6283) * 1.3, math.sin(k * .6283) * 1.3, .08))
        for q in c:
            if q.name.startswith('cf'): q.scale = [x * 3.2 for x in q.scale]; q.location.z += .06
        _P['q_wheel'] = join(c, 'q_wheel')
    for k, (x, y, z) in enumerate(((-3.6, 11, 6.2), (4.0, 17, 7.4), (-4.4, 26, 8.4), (4.6, 36, 9), (-4.6, 48, 9.5), (4.6, 60, 10))): put(_P['q_wheel'], (x, y, z), (0, 0, k), 1.15)
    for k, (x, y, z) in enumerate(((-1.75, 5.0, 3.25), (1.8, 6.6, 3.35), (-3.9, 14, 3.9), (3.4, 13.4, 3.8), (-1.8, 20, 4.2), (3.6, 25, 4.4), (-4, 32, 4.6), (1.6, 34, 4.6))): put(rack_mesh(k % 3), (x, y, z))
    return n
