"""Story helpers for Sneeze Town shots 05-08 (build agent q2).   import kit_q2 as K
Workarounds for world.py (not edited, others import it):
  fix_bus_stop(): the shelter's back glass sat on the ROAD side (+Y) with the seat in front of it, so a sitter facing the road
                  (+Y, as CONTRACT says) looked into the glass; the house mailbox s_mail3 (8.5, -37.2) stood inside the shelter;
                  the shelter posts floated 0.12 m over the grass.
                  -> glass moved to the back posts (y -37.98), seat to y -37.62 (H['bus_seat'] updated), mailbox to x 9.75,
                  a concrete pad (top z 0.12) under the shelter.
  ground_mailboxes(): street mailboxes stood at z 0.12 on grass (floating 0.14 m) -> z -0.03.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import world as W

rad = math.radians
M = B.mat

def fix_bus_stop():
    ob = bpy.data.objects
    if 'bs_back' in ob: ob['bs_back'].location.y = -37.98
    if 'bs_seat' in ob: ob['bs_seat'].location.y = -37.62
    W.H['bus_seat'] = (7.0, -37.62, 0.59)
    if 's_mail3' in ob: ob['s_mail3'].location = (9.75, -37.0, -0.03)
    # the shelter stood on the grass with its posts 0.12 m up in the air: a concrete pad flush with the sidewalk (top z 0.12)
    T.box('bs_pad', (4.3, 3.0, 0.14), (7.0, -37.95, 0.05), M('Concrete', '#cfcac0'))
    return W.H['bus_seat']

def ground_mailboxes():
    """world.south_street puts the mailboxes at z 0.12 (sidewalk top) but they stand on the grass at y -37.2: drop them."""
    for o in bpy.data.objects:
        if o.name.startswith('s_mail') and o.parent is None and o.location.z > 0.05: o.location.z = -0.03

def shopping_bag(name):
    """Blue tote grocery bag with a baguette + greens sticking out; origin at the top of the handles (hang it from a hand)."""
    root = B.empty(name)
    B.rbox(name + '_b', (0.34, 0.2, 0.36), (0, 0, -0.3), M('ToteBag', '#2e86de', rough=0.7), root, 0.02)
    B.rbox(name + '_bread', (0.08, 0.08, 0.3), (0.08, 0.02, -0.05), M('Crust', '#d39a4c', rough=0.6), root, 0.035).rotation_euler = (0, rad(14), 0)
    T.sphere(name + '_leaf', 0.08, (-0.07, 0, -0.1), M('Lettuce', '#6cc24a', rough=0.7), (1, 0.8, 1.2), seg=10, ring=6).parent = root
    T.tube(name + '_h', [(-0.1, 0, -0.12), (-0.06, 0, 0.0), (0.06, 0, 0.0), (0.1, 0, -0.12)], 0.012, M('ToteBag', '#2e86de'), root)
    return root

def hinged_bin(name, loc):
    """Green trash bin like world.bin_, but its lid is hinged at the back (+Y) so it can flip open and slam: returns (root, hinge)."""
    root = B.empty(name, loc)
    T.cyl(name + '_b', 0.28, 0.24, 0.85, (0, 0, 0.43), M('BinGreen', '#2f6e4a', rough=0.5), seg=14).parent = root
    T.cyl(name + '_rim', 0.295, 0.295, 0.04, (0, 0, 0.86), M('BinLid', '#24573a'), seg=14).parent = root
    hinge = B.empty(name + '_hinge', (0, 0.3, 0.9), root)
    T.cyl(name + '_l', 0.31, 0.31, 0.06, (0, -0.3, 0.0), M('BinLid', '#24573a'), seg=14).parent = hinge
    B.rbox(name + '_hdl', (0.12, 0.04, 0.04), (0, -0.55, 0.04), M('BinLid', '#24573a'), hinge, 0.01)
    return root, hinge

def nose_target(c, d_front=0.3, dz=-0.2):
    """World point in front of c's nose/upper lip (neck space), where a hand centre should sit to press under the nose."""
    bpy.context.view_layer.update(); U = c.U; zc = c.hh / 2 + 0.04 * U
    return c.neck.matrix_world @ Vector((0, -c.hr - d_front * U, zc + dz * U))

def hold_nose(c, f, loc, rot, ground, expr=None, base='stand', sit=None, **pose):
    """Key a pose where the RIGHT hand is pressed under the nose (solved with A.reach_grid for the given head/body).
    sit = seat (x, y, z) to use c.sit_at instead of planting soles."""
    d = dict(B.POSES[base]); d.update(pose); d.pop('ra', None); d.pop('re', None)
    if sit is not None:
        c.sit_at(sit, rot, base, None, None, **d)
    else:
        c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rot)); c.pose(**d)
    tg = nose_target(c)
    m, fw, o, b = A.reach_grid(c, 'R', tg, fwds=range(0, 181, 10), outs=range(-90, 91, 10), bends=(10, 30, 50, 70, 90, 110, 130, 150), **d)
    d['ra'] = (fw, o); d['re'] = b; print('hold_nose', c.name, f, 'miss %.3f' % m, fw, o, b)
    if sit is not None:
        c.sit_at(sit, rot, base, f, expr, **d)
    else:
        A.plant(c, f, loc, rot, base, expr, ground, **d)
    return m

# ------------------------------------------------------------------------------------------------ animals
def cat_blink(cat, f, hold=2):
    """Slow blink: both eyes squash to a line at f..f+hold and reopen."""
    for o in cat['head'].children:
        if '_eye' in o.name:
            s0 = o.scale.copy()
            for ff, k in ((f - 1, 1.0), (f + 1, 0.12), (f + 1 + hold, 0.12), (f + 3 + hold, 1.0)):
                o.scale = (s0.x, s0.y, s0.z * k); o.keyframe_insert('scale', frame=ff)
            o.scale = s0

def tail_flick(cat, f0, f1, per=6, amp=25, base=(0, 0, 0)):
    f, i = f0, 0
    while f <= f1:
        s = (1 if i % 2 == 0 else -1)
        cat['tail'].rotation_euler = (rad(base[0] + 8 * s), rad(base[1]), rad(base[2] + amp * s)); cat['tail'].keyframe_insert('rotation_euler', frame=f)
        f += per / 2; i += 1

def cat_legs(cat, f, front=0, back=0, lie=False):
    """Key leg swing (deg, + = forward) for front pair (0, 1) and back pair (2, 3); lie=True = tucked loaf legs."""
    for k, p in cat['legs'].items():
        if lie: p.rotation_euler = (rad(-80 if k < 2 else 80), 0, 0)
        else: p.rotation_euler = (rad(-(front if k < 2 else back)), 0, 0)
        p.keyframe_insert('rotation_euler', frame=f)

def cat_body(cat, f, z=None, rot=(0, 0, 0)):
    u = cat['u']; b = cat['body']
    b.location = (0, 0, 0.9 * u if z is None else z); b.rotation_euler = tuple(rad(a) for a in rot)
    b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)

def pigeon_key(p, f, loc=None, rot=None, head=(0, 0, 0), body=(0, 0, 0)):
    if loc is not None: p['root'].location = loc; p['root'].keyframe_insert('location', frame=f)
    if rot is not None: p['root'].rotation_euler = (0, 0, rad(rot)); p['root'].keyframe_insert('rotation_euler', frame=f)
    p['head'].rotation_euler = tuple(rad(a) for a in head); p['head'].keyframe_insert('rotation_euler', frame=f)
    p['body'].rotation_euler = tuple(rad(a) for a in body); p['body'].keyframe_insert('rotation_euler', frame=f)

def wings_rest(p, f):
    for w in p['wings']: w.rotation_euler = (0, 0, 0); w.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------------------------------------ wind
def sway(o, f0, f1, per=8, amp=3.0, axis=1, seed=0):
    r = random.Random(seed); f = f0; i = 0; ph = r.uniform(0, 6.28)
    base = o.rotation_euler.copy()
    while f <= f1:
        e = base.copy(); e[axis] = base[axis] + rad(amp * math.sin(ph + i * math.pi / 2)); o.rotation_euler = e
        o.keyframe_insert('rotation_euler', frame=f); f += per / 4; i += 1
    o.rotation_euler = base

def flag(name, loc, h=4.0, w=1.6, ht=1.0, c='#e74c3c', segs=6):
    """Pole + a flag made of hinged segments (each a child of the previous) so it can ripple. Returns (root, segments)."""
    root = B.empty(name, loc)
    T.cyl(name + '_pole', 0.05, 0.04, h, (0, 0, h / 2), M('Pole', '#c9ccd1', metal=0.7), seg=8).parent = root
    T.sphere(name + '_knob', 0.08, (0, 0, h + 0.05), M('Brass', '#d4a73a', rough=0.3, metal=0.8), seg=10, ring=6).parent = root
    prev = B.empty(name + '_s0', (0.04, 0, h - ht / 2 - 0.05), root); out = [prev]
    sw = w / segs
    for k in range(segs):
        B.rbox(f'{name}_p{k}', (sw * 1.02, 0.03, ht), (sw / 2, 0, 0), M(f'Flag{c}', c, rough=0.6), prev, 0.005)
        if k < segs - 1:
            nx = B.empty(f'{name}_s{k + 1}', (sw, 0, 0), prev); out.append(nx); prev = nx
    return root, out

def flutter(segs, f0, f1, per=4, amp=14, yaw=0):
    """Ripple: each segment yaws (Z) with a phase lag along the flag."""
    f = f0; i = 0
    while f <= f1:
        for k, s in enumerate(segs):
            s.rotation_euler = (0, 0, rad((yaw if k == 0 else 0) + amp * math.sin(i * math.pi / 2 - k * 0.9)))
            s.keyframe_insert('rotation_euler', frame=f)
        f += per / 4; i += 1

def drifters(name, n, f0, f1, a_box, b_box, mat, size=(0.02, 0.05), seed=1, shape='dot'):
    """n small things (pollen dots / petals / leaves) flying linearly from a random point in a_box to one in b_box between
    staggered frames inside f0..f1 (hidden by scale outside). Boxes = ((x0, y0, z0), (x1, y1, z1)). Keys are LINEAR."""
    r = random.Random(seed); out = []
    for k in range(n):
        if shape == 'dot':
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        else:
            bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
        o = T.mesh_obj(f'{name}{k}', bm, mat, smooth=True); o.visible_shadow = False
        p0 = Vector([r.uniform(a_box[0][i], a_box[1][i]) for i in range(3)])
        p1 = Vector([r.uniform(b_box[0][i], b_box[1][i]) for i in range(3)])
        s = r.uniform(*size); fa = r.uniform(f0, f0 + (f1 - f0) * 0.6); fb = min(f1 + 4, fa + (f1 - f0) * r.uniform(0.5, 0.9))
        sc = (s, s * (0.6 if shape != 'dot' else 1), s)
        for ff, p, k2 in ((1, p0, 0.0), (fa - 0.01, p0, 0.0), (fa, p0, 1.0), (fb, p1, 1.0)):
            if ff < 1: continue
            o.location = p; o.scale = tuple(x * k2 + 0.0001 for x in sc)
            o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
        if shape != 'dot':
            for ff in (fa, fb):
                o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)); o.keyframe_insert('rotation_euler', frame=ff)
        out.append(o)
    return out

def petal_mat(c):
    return M(f'Petal{c}', c, rough=0.6)

def low_z(c):
    """Lowest world z of c's limbs + torso + head (sampled corners of the boxes), for crawling / lying poses."""
    bpy.context.view_layer.update(); z = 1e9
    for o in c.parts:
        mw = o.matrix_world
        for v in o.bound_box: z = min(z, (mw @ Vector(v)).z)
    return z

def plant_low(c, f, loc, rot, pose='stand', expr=None, ground=0.0, rot_x=0.0, **over):
    """Key a pose with its LOWEST point (any part) exactly on `ground` (crawl, prone, lying). rot_x tips the whole body (deg)."""
    c.root.location = loc; c.root.rotation_euler = (rad(rot_x), 0, rad(rot)); c.P(pose, **over)
    dz = ground - low_z(c); c.root.location.z += dz
    c.key(f)
    if expr: c.face(f, expr)
    return c

def constant_at(objs, f):
    """Make the key AT frame f of every fcurve on objs CONSTANT (hard cut to the next key: a hidden teleport/turn)."""
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            for k in fc.keyframe_points:
                if abs(k.co.x - f) < 0.01: k.interpolation = 'CONSTANT'

def flower_patches(spots, seed=1):
    """Extra flower-meadow patches (world.flower_field_mat) draped on the hill: spots = [(cx, cy, w, d)]."""
    for k, (cx, cy, w, d) in enumerate(spots):
        bm = bmesh.new(); n = 6; vv = []
        for j in range(n + 1):
            row = []
            for i in range(n + 1):
                x, y = cx - w / 2 + w * i / n, cy - d / 2 + d * j / n; row.append(bm.verts.new((x, y, W.hill_z(x, y) + 0.06)))
            vv.append(row)
        for j in range(n):
            for i in range(n): bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
        T.mesh_obj(f'q2field{k}', bm, W.flower_field_mat(), smooth=True)
