"""Story kit for shots 09-12 of 'Taller Every Month' (q3).   import kit_q3 as K
Only small story props + acting helpers; the shared world is world.py (never edited here). Workarounds for world.py bugs:
  fix_lamps()        world.street() puts the lamp posts at z 0.12 on the grass verge (|y| 7.4 > sidewalk edge 7.15):
                     the pole base floats 12 cm over the grass. Drop every street lamp root to z 0.
  front door         world docstring says rotation z 0 -> -rad(100) opens the door INTO the house; it actually swings it OUT
                     over the porch (+X leaf rotated -100 deg points -Y). Use open_front_door() (+100 deg = into the house).
  garage_roll()      keying H['garage_door'].location.z 0 -> 2.45 pushes the 2.6 m door straight up through the garage
                     ceiling and 2 m out of the flat garage roof. Animate the 5 panels along a roller track instead:
                     up the opening, round a bend, then flat under the ceiling (a real sectional door).
  truck_cab_open()   world.truck()'s cab is a solid box with opaque side-glass blocks: the driver can't be seen.
                     Cut a window band through the cab (boolean) and hide the glass blocks; add a steering wheel.
"""
import bpy, math, os
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ world fixes
def fix_lamps():
    for o in bpy.data.objects:
        if (o.name.startswith('lampN') or o.name.startswith('lampS')) and o.type == 'EMPTY' and '_' not in o.name:
            o.location.z = 0.0

def open_front_door(H, f0, f1, ang=100):
    d = H['door']; d.rotation_euler = (0, 0, 0); d.keyframe_insert('rotation_euler', frame=f0)
    d.rotation_euler = (0, 0, rad(ang * 1.06)); d.keyframe_insert('rotation_euler', frame=f1 - 1)
    d.rotation_euler = (0, 0, rad(ang)); d.keyframe_insert('rotation_euler', frame=f1)

def garage_roll(H, f0, f1, bend=0.35, z_top=2.62):
    """Sectional door: each panel rides a track (vertical in the opening, a bend of radius `bend`, then flat under the ceiling)."""
    gd = H['garage_door']; panels = sorted([o for o in gd.children if 'gg_panel' in o.name], key=lambda o: o.name)
    def track(p):
        zs = z_top - bend                                     # where the bend starts
        if p <= zs: return 0.0, p, 0.0
        arc = bend * math.pi / 2
        if p <= zs + arc:
            a = (p - zs) / bend; return bend * (1 - math.cos(a)), zs + bend * math.sin(a), a
        return bend + (p - zs - arc), zs + bend, math.pi / 2
    travel = 2.45 + 0.5
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
        for k, o in enumerate(panels):
            p0 = 0.27 + k * 0.52; y, z, a = track(p0 + travel * t)
            o.location = (0, y, z); o.rotation_euler = (a, 0, 0)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

def truck_cab_open(name, wheel=True):
    root = W.H[name]['root']; cab = bpy.data.objects[name + '_cab']
    cut = T.box(name + '_cabcut', (2.6, 1.3, 0.56), (0, -0.27, 1.7), None); cut.parent = root
    cut.hide_render = True; cut.hide_viewport = True
    bo = cab.modifiers.new('win', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    for s in (-1, 1):
        o = bpy.data.objects.get(f'{name}_sw{s}')
        if o: o.hide_render = True
    if wheel:
        T.cyl(name + '_steer', 0.17, 0.17, 0.04, (0.45, -0.72, 1.55), M('Tyre', '#222222'), seg=16, rot=(rad(65), 0, 0)).parent = root
    return root

def truck_wheels(name, f0, f1, x0, x1, y, every=4, z=0.03):
    """Drive the truck (root keyed LINEAR from x0 to x1 along +X) and spin its wheels; hubcaps make the spin visible."""
    root = W.H[name]['root']; R = 0.45
    wheels = [o for o in root.children if o.name.startswith(name + '_w') and (o.name[len(name) + 2] in '-0123456789')]
    Mh = M('Chrome', '#dfe6ea', rough=0.2, metal=0.9); Mk = M('HubDark', '#3b3f45', rough=0.4)
    for w in wheels:
        T.cyl(w.name + '_hub', 0.24, 0.24, 0.37, (0, 0, 0), Mh, seg=16).parent = w
        T.box(w.name + '_spk', (0.4, 0.07, 0.385), (0, 0, 0), Mk).parent = w
        T.box(w.name + '_spk2', (0.07, 0.4, 0.385), (0, 0, 0), Mk).parent = w
        w.rotation_mode = 'ZYX'
    f = f0
    while True:
        t = (f - f0) / (f1 - f0); x = x0 + (x1 - x0) * t
        root.location = (x, y, z); root.keyframe_insert('location', frame=f)
        for w in wheels:
            w.rotation_euler = ((x - x0) / R, rad(90), 0); w.keyframe_insert('rotation_euler', frame=f)
        if f >= f1: break
        f = min(f1, f + every)
    return root, wheels

def linear(objs):
    """After B.finish(): make these objects' keys LINEAR with linear extrapolation (constant speed, no ease)."""
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.extrapolation = 'LINEAR'; fc.update()

# ------------------------------------------------------------------------------------------------ acting helpers
def feet_min_z(c):
    bpy.context.view_layer.update(); zs = []
    for sd in ('L', 'R'):
        o = bpy.data.objects[f'{c.name}.shoe{sd}']
        zs += [(o.matrix_world @ Vector(v)).z for v in o.bound_box]
    return min(zs)

def plant(c, ground):
    """Shift the root (world z) so the lowest shoe point sits exactly on `ground`."""
    dz = ground - feet_min_z(c); c.root.location.z += dz; return dz

def act(c, f, loc, rot_z, pose='stand', expr=None, ground=None, **over):
    """One key: place, preset pose + overrides, optionally plant the feet on `ground` (world z)."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot_z)); c.P(pose, **over)
    if ground is not None: plant(c, ground)
    c.key(f)
    if expr: c.face(f, expr)
    return c

def walk(c, f0, f1, a, b, period=10, rot_z=None, over=None, up=0.035, sw=26, expr=None, arms=1.0):
    """Walk cycle like B.walk but with per-key pose overrides; arms scales the arm swing (0.3 = hands-in-pockets stroll)."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        d = dict(la=(-s * sw * arms, 8), ra=(s * sw * arms, 8), le=20, re=20, ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0),
                 lk=45 * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=45 * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
                 body=(3, s * 5, 0), lift=(up * c.h / 1.8 if s == 0 else -up * 0.4 * c.h / 1.8), head=(-1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        c.pose(**d); c.key(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def street_ground(y):
    """Maple Street surface z: sidewalks (|y| 4.75..7.15) 0.12, else grass/road ~0."""
    return 0.12 if 4.75 < abs(y) < 7.15 else (0.03 if abs(y) <= 4.5 else 0.0)

def sneak(c, f0, f1, a, b, period=8, rot_z=None, over=None, ground=None):
    """Cartoon tiptoe: high knees, bent arms tucked up, leaning forward, on the toes."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 2); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = 1 if i % 2 == 0 else -1
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        d = dict(la=(35, 22), ra=(35, 22), le=95, re=95, ll=(55 if s > 0 else -8, 0), rl=(55 if s < 0 else -8, 0),
                 lk=85 if s > 0 else 10, rk=85 if s < 0 else 10, body=(16, s * 4, 0), head=(-14, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        c.pose(**d); plant(c, (street_ground(c.root.location.y) if ground is None else ground) + 0.015); c.key(f)
        f += q; i += 1
    return c

def key_vis(objs, f, on=True):
    for o in objs:
        B.FACE.add(o.name)
        o.scale = (1, 1, 1) if on else (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------------------------------------ props
def pillow(name='h_pillow', s=1.0, c='#a9cdf2'):
    """Puffy pillow in a pale-blue case (a plain white block read as a blown-out hoodie pocket), with a white seam band."""
    p = B.rbox(name, (0.66 * s, 0.24 * s, 0.4 * s), (0, 0, 0), M('PillowCase', c, rough=0.85), None, 0.11 * s, seg=4)
    T.box(name + '_seam', (0.68 * s, 0.1 * s, 0.025 * s), (0, 0, 0), M('PillowSeam', '#e9f2fb', rough=0.8)).parent = p
    return p

def casters(bed_root, name, length=1.5, w=0.95, lift=0.07):
    """Little black caster wheels under the bed legs (so mom can roll it); raises the bed by `lift`."""
    for k, o in enumerate([o for o in bed_root.children]):
        o.location.z += lift
    for x in (-1, 1):
        for y in (-1, 1):
            T.cyl(f'{name}_cast{x}{y}', 0.035, 0.035, 0.03, (x * w / 2, y * length / 2, 0.035), M('Tyre', '#222222'), seg=12,
                  rot=(0, rad(90), 0)).parent = bed_root

def hose_rig(c, name='hose'):
    """Garden hose nozzle in c's right hand, the hose hanging from it (parented to the hand). Returns the nozzle."""
    U = c.U; e = c.el['R']; Mg = M('HoseGreen', '#2e9e48', rough=0.5)
    noz = B.rbox(name + '_noz', (0.07, 0.07, 0.24), (0, 0, -0.86 * U - 0.2), M('NozzleY', '#f1c40f', rough=0.4), e, 0.02)
    T.tube(name + '_h', [(0, 0.0, -0.86 * U), (0, 0.12, -0.7 * U), (0.05, 0.3, -0.4 * U)], 0.022, Mg, e)
    return noz

def water_arc(name, p0, p1, up=0.25, n=8):
    """Light-blue water jet from p0 arcing down to p1 (world), with a few splash drops. Returns the objects."""
    Mw = M('WaterJet', '#bfe8ff', rough=0.1, emit=0.25); p0, p1 = Vector(p0), Vector(p1)
    pts = [tuple(p0.lerp(p1, t) + Vector((0, 0, up * math.sin(math.pi * t)))) for t in [i / n for i in range(n + 1)]]
    out = [T.tube(name + '_jet', pts, 0.02, Mw)]
    for k in range(6):
        p = p1 + Vector((0.12 * math.sin(k * 2.1), 0.12 * math.cos(k * 1.7), 0.03 + 0.05 * (k % 3)))
        out.append(T.sphere(f'{name}_drop{k}', 0.03, tuple(p), Mw, seg=8, ring=6))
    return out

def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        if os.environ.get('LEAN'):       # same light paths as render_anim (the queue), to time a frame as it will really render
            c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2)
            c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
            c.caustics_reflective = False; c.caustics_refractive = False
            c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
            s.render.threads_mode = 'FIXED'; s.render.threads = 1
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
