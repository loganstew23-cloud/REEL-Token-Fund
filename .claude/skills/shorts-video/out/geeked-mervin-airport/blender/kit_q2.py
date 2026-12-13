"""Quarter-2 kit (shots 4-6, security) for 'Geeked Mervin at the airport' (low-poly).   import kit_q2 as K
Built only from lowpoly.py (LP) + world.py (W). Does not change the set layout (W.security() as built).
- fix_arch(sec)            W.security()'s arch posts are 0.7 deep along Y with a 0.4 m gap (nobody fits through): turn them
                           into thin side panels deep along X, so the walk-through opening is 1.0 m wide (same place, same top).
- bin_helmet(c)            grey security bin worn upside down as a helmet; Mervin's 7-duck tower moves up onto it.
- sword_rig(name)          W.sword whose blade can be shortened from the guard end: emerge(f, d) shows only what is out of
                           the pants when the grip is d metres from the hem (hidden part is simply not drawn).
- key_world(o, f, M)       key an un-parented object to a world matrix without euler flips.
- arm_point(c, side)       world point of a mitten.     hem(c, side): world point of the lederhosen leg opening.
- traveller(i, ...)        line traveller (W.neighbour) + one loud extra: neck pillow, sun hat, snorkel, inflatable flamingo.
- laugh_keys(c, ...)       belly-hold / knee-slap laugh loop (bend, slap, straighten, shake).
LP.pose signs are reversed vs its docstring (CONTRACT): the shot wrappers flip them (lean>0 = bend forward, nod>0 = chin down)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix, Euler
import lowpoly as LP

rad = math.radians


def fix_arch(sec, h=3.7):
    """Posts 0.25 (X) x 0.7 (Y) at y +-0.55 left only a 0.4 m slot, and the 2.35 m beam cuts Mervin's 7-duck hat. Rebuild them
    as 0.6 (X) x 0.16 (Y) panels at y +-0.6 (clear opening 1.04 m) and raise the whole arch to h (default 3.7 m, an oversized
    tacky detector). Same place, same arch empty, same alarm (moved up with the beam)."""
    sz = (h - 0.15) / 2.4
    for sx in (-1, 1):
        p = bpy.data.objects[f'Sec_archPost{sx}']
        p.scale = (0.6 / 0.25, 0.16 / 0.7, sz); p.location = (0, sx * 0.6, 1.2 * sz)
    t = bpy.data.objects['Sec_archTop']; t.scale = (0.6 / 0.3, 1.0, 1.0)
    t.location.z = h - 0.15
    for nm in ('Sec_alarm', 'Sec_alarmOff'):
        bpy.data.objects[nm].location.z = h + 0.22; bpy.data.objects[nm].scale = (2.0, 2.0, 1.6)
    sec['alarm_light'].location.z = h + 0.25
    # a black-and-yellow hazard stripe under the top beam so the opening reads (dumb tacky detail)
    LP.box('Sec_archStripe', (0.62, 1.06, 0.06), (0, 0, h - 0.32), LP.mat('Hazard', '#ffffff', LP.pix_stripes('haz', '#ffd21a', '#1c1c20', 8, 0, 2), 6.0),
           sec['arch'])
    return sec


def bin_helmet(c, tilt=8.0, depth=0.24, rim=1.8):
    """Upside-down grey security bin (tapered tub, lip, handle slots) pulled over Mervin's crown, rim just above the brows so
    the eyes stay visible; the 7-duck tower moves up onto its bottom. Returns the bin root (child of the head)."""
    r = c.head_r
    B = LP.mat('Bin', '#8a9098')
    root = LP.empty(f'{c.name}_bin', (0, 0.015, rim * r), c.head, (rad(-6), rad(tilt), 0))
    bx, by, tx, ty = 0.25, 0.225, 0.205, 0.18          # half sizes at the rim (open end) and at the top (bin bottom)
    pts = [(-bx, -by, 0), (bx, -by, 0), (bx, by, 0), (-bx, by, 0), (-tx, -ty, depth), (tx, -ty, depth), (tx, ty, depth), (-tx, ty, depth)]
    LP.poly(f'{c.name}_binM', pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], B, root, solid=0.022)
    LP.box(f'{c.name}_binLip', (2 * bx + 0.05, 2 * by + 0.05, 0.03), (0, 0, 0.015), LP.mat('BinLip', '#6f757d'), root)
    for sx in (-1, 1):       # handle slots on the short ends
        LP.box(f'{c.name}_binSlot{sx}', (0.02, 0.12, 0.035), (sx * (bx - (bx - tx) * 0.07 / depth + 0.012), 0, 0.07), LP.mat('BinSlot', '#25282c'), root)
    hat = bpy.data.objects[f'{c.name}_hat']
    hat.parent = root; hat.location = (0, 0, depth + 0.01); hat.rotation_euler = (0, 0, 0)
    for o in c.head.children:              # hair tufts high on the crown would poke through the bin walls: tuck them in
        if o.name.startswith(f'{c.name}_hair') and o.location.z > rim * r - 0.08:
            o.scale = (0.75, 0.75, 0.45)
    return root


def sword_rig(name='Sword'):
    """W.sword with its blade origin moved to the cross-guard (z 0.12) so blade.scale.z = visible length (m).
    emerge(f, d): key the blade/tip for the grip being d m out of the pants (blade beyond the hem is not drawn)."""
    root = W.sword(name)
    blade = bpy.data.objects[f'{name}_blade']; tip = bpy.data.objects[f'{name}_tip']
    me = blade.data
    for v in me.vertices: v.co.z += 0.5
    blade.location.z = 0.12
    def emerge(f, d):
        L = max(0.0, min(1.0, d - 0.15))
        blade.scale = (1, 1, max(L, 0.001)); blade.keyframe_insert('scale', frame=f)
        out = d >= 1.24
        tip.location = (0, 0, 0.12 + L + 0.07); tip.keyframe_insert('location', frame=f)
        tip.scale = (1, 0.25, 1) if out else (0.001, 0.001, 0.001); tip.keyframe_insert('scale', frame=f)
    return dict(root=root, blade=blade, tip=tip, emerge=emerge)


def key_world(o, f, M):
    """Set an un-parented object's world transform from matrix M (rotation kept compatible with the last value) and key it."""
    prev = o.rotation_euler.copy()
    loc, q, sc = M.decompose()
    e = q.to_euler('XYZ', prev)
    o.location = loc; o.rotation_euler = e
    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def sword_key(sw, f, root, v, toward=Vector((0, -1, 0))):
    """Key the sword root (grip) at world point root with the blade along unit v; its flat (and the 4 tag) turned to `toward`."""
    z = Vector(v).normalized(); t = Vector(toward)
    y = -(t - z * t.dot(z))
    if y.length < 1e-4: y = Vector((0, 1, 0)) - z * z.y
    y.normalize(); x = y.cross(z).normalized()
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(root)
    key_world(sw['root'], f, M)


def arm_point(c, side):
    return bpy.data.objects[f'{c.name}_mit{side}'].matrix_world.translation.copy()


def hem(c, side='L', along=0.8):
    """World point at the lederhosen leg opening (thigh leather ends at 0.78 of the thigh)."""
    hp, kn, an = c.leg[side]
    th = -kn.location.z
    return (hp.matrix_world @ Vector((0, 0, -th * along)))


def thigh_dir(c, side='L'):
    hp, kn, an = c.leg[side]
    return (hp.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()


# ------------------------------------------------------------------------------------------------ travellers
def traveller(i, h_scale=1.0, extra=None):
    """Line traveller in muted clothes (W.neighbour) with one loud extra: 'pillow' (neck pillow), 'sunhat', 'snorkel',
    'flamingo' (inflatable pink flamingo ring round the waist). Returns the LPChar."""
    c = W.neighbour(i, h_scale)
    if extra == 'pillow':
        P = LP.mat('NeckPillow', '#ff9a2a', LP.pix_noise('npl', 8, 0.8, 1.0), 4)
        for k in range(9):
            a = rad(-120 + k * 30)
            LP.ball(f'{c.name}_pil{k}', 0.06, (math.sin(a) * 0.1, math.cos(a) * 0.1, 0.03), P, c.neck, (1, 1, 0.9), seg=6, ring=4)
    elif extra == 'sunhat':
        H = LP.mat('SunHat', '#f2d36a', LP.pix_noise('sht', 8, 0.8, 1.0), 4)
        LP.cyl(f'{c.name}_hatBrim', 0.42, 0.42, 0.025, (0, 0, c.head_r * 1.75), H, seg=10, parent=c.head)
        LP.cyl(f'{c.name}_hatTop', 0.17, 0.15, 0.16, (0, 0, c.head_r * 1.75 + 0.08), H, seg=8, parent=c.head)
        LP.cyl(f'{c.name}_hatBand', 0.175, 0.175, 0.04, (0, 0, c.head_r * 1.75 + 0.03), LP.mat('HatBand', '#ff4fa3'), seg=8, parent=c.head)
    elif extra == 'snorkel':
        p, n = c.surf(0, 12, 0.03)
        LP.box(f'{c.name}_mask', (0.3, 0.06, 0.12), p, LP.mat('SnorkelMask', '#3fd0ff', floor=0.3), c.head)
        q, _ = c.surf(60, 20, 0.02)
        LP.cyl(f'{c.name}_snork', 0.025, 0.025, 0.45, q + Vector((0.02, 0, 0.18)), LP.mat('SnorkelTube', '#ff7a1a'), seg=6, parent=c.head)
    elif extra == 'flamingo':
        Pk = LP.mat('Flamingo', '#ff5fb0', floor=0.3)
        ring = LP.empty(f'{c.name}_flRing', (0, 0, 0.05), c.hips)
        for k in range(12):
            a = k / 12 * 2 * math.pi
            LP.ball(f'{c.name}_fl{k}', 0.1, (math.cos(a) * 0.3, math.sin(a) * 0.26, 0), Pk, ring, (1, 1, 0.85), seg=6, ring=4)
        LP.cyl(f'{c.name}_flNeck', 0.05, 0.04, 0.5, (0, -0.3, 0.25), Pk, seg=6, parent=ring, rot=(rad(-15), 0, 0))
        LP.ball(f'{c.name}_flHead', 0.08, (0, -0.37, 0.5), Pk, ring, seg=6, ring=4)
        LP.cyl(f'{c.name}_flBeak', 0.035, 0.01, 0.12, (0, -0.45, 0.47), LP.mat('FlBeak', '#1c1c20'), seg=4, parent=ring, rot=(rad(100), 0, 0))
    return c


def laugh_keys(c, place, rz, f0, f1, period=4, seed=0, slap='R', strength=1.0, set_extra=None):
    """Laugh loop from f0 to f1: inhale (lean back, mittens on belly) / bend forward with a knee slap, shaking."""
    rr = random.Random(seed); i = 0
    for f in range(f0, f1 + 1, period // 2):
        c.place(place, rz + rr.uniform(-6, 6))
        if i % 2 == 0:      # bend + slap
            arms = {'L': (30, 25, 95), 'R': (40, 10, 10)} if slap == 'R' else {'L': (40, 10, 10), 'R': (30, 25, 95)}
            c.pose(lean=-38 * strength, nod=22, tilt=rr.uniform(-10, 10), arms=arms, legs={'L': (16, 6, 22), 'R': (16, 6, 22)})
            c.bob(-0.06); c.expr('laugh')
        else:               # straighten back, belly hold, head thrown back
            c.pose(lean=12 * strength, nod=24, tilt=rr.uniform(-10, 10), arms={'L': (35, 22, 100), 'R': (35, 22, 100)},
                   legs={'L': (4, 6, 6), 'R': (4, 6, 6)})
            c.bob(0.0); c.expr('laugh')
        if set_extra: set_extra(c, f, i)
        c.key(f); i += 1
