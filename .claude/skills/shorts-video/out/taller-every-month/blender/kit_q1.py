"""Story kit for shots 01-04 of 'Taller Every Month' (q1).   import kit_q1 as K
Only small story props + acting helpers; the shared world is world.py (never edited here). World workarounds live here:
  hide_party()       bedroom balloons + gifts exist only in shot 05: hide them (render) for shot 01.
  bedroom_hall()     the bedroom doorway opened onto empty sky/lawn: a short landing (floor, walls, ceiling, frame) behind it.
  downtown_plaza()   downtown shop fronts sit 5 m behind the sidewalk on bare grass (benches floated on it): pave y 7.15..12.
  court_fence()      the schoolyard court has no fence: a green chain-link fence along its back edge.
  move_barber_chair() the barber chair stands 0.3 m from the counter, too tight for the barber in front: slide chair + booster south.
Acting: plant() keys a pose with the shoe soles solved onto the ground (no floating / buried feet), walk() = B.walk with per-key
overrides, face_to(), pop() for the 'pencil marks appear' beats, scissors() + snip().
"""
import bpy, bmesh, math, os
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ world fixes / set dressing
def hide_party():
    for n in ('balloon', 'balloon2', 'gift1', 'gift2'):
        o = bpy.data.objects.get(n)
        if o:
            for x in [o] + list(o.children_recursive): x.hide_render = True; x.hide_viewport = True

def bedroom_hall(o=(0.0, 300.0, 0.0)):
    """Small landing behind the bedroom door (south wall y 297.9, door x 1.2): floor, back wall with a framed picture, side walls."""
    ox, oy, oz = o; y0 = oy - 2.1; xc = ox + 1.2
    Mw = M('LandingWall', '#f3e7cf', rough=0.8)
    T.box('land_floor', (3.0, 2.2, 0.1), (xc, y0 - 1.15, oz - 0.05), W.wood_floor())
    T.box('land_ceil', (3.0, 2.2, 0.1), (xc, y0 - 1.15, oz + 2.75), W.white())
    T.box('land_back', (3.0, 0.12, 2.8), (xc, y0 - 2.2, 1.4), Mw)
    for s in (-1, 1): T.box(f'land_side{s}', (0.12, 2.2, 2.8), (xc + s * 1.5, y0 - 1.15, 1.4), Mw)
    B.rbox('land_pic', (0.7, 0.04, 0.5), (xc - 0.1, y0 - 2.12, 1.55), W.white(), None, 0.02)
    T.box('land_pic_in', (0.6, 0.02, 0.4), (xc - 0.1, y0 - 2.1, 1.55), M('PicSea', '#5dade2', rough=0.4))
    T.box('land_pic_sun', (0.14, 0.022, 0.14), (xc + 0.08, y0 - 2.095, 1.62), M('PicSun', '#f7dc6f', rough=0.4))
    W.area('land_light', (xc, y0 - 1.1, 2.6), 40, 1.0)

def mark_labels_right(dx=-0.30, scale=1.3):
    """world.height_marks puts the labels at mark x + 0.27, i.e. under the bedroom door trim (cut in half): move them to the
    other side of the marks (x - 0.30, screen-right seen from the room) and enlarge them a little."""
    for o in bpy.data.objects:
        if o.name.startswith('markt'):
            o.location.x = W.H['marks_x'] + dx; o.scale = (scale,) * 3
    # 4'11" and 5'0" are 3.5 cm apart: their labels overlapped -> spread them
    a, b = bpy.data.objects.get('markt2'), bpy.data.objects.get('markt3')
    if a and b: a.hide_render = True; b.location.z += 0.05     # 4'11" label dropped (no room), 5'0" lifted

def pencil_on_string(x, y, z_nail, length=0.42):
    """Family height-chart pencil: a nail in the wall, a string, a yellow pencil hanging from it (touching, not floating)."""
    Mn = M('Nail', '#9aa3a8', rough=0.3, metal=0.9)
    T.cyl('pn_nail', 0.008, 0.008, 0.05, (x, y + 0.025, z_nail), Mn, seg=8, rot=(rad(90), 0, 0))
    T.tube('pn_string', [(x, y + 0.045, z_nail - 0.005), (x + 0.004, y + 0.03, z_nail - length * 0.5), (x, y + 0.02, z_nail - length + 0.01)], 0.0025, M('String', '#eeeeee'))
    p = B.empty('pn_pencil', (x, y + 0.02, z_nail - length))
    T.cyl('pn_body', 0.011, 0.011, 0.16, (0, 0, -0.08), M('PencilYellow', '#f5c518', rough=0.5), seg=6).parent = p
    T.cyl('pn_tip', 0.011, 0.002, 0.03, (0, 0, -0.175), M('PencilWood', '#e9c79a', rough=0.7), seg=6).parent = p
    T.cyl('pn_eraser', 0.0115, 0.0115, 0.025, (0, 0, 0.012), M('Eraser', '#f28b9b', rough=0.7), seg=12).parent = p
    return p

def morning_sun(o=(0.0, 300.0, 0.0), energy=160):
    """Warm low morning sun through the north window, falling on the height-mark wall (south)."""
    ox, oy, oz = o
    ld = bpy.data.lights.new('MorningSun', 'SPOT'); ld.energy = energy * T.gain(); ld.color = (1.0, 0.78, 0.52)
    ld.spot_size = rad(38); ld.spot_blend = 0.35; ld.shadow_soft_size = 0.25
    s = bpy.data.objects.new('MorningSun', ld); T.link(s); s.location = (ox - 0.9, oy + 4.6, oz + 2.5)
    T.aim(s, Vector((ox + 0.2, oy - 1.6, 0.4)))
    return s

def downtown_plaza(x0=60.0, x1=112.0):
    """Paving between the sidewalk and the shop fronts (y 7.15 .. 12.0), top z 0.12, same slabs as the sidewalk."""
    T.box('plaza', (x1 - x0, 4.9, 0.14), ((x0 + x1) / 2, 9.6, 0.05), W.walk_mat())
    # planters along the shop fronts (life + depth)
    for k, x in enumerate((70.5, 82.0, 93.5, 105.0)):
        if x0 < x < x1:
            B.rbox(f'planter{k}', (1.0, 0.6, 0.5), (x, 11.55, 0.37), M('Planter', '#8d6e63', rough=0.7), None, 0.04)
            W.bush(f'planterb{k}', (x, 11.55, 0.55), 0.55, '#5cbf45')

def court_fence(x0=-150.0, x1=-128.0, y=26.6, h=2.6):
    """Green chain-link fence: posts, top rail, see-through diamond mesh."""
    Mp = M('FencePost', '#2e7d4f', rough=0.4, metal=0.4)
    n = int((x1 - x0) / 2.75)
    for k in range(n + 1):
        T.cyl(f'cf_post{k}', 0.05, 0.05, h, (x0 + k * (x1 - x0) / n, y, h / 2), Mp, seg=10)
    T.cyl('cf_rail', 0.035, 0.035, x1 - x0, ((x0 + x1) / 2, y, h - 0.03), Mp, seg=10, rot=(0, rad(90), 0))
    m = bpy.data.materials.new('ChainLink'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    out = N['Material Output']; p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*B.lin('#3c8a5e'), 1)
    p.inputs['Metallic'].default_value = 0.5; p.inputs['Roughness'].default_value = 0.4
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, rad(45), 0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = N.new('ShaderNodeTexBrick'); br.offset = 0.0; br.inputs['Scale'].default_value = 9.0; br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (0, 0, 0, 1); br.inputs['Mortar'].default_value = (1, 1, 1, 1)
    L.new(mp.outputs[0], br.inputs['Vector'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(br.outputs['Color'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(p.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    mesh = T.box('cf_mesh', (x1 - x0, 0.01, h - 0.1), ((x0 + x1) / 2, y, (h - 0.1) / 2), m)
    mesh.visible_shadow = False
    return mesh

def move_barber_chair(dy=-0.5):
    """Slide the barber chair and its booster south (room for the barber in front of the chair). Returns the new booster top."""
    W.H['chair'].location.y += dy; W.H['booster'].location.y += dy; W.H['booster_top'] = W.H['booster_top'] + Vector((0, dy, 0))
    hf = bpy.data.objects.get('hair_floor')
    if hf: hf.location.y += dy
    return W.H['booster_top']

# ------------------------------------------------------------------------------------------------ props
def scissors(name='scissors'):
    """Barber scissors: two thin chrome blades on a pivot + two black finger rings. Returns (root, bladeA, bladeB).
    Root origin = the pivot; blades point along local -Z (out of the fist when held with W.hold rot (0,0,0))."""
    Mc = M('Chrome', '#dfe6ea', rough=0.2, metal=0.9); Mk = M('ScissorRing', '#1b1b1f', rough=0.4)
    root = B.empty(name)
    out = []
    for k, s in enumerate((1, -1)):
        piv = B.empty(f'{name}_piv{k}', (0, 0, 0), root)
        bm = bmesh.new()   # tapered thin blade, 0.15 long, from pivot down to the tip
        P = [(-0.004, 0, 0.0), (0.012 * s, 0, 0.0), (0.006 * s, 0, -0.15), (0.0, 0, -0.152)]
        v = [bm.verts.new(p) for p in P]; bm.faces.new(v)
        bl = T.mesh_obj(f'{name}_blade{k}', bm, Mc); bl.modifiers.new('s', 'SOLIDIFY').thickness = 0.006; bl.parent = piv
        T.tube(f'{name}_ring{k}', [(0.0, 0, 0.0), (0.03 * s, 0, 0.03), (0.045 * s, 0, 0.075), (0.02 * s, 0, 0.09), (0.004 * s, 0, 0.05)], 0.006, Mk, piv)
        T.sphere(f'{name}_screw{k}', 0.007, (0, -0.004, 0), Mc, seg=8, ring=6).parent = piv
        out.append(piv)
    return root, out[0], out[1]

def snip(blades, frames, open_deg=22):
    """Key the scissors opening / closing: frames = list of (f, open?)."""
    a, b = blades
    for f, op in frames:
        ang = rad(open_deg if op else 2)
        a.rotation_euler = (0, ang, 0); b.rotation_euler = (0, -ang, 0)
        a.keyframe_insert('rotation_euler', frame=f); b.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------------------------------------ acting helpers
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
