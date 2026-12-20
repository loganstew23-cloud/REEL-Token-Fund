"""Sneeze Town, quarter 4 (shots 13-15) story helpers.   import kit_q4 as K
13: the empty day town after the town-wide sneeze (giant mailboxes, giant pigeon, giant bee, giant cat on the neighbour roof,
    giant donut, a curtain twitching in a house window).
14-15: the night bedroom (dimmed for night: the world's bedroom was too bright) + me sitting on the bed edge holding a sneeze in.
Hand-to-face: blocky arms are short for the shoulder width, so 'hold_nose' alone misses the face. solve_arm() searches the
arm angles (forward, out, elbow bend) with a fast forward-kinematics model (no scene updates) so the hand block lands on a
world target with the forearm pointing a chosen way; hold_pose() puts the right hand under the nose (the hand covers the
mouth line, eyes + brows stay clear) and the left hand flat on the mattress.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import world as W

rad = math.radians
M = B.mat

# ==================================================================================== FK + ARM SOLVER
def _mb(o): return Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)

def neck_mw(c): return _mb(c.root) @ _mb(c.pelvis) @ _mb(c.neck)

def face_pt(c, x=0.0, z=-0.2, out=0.43):
    """World point in front of c's face (neck space): x across (U), z from the face centre (U), out = distance off the
    face surface (U). Uses the current (unkeyed) pose."""
    U = c.U; zc = c.hh / 2 + 0.04 * U
    return neck_mw(c) @ Vector((x * U, -c.hr - out * U, zc + z * U))

def _arm_set(c, side, fw, ou, tw, bend):
    sx = 1 if side == 'L' else -1
    c.sh[side].rotation_euler = (rad(-fw), rad(-sx * ou), rad(sx * tw)); c.el[side].rotation_euler = (rad(-bend), 0, 0)

def _hand(c, side):
    E = _mb(c.root) @ _mb(c.pelvis) @ _mb(c.sh[side]) @ _mb(c.el[side])
    return E @ Vector((0, 0, -0.86 * c.U)), (E.to_3x3() @ Vector((0, 0, -1))).normalized()

def solve_arm(c, side, target, fdir=None, w=0.25, fwds=(-60, 200), outs=(-120, 120), bends=(0, 168), tws=(-60, 60),
              elbow_low=0.0):
    """Pose c's arm (shoulder fwd/out/twist, elbow bend) so the hand centre lands on `target` with the forearm (elbow -> hand)
    along world fdir (weight w, in U per unit of misalignment); elbow_low (U per U) rewards an elbow hanging below the hand.
    Coarse grid then two refinements. Leaves the arm set; returns (miss_m, fwd, out, bend, twist)."""
    target = Vector(target); fd = Vector(fdir).normalized() if fdir is not None else None; U = c.U
    def score(fw, ou, be, tw):
        _arm_set(c, side, fw, ou, tw, be); h, d = _hand(c, side)
        s = (h - target).length
        if fd is not None: s += w * U * (1 - d.dot(fd))
        if elbow_low: s += elbow_low * max(0.0, d.z) * 0 + elbow_low * U * (1 - max(0.0, d.z))
        return s
    best = None
    rng = lambda a, b, st: [a + st * i for i in range(int((b - a) / st) + 1)]
    for tw in rng(tws[0], tws[1], 20):
        for be in rng(bends[0], bends[1], 14):
            for ou in rng(outs[0], outs[1], 12):
                for fw in rng(fwds[0], fwds[1], 12):
                    s = score(fw, ou, be, tw)
                    if best is None or s < best[0]: best = (s, fw, ou, be, tw)
    for st in (5, 2):
        _, F, O, Bn, Tw = best
        for tw in (Tw - st * 2, Tw, Tw + st * 2):
            for be in (Bn - 2 * st, Bn - st, Bn, Bn + st, Bn + 2 * st):
                be = max(0, min(170, be))
                for ou in (O - 2 * st, O - st, O, O + st, O + 2 * st):
                    for fw in (F - 2 * st, F - st, F, F + st, F + 2 * st):
                        s = score(fw, ou, be, tw)
                        if s < best[0]: best = (s, fw, ou, be, tw)
    _, F, O, Bn, Tw = best; _arm_set(c, side, F, O, Tw, Bn)
    h, _ = _hand(c, side)
    return (h - target).length, F, O, Bn, Tw

# ==================================================================================== SHOT 13: THE EMPTY GIANT TOWN
def giant_mailboxes(k=10.0):
    """Every street mailbox 10x, standing on the ground (z 0) so the post base never floats over the grass."""
    out = []
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.parent is None and o.name.startswith('s_mail'):
            o.location.z = 0.0; o.scale = (k, k, k); out.append(o)
    return out

def roof_cat(name='gcat', s=10.0, rot=170.0, dy=0.3, z=4.85):
    """The giant cat (10x) in a loaf on the neighbour roof ridge."""
    c = W.cat(name, s); W.cat_lie(c); r = W.H['roof_ridge']
    c['root'].location = (r[0], r[1] + dy, z); c['root'].rotation_euler = (0, 0, rad(rot))
    return c

def cat_blink(c, f0, f1):
    """Slow blink: eye ovals squash to slits f0 -> f1 -> open."""
    for sx in (-1, 1):
        e = bpy.data.objects[f"{c['root'].name}_eye{sx}"]; z0 = e.scale.z
        for f, k in ((f0 - 1, 1.0), (f0 + 1, 0.12), (f1 - 1, 0.12), (f1 + 1, 1.0)):
            e.scale.z = z0 * k; e.keyframe_insert('scale', frame=f)
        e.scale.z = z0

def curtain_window(name, loc, w=1.3, h=1.1, col='#c0392b', f_open=8, f_close=17, peek=True):
    """Curtains drawn inside a house front window facing +Y (house rot 180), just proud of the pane. The right panel twitches
    open (slides to the side) with a resident's head peeking in the gap, then shuts again."""
    x, y, z = loc; Mc = M(f'Curt{col}', col, rough=0.9); out = {}
    for s in (-1, 1):
        piv = B.empty(f'{name}_piv{s}', (x + s * w * 0.48, y + 0.075, z))     # pivot at the outer edge (curtain slides that way)
        p = B.rbox(f'{name}_p{s}', (w * 0.49, 0.03, h * 0.96), (-s * w * 0.245, 0, 0), Mc, piv, 0.01)
        out[s] = piv
    if peek:
        # a resident behind the glass: a block head (skin + hair + two eyes) that only shows in the gap
        hd = B.empty(f'{name}_head', (x + w * 0.2, y + 0.05, z - 0.08))
        B.rbox(f'{name}_hskin', (0.5, 0.02, 0.46), (0, 0, 0), M('PeekSkin', '#e8b98c'), hd, 0.05)
        B.rbox(f'{name}_hhair', (0.52, 0.025, 0.14), (0, 0, 0.24), M('PeekHair', '#3a2a1a'), hd, 0.03)
        for sx in (-1, 1): T.sphere(f'{name}_he{sx}', 1.0, (sx * 0.1, 0.016, 0.04), M('FaceInk', B.INK), (0.035, 0.01, 0.06), seg=8, ring=6).parent = hd
        out['head'] = hd
    pv = out[1]
    for f, k in ((1, 1.0), (f_open, 1.0), (f_open + 2, 0.22), (f_open + 3, 0.3), (f_close - 2, 0.3), (f_close, 1.0)):
        pv.scale = (k, 1, 1); pv.keyframe_insert('scale', frame=f)
    pv.scale = (1, 1, 1)
    return out

def pigeon_walk(p, f0, f1, a, b, step=4):
    """Giant pigeon strutting a -> b: body glides, head bobs (thrust forward, hold while the body catches up), legs swing
    alternately, body rocks side to side."""
    a, b = Vector(a), Vector(b); d = b - a; rz = math.atan2(d.x, -d.y)
    root, head, body, u = p['root'], p['head'], p['body'], p['u']
    legs = [bpy.data.objects[f"{root.name}_leg{sx}"] for sx in (-1, 1)]
    for k, w in enumerate(p['wings']):          # walking: wings folded back along the body (W.pigeon builds them spread)
        sx = -1 if k == 0 else 1; w.rotation_euler = (rad(-8), rad(-sx * 12), rad(sx * 80))
    h0 = head.location.copy(); b0 = body.location.copy()
    f = f0; i = 0
    while f <= f1 + 0.01:
        t = (f - f0) / max(1e-6, f1 - f0); root.location = a.lerp(b, t); root.rotation_euler = (0, 0, rz)
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        s = 1 if i % 2 == 0 else -1
        for k, lg in enumerate(legs):
            lg.rotation_euler = (rad(22 * s * (1 if k == 0 else -1)), 0, 0); lg.keyframe_insert('rotation_euler', frame=f)
        body.location = b0 + Vector((0, 0, 0.03 * u)); body.rotation_euler = (0, rad(4 * s), 0)
        body.keyframe_insert('location', frame=f); body.keyframe_insert('rotation_euler', frame=f)
        body.location = b0 - Vector((0, 0, 0.02 * u)); body.keyframe_insert('location', frame=f + step / 2)
        # head: back (behind the body) at the step start, snaps forward by mid-step and holds
        head.location = h0 + Vector((0, 0.12 * u, -0.02 * u)); head.keyframe_insert('location', frame=f)
        head.location = h0 + Vector((0, -0.14 * u, 0.0)); head.keyframe_insert('location', frame=f + step * 0.4)
        f += step; i += 1
    body.location = b0; head.location = h0

def giant_donut(name='gdonut', loc=(15.0, -28.6, 0.0), r=1.1, tilt=0.0, rot_z=20.0):
    """The 10x donut from shot 01, lying flat on the road (origin at its centre: lifted by its tube radius)."""
    d = W.donut(name, r); d.location = (loc[0], loc[1], loc[2] + r * 0.48 + 0.02); d.rotation_euler = (rad(tilt), 0, rad(rot_z))
    return d

# ==================================================================================== SHOTS 14-15: NIGHT BEDROOM
BED_X0 = 81.05          # mattress west edge (bed frame x 81.0..82.1)
SEAT_Z = 0.60           # blanket top
def night_bedroom(room=0.22, slit=0.7, lamp=0.8, moon_key=60.0, fill=0.0, fill_loc=None):
    """W.bedroom() dimmed to a real night (the ceiling light read as daytime): ceiling light way down, warm desk lamp kept,
    a cool moonlight key through the curtain gap onto the bed, optional faint cool fill from the camera side."""
    W.bedroom()
    bpy.data.objects['bedroom_light'].data.energy *= room
    bpy.data.objects['moon_slit'].data.energy *= slit
    bpy.data.objects['desk_lamp'].data.energy *= lamp
    if moon_key:
        BT.area('moon_key', (80.3, 301.6, 2.1), moon_key, 0.5, (0.58, 0.7, 1.0), rot=(rad(-55), rad(-35), 0))
    if fill:
        BT.area('cam_fill', fill_loc or (80.6, 297.8, 1.6), fill, 1.0, (0.7, 0.78, 1.0), rot=(rad(75), 0, 0))

def tissue(name, loc, s=0.07, seed=0):
    r = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts: v.co *= 1 + 0.28 * math.sin(v.co.x * 7 + seed) * math.cos(v.co.y * 5 + 2 * seed)
    o = T.mesh_obj(name, bm, M('TissueW', '#f6f6f6', rough=0.9), smooth=False)
    o.location = (loc[0], loc[1], loc[2] + s * 0.6); o.scale = (s, s * r.uniform(0.8, 1.1), s * 0.7); o.rotation_euler = (0, 0, r.uniform(0, 3))
    return o

def tissue_mess():
    """Used tissues on the floor around the bed + a tissue box beside him on the mattress (three days of holding it in)."""
    spots = [(80.55, 299.25), (80.3, 299.75), (80.7, 300.35), (80.15, 300.05), (80.85, 299.0), (80.45, 300.7), (79.95, 299.45),
             (80.95, 300.0), (80.2, 298.85), (79.8, 300.3)]
    for k, (x, y) in enumerate(spots): tissue(f'q4_tissue{k}', (x, y, 0.0), 0.06 + 0.015 * (k % 3), seed=k)
    W.tissues('bed_tissues', (81.62, 300.46, 0.55))
    for k, (x, y) in enumerate([(81.75, 299.25), (81.85, 299.6)]): tissue(f'q4_btissue{k}', (x, y, SEAT_Z), 0.055, seed=20 + k)

def wall_calendar(loc=(82.19, 299.15, 1.62), n_x=3, f_pop=None):
    """Small calendar on the east wall (faces -X): red header, day grid, the first n_x days crossed out in red (numbers-free).
    f_pop = frames the X's pop in (one per X) or None = static."""
    root = B.empty('bcal', loc, rot=(0, 0, rad(-90)))
    B.rbox('bcal_back', (0.46, 0.02, 0.56), (0, 0.0, 0), M('CalPage', '#fffdf5', rough=0.6), root, 0.01)
    B.rbox('bcal_head', (0.46, 0.025, 0.12), (0, -0.003, 0.22), M('CalBack', '#c0392b', rough=0.6), root, 0.01)
    T.cyl('bcal_nail', 0.012, 0.012, 0.03, (0, -0.02, 0.3), M('LampBlk', '#222222'), seg=6, rot=(rad(90), 0, 0)).parent = root
    cells = []
    for j in range(4):
        for i in range(5):
            cx, cz = -0.17 + i * 0.085, 0.1 - j * 0.1
            T.box(f'bcal_c{j}{i}', (0.07, 0.006, 0.08), (cx, -0.012, cz), M('CalGrid', '#d9d4c7')).parent = root
            cells.append((cx, cz))
    Xs = []; Mr = M('CalX', '#d62828', rough=0.5)
    for k in range(n_x):
        cx, cz = cells[k]; g = B.empty(f'bcal_x{k}', (cx, -0.018, cz), root)
        for a in (45, -45):
            b = B.rbox(f'bcal_x{k}_{a}', (0.095, 0.008, 0.016), (0, 0, 0), Mr, g, 0.004); b.rotation_euler = (0, rad(a), 0)
        Xs.append(g)
    if f_pop:
        for g, f in zip(Xs, f_pop): A.pop([g], f, over=1.35, n=(1.5, 3))
    return root

def me_seated():
    """Me + the seat point on the bed edge (facing -X, west)."""
    c = W.me(); return c

def sit_pose(lean=12, twist=0, side=0, head=(10, 0, 0), lk=108, spread=6, **extra):
    """Sitting pose dict for the bed edge: thighs kept level whatever the body lean (ll = 90 + lean), shins tucked back
    against the bed frame (lk > 90) so the dangling feet read as resting against it."""
    d = dict(B.POSES['sit']); d.update(dict(ll=(90 + lean, spread), rl=(90 + lean, spread), lk=lk, rk=lk + 4,
                                           body=(lean, twist, side), head=head)); d.update(extra)
    return d

def place_seated(c, x, y, rot, pose):
    """Root so the thighs rest on the blanket top (B.sit_at formula, any pose)."""
    lift = pose.get('lift', 0.0); U = c.U
    c.root.location = (x, y, SEAT_Z + 0.49 * U - 2.0 * U - lift); c.root.rotation_euler = (0, 0, rad(rot)); c.pose(**pose)

def hold_pose(c, f, x, y, rot, pose, expr=None, face_x=-0.05, face_z=-0.24, left='bed', report=None):
    """Key a seated pose with the right hand pressed under the nose (forearm up) and the left hand flat on the mattress
    (or on the left thigh: left='thigh')."""
    place_seated(c, x, y, rot, pose)
    tgt = face_pt(c, face_x, face_z, 0.44)
    mR = solve_arm(c, 'R', tgt, fdir=(0, 0, 1), w=0.6)
    lt = left_target(c, left)
    mL = solve_arm(c, 'L', lt, fdir=(0, 0, -1), w=0.2, fwds=(0, 90), outs=(-10, 35), bends=(0, 110), tws=(-20, 20))
    c.key(f)
    if expr: c.face(f, expr)
    if report is not None: report.append((f, round(mR[0], 3), round(mL[0], 3)))
    return mR, mL

def left_target(c, where='bed'):
    U = c.U; P = _mb(c.root) @ _mb(c.pelvis)
    if where == 'bed':
        # beside the left hip on the blanket (hand block lying on it): left of the pelvis, slightly forward
        p = _mb(c.root) @ Vector((1.95 * U, -0.25 * U, 0)); return Vector((p.x, p.y, SEAT_Z + 0.21 * U))
    hipM = P @ _mb(c.hip['L']); kn = hipM @ _mb(c.kn['L'])
    mid = hipM.translation * 0.35 + kn.translation * 0.65          # on the thigh, near the knee
    return Vector((mid.x, mid.y, mid.z + 0.49 * U + 0.21 * U))

def rest_right(c, f, x, y, rot, pose, expr=None, left='bed'):
    """Key the seated pose with the right hand resting on the right thigh (let go of the nose) and the left on the bed."""
    place_seated(c, x, y, rot, pose)
    U = c.U; P = _mb(c.root) @ _mb(c.pelvis); hipM = P @ _mb(c.hip['R']); kn = hipM @ _mb(c.kn['R'])
    mid = hipM.translation * 0.35 + kn.translation * 0.65
    mR = solve_arm(c, 'R', Vector((mid.x, mid.y, mid.z + 0.49 * U + 0.21 * U)), fdir=(0, 0, -1), w=0.2, fwds=(0, 90), outs=(-10, 35), bends=(0, 110), tws=(-20, 20))
    mL = solve_arm(c, 'L', left_target(c, left), fdir=(0, 0, -1), w=0.2, fwds=(0, 90), outs=(-10, 35), bends=(0, 110), tws=(-20, 20))
    c.key(f)
    if expr: c.face(f, expr)
    return mR, mL
