"""Quarter-2 story props for 'We Never Leave the Boat' (shots 06-10).   import kit_q2 as K
Built only from toolkit / blocky / world primitives; never edits the shared kits.
  furnace_bunk(H)        two-tier bunk against the back wall LEFT of the furnace (sleep 'next to the furnace')
  crate(name, loc)       upturned wooden crate (Louis stands on it to reach the leaky pipe)
  coal_heap(name, loc)   small floor heap of coal lumps (scooping spot for a shoveler)
  grip_shovel(c)         a W.shovel parented to the RIGHT hand (blade forward/down of the fist) + a coal load on the blade
  fly_coal / sparks      coal lumps flying from a blade into the furnace mouth, spark bursts at the mouth
  sweat(c, ...)          sweat beads on the forehead + drops flicking off the head
  big_cup(c)             a tin cup (brown rust water inside) held in the right hand
  tongue(c)              pink tongue on the face, shown/hidden with keys (grimace)
  zzz-free snore         snore(c, f0, f1): mouth open/close + chest heave
"""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T, blocky as B, world as W

rad = math.radians
M = B.mat

def _hide(o, f, on):
    o.scale = (1, 1, 1) if on else (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=f)

def _const(objs):
    for o in objs:
        B.FACE.add(o.name)            # B.finish() keeps these keys stepped (show/hide toggles)
        if o.animation_data and o.animation_data.action:
            for fc in B._fcurves(o.animation_data.action):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ------------------------------------------------------------------ set additions
def furnace_bunk(H, x=-6.6, y=5.15, name='FBunk'):
    """Two-tier bunk, length along X (2.4 m), against the back wall just left of the furnace. Returns the feet-end
    points (head toward -X with lie_at rot_z=90) for (lower, upper) and the bunk centre."""
    root = H['root']; Mbed = M('Bunk', '#5a4636', rough=0.8); Msheet = M('Sheet', '#a89d86', rough=0.9)
    Mpil = M('Pillow', '#cfc3a8', rough=0.9); Mbl = M('Blanket', '#6b4a3a', rough=0.9)
    tops = []
    for k, z in enumerate((0.45, 1.75)):
        T.box(f'{name}Bed{k}', (2.5, 1.5, 0.14), (x, y, z), Mbed).parent = root
        T.box(f'{name}Mat{k}', (2.3, 1.3, 0.16), (x, y, z + 0.15), Msheet).parent = root
        T.box(f'{name}Pil{k}', (0.42, 0.9, 0.14), (x - 0.88, y, z + 0.3), Mpil).parent = root
        bl = T.box(f'{name}Blk{k}', (1.1, 1.36, 0.06), (x + 0.55, y, z + 0.25), Mbl); bl.parent = root
        tops.append(Vector((x + 1.0, y, z + 0.23)))
    for xx in (x - 1.25, x + 1.25):
        for yy in (y - 0.72, y + 0.72):
            T.box(f'{name}Post{xx:.1f}{yy:.1f}', (0.12, 0.12, 2.5), (xx, yy, 1.25), Mbed).parent = root
    T.box(f'{name}Rail', (2.5, 0.08, 0.1), (x, y - 0.72, 2.2), Mbed).parent = root
    for k in range(3):   # ladder rungs on the furnace-side end
        T.box(f'{name}Rung{k}', (0.08, 1.3, 0.07), (x + 1.27, y, 0.8 + k * 0.45), Mbed).parent = root
    return tops

def gauge_red(H):
    """Red danger arc on the right of the gauge face (the needle swings into it)."""
    nd = H['gauge_needle']; c = nd.location.copy(); y = c.y + 0.018; Mr = M('GaugeRed', '#d8231f', rough=0.5)
    pts = [(c.x, y, c.z)]; ids = []
    for i in range(9):
        a = rad(40 + i * 10); pts.append((c.x + math.sin(a) * 0.72, y, c.z + math.cos(a) * 0.72))
    for i in range(8): ids.append((0, i + 1, i + 2))
    o = T.tri_obj('GaugeRedArc', pts, ids, Mr); o.parent = H['root']
    T.sphere('GaugeHub', 0.07, (c.x, c.y - 0.03, c.z), M('Rivet', '#4a2a1f')).parent = H['root']
    for i in range(7):   # tick marks
        a = rad(-90 + i * 30)
        T.box(f'GaugeTick{i}', (0.03, 0.02, 0.12), (c.x + math.sin(a) * 0.64, y - 0.005, c.z + math.cos(a) * 0.64), M('NeedleInk', '#1a1a1a'), rot=(0, a, 0)).parent = H['root']
    return o

def crate(name, loc, size=(0.7, 0.6, 0.5), parent=None):
    Mw = M('CrateWood', '#8a6a44', rough=0.85); Md = M('CrateDark', '#5e452c', rough=0.9)
    o = B.rbox(name, size, (loc[0], loc[1], loc[2] + size[2] / 2), Mw, parent, 0.03)
    for k, zz in enumerate((-0.3, 0.3)):
        T.box(f'{name}_sl{k}', (size[0] + 0.02, size[1] + 0.02, 0.05), (0, 0, zz * size[2]), Md).parent = o
    return o

def coal_heap(name, loc, n=14, r=0.55, seed=3, parent=None):
    rr = random.Random(seed); Mc = M('CoalLump', '#1c1b1d', rough=0.85); out = []
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, r); h = max(0.08, 0.38 - d * 0.5)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.1, 0.18))
        o = T.mesh_obj(f'{name}{i}', bm, Mc); o.location = (loc[0] + math.cos(a) * d, loc[1] + math.sin(a) * d, rr.uniform(0.06, h))
        o.rotation_euler = (rr.random() * 3, rr.random() * 3, rr.random() * 3)
        if parent: o.parent = parent
        out.append(o)
    return out

# ------------------------------------------------------------------ shovel work
def grip_shovel(c, name=None, tilt=35.0, grip=1.0):
    """Shovel in c's right fist: handle through the hand, blade `grip` m out along the forearm, tilted `tilt` deg forward.
    Returns (shovel root, blade object, load object). The load (coal on the blade) is hidden until keyed with load()."""
    name = name or f'{c.name}_shovel'; U = c.U; a = rad(tilt)
    d = Vector((0, math.sin(a), math.cos(a)))              # blade -> handle direction in elbow space
    hand = Vector((0, 0, -0.86 * U))
    sh = W.shovel(name, tuple(hand - d * grip), rot=(-a, 0, 0), parent=c.el['R'])
    blade = bpy.data.objects[name + '_b']
    Mc = M('CoalLump', '#1c1b1d', rough=0.85); load = B.empty(name + '_load', (0, -0.09, 0.02), sh)
    rr = random.Random(len(name))
    for i in range(4):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.08)
        o = T.mesh_obj(f'{name}_ld{i}', bm, Mc); o.parent = load; o.location = (rr.uniform(-0.1, 0.1), rr.uniform(-0.04, 0.02), rr.uniform(-0.12, 0.08))
    load.scale = (0.001,) * 3
    return sh, blade, load

def load(ld, f, on):
    _hide(ld, f, on); _const([ld])

def blade_world(blade, f):
    bpy.context.scene.frame_set(f); return blade.matrix_world.translation.copy()

def fly_coal(name, p0, p1, f0, f1, n=3, arc=0.9, seed=1):
    """Coal lumps fly on an arc from p0 (blade) at f0 to p1 (into the furnace) at f1 (12 fps units)."""
    rr = random.Random(seed); Mc = M('CoalLump', '#1c1b1d', rough=0.85); out = []
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.08, 0.12))
        o = T.mesh_obj(f'{name}{i}', bm, Mc); off = Vector((rr.uniform(-.12, .12), rr.uniform(-.1, .1), rr.uniform(-.05, .1)))
        o.scale = (0.001,) * 3; o.location = p0 + off; o.keyframe_insert('scale', frame=f0 - 1); o.keyframe_insert('location', frame=f0 - 1)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f0)
        steps = max(2, f1 - f0)
        for k in range(steps + 1):
            t = k / steps; p = p0.lerp(p1, t) + off * (1 - t) + Vector((0, 0, arc * 4 * t * (1 - t)))
            o.location = p; o.keyframe_insert('location', frame=f0 + k)
            o.rotation_euler = (t * 6 + i, t * 4, 0); o.keyframe_insert('rotation_euler', frame=f0 + k)
        o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f1 + 1)
        for fc in B._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR'
        out.append(o)
    return out

def sparks(name, at, f, n=7, seed=1, spread=1.0, col='#ffcf4a'):
    """Burst of glowing sparks out of the furnace mouth (towards -Y and up) at frame f, gone by f+4."""
    rr = random.Random(seed); Mg = B.glow('Spark', col, 14.0); at = Vector(at); out = []
    for i in range(n):
        o = T.sphere(f'{name}{i}', 0.045, at, Mg, seg=8, ring=6); o.visible_shadow = False
        v = Vector((rr.uniform(-1, 1) * 0.9, -rr.uniform(0.6, 1.4), rr.uniform(0.3, 1.3))) * spread
        o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f - 1); o.keyframe_insert('location', frame=f - 1)
        o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f)
        o.location = at + v; o.keyframe_insert('location', frame=f + 3)
        o.scale = (0.4, 0.4, 0.4); o.keyframe_insert('scale', frame=f + 3)
        o.location = at + v * 1.2 + Vector((0, 0, -0.3)); o.scale = (0.001,) * 3
        o.keyframe_insert('location', frame=f + 4); o.keyframe_insert('scale', frame=f + 4)
        for fc in B._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        out.append(o)
    return out

def flame_flicker(H, f0, f1, base=2600, seed=2):
    """Flicker the fire light and flames (keeps the room alive)."""
    rr = random.Random(seed); fl = H['fire']
    for f in range(f0, f1 + 1, 2):
        fl.data.energy = base * rr.uniform(0.8, 1.25); fl.data.keyframe_insert('energy', frame=f)
        for i, o in enumerate(H['flames']):
            s = rr.uniform(0.75, 1.3); o.scale = (1, 1, s); o.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------ faces / body fx
def _face_pt(c, x, dz):
    U, hr, hh = c.U, c.hr, c.hh; zc = hh / 2 + 0.04 * U
    return Vector((x, -math.sqrt(max(hr * hr - x * x, 0)) - 0.02 * U, zc + dz * U))

def sweat(c, f0, f1, every=5, beads=3, seed=1, side=1):
    """Glossy sweat beads on the forehead (always) + drops flicking off the head every `every` frames."""
    U = c.U; Mw = M('Sweat', '#bfe8ff', rough=0.05); rr = random.Random(seed)
    for i in range(beads):
        x = (-0.4 + 0.4 * i) * U + rr.uniform(-0.05, 0.05) * U
        p = _face_pt(c, x, 0.3 + rr.uniform(-0.04, 0.04))
        o = T.sphere(f'{c.name}.sweat{i}', 0.075 * U, p, Mw, (1, 0.6, 1.4), seg=10, ring=8); o.parent = c.head
    f = f0; i = 0
    while f < f1:
        s = side if i % 2 == 0 else -side
        p0 = _face_pt(c, s * 0.45 * U, 0.3)
        d = T.sphere(f'{c.name}.drop{i}', 0.07 * U, p0, Mw, seg=10, ring=8); d.parent = c.head
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=f - 1); d.keyframe_insert('location', frame=f - 1)
        d.scale = (1, 1, 1.4); d.keyframe_insert('scale', frame=f)
        d.location = p0 + Vector((s * 0.9 * U, -0.4 * U, 0.5 * U)); d.keyframe_insert('location', frame=f + 2)
        d.location = p0 + Vector((s * 1.6 * U, -0.6 * U, -0.6 * U)); d.keyframe_insert('location', frame=f + 4)
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=f + 5)
        for fc in B._fcurves(d.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        f += every + rr.randint(-1, 1); i += 1

def tongue(c):
    """Pink tongue sticking out under the mouth; hidden until shown with show_tongue."""
    U = c.U; p = _face_pt(c, 0, -0.36)
    t = B.rbox(f'{c.name}.tongue', (0.26 * U, 0.12 * U, 0.3 * U), p + Vector((0, -0.04 * U, 0)), M('Tongue', '#e8667a', rough=0.4), c.head, 0.08 * U)
    t.scale = (0.001,) * 3; return t

def show_tongue(t, f, on=True):
    if B.NO_FACE: on = False                 # blank heads: no tongue either
    _hide(t, f, on); _const([t])

def snore(c, f0, f1, period=8):
    """Sleeping with a snore: mouth pops open on the in-breath, chest heaves (keys on the pelvis lift + head nod)."""
    f = f0; k = 0
    while f <= f1:
        c.face(f, 'sleep' if k % 2 == 0 else 'tired')
        if k % 2: c.set_face('open', 'eyes_shut', None, f=f)
        f += period // 2; k += 1

# ------------------------------------------------------------------ props in hands
def big_cup(c, name=None, water=True):
    """Dented tin cup in c's right fist, opening along the forearm (out of the fist). Brown rust water inside."""
    name = name or f'{c.name}_cup'; U = c.U
    root = B.empty(name, (0, 0, -1.12 * U), c.el['R'], (rad(180), 0, 0))
    Mt = M('Tin', '#9aa0a6', rough=0.35, metal=0.8)
    T.cyl(name + '_body', 0.13, 0.11, 0.24, (0, 0, 0.0), Mt, seg=14).parent = root
    T.cyl(name + '_rim', 0.14, 0.14, 0.03, (0, 0, 0.12), Mt, seg=14).parent = root
    h = B.empty(name + '_handle', (0.15, 0, 0), root)
    T.box(name + '_hd', (0.04, 0.03, 0.16), (0.0, 0, 0), Mt).parent = h
    lq = T.cyl(name + '_water', 0.115, 0.115, 0.02, (0, 0, 0.0), M('RustWater', '#8a5a2a', rough=0.15), seg=14); lq.parent = root
    return root, lq

def drink_in(c, name=None, col='#ff9f43'):
    """A cold drink (W.drink + ice cubes) held upright in c's right fist."""
    name = name or f'{c.name}_drink'; U = c.U
    root = B.empty(name + '_hold', (0, 0, -1.0 * U), c.el['R'], (rad(180), 0, 0))
    d = W.drink(name, (0, 0, -0.12), root, col); d.scale = (2.2, 2.2, 2.2)
    Mi = M('Ice', '#eaf9ff', rough=0.05)
    for i, (x, y) in enumerate(((0.03, 0.02), (-0.03, -0.01))):
        T.box(f'{name}_ice{i}', (0.035, 0.035, 0.035), (x, y, 0.15), Mi, rot=(0.3, 0.5, i)).parent = d
    return root

def fix_boiler(H, gauge_light=True):
    """Work-arounds for world.boiler_room: the wall ribs at x=-6 and x=+6 stand IN FRONT of the gauge/'120°' sign and the
    '14 HRS' board (they cut the numbers) -> remove those two ribs and their rivets. Optional warm lamp on the gauge."""
    for o in list(bpy.data.objects):
        if o.name in ('BRib-6', 'BRib6') or o.name.startswith('BRv-6_') or o.name.startswith('BRv6_'):
            bpy.data.objects.remove(o, do_unlink=True)
    if gauge_light:
        l = bpy.data.lights.new('GaugeLamp', 'POINT'); l.energy = 60; l.color = (1.0, 0.7, 0.45); l.shadow_soft_size = 0.3
        o = bpy.data.objects.new('GaugeLamp', l); T.link(o); o.location = (-6.5, 6.6, 5.6); o.parent = H['root']
        T.box('GaugeLampShade', (0.3, 0.3, 0.12), (-6.5, 6.6, 5.75), M('Iron', '#2b2a2c', rough=0.5, metal=0.6)).parent = H['root']
        T.cyl('GaugeLampArm', 0.03, 0.03, 1.3, (-6.5, 7.25, 5.8), M('Iron', '#2b2a2c'), seg=6, rot=(rad(90), 0, 0)).parent = H['root']

def door_wide(H, deg=-172):
    """Swing the furnace door flat against the furnace front (the default -110 deg door walls off the left of the mouth)."""
    H['door'].rotation_euler = (0, 0, rad(deg))

def board_lamp(H):
    """Small caged lamp over the '14 HRS' shift board so the number reads."""
    l = bpy.data.lights.new('BoardLamp', 'POINT'); l.energy = 70; l.color = (1.0, 0.75, 0.5); l.shadow_soft_size = 0.3
    o = bpy.data.objects.new('BoardLamp', l); T.link(o); o.location = (6.8, 6.9, 5.6); o.parent = H['root']
    T.box('BoardLampShade', (0.3, 0.3, 0.12), (6.8, 6.9, 5.75), M('Iron', '#2b2a2c')).parent = H['root']
    T.cyl('BoardLampArm', 0.03, 0.03, 1.1, (6.8, 7.45, 5.8), M('Iron', '#2b2a2c'), seg=6, rot=(rad(90), 0, 0)).parent = H['root']
