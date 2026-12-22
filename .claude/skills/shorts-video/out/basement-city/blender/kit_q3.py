"""Quarter 3 kit (shots 08-10) for basement-city: exact hand + foot solving (stairs too), the endless hall of MY front doors,
the giant well with its screw-symmetric spiral stair and lamps that switch on by index (one key = hundreds of lamps), boot prints.   import kit_q3 as Q"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W
T, B, A, BT, M = W.T, W.B, W.A, W.BT, W.M; rad = math.radians; two, join, put, light, mk = W.two, W.join, W.put, W.light, W.mk
MX = lambda loc, rot: Matrix.LocRotScale(Vector(loc), Euler(rot), None)
SOLE = 1.016          # boot sole bottom below the knee, in U

# ------------------------------------------------------------------ poses with hands + feet exactly placed (pure maths, no depsgraph)
def sole(c): return getattr(c, 'sole', SOLE)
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
        for y in (-.63, .5): z = min(z, (m @ Vector((0, y * U, -sole(c) * U))).z)
    return z
def leg_ik(c, sd, tgt):
    """Hip + knee so the middle of the boot sole sits on world point tgt (y, z of the leg plane)."""
    U = c.U; v = _pel(c).inverted() @ Vector(tgt) - c.hip[sd].location; y, z = v.y, v.z; L1, L2 = U, sole(c) * U; d = min(math.hypot(y, z), (L1 + L2) * .9995)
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
        U = c.U; Ri = _root(c).inverted(); h = 9; full = (1 + sole(c)) * U * .995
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

# ------------------------------------------------------------------ SHOTS 09 + 10: the giant well and its spiral stair
WR, WW, DA, RISE, SEG, ARMS = 11.0, 3.0, 2.25, .17, 10, 3          # radius of the stair's middle line, width, degrees per step, step height, steps per piece, interleaved stairs
WC = Vector((0, WR, 0)); GAP = RISE * 360 / DA / ARMS              # m between one stair and the next one above / below
LAMPK, LAMPH = 5, 2.35
def spos(i, off=0.0, h=0.0):
    """Top of step i (fractions allowed), off metres outward (+ = to the rock wall). Going down = +i. Returns point, rot_z facing down."""
    a = rad(-90 + i * DA); q = WR + off; return Vector((WC.x + math.cos(a) * q, WC.y + math.sin(a) * q, -RISE * math.floor(i + .5) + h)), i * DA + 90
def _lampify(m, amount=1.0):
    """Adds the warm light of the nearest wall lamps to a rock / step material: lamp k of the stair is ON when Back < k < Front (object pass index = k + 100)."""
    g = W.NT(m); N, L = g.N, g.L; p = g.p; oi = N.new('ShaderNodeObjectInfo'); P = g.tc.outputs['Object']; vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'OBJECT'; L.new(g.g.outputs['Normal'], vt.inputs[0]); Fr, Bk = g.val('Front', 0), g.val('Back', -999); tot = None
    for j in (-1, 0, 1):
        k = LAMPK + j * SEG; a = rad(k * DA); q = WR + WW / 2 - .62; lp = (math.cos(a) * q, math.sin(a) * q, -RISE * k + LAMPH); v = N.new('ShaderNodeVectorMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = lp; L.new(P, v.inputs[1]); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(v.outputs[0], ln.inputs[0]); nz = N.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; L.new(v.outputs[0], nz.inputs[0]); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(nz.outputs[0], dt.inputs[0]); L.new(vt.outputs[0], dt.inputs[1])
        nl = g.math('MAXIMUM', g.math('MULTIPLY_ADD', dt.outputs['Value'], .75, .25), 0); d = ln.outputs['Value']; fall = g.math('MULTIPLY', g.math('DIVIDE', 1.0, g.math('MULTIPLY_ADD', g.math('MULTIPLY', d, d), .42, .35)), g.rng(d, 4.6, 1.2))
        i = g.math('ADD', oi.outputs['Object Index'], j - 100.0); on = g.math('MULTIPLY', _cl(g, g.math('SUBTRACT', Fr, i)), _cl(g, g.math('SUBTRACT', i, Bk))); x = g.math('MULTIPLY', g.math('MULTIPLY', nl, fall), on); tot = x if tot is None else g.math('ADD', tot, x)
    bc = p.inputs['Base Color']; src = bc.links[0].from_socket; L.new(g.mix(1.0, g.mix(.35, src, '#e0b088'), '#ff9a3a', 'MULTIPLY'), p.inputs['Emission Color']); L.new(g.math('MULTIPLY', tot, amount * T.gain()), p.inputs['Emission Strength']); return m
def _cl(g, v): n = g.N.new('ShaderNodeClamp'); g.L.new(v, n.inputs[0]); return n.outputs[0]
def _step_mat():
    """Worn stair slabs: three stone colours, fine grain, thin dark cracks."""
    g = mk('WellStep'); P = g.g.outputs['Position']; c = g.ramp(g.noise(P, .9, 2, .4), [(.30, '#5d6399'), (.50, '#8d86a6'), (.70, '#a88f94')]); f = g.noise(P, 9.0, 3); c = g.mix(g.rng(f, .38, .62, .45, 0), c, '#3f4474'); vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.7
    wm = g.N.new('ShaderNodeVectorMath'); wm.operation = 'MULTIPLY_ADD'; wn = g.N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.0; wn.inputs['Detail'].default_value = 1; g.L.new(P, wn.inputs['Vector']); g.L.new(wn.outputs['Color'], wm.inputs[0]); wm.inputs[1].default_value = (.35,) * 3; g.L.new(P, wm.inputs[2]); g.L.new(wm.outputs[0], vo.inputs['Vector']); cr = g.rng(vo.outputs['Distance'], .004, .022, 1, 0); c = g.mix(g.math('MULTIPLY', cr, .75), c, '#23264e'); c = g.mix(g.rng(g.xyz(g.g.outputs['Normal'])['Z'], .7, .2, 0, .6), c, '#262a5c'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .72
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .03; g.L.new(g.noise(P, 9.0, 2), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def well_mats(k=1.55):
    if 'WellSt' in B._M: return
    _lampify(W.stone('WellSt', '#3b5596', '#5a4f9e', '#3f86a8', .30), k); _lampify(_step_mat(), k)
    _lampify(two('WellNose', '#d9c9c4', '#a79cc0', 5, .7), k)
    g = mk('WLamp'); oi = g.N.new('ShaderNodeObjectInfo'); i = g.math('SUBTRACT', oi.outputs['Object Index'], 100); on = g.math('MULTIPLY', _cl(g, g.math('SUBTRACT', g.val('Front', 0), i)), _cl(g, g.math('SUBTRACT', i, g.val('Back', -999)))); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4
    p = g.p; p.inputs['Base Color'].default_value = (*B.lin('#7a4a22'), 1); p.inputs['Roughness'].default_value = .15; g.L.new(g.mix(lw.outputs['Facing'], '#ffdf90', '#ff9422'), p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY_ADD', on, 2.0, .05), T.gain()), p.inputs['Emission Strength'])
def lamps_key(f, front=None, back=None):
    for n in ('WellSt', 'WellStep', 'WellNose', 'WLamp'):
        for k, v in (('Front', front), ('Back', back)):
            if v is not None: W.V.key_val(B._M[n], k, f, v)
def well_piece():
    """10 steps + rock wall + low kerb with posts and rope + one stone wall lamp; copies fit by turning 22.5 deg and dropping 1.7 m."""
    if 'Q_well' in W._P: return W._P['Q_well']
    S, St = B._M['WellSt'], B._M['WellStep']; r = random.Random(5); o = []; at = lambda k, q, z=0.0: (math.cos(rad(k * DA)) * q, math.sin(rad(k * DA)) * q, -RISE * k + z)
    for k in range(SEG):
        for x0, x1 in (((0, 1.05), (1.05, 2.0), (2.0, 3.0)), ((0, .55), (.55, 1.5), (1.5, 2.5), (2.5, 3.0)))[k % 2]:       # worn slabs, joints shifted on every other step, pale worn edge
            w = x1 - x0; q = WR - WW / 2 + (x0 + x1) / 2; o.append(rb((w - .014, rad(DA) * (q + w / 2) + .06, .30), at(k, q, -.15 + r.uniform(-.006, 0)), St, .028, (r.uniform(-.006, .006), 0, rad(k * DA))))
            e = .5 * (1 + .06 / (rad(DA) * q)) - .050 / (rad(DA) * q); o.append(rb((w - .02, .10, .16), at(k + e, q, -.072 + RISE * e), B._M['WellNose'], .022, (0, 0, rad(k * DA))))
        o.append(T.box('un', (WW + .3, rad(DA) * (WR + 1.7) + .1, .7), at(k, WR + .1, -.44), S, rot=(0, 0, rad(k * DA))))
    for k in range(0, SEG, 2): h = r.uniform(.20, .34); o.append(rb((.40, rad(DA) * WR * 2 - .03, h + 1.5), at(k + .5, WR - WW / 2 - .06, h - (h + 1.5) / 2), S, .06, (0, r.uniform(-.03, .03), rad((k + .5) * DA))))
    for k in (0, 5): o += [rb((.16, .16, 1.25), at(k + .02, WR - WW / 2 - .06, .55), W.wood('PostW', '#8a5a48', '#5f3d3a'), .03, (0, 0, rad(k * DA))), T.sphere('pb', .11, at(k + .02, WR - WW / 2 - .06, 1.22), W.Br(), seg=10, ring=8)]
    for a, b in ((0, 5), (5, 10)): o.append(T.tube('rp', [at(a + (b - a) * j / 6, WR - WW / 2 - .06, 1.02 - .22 * math.sin(math.pi * j / 6)) for j in range(7)], .032, W.M('Rope', '#e8c890', .9)))
    nu, nh = 20, 22; bm = bmesh.new(); G = []
    for i in range(nu + 1):
        u = i / nu; col = []; c, s = math.cos(u * math.tau), math.sin(u * math.tau)
        for j in range(nh + 1):
            h = -1.0 + (GAP + .4) * j / nh; e = noise.noise(Vector((c * .8, s * .8, h * .55))) * .75 + noise.noise(Vector((c * 1.9 + 5, s * 1.9, h * 1.5))) * .38; q = WR + WW / 2 + .30 + max(-.35, e) + .10 * max(0, h - 5); a = rad((u * SEG - .5) * DA); col.append(bm.verts.new((math.cos(a) * q, math.sin(a) * q, -RISE * (u * SEG - .5) + h)))
        G.append(col)
    for a, b in zip(G, G[1:]):
        for j in range(nh): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    o.append(T.mesh_obj('wl', bm, S)); L = LAMPK; rz = rad(L * DA); q0 = WR + WW / 2
    o += [rb((1.3, .34, .20), at(L, q0 + .10, LAMPH - .42), St, .04, (0, 0, rz)), rb((.9, .24, .30), at(L, q0 + .30, LAMPH - .64), St, .04, (0, rad(-12), rz)), T.cyl('lc', .19, .16, .07, at(L, q0 - .36, LAMPH - .29), W.Ir(), seg=10), T.cyl('lg', .115, .150, .22, at(L, q0 - .36, LAMPH - .13), B._M['WLamp'], seg=6, smooth=False), T.cyl('lg', .150, .02, .30, at(L, q0 - .36, LAMPH + .13), B._M['WLamp'], seg=6, smooth=False)]
    for j in range(6): a = rz + j * math.tau / 6; b = Vector(at(L, q0 - .36, LAMPH)); o.append(T.box('cg', (.018, .018, .50), b + Vector((math.cos(a) * .17, math.sin(a) * .17, -.02)), W.Ir()))
    o += [T.cyl('lt', .20, .03, .16, at(L, q0 - .36, LAMPH + .31), W.Ir(), seg=10)]
    for j in range(9): k = r.uniform(0, 9.4); s = r.uniform(.05, .13); q = q0 - r.uniform(.05, .30) if j % 3 else WR - WW / 2 + r.uniform(.22, .4); o.append(rb((s * 1.5, s * 1.2, s), at(round(k), q, s * .4), S, .03, (r.uniform(-.3, .3), 0, r.uniform(0, 3))))
    gm = B.glow('CaveMoss', '#27c9b4', .85)      # tiny glowing caps at the foot of the wall
    for j in range(7):
        k = [1, 1, 2, 7, 7, 8, 3][j] + r.uniform(-.3, .3); s = r.uniform(.035, .075); b = Vector(at(k, q0 + .05 - r.uniform(0, .16), 0)); b.z = -RISE * round(k); h = r.uniform(.05, .16); o += [T.cyl('mc', .012, .009, h, b + Vector((0, 0, h / 2)), W.M('CapStem', '#b8e8dc', .7), seg=6), T.sphere('mh', s, b + Vector((0, 0, h)), gm, (1, 1, .6), 10, 6)]
    W._P['Q_well'] = join(o, 'Q_well'); return W._P['Q_well']
def well(ztop=12.0, zbot=-190.0, arms='all', abyss=True):
    """The whole well. arms = 'all': every lamp down the well belongs to the wave (by depth), 'main': only my own stair."""
    well_mats(); me = well_piece(); dz = RISE * SEG
    for m in range(ARMS):
        for n in range(int((-m * GAP - ztop) / dz) - 1, int((-zbot - m * GAP) / dz)):
            z = -n * dz - m * GAP
            if z > ztop: continue
            o = put(me, (WC.x, WC.y, z), (0, 0, rad(-90 + n * SEG * DA)), name=f'wp{m}_{n}'); o.pass_index = max(0, (n if m == 0 else (n + round(m * GAP / dz) if arms == 'all' else 700)) + 100)
            if z > 1.5: o.visible_shadow = False
    if abyss:
        g = mk('WAbyss'); d = g.N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; g.L.new(g.g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = (WC.x, WC.y, zbot); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(g.math('DIVIDE', d.outputs['Value'], 13.0), [(0, '#1f9fc0'), (.45, '#0d4f86'), (1, '#0a1c48')]), em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * .8; g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); T.cyl('Abyss', 14, 14, .5, (WC.x, WC.y, zbot), g.m, seg=48)
# ------------------------------------------------------------------ boots + prints
# One sole pattern for my boots and for every print (units U, toe = -y): wide round toe part with 4 bent tread bars, a clear arch gap, a short separate heel block with one groove.
TOE_C, TOE_H, TOE_R, HEEL_C, HEEL_H, HEEL_R = -.275, (.455, .335), .30, .345, (.365, .165), .12; PITCH, BEND = .165, .30
def treads(c):
    """Dusty tread bars + heel under my boots: the same pattern as the prints."""
    U = c.U; dm = M('BootDust', '#f5b440', .95, emit=.42)
    for sd in 'LR':
        o = [rb((.70 * U, .29 * U, .05 * U), (0, (HEEL_C + .01) * U, -1.03 * U), dm, .012)]
        for k in range(4):
            y = -.560 + .138 * k; hw = [.30, .43, .45, .41][k]
            for s in (-1, 1): o.append(rb((hw * U * 1.05,   .095 * U, .05 * U), (s * hw * .5 * U, (y + BEND * hw * .5) * U, -1.03 * U), dm, .006, (0, 0, s * math.atan(BEND))))
        put(join(o, c.name + 'tread' + sd), (0, 0, 0), parent=c.kn[sd])
    c.sole = 1.052
def print_mat():
    """Glowing dust in the shape of my boot sole with ragged edges (node Wave = the step index that glows brightest now, object pass index = its step)."""
    if 'PrintG' in B._M: return B._M['PrintG']
    g = mk('PrintG'); U = 1.62 / 5.15; X = g.math; P = g.tc.outputs['Object']; oi = g.N.new('ShaderNodeObjectInfo'); q = g.xyz(P); W_ = g.g.outputs['Position']; n1 = g.noise(W_, 16, 3); n2 = g.noise(W_, 60, 2)
    wob = X('MULTIPLY', X('SUBTRACT', n1, .5), .11); y = X('ADD', X('DIVIDE', q['Y'], U), wob); x = X('ADD', X('DIVIDE', q['X'], U), X('MULTIPLY', X('SUBTRACT', n2, .5), .09)); x = X('ADD', x, X('MULTIPLY', X('MULTIPLY', y, y), .22))      # a slight curve: left and right boots are mirrored copies
    def box(cy, hf, r):
        a = X('MAXIMUM', X('SUBTRACT', X('ABSOLUTE', x), hf[0] - r), 0); b = X('MAXIMUM', X('SUBTRACT', X('ABSOLUTE', X('SUBTRACT', y, cy)), hf[1] - r), 0); return X('SUBTRACT', X('SQRT', X('ADD', X('MULTIPLY', a, a), X('MULTIPLY', b, b))), r)
    toe, heel = box(TOE_C, TOE_H, TOE_R), box(HEEL_C, HEEL_H, HEEL_R); it, ih = g.rng(toe, .02, -.035), g.rng(heel, .02, -.035)
    v = X('ADD', y, X('MULTIPLY', X('ABSOLUTE', x), -BEND)); fr = X('ABSOLUTE', X('SUBTRACT', X('FRACT', X('DIVIDE', X('ADD', v, .545 - .03 + PITCH * 2.5), PITCH)), .5)); bar = g.rng(fr, .38, .28)      # 1 = on a bar
    dust = g.rng(n1, .28, .55, .68, 1.0); pat = X('MAXIMUM', X('MULTIPLY', it, X('MULTIPLY_ADD', bar, .62, .38)), ih); al = X('MULTIPLY', pat, X('MULTIPLY', dust, g.rng(n2, .28, .48, .72, 1.0)))
    c = g.ramp(X('MULTIPLY', pat, dust), [(.10, '#7a3f12'), (.50, '#e8931e'), (1, '#ffdc7c')]); dw = X('ABSOLUTE', X('SUBTRACT', oi.outputs['Object Index'], g.val('Wave', 999))); g.L.new(c, g.p.inputs['Base Color']); g.L.new(c, g.p.inputs['Emission Color']); g.L.new(X('MULTIPLY', X('MULTIPLY_ADD', g.rng(dw, 4.0, .3), 1.0, .62), T.gain()), g.p.inputs['Emission Strength']); g.p.inputs['Roughness'].default_value = 1
    T.add_haze(g.N, g.L, g.p); out = g.N['Material Output']; src = out.inputs['Surface'].links[0].from_socket; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(al, ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(src, ms.inputs[2]); g.L.new(ms.outputs[0], out.inputs['Surface']); return g.m
def print_mesh(U=1.62 / 5.15):
    """One boot print (flat, toe to -Y, same size as my sole). scale x = -1 for the other foot."""
    if 'Q_print' in W._P: return W._P['Q_print']
    r = random.Random(2); gm = print_mat(); bm = bmesh.new(); z = .012; bm.faces.new([bm.verts.new((x * U, y * U, z)) for x, y in ((-.62, -.72), (.62, -.72), (.62, .64), (-.62, .64))]); o = [T.mesh_obj('pr', bm, gm)]; sp = M('PrintSp', '#e8a83a', .95, emit=.35)
    for _ in range(26): a = r.uniform(0, 6.28); q = r.uniform(.95, 1.35); s = r.uniform(.003, .008); o.append(T.box('sp', (s, s, s * .6), (math.cos(a) * q * .50 * U, (-.05 + math.sin(a) * q * .62) * U, z - .001), sp, rot=(0, 0, a)))
    W._P['Q_print'] = join(o, 'Q_print'); W._P['Q_print'].name = 'Q_print'; no = W._P['Q_print']; return no
def stair_walk(c, f0, f1, i0, n, off=0.0, first='L', over=None, up=.10, P=None, down=True):
    """n single steps along the stair, keyed every frame with both boots really on the steps. Starts with the feet on i0 (standing) ... ends standing on i0 + n (or - n going up)."""
    sg = 1 if down else -1; P = (f1 - f0) / n; hw = .5 * c.U; side = {'L': -hw * sg, 'R': hw * sg}; pos = {'L': i0, 'R': i0}; seq = []
    sw = first
    for k in range(n): a = pos[sw]; b = i0 + sg * (k + 1); seq.append((sw, a, b, dict(pos))); pos[sw] = b; sw = 'R' if sw == 'L' else 'L'
    f = f0
    while f <= f1 + 1e-6:
        k = min(n - 1, int((f - f0) / P)); t = min(1, (f - f0) / P - k); s, a, b, ps = seq[k]; e = W.sm(0, 1, t); ia = a + (b - a) * e; o_ = 'R' if s == 'L' else 'L'; za = -RISE * a; zb = -RISE * b; pf = {o_: spos(ps[o_], off + side[o_])[0]}; q, _ = spos(ia, off + side[s]); q.z = za + (zb - za) * W.sm(.45, 1, t) + up * math.sin(math.pi * min(1, t * 1.0)) + (.05 if .1 < t < .9 and sg > 0 else 0) * math.sin(math.pi * t); pf[s] = q; m = (ps[o_] + ia) / 2; root, rz = spos(m, off); root.z = min(q.z, pf[o_].z); d = dict(la=(20 * (1 if s == 'R' else -1) * math.sin(math.pi * t), 8), ra=(20 * (1 if s == 'L' else -1) * math.sin(math.pi * t), 8), le=18, re=18, body=(4, 0, 0), head=(12, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        act(c, f, root, rz if down else rz + 180, FL=pf['L'], FR=pf['R'], dip=.015, **d); f += 1
    return c
