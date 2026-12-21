"""Story helpers for shots 05-08 (q2) of 'In This Town, The Sky Is Made of Glass'.   import kit_q2 as K
- globe motion: G (per-frame globe state you key yourself) -> town<->world maths for cameras that follow the tilting town
- cameras: cam_key_up (look-at with an explicit up vector + roll), so cameras can roll or look straight up without flips
- people: hang_key (grip a point with both hands, body along any 'up' direction: sliding / hanging / upside down)
- houses: free_stakes (ropes stretch when a house moves), tumble_path (a house rolling end over end like a die)
- kitchen: family table set (stools, mugs, spoon, fridge door, wall clock, pendant lamp), KitRoot shake
- crack: jagged emissive crack on the glass sphere that races out from a point (main fronts + branches) + light leak
- haze_not_lights (render cost fix from taller-every-month kit_q2)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
import world as W
import toolkit as T
import blocky as B
import blocky_town as BT

rad = math.radians
M = B.mat

# ======================================================================================== render cost
GLOWS = ('Bulb', 'WinWarm', 'StarGold', 'Crack', 'BulbGlow', 'LampGlow', 'FridgeGlow')
def haze_not_lights():
    n = 0
    for m in bpy.data.materials:
        if m.name.startswith(GLOWS): continue
        try: m.cycles.emission_sampling = 'NONE'; n += 1
        except Exception: pass
    return n

# ======================================================================================== globe maths
class Globe:
    """Per-frame globe state: fn(f) -> (loc (world), rot (deg XYZ)). key() writes a key on EVERY frame (so the eased Bezier
    between them adds nothing) and mat(f) gives the exact matrix for camera / people maths."""
    def __init__(self, fn): self.fn = fn
    def mat(self, f):
        loc, rot = self.fn(f)
        return Matrix.Translation(Vector(loc)) @ Euler([rad(a) for a in rot], 'XYZ').to_matrix().to_4x4()
    def town(self, f): return self.mat(f) @ Matrix.Translation((0, 0, -W.CZ))
    def w(self, f, p): return self.town(f) @ Vector(p)            # town-local point -> world
    def key(self, f0, f1):
        g = W.H['globe']
        for f in range(f0, f1 + 1):
            loc, rot = self.fn(f); g.location = loc; g.rotation_euler = [rad(a) for a in rot]
            g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def interp(keys, f, fn=smooth):
    """Piecewise eased interpolation through [(frame, value), ...] (value may be a number or tuple)."""
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = fn((f - f0) / (f1 - f0))
            if isinstance(v0, (tuple, list, Vector)): return tuple(a + (b - a) * t for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * t
    return keys[-1][1]

# ======================================================================================== camera
def look_quat(d, up=(0, 0, 1), roll=0.0):
    d = Vector(d).normalized(); up = Vector(up)
    z = -d; x = up.cross(z)
    if x.length < 1e-6: x = Vector((1, 0, 0)).cross(z)
    x.normalize(); y = z.cross(x)
    q = Matrix((x, y, z)).transposed().to_quaternion()
    if roll: q = q @ Quaternion((0, 0, 1), rad(roll))
    return q

def cam_key_up(cam, f, loc, look, up=(0, 0, 1), roll=0.0, lens=None, focus=None, fstop=None):
    """Like T.cam_key but with an explicit screen-up vector and a roll (deg, + = image turns clockwise)."""
    cam.location = Vector(loc)
    cam.rotation_euler = look_quat(Vector(look) - Vector(loc), up, roll).to_euler('XYZ', cam.rotation_euler)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    c = cam.data
    if lens is not None: c.lens = lens; c.keyframe_insert('lens', frame=f)
    if focus is not None:
        c.dof.use_dof = True
        c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (Vector(focus) - Vector(loc)).length
        c.dof.keyframe_insert('focus_distance', frame=f)
    if fstop is not None: c.dof.aperture_fstop = fstop; c.dof.keyframe_insert('aperture_fstop', frame=f)

def visible(s, cam, names_pts):
    """Print where points land in frame (0..1) at the current frame: [(label, world point)]."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update()
    for n, p in names_pts:
        q = w2c(s, cam, Vector(p)); print('  VIS', n, round(q.x, 2), round(q.y, 2), 'd', round(q.z, 1))

# ======================================================================================== people
def mat_from(up, fwd):
    """Rotation whose +Z = up and whose -Y (Blocky facing) = fwd (fwd made perpendicular to up)."""
    z = Vector(up).normalized(); fw = Vector(fwd); fw = (fw - z * fw.dot(z)).normalized()
    y = -fw; x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed()

def hands_mid(c):
    bpy.context.view_layer.update()
    return (c.hand_world('L') + c.hand_world('R')) * 0.5

def hang_key(c, f, grip, up, fwd, pose, expr=None, parent_inv=None, one_hand=None):
    """Key c with both hands (or one_hand 'L'/'R') on `grip` (parent space), body axis = up, facing fwd (parent space)."""
    R = mat_from(up, fwd); c.root.rotation_euler = R.to_euler('XYZ', c.root.rotation_euler)
    c.root.location = Vector(grip); c.pose(**pose); bpy.context.view_layer.update()
    pinv = c.root.parent.matrix_world.inverted() if c.root.parent else Matrix.Identity(4)
    h = pinv @ (c.hand_world(one_hand) if one_hand else hands_mid(c))
    c.root.location = Vector(grip) + (Vector(grip) - h); c.key(f)
    if expr: c.face(f, expr)

def mouth_now(c):
    """World point in front of c's mouth for the CURRENT pose (no frame change)."""
    bpy.context.view_layer.update(); U = c.U; zc = c.hh / 2 + 0.04 * U
    return c.neck.matrix_world @ Vector((0, -c.hr - 0.08 * U, zc - 0.22 * U))

def feet_mid(c):
    bpy.context.view_layer.update(); U = c.U
    return sum(((c.kn[s].matrix_world @ Vector((0, -0.06 * U, -0.87 * U))) for s in ('L', 'R')), Vector()) * 0.5

# ======================================================================================== houses
def lowest(c, pinv):
    """Lowest z (parent space) of c's shoes, hands, head top, pelvis, knees."""
    bpy.context.view_layer.update(); U = c.U; pts = []
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        pts += [mw @ Vector((0, y * U, -1.0 * U)) for y in (-0.6, 0.48)] + [mw.translation]
        pts.append(c.hand_world(sd))
    pts += [c.neck.matrix_world @ Vector((0, 0, 1.4 * U)), c.pelvis.matrix_world @ Vector((0, 0, -0.3 * U)),
            c.neck.matrix_world @ Vector((0, -0.7 * U, 0.6 * U)), c.pelvis.matrix_world @ Vector((0, 0.5 * U, 1.0 * U))]
    return min((pinv @ p).z for p in pts)

def slide_key(c, f, xy, up, fwd, pose, expr=None, clear=0.04, gz=0.0):
    """Key c lying/leaning on the ground (parent space): body axis = up, root at xy, lifted so its lowest part is at gz+clear."""
    R = mat_from(up, fwd); c.root.rotation_euler = R.to_euler('XYZ', c.root.rotation_euler)
    c.root.location = (xy[0], xy[1], 0.0); c.pose(**pose)
    pinv = c.root.parent.matrix_world.inverted() if c.root.parent else Matrix.Identity(4)
    c.root.location.z += gz + clear - lowest(c, pinv); c.key(f)
    if expr: c.face(f, expr)

def free_stakes(house_root):
    """Move a house's 4 rope stakes from the house to the town (keep world place) so its ropes stretch when it moves."""
    t = W.H['town']; bpy.context.view_layer.update(); n = house_root.name
    for k in range(4):
        st = bpy.data.objects.get(f'{n}_rs{k}')
        if st is None: continue
        mw = st.matrix_world.copy(); st.parent = t; st.matrix_parent_inverse = Matrix.Identity(4)
        st.matrix_world = mw

def ropes(house_root): return [bpy.data.objects.get(f'{house_root.name}_rope{k}') for k in range(4)]

def tumble(o, f0, f1, p0, rz, d, h, rolls, hop=0.0, ground=None, power=1.0, phi_keys=None):
    """Roll a house root (front wall at local y=0, body to +Y, height h incl. roof) outward along its +Y, end over end,
    `rolls` quarter turns over frames f0..f1 (keys every frame, town space). Returns the end location."""
    dirv = Vector((-math.sin(rad(rz)), math.cos(rad(rz)), 0))
    def rot(p, a): return Vector((p.x * math.cos(a) - p.y * math.sin(a), p.x * math.sin(a) + p.y * math.cos(a)))
    cs = [Vector((0, 0)), Vector((d, 0)), Vector((d, h)), Vector((0, h))]; org = Vector((0, 0)); steps = []
    for k in range(rolls):
        P = max((p for p in cs if abs(p.y) < 1e-4), key=lambda p: p.x)
        steps.append((P.copy(), org.copy()))
        cs = [P + rot(p - P, -math.pi / 2) for p in cs]; org = P + rot(org - P, -math.pi / 2)
        for p in cs: p.y = round(p.y, 6)
    path = {}
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); phi = interp(phi_keys, f) if phi_keys else rolls * (t ** power)
        k = min(int(phi), rolls - 1); fr = phi - k; P, og = steps[k]
        uv = P + rot(og - P, -fr * math.pi / 2); a = -(k + fr) * math.pi / 2
        bounce = hop * abs(math.sin(math.pi * phi)) * (1 - 0.5 * t)
        pos = Vector(p0) + dirv * uv.x + Vector((0, 0, uv.y + bounce))
        if ground: pos.z += ground(pos.x, pos.y)
        o.location = pos
        R = Matrix.Rotation(rad(rz), 4, 'Z') @ Matrix.Rotation(a, 4, 'X')
        o.rotation_euler = R.to_euler('XYZ', o.rotation_euler)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        path[f] = (pos.copy(), R.copy())
    return path

# ======================================================================================== kitchen extras (shot 05)
def stool(name, loc, h=0.46, c='#8a5a36'):
    root = B.empty(name, loc); Mw = M('Stool' + c, c, rough=0.6)
    B.rbox(name + '_seat', (0.42, 0.42, 0.06), (0, 0, h - 0.03), Mw, root, 0.02)
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'{name}_l{sx}{sy}', (0.05, 0.05, h - 0.06), (sx * 0.16, sy * 0.16, (h - 0.06) / 2), Mw, root, 0.01)
    return root

def mug(name, loc, c):
    root = B.empty(name, loc); Mm = M('Mug' + c, c, rough=0.35)
    T.cyl(name + '_b', 0.045, 0.042, 0.1, (0, 0, 0.05), Mm, seg=16).parent = root
    W.torus(name + '_h', 0.028, 0.008, (0.05, 0, 0.055), Mm, rot=(rad(90), 0, 0), seg=12, ring=6, parent=root)
    T.cyl(name + '_c', 0.04, 0.04, 0.005, (0, 0, 0.088), M('Cocoa', '#5a3420', rough=0.2), seg=16).parent = root
    return root

def wall_clock(name, loc, rot_z, r=0.22, parent=None):
    """Round wall clock (numbers 12/3/6/9 only) on a nail; root = the nail (swing it about its local Y)."""
    root = B.empty(name, loc, parent, rot=(0, 0, rad(rot_z))); Mk = M('ClockInk', '#1b1714', rough=0.4, haze=False)
    body = B.empty(name + '_body', (0, 0, -r - 0.02), root)
    T.cyl(name + '_rim', r + 0.03, r + 0.03, 0.05, (0, 0, 0), M('ClockRim', '#c0392b', rough=0.4), seg=32, rot=(rad(90), 0, 0)).parent = body
    T.cyl(name + '_face', r, r, 0.052, (0, -0.002, 0), M('ClockFaceK', '#fff6e0', rough=0.4), seg=32, rot=(rad(90), 0, 0)).parent = body
    for n, (dx, dz) in zip(('12', '3', '6', '9'), ((0, 0.72), (0.72, 0), (0, -0.72), (-0.72, 0))):
        BT.text(f'{name}_n{n}', n, (dx * r, -0.03, dz * r - 0.03), (90, 0, 0), 0.075, Mk, parent=body)
    B.rbox(name + '_hh', (0.018, 0.01, 0.11), (0, -0.035, 0.045), Mk, body, 0.004)
    hm = B.rbox(name + '_mh', (0.012, 0.01, 0.16), (0.04, -0.036, 0.05), Mk, body, 0.004); hm.rotation_euler = (0, rad(-50), 0)
    return root

def pendant(name, top, L=0.9, parent=None, energy=60):
    """Pendant lamp hanging from the ceiling point `top` (cord length L). Root = pivot at the ceiling (swing it)."""
    root = B.empty(name, top, parent)
    T.cyl(name + '_cord', 0.008, 0.008, L, (0, 0, -L / 2), M('Cord', '#222222'), seg=6).parent = root
    T.cyl(name + '_shade', 0.05, 0.2, 0.16, (0, 0, -L - 0.06), M('Shade', '#2f6b45', rough=0.4), seg=24).parent = root
    T.sphere(name + '_bulb', 0.05, (0, 0, -L - 0.12), M('BulbGlowK', '#fff2cc', emit=5, haze=False), seg=12, ring=8).parent = root
    W.light(name + '_L', (0, 0, -L - 0.16), energy, (1.0, 0.8, 0.55), 0.06, root)
    return root

# ======================================================================================== the crack (shot 08)
def crack_mats():
    core = M('CrackCore', '#e9f6ff', rough=0.3, emit=0.0, haze=False)
    nt = core.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Emission Color'].default_value = (0.85, 0.95, 1.0, 1); p.inputs['Emission Strength'].default_value = 0.0
    if 'CrackGlow' in B._M: glow = B._M['CrackGlow']
    else:
        glow = bpy.data.materials.new('CrackGlow'); glow.use_nodes = True; nt2 = glow.node_tree; N, L = nt2.nodes, nt2.links; N.clear()
        out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent')
        em.inputs['Color'].default_value = (0.3, 0.55, 1.0, 1); em.inputs['Strength'].default_value = 0.0
        add = N.new('ShaderNodeAddShader'); L.new(tr.outputs[0], add.inputs[0]); L.new(em.outputs[0], add.inputs[1])
        L.new(add.outputs[0], out.inputs['Surface']); glow.blend_method = 'BLEND' if hasattr(glow, 'blend_method') else None
        B._M['CrackGlow'] = glow
    return core, glow

def key_crack_glow(f, core_s, glow_s):
    core, glow = crack_mats()
    p = next(n for n in core.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); s = p.inputs['Emission Strength']
    s.default_value = core_s * T.gain(); s.keyframe_insert('default_value', frame=f)
    e = next(n for n in glow.node_tree.nodes if n.type == 'EMISSION').inputs['Strength']
    e.default_value = glow_s * T.gain(); e.keyframe_insert('default_value', frame=f)

def sph(d, R=47.85): return Vector(d).normalized() * R

def crack_path(start_dir, heading, length, step=1.6, jag=0.5, seed=1, R=47.85):
    """Points along a jagged path on the sphere (globe space, centre = origin) from start_dir, initial tangent heading."""
    r = random.Random(seed); p = Vector(start_dir).normalized(); h = Vector(heading); pts = [p * R]; s = 0.0
    while s < length:
        n = p.copy(); h = (h - n * h.dot(n)).normalized()
        side = n.cross(h).normalized(); a = r.uniform(-jag, jag)
        h = (h * math.cos(a) + side * math.sin(a)).normalized()
        st = step * r.uniform(0.6, 1.4)
        p = (p + h * (st / R)).normalized(); pts.append(p * R); s += st
    return pts

def crack_strips(name, pts, w, f0, speed, parent, core, glow, glow_w=4.0, objs=None):
    """One object per segment (origin at its start, grows from 0 -> 1) revealed at `speed` m per frame from f0."""
    objs = [] if objs is None else objs; d = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; L = (b - a).length; n = ((a + b) / 2).normalized()
        side = (b - a).normalized().cross(n).normalized()
        ww = w * (1.0 - 0.6 * i / max(1, len(pts) - 1))
        for kind, mat, wd, inset in (('c', core, ww, 0.0), ('g', glow, ww * glow_w, 0.05)):
            bm = bmesh.new()
            vs = [bm.verts.new(v) for v in ((-side * wd / 2) - n * inset, (side * wd / 2) - n * inset,
                                            (b - a) + side * wd / 2 * 0.8 - n * inset, (b - a) - side * wd / 2 * 0.8 - n * inset)]
            bm.faces.new(vs); o = T.mesh_obj(f'{name}_{kind}{i:03d}', bm, mat); o.location = a; o.parent = parent
            W.cam_only(o, glossy=False); o.visible_transmission = False
            fs = f0 + d / speed; fe = fs + L / speed + 0.5
            o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=max(1, fs))
            o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=fe)
            objs.append(o)
        d += L
    return objs, d

def hide_unseen(s, cam, roots, frames, margin=0.15):
    """Render cost: hide every root (with its children) whose bounding boxes never come near the frame at the sampled frames."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    seen = {r.name: False for r in roots}
    for f in frames:
        s.frame_set(f); bpy.context.view_layer.update()
        for r in roots:
            if seen[r.name]: continue
            for o in [r] + list(r.children_recursive):
                if o.type not in ('MESH', 'CURVE', 'FONT'): continue
                for c in o.bound_box:
                    q = w2c(s, cam, o.matrix_world @ Vector(c))
                    if q.z > 0 and -margin < q.x < 1 + margin and -margin < q.y < 1 + margin: seen[r.name] = True; break
                if seen[r.name]: break
    n = 0
    for r in roots:
        if not seen[r.name]:
            extra = [o for o in bpy.data.objects if o.name.startswith(r.name + '_')]      # freed stakes + their ropes
            for o in [r] + list(r.children_recursive) + extra + [c for e in extra for c in e.children_recursive]: o.hide_render = True
            n += 1
    print('hide_unseen: hid', n, 'of', len(roots))
    return n
