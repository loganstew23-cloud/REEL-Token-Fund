"""Story props + helpers for shots 4-6 (render agent q2) of 'Mervin, the Yodeling Neighbor' (low-poly).   import kit_q2 as K
Built only from lowpoly.py (LP) + world.py (W). Low-poly, pixel textures, flat shading.
- spoon_q1(name, hand, tilt)      shot 3's spoon (kit_q1.spoon) gripped in a mitten (used in shot 4; spoon() is an older own model)
- spoon(name, hand)               own big silver spoon heaped with snow (unused)
- breath(name, ...)               white breath puff burst from a mouth (keyed)
- cap_key(c, f, flop)             'You' nightcap: 0 = normal, 1 = flopped forward over one eye
- kitchen_fix(k)                  Mervin's kitchen: visible sink basin (W hides it under the slab) + taller room for the duck hat
- drip_cycle(...)                 repeating slow drips from a tap into the sink (keyed)
- goose_reach(g, target, ...)     solve goose neck/head angles so the beak tip touches a point
- mouth_world(c, s, f)            mouth point in world at frame f (mouth decals can be viewport-hidden)
- knit_swatch / bundle / sweater_lift / sweater_top / set_constant   shot 6 helpers
- rocking_chair(name, loc, rz)    low-poly wooden rocking chair; returns (root, rock pivot, seat point)
- needles(name, hand)             one huge knitting needle in a hand
- knit_pile(name, loc)            growing heap of red knit (keyed scale)
- sweater_rig(root)               sleeve pivots so the sleeves can flop down; returns dict
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Euler
import lowpoly as LP

rad = math.radians

# ------------------------------------------------------------------------------------------- shot 4
def spoon(name, hand, size=1.0, tilt=0.0):
    """Big silver spoon heaped with snow, gripped in the mitten: handle runs along the hand's -Z (out of the fist),
    bowl at the end, its hollow towards the hand's -Y (up when the forearm points forward). tilt (deg) dips the spoon
    towards the hand's +Y (keeps it level when the forearm is raised). Returns the spoon root."""
    s = size; St = LP.mat('Spoon', '#c9d2dc', metal=0.7, rough=0.3, floor=0.35); Sn = LP.mat('Snow', '#e9eef8', LP.pix_snow(), 0.5)
    root = LP.empty(name, (0, 0, -0.03), hand, (rad(tilt), 0, 0))
    LP.box(f'{name}_handle', (0.035 * s, 0.018 * s, 0.26 * s), (0, 0, -0.1 * s), St, root)
    LP.box(f'{name}_neck', (0.028 * s, 0.016 * s, 0.06 * s), (0, -0.006 * s, -0.25 * s), St, root, rot=(rad(-12), 0, 0))
    bowl = LP.ball(f'{name}_bowl', 0.075 * s, (0, -0.012 * s, -0.33 * s), St, root, (1.0, 0.32, 1.3), seg=8, ring=5)
    # heaped snow on the bowl (a fat faceted lump + a little peak)
    LP.ball(f'{name}_snow', 0.07 * s, (0, -0.045 * s, -0.33 * s), Sn, root, (1.0, 0.75, 1.15), ico=True)
    LP.ball(f'{name}_snow2', 0.04 * s, (0.01 * s, -0.09 * s, -0.32 * s), Sn, root, (1, 0.9, 1), ico=True)
    return root

def spoon_q1(name, hand, tilt=0.0, size=1.0):
    """Shot 3's spoon (kit_q1.spoon, same look) gripped in a mitten: handle out of the fist along the hand's -Z, bowl
    opening towards the hand's -Y (up when the forearm points forward); tilt (deg) dips it towards the hand's +Y."""
    import kit_q1 as K1
    mount = LP.empty(f'{name}_mount', (0, 0, -0.02), hand, (rad(tilt), 0, 0))
    sp = K1.spoon(name, size); sp.parent = mount; sp.location = (0, 0, -0.4 * size); sp.rotation_euler = (rad(90), 0, 0)
    return mount

def breath(name, src, direction, f0, n=6, life=9, size=0.16, travel=0.9, seed=3):
    """White breath puff bursting from world point src at frame f0 along direction: n faceted puffs pop out, swell,
    drift and shrink away over `life` frames."""
    rr = random.Random(seed); m = LP.mat('Breath', '#f2f5ff', floor=0.85)
    d = Vector(direction).normalized(); up = Vector((0, 0, 1)); side = d.cross(up).normalized()
    out = []
    for i in range(n):
        o = LP.ball(f'{name}{i}', size, src, m, ico=True)
        st = f0 + (i % 3) * 0.0
        sp = Vector(src)
        jit = side * rr.uniform(-0.25, 0.25) + up * rr.uniform(-0.1, 0.25)
        tgt = sp + (d + jit) * travel * rr.uniform(0.6, 1.0)
        k = rr.uniform(0.7, 1.15)
        for f, u, sc in ((f0 - 1, 0.0, 0.001), (f0, 0.12, 0.3 * k), (f0 + 2, 0.5, 0.9 * k), (f0 + life * 0.6, 0.82, 1.0 * k), (f0 + life, 1.05, 0.001)):
            o.location = sp.lerp(tgt, u) + up * 0.15 * u * u; o.scale = (sc, sc * 0.85, sc * 0.8)
            o.keyframe_insert('location', frame=round(f)); o.keyframe_insert('scale', frame=round(f))
        out.append(o)
    return out

def cap_key(c, f, flop=0.0, side=1):
    """'You' nightcap. flop 0 = W's normal floppy cap; 1 = the cap slides forward and its tip + pompom flop down in front of
    one eye (side 1 = character's left eye). flop may overshoot a little (1.1). Keys the cap pivot + tip."""
    capb = bpy.data.objects[f'{c.name}_cap']; tip = c.cap_tip
    u = max(0.0, min(1.0, flop))
    capb.rotation_euler = Euler((rad(12 + 14 * flop), rad(-8 - side * 6 * flop), 0))
    capb.location = (0, 0.02 - 0.03 * flop, c.head_r * 1.55 - 0.015 * flop)
    eye_l, eye_r = Vector((0.073, -0.184, 0.24)), Vector((-0.082, -0.172, 0.243))
    eye = eye_l if side == 1 else eye_r
    pivot = Vector(capb.location) + capb.rotation_euler.to_matrix() @ Vector((0, 0, 0.26))
    d_head = (eye + Vector((0, -0.07, 0.01)) - pivot)
    d_cap = (capb.rotation_euler.to_matrix().inverted() @ d_head).normalized()
    e_flop = d_cap.to_track_quat('Z', 'Y').to_euler()
    e0 = Euler((rad(-20), rad(70), 0))
    tip.rotation_euler = Euler([a + (b - a) * flop for a, b in zip(e0, e_flop)])
    tip.scale = (1, 1, 1 + (d_head.length / 0.37 - 1) * u)
    for o in (capb, tip):
        o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

def mouth_world(c, s, f):
    """World point of the character's mouth at frame f (mouth decals may be viewport-hidden, so use the head matrix)."""
    s.frame_set(f); p, n = c.surf(0, c.mouth_v - 4, 0.02)
    return c.head.matrix_world @ (p + n * 0.03)

# ------------------------------------------------------------------------------------------- shot 5
def kitchen_fix(k, tall=4.0):
    """Mervin's kitchen as W builds it hides MK_sinkhole under the MK_sink slab (sink reads as a flat steel plate) and is
    3.0 m tall, so Mervin's 7-duck hat (top ~3.4 m) pokes through the ceiling. Fix both here (W stays untouched):
    a visible dark basin with a steel rim on top of the slab, and walls/ceiling raised to `tall` (lamp on a cord)."""
    o = k['origin']; ob = bpy.data.objects
    ob['MK_sinkhole'].location.z = o.z + 1.0185; ob['MK_sinkhole'].scale = (1, 1, 0.3)
    ob['MK_sinkhole'].data.materials[0] = LP.mat('SinkBasin', '#3a4656', floor=0.25, spec=0.5, rough=0.25)
    h0 = 3.0
    for nm in ('MK_back', 'MK_left', 'MK_right'):
        w = ob[nm]; w.scale.z = tall / h0; w.location.z = o.z + tall / 2
    ob['MK_ceil'].location.z = o.z + tall + 0.05
    for nm in ('MK_lamp',):
        ob[nm].location.z = o.z + 2.95
    LP.cyl('MK_lampCord', 0.015, 0.015, tall - 3.05, o + Vector((0, 0.5, 3.05 + (tall - 3.05) / 2)), LP.flat_black('Cord'), seg=4)
    ob['MK_light'].location.z = o.z + 2.7
    # a shelf of jars over the counter's left end so the slide along the counter has clutter (cluttered kitchen)
    J = [LP.mat('JarA', '#d9a63a'), LP.mat('JarB', '#3d8a4a'), LP.mat('JarC', '#c8402a')]
    rr = random.Random(5)
    for i, x in enumerate((-2.9, -2.6, -2.35, 2.4, 2.7, 2.95)):
        hh = rr.uniform(0.18, 0.32)
        LP.cyl(f'MK_jar{i}', 0.09, 0.09, hh, o + Vector((x, 2.15, 0.98 + hh / 2)), J[i % 3], seg=6)
        LP.cyl(f'MK_jarlid{i}', 0.095, 0.095, 0.03, o + Vector((x, 2.15, 0.98 + hh + 0.015)), LP.mat('JarLid', '#e8e2d0'), seg=6)

def drip_cycle(name, drop, spout_tip, sink_z, f_start, f_end, period=8, seed=1, big=1.7):
    """Slow drip from a tap: the drop swells at the spout tip, lets go, falls into the sink and splashes; repeats every
    `period` frames from f_start to f_end. Uses W's drop object (keyed location + scale) plus a splash ring."""
    rr = random.Random(seed); tip = Vector(spout_tip); bottom = Vector((tip.x, tip.y, sink_z + 0.02))
    spl = LP.cyl(f'{name}_spl', 0.06, 0.09, 0.012, (tip.x, tip.y, sink_z + 0.008), LP.glow_mat('Water', '#9fd0ff', 1.2), seg=6)
    def K(o, f, loc, sc):
        o.location = loc; o.scale = sc; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    hide = (0.001, 0.001, 0.001)
    K(drop, 1, tip, hide); K(spl, 1, spl.location.copy(), hide)
    if f_start > 2: K(drop, f_start - 1, tip, hide)
    f = f_start
    while f + 5 <= f_end + period:
        g = round(f)
        K(drop, g, tip, (0.6 * big, 0.6 * big, 0.6 * big))
        K(drop, g + 3, tip + Vector((0, 0, -0.015)), (1.0 * big, 1.0 * big, 1.05 * big))
        K(drop, g + 4, tip + Vector((0, 0, -0.04)), (0.9 * big, 0.9 * big, 1.35 * big))
        K(drop, g + 5, bottom, (0.8 * big, 0.8 * big, 1.5 * big))
        K(drop, g + 6, bottom, hide)
        K(spl, g + 4, spl.location.copy(), hide); K(spl, g + 5, spl.location.copy(), (1.0, 1.0, 1.0)); K(spl, g + 6, spl.location.copy(), (1.6, 1.6, 0.6))
        K(spl, g + 7, spl.location.copy(), hide)
        f += period + rr.choice((0, 0, 1))
    return spl

def beak_tip(g):
    bpy.context.view_layer.update()
    return g.head.matrix_world @ Vector((0, -0.215 * g.s, 0.025 * g.s))

def goose_reach(g, target, base_kw=None, neck_rng=(-40, 90), head_rng=(-80, 60), lean_rng=(-10, 50), turn_rng=(0, 0)):
    """Search goose neck/head/lean/turn (pose args) so the beak tip lands on `target` (world). Returns (kw, error m).
    Call after g.place(); keys nothing."""
    target = Vector(target); best = None; kw0 = dict(base_kw or {})
    def err(n, h, l, tr):
        g.pose(**{**kw0, 'neck': n, 'head': h, 'lean': l, 'turn': tr}); return (beak_tip(g) - target).length
    for tr in range(turn_rng[0], turn_rng[1] + 1, 15):
        for n in range(neck_rng[0], neck_rng[1] + 1, 10):
            for h in range(head_rng[0], head_rng[1] + 1, 20):
                for l in range(lean_rng[0], lean_rng[1] + 1, 15):
                    e = err(n, h, l, tr)
                    if best is None or e < best[0]: best = (e, n, h, l, tr)
    e, n, h, l, tr = best
    for step in (5, 2.5, 1.0):
        improved = True
        while improved:
            improved = False
            for d in ((step, 0, 0, 0), (-step, 0, 0, 0), (0, step, 0, 0), (0, -step, 0, 0), (0, 0, step, 0), (0, 0, -step, 0),
                      (0, 0, 0, step), (0, 0, 0, -step)):
                if turn_rng[0] == turn_rng[1] and d[3]: continue
                e2 = err(n + d[0], h + d[1], l + d[2], tr + d[3])
                if e2 < e - 1e-5: e, n, h, l, tr = e2, n + d[0], h + d[1], l + d[2], tr + d[3]; improved = True
    kw = {**kw0, 'neck': n, 'head': h, 'lean': l, 'turn': tr}; g.pose(**kw)
    return kw, e

# ------------------------------------------------------------------------------------------- shot 6
def rocking_chair(name, loc, rot_z=0.0, R=1.6):
    """Low-poly wooden rocking chair facing -Y. Returns (root, rock, seat): rotate rock's X to rock (pivot at the rockers'
    arc centre, so the rockers stay on the ground); `seat` is an empty on the cushion top (parent space for a sitter).
    Seat top (cushion) at 0.575 m."""
    Wd = LP.mat('ChairWood', '#8a5a34', LP.pix_planks('chw', 16, 4), 3.0); Dk = LP.mat('ChairDark', '#5e3b22')
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    rock = LP.empty(f'{name}_rock', (0, 0, R), root)
    body = LP.empty(f'{name}_body', (0, 0, -R), rock)
    for sx in (1, -1):
        for k in range(6):            # curved rocker: 6 short slats along an arc of radius R (contact at y 0)
            a0 = rad(-24 + k * 8); a1 = a0 + rad(8)
            p0 = Vector((0, R * math.sin(a0), R - R * math.cos(a0))); p1 = Vector((0, R * math.sin(a1), R - R * math.cos(a1)))
            seg = LP.box(f'{name}_rk{sx}{k}', (0.05, (p1 - p0).length + 0.02, 0.06), (sx * 0.26, (p0.y + p1.y) / 2, (p0.z + p1.z) / 2 + 0.03), Dk, body)
            seg.rotation_euler = (math.atan2(p1.z - p0.z, p1.y - p0.y), 0, 0)
        for y in (-0.22, 0.22):          # legs
            LP.box(f'{name}_leg{sx}{y}', (0.05, 0.05, 0.44), (sx * 0.26, y, 0.27 + (0.02 if y > 0 else 0.03)), Wd, body)
        LP.box(f'{name}_arm{sx}', (0.06, 0.5, 0.04), (sx * 0.27, -0.02, 0.74), Wd, body)
        LP.box(f'{name}_armpost{sx}', (0.04, 0.04, 0.22), (sx * 0.27, -0.22, 0.62), Wd, body)
    LP.box(f'{name}_seat', (0.58, 0.52, 0.05), (0, 0, 0.5), Wd, body)
    for sx in (1, -1):
        LP.box(f'{name}_back{sx}', (0.05, 0.05, 0.8), (sx * 0.26, 0.29, 0.9), Wd, body, rot=(rad(-10), 0, 0))
    for k, x in enumerate((-0.12, 0.0, 0.12)):
        LP.box(f'{name}_slat{k}', (0.07, 0.025, 0.62), (x, 0.3, 0.9), Wd, body, rot=(rad(-10), 0, 0))
    LP.box(f'{name}_top', (0.62, 0.06, 0.08), (0, 0.36, 1.27), Dk, body, rot=(rad(-10), 0, 0))
    LP.box(f'{name}_cush', (0.5, 0.44, 0.06), (0, 0.0, 0.545), LP.mat('Cushion', '#3d8a4a', LP.pix_noise('csh', 8, 0.8, 1.0), 4), body)
    seat = LP.empty(f'{name}_seatpt', (0, 0.02, 0.575), body)
    return root, rock, seat

def needle(name, hand, length=0.9, rot=(0, 0, 0)):
    """Huge wooden knitting needle in a mitten (along the hand's -Z, sticking out both sides of the fist), ball end."""
    Wd = LP.mat('Needle', '#d9b36a', floor=0.35); B = LP.mat('NeedleKnob', '#c8402a', floor=0.35)
    root = LP.empty(name, (0, -0.01, -0.06), hand, rot)
    LP.cyl(f'{name}_s', 0.018, 0.018, length, (0, 0, -length * 0.35), Wd, seg=5, parent=root)
    LP.cyl(f'{name}_pt', 0.018, 0.0, 0.08, (0, 0, -length * 0.85 - 0.04), Wd, seg=5, parent=root, rot=(math.pi, 0, 0))
    LP.ball(f'{name}_k', 0.04, (0, 0, length * 0.15), B, root, seg=6, ring=4)
    return root

def knit_mat():
    return LP.mat('Knit', '#ffffff', LP.pix_knit(), 1.6)

def knit_pile(name, loc, n=9, seed=4, r=0.55):
    """Lumpy heap of red snowflake knit on the ground (ico lumps under one root). Key root scale to grow it."""
    rr = random.Random(seed); K = knit_mat(); root = LP.empty(name, loc)
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, r * 0.7)
        s = rr.uniform(0.6, 1.0) * r * 0.55
        LP.ball(f'{name}_{i}', s, (math.cos(a) * d, math.sin(a) * d, s * 0.7 + (r * 0.25 if d < r * 0.3 else 0)), K, root, (1.25, 1.1, 0.95), ico=True)
    return root

def sweater_rig(root):
    """Re-hang W's sweater sleeves from pivots at their tops (so they can swing up and flop down). Returns {sx: pivot}."""
    out = {}
    for sx in (1, -1):
        s = bpy.data.objects[f'SweaterSleeve{sx}']
        top = s.location + Vector((0, 0, 2.1))
        pv = LP.empty(f'SleevePivot{sx}', top, root)
        s.parent = pv; s.location = Vector((0, 0, -2.1)); s.rotation_euler = (0, 0, 0)
        pv.rotation_euler = (0, rad(sx * 8), 0)
        out[sx] = pv
    return out

def set_constant(obj, frames):
    """Make the keys at `frames` hold (CONSTANT) until the next key on every F-curve of obj (teleports, pops)."""
    for fc in LP.fcurves(obj):
        for k in fc.keyframe_points:
            if round(k.co.x) in frames: k.interpolation = 'CONSTANT'
        fc.update()

def knit_swatch(name, parent, loc, size=(0.34, 0.05, 0.4)):
    """Flat piece of red knitting hanging off the needles (child of the knitter's spine); key its scale to grow it."""
    root = LP.empty(name, loc, parent)
    LP.box(f'{name}_m', size, (0, 0, -size[2] / 2), knit_mat(), root)
    return root

def bundle(name, parent, loc, r=0.32, seed=7):
    """Armful of red knitting (the finished sweater, bunched up) - a few big knit lumps."""
    rr = random.Random(seed); K = knit_mat(); root = LP.empty(name, loc, parent)
    for i in range(5):
        LP.ball(f'{name}_{i}', r * rr.uniform(0.55, 0.8), (rr.uniform(-r, r) * 0.6, rr.uniform(-r, r) * 0.4, rr.uniform(-r, r) * 0.5), K, root,
                (1.2, 0.9, 0.85), ico=True)
    return root

def sweater_lift(s):
    """Extra Z lift of the sweater root while it is part-way down (scale s), so W's house ridge snow (which does not squash)
    never pokes up through the squashed knit; 0 once fully on."""
    return max(0.0, 0.23 - 0.34 * s)

def sweater_top(s, ridge_snow=10.81, top=10.62):
    """World Z of the top surface on the ridge for sweater scale s (what feet stand on)."""
    return max(ridge_snow, top + sweater_lift(s) + 0.34 * s)
