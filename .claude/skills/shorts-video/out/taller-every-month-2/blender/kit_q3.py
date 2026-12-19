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
    open_frames = (f0, f1): door slides forward (-Y local, toward the cab) 1.3 m; light switches on at f0."""
    r = H[name]; Kb = M('VanBlack', '#15161a', rough=0.25, metal=0.3)
    body = bpy.data.objects[name + '_body']          # cut a real doorway recess (0.62 m deep) so someone can stand in it
    cut = T.box(name + '_doorcut', (0.8, 1.25, 1.6), (1.05 + 0.4 - 0.62, -0.55, 1.2), None); cut.parent = r
    cut.hide_render = True; cut.hide_viewport = True
    bo = body.modifiers.new('door', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    inner = B.rbox(name + '_hole', (0.03, 1.25, 1.6), (1.05 - 0.62 + 0.02, -0.55, 1.2), M('VanInside', '#5a4636', rough=0.8), r, 0.0)
    d = B.empty(name + '_door', (0, 0, 0), r); H[name + '_door'] = d
    B.rbox(name + '_doorleaf', (0.05, 1.3, 1.7), (1.085, -0.55, 1.2), Kb, d, 0.04)
    B.rbox(name + '_doorhandle', (0.04, 0.22, 0.05), (1.12, -1.0, 1.25), M('Chrome', '#dfe6ea', rough=0.2, metal=0.9), d, 0.01)
    B.rbox(name + '_step', (0.35, 1.2, 0.08), (0.95, -0.55, 0.36), M('VanStep', '#2c2c2c', rough=0.6), r, 0.02)
    ld = bpy.data.lights.new(name + '_dome', 'POINT'); ld.color = (1.0, 0.8, 0.55); ld.shadow_soft_size = 0.3
    L = bpy.data.objects.new(name + '_dome', ld); T.link(L); L.parent = r; L.location = (0.75, -0.55, 1.85)
    if open_frames:
        f0, f1 = open_frames
        d.location = (0, 0, 0); d.keyframe_insert('location', frame=f0)
        d.location = (0.12, 0, 0); d.keyframe_insert('location', frame=f0 + 1)
        d.location = (0.12, -1.3, 0); d.keyframe_insert('location', frame=f1)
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


# ------------------------------------------------------------------------------------------------ night yard (shots 10-12)
def front_lawn_night(x0=-40, x1=40):
    """Same night front lawn as q4's shots 14-15 (kit_q4.front_lawn_night): night sky, town x0..x1 (lamps at the same spots),
    lamps lit, front tree + mailbox + street-side trees in front of the house removed."""
    W2.night()
    Hh = W.town(detail=1.0, downtown_on=False, school_on=False, x0=x0, x1=x1)
    fix_lamps(); W2.lamp_glow()
    for o in [o for o in bpy.data.objects if o.name in ('hh_tree', 'hh_mail') or (o.name.startswith('vt') and '_' not in o.name
              and o.location.y > 0 and -18 < o.location.x < 20)]:
        for x in [o] + list(o.children_recursive): bpy.data.objects.remove(x, do_unlink=True)
    return Hh

SEAT = (0.5, 14.4, 0.0)        # shots 10-11: where I sit on the front lawn (14 m), back against the house roof, facing the street
VAN_STOP = (6.3, 9.6, 0.0)   # the van parks on the lawn beside my left sneaker, nose to the house (rot 180)

def seat(c, f, expr=None, lean=-14, body_extra=(0, 0, 0), shade=None, **over):
    """Key me sitting on the lawn, legs straight out (soles up like walls, raised 2 deg so the heels don't sink).
    No body twist here: it swings the legs (and the shoes) sideways, torso leaned back `lean` deg against the roof.
    The lean is added back onto the legs (blocky: body lean tilts the legs too) and onto the resting arms (hands on the thighs)."""
    U = c.U; L = lean + body_extra[0]
    d = dict(la=(26 + L, 8), ra=(26 + L, 8), le=48, re=48, ll=(92 + L, 5), rl=(92 + L, 5), lk=0, rk=0, body=(L, 0, body_extra[2]))
    d.update(over)
    c.root.location = (SEAT[0], SEAT[1], SEAT[2] + 0.49 * U - 2.0 * U); c.root.rotation_euler = (0, 0, 0)
    c.pose(**d)
    if shade:      # shade the eyes: that hand flat in front of the brow (solved), e.g. shade='L'
        bpy.context.view_layer.update()
        tgt = c.neck.matrix_world @ Vector(((0.22 if shade == 'L' else -0.22) * U, -1.25 * U, 1.12 * U))
        dd = {k: v for k, v in d.items() if k not in (('la', 'le') if shade == 'L' else ('ra', 're'))}
        best = reach_grid(c, shade, tgt, fwds=range(60, 181, 5), outs=range(-80, 61, 5), bends=(40, 60, 80, 100, 120, 140), twists=(0, 30), **dd)
        print('shade miss', round(best[0], 2), best[1:])
    c.key(f)
    if expr: c.face(f, expr)
    return c

def night_set(van_loc=VAN_STOP, van_rot=180, door=None):
    """Me (14 m) + the black van with real headlight beams and a sliding door. Returns (me, van)."""
    me = W2.giant(14)
    van = W2.van('van', van_loc, van_rot)
    van_beams('van'); van_door('van', door); van_hubs('van')
    return me, van

def van_hubs(name):
    Mh = M('Chrome', '#dfe6ea', rough=0.2, metal=0.9); Mk = M('HubDark', '#3b3f45', rough=0.4)
    for w in van_wheels(name):
        if w.name.endswith(('_hub', '_spk', '_spk2')): continue
        T.cyl(w.name + '_hub', 0.22, 0.22, 0.32, (0, 0, 0), Mh, seg=16).parent = w
        T.box(w.name + '_spk', (0.36, 0.06, 0.33), (0, 0, 0), Mk).parent = w
        T.box(w.name + '_spk2', (0.06, 0.36, 0.33), (0, 0, 0), Mk).parent = w
        w.rotation_mode = 'ZYX'

def van_wheel_spin(name, VK, R=0.42):
    """Spin the wheels by the distance driven between the van keys VK = [(f, x, y, z, ...)]."""
    ws = [w for w in van_wheels(name) if not w.name.endswith(('_hub', '_spk', '_spk2'))]
    dist = 0.0; prev = None
    for k in VK:
        f, p = k[0], Vector(k[1:3])
        if prev is not None: dist += (p - prev).length
        prev = p
        for w in ws:
            w.rotation_euler = (dist / R, rad(90), 0); w.keyframe_insert('rotation_euler', frame=f)

def linear_after_finish_wheels(name):
    linear([w for w in van_wheels(name) if not w.name.endswith(('_hub', '_spk', '_spk2'))])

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
