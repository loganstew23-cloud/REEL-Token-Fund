"""Helpers for shots 05, 06, 07 of Lost Things.   import kit_q2 as Q
Q.keyp(c, f, loc, rz, pose, expr, L=, R=, G=, **over)  one key: pose, soles on the ground, feet kept straight under a twisting body, hands put by IK on L / R (Vector = world point, tuple = body space in U, function = called after the pose)
Q.arm(c, side, target)  IK of one arm (shoulder + elbow) | Q.loc(c, p) point in the pelvis space of c (units U) -> world
Q.husband() Mr. Cole: old brown travel suit, moustache, suitcase; .hat_on (on the head), .hat_in (in the right hand), .case
Q.heap(loc, R, h, n) kerb heap of lost things | Q.open_porch() Mrs. Cole's house without its porch rail | Q.key_mat(o, f, matrix)
"""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
import world as W
from world import T, B, BT, A, M, rad, two, put, sm, lz
def basis(o): return o.matrix_basis
def pel(c): return basis(c.root) @ basis(c.pelvis)
def loc(c, p): return pel(c) @ (Vector(p) * c.U)
def _hand(p, sx, h, k=1.0):
    a, o, w, b = p; s = Euler((-a, -sx * o, sx * w), 'XYZ').to_matrix(); return s @ Vector((0, -math.sin(b) * h, -.75 * k - math.cos(b) * h))
def arm(c, side, target, pref=(35, 8, 0, 60), h=.95, stiff=.05, keep=True):
    """Put the fist centre of that arm on a world point; pref = (fwd, out, twist, bend) degrees it likes. Remembers the last answer, so moving hands stay smooth."""
    sx = 1 if side == 'L' else -1; mem = c.__dict__.setdefault('_ik', {}); t = np.array((pel(c).inverted() @ Vector(target)) / c.U - Vector((sx * 1.5, 0, 1.75))); kk = getattr(c, 'armk', {}).get(side, 1.0); h = h * kk; far = float(np.linalg.norm(t)); mx = (.75 * kk + h) * .985; t = t * min(1.0, mx / max(far, 1e-6)); pr = np.array([rad(x) for x in pref]); x = np.array(mem.get(side, pr)) if keep else pr.copy(); lo, hi = np.radians([-60, -75, -80, 2]), np.radians([190, 160, 80, 150])
    def res(x, k): return np.concatenate([np.array(_hand(x, sx, h, kk)) - t, k * (x - pr) * np.array([.6, 1, 1, .6])])
    for i in range(34):
        k = stiff if i < 22 else stiff * .12; r = res(x, k); J = np.array([(res(x + d, k) - r) / 1e-4 for d in np.eye(4) * 1e-4]).T; st = np.linalg.solve(J.T @ J + np.eye(4) * 2e-3, -J.T @ r); x = np.clip(x + np.clip(st, -.35, .35), lo, hi)
    mem[side] = x; a, o, w, b = x; c.sh[side].rotation_euler = (-a, -sx * o, sx * w); c.el[side].rotation_euler = (-b, 0, 0); return float(np.linalg.norm(res(x, 0)[:3]) * c.U) + max(0, far - mx) * c.U
def stretch(c, side, k):
    """Longer arm (cartoon hug): both parts k times as long, IK knows it."""
    for o in c.sh[side].children:
        if o is c.el[side]: o.location.z *= k; o.scale.z = k
        else: o.scale.z *= k; o.location.z *= k
    c.__dict__.setdefault('armk', {})[side] = k
def sole(c):
    P = pel(c); z = 1e9
    for s in 'LR':
        m = P @ basis(c.hip[s]) @ basis(c.kn[s])
        for y in (-.6, -.06, .48): z = min(z, (m @ (Vector((0, y, -1)) * c.U)).z)
    return z
def keyp(c, f, at, rz, pose='stand', expr=None, L=None, R=None, ground=None, sit=False, prefL=(35, 8, 0, 60), prefR=(35, 8, 0, 60), **over):
    c.root.location = at; c.root.rotation_euler = (0, 0, rad(rz)); d = dict(B.POSES[pose]); d.update(over); b = tuple(d.get('body', (0, 0, 0))) + (0, 0, 0)
    if not sit:                                                          # legs stay upright and straight under a leaning, twisting body
        ll, rl = d.get('ll', (0, 0)), d.get('rl', (0, 0)); d['ll'], d['rl'] = (ll[0] + b[0], ll[1] - b[2]), (rl[0] + b[0], rl[1] + b[2])
    c.pose(**d)
    for s in 'LR': c.hip[s].rotation_euler.z = rad(-b[1])
    if not sit:
        c.pelvis.location.z += (at[2] if ground is None else ground) - sole(c)
    m = [arm(c, s, t if isinstance(t, Vector) else loc(c, t) if isinstance(t, tuple) else t(), p) for s, t, p in (('L', L, prefL), ('R', R, prefR)) if t is not None]; c.key(f)
    if expr: c.face(f, expr)
    return max(m) if m else 0
def elbow_w(c, side): return pel(c) @ basis(c.sh[side]) @ basis(c.el[side])
def head_w(c): return pel(c) @ basis(c.neck)
def key_mat(o, f, m, s=None):
    """Key a world matrix (rotation without flips). s = scale, None = leave."""
    o.location = m.translation; o.rotation_euler = m.to_3x3().normalized().to_euler('XYZ', o.rotation_euler); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def look_m(p, y, z=(0, 0, 1)):
    """World matrix at p whose +Y axis points along y and whose +Z is close to z."""
    y = Vector(y).normalized(); x = y.cross(Vector(z)).normalized(); z = x.cross(y); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = Vector(p); return m
def heap(at, R=1.6, h=1.1, n=70, s=1.15, seed=1, kinds=None):
    """Loose heap of lost things (only things, stacked on a hidden mound)."""
    r = random.Random(seed); x0, y0 = at[:2]; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1); o = T.mesh_obj('HeapK', bm, W._heap_mat(), True); o.location = (x0, y0, lz(y0)); o.scale = (R * .80, R * .80, h * .80)
    for _ in range(n):
        a, q = r.uniform(0, math.tau), math.sin(r.uniform(.12, 1) ** .8 * math.pi / 2) * r.choice((1, 1, 1, 1.12)); x, y = x0 + R * q * math.cos(a), y0 + R * q * math.sin(a); kd = r.choice(kinds or [k for k in W.BIG if k not in ('bike', 'kite')]); W.item(kd, (x, y, lz(y) + h * math.sqrt(max(0, 1 - q * q)) * .88), (r.uniform(-40, 40), r.uniform(-40, 40), r.uniform(0, 360)), s * W.ENL.get(kd, 1) * r.uniform(.8, 1.15), r.randrange(9))
def open_porch(k=1, x=-8, y=7.8, side=-1):
    """Row house k without its porch rail and middle post, so the porch can be seen into."""
    me = W.house_mesh(k).copy() if not isinstance(W.house_mesh(k), bpy.types.Object) else W.house_mesh(k).data.copy(); bm = bmesh.new(); bm.from_mesh(me); kill = []
    bm.verts.ensure_lookup_table(); done = set()
    for v0 in list(bm.verts):
        if v0 in done: continue
        isl, st = {v0}, [v0]
        while st:
            for e in st.pop().link_edges:
                for q in e.verts:
                    if q not in isl: isl.add(q); st.append(q)
        done |= isl
        if all(-.95 < q.co.x < 3.40 and -2.12 < q.co.y < -1.8 and .7 < q.co.z < 3.66 for q in isl): kill.extend(isl)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('ColeHouse', me); T.link(o); o.location = (x, y, lz(y)); o.rotation_euler = (0, 0, rad(90 if side < 0 else -90)); return o
# ------------------------------------------------------------------------------------------------ Mr. Cole
def _hat(U, n):
    e = B.empty(n); H_, Bd = two('HatFelt', '#7a4a26', '#8a5830', 6, .95), M('HatBand', '#d8483a', .7); r = .66 * U
    for o in (T.cyl('hb', r * 1.85, r * 1.85, .06 * U, (0, 0, .03 * U), H_, seg=40), T.cyl('hc', r * 1.30, r * 1.12, .62 * U, (0, 0, .36 * U), H_, seg=36), T.cyl('hd', r * 1.33, r * 1.29, .16 * U, (0, 0, .15 * U), Bd, seg=36), T.cyl('hi', r * 1.15, r * 1.15, .02 * U, (0, 0, -.005 * U), M('HatIn', '#4a2a1a', .9), seg=30)): o.parent = e
    f = T.box('fe', (.05 * U, .30 * U, .55 * U), (r * 1.34, .05 * U, .40 * U), M('Feather', '#33c6d0', .8), rot=(rad(18), rad(8), 0)); f.parent = e; return e
def husband(name='husb', h=1.80):
    c = B.Blocky(name, h, shirt='#a06a34', sleeves='#a06a34', accent='#fff0cc', pants='#7a4a28', skin='#f0bf95', shoes='#4a2a1c', hair='#e8e2d6', hair_style='short', eyes='#3f8fd8', outfit='jacket'); U = c.U
    Hr = M('Mous', '#f4efe4', .9); Tie = M('HubTie', '#e0402f', .7); ch = M('HubPocket', '#33c6d0', .8)
    for s in (-1, 1):                                                     # big curled moustache
        T.tube(f'{name}mo{s}', [(s * .02 * U, -.735 * U, .475 * U), (s * .16 * U, -.745 * U, .455 * U), (s * .32 * U, -.68 * U, .435 * U), (s * .44 * U, -.60 * U, .50 * U), (s * .47 * U, -.57 * U, .60 * U)], .068 * U, Hr).parent = c.head
        T.sphere(f'{name}mb{s}', .12 * U, (s * .13 * U, -.72 * U, .465 * U), Hr, (1.25, .6, .8), 14, 9).parent = c.head
    B.rbox(name + 'tie', (.26 * U, .07 * U, .95 * U), (0, -.56 * U, 1.30 * U), Tie, c.pelvis, .03 * U); B.rbox(name + 'kn', (.32 * U, .12 * U, .20 * U), (0, -.58 * U, 1.80 * U), Tie, c.pelvis, .04 * U); B.rbox(name + 'hk', (.34 * U, .06 * U, .18 * U), (.55 * U, -.555 * U, 1.45 * U), ch, c.pelvis, .03 * U)
    for x, z, k in ((-.62, .45, 0), (.70, .75, 1)): B.rbox(f'{name}pt{k}', (.36 * U, .05 * U, .34 * U), (x * U, -.53 * U, z * U), M(f'Patch{k}', ('#d89a4a', '#c8743a')[k], .9), c.pelvis, .03 * U, (0, rad(8), 0))   # he has been gone a while: patches
    c.hat_on = _hat(U, name + 'hat'); c.hat_on.parent = c.head; c.hat_on.location = (0, .02 * U, 1.06 * U); c.hat_on.rotation_euler = (rad(-6), 0, 0)
    c.hat_in = _hat(U, name + 'hat2')
    e = c.case = B.empty(name + 'case'); W.item('case', (0, 0, 0), k=1, parent=e)
    for j, (x, z, q) in enumerate(((-.05, .12, 5), (.08, .30, 3), (.24, .14, 7), (-.25, .30, 4))): [T.cyl('stk', .055, .055, .006, (x, y, z), M(f'Stick{q}', W.COL[q], .5), seg=20, rot=(rad(90), 0, 0)).__setattr__('parent', e) for y in (-.112, .112)]
    return c
def hold_case(c, side='L', s=.95, le=45):
    """Suitcase hanging straight down from a fist whose elbow stays bent by le."""
    R = Matrix.Rotation(rad(le), 3, 'X'); c.case.parent = c.el[side]; c.case.location = Vector((0, 0, -.98 * c.U)) + R @ Vector((0, 0, -.46 * s)); c.case.rotation_euler = (R @ Matrix.Rotation(rad(90), 3, 'Z')).to_euler(); c.case.scale = (s,) * 3
def brolly(k, s=1.0):
    """Closed umbrella along Y: hook at +Y, tip at -Y, cloth thin at the tip and gathered by a strap near the handle."""
    def mk_():
        c, c2, Mt, Wd = W._c(k), W._c(k + 3), M('LostSteel', '#d8e0ea', .25, .8), W.N.wood('LostWood', '#c08048', '#d89a5a'); X = (rad(-90), 0, 0)
        return [T.cyl('a', .012, .060, .56, (0, -.06, .05), c, seg=10, rot=X), T.cyl('a2', .060, .030, .05, (0, .245, .05), c, seg=10, rot=X), T.cyl('st', .054, .058, .035, (0, .12, .05), c2, seg=10, rot=X), T.cyl('t', .007, .007, .92, (0, .02, .05), Mt, seg=6, rot=X), T.tube('h', [(0, .42, .05), (0, .53, .05), (.03, .585, .05), (.08, .58, .05), (.10, .52, .05)], .016, Wd)]
    return put(W._once(f'P_brolly{k}', mk_), (0, 0, 0), (0, 0, 0), s)
def vis(o, f, on):
    for q in [o] + list(o.children_recursive): q.hide_render = not on; q.keyframe_insert('hide_render', frame=f)
def render(s, mode, KEYF, file):
    """A.render_block, plus half frames ('10.5') and lists ('3,8,10.5') in one process (A.render_block takes whole frames only)."""
    if ',' not in mode and '.' not in mode: return A.render_block(s, mode, KEYF, file)
    D = os.path.dirname(os.path.dirname(os.path.abspath(file))); NN = os.path.basename(file)[4:6]; c = s.cycles; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = c.transmission_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; s.render.use_persistent_data = True
    for q in mode.strip(',').split(','):
        f = float(q); s.frame_set(int(f), subframe=f % 1); T.render(os.path.join(D, 'renders', 'tmp', f'shot{NN}-s{f:05.1f}.jpg'))
def birds(F, at, R=20, n=8, s=2.4, seed=2):
    """Small dark-blue birds circling round a point: body + two flapping wings (s = half wing span)."""
    r = random.Random(seed); Mb = B.glow('BirdB', '#fff4e6', .9); Mw = B.glow('BirdW', '#ffffff', .85)
    for i in range(n):
        e = B.empty(f'bird{i}'); b = T.sphere('bb', s * .22, (0, 0, 0), Mb, (.7, 2.2, .7), 10, 7); b.parent = e; ws = []
        for q in (-1, 1): bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, -.35 * s, 0), (0, .30 * s, 0), (q * s * .55, .20 * s, .05 * s), (q * s, .32 * s, 0), (q * s * .55, -.28 * s, .05 * s))]; bm.faces.new(v[:5] if q > 0 else v[:5][::-1]); w = T.mesh_obj('bw', bm, Mw); w.parent = e; ws.append((q, w))
        a0, R_, z0, w_ = i * math.tau / n + r.uniform(-.2, .2), R * r.uniform(.8, 1.2), r.uniform(-5, 6), r.uniform(.045, .06); ph = r.uniform(0, 6)
        for k in range(-2, 2 * F + 8):
            f = k / 2; an = a0 + w_ * f; e.location = Vector(at) + Vector((R_ * math.cos(an), .5 * R_ * math.sin(an), z0 + 1.5 * math.sin(f * .2 + ph))); e.rotation_euler = (0, rad(-14), an + math.pi); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
            for q, w in ws: w.rotation_euler = (0, -q * rad(38 * math.sin(f * 1.5 + ph)), 0); w.keyframe_insert('rotation_euler', frame=f)
def mountain(snow=True):
    """The finished mountain of lost things behind the lane, as shot 06 leaves it: snow on, two small clouds, birds not included."""
    TOP = Vector((0, 112, 4)); p = W.pile(tuple(TOP), 52, 80, n=1500, s=6.5, face=-90); p['cap'].location.z += 1.2
    me = p['fill'].data; near = min(me.vertices, key=lambda v: (v.co.x + 11.5) ** 2 + (v.co.y + 15) ** 2); n = near.normal.copy(); n = n if n.z > 0 else -n
    cm = look_m(TOP + near.co + n * .8, n.cross(Vector((.90, 0, .42))), n); c = W.hair_clip((0, 0, 0), (0, 0, 0), 13.5); c.location = cm.translation; c.rotation_euler = cm.to_euler(); x = cm.to_3x3().col[0].normalized()
    for o in list(p['items']):
        d = o.location - cm.translation
        if (d - x * max(-6, min(6, d.dot(x)))).length < 6.2: p['items'].remove(o); bpy.data.objects.remove(o)
    B.cloud('hug', TOP + Vector((15, -20, 80 * .66)), 11.0, 5, 9); B.cloud('hug2', TOP + Vector((-19, -8, 64)), 7.0, 8, 7); p['clip'] = c; return p
def barrow(seed=5):
    """Wheelbarrow full of lost things: origin on the ground under the grips; nose to +Y after barrow_key. Grips at y +.30, x +-.34, z .66 (standing)."""
    root = B.empty('barrow'); tilt = B.empty('barrowT', (0, 1.55, .20), root); G, Wd, Bk, Mt = M('BarG', '#2fb58a', .4), W.N.wood('LostWood', '#c08048', '#d89a5a'), M('LostBlack', '#2c2838', .4), M('LostSteel', '#d8e0ea', .25, .8); P = lambda y, z: (y - 1.55, z - .20)
    bm = bmesh.new(); lo = [bm.verts.new((x, *P(y, .42))) for x, y in ((-.24, .72), (.24, .72), (.20, 1.25), (-.20, 1.25))]; hi = [bm.verts.new((x, *P(y, .78))) for x, y in ((-.40, .55), (.40, .55), (.36, 1.55), (-.36, 1.55))]; bm.faces.new(lo[::-1]); [bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i])) for i in range(4)]; bm.faces.new(hi); T.mesh_obj('tray', bm, G).parent = tilt
    for q in (-1, 1):
        a, b = Vector((q * .34, *P(.18, .66))), Vector((q * .07, *P(1.55, .22))); T.tube('hd', [a, b], .026, Wd).parent = tilt; T.tube('gr', [a, a.lerp(b, .18)], .036, M('GripR', '#ff4f5e', .6)).parent = tilt; T.tube('lg', [Vector((q * .24, *P(.72, .5))), Vector((q * .24, *P(.66, .02)))], .022, Mt).parent = tilt
    wh = B.empty('barW', (0, 0, 0), tilt); T.cyl('w', .20, .20, .09, (0, 0, 0), Bk, seg=24, rot=(0, rad(90), 0)).parent = wh; T.cyl('w2', .11, .11, .10, (0, 0, 0), M('BarY', '#ffd23f', .5), seg=6, rot=(0, rad(90), 0)).parent = wh; r = random.Random(seed)
    for i, (kd, x, y, z, rx, rz, s_, k) in enumerate((('case', -.12, .80, .74, 12, 20, .9, 0), ('teddy', .16, 1.05, .80, -10, 200, 1.5, 0), ('ball', -.16, 1.25, .84, 0, 0, 1.4, 1), ('umbrella', .10, .95, 1.02, 30, 40, 1.0, 5), ('boot', .22, .72, .78, 40, 100, 1.4, 3), ('duck', -.02, .98, 1.12, 0, 160, 1.6, 0), ('clock', .20, 1.40, .84, 60, 0, 1.4, 6), ('sock', -.30, 1.02, .82, 20, 70, 2.0, 1), ('hat', -.10, .62, .98, 15, 0, 1.4, 6), ('book', .02, 1.42, .78, 30, 30, 1.6, 4))): W.item(kd, (x, *P(y, z)), (rx, 0, rz), s_, k, tilt)
    return dict(root=root, tilt=tilt, wheel=wh)
def barrow_key(b, f, at, up, dist, rz=0):
    """up 0 = standing on its legs, 1 = lifted by the grips; dist = metres rolled."""
    b['root'].location = at; b['root'].rotation_euler = (0, 0, rad(rz)); b['tilt'].rotation_euler = (rad(-6.0 * up), 0, 0); b['wheel'].rotation_euler = (-dist / .20, 0, 0)
    for o in b.values(): o.keyframe_insert('rotation_euler', frame=f)
    b['root'].keyframe_insert('location', frame=f)
