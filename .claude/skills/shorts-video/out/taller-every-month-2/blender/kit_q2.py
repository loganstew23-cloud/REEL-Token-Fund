"""Story kit for shots 05-08 of 'Taller Every Month, Part 2' (q2).   import kit_q2 as K
Helpers copied from Part 1's kits (plant on a surface, reach, render block with lean paths) plus what these shots need:
  fix_lamps()            world.street() lamps float 12 cm on the grass verge: drop their roots to z 0.
  giant_fingers(c, 'R')  the blocky fist + an index finger and a thumb (keyable: H['fing_idx'], H['fing_thumb'] pivots) so the giant
                         can pinch a cat with two fingers, pat a head with one fingertip and point at the lens.
  brow_up(c)             adds a raised-eyebrows face group 'brow_up' (Roblox brows lifted): c.set_face('smirk','eyes','brow_up', f=..)
  shoelace(c, 'R')       white laces across the giant sneaker + a long loose lace end lying on the lawn (H['lace_end'] pivot).
  look_at(c, target)     head=(nod, turn, 0) so c's face points at a world point for the CURRENT body pose.
  aim_arm(c, side, tgt)  shoulder rotation so a straight arm points at a world point (pointing at the camera).
  tree_branch(...)       a branch poking out of W.tree's crown near the top (the cat sits on it).
World bugs worked around here (world.py / world2.py untouched): lamps float (fix_lamps); W.tree has no branches.
"""
import bpy, math, os
from mathutils import Vector, Matrix
import toolkit as T, blocky as B
import world2 as W2
W = W2.W
rad = math.radians
M = B.mat
H = W.H

# ------------------------------------------------------------------------------------------------ world fixes
def fix_lamps():
    for o in bpy.data.objects:
        if (o.name.startswith('lampN') or o.name.startswith('lampS')) and o.type == 'EMPTY' and '_' not in o.name:
            o.location.z = 0.0

def hide(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            for x in [o] + list(o.children_recursive): x.hide_render = True; x.hide_viewport = True

def tree_branch(name, tree_root, h, side=(1, 0), z=0.86, length=3.2, r=0.16):
    """A bark branch sticking out of W.tree's crown near the top, tip end flat enough for a cat. Returns the tip (world)."""
    bpy.context.view_layer.update()
    base = tree_root.matrix_world.translation
    dx, dy = Vector((side[0], side[1], 0)).normalized().xy
    p0 = base + Vector((dx * 0.3, dy * 0.3, h * (z - 0.08)))
    p1 = base + Vector((dx * length * 0.55, dy * length * 0.55, h * z))
    p2 = base + Vector((dx * length, dy * length, h * z + 0.15))
    T.tube(name, [tuple(p0), tuple(p1), tuple(p2)], r, M('Bark', '#8a5a36', rough=0.9))
    T.sphere(name + '_leaf', 0.3, tuple(p2 + Vector((dx * 0.25, dy * 0.25, 0.1))), M('Leaf1', '#5cbf45', rough=0.8), seg=10, ring=6)
    for k, t in enumerate((0.7, 0.9)):     # two small leaf tufts along it
        q = p1.lerp(p2, t); T.sphere(f'{name}_tuft{k}', 0.22, tuple(q + Vector((0, 0, r + 0.12))), M('Leaf1', '#5cbf45', rough=0.8), seg=8, ring=6)
    q = p1.lerp(p2, 0.55); return q + Vector((0, 0, r * 0.8))       # the cat's seat: past the crown, before the tip

def big_tape(name, length, ft_per_m=2.8, w=0.42):
    """W2.tape_measure, but wide enough to read in a wide 9:16 frame: tape `w` m wide, a tick every foot, big numbers every 10 ft
    (numbers are the only writing allowed). Case at the bottom (z 0), hook on top. Returns root."""
    root = B.empty(name)
    Y = M('TapeYellow', '#f7c815', rough=0.45); K = M('TapeInk', '#111111', rough=0.6)
    T.box(name + '_tape', (w, 0.02, length), (0, 0, length / 2), Y).parent = root
    nft = int(length * ft_per_m)
    for f in range(1, nft + 1):
        z = f / ft_per_m; big = f % 10 == 0; half = f % 5 == 0
        lw = w * (0.55 if big else (0.38 if half else 0.24))
        T.box(f'{name}_t{f}', (lw, 0.026, 0.035), (-w / 2 + lw / 2, -0.003, z), K).parent = root
        if big: W.text(f'{name}_n{f}', str(f), (w * 0.12, -0.016, z + 0.16), (90, 0, 0), 0.27, K, root, extrude=0.004)
    B.rbox(name + '_case', (0.62, 0.32, 0.62), (0, 0, 0.31), M('TapeCase', '#f39c12', rough=0.4), root, 0.07)
    T.cyl(name + '_casehub', 0.16, 0.16, 0.34, (0, 0, 0.31), M('TapeHub', '#2b2b2b', rough=0.5), rot=(rad(90), 0, 0)).parent = root
    B.rbox(name + '_hook', (w + 0.06, 0.1, 0.06), (0, -0.03, length), M('TapeMetal', '#b8bcc2', metal=0.8, rough=0.3), root, 0.0)
    return root

# ------------------------------------------------------------------------------------------------ rig additions
def giant_fingers(c, side='R'):
    """Index finger + thumb on c's hand (blocky fist). Pivots at the fist: rotation x folds them (0 = straight out of the fist,
    along the forearm). H['fing_idx'], H['fing_thumb']. Thumb sits on the +X (inner) side for the right hand."""
    U = c.U; e = c.el[side]; Msk = M(f'skin{W.SKIN_HERO}', W.SKIN_HERO); sx = 1 if side == 'R' else -1
    pi = B.empty(f'{c.name}.fidx', (sx * 0.22 * U, -0.22 * U, -1.02 * U), e)
    B.rbox(f'{c.name}.fidx_m', (0.27 * U, 0.27 * U, 0.62 * U), (0, 0, -0.27 * U), Msk, pi, 0.1 * U)
    B.rbox(f'{c.name}.fnail', (0.18 * U, 0.03 * U, 0.16 * U), (0, -0.135 * U, -0.48 * U), M('Nail', '#f7d9bd', rough=0.4), pi, 0.03 * U)
    pt = B.empty(f'{c.name}.fthumb', (sx * 0.38 * U, -0.1 * U, -0.86 * U), e)
    B.rbox(f'{c.name}.fthumb_m', (0.25 * U, 0.25 * U, 0.48 * U), (0, 0, -0.2 * U), Msk, pt, 0.1 * U)
    H['fing_idx'], H['fing_thumb'] = pi, pt
    # rest: thumb tucked against the fist, index straight
    pt.rotation_euler = (0, rad(-sx * 70), 0)
    return pi, pt

def key_thumb(f, out=True, side='R'):
    pt = H['fing_thumb']; sx = 1 if side == 'R' else -1
    pt.rotation_euler = (rad(-10), rad(sx * 8), 0) if out else (0, rad(-sx * 75), 0)
    pt.keyframe_insert('rotation_euler', frame=f)

def key_index(f, curl=0.0):
    pi = H['fing_idx']; pi.rotation_euler = (rad(-curl), 0, 0); pi.keyframe_insert('rotation_euler', frame=f)

def brow_up(c):
    """Raised, slightly arched brows ('eyebrows up'): face group 'brow_up' (snaps like every expression part)."""
    U, hr, hh = c.U, c.hr, c.hh; n = c.name; K = M('FaceInk', B.INK, rough=0.35, haze=False)
    zc = hh / 2 + 0.04 * U; ez = zc + 0.16 * U; ex = 0.26 * U
    ys = lambda x: -math.sqrt(max(hr * hr - x * x, 0)) - 0.012 * U
    g = B.empty(f'{n}.f_brow_up', (0, 0, 0), c.head); B.FACE.add(g.name); c.faces['brow_up'] = g
    for s in (1, -1):
        x = s * ex; z = ez + 0.42 * U
        pts = [(x - 0.15 * U, ys(x - 0.15 * U) + 0.01 * U, z - 0.03 * U), (x, ys(x) + 0.0 * U, z + 0.03 * U),
               (x + 0.15 * U, ys(x + 0.15 * U) + 0.01 * U, z - 0.03 * U)]
        T.tube(f'{g.name}_{s}', pts, 0.04 * U, K, g)
    g.scale = (0.001,) * 3
    return g

def face3(c, f, mouth, eyes, brow=None):
    c.set_face(mouth, eyes, brow, f=f)

def shoelace(c, side='R'):
    """White laces over the giant's sneaker + a loose lace end (pivot H['lace_end']) lying out on the lawn."""
    U = c.U; k = c.kn[side]; Mw = M('Lace', '#ffffff', rough=0.6)
    for i in range(3):
        B.rbox(f'{c.name}.lace{i}', (0.62 * U, 0.06 * U, 0.05 * U), (0, (-0.18 - 0.14 * i) * U, -0.73 * U), Mw, k, 0.02 * U)
    # loose end: from the bow on top of the shoe, out and down to the ground
    le = B.empty(f'{c.name}.lace_end', (-0.3 * U if side == 'R' else 0.3 * U, -0.2 * U, -0.74 * U), k); H['lace_end'] = le
    return le

def lace_curve(name, p_from, p_to, sag=0.25, r=0.035):
    """Static lace tube between two world points (sagging)."""
    a, b = Vector(p_from), Vector(p_to); mid = (a + b) / 2 + Vector((0, 0, -sag))
    return T.tube(name, [tuple(a), tuple(a.lerp(mid, 0.6)), tuple(mid), tuple(mid.lerp(b, 0.5)), tuple(b)], r, M('Lace', '#ffffff', rough=0.6))

def bake_tube(name, pts_fn, f0, f1, n=6, r=0.035, mat=None):
    """A tube whose points follow pts_fn(f) -> list of world points (n points), baked per key frame with shape keys."""
    m = mat or M('Lace', '#ffffff', rough=0.6)
    bpy.context.scene.frame_set(f0); P0 = pts_fn(f0)
    o = T.tube(name, [tuple(p) for p in P0], r, m)
    return o

# ------------------------------------------------------------------------------------------------ acting helpers
def sole_z(c):
    bpy.context.view_layer.update(); U = c.U; z = 1e9
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        for y in (-0.6, -0.06, 0.48):
            for x in (-0.45, 0.45):
                z = min(z, (mw @ Vector((x * U, y * U, -1.0 * U))).z)
    return z

def plant(c, f, loc, rot_z, pose='stand', expr=None, ground=None, post=None, **over):
    """Key one pose with the soles on `ground` (default loc z): pelvis lift solved after the pose. post(c) runs before solving."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot_z)); c.P(pose, **over)
    if post: post(c)
    g = loc[2] if ground is None else ground
    dz = g - sole_z(c); c.pelvis.location.z += dz
    c.key(f)
    if expr: c.face(f, expr)
    return c

def knees_z(c):
    """Lowest world z of the lower legs (kneeling: the shins lie on the ground)."""
    bpy.context.view_layer.update(); z = 1e9
    for sd in ('L', 'R'):
        o = bpy.data.objects[f'{c.name}.lleg{sd}']
        z = min(z, min((o.matrix_world @ Vector(v)).z for v in o.bound_box))
    return z

def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

def look_at(c, target, tilt=0.0, up=0.75):
    """(nod, turn, tilt) for c's head to face `target` given the current pelvis pose (call after c.pose / c.P)."""
    bpy.context.view_layer.update()
    P = c.pelvis.matrix_world; eye = c.neck.matrix_world @ Vector((0, 0, up * c.U))
    d = P.to_3x3().normalized().inverted() @ (Vector(target) - eye); d.normalize()
    turn = math.degrees(math.atan2(d.x, -d.y)); nod = -math.degrees(math.asin(max(-1, min(1, d.z))))
    return (nod, turn, tilt)

def aim_arm(c, side, target, twist=0.0):
    """Rotate c's shoulder so the straight arm (elbow 0) points at `target` (world). Sets rotation_euler directly."""
    bpy.context.view_layer.update()
    sh = c.sh[side]; S = sh.matrix_world.translation; d = (Vector(target) - S).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((0, 1, 0))
    z = -d; x = up.cross(z).normalized(); y = z.cross(x)
    Rw = Matrix((x, y, z)).transposed()
    if twist: Rw = Rw @ Matrix.Rotation(rad(twist), 3, 'Z')
    Ppar = sh.parent.matrix_world.to_3x3().normalized()
    sh.rotation_euler = (Ppar.inverted() @ Rw).to_euler('XYZ', sh.rotation_euler)
    c.el[side].rotation_euler = (0, 0, 0)

def reach(c, side, target, iters=30, **pose):
    """Search (fwd, out, bend) so the hand centre lands nearest `target` with the root fixed. Leaves c posed. Returns miss."""
    key = 'la' if side == 'L' else 'ra'; ek = 'le' if side == 'L' else 're'; target = Vector(target); best = None
    for b in (0, 20, 40, 60, 80):
        for o in range(-60, 91, 10):
            for fw in range(-20, 181, 10):
                c.pose(**dict(pose, **{key: (fw, o), ek: b})); bpy.context.view_layer.update()
                m = (c.hand_world(side) - target).length
                if best is None or m < best[0]: best = (m, fw, o, b)
    m, fw, o, b = best
    for step in (5, 2.5, 1.25):
        for _ in range(3):
            for dfw, do, db in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (0, 0, step), (0, 0, -step)):
                c.pose(**dict(pose, **{key: (fw + dfw, o + do), ek: b + db})); bpy.context.view_layer.update()
                mm = (c.hand_world(side) - target).length
                if mm < m: m, fw, o, b = mm, fw + dfw, o + do, b + db
    c.pose(**dict(pose, **{key: (fw, o), ek: b}))
    return m, (fw, o), b

def fingertip(c, side='R'):
    """World position of the straight index fingertip (giant_fingers)."""
    bpy.context.view_layer.update(); sx = 1 if side == 'R' else -1
    return c.el[side].matrix_world @ Vector((sx * 0.22 * c.U, -0.22 * c.U, -1.62 * c.U))

_WARM = {}
def reach_tip(c, side, target, fwds=range(-90, 181, 15), outs=range(-45, 91, 15), bends=(0, 40, 80), warm=True, **pose):
    """Arm angles (fwd, out, bend) that put the index fingertip nearest `target`, root fixed. Leaves c posed; returns the pose dict.
    Coarse grid on the first call per character+side, then warm-started coordinate descent (fast)."""
    key = 'la' if side == 'L' else 'ra'; ek = 'le' if side == 'L' else 're'; target = Vector(target)
    def ev(fw, o, b):
        c.pose(**dict(pose, **{key: (fw, o), ek: b})); return (fingertip(c, side) - target).length
    wk = (c.name, side)
    m = 1e9
    if warm and wk in _WARM:
        fw, o, b = _WARM[wk]; m = ev(fw, o, b); steps = (20, 10, 5, 2.5, 1.0)
    if m > 0.6:
        best = None
        for b in bends:
            for o in outs:
                for fw in fwds:
                    m = ev(fw, o, b)
                    if best is None or m < best[0]: best = [m, fw, o, b]
        m, fw, o, b = best; steps = (7.5, 4, 2, 1.0)
    for step in steps:
        for _ in range(6):
            moved = False
            for dfw, do, db in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (0, 0, step), (0, 0, -step)):
                mm = ev(fw + dfw, o + do, min(150, max(0, b + db)))
                if mm < m - 1e-4: m, fw, o, b = mm, fw + dfw, o + do, min(150, max(0, b + db)); moved = True
            if not moved: break
    _WARM[wk] = (fw, o, b)
    d = dict(pose, **{key: (fw, o), ek: b}); c.pose(**d); d['_miss'] = m
    return d

def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = tuple(rad(a) for a in rot); o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)

def linear(objs):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in B._fcurves(ad.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def tail_flick(tail, f0, f1, step=3, amp=28):
    i = 0; f = f0
    while f <= f1:
        tail.rotation_euler = (rad(8), rad(amp * (1 if i % 2 else -1)), 0); tail.keyframe_insert('rotation_euler', frame=f); f += step; i += 1

# ------------------------------------------------------------------------------------------------ render block
INFO_PREFIX = ('cat', 'hero.neck', 'hero.head')
def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    W2.lean()
    if mode == 'info':
        for f in sorted(set(KEYF.values())):
            s.frame_set(f); bpy.context.view_layer.update()
            print('INFO frame', f, 'cam', tuple(round(v, 2) for v in s.camera.matrix_world.translation))
        for o in bpy.data.objects:
            if o.name.startswith(INFO_PREFIX) and o.type in ('MESH', 'CURVE', 'EMPTY'):
                print('INFO', o.name, tuple(round(v, 2) for v in o.matrix_world.translation), tuple(round(v, 2) for v in o.dimensions))
        return
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
        c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
        c.caustics_reflective = False; c.caustics_refractive = False
        c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
        if os.environ.get('ONE'): s.render.threads_mode = 'FIXED'; s.render.threads = 1
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
