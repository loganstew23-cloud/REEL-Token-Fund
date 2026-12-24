"""Helpers for shots 02, 03, 15.   import kit_q1 as Q1
fk / hand_to  exact hand position without the depsgraph; key() = A.plant + hands on world targets; legs() = two-bone feet on world targets; sock(c, sd); strip()"""
import bpy, math, random
from mathutils import Vector, Matrix
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad, deg = math.radians, math.degrees; M = W.M; sm, lerp = W.sm, W.lerp
HAND = Vector((0, 0, -.90))
def elbow_m(c, sd): return c.root.matrix_basis @ c.pelvis.matrix_basis @ c.sh[sd].matrix_basis @ c.el[sd].matrix_basis
def fk(c, sd, off=HAND): return elbow_m(c, sd) @ (off * c.U)
def _arm(c, sd, a):
    s = 1 if sd == 'L' else -1; c.sh[sd].rotation_euler = (rad(-a[0]), rad(-s * a[1]), rad(s * a[2])); c.el[sd].rotation_euler = (rad(-a[3]), 0, 0)
def hand_to(c, sd, target, start=(50, 0, 0, 50), off=HAND, reg=2e-6, lim=((-60, 175), (-35, 120), (-85, 85), (0, 140))):
    """Turn shoulder + elbow so the point `off` (elbow space, U) lies on `target` (world), staying near the start angles. Returns (angles, miss in m)."""
    target = Vector(target); a = list(start); st = 24.0
    def cost(q): _arm(c, sd, q); return (fk(c, sd, off) - target).length_squared + reg * sum((x - y) ** 2 for x, y in zip(q, start)) * .01
    best = cost(a)
    while st > .15:
        hit = False
        for i in range(4):
            for s in (1, -1):
                q = list(a); q[i] = max(lim[i][0], min(lim[i][1], q[i] + s * st)); v = cost(q)
                if v < best - 1e-9: a, best, hit = q, v, True
        if not hit: st *= .6
    _arm(c, sd, a); miss = (fk(c, sd, off) - target).length
    if miss > .03: print(f'hand_to {c.name} {sd}: miss {miss:.3f} m')
    return a, miss
def key(c, f, loc, rz, pose='stand', expr=None, hands=None, **over):
    """A.plant, then hands = {'L': target | (target, start) | (target, start, off)} solved on the final body."""
    A.plant(c, f, loc, rz, pose, expr, **over)
    for sd, h in (hands or {}).items(): h = h if isinstance(h, tuple) and isinstance(h[0], Vector) else (Vector(h),); hand_to(c, sd, *h)
    if hands: c.key(f)
    return c
def sole(c, sd): return c.root.matrix_basis @ c.pelvis.matrix_basis @ c.hip[sd].matrix_basis @ c.kn[sd].matrix_basis @ Vector((0, 0, -c.U))
def legs(c, feet, planted='LR'):
    """Both soles on world points (two-bone, knees forward). Pelvis height follows the planted feet. Call after c.pose + root."""
    U = c.U; P = c.root.matrix_basis; h = []
    for sd in planted: s = 1 if sd == 'L' else -1; q = P @ Vector((s * .5 * U, 0, 0)); d = (Vector(feet[sd]).xy - q.xy).length; h.append(feet[sd][2] + math.sqrt(max(.1, (2 * U) ** 2 - d * d)))
    c.pelvis.location.z = min(h) - c.root.location.z - .003
    for sd in 'LR':
        s = 1 if sd == 'L' else -1; v = (P @ c.pelvis.matrix_basis).inverted() @ Vector(feet[sd]) - Vector((s * .5 * U, 0, 0)); D = min(v.length, 2 * U * .9999); v.normalize(); k = 2 * math.acos(D / (2 * U)); f = math.asin(max(-1, min(1, -v.y))); o = math.atan2(s * v.x, -v.z)
        c.hip[sd].rotation_euler = (-(f + k / 2), -s * o, 0); c.kn[sd].rotation_euler = (k, 0, 0)
def sock(c, sd, a='#ff7a5a', b='#fffaf0'):
    """A striped sock foot that hides inside the shoe until the shoe comes off."""
    U = c.U; k = c.kn[sd]; Ma, Mb = M('SockA' + a, a, .9), M('SockB' + b, b, .9); q = [B.rbox('SockF', (.80 * U, .98 * U, .20 * U), (0, -.05 * U, -.89 * U), Mb, k, .08 * U)]
    q += [B.rbox('SockS', (.81 * U, .15 * U, .205 * U), (0, y * U, -.888 * U), Ma, k, .05 * U) for y in (-.36, -.08, .20)] + [B.rbox('SockT', (.82 * U, .16 * U, .19 * U), (0, -.48 * U, -.895 * U), Ma, k, .07 * U)]
    return q
def vis(objs, f, on, F0=-3):
    """Show (on) or hide objects from frame f."""
    for o in objs:
        for g, v in ((F0, not on), (f - .5, not on), (f, on)): o.hide_render = not v; o.keyframe_insert('hide_render', frame=g)
# ==================================================================================== free props that change hands
def on_hand(c, sd, off=HAND, tilt=(0, 0, 0)):
    """World matrix of a point in the hand; rotation = tilt (deg, world)."""
    from mathutils import Euler
    return Matrix.Translation(fk(c, sd, off)) @ Euler([rad(v) for v in tilt]).to_matrix().to_4x4()
def follow(o, c, sd, f0, f1, off=HAND, tilt=(0, 0, 0), step=.5, add=(0, 0, 0)):
    """Key a free prop on a hand over f0..f1 (every half frame), after c's keys are in. tilt = world degrees or a function of the frame."""
    sc = bpy.context.scene; f = f0
    while f <= f1 + 1e-6:
        sc.frame_set(int(f), subframe=f % 1); p = c.el[sd].matrix_world @ (off * c.U) + Vector(add); W.fkey(o, f, location=tuple(p), rotation_euler=tuple(rad(v) for v in (tilt(f) if callable(tilt) else tilt))); f += step
def tongue(c, z=.36):
    """Small pink tongue at the mouth: key .scale[1] 0..1 with lick(). Mouth height z in U (neck space)."""
    e = B.empty(c.name + 'tg', (0, -(c.hr + .0 * c.U), z * c.U), c.head, (rad(12), 0, 0)); q = B.rbox(c.name + 'tgm', (.26 * c.U, .40 * c.U, .09 * c.U), (0, -.14 * c.U, 0), M('TongueP', '#ff7a94', .4), e, .04 * c.U); e.scale = (1, .001, 1); return e
def lick(e, f, n=2, p=3.0):
    """n licks from f: tongue out and up, in again."""
    W.fkey(e, f - 1, scale=(.001, .001, .001))
    for i in range(n): t = f + i * p; W.fkey(e, t, scale=(1, .2, 1), rotation_euler=(rad(30), 0, 0)); W.fkey(e, t + p * .35, scale=(1, 1, 1), rotation_euler=(rad(18), 0, 0)); W.fkey(e, t + p * .7, scale=(1, .9, 1), rotation_euler=(rad(-22), 0, 0)); W.fkey(e, t + p * .95, scale=(1, .15, 1), rotation_euler=(rad(-10), 0, 0))
    W.fkey(e, f + n * p, scale=(.001, .001, .001))
def steps(c, f0, f1, a, ra, b, rb, pose, first='L', h=.07):
    """Two small steps from (a, rot ra) to (b, rot rb): one foot, then the other. pose(f) = dict for c.P('stand', ...). Keys every half frame."""
    side = lambda p, sd, rz: Vector(p) + Vector((math.cos(rad(rz)), math.sin(rad(rz)), 0)) * (.5 * c.U * (1 if sd == 'L' else -1)); a, b = Vector(a), Vector(b); fm = (f0 + f1) / 2; f = f0; o = 'R' if first == 'L' else 'L'; k = lambda x: max(0, min(1, x))
    while f <= f1 + 1e-6:
        u = sm(f0, f1, f); c.root.location = a.lerp(b, u); c.root.rotation_euler = (0, 0, rad(lerp(ra, rb, u))); c.P('stand', **pose(f)); ft = {}
        for sd, g0, g1 in ((first, f0, fm), (o, fm, f1)): ft[sd] = side(a, sd, ra).lerp(side(b, sd, rb), sm(g0, g1, f)) + Vector((0, 0, h * math.sin(math.pi * k((f - g0) / (g1 - g0)))))
        legs(c, ft, o if f <= fm else first); c.key(f); f += .5
# ==================================================================================== a real doorway in my coral house (shot 15)
def open_house():
    """Cuts the painted door out of my house (after W.town), builds frame, little hall and a door leaf. Returns the leaf (hinge empty): rotation z 0 = shut, -95 = open inwards."""
    import bmesh
    k = next(k for k in W._P if k.startswith('P_casa#ff8f7a#2f9aa8#1fa8a0') and k.endswith('False')); me = W._P[k]; o = next(o for o in bpy.data.objects if o.data == me); Wm, Wh = M('Wall#ff8f7a', '#ff8f7a'), M('TrimW', '#fffaf0', .55)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) < .69 and v.co.z < 2.74 and -.25 < v.co.y < .11 and v.co.z > .2], context='VERTS')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.y) > .99 and abs(f.calc_center_median().y) < .002 and f.calc_area() > 30], context='FACES_ONLY'); bm.to_mesh(me); bm.free()
    mt = [m for m in me.materials if m and m.name.startswith('Wall')][0]; e = B.empty('Hall', o.location, None, tuple(o.rotation_euler)); add = lambda n, sz, p, m: W.box(n, sz, p, m).__setattr__('parent', e)
    for sz, p in (((2.94, .10, 6.5), (-2.03, .05, 3.25)), ((2.94, .10, 6.5), (2.03, .05, 3.25)), ((1.12, .10, 3.85), (0, .05, 4.575)), ((1.12, .10, .30), (0, .05, .15))): add('wl', sz, p, mt)
    for sz, p in (((.12, .20, 2.45), (-.62, -.02, 1.53)), ((.12, .20, 2.45), (.62, -.02, 1.53)), ((1.36, .20, .12), (0, -.02, 2.71))): add('tr', sz, p, Wh)
    Hw, Hf = M('HallW', '#ffd9a0', .8), M('HallF', '#c8643c', .7)
    for sz, p, m in (((.08, 2.1, 2.5), (-1.0, 1.15, 1.5), Hw), ((.08, 2.1, 2.5), (1.0, 1.15, 1.5), Hw), ((2.08, .08, 2.5), (0, 2.2, 1.5), Hw), ((2.08, 2.1, .06), (0, 1.15, 2.76), Hw), ((2.08, 2.2, .06), (0, 1.12, .27), Hf), ((.9, 1.4, .012), (0, 1.1, .306), M('HallR', '#1f9aa8', .9)), ((.62, .05, .78), (0, 2.14, 1.75), Wh), ((.50, .06, .66), (0, 2.13, 1.75), M('HallP', '#3f8fe0', .6)), ((.50, .065, .20), (0, 2.13, 1.52), M('HallG', '#4fbf4a', .6))): add('h', sz, p, m)
    l = W.light('HallL', (0, 0, 0), 26, '#ffd8a0', .3); l.parent = e; l.location = (0, 1.0, 2.5)
    d = B.empty('Leaf', (.56, .03, 0), e); Sh = M('Shut#1fa8a0', '#1fa8a0', .6)
    for n, sz, p, m in (('d', (1.12, .07, 2.3), (-.56, 0, 1.45), Sh), ('g', (.70, .09, .72), (-.56, 0, 2.05), M('HGlass', '#6fc4ea', .1, .1)), ('gm', (.05, .10, .72), (-.56, 0, 2.05), Wh), ('gm', (.70, .10, .05), (-.56, 0, 2.05), Wh), ('p', (.74, .09, .70), (-.56, 0, .95), M('Shut2', '#168a86', .6))): W.box(n, sz, p, m).parent = d
    for y in (-.10, .10): T.sphere('kn', .055, (-1.0, y, 1.35), M('CrownG', '#ffb41c', .28, .8), seg=14, ring=10).parent = d
    return d
def dome(r=.47, h=.78):
    """Shiny serving dome with a knob; origin = middle of the knob."""
    import bmesh
    G = M('DomeM', '#ffc24a', .16, .85); bm = bmesh.new(); n = 48; rg = [[bm.verts.new((math.cos(a) * r * math.cos(t), math.sin(a) * r * math.cos(t), h * math.sin(t) - h - .05)) for a in [i * math.tau / n for i in range(n)]] for t in [j / 14 * math.pi / 2 * .995 for j in range(15)]]; [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for p, q in zip(rg, rg[1:]) for i in range(n)]
    e = B.empty('Dome'); o = T.mesh_obj('DomeO', bm, G, smooth=True); o.modifiers.new('s', 'SOLIDIFY').thickness = .012; o.parent = e; T.cyl('DomeR', r + .02, r + .02, .035, (0, 0, -h - .05), G, seg=48).parent = e; T.sphere('DomeK', .055, (0, 0, 0), M('DomeKn', '#ff5a7a', .3), seg=18, ring=12).parent = e
    e.children[1].hide_render = True; return e
