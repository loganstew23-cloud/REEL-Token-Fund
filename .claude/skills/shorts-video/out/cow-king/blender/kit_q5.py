"""Kit q5 (shots 10, 11): the king's eye at the plane window, passengers, helpers. Uses only world.py calls."""
import bpy, math
from mathutils import Vector
import world as W, toolkit as T, blocky as B, blocky_act as A
rad = math.radians
def up(): bpy.context.view_layer.update()
def unseat(rc):
    """Take away the cabin seats at [(row, col)] (they stand between the lens and the king)."""
    up(); P = [W.seat(*q) for q in rc]; me = W._P['P_seat']
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data == me]:
        if any(abs(o.location.x - p.x) < .1 and abs(o.location.y - p.y) < .1 for p in P): bpy.data.objects.remove(o)
def eye_at(k, sd, p, rz, f=None):
    """Move the king so that the middle of his eye sd is at p while he is turned rz (deg)."""
    k.root.rotation_euler = (0, 0, rad(rz)); up(); e = k.eye[sd].matrix_world.translation.copy(); k.root.location += Vector(p) - e; up()
    if f is not None: k.root.keyframe_insert('location', frame=f); k.root.keyframe_insert('rotation_euler', frame=f)
def eyes_on(k, f, target, sds='LR', dx=0, dz=0):
    """Each eye turns by itself so that the pupil points at the world point (dx, dz = extra degrees)."""
    up()
    for sd in sds:
        e = k.eye[sd]; d = (e.parent.matrix_world.inverted() @ Vector(target)).normalized(); az = math.atan2(d.x, -d.y) + rad(dx); el = math.asin(max(-1, min(1, d.z))) + rad(dz)
        e.rotation_euler = (-max(-.6, min(.6, el)), 0, max(-.7, min(.7, az))); e.keyframe_insert('rotation_euler', frame=f)
def beyond(cam, through, dist): d = (Vector(through) - Vector(cam)).normalized(); return Vector(cam) + d * dist
def key_light(l, f, power, color=None):
    d = l.data; d.energy = power; d.keyframe_insert('energy', frame=f)
    if color: d.color = B.lin(color)[:3]; d.keyframe_insert('color', frame=f)
def spot(name, loc, at, power, c='#fff0d8', size=60, r=1.0):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = power; l.color = B.lin(c)[:3]; l.spot_size = rad(size); l.spot_blend = .6; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); T.link(o); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def rider(row, col, f=1, expr='open', **kw): c = W.folk(20 + row * 4 + col, f'pax{row}{col}'); c.sit_at(W.seat(row, col), 0, f=f, expr=expr, **kw); return c
def gift(loc, rz=0, s=1.0):
    """Granny's present: coral box, white ribbon and bow (floor prop near the lens)."""
    e = B.empty('Gift', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; R, Wh = B.mat('GiftR', '#ff4f7a', .5), B.mat('GiftW', '#fffaf0', .5)
    B.rbox('gb', (.40, .40, .30), (0, 0, .15), R, e, .025); B.rbox('gl', (.44, .44, .08), (0, 0, .31), R, e, .025); B.rbox('g1', (.07, .45, .36), (0, 0, .182), Wh, e, .01); B.rbox('g2', (.45, .07, .36), (0, 0, .182), Wh, e, .01)
    for sx in (-1, 1): T.sphere('gw', .10, (sx * .085, 0, .41), Wh, (1, .5, .55), 18, 12).parent = e
    T.sphere('gk', .045, (0, 0, .40), Wh, seg=14, ring=10).parent = e; return e
def popcorn(loc, rz=0, s=1.0, spill=9, seed=4):
    """Striped popcorn tub with some on the floor."""
    import random
    r = random.Random(seed); e = B.empty('Pop', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; a, b, y = B.mat('PopA', '#fffaf0', .6), B.mat('PopB', '#ff7a2e', .6), B.mat('PopY', '#fff0b8', .8); o = []; n = 16
    for i in range(n):
        t = lambda k: (k * math.tau / n + .2); p = [(math.cos(t(i)), math.sin(t(i))), (math.cos(t(i + 1)), math.sin(t(i + 1)))]; import bmesh; bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in ((p[0][0] * .10, p[0][1] * .10, 0), (p[1][0] * .10, p[1][1] * .10, 0), (p[1][0] * .145, p[1][1] * .145, .30), (p[0][0] * .145, p[0][1] * .145, .30))]); o.append(T.mesh_obj('ps', bm, a if i % 2 else b))
    for i in range(34 + spill):
        if i < 34: q, h = r.uniform(0, 6.28), .125 * math.sqrt(r.random()); p = (math.cos(q) * h, math.sin(q) * h, .30 + .05 * (1 - h / .125) + r.uniform(0, .02))
        else: q, h = r.uniform(0, 6.28), r.uniform(.17, .42); p = (math.cos(q) * h, math.sin(q) * h, .022)
        o.append(T.sphere('pk', r.uniform(.024, .034), p, y, (1, r.uniform(.7, 1), r.uniform(.7, .95)), 10, 7))
    m = W.join(o, 'PopM'); q = W.put(m, (0, 0, 0)); q.parent = e; return e
def two_eyes(k, cam, wR, wL, D, f, rz0, mix=1.0):
    """King's eye R in the window at wR, D metres from the camera; with mix 1 he is turned so that eye L sits in the window at wL."""
    E = beyond(cam, wR, D); best = None; want = (Vector(wL) - Vector(cam)).normalized()
    if mix > 0:
        for rz in [rz0 + q for q in range(-50, 51, 5)]:
            eye_at(k, 'R', E, rz); d = (k.eye['L'].matrix_world.translation - Vector(cam)).normalized(); m = abs(math.atan2(d.y, d.x) - math.atan2(want.y, want.x)) + abs(rz - rz0) * 1e-4
            if best is None or m < best[0]: best = (m, rz)
        rz0 += (best[1] - rz0) * mix
    eye_at(k, 'R', E, rz0, f); return best
def floor_hands(c, f, z=.0):
    """Turn both arms (after a kneeling pose) until the hands rest on the floor, then key."""
    U = c.U
    for sd in 'L':
        hs = [o for o in c.el[sd].children_recursive if o.type == 'MESH' and '.hand' in o.name]
        def low(): up(); return min((o.matrix_world @ Vector(q)).z for o in hs for q in ([v.co for v in o.data.vertices][::3]))
        sh = c.sh[sd]; r0 = sh.rotation_euler.x; best = None
        for q in range(0, 100, 3):
            sh.rotation_euler.x = r0 + rad(q - 20); c.el[sd].rotation_euler.x = max(-2.2, min(0, -(c.pelvis.rotation_euler.x + sh.rotation_euler.x))); v = abs(low() - z)
            if best is None or v < best[0] - 1e-4: best = (v, sh.rotation_euler.x, c.el[sd].rotation_euler.x)
        sh.rotation_euler.x = best[1]; c.el[sd].rotation_euler.x = best[2]; print('hand', sd, f, round(best[0], 3)); c.sh['R'].rotation_euler.x = best[1]; c.el['R'].rotation_euler.x = c.el['L'].rotation_euler.x
    c.key(f)
def wisp(pts, f0, f1, f2, col='#ff9d4a', r=.016, name='Wisp'):
    """Cartoon smell: a soft ribbon that grows along pts (f0..f1) and is sniffed in at its end (..f2)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 10; n = len(pts) - 1
    for i, (q, p) in enumerate(zip(sp.points, pts)): q.co = (*p, 1); q.radius = .25 + 1.0 * math.sin(math.pi * i / n) ** .7
    o = bpy.data.objects.new(name, cu); T.link(o); cu.materials.append(B.mat(name + 'M', col, .8, emit=.7, haze=False)); o.visible_shadow = False
    for f, a, b in ((-2, 0, 0), (f0, 0, 0), (f1, .10, 1), (f2, 1, 1)): cu.bevel_factor_start, cu.bevel_factor_end = a, b; cu.keyframe_insert('bevel_factor_start', frame=f); cu.keyframe_insert('bevel_factor_end', frame=f)
    o.hide_render = True; o.keyframe_insert('hide_render', frame=-2); o.hide_render = False; o.keyframe_insert('hide_render', frame=math.ceil(f0) + 1); o.hide_render = True; o.keyframe_insert('hide_render', frame=f2); return o
