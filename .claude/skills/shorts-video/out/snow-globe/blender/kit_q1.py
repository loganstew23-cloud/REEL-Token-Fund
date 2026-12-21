"""Story helpers for shots 01-04 (q1) of the Snow Globe short.   import kit_q1 as K
Camera rig with roll (quaternion keys, so 360 deg barrel rolls never flip), flying/tumbling Blocky keys, the yearly shake
(globe jitter, houses hopping on taut ropes, tree rocking), snow bank, gifts, mallet, frost ring, step crate, sitting dog.
World bugs worked around here (world.py untouched): house stakes/paths/bushes are children of the house root, so a hopping
house carried its own stakes (ropes never stretched) -> free_stakes() re-parents them to the town."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Quaternion, Matrix
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ camera rig (roll-safe)
class Rig:
    """Empty with quaternion keys carries the camera (child, local identity) -> B.shake(rig.cam, ...) shakes in rig space."""
    def __init__(self, loc, look, lens=18, fstop=4.0, focus=5.0, name='Cam'):
        self.cam = T.camera(Vector(loc), Vector(look), lens=lens, focus=focus, fstop=fstop, name=name)
        self.rig = B.empty(name + 'Rig', loc); self.rig.rotation_mode = 'QUATERNION'
        self.cam.parent = self.rig; self.cam.location = (0, 0, 0); self.cam.rotation_euler = (0, 0, 0)
        self.prev = None
    def key(self, f, loc, look, roll=0.0, lens=None, focus=None, fstop=None):
        loc = Vector(loc); q = (Vector(look) - loc).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(roll))
        if self.prev is not None and q.dot(self.prev) < 0: q.negate()
        self.prev = q.copy()
        r = self.rig; r.location = loc; r.rotation_quaternion = q
        r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_quaternion', frame=f)
        c = self.cam.data
        if lens is not None: c.lens = lens; c.keyframe_insert('lens', frame=f)
        if focus is not None:
            c.dof.use_dof = True
            c.dof.focus_distance = focus if isinstance(focus, (int, float)) else max(0.2, (Vector(focus) - loc).length)
            c.dof.keyframe_insert('focus_distance', frame=f)
        if fstop is not None: c.dof.aperture_fstop = fstop; c.dof.keyframe_insert('aperture_fstop', frame=f)

def cam_world(rig, f):
    s = bpy.context.scene; s.frame_set(int(f)); bpy.context.view_layer.update(); return rig.cam.matrix_world.translation.copy()

def check_cam(rig, f0, f1, objs=(), min_d=0.6, glass=True):
    """Print frames where the camera gets too near the glass or listed objects' origins (cheap sanity)."""
    for f in range(f0, f1 + 1):
        p = cam_world(rig, f)
        if glass:
            g = W.H['globe'].matrix_world.translation; d = 48.0 - (p - g).length
            if d < 1.0: print(f'CAM f{f} only {d:.2f} m inside the glass')
        for o in objs:
            if (o.matrix_world.translation - p).length < min_d: print(f'CAM f{f} near {o.name}')

# ------------------------------------------------------------------------------------------------ Blocky helpers
def fly(c, f, P, rot, pose='stand', expr=None, **over):
    """Key c with its PELVIS at world point P and the whole body rotated by rot (deg XYZ, unwrapped values ok): tumbling
    in the air, lying (rot x -90 = on the back, head +Y) or sitting (rot 0 + legs forward). Pose lift is ignored."""
    d = dict(B.POSES[pose]); d.update(over); d['lift'] = 0.0; c.pose(**d)
    R = Euler((rad(rot[0]), rad(rot[1]), rad(rot[2])), 'XYZ'); c.root.rotation_euler = R
    c.root.location = Vector(P) - R.to_matrix() @ Vector((0, 0, 2.0 * c.U))
    c.key(f)
    if expr: c.face(f, expr)
    return c

def sit_ground(**over):
    """Sit on the ground, legs straight forward (pelvis at ground + 0.49 U, see ground_P)."""
    d = dict(la=(15, 14), ra=(15, 14), le=25, re=25, ll=(90, 8), rl=(90, 8), lk=0, rk=0); d.update(over); return d

def ground_P(c, x, y, g=0.0): return Vector((x, y, g + 0.49 * c.U))

def chest_pt(c, f, out=0.5):
    """World point on the front of c's torso (out = U units in front of the centre) at frame f."""
    s = bpy.context.scene; s.frame_set(int(f)); bpy.context.view_layer.update()
    return c.torso.matrix_world @ Vector((0, -out * c.U, 0))

# ------------------------------------------------------------------------------------------------ the yearly shake
def globe_shake(f0, f1, amp=0.9, rot=3.0, step=2, env=None, seed=3, slam=None):
    """Jitter W.H['globe'] (loc +-amp m, rot +-rot deg) every `step` frames f0..f1, env(f) scales it. slam = frame the
    globe drops + stops dead (small bounce)."""
    g = W.H['globe']; r = random.Random(seed); base = g.location.copy(); k = 0
    for f in range(f0, f1 + 1, step):
        e = env(f) if env else 1.0; s = 1 if k % 2 == 0 else -1
        g.location = base + Vector((s * amp * e * r.uniform(0.5, 1.0), -s * amp * e * r.uniform(0.3, 0.9), s * amp * 0.8 * e * r.uniform(0.4, 1.0)))
        g.rotation_euler = (rad(-s * rot * e * r.uniform(0.4, 1)), rad(s * rot * e * r.uniform(0.4, 1)), rad(s * rot * 0.4 * e * r.uniform(0, 1)))
        g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f); k += 1
    if slam:
        for f, dz in ((slam, -0.45), (slam + 2, 0.08), (slam + 4, 0.0)):
            g.location = base + Vector((0, 0, dz)); g.rotation_euler = (0, 0, 0)
            g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
    return g

def free_stakes(ho):
    """Re-parent a house's ground stakes (+ path, bush) to the town, keeping their place: ropes then stretch when it hops."""
    bpy.context.view_layer.update(); t = W.H['town']; n = ho.name
    for ch in list(ho.children):
        if ch.name.startswith(n + '_rs') or ch.name in (n + '_path', n + '_b1'):
            mw = ch.matrix_world.copy(); ch.parent = t; ch.matrix_parent_inverse = t.matrix_world.inverted(); ch.matrix_world = mw

CONTACT = []      # (object, fcurve data_path, index, frame) keys to sharpen after B.finish (bounce contacts)

def hop_house(ho, k, f0, f_land, hmin=1.0, hmax=3.0, seed=0, env=None):
    """House hops on its ropes f0..f_land (lands with a squash). Root origin is at the front-centre on the ground."""
    r = random.Random(seed * 31 + k); P = r.uniform(5.0, 7.0); f = f0 - r.uniform(0, P); base = ho.location.copy(); up = True
    def key(ff, z, rx, ry, sc):
        if ff < 1: return
        ho.location = base + Vector((0, 0, z)); ho.rotation_euler = (rad(rx), rad(ry), ho.rotation_euler.z)
        ho.scale = sc
        for p in ('location', 'rotation_euler', 'scale'): ho.keyframe_insert(p, frame=ff)
    rz = ho.rotation_euler.z
    while f + P < f_land - 1:
        e = env(f) if env else 1.0
        key(f, 0.0, 0, 0, (1.05, 1.05, 0.88)); CONTACT.append((ho, f))
        h = r.uniform(hmin, hmax) * e
        key(f + P * 0.5, h, r.uniform(-6, 6) * e, r.uniform(-7, 7) * e, (0.97, 0.97, 1.06))
        f += P
    # last flight -> slam
    key(f, 0.0, 0, 0, (1.05, 1.05, 0.9)); CONTACT.append((ho, f))
    key((f + f_land) / 2, r.uniform(1.6, 2.6), r.uniform(-5, 5), r.uniform(-5, 5), (0.97, 0.97, 1.05))
    key(f_land, 0.0, 0, 0, (1.1, 1.1, 0.78)); CONTACT.append((ho, f_land))
    key(f_land + 1.5, 0.0, 0, 0, (0.97, 0.97, 1.05)); key(f_land + 3, 0.0, 0, 0, (1, 1, 1))

def sharpen_contacts(items=None):
    """After B.finish: make the z-location keys at bounce contacts sharp (VECTOR handles) so bounces don't float."""
    for o, f in (items or CONTACT):
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            if fc.data_path != 'location' or fc.array_index != 2: continue
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.01: kp.handle_left_type = kp.handle_right_type = 'VECTOR'
            fc.update()

def rock_tree(f0, f1, f_slam, amp=7.0, step=3, seed=5):
    t = W.H['xtree']; r = random.Random(seed); k = 0; base = t.location.copy()
    for f in range(f0, f1 + 1, step):
        s = 1 if k % 2 else -1
        t.rotation_euler = (rad(s * amp * r.uniform(0.5, 1)), rad(-s * amp * r.uniform(0.4, 1)), 0); t.location = base + Vector((0, 0, r.uniform(0.0, 0.4)))
        t.keyframe_insert('rotation_euler', frame=f); t.keyframe_insert('location', frame=f); k += 1
    for f, a, z in ((f_slam, 0, -0.06), (f_slam + 2, -2.5, 0.0), (f_slam + 4, 1.0, 0.0), (f_slam + 6, 0.0, 0.0)):
        t.rotation_euler = (rad(a), rad(-a * 0.6), 0); t.location = base + Vector((0, 0, z))
        t.keyframe_insert('rotation_euler', frame=f); t.keyframe_insert('location', frame=f)

# ------------------------------------------------------------------------------------------------ props
def gift(name, s=0.45, c='#d01c2a', rib='#ffd23f', parent=None):
    b = B.rbox(name, (s, s * 0.9, s * 0.75), (0, 0, 0), M(f'Gift{c}', c, rough=0.5), parent, 0.03)
    B.rbox(name + '_r1', (s * 1.02, 0.08, s * 0.77), (0, 0, 0), M(f'Rib{rib}', rib, rough=0.4), b, 0.015)
    B.rbox(name + '_r2', (0.08, s * 0.92, s * 0.77), (0, 0, 0), M(f'Rib{rib}', rib, rough=0.4), b, 0.015)
    for sx in (-1, 1):
        bo = B.rbox(f'{name}_bow{sx}', (0.14, 0.05, 0.1), (sx * 0.07, 0, s * 0.39), M(f'Rib{rib}', rib, rough=0.4), b, 0.02); bo.rotation_euler = (0, rad(sx * 25), 0)
    return b

def snow_bank(name, loc, rx=1.1, ry=0.9, h=0.5, parent=None):
    o = T.sphere(name, 1.0, loc, W.snow_mat(), (rx, ry, h), seg=24, ring=12)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent or W.H['town']; return o

def mallet(name='mallet'):
    root = B.empty(name)
    T.cyl(name + '_h', 0.025, 0.025, 0.5, (0, 0, 0.0), M('Handle', '#8a5a36', rough=0.7), seg=8).parent = root
    T.cyl(name + '_hd', 0.075, 0.075, 0.24, (0, 0, -0.26), M('MalletHead', '#5a3a26', rough=0.6), seg=12, rot=(0, rad(90), 0)).parent = root
    return root

def crate(name, loc, size=(0.7, 0.55, 0.32), parent=None):
    o = B.rbox(name, size, (loc[0], loc[1], loc[2] + size[2] / 2), M('Crate', '#9a6a3e', rough=0.75), parent, 0.02)
    for sy in (-1, 1): B.rbox(f'{name}_sl{sy}', (size[0] * 1.01, 0.04, 0.06), (0, sy * size[1] * 0.25, 0), M('CrateDk', '#6e4a2a', rough=0.8), o, 0.01)
    T.box(name + '_snow', (size[0] * 0.8, size[1] * 0.7, 0.03), (0, 0, size[2] / 2 + 0.01), W.snow_white()).parent = o
    return o

def frost_mat():
    if 'FrostRing' in B._M: return B._M['FrostRing']
    m = bpy.data.materials.new('FrostRing'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.92, 0.97, 1.0, 1); em.inputs['Strength'].default_value = 0.9 * T.gain()
    tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    # bright rim near r 1, softer fill inside, a few frosty streaks (noise)
    rim = N.new('ShaderNodeMapRange'); rim.interpolation_type = 'SMOOTHSTEP'; L.new(ln.outputs['Value'], rim.inputs['Value'])
    rim.inputs['From Min'].default_value = 1.0; rim.inputs['From Max'].default_value = 0.55; rim.inputs['To Min'].default_value = 0.0; rim.inputs['To Max'].default_value = 0.85
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(rim.outputs[0], mu.inputs[0]); L.new(nz.outputs['Factor'], mu.inputs[1])
    mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.use_clamp = True; L.new(mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMixShader'); L.new(mu2.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    B._M['FrostRing'] = m; return m

def frost_ring(name, P, f, r1=1.1, life=10):
    """Frost spreading on the glass from point P (globe-space point on the sphere): a disc tangent to the glass, grows f..f+life."""
    g = W.H['globe']; Pl = Vector(P); n = Pl.normalized()
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0)
    o = T.mesh_obj(name, bm, frost_mat()); o.parent = g; W.cam_only(o, glossy=False)
    o.location = n * (W.RG - 0.04); o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
    for ff, s in ((1, 0.001), (f, 0.001), (f + 2, r1 * 0.35), (f + life * 0.6, r1 * 0.85), (f + life, r1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=ff)
    return o

# ------------------------------------------------------------------------------------------------ dog
def dog_sit(d, f, head=(0, 0, 0), tail=0.0, expr=None):
    """Key the blocky dog sitting: body tilted up, rear legs folded under, front legs straight. head = (nod, turn, tilt) deg."""
    u = d['u']; b = d['body']
    b.rotation_euler = (rad(-38), 0, 0); b.location = (0, 0, 0.72 * u)
    for k, lg in d['legs'].items():
        lg.rotation_euler = (rad(38), 0, 0) if k < 2 else (rad(-52), 0, 0)
    d['head'].rotation_euler = (rad(30 + head[0]), rad(head[2]), rad(head[1]))
    d['tail'].rotation_euler = (rad(-75), 0, rad(tail))
    for o in [b, d['head'], d['tail']] + list(d['legs'].values()):
        o.keyframe_insert('rotation_euler', frame=f)
    b.keyframe_insert('location', frame=f)

def hide_near(rig, f0, f1, prefixes=('pine',), r=2.6):
    """Hide (whole shot) set pieces the moving camera would fly through; returns their names."""
    pts = [cam_world(rig, f) for f in range(f0, f1 + 1)]; out = []
    for o in bpy.data.objects:
        if not o.name.startswith(prefixes) or '_' in o.name: continue
        p = o.matrix_world.translation
        if min(((q.x - p.x) ** 2 + (q.y - p.y) ** 2) ** 0.5 for q in pts) < r:
            for x in [o] + list(o.children_recursive): x.hide_render = True
            out.append(o.name)
    print('hidden near camera:', out); return out

def lean_reach(c, side, target, leans=range(0, 61, 6), base=None, fwds=range(0, 181, 6), outs=range(-60, 61, 10), bends=(0, 20, 40, 60, 80)):
    """Fixed feet: try hip leans (legs kept vertical, so soles stay put) and arm angles; returns (miss, pose dict)."""
    base = dict(base or {}); key = 'ra' if side == 'R' else 'la'; ek = 're' if side == 'R' else 'le'; best = None
    for ln in leans:
        b = dict(base, body=(ln, 0, 0), ll=(ln, 4), rl=(ln, 4), lk=0, rk=0)
        m, fw, ou, be = A.reach_grid(c, side, target, fwds=fwds, outs=outs, bends=bends, **{k: v for k, v in b.items() if k not in (key, ek)})
        if best is None or m < best[0]: best = (m, dict(b, **{key: (fw, ou), ek: be}))
    return best

def lean(s, keep=()):
    """Render-cost cut for every q1 shot: no material is sampled as a light (toolkit haze mixes emission into all of them;
    bulbs/windows still glow when seen, the real lamps light the set), 1 diffuse bounce, no light tree."""
    n = 0
    for m in bpy.data.materials:
        if m.name.startswith(tuple(keep)): continue
        try: m.cycles.emission_sampling = 'NONE'; n += 1
        except Exception: pass
    A.lean_paths(s)
    return n
