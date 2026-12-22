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
def spoon(): return [T.cyl('sh', .010, .013, .24, (0, .085, .020), W.wood('Spn', '#e8b06a', '#b9783c'), seg=8, rot=(rad(-86), 0, 0)), T.sphere('sb', .036, (0, -.06, .0), W.wood('Spn'), (.8, 1.2, .35), 12, 8)]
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

# ==================================================================================== THE TRUE STORY (shot 02): 1963 cellar + 18 carved floors
def bake_char(c, pose, poseB=None, expr='smile', name='bk', extra=()):
    """A posed Blocky as ONE mesh datablock (feet at z 0, faces -Y). poseB = second pose as shape key 'B' (animate it: cheap crowd motion)."""
    def grab(ps):
        c.root.location = (0, 0, 0); c.root.rotation_euler = (0, 0, 0); c.P(*ps[:1], **ps[1]); c.pelvis.location.z -= A.sole_z(c); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V_, F_, I_, ms = [], [], [], []
        for o in list(c.root.children_recursive) + list(extra):
            if o.type not in ('MESH', 'CURVE') or o.matrix_world.to_scale().x < .02: continue
            ev = o.evaluated_get(dg); me = ev.to_mesh(); n = len(V_); V_ += [o.matrix_world @ v.co for v in me.vertices]; mm = me.materials[0]; mm = getattr(mm, 'original', mm)
            if mm not in ms: ms.append(mm)
            for p in me.polygons: F_.append([n + i for i in p.vertices]); I_.append(ms.index(mm))
            ev.to_mesh_clear()
        return V_, F_, I_, ms
    c.set_face(*c.EXPR[expr], key=False); v, f, mi, ms = grab(pose); me = bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', mi); me.use_fake_user = True
    if poseB:
        w = grab(poseB)[0]; o = bpy.data.objects.new(name + '_o', me); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='B')
        for p, q in zip(k.data, w): p.co = q
        bpy.data.objects.remove(o)
    return me
def loop_shape(me, F, period=8.0, phase=0.0):
    k = me.shape_keys.key_blocks['B']; f = 1 - phase * period; v = 0
    while f < F + period: k.value = v; k.keyframe_insert('value', frame=f); f += period / 2; v = 1 - v
ROBE = [('#c8463c', '#f2d9a0'), ('#2f8a9a', '#f2e6c8'), ('#d9a03a', '#8a3a4a'), ('#7a4a9a', '#e8c890'), ('#4a8a4a', '#f2d9a0'), ('#e8dcc0', '#b0482e'), ('#3a5aa8', '#e8b04a'), ('#b85a7a', '#f2e6c8')]
def old_folk(F):
    """12 kinds of people of long ago in robes and head scarves, each a mesh with a looping second pose. dict kind -> [meshes]."""
    sw = lambda s, **k: ('stand', dict(dict(ll=(28 * s, 0), rl=(-28 * s, 0), lk=18 if s > 0 else 34, rk=34 if s > 0 else 18, la=(-24 * s, 8), ra=(24 * s, 8), le=20, re=20, body=(4, 5 * s, 2 * s)), **k)); up = dict(la=(165, 14), ra=(165, 14), le=18, re=18)
    K_ = dict(walk=[(sw(1), sw(-1))] * 4, jar=[(sw(1, **up), sw(-1, **up))] * 2, stir=[(('stand', dict(ra=(62, -12), re=34, la=(20, 10), body=(12, 10, 0), head=(14, 0, 0))), ('stand', dict(ra=(62, 26), re=34, la=(20, 10), body=(12, -10, 0), head=(14, 0, 0))))] * 2,
              dig=[(('stand', dict(ra=(150, 4), re=30, la=(142, -18), le=34, body=(-8, 0, 0))), ('stand', dict(ra=(56, -4), re=10, la=(60, -26), le=26, body=(20, 0, 0))))], talk=[(('stand', dict(ra=(70, 10), re=50, la=(10, 10), head=(0, 14, 4))), ('stand', dict(ra=(96, 26), re=30, la=(30, 14), le=40, head=(-6, -10, -4))))] * 2,
              pray=[(('stand', dict(ra=(60, -20), la=(60, -20), re=60, le=60, head=(4, 0, 0))), ('stand', dict(ra=(60, -20), la=(60, -20), re=60, le=60, body=(16, 0, 0), head=(24, 0, 0))))], climb=[(sw(1, la=(158, 6), ra=(112, 6), le=20, re=50), sw(-1, la=(112, 6), ra=(158, 6), le=50, re=20))] * 3)
    out = {}; i = 0
    for kd, L in K_.items():
        for j, (a, b) in enumerate(L):
            c1, c2 = ROBE[i % 8]; h = 1.12 if (kd, j) == ('walk', 3) else 1.70; c = B.Blocky(f'old{i}', h, shirt=c1, pants=c1, skin=['#e0a878', '#c98a5e', '#b0744c', '#e8b98c'][i % 4], shoes='#5a3a28', sleeves=c1, hair='#2a1a14', hair_style='bald' if i % 3 != 2 else 'short'); U = c.U; hr, hh = c.hr, c.hh; x = []
            sk = T.cyl(f'rb{i}', 1.12 * U, .95 * U, 1.55 * U, (0, 0, -.55 * U), M(f'old{i}_shirt', c1), seg=14); sk.scale.y = .72; sk.parent = c.pelvis; B.rbox(f'bl{i}', (2.10 * U, 1.12 * U, .24 * U), (0, 0, .22 * U), M(f'Sash{c2}', c2, .8), c.pelvis, .05 * U)
            if i % 3 != 2:                                                                     # head scarf: top, sides and a long back
                Sc = M(f'Sash{c2}', c2, .8); B.rbox(f'sc{i}', (2.16 * hr, 2.10 * hr, .46 * U), (0, .06 * U, hh - .06 * U), Sc, c.head, .16 * U); B.rbox(f'sd{i}', (2.12 * hr, .50 * U, 1.75 * U), (0, .62 * hr + .12 * U, hh - .85 * U), Sc, c.head, .14 * U); [B.rbox(f'ss{i}{s_}', (.16 * U, 1.5 * hr, 1.15 * U), (s_ * 1.02 * hr, .22 * U, hh - .60 * U), Sc, c.head, .06 * U) for s_ in (-1, 1)]
            else: T.cyl(f'fz{i}', .62 * U, .5 * U, .5 * U, (0, 0, 1.42 * U), M(f'Sash{c2}', c2, .8), seg=14).parent = c.head
            if kd == 'jar': x = [T.sphere(f'jr{i}', .85 * U, (0, 0, 2.15 * U), Cl('#c8703c'), (1, 1, 1.15), 16, 12), T.cyl(f'jn{i}', .4 * U, .5 * U, .5 * U, (0, 0, 3.15 * U), Cl('#c8703c'), seg=14)]; [setattr(q, 'parent', c.head) for q in x]
            if kd == 'dig': e = pickaxe(); BT.hold(c, e, 'R', (0, -.05, -.86), (rad(45), 0, 0))
            me = bake_char(c, a, b, 'smile' if i % 2 else 'open', f'of{i}'); loop_shape(me, F, {'walk': 7, 'jar': 7, 'stir': 10, 'dig': 9, 'talk': 13, 'pray': 16, 'climb': 8}[kd], (i * .37) % 1); out.setdefault(kd, []).append(me)
            for o in list(c.root.children_recursive) + [c.root]: bpy.data.objects.remove(o)
            i += 1
    return out
def pickaxe(name='Pick', L=.95):
    e = B.empty(name); o = [T.cyl('h', .024, .030, L, (0, -L / 2 + .18, 0), W.wood('Handle', '#e0a45c', '#b9783c'), seg=12, rot=(rad(90), 0, 0)), B.rbox('hc', (.075, .10, .13), (0, -L + .20, 0), M('PickS', '#6a7690', .3, .65), None, .015)]
    for s in (-1, 1): o += [T.cyl('p1', .034, .026, .22, (0, -L + .215, s * .16), M('PickS', '#6a7690', .3, .65), seg=8, rot=(rad(-9) if s > 0 else rad(180 + 9), 0, 0)), T.cyl('p2', .026, .004, .20, (0, -L + .262, s * .355), M('PickS2', '#b8c4d8', .25, .7), seg=8, rot=(rad(-17) if s > 0 else rad(180 + 17), 0, 0))]
    put(join(o, name + 'M'), (0, 0, 0), parent=e); return e

def sandstone(name='SandR', lit=False):
    """Carved Cappadocia rock in object-independent bands; lit=True adds the warm glow of a room lamp at object (0, 1.5, 2.0) x object colour."""
    if name in B._M: return B._M[name]
    g = V.mk(name); P = g.g.outputs['Position']; z = g.xyz(P)['Z']; w = g.noise(P, .35, 4, .5); q = g.math('PINGPONG', g.math('ADD', g.math('MULTIPLY', z, .32), g.math('MULTIPLY', w, 1.6)), .5); c = g.ramp(q, [(0, '#c07a48'), (.22, '#e0a464'), (.5, '#a86450')]); f = g.noise(P, 3.2, 5); c = g.mix(g.rng(f, .34, .66, .45, 0), c, '#6a3a38'); c = g.mix(g.rng(z, -6, -30, 0, .85), c, g.mix(g.rng(w, .4, .6), '#8a5aa0', '#5a5ab8')); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .9
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = .06; g.L.new(f, b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal'])
    if lit:
        c = g.mix(.5, c, '#fff0d8'); d = g.N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; g.L.new(g.tc.outputs['Object'], d.inputs[0]); d.inputs[1].default_value = (0, 1.5, 2.0); oi = g.N.new('ShaderNodeObjectInfo'); g.L.new(g.mix(1.0, g.mix(.6, c, '#ffe0b0'), oi.outputs['Color'], 'MULTIPLY'), g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('POWER', g.rng(d.outputs['Value'], 4.9, .2), 1.7), T.gain() * 1.05), g.p.inputs['Emission Strength'])
    T.add_haze(g.N, g.L, g.p); return g.m
RW, RH = 4.8, 3.1
def _front(w, h, hw, hh, m, seed=0, n=26, t=.55):
    """Rock front w x h with a rough arched opening hw x hh (bottom on the floor) and a reveal t deep."""
    r = random.Random(seed); bm = bmesh.new(); ho = []
    for k in range(n + 1):
        a = math.pi * k / n; q = 1 / (abs(math.cos(a)) ** 3.2 + abs(math.sin(a)) ** 3.2) ** (1 / 3.2); j = 1 + r.uniform(-.018, .018); ho.append((-math.cos(a) * hw / 2 * q * j, math.sin(a) * hh * q * j))
    ou = []
    for x, z in ho:
        s = min((w / 2) / max(abs(x), 1e-4), h / max(z, 1e-4)); ou.append((x * s, z * s))
    ou[0] = (-w / 2, 0); ou[-1] = (w / 2, 0); f = lambda p, y: bm.verts.new((p[0], y, p[1])); A_ = [f(p, 0) for p in ho]; B_ = [f(p, 0) for p in ou]; C_ = [f(p, t) for p in ho]; cor = [bm.verts.new((s * w / 2, 0, h)) for s in (-1, 1)]
    for k in range(n): bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k])); bm.faces.new((A_[k + 1], A_[k], C_[k], C_[k + 1]))
    for s, cn in zip((-1, 1), cor):                                                            # fill the two top corners
        i = next(k for k in (range(n + 1) if s < 0 else range(n, -1, -1)) if abs(ou[k][1] - h) < 1e-6); bm.faces.new((B_[i], B_[i + s], cn))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj('fr', bm, m)
def jar(s=.5, c='#c8703c'): return [loft([(0, 0), (s * .28, 0), (s * .52, s * .45), (s * .5, s * .8), (s * .24, s * 1.08), (s * .24, s * 1.2), (s * .32, s * 1.26), (s * .2, s * 1.26), (0, s * 1.1)], Cl(c), 18)]
def ladder(h, m=None): m = m or W.wood(); return [T.box('ls', (.07, .07, h), (s * .24, 0, h / 2), m) for s in (-1, 1)] + [T.box('lr', (.48, .05, .06), (0, 0, .3 + k * .36), m) for k in range(int((h - .3) / .36) + 1)]
def room_mesh(kd, v=0):
    """One carved room, RW x RH, front at y 0 (faces -Y), 3.4 m deep. 10 kinds."""
    key = f'q_room{kd}_{v}'
    if key in _P: return _P[key]
    r = random.Random(kd * 13 + v); S, L = sandstone(), sandstone('SandLit', True); Wd = W.wood(); o = [_front(RW + .02, RH, r.uniform(3.7, 4.2), r.uniform(2.35, 2.6), S, kd + v), T.box('fl', (RW, 4.6, .12), (0, 1.25, -.06), L), T.box('cl', (RW - .1, 3.2, .1), (0, 1.85, RH - .2), L), T.box('sd', (.1, 3.2, RH), (-RW / 2 + .08, 1.85, RH / 2), L), T.box('sd', (.1, 3.2, RH), (RW / 2 - .08, 1.85, RH / 2), L)]; b = W.slab(RW, RH, L, kd + v * 3, .35, 10, 8, 3.2); o.append(b); G = W.tint_glow()
    o += [T.cyl('lc', .012, .012, .75, (0, 1.4, 2.6), W.Ir(), seg=5), T.sphere('lg', .13, (0, 1.4, 2.15), G, (1, 1, 1.15), 12, 8), T.cyl('lb', .10, .15, .09, (0, 1.4, 2.0), W.Br(), seg=10)]; cs = ['#c8323c', '#1f8e9a', '#e8a83a', '#6a4ac0', '#4a9a5a', '#e8dcc0']; r.shuffle(cs); cl = lambda c: M(f'Clo{c}', c, .9)
    if kd == 0:    # bakery
        o += [T.sphere('ov', 1.05, (-1.1, 2.5, .55), two('OvB1', '#d98a4a', '#b0643a', 3, .85), (1, .9, 1.05), 20, 12), W.arch(.95, .85, .25, M('OvIn', '#3a1418', .9), (-1.1, 1.72, .35)), W.arch(.72, .66, .30, fire_mat('FireB', .3, .6), (-1.1, 1.72, .35)), T.cyl('ch', .22, .18, 1.6, (-1.1, 2.6, 2.3), two('OvB1', '#d98a4a', '#b0643a', 3, .85), seg=12), B.rbox('tb', (1.7, .75, .1), (1.05, 1.2, .8), Wd, None, .02)] + [T.box('lg', (.09, .09, .78), (1.05 + a * .75, 1.2 + b_ * .28, .4), Wd) for a in (-1, 1) for b_ in (-1, 1)]; [o.extend(moved(bread(), (.45 + k * .38, 1.2 + (k % 2) * .16, .85), k)) for k in range(4)]; o += moved(jar(.6), (1.9, 2.4, 0))
    elif kd == 1:  # stable
        o += [T.sphere('hy', .8, (1.3, 2.4, .1), two('Hay', '#f0c04a', '#c98a2a', 9, .95), (1.2, .9, .8), 14, 10), T.sphere('hy', .5, (.5, 2.7, .1), two('Hay', '#f0c04a', '#c98a2a', 9, .95), (1.2, .9, .8), 14, 10), T.box('tr', (1.4, .45, .35), (-1.2, 2.6, .25), Wd), T.box('hh', (1.25, .36, .2), (-1.2, 2.6, .36), two('Hay', '#f0c04a', '#c98a2a', 9, .95))] + [T.box('fp', (.09, .09, .95), (x, .75, .47), Wd) for x in (-2, -1, 0)] + [T.box('fr', (2.1, .05, .1), (-1.0, .75, z), Wd) for z in (.45, .8)]
    elif kd == 2:  # church
        Tr = M('Trm#fff0d0', '#fff0d0', .6); o += [T.box('cp', (.9, 3.0, .03), (0, 1.5, .015), cl('#c8323c')), B.rbox('al', (1.4, .6, .9), (0, 2.7, .45), Tr, None, .03), T.box('ac', (1.0, .64, .5), (0, 2.68, .68), cl('#1f8e9a'))] + [T.cyl('co', .16, .2, 2.3, (x, y, 1.15), Tr, seg=12) for x in (-1.35, 1.35) for y in (1.0, 2.4)] + [T.cyl('dk', .7, .7, .1, (0, 3.0, 2.0), W.Br(), seg=24, rot=(rad(90), 0, 0)), T.cyl('di', .52, .52, .12, (0, 2.98, 2.0), cl('#3a5aa8'), seg=24, rot=(rad(90), 0, 0))]; [o.extend(moved(candle(.25 + .1 * (k % 2)), (-.55 + k * .27, 2.6, .92))) for k in range(5)]
    elif kd == 3:  # well + ladder up
        o += [T.cyl('we', .72, .72, .8, (-.9, 1.7, .4), S, seg=18), T.cyl('ww', .55, .55, .02, (-.9, 1.7, .81), M('WellW', '#2a7f9a', .1), seg=18), T.box('wp', (.1, .1, 1.7), (-1.6, 1.7, .85), Wd), T.box('wp', (.1, .1, 1.7), (-.2, 1.7, .85), Wd), T.cyl('wr', .09, .09, 1.5, (-.9, 1.7, 1.65), Wd, seg=10, rot=(0, rad(90), 0)), T.cyl('ro', .02, .02, .7, (-.9, 1.7, 1.28), W.M('Rope', '#e8c890', .9), seg=5), T.cyl('bk', .15, .2, .28, (-.9, 1.7, .98), Wd, seg=12)] + [at(q, q.location + Vector((1.3, 2.0, 0))) for q in ladder(RH)]
    elif kd == 4:  # beds
        for x, c in ((-1.3, cs[0]), (.35, cs[1])): o += [B.rbox('bd', (1.35, 2.0, .4), (x, 2.0, .2), S, None, .06), B.rbox('bl', (1.25, 1.4, .16), (x, 1.75, .46), cl(c), None, .07), T.box('bs', (1.27, .22, .17), (x, 1.5, .47), cl(cs[2])), B.rbox('pl', (.9, .4, .2), (x, 2.7, .5), cl('#f2e6c8'), None, .08)]
        o += [W.arch(.8, .8, .1, cl(cs[3]), (1.75, 3.05, 1.0))] + moved(jar(.45), (1.8, 1.4, 0))
    elif kd == 5:  # jars + sacks
        [o.extend(moved(jar(r.uniform(.55, .85), r.choice(['#c8703c', '#a8543a', '#d99a5a', '#2f8a8a'])), (-1.8 + k * .62, 2.5 - (k % 2) * .5, 0), r.uniform(0, 6))) for k in range(6)]; o += [B.rbox('sk', (.65, .55, .5), (1.5 + (k % 2) * .25, 1.0 + (k // 2) * .1, .25 + (k // 2) * .48), two('Sack', '#d8b888', '#b8905a', 6, .95), None, .2) for k in range(3)] + [T.box('sf', (3.6, .4, .08), (0, 2.95, 1.6), Wd)]; [o.extend(moved(jar(.32, r.choice(['#2f8a8a', '#c8323c', '#e8a83a'])), (-1.6 + k * .5, 2.9, 1.64))) for k in range(7)]
    elif kd == 6:  # long table
        o += [B.rbox('tb', (3.0, .8, .1), (0, 1.7, .72), Wd, None, .02)] + [T.box('lg', (.1, .5, .7), (x, 1.7, .35), Wd) for x in (-1.2, 1.2)] + [B.rbox('bn', (2.8, .34, .08), (0, 1.02, .42), Wd, None, .02)] + [T.box('bl', (.08, .3, .4), (x, 1.02, .2), Wd) for x in (-1.1, 1.1)]; [o.extend(moved(bowl(r.choice(BOWLS), '#ff8a2a', .13), (-1.2 + k * .48, 1.6 + .2 * (k % 2), .77))) for k in range(6)]; o += moved(candle(.3), (0, 1.75, .77)) + [T.box('rg', (1.2, .04, 1.1), (x, 3.0, 1.5), cl(c)) for x, c in ((-1.2, cs[0]), (1.2, cs[1]))] + [T.box('rg', (.7, .06, .6), (x, 3.0, 1.5), cl(c)) for x, c in ((-1.2, cs[2]), (1.2, cs[4]))]
    elif kd == 7:  # the round stone door in front of a black tunnel
        o += [W.arch(1.5, 2.0, .15, M('Tun', '#120a14', 1), (-.5, 3.05, 0)), T.cyl('mw', 1.0, 1.0, .32, (.75, 2.55, 1.0), two('Mill', '#d9b888', '#a88a6a', 2, .9), seg=30, rot=(rad(90), 0, 0)), T.cyl('mh', .16, .16, .36, (.75, 2.54, 1.0), M('Tun', '#120a14', 1), seg=14, rot=(rad(90), 0, 0)), T.cyl('mr', .72, .72, .34, (.75, 2.545, 1.0), two('Mill2', '#c09a70', '#98785a', 2, .9), seg=30, rot=(rad(90), 0, 0)), T.box('gr', (3.6, .5, .08), (.2, 2.55, .02), S)] + moved(candle(.3), (-1.8, 1.8, .0)) + moved(candle(.2), (-1.65, 2.0, .0))
    elif kd == 8:  # weavers
        o += [T.box('lm', (.1, .1, 2.0), (x, 2.3, 1.0), Wd) for x in (-1.75, -.15)] + [T.box('lt', (1.7, .12, .12), (-.95, 2.3, z), Wd) for z in (.25, 1.9)] + [T.box('lw', (1.5, .04, .24), (-.95, 2.28, .42 + k * .24), cl(cs[k % 5])) for k in range(6)] + [T.sphere('wo', .17, (.6 + k * .33, 1.5 + (k % 2) * .4, .16), cl(cs[k % 5]), seg=12, ring=8) for k in range(5)] + [T.tube('cl', [(-.1, 2.9, 2.2), (.9, 2.9, 2.1), (2.1, 2.9, 2.2)], .02, W.M('Rope', '#e8c890', .9))] + [T.box('hg', (.5, .04, 1.1), (.35 + k * .62, 2.88, 1.55), cl(cs[(k + 2) % 5])) for k in range(3)]
    else:          # stairs to the next floor
        o += [T.box('st', (.42, 1.4, .32 * (k + 1)), (-1.9 + k * .40, 2.2, .16 * (k + 1)), S) for k in range(9)] + moved(jar(.6), (1.9, 1.2, 0)) + moved(jar(.42, '#2f8a8a'), (1.35, 1.0, 0)) + [B.rbox('cr', (.6, .5, .45), (-1.6, .9, .22), Wd, None, .03)]
    _P[key] = join(o, key); return _P[key]
def goat_mesh(c='#f2e6d2', horn=True, name='goat'):
    m = M(f'Goat{c}', c, .9); d = M('GoatD', '#3a2a24', .8); o = [B.rbox('b', (.36, .78, .40), (0, 0, .58), m, None, .12), B.rbox('n', (.2, .24, .42), (0, -.42, .82), m, None, .08), B.rbox('h', (.22, .36, .22), (0, -.56, 1.02), m, None, .07), T.box('mz', (.16, .05, .12), (0, -.75, .98), d), B.rbox('t', (.08, .14, .10), (0, .43, .72), m, None, .03)] + [T.box('l', (.1, .1, .42), (sx * .12, sy * .28, .21), m) for sx in (-1, 1) for sy in (-1, 1)] + [T.sphere('e', .025, (sx * .115, -.62, 1.07), d, seg=8, ring=6) for sx in (-1, 1)] + [T.box('er', (.14, .05, .07), (sx * .17, -.46, 1.06), m) for sx in (-1, 1)]
    if horn: o += [T.cyl('hn', .03, .008, .26, (sx * .07, -.42, 1.22), M('Horn', '#8a6a4a', .6), seg=8, rot=(rad(-28), 0, 0)) for sx in (-1, 1)]
    return join(o, name)
def hen_mesh():
    if 'q_hen' in _P: return _P['q_hen']
    w = two('Hen', '#f7efe2', '#e8cfa8', 9, .9); R_ = M('Comb', '#e0281e', .5); Y_ = M('Beak', '#ffb02e', .5); o = [T.sphere('b', .15, (0, 0, .20), w, (.8, 1.15, .85), 16, 12), T.sphere('h', .075, (0, -.15, .37), w, (1, 1, 1.1), 14, 10), T.cyl('n', .085, .06, .16, (0, -.12, .29), w, seg=12, rot=(rad(18), 0, 0)), T.cyl('bk', .022, .002, .06, (0, -.24, .365), Y_, seg=8, rot=(rad(90), 0, 0)), T.sphere('cb', .035, (0, -.15, .455), R_, (.4, 1.3, 1), 10, 8), T.sphere('wt', .022, (0, -.215, .32), R_, (.7, .7, 1.4), 8, 6), T.sphere('tl', .09, (0, .19, .31), M('HenT', '#8a4a2a', .8), (.45, .8, 1.3), 12, 8)] + [T.sphere('wg', .10, (s * .115, .01, .22), w, (.35, 1.1, .75), 12, 8) for s in (-1, 1)] + [T.cyl('lg', .010, .010, .10, (s * .05, 0, .05), Y_, seg=6) for s in (-1, 1)] + [T.box('ft', (.05, .08, .012), (s * .05, -.02, .006), Y_) for s in (-1, 1)] + [T.sphere('ey', .012, (s * .068, -.18, .385), M('GoatD', '#3a2a24', .8), seg=8, ring=6) for s in (-1, 1)]
    _P['q_hen'] = join(o, 'q_hen'); return _P['q_hen']

def cutaway(F, y=18.5, floors=18, cols=6, seed=5):
    """The 18-floor city cut open like a dollhouse: front plane at y, floor 0 at z = 0, going down. Returns the lamp room that goes out at the bottom."""
    r = random.Random(seed); fk = old_folk(F); S = sandstone(); Wd = W.wood(); goats = [goat_mesh(), goat_mesh('#8a5a3a', True, 'goat2'), goat_mesh('#f7f2ea', False, 'sheep')]; last = None; prev = []
    WK = {0: [('stir', 1.0, .55, 180), ('talk', -.3, 1.2, 200)], 1: [('stir', .3, 1.7, 150)], 2: [('pray', -.5, 1.5, 180), ('pray', .5, 1.3, 180), ('pray', .0, .7, 180)], 3: [('stir', -.4, .9, 165), ], 4: [('talk', 1.7, 1.0, -60)], 5: [('jar', .6, 1.3, 60), ('stir', -.6, 1.5, 200)], 6: [('talk', -1.0, 2.35, 0), ('talk', .1, 2.35, 0), ('stir', 1.1, 2.35, 0)], 7: [('dig', -1.0, 1.7, 160), ('talk', 1.7, 1.2, 200)], 8: [('stir', -1.0, 1.5, 180), ('talk', 1.0, 1.0, 40)], 9: [('jar', .0, 1.1, 90)]}
    for k in range(floors):
        z = -k * RH; sh = r.uniform(-1.3, 1.3); dark = max(0.0, (k - 11) / 6.0); pool = [q for q in range(10) if q not in prev]; r.shuffle(pool); prev = []
        for j in range(cols):
            kd = pool[j % len(pool)]; prev = (prev + [kd])[-4:]; x = (j - (cols - 1) / 2) * RW + sh; fl = -1 if r.random() < .5 else 1; o = put(room_mesh(kd, k % 2), (x, y, z), (0, 0, 0), (fl, 1, 1), None, f'rm{k}_{j}'); on = r.choice((1, 1, 1, .85, 1.1)) * (1 - .55 * min(1, dark)); c = r.choice(['#ffd08a', '#ffc070', '#ffb45a', '#ffd9a0', '#ff9a5a']) if kd not in (3, 5) else {3: '#58d8d8', 5: '#ff8fa0'}[kd]
            if k >= 14 and r.random() < .35 + .2 * (k - 14): on = .02
            if k == floors - 1: on = .02
            if k == floors - 1 and j == cols // 2: on = 1.0; c = '#ffc070'; last = o
            o.color = (*[v * on for v in B.lin(c)], 1)
            if on < .1 and k > 15: continue
            for kind, dx, dy, rz in WK[kd]: p = put(r.choice(fk[kind]), (x + dx * fl, y + dy, z), (0, 0, rad(rz * fl)), 1, None, f'ps{k}_{j}')
            if kd == 1:
                for q in range(3): a = put(goats[(q + k) % 3], (x + (-1.5 + q * .8) * fl, y + 1.4 + .3 * (q % 2), z), (0, 0, rad(r.uniform(-60, 60)))); f = 1 - r.uniform(0, 8); [A.key_obj(a, f + i * 5, rot=(4 * (-1) ** i, 0, math.degrees(a.rotation_euler.z) + 6 * (-1) ** (i // 2))) for i in range(int(F / 5) + 3)]
        e = [B.rbox('lg', (cols * RW + 4, 1.25, .24), (0, y - .5, z - .135), two('Lip', '#f0bf80', '#c98a54', .9, .85), None, .05)]; n = 15          # walkway + posts + rope
        for q in range(n): e.append(T.box('ps', (.07, .07, .62), (-13.5 + q * 1.93, y - 1.05, z + .3), Wd))
        e.append(T.tube('rp', [(-13.5 + q * .965, y - 1.05, z + .56 - .10 * (q % 2)) for q in range(29)], .022, W.M('Rope', '#e8c890', .9)))
        for q in range(4): e += moved(jar(r.uniform(.3, .5), r.choice(['#c8703c', '#2f8a8a', '#a8543a'])), (r.uniform(-9, 9), y - .18, z))
        put(join(e, f'Walk{k}'), (0, 0, 0))
        if k < floors - 1:
            for q in range(2): lx = r.uniform(-7, 7) + (q - .5) * 3; put(_P.setdefault('q_lad', join(ladder(RH + .75), 'q_lad')), (lx, y - 1.18, z - RH), (rad(4), 0, 0))
            c = put(r.choice(fk['climb']), (lx, y - 1.42, z), (rad(4), 0, math.pi), 1, None, f'cl{k}'); u = r.choice((-1, 1)); s0 = r.uniform(.38, .52); [A.key_obj(c, f, (lx, y - 1.42, z - RH + RH * (s0 + u * .34 * (f / F)))) for f in (1, F + 3)]; A.linear([c])
        d = 1 if k % 2 else -1; v = r.uniform(.055, .085)
        for q in range(4 if k < 15 else 1):                                                    # walkers on the ledges
            w = put(r.choice(fk['walk'] + fk['jar']), (0, 0, 0), (0, 0, 0), 1, None, f'wk{k}_{q}'); x0 = -8 + q * 4.6 + r.uniform(-1.4, 1.4); yy = y - .72 + .14 * (q % 2); [A.key_obj(w, f, (x0 + d * v * f, yy, z), (0, 0, 90 * d)) for f in (1, F + 3)]; A.linear([w])
    # rock above the first floor, black below the last
    o = [W.slab(cols * RW + 6, 22, S, 3, 1.2, 26, 18, 0)]; o[0].location = (0, y, RH); r = random.Random(3)
    for k in range(26): o.append(chunk(r.uniform(.5, 1.3), k, S, (-14 + k * 1.12, y - .3 - r.uniform(0, .5), RH + r.uniform(.1, .7)), (1.2, .8, .7)))
    for k in range(8): h = r.choice((.9, 1.4, 2.6, 3.6)); o.append(T.cyl('stl', .02, h * .15, h, (r.uniform(-11, 11), y - 1.2 - r.uniform(0, 1.5), RH + 2.4 - h / 2), S, seg=8))
    put(join(o, 'RockTop'), (0, 0, 0)); zl = -(floors - 1) * RH; p = put(fk['talk'][0], (1.15, y - .75, zl), (0, 0, rad(-12)), 1.1, None, 'LastOne'); ll = B.glow('GlowLast', '#ffb84a', 2.4); q = T.sphere('LastLamp', .20, (.62, y - 1.30, zl + 1.05), ll, (1, 1, 1.25), 16, 12); H['last'] = W.light('LastL', (.62, y - 1.7, zl + 1.1), 500, '#ffb050', .3); hm = V.mk('GlowHalo'); hm.p.inputs['Alpha'].default_value = 0; lw = hm.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; em = hm.N.new('ShaderNodeEmission'); em.name = 'Emission'; em.inputs['Color'].default_value = (*B.lin('#ff9a3a'), 1); em.inputs['Strength'].default_value = T.gain() * 1.2; tr = hm.N.new('ShaderNodeBsdfTransparent'); mx = hm.N.new('ShaderNodeMixShader'); hm.L.new(hm.math('MULTIPLY', hm.math('POWER', hm.rng(lw.outputs['Facing'], .95, .0), 6.0), .22), mx.inputs[0]); hm.L.new(tr.outputs[0], mx.inputs[1]); hm.L.new(em.outputs[0], mx.inputs[2]); hm.L.new(mx.outputs[0], hm.N['Material Output'].inputs['Surface']); hm.N.remove(hm.p); hq = T.sphere('Halo', 1.7, (.62, y - 1.35, zl + 1.05), hm.m, (1, 1, 1), 24, 16); hq.visible_shadow = False
    T.box('Abyss', (60, .5, 60), (0, y + 2, -floors * RH - 30), M('AbyssD', '#070a1a', 1)); return last
def depth_dark(z0, z1, c='#070b20', skip=('Win', 'Glow', 'Lan', 'Fire'), mx=.93):
    """Everything below z0 sinks into the dark, black-blue at z1 (lamps in `skip` stay bright)."""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name.startswith(skip): continue
        out = m.node_tree.nodes.get('Material Output')
        if not out or not out.inputs['Surface'].links: continue
        g = V.NT(m); s = out.inputs['Surface'].links[0].from_socket; em = g.N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin(c), 1); em.inputs['Strength'].default_value = T.gain() * .8; x = g.N.new('ShaderNodeMixShader'); g.L.new(g.rng(g.xyz(g.g.outputs['Position'])['Z'], z0, z1, 0, mx), x.inputs[0]); g.L.new(s, x.inputs[1]); g.L.new(em.outputs[0], x.inputs[2]); g.L.new(x.outputs[0], out.inputs['Surface'])

def stone_wall(x0=-2.8, x1=2.8, h=2.9, hole=(.62, 1.12, 1.18, 1.28), seed=2, t=.34):
    """Old wall of rough fitted stones in the plane y = 0. hole = (x, z, half w, half h) -> w['loose'] stones that can fall (for W.burst)."""
    r = random.Random(seed); nx, nz = 10, 6; m = [two(f'Fst{k}', *c, 2.4, .9) for k, c in enumerate((('#d9a468', '#b07a4c'), ('#c08a5c', '#946044'), ('#e8bc84', '#c08c58'), ('#a87058', '#805048')))]; g = [[Vector((x0 + (x1 - x0) * i / nx + (r.uniform(-.11, .11) if 0 < i < nx else 0) + (.12 if j % 2 else -.12) * (0 < i < nx), 0, h * j / nz + (r.uniform(-.08, .08) if 0 < j < nz else 0))) for i in range(nx + 1)] for j in range(nz + 1)]; L, st = [], []
    for j in range(nz):
        for i in range(nx):
            q = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]; c = sum(q, Vector()) / 4; bm = bmesh.new(); d = t / 2 + r.uniform(-.02, .05); a = [bm.verts.new((p - c) * .955 + Vector((0, -d, 0))) for p in q]; b = [bm.verts.new((p - c) * .955 + Vector((0, d, 0))) for p in q]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4])) for k in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.045, segments=2, affect='EDGES', profile=.6); [setattr(f, 'smooth', True) for f in bm.faces]; o = T.mesh_obj(f'fs{i}_{j}', bm, r.choice(m)); o.location = c
            if ((c.x - hole[0]) / hole[2]) ** 2 + ((c.z - hole[1]) / hole[3]) ** 2 < 1: L.append((o, c.copy()))
            else: st.append(o)
    w = dict(static=put(join(st, 'OldWall'), (0, 0, 0)), loose=L, cr=1); mo = M('ClayM', '#7a5040', .95); bm = bmesh.new(); s = .1
    for i in range(int((x1 - x0) / s)):
        for j in range(int(h / s)):
            x, z = x0 + (i + .5) * s, (j + .5) * s
            if ((x - hole[0]) / (hole[2] + .28)) ** 2 + ((z - hole[1]) / (hole[3] + .22)) ** 2 >= 1: bm.faces.new([bm.verts.new((x + a * s / 2, 0, z + b * s / 2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); o = T.mesh_obj('ClayS', bm, mo); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = t * .72; q.offset = 0; bm = bmesh.new(); bm.faces.new([bm.verts.new((hole[0] + math.cos(k * math.tau / 28) * (hole[2] + .3), 0, max(0, hole[1] + math.sin(k * math.tau / 28) * (hole[3] + .22)))) for k in range(28)]); o = T.mesh_obj('ClayP', bm, mo); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = t * .6; q.offset = 0; w['plug'] = o
    for k in range(34): a, q = r.uniform(0, 6.28), r.random() ** .5; s = r.uniform(.04, .10); p = Vector((hole[0] + math.cos(a) * q * hole[2] * .8, .02, hole[1] + math.sin(a) * q * hole[3] * .8)); L.append((put(_P.setdefault(f'q_cr{k % 4}', join([chunk(1, k % 4, m[k % 4], sub=2)], f'q_cr{k % 4}')), p, s=s, name=f'cr{k}'), p))
    return w
def cellar():
    """Small stone cellar under a village house, y -6.4..0, x -2.7..2.7: carved rock, shelf, jars, sacks, straw, a stool."""
    S = sandstone('CelS'); Wd = W.wood(); r = random.Random(8); fl = T.box('f', (5.8, 6.9, .16), (0, -2.9, -.08), None)
    g = V.mk('CelF'); P = g.g.outputs['Position']; vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.7; g.L.new(P, vo.inputs['Vector']); vc = g.N.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value = 1.7; g.L.new(P, vc.inputs['Vector']); se = g.N.new('ShaderNodeSeparateColor'); g.L.new(vc.outputs['Color'], se.inputs[0]); c = g.ramp(se.outputs[0], [(0, '#a8704c'), (.4, '#c89060'), (.7, '#8f5f50'), (1, '#d8a870')]); c = g.mix(g.rng(vo.outputs['Distance'], .07, .02), c, '#4a2c2a'); c = g.mix(g.rng(g.noise(P, 4, 4), .4, .7, 0, .4), c, '#6a4038'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .8; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = .05; g.L.new(g.rng(vo.outputs['Distance'], 0, .1), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); fl.data.materials.append(g.m)
    o = []
    for sx in (-1, 1): q = W.slab(6.9, 2.9, S, 4 + sx, .35, 16, 9, 0); q.location = (sx * 2.7, -2.95, 0); q.rotation_euler = (0, 0, rad(90 * sx) * -1); o.append(q)
    bm = bmesh.new(); gr = [[bm.verts.new((-2.9 + 5.8 * i / 14, -6.4 + 6.6 * j / 16, 2.78 + .16 * noise.noise(Vector((i * .7, j * .6, 5))) - .10 * (abs(i - 7) / 7) ** 2)) for i in range(15)] for j in range(17)]; [bm.faces.new((gr[j][i], gr[j][i + 1], gr[j + 1][i + 1], gr[j + 1][i])) for j in range(16) for i in range(14)]; o.append(T.mesh_obj('ce', bm, S, smooth=True)); o += [B.rbox('bm', (5.8, .22, .24), (0, y, 2.62), Wd, None, .03) for y in (-1.2, -3.0, -4.8)]; w = put(join(o, 'CellarW'), (0, 0, 0)); W.camera_only(w)
    p = [T.box('sh', (.42, 2.3, .07), (-2.42, -2.2, z), Wd) for z in (1.0, 1.6)] + [T.box('sp', (.40, .07, 1.7), (-2.42, -2.2 + s * 1.1, .85), Wd) for s in (-1, 1)]
    for z in (1.035, 1.635):
        for k in range(5): p += moved(jar(r.uniform(.26, .36), r.choice(['#c8703c', '#2f8a8a', '#d9a03a', '#a8443a'])), (-2.4, -3.1 + k * .45, z), k)
    for x, y, s, c in ((1.95, -1.0, .78, '#c8703c'), (2.2, -1.75, .62, '#a8543a'), (1.72, -.52, .45, '#2f8a8a'), (-2.1, -.65, .85, '#c8703c'), (1.92, -3.0, .52, '#d98a4a')): p += moved(jar(s, c), (x, y, 0), x)
    p += [B.rbox('sk', (.7, .55, .5), (2.2, -2.45 , .25), two('Sack', '#d8b888', '#b8905a', 6, .95), None, .2), B.rbox('sk', (.6, .5, .45), (2.25, -2.4, .70), two('Sack', '#d8b888', '#b8905a', 6, .95), None, .18)]
    for k in range(3): p += moved(garlic() if k % 2 == 0 else chili(), (-1.9 + k * .32, -1.2, 2.5), k)
    p += moved(garlic(), (1.7, -1.2, 2.5)) + moved(chili(), (1.95, -1.2, 2.5)) + moved(chili(), (.72, -3.0, 2.5), 1) + moved(garlic(), (1.55, -3.0, 2.5), 2)
    H_ = M('Straw', '#f0c860', .9)
    for k in range(80): x, y = r.uniform(-2.4, 2.4), r.uniform(-5.2, -.4); p.append(T.box('stw', (.012, r.uniform(.12, .26), .010), (x, y, .008), H_, rot=(0, 0, r.uniform(0, 3))))
    put(join(p, 'CellarP'), (0, 0, 0))
def oil_lamp(power=120.0):
    """Little brass oil lamp with a glass chimney (origin = its base). Returns (empty, light)."""
    e = B.empty('OilLamp'); o = [T.cyl('b', .085, .075, .03, (0, 0, .015), W.Br(), seg=20), T.sphere('t', .075, (0, 0, .075), W.Br(), (1, 1, .75), 18, 12), T.cyl('c', .045, .05, .03, (0, 0, .135), W.Br(), seg=16), T.tube('hd', [(.07 + math.sin(t) * .06, 0, .075 + math.cos(t) * .05) for t in [math.pi * j / 8 for j in range(9)]], .009, W.Br()), T.sphere('g', .052, (0, 0, .215), B.glow('LampGl', '#ffcf7a', 1.7), (1, 1, 1.45), 18, 12), T.cyl('gt', .03, .026, .06, (0, 0, .30), B.glow('LampGl2', '#ffb45a', .9), seg=14)]; put(join(o, 'OilLampM'), (0, 0, 0), parent=e); return e, W.light('OilL', (0, 0, .26), power, '#ffb45a', .07, e)
def man63():
    """1963: white shirt, brown vest, grey flat cap, big moustache."""
    c = B.Blocky('Man', 1.76, shirt='#f7f1e2', pants='#4f5a78', skin='#e3b083', shoes='#4a2f22', sleeves='#f7f1e2', hair='#6a4a34', hair_style='short', hat=('cap', '#8f8078')); U = c.U; Vs = two('Vest', '#9a5a34', '#7a4228', 6, .85); Bk = M('Mous', '#2a1a12', .8)
    for o in c.head.children_recursive:                                                        # cap sits higher so the brim never cuts the eyes
        if o.name.startswith('Man.cap'): o.location.z += .10 * U; o.scale.z *= 1.15
        if o.name.startswith('Man.brim'): o.location.z += .22 * U; o.scale.y = .8
    B.rbox('mv_b', (2.08 * U, .30 * U, 1.75 * U), (0, .40 * U, 1.08 * U), Vs, c.pelvis, .08 * U)
    for s in (-1, 1): B.rbox(f'mv_f{s}', (.74 * U, .94 * U, 1.75 * U), (s * .68 * U, -.08 * U, 1.08 * U), Vs, c.pelvis, .08 * U); B.rbox(f'ms{s}', (.34 * U, .12 * U, .13 * U), (s * .17 * U, -.69 * U, .50 * U), Bk, c.head, .05 * U, rot=(0, rad(14 * s), 0)); B.rbox(f'sr{s}', (1.0 * U, 1.0 * U, .16 * U), (0, 0, -.52 * U), M('SlvR', '#e8dcc0', .7), c.el['L' if s > 0 else 'R'], .05 * U)
    B.rbox('blt', (2.06 * U, 1.06 * U, .2 * U), (0, 0, .08 * U), M('Belt', '#3a241a', .6), c.pelvis, .04 * U); return c
def soft_dust(f0, loc, F=60, n=14, c=('#e8c090', '#c99a70'), reach=1.6, size=.28, seed=4, up=.25, alpha=.55, dirv=(0, 0, 0)):
    """Rolling dust made of soft see-through puffs."""
    r = random.Random(seed)
    for k in range(n):
        an = r.uniform(0, 6.28); el = r.uniform(-.2, .9); d = Vector((math.cos(an) * math.cos(el), math.sin(an) * .6, math.sin(el) * .6 + up)) * reach * r.uniform(.4, 1) + Vector(dirv) * r.uniform(.4, 1); p = Vector(loc) + Vector((r.uniform(-.3, .3) * reach * .5, 0, r.uniform(-.3, .3) * reach * .5)); o = put(soft_puff(k), p, (0, 0, r.uniform(0, 6)), .001, None, f'sd{seed}_{k}'); o.visible_shadow = False; o.color = (*B.lin(c[k % len(c)]), alpha); s = size * r.uniform(.6, 1.15); g = r.uniform(0, 1.5)
        for q, t_, kk in ((-.5, 0, .001), (.8, .28, .7), (3, .62, 1), (7, .88, .95), (12, 1, .001)): A.key_obj(o, f0 + g + q, p + d * t_, None, max(.001, s * kk))
