"""Helpers of quarter 4 (shots 13, 14, 15).   import kit_q4 as Q
ik(c, side, target, pole)  two-bone arm: hand centre on a target ('w' world or 'b' body space in U), elbow toward pole (body space). Works on mirrored rigs too.
kp(c, f, loc, rz, pose, R=, L=, ...)  key a pose with solved hands | follow(o, f0, f1, fn) key a prop from the hands | hat(), suitcase(), pyjama(), duck(), brush(), foam()"""
import bpy, math
from mathutils import Vector, Matrix
import world as W, toolkit as T, blocky as B, blocky_act as A
M = W.M; rad = math.radians; sc = bpy.context.scene

def ik(c, side, tgt, pole=(0, 0, -1), space='w', twist=None):
    U = c.U; sh, el = c.sh[side], c.el[side]; bpy.context.view_layer.update()
    S = Vector(((1.5 if side == 'L' else -1.5) * U, 0, 1.75 * U)); t = c.pelvis.matrix_world.inverted() @ Vector(tgt) if space == 'w' else Vector(tgt) * U
    d = t - S; l1, l2 = .75 * U, .88 * U; D = min(max(d.length, abs(l1 - l2) + .02 * U), (l1 + l2) * .999); u0 = d.normalized(); t = S + u0 * D
    ca = max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))); p = Vector(pole); n = p - u0 * p.dot(u0); n = n.normalized() if n.length > 1e-4 else u0.orthogonal().normalized()
    E = S + (u0 * ca + n * math.sqrt(1 - ca * ca)) * l1; u = (E - S).normalized(); f = (t - E).normalized(); y = -(f - u * f.dot(u)); y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0)); z = -u; x = y.cross(z)
    sh.rotation_euler = Matrix((x, y, z)).transposed().to_euler('XYZ', sh.rotation_euler); el.rotation_euler = (-math.acos(max(-1, min(1, u.dot(f)))), 0, 0); return (d.length - D) / U

def kp(c, f, loc=None, rz=None, pose='stand', R=None, L=None, pr=(-.8, .2, -1), pl=(.8, .2, -1), space='b', ground=None, expr=None, **over):
    """One key: pose, soles on the ground (if given), hands solved (body space U, or space='w')."""
    if loc is not None: c.root.location = loc
    if rz is not None: c.root.rotation_euler = (0, 0, rad(rz))
    old = {s: c.sh[s].rotation_euler.copy() for s in 'LR'}; c.P(pose, **over)
    if ground is not None: c.pelvis.location.z += ground - A.sole_z(c)
    for s, t, p in (('R', R, pr), ('L', L, pl)):
        if t is not None: c.sh[s].rotation_euler = old[s]; ik(c, s, t, p, space)
    c.key(f)
    if expr: c.face(f, expr)
    return c

def hand(c, side, z=-.9): return c.el[side].matrix_world @ Vector((0, 0, z * c.U))
def follow(o, f0, f1, fn, step=.5):
    """Key o at every step frame: fn(f) -> (loc, rot euler degrees | None), read after the people are keyed."""
    f = f0
    while f <= f1 + 1e-6:
        bpy.context.scene.frame_set(int(f), subframe=f % 1); r = fn(f); o.location = r[0]; o.keyframe_insert('location', frame=f)
        if r[1] is not None: o.rotation_euler = [rad(a) for a in r[1]]; o.keyframe_insert('rotation_euler', frame=f)
        f += step
def ks(o, f, s): o.scale = (s,) * 3 if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)
def kl(o, f, loc=None, rot=None): A.key_obj(o, f, loc, rot)

def hat(name, r=.24, body='#101014', band='#ff4f3c', emit=0.0, parent=None):
    """Fedora like the shadow's; origin = where it sits on the head."""
    e = B.empty(name, (0, 0, 0), parent); m = W._ink() if body == 'ink' else M(name + 'M', body, .75); q = T.cyl(name + 'b', r * 1.75, r * 1.70, r * .15, (0, 0, 0), m, seg=40); q.parent = e
    q = T.cyl(name + 'c', r * 1.08, r * .86, r * 1.1, (0, 0, r * .6), m, seg=36); q.parent = e; q = T.cyl(name + 'd', r * 1.11, r * 1.06, r * .30, (0, 0, r * .24), M(name + 'B', band, .5, emit=emit), seg=36); q.parent = e; return e

def brush(c, tip=(-.06, -.80, 2.42), side='R', ink=False, col='#ff4f9a', back=.75):
    """Toothbrush from the fist to the mouth, fixed to the fist. Call when c stands in the brushing pose."""
    bpy.context.view_layer.update(); U = c.U; el = c.el[side]; inv = (c.pelvis.matrix_world.inverted() @ el.matrix_world).inverted(); a = Vector((0, 0, -.90 * U)); b = inv @ (Vector(tip) * U); d = (b - a).normalized(); a2 = a - d * back * U; K = W._ink() if ink else None; e = B.empty(c.name + 'Brush', (0, 0, 0), el)
    T.tube('brh', [a2, b], .075 * U, K or M('BrushCol' + col, col, .3), e); w = inv.to_3x3() @ Vector((0, 1, .15)); w = (w - d * w.dot(d)).normalized()
    q = T.box('brb', (.16 * U, .16 * U, .42 * U), b - d * .20 * U + w * .10 * U, K or M('Bristle', '#dff8ff', .6)); q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); q.parent = e; return e

def foam(c, seed=1):
    """Toothpaste foam round the mouth (child of the head)."""
    U = c.U; e = B.empty(c.name + 'Foam', (0, 0, 0), c.head); Fm = M('Foam', '#ffffff', .5, emit=.25)
    for x, z, r in ((-.20, .30, .085), (-.10, .245, .10), (.02, .225, .115), (.13, .25, .10), (.22, .31, .08), (-.27, .37, .06), (.05, .15, .07), (.28, .38, .055)): T.sphere('fm', r * U, (x * U, (-math.sqrt(.66 ** 2 - x * x) - .015) * U, z * U), Fm, seg=14, ring=9).parent = e
    return e

def suitcase(w=.40, d=.50, h=.13):
    """Open small case: base empty (bottom centre), handle on -X, lid hinged on the +X edge (rotate lid.rotation_euler.y: 0 shut .. +105 deg open)."""
    e = B.empty('Case', (0, 0, 0)); C_ = M('CaseV', '#6a3fd0', .45); D = M('CaseTrim', '#ffb52e', .4); I_ = W.two('CaseIn', '#ffd98a', '#ffc860', 20, .9); t = .018
    def bx(n, s, l, m, p, b=.008): return B.rbox(n, s, l, m, p, b)
    bx('cb', (w, d, t), (0, 0, t / 2), C_, e); [bx('cw', (t, d, h), (s * (w - t) / 2, 0, h / 2), C_, e) for s in (-1, 1)]; [bx('cw', (w, t, h), (0, s * (d - t) / 2, h / 2), C_, e) for s in (-1, 1)]; bx('ci', (w - 2 * t, d - 2 * t, .01), (0, 0, t + .006), I_, e, .003)
    [bx('cc', (.06, .06, h + .006), (a * (w / 2 - .024), b * (d / 2 - .024), h / 2), D, e, .015) for a in (-1, 1) for b in (-1, 1)]; T.tube('chd', [(-w / 2, -.08, h * .7), (-w / 2 - .06, -.07, h * .7), (-w / 2 - .06, .07, h * .7), (-w / 2, .08, h * .7)], .014, D, e); [bx('lock', (.02, .05, .05), (-w / 2 - .008, s * .15, h * .85), D, e) for s in (-1, 1)]
    l = B.empty('Lid', (w / 2, 0, h), e); bx('lt', (w, d, t), (-w / 2, 0, .055), C_, l); [bx('lw', (t, d, .055), (-w / 2 + s * (w - t) / 2, 0, .028), C_, l) for s in (-1, 1)]; [bx('lw', (w, t, .055), (-w / 2, s * (d - t) / 2, .028), C_, l) for s in (-1, 1)]; bx('li', (w - 2 * t, d - 2 * t, .008), (-w / 2, 0, .042), I_, l, .003); [bx('lst', (w + .004, .045, t + .006), (-w / 2, s * .14, .056), D, l) for s in (-1, 1)]
    return e, l

def shirt():
    """Striped pyjama top held up by its shoulders: origin = middle of the shoulder line, front to -Y. Second value = lower half (hinge at its top edge): rotation x 0 = hangs, 172 = folded up behind."""
    e = B.empty('Shirt', (0, 0, 0)); Wh, Bl, D = M('ShW', '#f6fbff', .9), M('ShB', '#5fb4f0', .9), M('ShD', '#3f7fc0', .9); bx = lambda n, s, l, m, p, b=.012, r=(0, 0, 0): B.rbox(n, s, l, m, p, b, r)
    bx('s1', (.44, .05, .22), (0, 0, -.11), Wh, e, .02); bx('s2', (.448, .056, .045), (0, 0, -.13), Bl, e); bx('col', (.18, .06, .03), (0, 0, .005), D, e)
    for s in (-1, 1): bx('sl', (.15, .048, .13), (s * .27, 0, -.075), Wh, e, .02, (0, rad(-s * 24), 0)); bx('slb', (.03, .054, .135), (s * .335, 0, -.105), Bl, e, .01, (0, rad(-s * 24), 0))
    l = B.empty('ShLow', (0, 0, -.215), e); bx('s3', (.44, .05, .22), (0, 0, -.11), Wh, l, .02); [bx('s4', (.448, .056, .045), (0, 0, z), Bl, l) for z in (-.045, -.15)]; return e, l

def duck(s=1.0):
    e = B.empty('DuckP', (0, 0, 0)); Y, O, K = M('Duck', '#ffd23f', .4), M('DuckBeak', '#ff7a2e', .4), M('DuckEye', '#1a1420', .3)
    for n, r, l, m, sc_ in (('b', .085, (0, 0, .07), Y, (1.25, 1, .85)), ('h', .060, (-.055, 0, .165), Y, (1, 1, 1)), ('bk', .030, (-.12, 0, .158), O, (1.2, 1, .5)), ('e1', .010, (-.10, -.034, .182), K, (1, 1, 1)), ('e2', .010, (-.10, .034, .182), K, (1, 1, 1)), ('t', .032, (.105, 0, .105), Y, (1.2, .8, .9))): T.sphere('dk' + n, r * s, tuple(q * s for q in l), m, sc_, 18, 12).parent = e
    return e
