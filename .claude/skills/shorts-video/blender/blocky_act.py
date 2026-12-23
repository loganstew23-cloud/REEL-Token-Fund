"""Reusable acting + render helpers for Roblox-style (blocky.py) shots.   import blocky_act as A
Moved out of out/taller-every-month/blender/kit_q1.py on 2026-12-20 (Sneeze Town) so every video's build agents share them:
  face_to / unwrap (turn to a point), sole_z + plant (key a pose with shoe soles exactly on the ground), walk (cycle with overrides),
  pop (pop-in), key_obj, linear, head_top, reach / reach_grid / arm_rest (put a hand or elbow on a target), laugh_point (crowd laugh),
  lean_paths + render_block (the a|b|c|<frame>|anim render switch every shotNN.py ends with).
"""
import bpy, math, os
from mathutils import Vector
import toolkit as T
import blocky as B

rad = math.radians

def face_to(a, b):
    """rot_z (deg) that makes a Blocky at a face the point b (0 = facing -Y)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

def unwrap(r, ref):
    """Angle r (deg) moved by whole turns to within 180 deg of ref (no long-way-round spins)."""
    return ref + ((r - ref + 180.0) % 360.0 - 180.0)

def sole_z(c):
    """Lowest world z of the two shoe soles (heel + toe + middle)."""
    bpy.context.view_layer.update(); U = c.U; z = 1e9
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        for y in (-0.6, -0.06, 0.48):
            z = min(z, (mw @ Vector((0, y * U, -1.0 * U))).z)
    return z

def plant(c, f, loc, rot_z, pose='stand', expr=None, ground=None, post=None, **over):
    """Key one pose with the soles exactly on `ground` (default loc z): pelvis lift solved after the pose.
    post(c) runs after the pose (e.g. arm_rest overriding an arm) and before the soles are solved."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot_z)); c.P(pose, **over)
    if post: post(c)
    g = loc[2] if ground is None else ground
    dz = g - sole_z(c); c.pelvis.location.z += dz
    c.key(f)
    if expr: c.face(f, expr)
    return c

def walk(c, f0, f1, a, b, period=10, rot_z=None, over=None, up=0.03, sw=26, expr=None, kn=45):
    """Walk cycle like B.walk but with per-key pose overrides (a function of the frame, or a dict)."""
    if c.look >= 2: return B.LK.gait(c, f0, f1, a, b, 'walk', period, rot_z, expr, min(1.5, sw / 26), min(1.5, up / 0.03), over)
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=20, re=20, ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0),
                 lk=kn * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=kn * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
                 body=(3, s * 5, 0), lift=(up if s == 0 else -up * 0.4), head=(-1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        c.pose(**d); c.key(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def pop(objs, f, axes='xyz', over=1.18, n=(2, 4)):
    """Pencil-mark pop-in: scale 0 at f, overshoot at f+n0, settle 1 at f+n1 (scale on `axes` only)."""
    for o in objs:
        base = o.scale.copy()
        def sc(k):
            if k < 0.01: return (0.001, 0.001, 0.001)          # hidden: every axis (a thin line would still show as a dot)
            return tuple((base[i] * k if 'xyz'[i] in axes else base[i]) for i in range(3))
        for ff, k in ((1, 0.0), (f, 0.0), (f + n[0], over), (f + n[1], 1.0)):
            if ff < 1: continue
            o.scale = sc(k); o.keyframe_insert('scale', frame=ff)
        o.scale = base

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

# ------------------------------------------------------------------------------------------------ render block
def lean_paths(s, diffuse=1, light_tree=False, glossy=None):
    """Per-shot render cost cut (kept by T.render_anim, which only lowers bounces): no light tree (few lights here) and
    one diffuse bounce. Brings a 60% single-thread frame under ~90 s."""
    c = s.cycles; c.use_light_tree = light_tree; c.diffuse_bounces = diffuse; c.max_bounces = min(c.max_bounces, diffuse + 2)
    if glossy is not None: c.glossy_bounces = glossy

def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        # stills use the same lean light paths as T.render_anim (what the queue renders), so checks + timings match the final
        c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
        c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
        c.caustics_reflective = False; c.caustics_refractive = False
        c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
        if os.environ.get('DB'): c.diffuse_bounces = int(os.environ['DB']); c.max_bounces = min(c.max_bounces, int(os.environ['DB']) + 1)
        if os.environ.get('LT'): c.use_light_tree = os.environ['LT'] == '1'
        if os.environ.get('GB'): c.glossy_bounces = int(os.environ['GB'])
        if os.environ.get('NOBLUR'): s.render.use_motion_blur = False          # profiling switches
        if os.environ.get('NODN'): s.cycles.use_denoising = False
        if os.environ.get('NODOF') and s.camera: s.camera.data.dof.use_dof = False
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)

def head_top(c, f, up=1.42):
    """World point on top of c's hair at frame f (after c's keys are in): neck space (0, 0, up*U)."""
    sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update()
    return c.neck.matrix_world @ Vector((0, 0, up * c.U))

def reach(c, side, target, f=None, fwd_range=(60, 175), iters=24, lock_y=False, point='hand', solve=0, lock_x=False, **pose):
    """Solve c's root xy (feet stay at the current root z) and one arm angle so the hand centre (point='hand') or the elbow
    joint (point='elbow') lands on `target`. solve = 0 -> the arm's forward angle, 1 -> its 'out' angle, searched in fwd_range
    (must raise the point monotonically). pose = the rest of the pose; the arm = la/ra = (fwd, out). Returns the solved angle."""
    target = Vector(target); key = 'la' if side == 'L' else 'ra'; arm = list(pose.pop(key, (90, 0))) + [0, 0]
    arm = arm[:3]; lo, hi = fwd_range; ang = (lo + hi) / 2
    def pt():
        bpy.context.view_layer.update()
        return c.hand_world(side) if point == 'hand' else c.el[side].matrix_world.translation.copy()
    for _ in range(iters):
        ang = (lo + hi) / 2; arm[solve] = ang; c.pose(**dict(pose, **{key: tuple(arm)}))
        for _ in range(3):
            d = target - pt()
            if not lock_x: c.root.location.x += d.x
            if not lock_y: c.root.location.y += d.y
        if pt().z < target.z: lo = ang
        else: hi = ang
    arm[solve] = ang; c.pose(**dict(pose, **{key: tuple(arm)}))
    if f is not None: c.key(f)
    return ang

def arm_rest(c, side, elbow, fdir, solve_x=True, iters=6):
    """Put c's elbow joint exactly on `elbow` (world) with the forearm lying along world direction fdir (e.g. flat on someone's
    head). Feet stay put in z and y; with solve_x the root slides along X so the upper arm (fixed length) can reach.
    Sets the shoulder + elbow rotations directly (rotation-matrix solve, Euler kept compatible with the current pose)."""
    from mathutils import Matrix
    sh, el = c.sh[side], c.el[side]; L = 0.75 * c.U; elbow = Vector(elbow); f = Vector(fdir).normalized()
    for _ in range(iters if solve_x else 1):
        bpy.context.view_layer.update(); S = sh.matrix_world.translation
        dz, dy = elbow.z - S.z, elbow.y - S.y; hx2 = L * L - dz * dz - dy * dy
        ux = math.copysign(math.sqrt(max(hx2, 0.0)), elbow.x - S.x)
        if solve_x: c.root.location.x += (elbow.x - ux) - S.x
    bpy.context.view_layer.update(); S = sh.matrix_world.translation
    u = (elbow - S).normalized()
    f = (f - u * f.dot(u) * 0.0).normalized()
    cl = max(-0.999, min(0.999, u.dot(f))); le = math.acos(cl)
    Ry = (u * cl - f) / math.sin(le); Rz = -u; Rx = Ry.cross(Rz)
    Rw = Matrix((Rx, Ry, Rz)).transposed()
    P = c.pelvis.matrix_world.to_3x3().normalized()
    Rl = P.inverted() @ Rw
    sh.rotation_euler = Rl.to_euler('XYZ', sh.rotation_euler); el.rotation_euler = (-le, 0, 0)
    return (elbow - S).length

def laugh_point(c, loc, rot0, f_turn, f_end, target, ground=0.12, f_start=1, idle='idle', idle_expr='smile', step=2, seed=0,
                expr_a='happy', expr_b='grin'):
    """Townsperson: idles facing rot0, then on f_turn snaps round to `target(f)` (a point, e.g. the hero), points and laughs
    (body bobbing, other hand on the belly, head thrown back), re-aiming every `step` frames until f_end."""
    plant(c, f_start, loc, rot0, idle, idle_expr, ground)
    if f_turn - 3 > f_start: plant(c, f_turn - 3, loc, rot0, idle, None, ground, head=(-4, 8 * (1 if seed % 2 else -1), 3))
    r = unwrap(face_to(loc, target(f_turn)), rot0)
    plant(c, f_turn - 1, loc, rot0 + (r - rot0) * 0.35, idle, 'open', ground, head=(-6, (r - rot0) * 0.4, 0))   # double-take
    k = 0; f = f_turn + 1
    while f <= f_end:
        r = unwrap(face_to(loc, target(f)), r); bob = (1 if k % 2 else -1)
        plant(c, f, loc, r, 'point', None, ground, la=(38, -22, 0), le=95, ra=(80 + 6 * bob, 6), re=4,
              body=(-7 + 5 * bob, -8, 2 * bob), head=(-14 - 4 * bob, 0, 5 * bob))
        if k % 2 == 0: c.face(f, expr_a if (k // 2) % 2 == 0 else expr_b)
        k += 1; f += step
    return c

def reach_grid(c, side, target, fwds=range(40, 181, 5), outs=range(-60, 91, 5), bends=(0, 20, 40, 60), **pose):
    """Brute-force arm angles (fwd, out, elbow bend) with the root fixed so the hand gets nearest to target.
    Returns (miss, fwd, out, bend); leaves c posed with the best."""
    key = 'la' if side == 'L' else 'ra'; ek = 'le' if side == 'L' else 're'; best = None; target = Vector(target)
    for b in bends:
        for o in outs:
            for fw in fwds:
                c.pose(**dict(pose, **{key: (fw, o), ek: b})); bpy.context.view_layer.update()
                m = (c.hand_world(side) - target).length
                if best is None or m < best[0]: best = (m, fw, o, b)
    m, fw, o, b = best; c.pose(**dict(pose, **{key: (fw, o), ek: b}))
    return best
