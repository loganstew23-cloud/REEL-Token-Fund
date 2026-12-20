"""Story kit for shots 01-04 of 'Taller Every Month, Part 2' (q1).   import kit_q1 as K
Helpers copied/adapted from Part 1 kits (never imported). World fixes for world.py / world2.py live here:
  fix_lamps()          Part 1 street lamps float 12 cm on the grass: drop them to z 0.
  clear_backyard(...)  move the back-yard tree + shed out of a giant's way (they clip his arms / legs).
  chairs_fix()         W2.classroom chairs are bare floating seat slabs: add 4 legs + a backrest to each.
Acting: sole_z / plant (feet on a surface), situp_key (lying -> sitting, hip fixed on the lawn), seat_key, talk, set_face_raw
(custom combos like a yawn: open mouth + shut eyes), bird + fly (little blocky birds with flapping wings), bake_follow (a prop
follows a hand after a frame), key_obj, linear. render_block (a/b/c/<frame>/anim; LEAN=1 -> single thread for honest timing).
"""
import bpy, math, os
from mathutils import Vector, Matrix
import toolkit as T, blocky as B
import world2 as W2
W = W2.W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ world fixes
def fix_lamps():
    for o in bpy.data.objects:
        if (o.name.startswith('lampN') or o.name.startswith('lampS')) and o.type == 'EMPTY' and '_' not in o.name:
            o.location.z = 0.0

def _move_root(name, loc):
    o = bpy.data.objects.get(name)
    if o is None: return
    if o.type == 'EMPTY': o.location = loc
    else: o.location = loc

def clear_backyard(tree=(12.0, 42.0, 0.0), shed=(-6.6, 42.6, 1.2)):
    """hh_tree2 (6, 36) and hh_shed (-4, 40) stand where a sitting/lying giant goes: move them to the yard corners."""
    t = bpy.data.objects.get('hh_tree2')
    if t: t.location = tree
    s = bpy.data.objects.get('hh_shed')
    if s: s.location = shed

def back_door():
    """The hero house back wall (y 27) has an empty door hole at x 0: a closed door leaf + trim (seen from the back yard)."""
    Mf = M('Frame#ffffff', '#ffffff', rough=0.4)
    B.rbox('bd_leaf', (0.98, 0.07, 2.08), (0.0, 27.02, 1.04), M('FrontDoor', '#2e6fa8', rough=0.35), None, 0.03)
    T.sphere('bd_knob', 0.05, (-0.38, 27.1, 1.0), M('Brass', '#d4a73a', rough=0.3, metal=0.8))
    for (sx, sz, x, z) in [(0.12, 2.2, -0.56, 1.1), (0.12, 2.2, 0.56, 1.1), (1.24, 0.12, 0.0, 2.16)]:
        T.box(f'bd_trim{x}{z}', (sx, 0.12, sz), (x, 27.12, z), Mf)
    B.rbox('bd_step', (1.6, 0.8, 0.18), (0.0, 27.5, 0.09), M('Concrete', '#cfcac0'), None, 0.03)
    for x in (-4.8, 4.2):     # plain back windows (day)
        W.window(f'bw_{x}', (x, 27.14, 1.65), 180, 1.4, 1.2, shutters='#2e6fa8')

def chairs_fix():
    """Classroom chairs: legs to the floor + a backrest (west side, behind the kid who faces east)."""
    Leg = M('DeskLeg', '#5d6d7e', metal=0.4); Mc = M('ChairBlue', '#2e86de')
    for i in range(3):
        for j in range(3):
            o = bpy.data.objects.get(f'chair{i}{j}')
            if not o: continue
            x, y = o.location.x, o.location.y
            for sx in (1, -1):
                for sy in (1, -1): T.box(f'cleg{i}{j}{sx}{sy}', (0.035, 0.035, 0.43), (x + sx * 0.19, y + sy * 0.19, 0.215), Leg)
            B.rbox(f'cback{i}{j}', (0.05, 0.42, 0.36), (x - 0.21, y, 0.68), Mc, None, 0.02)
            for sy in (1, -1): T.box(f'cbpost{i}{j}{sy}', (0.035, 0.035, 0.42), (x - 0.21, y + sy * 0.17, 0.65), Leg)

# ------------------------------------------------------------------------------------------------ props
def bird(name, c='#2e86de', belly='#f4f4f0', s=1.0):
    """Little blocky bird (beak at -Y). Returns (root, wingL pivot, wingR pivot)."""
    r = B.empty(name)
    Mb = M(f'Bird{c}', c, rough=0.5); Mw = M(f'BirdB{belly}', belly, rough=0.6)
    B.rbox(name + '_body', (0.16 * s, 0.26 * s, 0.16 * s), (0, 0, 0), Mb, r, 0.05 * s)
    B.rbox(name + '_belly', (0.12 * s, 0.16 * s, 0.03 * s), (0, -0.02 * s, -0.075 * s), Mw, r, 0.01 * s)
    B.rbox(name + '_head', (0.13 * s, 0.12 * s, 0.12 * s), (0, -0.14 * s, 0.08 * s), Mb, r, 0.04 * s)
    B.rbox(name + '_beak', (0.04 * s, 0.07 * s, 0.035 * s), (0, -0.22 * s, 0.07 * s), M('Beak', '#f39c12'), r, 0.01 * s)
    for sx in (1, -1):
        B.rbox(f'{name}_eye{sx}', (0.01 * s, 0.025 * s, 0.03 * s), (sx * 0.066 * s, -0.17 * s, 0.1 * s), M('BirdEye', '#111111'), r, 0.004 * s)
    B.rbox(name + '_tail', (0.1 * s, 0.14 * s, 0.03 * s), (0, 0.17 * s, 0.03 * s), Mb, r, 0.01 * s, rot=(rad(-20), 0, 0))
    wings = []
    for sx in (1, -1):
        p = B.empty(f'{name}_wp{sx}', (sx * 0.08 * s, 0, 0.04 * s), r)
        B.rbox(f'{name}_wing{sx}', (0.22 * s, 0.16 * s, 0.025 * s), (sx * 0.11 * s, 0.01 * s, 0), Mb, p, 0.01 * s)
        wings.append(p)
    return r, wings[0], wings[1]

def fly(b, pts, flap=(1, 1)):
    """b = (root, wL, wR); pts = [(f, (x, y, z), rot_z_deg, flapping?)]. Wings flap every frame while flying, folded otherwise."""
    r, wl, wr = b
    for f, p, rz, fl in pts:
        r.location = p; r.rotation_euler = (0, 0, rad(rz)); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
    f0 = min(p[0] for p in pts); f1 = max(p[0] for p in pts)
    flying = {}
    for i in range(len(pts) - 1):
        for f in range(pts[i][0], pts[i + 1][0] + 1): flying[f] = pts[i][3]
    for f in range(f0, f1 + 1):
        if flying.get(f):
            a = 70 if (f % 2) else -35
        else: a = -8
        wl.rotation_euler = (0, rad(-a), 0); wr.rotation_euler = (0, rad(a), 0)
        wl.keyframe_insert('rotation_euler', frame=f); wr.keyframe_insert('rotation_euler', frame=f)
    B.FACE.add(wl.name); B.FACE.add(wr.name)      # snap (constant) keys: crisp flaps

# ------------------------------------------------------------------------------------------------ acting helpers
def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

def sole_z(c):
    bpy.context.view_layer.update(); U = c.U; z = 1e9
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        for y in (-0.6, -0.06, 0.48):
            for x in (-0.45, 0.45):
                z = min(z, (mw @ Vector((x * U, y * U, -1.0 * U))).z)
    return z

def plant(c, f, loc, rot_z, pose='stand', expr=None, ground=None, post=None, **over):
    """Key one pose with the soles exactly on `ground` (default loc z)."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot_z)); c.P(pose, **over)
    if post: post(c)
    g = loc[2] if ground is None else ground
    c.pelvis.location.z += g - sole_z(c)
    c.key(f)
    if expr: c.face(f, expr)
    return c

def walk(c, f0, f1, a, b, period=10, rot_z=None, over=None, up=0.03, sw=26, kn=45, expr=None):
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

def situp_key(c, f, hip, a, rot_z=0.0, legs=None, knees=0.0, **pose):
    """Key c between lying on his back (a = 0, head toward the back, root rot x -90) and sitting upright (a = 90),
    legs straight out along the ground (knees=deg: thighs raised that much, shins back down), hip pivot fixed at `hip` (x, y, z ~0.5U). rot_z turns the whole thing
    (0 = sitting up facing -Y, lying with the head toward +Y)."""
    U = c.U; phi = rad(-(90.0 - a))
    d = dict(la=(0, 12), ra=(0, 12), le=10, re=10, ll=(a + knees, 5), rl=(a + knees, 5), lk=knees * 2.6, rk=knees * 2.6)
    if legs: d.update(legs)
    d.update(pose); lift = d.get('lift', 0.0)
    R = Matrix.Rotation(rad(rot_z), 3, 'Z') @ Matrix.Rotation(phi, 3, 'X')
    c.root.rotation_euler = (phi, 0, rad(rot_z))
    c.root.location = Vector(hip) - R @ Vector((0, 0, 2.0 * U + lift))
    c.pose(**d); c.key(f)
    return c

def seat_key(c, f, seat, rot_z=0.0, pose='sit', expr=None, **over):
    """B.sit_at + key (thighs on the surface)."""
    c.sit_at(seat, rot_z, pose, f, expr, **over); return c

def set_face_raw(c, f, mouth, eyes, brow=None):
    c.set_face(mouth, eyes, brow, f=f)

def talk(c, f0, f1, a='open', b='smile', step=2):
    f = f0; i = 0
    while f <= f1:
        c.face(f, a if i % 2 == 0 else b); f += step; i += 1

def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = tuple(rad(x) for x in rot); o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)

def linear(objs):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in B._fcurves(ad.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def bake_follow(obj, frames, target):
    """After B.finish(): key obj's world matrix each frame from target(f) -> Matrix (obj must be unparented). LINEAR keys."""
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update()
        m = target(f); obj.matrix_world = m
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)
    linear([obj])

def hand_mat(c, side='R', off=(0, 0, -0.9)):
    """World matrix of c's hand (elbow space, offset in U)."""
    return c.el[side].matrix_world @ Matrix.Translation(Vector(off) * c.U)

# ------------------------------------------------------------------------------------------------ render block
def render_block(s, mode, KEYF, script_file):
    W2.lean()
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
        return
    # stills: the same lean light paths as T.render_anim (what the queue renders), so checks + timings match the final
    c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
    c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
    if os.environ.get('LEAN'): s.render.threads_mode = 'FIXED'; s.render.threads = 1
    if os.environ.get('NOBLUR'): s.render.use_motion_blur = False
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)

def hide_breather_eyes():
    """world2 bug: in daylight the breather's closed rock lids read as green boxes stuck on the slope with yellow eye glow
    leaking round them (gives the twist away). Day shots: hide lids, eyes and pupils (plain mountain)."""
    for o in bpy.data.objects:
        if o.name.startswith(('lid_', 'eye_L', 'eye_R', 'pupil_')) and o.type == 'MESH':
            o.hide_render = True; o.hide_viewport = True

def move_obj(name, loc):
    o = bpy.data.objects.get(name)
    if o: o.location = loc

def far_ground():
    """W.town's ground box ends at y 240 and the mountains start at y ~380: a slit of sky showed under them. Fill it."""
    T.box('far_ground', (2400, 900, 0.2), (0, 700, -0.25), W.grass_mat())

def arm_rest(c, side, elbow, fdir, solve_x=True, iters=6):
    """(from Part 1 kit_q1) Put c's elbow joint exactly on `elbow` (world) with the forearm along world direction fdir.
    With solve_x the root slides along X so the upper arm (fixed length) can reach. Sets shoulder + elbow rotations."""
    sh, el = c.sh[side], c.el[side]; L = 0.75 * c.U; elbow = Vector(elbow); f = Vector(fdir).normalized()
    for _ in range(iters if solve_x else 1):
        bpy.context.view_layer.update(); S = sh.matrix_world.translation
        dz, dy = elbow.z - S.z, elbow.y - S.y; hx2 = L * L - dz * dz - dy * dy
        ux = math.copysign(math.sqrt(max(hx2, 0.0)), elbow.x - S.x)
        if solve_x: c.root.location.x += (elbow.x - ux) - S.x
    bpy.context.view_layer.update(); S = sh.matrix_world.translation
    u = (elbow - S).normalized()
    cl = max(-0.999, min(0.999, u.dot(f))); le = math.acos(cl)
    Ry = (u * cl - f) / math.sin(le); Rz = -u; Rx = Ry.cross(Rz)
    Rw = Matrix((Rx, Ry, Rz)).transposed()
    P = c.pelvis.matrix_world.to_3x3().normalized()
    Rl = P.inverted() @ Rw
    sh.rotation_euler = Rl.to_euler('XYZ', sh.rotation_euler); el.rotation_euler = (-le, 0, 0)
    bpy.context.view_layer.update()
    return (elbow - sh.matrix_world.translation).length

def solve_arm(c, side, local_pt, target, pose, fwds=range(10, 171, 8), outs=range(-50, 71, 10), bends=range(0, 141, 20), twist=0):
    """Grid-search the arm (fwd, out) + elbow bend so the elbow-space point local_pt (in U) lands on world `target`,
    the rest of `pose` fixed (root stays put). Refines once around the best. Returns (miss, arm, bend); leaves c posed."""
    key = 'la' if side == 'L' else 'ra'; ek = 'le' if side == 'L' else 're'; target = Vector(target); lp = Vector(local_pt) * c.U
    def ev(fw, o, b):
        c.pose(**dict(pose, **{key: (fw, o, twist), ek: b})); bpy.context.view_layer.update()
        return (c.el[side].matrix_world @ lp - target).length
    best = min(((ev(fw, o, b), fw, o, b) for b in bends for o in outs for fw in fwds))
    _, fw0, o0, b0 = best
    best = min(((ev(fw, o, b), fw, o, b) for b in range(max(0, b0 - 20), b0 + 21, 5) for o in range(o0 - 10, o0 + 11, 2)
                for fw in range(fw0 - 8, fw0 + 9, 2)))
    m, fw, o, b = best; c.pose(**dict(pose, **{key: (fw, o, twist), ek: b})); bpy.context.view_layer.update()
    return m, (fw, o, twist), b
