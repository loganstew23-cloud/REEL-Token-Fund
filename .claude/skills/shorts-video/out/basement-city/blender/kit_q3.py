"""Quarter 3 kit (shots 08-10) for basement-city: exact hand + foot solving (stairs too), the endless hall of MY front doors,
the giant well with its screw-symmetric spiral stair and lamps that switch on by index (one key = hundreds of lamps), boot prints.   import kit_q3 as Q"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W
T, B, A, BT, M = W.T, W.B, W.A, W.BT, W.M; rad = math.radians; two, join, put, light, mk = W.two, W.join, W.put, W.light, W.mk
MX = lambda loc, rot: Matrix.LocRotScale(Vector(loc), Euler(rot), None)
SOLE = 1.016          # boot sole bottom below the knee, in U

# ------------------------------------------------------------------ poses with hands + feet exactly placed (pure maths, no depsgraph)
def _root(c): return MX(c.root.location, c.root.rotation_euler)
def _pel(c): return _root(c) @ MX(c.pelvis.location, c.pelvis.rotation_euler)
def hand(c, sd, a, bend):
    U = c.U; sx = 1 if sd == 'L' else -1; a = tuple(a) + (0,) * (3 - len(a))
    return _pel(c) @ MX(c.sh[sd].location, (rad(-a[0]), rad(-sx * a[1]), rad(sx * a[2]))) @ MX((0, 0, -.75 * U), (rad(-bend), 0, 0)) @ Vector((0, 0, -.9 * U))
def solve_arm(c, sd, tgt, prefer=None):
    tgt = Vector(tgt); best = None; p = prefer or (70, 5, 30); cost = lambda f, o, b: (hand(c, sd, (f, o), b) - tgt).length + .0004 * (abs(f - p[0]) + abs(o - p[1]) + abs(b - p[2]))
    for b in range(0, 131, 10):
        for o in range(-50, 121, 10):
            for f in range(-30, 181, 10):
                m = cost(f, o, b)
                if best is None or m < best[0]: best = (m, f, o, b)
    st = 5.0
    while st > .3:
        m, f, o, b = best; q = best
        for df, do, db in ((st, 0, 0), (-st, 0, 0), (0, st, 0), (0, -st, 0), (0, 0, st), (0, 0, -st)):
            if 0 <= b + db <= 140:
                n = cost(f + df, o + do, b + db)
                if n < q[0]: q = (n, f + df, o + do, b + db)
        if q is best: st /= 2
        best = q
    m, f, o, b = best; return (hand(c, sd, (f, o), b) - tgt).length, (f, o, 0), b
def soles(c):
    U = c.U; z = 1e9
    for sd in 'LR':
        m = _pel(c) @ MX(c.hip[sd].location, c.hip[sd].rotation_euler) @ MX((0, 0, -U), c.kn[sd].rotation_euler)
        for y in (-.63, .5): z = min(z, (m @ Vector((0, y * U, -SOLE * U))).z)
    return z
def leg_ik(c, sd, tgt):
    """Hip + knee so the middle of the boot sole sits on world point tgt (y, z of the leg plane)."""
    U = c.U; v = _pel(c).inverted() @ Vector(tgt) - c.hip[sd].location; y, z = v.y, v.z; L1, L2 = U, SOLE * U; d = min(math.hypot(y, z), (L1 + L2) * .9995)
    k = math.pi - math.acos(max(-1, min(1, (L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)))); be = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    ph = math.atan2(y, -z) - be; c.hip[sd].rotation_euler = (ph, 0, 0); c.kn[sd].rotation_euler = (k, 0, 0)
def act(c, f, loc, rz, pose='stand', expr=None, L=None, R=None, up=0.0, FL=None, FR=None, dip=0.0, keep=True, **ov):
    """One key. L / R = world points for the hands. FL / FR = world points for the soles (stairs, steps, lunges); without them the soles sit on loc z.
    dip lowers the hips (m, only with FL / FR). The body lean never tilts the legs."""
    d = dict(B.POSES[pose]); d.update(ov); lean = (tuple(d.get('body', (0, 0, 0))) + (0, 0))[0]
    if keep and lean and FL is None: d['ll'] = (d.get('ll', (0, 0))[0] + lean, 0); d['rl'] = (d.get('rl', (0, 0))[0] + lean, 0)
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.pose(**d); w = 0
    if FL is None: c.pelvis.location.z += loc[2] + up - soles(c)
    else:
        U = c.U; Ri = _root(c).inverted(); h = 9; full = (1 + SOLE) * U * .995
        for t in (FL, FR):
            q = Ri @ Vector(t); h = min(h, q.z + math.sqrt(max(.01, full ** 2 - q.y ** 2)))
        c.pelvis.location.z = h - dip + up; leg_ik(c, 'L', FL); leg_ik(c, 'R', FR)
    for sd, t in (('L', L), ('R', R)):
        if t is not None:
            m, a, b = solve_arm(c, sd, t); w = max(w, m); sx = 1 if sd == 'L' else -1; c.sh[sd].rotation_euler = (rad(-a[0]), rad(-sx * a[1]), 0); c.el[sd].rotation_euler = (rad(-b), 0, 0)
    c.key(f)
    if expr: c.face(f, expr)
    if w > .06: print(f'  hand miss {c.name} f{f}: {w:.2f} m')
    return w
def eyes(c, f, deg):
    """Slide the eyes sideways round the head (+ = to his left)."""
    for k in ('eyes', 'eyes_wide'): g = c.faces[k]; g.rotation_euler = (0, 0, rad(deg)); g.keyframe_insert('rotation_euler', frame=f)
def catmull(P, f):
    """Smooth path through rows (frame, loc, target, lens)."""
    i = max(0, min(len(P) - 2, next((k for k in range(len(P) - 1) if P[k][0] <= f <= P[k + 1][0]), 0 if f < P[0][0] else len(P) - 2))); f0, f1 = P[i][0], P[i + 1][0]; t = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
    def g(j):
        ix = [max(0, min(len(P) - 1, i + k)) for k in (-1, 0, 1, 2)]; q = [Vector(P[a][j]) if j < 3 else Vector((P[a][3], 0, 0)) for a in ix]; ts = [P[a][0] for a in ix]
        m0 = (q[2] - q[0]) / max(1, ts[2] - ts[0]) * (f1 - f0); m1 = (q[3] - q[1]) / max(1, ts[3] - ts[1]) * (f1 - f0); return q[1] * (2 * t ** 3 - 3 * t * t + 1) + m0 * (t ** 3 - 2 * t * t + t) + q[2] * (3 * t * t - 2 * t ** 3) + m1 * (t ** 3 - t * t)
    return g(1), g(2), g(3)[0]
def rb(size, loc, m, b=.05, rot=(0, 0, 0), seg=2):
    """Rounded box as pure mesh, ready for W.join."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, min(size) * .45), segments=seg, affect='EDGES', profile=.5); o = T.mesh_obj('rb', bm, m); o.location = loc; o.rotation_euler = rot
    for p in o.data.polygons: p.use_smooth = False
    return o
def no_shadow(*L):
    for o in L: o.visible_shadow = False
    return L[0]

# ------------------------------------------------------------------ SHOT 08: the hall of doors
def win_glow(name='DoorWin', c='#ff9a2c', core='#ffcf74', k=1.12):
    """Amber round window: hot low in the middle, every door a little different (object random)."""
    g = mk(name); oi = g.N.new('ShaderNodeObjectInfo'); r = oi.outputs['Random']; z = g.xyz(g.tc.outputs['Object'])['Z']; em = g.N.new('ShaderNodeEmission'); g.L.new(g.mix(g.rng(z, 1.95, 1.60), c, core), em.inputs['Color']); g.L.new(g.math('MULTIPLY', g.rng(r, 0, 1, .55 * k, 1.1 * k), T.gain()), em.inputs['Strength']); T.add_haze(g.N, g.L, em); return g.m
def door_meshes():
    """Same door as W.front_door, same brass 7; only the window glows differently per door. Call before any W.front_door."""
    if 'Q_door' in W._P: return
    win_glow(); t = lambda n, x: M(n, x, .6); Rd = two('DoorR', '#e2342f', '#c42430', 1.2, .45); Wh, Br = W.Wh(), W.Br()
    o = [rb((1.1, .09, 2.25), (.55, 0, 1.13), Rd, .02), T.cyl('rw', .27, .27, .12, (.55, 0, 1.72), Wh, seg=28, rot=(rad(90), 0, 0)), T.cyl('rg', .21, .21, .14, (.55, 0, 1.72), B._M['DoorWin'], seg=28, rot=(rad(90), 0, 0)), T.box('m1', (.03, .16, .42), (.55, 0, 1.72), Wh), T.box('m2', (.42, .16, .03), (.55, 0, 1.72), Wh)]
    for s in (-1, 1):
        o += [rb((.36, .03, .62), (x, s * .05, .50), two('DoorR2', '#b81f2b', '#a01826', 1.2, .5), .01) for x in (.32, .78)] + [T.sphere('k', .055, (.98, s * .10, 1.05), Br, seg=14, ring=10), T.cyl('kp', .075, .075, .02, (.98, s * .05, 1.05), Br, seg=16, rot=(rad(90), 0, 0))]
        # the 7: bar on top, leg from its right end down to the left (seen from that side)
        o += [T.box('7a', (.165, .024, .04), (.55, s * .056, 1.315), Br), T.box('7b', (.042, .020, .25), (.55 - s * .028, s * .056, 1.205), Br, rot=(0, rad(-20 * s), 0))]
    W._P['P_door'] = join(o, 'P_door'); St = two('Step', '#c9a07a', '#96705e', .9, .85)
    f = [rb((.14, .24, 2.45), (x, 0, 1.22), Wh, .015) for x in (-.65, .65)] + [rb((1.6, .28, .18), (0, 0, 2.42), Wh, .02), T.box('f', (1.35, .34, .08), (0, 0, .02), St)]; W._P['P_doorf'] = join(f, 'P_doorf')
    a, b = bpy.data.objects.new('a', W._P['P_door']), bpy.data.objects.new('b', W._P['P_doorf']); T.link(a); T.link(b); a.location = (-.55, 0, .04); W._P['Q_door'] = join([a, b], 'Q_door')
def hall(y0=-10, y1=104, HW=2.7, skip=(), seed=4, landing=-1):
    """Endless hall along +Y of my own front door: 2 rows on each wall, one leaning row, one row on the ceiling, doors in the floor. Hero column = y 0. skip = (side, y, row) left out."""
    door_meshes(); q = W._P['Q_door']; r = random.Random(seed); D = 2.0; S = W.stone('HallSt', '#243a66', '#3a3f7c', '#2c5a86', .5); cy = (y0 + y1) / 2; Ly = y1 - y0; Up = []
    pr = [(HW + .12, -.1), (HW + .12, 5.85), (1.02, 7.85), (-1.02, 7.85), (-HW - .12, 5.85), (-HW - .12, -.1)]; bm = bmesh.new(); ys = [y0 + k * D / 2 for k in range(int(Ly / D * 2) + 1)]; G = [[bm.verts.new((x, y, z)) for x, z in pr] for y in ys]
    for a, b in zip(G, G[1:]):
        for j in range(5): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    no_shadow(T.mesh_obj('HallShell', bm, S), T.box('HallEnd', (2 * HW + 1, .1, 9), (0, y1 - 3, 4), B.glow('HallBlack', '#020611', .5))); n = 0
    for k in range(int(y0 / D), int(y1 / D)):
        y = k * D
        for s in (1, -1):
            for row, z in enumerate((.06, 2.98)):
                if (s, y, row) not in skip: o = put(q, (s * HW, y, z), (0, 0, rad(-90 * s)), name=f'dr{s}_{k}_{row}'); n += 1
            m = Euler((0, rad(-44 * s), 0)).to_matrix() @ Euler((0, 0, rad(-90 * s))).to_matrix(); Up.append(put(q, (s * (HW + .02), y, 5.92), m.to_euler(), name=f'ds{k}{s}'))
    for k in range(int(y0 / 2.62), int(y1 / 2.62)): Up.append(put(q, (0, k * 2.62 + 2.5, 7.78), (rad(90), 0, 0), name=f'dc{k}'))
    no_shadow(*Up)
    # floor: a worn stone path with doors lying in it on both sides
    tl = [('#3d5a92', '#2c4478'), ('#4a4f94', '#353a76'), ('#2f6f92', '#23577a'), ('#6a5a9a', '#4d447c')]; fl = [T.box('fb', (2 * HW + .3, Ly, .3), (0, cy, -.20), two('HallFl', '#1c2c52', '#16213f', 1.5, .5))]
    fd = [-1.78 + 6.3 * i for i in range(-1, 7)]      # my door again, sunk flat into the path itself
    for y in fd: put(W._P['P_door'], (-.55, y, .008), (rad(-90), 0, 0), name='dp'); fl += [rb((1.26, .09, .13), (0, y - .06, .01), W.Br(), .02), rb((1.26, .09, .13), (0, y + 2.31, .01), W.Br(), .02)]
    for j in range(int((44 - y0) / .7)):
        if any(y - .3 < y0 + .35 + j * .7 < y + 2.5 for y in fd): fl.append(T.box('pu', (1.66, .71, .1), (0, y0 + .35 + j * .7, -.06), two('HTile0', *tl[0], 2.0, .32))); continue
        for i in range(3): kk = r.randrange(4); fl.append(rb((.52, .66, .1), (-.55 + i * .55, y0 + .35 + j * .7, .0 + r.uniform(-.008, .010)), two(f'HTile{kk}', *tl[kk], 2.0, .32), .025))
    fl += [T.box('fs', (1.66, y1 - 44, .1), (0, (y1 + 44) / 2, 0), two('HTile0', *tl[0], 2.0, .32))]
    for s in (-1, 1): fl += ([rb((.10, q1 - q0, .16), (s * .90, (q0 + q1) / 2, .02), W.Br(), .02) for q0, q1 in ((y0, -.9), (2.9, y1))] if s == landing else [rb((.10, Ly, .16), (s * .90, cy, .02), W.Br(), .02)]) + [T.box('sk', (.10, Ly, .22), (s * (HW + .06), cy, .10), W.wood('HWood', '#7a4a3a', '#54303a')), rb((.62, Ly, .14), (s * (HW - .16), cy, 2.84), W.wood('HWood', '#7a4a3a', '#54303a'), .03), rb((.40, Ly, .14), (s * (HW - .04), cy, 5.76), W.wood('HWood', '#7a4a3a', '#54303a'), .03), T.box('gb', (.05, Ly, .05), (s * (HW - .47), cy, 2.94), W.Br())]
    for j in range(8):      # stone landing in front of the hero door
        for i in range(3): kk = r.randrange(4); fl.append(rb((.52, .655, .1), (landing * (1.24 + i * .55), -2.36 + j * .69, .0 + r.uniform(-.006, .008)), two(f'HTile{kk}', *tl[kk], 2.0, .32), .025))
    put(join(fl, 'HallFloor'), (0, 0, 0))
    for k in range(int(y0 / 2.7), int(y1 / 2.7)):
        for s in (1, -1):
            if s == landing and -2.7 <= k * 2.7 + .1 <= 1.2: continue
            put(q, (s * 1.82, k * 2.7 + .1, -.055), (rad(-90), 0, 0), name=f'df{k}{s}')
    # low row: a little mat and a brass wall cup lamp (unlit) between the doors
    mt = [rb((.80, .46, .035), (0, 0, .02), two('Mat', '#1f9e8a', '#167a72', 9, .95), .012), T.box('ms', (.66, .32, .04), (0, 0, .022), two('Mat2', '#ffd25a', '#e0a83a', 9, .95))]; mm = join(mt, 'Q_mat')
    pl = [rb((.16, .30, 2.62), (0, 0, 1.36), W.stone('HallPl', '#4a5fa0', '#6a5aa8', '#5a8ab0', .7), .03), rb((.24, .36, .16), (0, 0, 2.62), W.Br(), .03), rb((.24, .36, .20), (0, 0, .16), W.Br(), .03)]; pm = join(pl, 'Q_pil')
    for k in range(int(y0 / D), int(y1 / D)):
        for s in (1, -1): (put(mm, (s * (HW - .46), k * D, .055), (0, 0, rad(90)), name=f'mt{k}{s}') if s == landing and -3 < k * D < 3 else None); [put(pm, (s * (HW - .0), k * D + D / 2, z), name=f'pl{k}{s}') for z in (0, 2.92)]
    return n
