"""Story kit for shots 13-17 of 'Taller Every Month, Part 2' (q4).   import kit_q4 as K
Acting helpers + small props; the shared worlds are world.py / world2.py (never edited here). Helpers copied from Part 1 kits.
  sole_z(c) / ground(c, g)  lowest shoe point; shift the ROOT so the soles sit exactly on g (works with root scale).
  prone(c, f, at, rz, ...)   giant lying on his belly, chin on his folded hands (sphinx), solved so nothing sinks into the lawn.
  LAYOUT (front lawn, night):  my head (neck) at HEAD, facing +X (east); body runs west over the lawn; the scientist stands
                               east of my face. hh_tree + mailbox removed (they would stick through my legs).
  dust_puffs()              brown-grey dust puffs blasting out and up at a mountain's foot (puffs scale in and out).
  birds()                   small dark birds that burst up off a slope and flap away (dread cue in shot 16).
  shake_trees()             jiggle the breather's pines on each breath.
  render_block()            a / b / c / <frame> / anim; LEAN=1 -> the queue's light paths, single thread (timing).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector
import world2 as W2
W, T, B, H = W2.W, W2.T, W2.B, W2.H

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ small utils
def face_to(a, b):
    """rot_z (deg) that makes a Blocky at a face the point b (0 = facing -Y)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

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

def talk(c, f0, f1, a='shock', b='worried', step=2):
    f = f0; k = 0
    while f <= f1:
        c.face(f, a if k % 2 == 0 else b); f += step; k += 1

def remove(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            for x in [o] + list(o.children_recursive): bpy.data.objects.remove(x, do_unlink=True)

def fix_lamps():
    """world.street() floats the lamp posts 12 cm over the grass verge: drop them to z 0."""
    for o in bpy.data.objects:
        if (o.name.startswith('lampN') or o.name.startswith('lampS')) and o.type == 'EMPTY' and '_' not in o.name:
            o.location.z = 0.0

# ------------------------------------------------------------------------------------------------ feet / bodies on the ground
def sole_z(c):
    bpy.context.view_layer.update(); U = c.U; z = 1e9
    for sd in ('L', 'R'):
        mw = c.kn[sd].matrix_world
        for y in (-0.6, -0.06, 0.48):
            for x in (-0.45, 0.45):
                z = min(z, (mw @ Vector((x * U, y * U, -1.0 * U))).z)
    return z

def street_z(y):
    """Maple Street surface z: sidewalks (|y| 4.75..7.15) 0.12, road 0.03, grass 0."""
    return 0.12 if 4.75 < abs(y) < 7.15 else (0.03 if abs(y) <= 4.5 else 0.0)

def ground(c, g):
    """Shift the root so the lowest sole point is on g (call after the pose, before c.key)."""
    c.root.location.z += g - sole_z(c)

def low_z(c, parts=None):
    """Lowest world z of the body's meshes (bound boxes)."""
    bpy.context.view_layer.update(); z = 1e9
    for o in (parts or c.parts):
        for v in o.bound_box: z = min(z, (o.matrix_world @ Vector(v)).z)
    return z

SPHINX = dict(la=(92, 35, 0), ra=(92, 35, 0), le=76, re=76, ll=(0, 3), rl=(0, 3), lk=0, rk=0, head=(-64, 0, 0))

def prone(c, f, at, rz, pitch=76.0, g=0.0, expr=None, **over):
    """Lie on the belly (head toward rz's facing), chest raised by (90 - pitch) deg on the forearms, chin on the hands.
    The legs are folded back down onto the lawn. at = world (x, y) of the neck joint. Root solved so the lowest point
    of arms/torso/legs is on the lawn g."""
    a = 90.0 - pitch; d = dict(SPHINX); d.update(over)
    ll, rl = d['ll'], d['rl']; d['ll'] = (ll[0] - a, ll[1]); d['rl'] = (rl[0] - a, rl[1])
    c.root.rotation_euler = (rad(pitch), 0, rad(rz)); c.pose(**d)
    c.root.location = (0, 0, 0)
    for _ in range(3):
        bpy.context.view_layer.update(); n = c.neck.matrix_world.translation
        c.root.location.x += at[0] - n.x; c.root.location.y += at[1] - n.y
        c.root.location.z += g - low_z(c)
    if f is not None:
        c.key(f)
        if expr: c.face(f, expr)
    return c

# ------------------------------------------------------------------------------------------------ props / fx
def dust_mat():
    if 'DustPuff' in bpy.data.materials: return bpy.data.materials['DustPuff']
    m = bpy.data.materials.new('DustPuff'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*B.lin('#c4c8d8'), 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.1; mr.inputs['To Max'].default_value = 0.85
    L.new(lw.outputs['Facing'], mr.inputs['Value']); L.new(mr.outputs[0], mx.inputs['Fac'])
    L.new(d.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs['Surface'])
    return m

def dust_puffs(name, centre, n=14, seed=2, r0=4.0, r1=40.0, f0=1, f1=20, rise=14.0, size=(6.0, 12.0), spread=(math.pi * 0.9, math.pi * 2.1)):
    """Dust that blasts out (in the angle range `spread`) and up from centre between f0 and f1, growing then fading."""
    rnd = random.Random(seed); m = dust_mat(); c = Vector(centre); out = []
    for k in range(n):
        a = rnd.uniform(*spread); s = rnd.uniform(*size); d1 = rnd.uniform(0.5, 1.0) * r1
        st = f0 + rnd.randint(0, max(1, (f1 - f0) // 3)); en = min(f1 + 6, st + rnd.randint(max(2, (f1 - f0) // 2), max(3, f1 - f0)))
        o = T.sphere(f'{name}{k}', 1.0, tuple(c), m, seg=12, ring=8); o.visible_shadow = False
        dv = Vector((math.cos(a), math.sin(a), 0))
        for ff, p, sc in ((f0, c + dv * r0, 0.001), (st, c + dv * r0, 0.001),
                          ((st + en) // 2, c + dv * (r0 + d1) * 0.55 + Vector((0, 0, rise * 0.5)), s),
                          (en, c + dv * (r0 + d1) + Vector((0, 0, rise)), 0.001)):
            o.location = p; o.scale = (sc, sc, sc * 0.7 if sc > 0.01 else sc)
            o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
        out.append(o)
    return out

def birds(name, centre, n=9, f0=6, f1=22, seed=5, spread=60.0, rise=90.0, size=2.2):
    """Dark birds (two flapping wing blocks) that burst up off a slope at f0 and fly off up/away by f1."""
    rnd = random.Random(seed); Kb = M('BirdDark', '#1d2233', rough=0.7); out = []
    c = Vector(centre)
    for k in range(n):
        r = B.empty(f'{name}{k}', tuple(c)); B.rbox(f'{name}{k}_b', (size * 0.35, size * 0.8, size * 0.3), (0, 0, 0), Kb, r, size * 0.08)
        wings = []
        for s in (1, -1):
            wp = B.empty(f'{name}{k}_wp{s}', (s * size * 0.15, 0, size * 0.05), r)
            B.rbox(f'{name}{k}_w{s}', (size * 0.9, size * 0.45, size * 0.06), (s * size * 0.45, 0, 0), Kb, wp, size * 0.03)
            wings.append((wp, s))
        p0 = c + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.3, spread * 0.3), rnd.uniform(-8, 8)))
        st = f0 + rnd.randint(0, 4)
        dirv = Vector((rnd.uniform(-1, 1), rnd.uniform(0.2, 1.0), 0)).normalized()
        p1 = p0 + dirv * rnd.uniform(40, 80) + Vector((0, 0, rise * rnd.uniform(0.7, 1.2)))
        r.rotation_euler = (0, 0, math.atan2(-dirv.x, dirv.y))
        r.scale = (0.001,) * 3; r.location = p0; r.keyframe_insert('scale', frame=1); r.keyframe_insert('location', frame=1)
        r.keyframe_insert('scale', frame=st - 1); r.keyframe_insert('location', frame=st - 1)
        r.scale = (1, 1, 1); r.keyframe_insert('scale', frame=st)
        r.location = p1; r.keyframe_insert('location', frame=f1 + 4)
        f = st
        while f <= f1 + 4:
            for wp, s in wings:
                wp.rotation_euler = (0, rad(-s * (40 if (f - st) % 2 == 0 else -30)), 0); wp.keyframe_insert('rotation_euler', frame=f)
            f += 1
        out.append(r)
    return out

def shake_trees(f_list, amp=4.0, seed=3):
    """Jiggle the breather's pines (rotation) around the given frames (breath peaks)."""
    rnd = random.Random(seed)
    for o in bpy.data.objects:
        if o.name.startswith('br_tree') and o.type == 'EMPTY':
            o.keyframe_insert('rotation_euler', frame=1)
            for f in f_list:
                for df, k in ((0, 0.0), (1, 1.0), (2, -0.8), (3, 0.5), (5, 0.0)):
                    o.rotation_euler = (rad(rnd.uniform(-1, 1) * amp * k), rad(rnd.uniform(-1, 1) * amp * k), 0)
                    o.keyframe_insert('rotation_euler', frame=f + df)

def breath_keys(keys, amp=0.045):
    """keys = [(frame, 0..1)] -> H['breather'] scale z 1 + amp * v."""
    rt = H['breather']
    for f, v in keys:
        rt.scale = (1.0 + amp * 0.15 * v, 1.0 + amp * 0.15 * v, 1.0 + amp * v); rt.keyframe_insert('scale', frame=f)

def eyes_shut(f_open=None):
    """world2 bug: the breather's glowing eye spheres (emission 12, sampled as lights) leak yellow light round the closed lids,
    so the 'sleeping' mountain shows two lit slits. Hide the eyes + pupils while closed; f_open = frame they appear (shot 17)."""
    for sd in ('L', 'R'):
        for n in ('eye_' + sd, 'pupil_' + sd):
            o = bpy.data.objects[n]
            if f_open is None: o.hide_render = True
            else: B.show(o, 1, False); B.show(o, f_open, True)

def lids(show_at=None):
    """The rock lids are plain boxes that read as two dark windows while closed: hide them (show_at = frame they appear)."""
    for sd in ('L', 'R'):
        o = bpy.data.objects['lid_' + sd]
        if show_at is None: o.hide_render = True
        else: B.show(o, 1, False); B.show(o, show_at, True)

def creases(hide_at=None, r=1.3):
    """Closed-eye creases on the breather: two dark curved lines (like a sleeping Roblox face) lying ON the slope where the
    eyes are (ray-cast onto the mountain, lids ignored). hide_at = frame they vanish (eyes opening). Parented to the breather."""
    bpy.context.view_layer.update()
    cs = {sd: bpy.data.objects['eye_' + sd].matrix_world.translation.copy() for sd in ('L', 'R')}   # read before hiding
    hid = [o for o in bpy.data.objects if o.name.startswith(('lid_', 'eye_', 'pupil_'))]
    for o in hid: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    Kc = M('CreaseInk', '#0f1a12', rough=0.9); rt = H['breather']; out = []
    mt = bpy.data.objects['br_mount']
    for sd in ('L', 'R'):
        c = cs[sd]; pts = []
        for i in range(9):
            t = -1 + 2 * i / 8; x = c.x + t * 13.0; z = c.z - 1.0 - 3.2 * (1 - t * t)
            o = Vector((x, c.y - 60, z)); hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, o, Vector((0, 1, 0)))
            y = (loc.y if hit and ob == mt else c.y) - 0.4
            if not (hit and ob == mt): print('crease: no hit', sd, i)
            pts.append((x, y, z))
        tb = T.tube('crease_' + sd, pts, r, Kc, None)
        tb.parent = rt; tb.matrix_parent_inverse = rt.matrix_world.inverted(); out.append(tb)
        if hide_at is not None: B.show(tb, 1, True); B.show(tb, hide_at, False)
    for o in hid: o.hide_viewport = False
    return out

def eye_lights(energy_keys):
    """Yellow point lights in front of the breather's eyes (they light the slope as the eyes open). energy_keys [(f, W)]."""
    out = []
    for sd in ('L', 'R'):
        e = H['eye_' + sd]; bpy.context.view_layer.update(); p = e.matrix_world.translation + Vector((0, -18, 0))
        ld = bpy.data.lights.new('eyeL_' + sd, 'POINT'); ld.color = (1.0, 0.82, 0.3); ld.shadow_soft_size = 6.0
        o = bpy.data.objects.new('eyeL_' + sd, ld); T.link(o); o.location = p
        for f, en in energy_keys:
            ld.energy = en * T.gain(); ld.keyframe_insert('energy', frame=f)
        out.append(o)
    return out

def fill(name, loc, target, energy=400, size=6.0, color=(0.75, 0.82, 1.0)):
    """Soft area light aimed at target (moonlit face fill so the decal face reads at night)."""
    o = W.area(name, loc, energy, size, color); T.aim(o, target); return o

# ------------------------------------------------------------------------------------------------ front-lawn layout (night shots 14-15)
HEAD = Vector((1.5, 11.8))        # my neck joint (x, y) lying on the front lawn, facing +X
SCI = Vector((6.4, 10.6))         # where the scientist stands (east of my face)

def front_lawn_night(x0=-50, x1=40):
    W2.night()
    Hh = W.town(detail=1.0, downtown_on=False, school_on=False, x0=x0, x1=x1); W2.lamp_glow(); fix_lamps()
    remove(['hh_tree', 'hh_mail'] + [o.name for o in bpy.data.objects if o.name.startswith('vt') and '_' not in o.name
                                       and o.location.y > 0 and -18 < o.location.x < 20])
    return Hh

def far_ground(y0=232.0, y1=830.0):
    """world.street()'s ground stops at y 240, the range starts at y ~380: the night sky shows through the gap as a pale strip
    along the mountains' feet. Fill it with lawn."""
    T.box('farground', (1800, y1 - y0, 0.2), (0, (y0 + y1) / 2, -0.1), W.grass_mat())

def mountain_night(fg_trees=True, eyes_at=None):
    """Shots 16-17: night, the range, the breather with its eyes shut, lawn to the mountains' feet, a few dark pines close to
    the camera (camera ~ (-45, 150, 4) looking north) for depth and scale."""
    W2.night(); W2.mountains(); eyes_shut(eyes_at); lids(eyes_at); creases(eyes_at)
    far_ground(20.0, 830.0)
    if fg_trees:
        for k, (x, y, h) in enumerate([(-53, 171, 11), (-35, 176, 9), (-62, 196, 13), (-27, 201, 10), (-47, 222, 7)]):
            W.tree(f'fgt{k}', (x, y, 0), h, k)

# ------------------------------------------------------------------------------------------------ render block
def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
        c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
        c.caustics_reflective = False; c.caustics_refractive = False
        c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
        if os.environ.get('LEAN'): s.render.threads_mode = 'FIXED'; s.render.threads = 1
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
