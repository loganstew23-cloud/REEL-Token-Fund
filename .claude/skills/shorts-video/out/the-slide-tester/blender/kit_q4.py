"""Story kit for shots 13-16 (q4) of The Slide Tester.   import kit_q4 as K
Built on world.py (W) + blocky.py (B); never edits them."""
import bpy, math, random
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
LINEAR = []


def hide_tree(o):
    """Hide an object and all its children (static, no keys)."""
    for x in [o] + list(o.children_recursive):
        x.hide_render = True; x.hide_viewport = True


def lose_right_flipflop(h):
    """The hero lost his RIGHT flip-flop in shot 12: hide its sole + strap (static)."""
    for o in (h.flip['R'], bpy.data.objects[f'{h.name}.ffsR']):
        o.hide_render = True; o.hide_viewport = True


def pivot(c, name, centre_up=0.81):
    """Parent the character root to a pivot empty at the body's middle (spins/flips turn about the belly, not the feet).
    Key the pivot (location + rotation_euler); key the joints with c.pose(...) + c.key(f, root=False)."""
    p = B.empty(name)
    c.root.parent = p; c.root.location = (0, 0, -centre_up); c.root.rotation_euler = (0, 0, 0)
    return p


def kp(p, f, loc, rot):
    p.location = loc; p.rotation_euler = tuple(rad(a) for a in rot)
    p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)


def snack_open(Hs, name='Snack'):
    """Cut a serving niche into the snack hut behind the counter (so a vendor can stand 'inside'), move the dark window
    panel to the niche's back wall. Returns the vendor's feet point (centre of the niche, z 0)."""
    root = Hs['root']; body = bpy.data.objects[name + '_body']
    loc = root.location
    cut = T.box(name + '_nichecut', (5.0, 2.6, 1.3), (loc.x, loc.y + 0.75, 1.82))
    cut.hide_render = True; cut.hide_viewport = True
    bo = body.modifiers.new('niche', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    win = bpy.data.objects[name + '_win']; win.location = (0, -0.48, 1.82); win.scale = (1.0, 1.0, 1.1)
    # dark interior floor so the niche reads as a room, not a hole
    fl = T.box(name + '_nichefl', (4.9, 1.9, 0.04), (0, 0.45, 1.19), B.mat('HutDark', '#5a3a22', rough=0.7)); fl.parent = root
    return Vector((loc.x, loc.y + 0.25, 0))


def chip_burst(tray, f, n=12, seed=5, up=1.6, spread=1.1, life=10, cheese=True):
    """At frame f the tray's chips (and extra chips + cheese drops) burst up and out, fall back below the counter edge.
    The tray's own chips fly too. Cheese blob squashes flat."""
    r = random.Random(seed); Mc = B.mat('Chip', '#f6c445', rough=0.6); Mch = B.mat('Cheese', '#ff9f1a', rough=0.25)
    bpy.context.view_layer.update()
    base = tray.matrix_world.translation.copy() + Vector((0, 0, 0.15))
    objs = [o for o in tray.children if '_c' in o.name and not o.name.endswith('_ch')]
    for k in range(n):
        t = T.tri_obj(f'{tray.name}_burst{k}', [(-0.08, 0, 0), (0.08, 0, 0), (0, 0, 0.13)], [(0, 1, 2)], Mc, None, solid=0.012)
        objs.append(t)
    for k in range(5 if cheese else 0):
        objs.append(T.sphere(f'{tray.name}_drop{k}', 0.05, (0, 0, 0), Mch, (1, 1, 0.7), seg=10, ring=6))
    for i, o in enumerate(objs):
        local = o.parent is not None
        p0 = o.location.copy() if local else base.copy()
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(0.4, 1.0) * spread; vz = r.uniform(0.6, 1.0) * up
        if local: start_vis = 1.0
        else: start_vis = 0.001
        rot0 = Vector(o.rotation_euler); spin = Vector((r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-9, 9)))
        o.location = p0; o.scale = (start_vis,) * 3; o.keyframe_insert('location', frame=f - 1); o.keyframe_insert('scale', frame=f - 1)
        o.rotation_euler = rot0; o.keyframe_insert('rotation_euler', frame=f - 1)
        for j in range(0, life + 1, 2):
            tt = j / 12 * 1.6
            d = Vector((math.cos(a) * sp * tt, math.sin(a) * sp * tt, vz * 2.2 * tt - 4.9 * tt * tt))
            o.location = p0 + d; o.rotation_euler = rot0 + spin * tt
            o.scale = (1.0 if j < life else 0.001,) * 3
            o.keyframe_insert('location', frame=f + j); o.keyframe_insert('scale', frame=f + j); o.keyframe_insert('rotation_euler', frame=f + j)
    ch = bpy.data.objects.get(tray.name + '_ch')
    if ch:
        s0 = ch.scale.copy()
        for ff, s in ((f - 1, s0), (f, Vector((s0.x * 1.9, s0.y * 1.7, s0.z * 0.35))), (f + 2, Vector((s0.x * 1.6, s0.y * 1.5, s0.z * 0.5)))):
            ch.scale = s; ch.keyframe_insert('scale', frame=ff)


def head_chip(c, name='headchip', f_on=None):
    """A nacho chip stuck in the hair on the BACK of the head (sticks up like a fin when he lies face down) + a cheese dab."""
    U, hr, hh = c.U, c.hr, c.hh
    t = T.tri_obj(name, [(-0.1, 0, 0), (0.1, 0, 0), (0, 0, 0.17)], [(0, 1, 2)], B.mat('Chip', '#f6c445', rough=0.6), None, solid=0.016)
    t.parent = c.head; t.location = (0.03, hr * 0.92, hh * 0.62); t.rotation_euler = (rad(-62), rad(18), rad(8))
    d = T.sphere(name + '_ch', 1.0, (-0.04, hr * 0.97, hh * 0.45), B.mat('Cheese', '#ff9f1a', rough=0.25), (0.11, 0.035, 0.08), seg=12, ring=8)
    d.parent = c.head
    if f_on is not None:
        for o in (t, d): B.show(o, 1, False); B.show(o, f_on, True)
    return t


def island(name, centre, size, top=0.0):
    """Tiled platform rising out of the pool (pool floor -1.45 to deck height top), white coping."""
    cx, cy = centre; sx, sy = size
    T.box(name, (sx, sy, 1.45 + top), (cx, cy, (top - 1.45) / 2), W.deck_mat())
    for j, (s2, o) in enumerate([((sx + 0.3, 0.3, 0.12), (0, sy / 2)), ((sx + 0.3, 0.3, 0.12), (0, -sy / 2)),
                                 ((0.3, sy, 0.12), (sx / 2, 0)), ((0.3, sy, 0.12), (-sx / 2, 0))]):
        B.rbox(f'{name}_cope{j}', s2, (cx + o[0], cy + o[1], top + 0.03), B.mat('Coping', '#ffffff', rough=0.3), bevel=0.05)


def hide_floats_in(x0, x1, y0, y1):
    for o in bpy.data.objects:
        if o.name.startswith('float') and x0 - 1 < o.location.x < x1 + 1 and y0 - 1 < o.location.y < y1 + 1:
            o.hide_render = True; o.hide_viewport = True


def relinear():
    for o in LINEAR:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            if fc.data_path == 'hide_render': continue
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.update()


LAND = Vector((1.5, -15.13, 1.31))     # hero pivot lying face down across the main counter, head in the main tray (tray local y 1.75)
LAND_ROT = (-90, 180, 180)
DANGLE = dict(la=(0, 90), ra=(0, 88), le=35, re=40, ll=(80, 6), rl=(78, 8), lk=16, rk=16, head=(6, 0, 4))


def crumbs(Hs, n=9, seed=11):
    """Static chips + cheese drops left on the counter after the hit."""
    r = random.Random(seed); c = Hs['counter']; Mc = B.mat('Chip', '#f6c445', rough=0.6)
    for k in range(n):
        t = T.tri_obj(f'crumb{k}', [(-0.08, 0, 0), (0.08, 0, 0), (0, 0, 0.13)], [(0, 1, 2)], Mc, None, solid=0.012)
        t.location = (c.x + r.choice((-1, 1)) * r.uniform(0.45, 1.3), c.y - r.uniform(0.25, 0.85), c.z + 0.01)
        t.rotation_euler = (rad(r.uniform(-8, 8)), rad(r.uniform(-8, 8)), rad(r.uniform(0, 360)))
        t.rotation_euler.x += rad(90) * 0     # flat-ish on the counter: the triangle lies in local XZ -> tip it down
        t.rotation_euler = (rad(90 + r.uniform(-6, 6)), 0, rad(r.uniform(0, 360)))
    for k in range(4):
        T.sphere(f'cheesedrop{k}', 1.0, (c.x + r.uniform(-0.9, 0.9), c.y - r.uniform(0.3, 0.8), c.z + 0.005), B.mat('Cheese', '#ff9f1a', rough=0.25),
                 (r.uniform(0.05, 0.1), r.uniform(0.04, 0.08), 0.012), seg=12, ring=6)
