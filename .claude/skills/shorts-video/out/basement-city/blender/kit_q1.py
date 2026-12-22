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
