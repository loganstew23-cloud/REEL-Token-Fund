"""Story kit for shots 09-12 of 'Taller Every Month, Part 2' (q3).   import kit_q3 as K
Helpers copied from Part 1's kits (plant feet, reach a hand, walk, render_block with LEAN timing) + Part 2 props for the night
(van headlight beams, van sliding door + dome light, double-sided photo, heli flight path). Never edits world.py / world2.py.
World workarounds:
  fix_lamps()   world.street() puts the lamp posts at z 0.12 on the grass verge: drop them to z 0 (call BEFORE W2.lamp_glow()).
  van_beams()   W2.van's headlights are glow boxes only: add two spot lights (parented, so they sweep with the van).
  van_door()    W2.van has no doors: a sliding side door (west side when the van faces north) + a warm dome light inside.
  photo_back()  W2.old_photo's picture is only on its -Y face: copy it (mirrored) onto the back so both sides show it.
"""
import bpy, math, os
from mathutils import Vector
import world2 as W2
W, T, B = W2.W, W2.T, W2.B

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

# ------------------------------------------------------------------------------------------------ rig helpers
def face_to(a, b):
    """rot_z (deg) that makes a Blocky at a face the point b (0 = facing -Y)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

def sole_z(c):
    bpy.context.view_layer.update(); U = c.U; z = 1e9
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        for y in (-0.6, -0.06, 0.48):
            z = min(z, (mw @ Vector((0, y * U, -1.03 * U))).z)
    return z

def plant(c, f, loc, rot_z, pose='stand', expr=None, ground=None, post=None, **over):
    """Key one pose with the soles exactly on `ground` (default loc z): pelvis lift solved after the pose."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot_z)); c.P(pose, **over)
    if post: post(c)
    g = loc[2] if ground is None else ground
    dz = g - sole_z(c); c.pelvis.location.z += dz
    c.key(f)
    if expr: c.face(f, expr)
    return c

def walk(c, f0, f1, a, b, period=10, rot_z=None, over=None, up=0.03, sw=26, expr=None, kn=45, ground=None):
    """Walk cycle with per-key pose overrides; feet planted on `ground` (default: a/b z) at every key."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=20, re=20, ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0),
                 lk=kn * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=kn * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
                 body=(3, s * 5, 0), head=(-1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        p = a.lerp(b, t); g = p.z if ground is None else ground
        plant(c, f, (p.x, p.y, p.z), rot_z, 'stand', None, g, **d)
        c.pelvis.location.z += (up if s == 0 else 0.0); c.pelvis.keyframe_insert('location', frame=f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def reach_grid(c, side, target, fwds=range(0, 181, 6), outs=range(-60, 121, 6), bends=(0, 20, 40, 60, 80, 100, 120), twists=(0,), **pose):
    """Brute-force arm angles (fwd, out, twist, elbow bend) with the root fixed so the hand gets nearest to target.
    Returns (miss, fwd, out, twist, bend); leaves c posed with the best."""
    key = 'la' if side == 'L' else 'ra'; ek = 'le' if side == 'L' else 're'; best = None; target = Vector(target)
    for b in bends:
        for o in outs:
            for tw in twists:
                for fw in fwds:
                    c.pose(**dict(pose, **{key: (fw, o, tw), ek: b})); bpy.context.view_layer.update()
                    m = (c.hand_world(side) - target).length
                    if best is None or m < best[0]: best = (m, fw, o, tw, b)
    m, fw, o, tw, b = best; c.pose(**dict(pose, **{key: (fw, o, tw), ek: b}))
    return best

def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = tuple(rad(a) for a in rot); o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)

def linear(objs, extrap=False):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in B._fcurves(ad.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
                if extrap: fc.extrapolation = 'LINEAR'
                fc.update()

# ------------------------------------------------------------------------------------------------ night props
def van_beams(name, energy=2600, spread=38, pitch=-6):
    """Two warm spot lights in the van's headlights, pointing forward (-Y local) and a little down; they sweep with the van."""
    r = H[name]; out = []
    for s in (1, -1):
        ld = bpy.data.lights.new(f'{name}_beam{s}', 'SPOT'); ld.energy = energy * T.gain(); ld.color = (1.0, 0.93, 0.75)
        ld.spot_size = rad(spread); ld.spot_blend = 0.45; ld.shadow_soft_size = 0.12
        o = bpy.data.objects.new(f'{name}_beam{s}', ld); T.link(o); o.parent = r
        o.location = (s * 0.7, -3.5, 0.95); o.rotation_euler = (rad(90 + pitch), 0, 0)    # spot points -Z: tip it to -Y
        out.append(o)
    return out

def van_door(name, open_frames=None):
    """Sliding side door on the van's local +X side (west when rot_z 180), dark interior behind it, warm dome light.
    open_frames = (f0, f1): door slides back (+Y local) 1.25 m; light switches on at f0."""
    r = H[name]; Kb = M('VanBlack', '#15161a', rough=0.25, metal=0.3)
    inner = B.rbox(name + '_hole', (0.04, 1.25, 1.65), (1.045, -0.55, 1.2), M('VanInside', '#3a2c22', rough=0.8), r, 0.02)
    d = B.empty(name + '_door', (0, 0, 0), r); H[name + '_door'] = d
    B.rbox(name + '_doorleaf', (0.05, 1.3, 1.7), (1.085, -0.55, 1.2), Kb, d, 0.04)
    B.rbox(name + '_doorhandle', (0.04, 0.22, 0.05), (1.12, -1.0, 1.25), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), d, 0.01)
    B.rbox(name + '_step', (0.35, 1.2, 0.08), (0.95, -0.55, 0.36), M('VanStep', '#2c2c2c', rough=0.6), r, 0.02)
    ld = bpy.data.lights.new(name + '_dome', 'POINT'); ld.color = (1.0, 0.8, 0.55); ld.shadow_soft_size = 0.3
    L = bpy.data.objects.new(name + '_dome', ld); T.link(L); L.parent = r; L.location = (0.4, -0.55, 1.9)
    if open_frames:
        f0, f1 = open_frames
        d.location = (0, 0, 0); d.keyframe_insert('location', frame=f0)
        d.location = (0.12, 0, 0); d.keyframe_insert('location', frame=f0 + 1)
        d.location = (0.12, 1.3, 0); d.keyframe_insert('location', frame=f1)
        ld.energy = 0.0; ld.keyframe_insert('energy', frame=f0)
        ld.energy = 140 * T.gain(); ld.keyframe_insert('energy', frame=f0 + 1)
    else:
        ld.energy = 0.0
    return d

def van_wheels(name):
    return [o for o in bpy.data.objects if o.name.startswith(name + '_wh')]

def photo_back(name='photo'):
    """Mirror the photo's picture onto its back face (so it reads from both sides)."""
    p = bpy.data.objects[name]
    for o in list(p.children):
        if o.name == name + '_card': continue
        c = o.copy(); c.data = o.data; bpy.context.scene.collection.objects.link(c); c.parent = p
        c.location = (-o.location.x, -o.location.y, o.location.z); c.name = o.name + '_bk'
    return p

# ------------------------------------------------------------------------------------------------ render
def render_block(s, mode, KEYF, script_file):
    W2.lean()
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        c = s.cycles     # same light paths as T.render_anim (what the queue renders), so checks + timings match the final
        c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
        c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
        c.caustics_reflective = False; c.caustics_refractive = False
        if os.environ.get('LEAN'):       # time a frame as the queue renders it: one thread
            c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
            s.render.threads_mode = 'FIXED'; s.render.threads = 1
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
