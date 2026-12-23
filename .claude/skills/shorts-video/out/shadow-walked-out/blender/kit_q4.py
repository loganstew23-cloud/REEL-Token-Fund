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

# ==================================================================================== COPIED FROM kit_q3.py (commit 0b2b2595): tower top + bridge
import bmesh, random
sm = W.sm
EDGE = -W.TY - 1.8                                         # front (-Y) edge of the beam's top; top z = W.TOP.z, beam x -9.5..9.5
SEAT_SHADE = Vector((.95, EDGE + .17, W.TOP.z))            # where the shadow sits at the end of shot 11
SEAT_ME = Vector((2.10, EDGE + .17, W.TOP.z))              # the free, warm place next to it (+X side)
SEAT_OLD = Vector((1.85, EDGE + .17, W.TOP.z))              # shadow in shot 10 and at the start of 11, before it moves over
GULL_TOP = Vector((3.55, -W.TY - .55, W.TOP.z))           # the sleeping gull

def own(objs, e):
    for o in objs: o.parent = e
    return objs
def gull(name='Gull', loc=(0, 0, 0), rz=0, s=1.0, asleep=True, F=60):
    """Round gull, beak to -Y at rz 0, feet on loc. Asleep: head tucked to the side, eyes shut, slow breathing. Returns (root, head empty)."""
    e = B.empty(name, loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; b = B.empty(name + '.b', (0, 0, .30), e)
    Wh = M('Q3GullW', '#fff6ea', .75, emit=.10); Gr = M('Q3GullG', '#8fa3d8', .7, emit=.08); Bk = M('Q3GullT', '#2a2f55', .6); Or = M('Q3GullO', '#ff9a1f', .4, emit=.15); K_ = M('Q3GullE', '#1b1420', .3, haze=False)
    own([T.sphere('gb', .25, (0, 0, 0), Wh, (.90, 1.30, .92), 24, 16), T.sphere('gt', .13, (0, .38, .05), Bk, (.9, 1.6, .30), 14, 9)] + [T.sphere('gw', .24, (x * .15, .07, .04), Gr, (.42, 1.25, .72), 18, 12) for x in (-1, 1)], b)
    own([T.cyl('gl', .018, .018, .14, (x * .08, .02, .06), Or, seg=7) for x in (-1, 1)] + [T.sphere('gf', .055, (x * .08, -.03, .012), Or, (1, 1.5, .3), 10, 6) for x in (-1, 1)], e)
    h = B.empty(name + '.h', (0, -.20, .20), b); own([T.sphere('gh', .175, (0, 0, .08), Wh, (1, 1, 1), 22, 14), T.sphere('gk', .055, (0, -.21, .05), Or, (.85, 1.9, .65), 14, 9)], h)
    for x in (-1, 1):
        if asleep: own([T.tube('gs', [(x * .155, -.10, .115), (x * .125, -.135, .092), (x * .085, -.158, .112)], .010, K_)], h)
        else: own([T.sphere('gy', .042, (x * .088, -.142, .12), K_, (.9, .6, 1.2), 12, 9), T.sphere('gg', .013, (x * .088 + .012, -.168, .142), M('FaceWhite', '#ffffff', .4, haze=False), seg=8, ring=6)], h)
    if asleep:
        h.rotation_euler = (rad(26), rad(10), rad(24)); h.location = (.02, -.16, .13)
        for k, f in enumerate(range(-5, F + 14, 9)): q = 1 + .045 * (k % 2); b.scale = (1 + .02 * (k % 2), 1, q); b.keyframe_insert('scale', frame=f)
    return e, h
def _red():
    """Aviation lamps: glow value 'Blink' can be keyed."""
    if 'Q3Red' in B._M: return B._M['Q3Red']
    return B.glow('Q3Red', '#ff3a30', 3.0)
def dress_top(F=60, lamps=True, sleeping=True):
    """Dress the near tower's top beam (x -9.5..9.5, y -151.8..-148.2, top z = W.TOP.z). The seats (x .3..2.8 on the -Y edge) stay clear. Two tiny real lamps if lamps. Returns the gull's root."""
    z = W.TOP.z; y0, y1 = EDGE, -W.TY + 1.8; P_ = []; L = []; Tm = M('BrTrim', '#ffcf80', .5); Dk = M('BrDark', '#8a2f3a', .6); R = W.two('BrRed', '#e8503c', '#f2683f', .35, .45); Rv = M('Q3Rivet', '#ff8a5c', .35, .2); St = M('Q3Steel', '#b8d0dc', .35, .5)
    for x in (-7.8, -4.4, 4.4, 7.8): L.append(((.9, 3.64, .05), (x, -W.TY, z + .02), Dk))           # splice plates over the top
    for x in (-7.8, -4.4, 4.4, 7.8): L.append(((.9, .05, 2.2), (x, y0 - .02, z - 1.2), Dk))
    L += [((19.0, .16, .10), (0, y1 - .08, z + .05), Tm), ((19.0, .06, .14), (0, y0 - .02, z - .26), Tm), ((19.0, .06, .14), (0, y0 - .02, z - 2.1), Tm)]
    W.put(W.boxes('Q3Plates', L), (0, 0, 0))
    rv = W._once('Q3_rivet', lambda: [T.sphere('r', .045, (0, 0, 0), Rv, (1, 1, .55), 8, 5)])
    for x in (-7.8, -4.4, 4.4, 7.8):
        for q in (-.34, .34):
            for k in range(6): W.put(rv, (x + q, y0 + .3 + k * .6, z + .05))
            for k in range(5): W.put(rv, (x + q, y0 - .05, z - .45 - k * .37), (rad(90), 0, 0))
    for k in range(48): W.put(rv, (-9.3 + k * .396, y0 - .03, z - .42), (rad(90), 0, 0)); W.put(rv, (-9.3 + k * .396, y1 - .30, z + .01))
    stump = W._once('Q3_stump', lambda: [T.cyl('a', .13, .13, .05, (0, 0, .03), Dk, seg=14), T.cyl('b', .045, .045, .92, (0, 0, .48), Tm, seg=10), T.sphere('c', .07, (0, 0, .97), Tm, seg=12, ring=8), T.cyl('d', .06, .06, .06, (0, 0, .62), Dk, seg=10)])
    xs = [-9.0 + k * 2.0 for k in range(10)]; [W.put(stump, (x, y1 - .32, z)) for x in xs]
    wire = M('Q3Chain', '#ffcf80', .4, .2)
    for a, b in zip(xs, xs[1:]):                                              # slack chain between the stumps, back edge only
        for zz in (.93, .60): T.tube('ch', [(a + (b - a) * t / 6, y1 - .32, z + zz - .20 * 4 * (t / 6) * (1 - t / 6)) for t in range(7)], .017, wire)
    lamp = W._once('Q3_redlamp', lambda: [T.cyl('a', .13, .10, .10, (0, 0, .05), Dk, seg=14), T.cyl('b', .05, .05, .16, (0, 0, .16), St, seg=10), T.sphere('c', .105, (0, 0, .33), _red(), (1, 1, 1.25), 16, 11), T.cyl('e', .115, .115, .03, (0, 0, .235), St, seg=14)] + [T.tube('g', [(.135 * math.cos(a), .135 * math.sin(a), .24), (.15 * math.cos(a), .15 * math.sin(a), .34), (0, 0, .49)], .009, St) for a in (0, 1.57, 3.14, 4.71)])
    for x, y in ((-9.1, y0 + .35), (-1.3, y0 + .32), (3.75, y0 + .32), (8.95, y0 + .35), (-5.0, y1 - .62), (6.9, y1 - .62)): W.put(lamp, (x, y, z))
    W.put(W._once('Q3_saddle', lambda: [B.rbox('s', (1.9, 3.0, .35), (0, 0, .175), R, None, .08), B.rbox('s2', (1.3, 2.4, .25), (0, 0, .45), Tm, None, .08)]), (8.6, y1 - .2 - 1.4, z), (0, 0, 0), (.55, .55, .55))
    if lamps: W.light('Q3Red0', (3.75, y0 - .05, z + .55), 7, '#ff4a3a', .12); W.light('Q3Red1', (6.9, y1 - .8, z + .6), 7, '#ff4a3a', .12)
    return gull('GullTop', GULL_TOP, -28, .85, True, F)[0] if sleeping else None

# ==================================================================================== THE BRIDGE WITH A NEAR FOOT
FOOT_Y = -312.5                                           # here the cable's upper side meets the deck
SL = math.atan(.80); DIR = Vector((0, math.cos(SL), math.sin(SL)))     # up the side-span cable
POST = Vector((7.35, -314.6, W.DECK))                     # the lamp post I hug in 9 and 10
def ctop(d, dx=0.0, side=1):
    """Point ON TOP of the +X side-span cable, d metres (along Y) up from its foot."""
    return Vector((side * W.CX + dx, FOOT_Y + d, W.DECK + .80 * d - .04))
def post_mesh():
    S_ = M('Q3Post', '#2aa3a0', .35, .3); Tm = M('BrTrim', '#ffcf80', .5); G = B.glow('Q3PostGlow', '#ffe0a0', 2.2)
    return W._once('Q3_post', lambda: [T.cyl('a', .20, .15, .16, (0, 0, .08), Tm, seg=16), T.cyl('b', .062, .055, 3.2, (0, 0, 1.75), S_, seg=14), T.cyl('c', .10, .10, .06, (0, 0, .22), Tm, seg=14), T.tube('d', [(0, 0, 3.3), (0, .1, 3.62), (0, .4, 3.70), (0, .62, 3.50)], .038, S_), T.sphere('g', .20, (0, .62, 3.26), G, seg=18, ring=12), T.cyl('h', .27, .07, .15, (0, .62, 3.44), S_, seg=18)])
def bridge(F=60, bulbs=True, cars=True, shore=True):
    W.bridge(F, bulbs, town=False, cars=cars); R = W.two('BrRed', '#e8503c', '#f2683f', .35, .45); Dk = M('BrDark', '#8a2f3a', .6); Tm = M('BrTrim', '#ffcf80', .5); D = W.DECK
    P_ = [T.box('deck', (18, 600, 2.2), (0, -610, D - 1.1), Dk), T.box('road', (13, 600, .1), (0, -610, D + .06), W.wet_road(1.0))] + [T.box('edge', (.5, 600, 1.2), (s_ * 8.8, -610, D + .5), R) for s_ in (-1, 1)]
    for y in (-326, -400, -480, -560):
        for s_ in (-1, 1): P_.append(T.box('pier', (3, 5, D + 4), (s_ * 7, y, (D - 6) / 2 - 1), R))
        P_.append(T.box('pc', (19, 5.4, 3), (0, y, D - 3.6), Tm))
    W.put(W.join(P_, 'Q3Deck'), (0, 0, 0))
    for s_ in (-1, 1): T.tube('mcf', [W.cable(y, s_) for y in (-299.5, -306, -312.6)], .62, W.two('BrCable', '#e85a3c', '#ff7a4a', 1.4, .45)); W.put(W._once('Q3_anchor', lambda: [B.rbox('a', (1.62, 2.6, .55), (0, 0, .2), Tm, None, .10), B.rbox('b', (1.50, .34, 1.62), (0, .95, .62), Dk, None, .10), B.rbox('b2', (1.56, .10, 1.68), (0, .72, .62), Tm, None, .04)]), (s_ * W.CX, FOOT_Y + .45, D - .28))
    pm = post_mesh()
    for k in range(9): [W.put(pm, (s_ * POST.x, POST.y - 24 * k, D), (0, 0, rad(90 if s_ > 0 else -90)), 1.0) for s_ in (-1, 1)]
    bl = bpy.data.meshes.get('P_bulb')
    if bl: [W.put(bl, (s_ * 8.8, -310 - k * 8, D + .6), (0, 0, 0), 1.0) for k in range(28) for s_ in (-1, 1)]
    if cars:
        r = random.Random(9)
        for k in range(12): y = -330 - k * 24 + r.uniform(-6, 6); s_ = r.choice((-1, 1)); c = W.car(s_ * 3.2, y, 0 if s_ < 0 else 180, k + 3, D + .1); [(setattr(c, 'location', (s_ * 3.2, y + s_ * .55 * f, D + .1)), c.keyframe_insert('location', frame=f)) for f in (-1, F + 4)]; W.H.setdefault('linear', []).append(c)
    if shore:
        bk = lambda x, y: 3 + 70 * sm(330, 900, abs(y)) + 14 * sm(0, 300, abs(x)) * sm(300, 420, abs(y)) + 6 * W.n2(x, y, 80, 2)
        nr = lambda x, y: -3 + 9 * sm(400, 425, abs(y) + 9 * W.n2(x, 0, 40, 5)) + bk(x, abs(y) - 110) - 3
        W.hill((-520, 520), (270, 900), 560, 8, 0, bk, lambda x, y: abs(x) > 22, s=1.7); W.hill((-520, 520), (-1000, -385), 640, 6, 0, nr, lambda x, y: abs(x) > 22 and y < -432, s=1.7)
        W.water(F)


# ==================================================================================== COPIED FROM kit_q2.py (commit 8ebcc6a8): dance + crowd
from mathutils import Euler
# ==================================================================================== DANCE
def _low(c):
    """Lowest point of soles and knees under the root (root-local z), pure maths: works for a rig that lies flat."""
    U = c.U; P = Matrix.Translation(c.pelvis.location) @ c.pelvis.rotation_euler.to_matrix().to_4x4(); z = 9e9; out = {}
    for sd, sx in (('L', 1), ('R', -1)):
        h = P @ Matrix.Translation((sx * .5 * U, 0, 0)) @ c.hip[sd].rotation_euler.to_matrix().to_4x4(); k = h @ Matrix.Translation((0, 0, -U)) @ c.kn[sd].rotation_euler.to_matrix().to_4x4()
        pts = [k @ Vector((x * U, y * U, -U)) for x in (-.46, .46) for y in (-.56, .44)] + [k @ Vector((x * U, y * U, 0)) for x in (-.4, .4) for y in (-.5,)]
        out[sd] = k @ Vector((0, 0, -U)); z = min([z] + [p.z for p in pts])
    return z, out
def move(c, f, x=0, y=0, rz=0, ll=(0, 5), rl=(0, 5), lk=0, rk=0, body=(0, 0, 0), la=(0, 8), ra=(0, 8), le=0, re=0, lo=0, ro=0, head=(0, 0, 0), up=0, pin=None, loc0=(0, 0, 0)):
    """One dance key. Leg angles are given against the FLOOR (the body lean is taken out). le/re = elbow bend forward, lo/ro = elbow bend in the frontal plane (+ = on outward / upward). up = height over the floor. pin = ('L'|'R', x, y): that foot stands on this local spot."""
    l = (ll[0] + body[0], ll[1] + body[2]); r = (rl[0] + body[0], rl[1] - body[2]); c.pose(la=la, ra=ra, le=le, re=re, ll=l, rl=r, lk=lk, rk=rk, head=head, body=body)
    c.el['L'].rotation_euler.y = rad(-lo); c.el['R'].rotation_euler.y = rad(ro); z, ft = _low(c); c.pelvis.location.z += up - z; c.root.rotation_euler = (0, 0, rad(rz))
    if pin: q = Matrix.Rotation(rad(rz), 3, 'Z') @ ft[pin[0]]; x, y = pin[1] - q.x, pin[2] - q.y
    c.root.location = Vector(loc0) + Vector((x, y, 0)); c.key(f); return c
HAT_L = dict(la=(14, 132), lo=88); HAT_R = dict(ra=(14, 132), ro=88)                    # hand at the hat brim
HIP_L = dict(la=(0, 52), lo=-104); HIP_R = dict(ra=(0, 52), ro=-104)                    # hand on the hip
STEPS = [   # (frames before the hero pose, key)
    (-42, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(10, 0, 6), body=(0, 0, -4))),
    (-39, dict(x=.05, ll=(14, 14), lk=26, rl=(0, 12), **HIP_L, **HAT_R, head=(14, 0, 8), body=(0, 0, -8))),
    (-36, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(8, 0, 4), body=(0, 0, 5))),
    (-33, dict(x=-.15, ll=(6, 26), lk=20, rl=(6, 6), rk=10, la=(0, 60), lo=-60, ra=(0, 60), ro=60, body=(0, 0, 8), head=(0, 0, -8), up=.03)),
    (-30, dict(x=-.55, ll=(0, 40), rl=(30, 24), rk=52, la=(0, 100), ra=(0, 60), ro=-112, body=(0, 0, 10), head=(4, 30, 0))),                         # side lunge, arm shoots out
    (-27, dict(x=-.20, ll=(6, 10), rl=(6, 26), rk=20, lk=10, la=(0, 60), lo=60, ra=(0, 60), ro=-60, body=(0, 0, -6), head=(0, 0, 6), up=.03)),
    (-24, dict(x=.45, rl=(0, 42), ll=(30, 24), lk=52, ra=(0, 100), la=(0, 60), lo=-112, body=(0, 0, -12), head=(4, -30, 0))),                          # other side
    (-21, dict(x=.35, ll=(10, 6), rl=(10, 8), lk=24, rk=24, la=(20, 30), ra=(20, 30), lo=-60, ro=-60, body=(8, 0, 0), head=(16, 0, 0))),
    (-18, dict(x=-.75, ll=(0, 52), rl=(38, 20), rk=74, la=(0, 122), **HAT_R, body=(0, 0, 16), head=(6, 24, 6))),                                       # HIT: long low slide, hat held, arm up
    (-16.5, dict(x=-.60, rz=40, ll=(0, 20), rl=(12, 6), rk=30, la=(20, 60), lo=-70, **HAT_R, body=(0, 0, 4), head=(8, 0, 0))),
    (-15, dict(x=-.45, rz=190, ll=(24, 4), lk=72, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0), up=.02)),                                     # spin on one foot, hat held
    (-13.5, dict(x=-.40, rz=370, ll=(30, 4), lk=80, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0))),
    (-12, dict(x=-.35, rz=430, ll=(120, 0), lk=0, rl=(-10, 4), rk=6, la=(-50, 14), ra=(100, 0), body=(-26, 0, 0), head=(14, 0, 0))),                     # HIT: high kick
    (-10.6, dict(x=-.30, rz=446, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-9.2, dict(x=-.68, rz=450, rl=(36, 3), rk=0, ll=(8, 3), lk=60, ra=(-52, 8), re=20, la=(52, 8), le=50, body=(18, 0, 0), head=(6, 0, 0))),          # moonwalk: faces +x, glides to -x
    (-7.8, dict(x=-1.02, rz=450, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-6.8, dict(x=-.80, rz=400, ll=(30, 10), rl=(10, 10), lk=70, rk=70, la=(20, 40), ra=(20, 40), body=(6, 0, 0), head=(0, 0, 0))),
    (-6, dict(x=-.40, y=-.25, rz=378, ll=(8, 24), rl=(8, 24), lk=98, rk=98, la=(0, 104), ra=(0, 104), body=(-14, 0, 0), head=(-16, 0, 0))),             # HIT: knee slide, arms wide
    (-4, dict(x=.05, y=-.55, rz=365, ll=(16, 26), rl=(16, 26), lk=106, rk=106, la=(0, 128), ra=(0, 128), body=(-24, 0, 0), head=(-22, 0, 0))),
    (-3, dict(x=.08, y=-.55, rz=410, ll=(20, 6), rl=(20, 6), lk=46, rk=46, la=(50, -14), ra=(50, -14), le=80, re=80, body=(4, 0, 0), head=(6, 0, 0))),
    (-2, dict(x=.06, y=-.55, rz=540, ll=(4, 2), rl=(20, 2), rk=60, la=(56, -20), ra=(56, -20), le=92, re=92, head=(0, 0, 0), up=.05)),                  # full spin, arms in
    (-1, dict(x=.04, y=-.55, rz=664, ll=(4, 4), rl=(20, 6), rk=50, la=(50, -4), ra=(50, 20), le=80, re=60, head=(0, 0, 0), up=.03)),
    (0, dict(x=0, y=-.55, rz=720, rl=(0, 42), ll=(34, 18), lk=62, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(10, 28, 10))),                        # HERO: legs wide, one arm up to the sky, hand on the hip
    (2, dict(x=0, y=-.55, rz=720, rl=(0, 38), ll=(32, 17), lk=56, la=(0, 160), **HIP_R, body=(0, 0, 12), head=(12, 24, 7))),
    (6, dict(x=0, y=-.55, rz=720, rl=(0, 41), ll=(34, 18), lk=61, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(10, 28, 10))),
    (12, dict(x=0, y=-.55, rz=720, rl=(0, 39), ll=(32, 17), lk=57, la=(0, 163), **HIP_R, body=(0, 0, 13), head=(11, 26, 8)))]
def dance(c, f0, hero_f, loc=(0, 0, 0)):
    """Key the dance on figure c (a W.shade) from f0 on; the hero pose lands on hero_f and is held 12 frames. Hits fall on hero_f - 30, -24, -18, -12, -6, 0 (the 6-frame beat).
    f0 earlier than hero_f - 42: it stands cool and taps on the beat until then. loc = offset of the local root. Travel: x -1.0 .. +.5, y -.55 .. 0 (metres at 1.64 m height)."""
    t0 = f0 - hero_f; cool = dict(STEPS[0][1])
    if t0 < -42:
        t = -42 - 6 * math.ceil((-42 - t0) / 6)
        while t < -42:
            for d, k in ((0, 0), (3, 1)): move(c, hero_f + t + d, loc0=loc, **STEPS[k][1])
            t += 6
    elif t0 > -42: move(c, f0, loc0=loc, **cool)
    for t, k in STEPS:
        if t >= t0 + (2 if t0 > -42 else 0): move(c, hero_f + t, loc0=loc, **k)
    return c

# ==================================================================================== CROWD / HALL
def bounce(es, F, beat=6, amp=.10, seed=3, hit=None, hits_on=15):
    """Bounce crowd empties: on the ground on the beat (frames hits_on + n * beat), up between, a small lean from side to side. hit = frame of a big jump."""
    r = random.Random(seed); p0 = (hits_on % beat) - beat
    for i, e in enumerate(es):
        z, rz = e.location.z, e.rotation_euler.z; a = amp * r.uniform(.6, 1.2); k = i % 2; f = p0
        while f <= F + beat:
            big = hit is not None and hit - .1 <= f; s_ = 1 if k % 2 else -1
            for d, h, t in ((0, 0, .06 * s_), (beat / 2, a * (2.2 if big else 1), 0)): e.location.z = z + h; e.rotation_euler = (0, t, rz + .10 * s_ * (d == 0)); e.keyframe_insert('location', frame=f + d); e.keyframe_insert('rotation_euler', frame=f + d)
            f += beat; k += 1
def swap(old, new, f):
    """Crowd set old turns into new (same people, other pose) at frame f."""
    for a, b in zip(old, new):
        for e, s0, s1 in ((a, 1, .0001), (b, .0001, 1)):
            for ff, v in ((f - .25, s0), (f, s1)): e.scale = (v,) * 3; e.keyframe_insert('scale', frame=ff)
def tile_rings(x, y, f0, z=.006, gap=4.5, n=2, col="#ffe9a0"):
    """Dance floor tiles flash outward from (x, y) in rings, starting at f0."""
    g = W.mk('TileRing'); q = g.xyz(g.g.outputs['Position']); T_ = 1.2; cx = lambda a, o: g.math('SUBTRACT', g.math('MULTIPLY', g.math('ADD', g.math('FLOOR', g.math('DIVIDE', a, T_)), .5), T_), o); dx, dy = cx(q['X'], x), cx(q['Y'], y)
    d = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy))); R = g.val('R', -2.0); tot = None
    for k in range(n): e = g.math('ABSOLUTE', g.math('SUBTRACT', d, g.math('SUBTRACT', R, k * 2.6))); on = g.math('MULTIPLY', g.rng(e, .95, .45), 1 - .22 * k); tot = on if tot is None else g.math('MAXIMUM', tot, on)
    ed = g.rng(g.math('MAXIMUM', *[g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('DIVIDE', q[a], T_)), .5)) for a in 'XY']), .475, .45)
    em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(col), 1); em.inputs[1].default_value = 1.15 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MULTIPLY', tot, ed), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    for f, v in ((f0 - 1, -1.0), (f0, .3), (f0 + 3, 2.8), (f0 + 6, 5.2), (f0 + 10, 7.8), (f0 + 14, 9.6)): W.V.key_val(g.m, 'R', f, v)
    o = T.box('rings', (12, 12, .002), (0, 0, z), g.m); o.visible_shadow = False; return o
def speaker(x, y, n=2, rz=0, F=60, s=1.0, hits_on=15, beat=6):
    """Tower of n big speaker boxes, cones punch on the beat, front to -Y at rz 0. Returns its empty (top at 1.24 n s)."""
    e = B.empty('SpkE', (x, y, 0), None, (0, 0, rad(rz))); e.scale = (s,) * 3; Bx = W.M('SpkBox2', '#3a2270', .45); Go = B._M.get('HallGold') or W.M('HallGold', '#ffc24a', .3, .5); C = W.M('SpkCone2', '#ff5aa8', .4)
    for k in range(n):
        B.rbox('spb', (1.35, .95, 1.2), (0, 0, .62 + 1.24 * k), Bx, e, .07)
        for q, r, dz in ((0, .40, -.14), (1, .17, .40)):
            o = T.cyl('spr', r * 1.14, r * 1.14, .05, (0, -.49, .62 + 1.24 * k + dz), Go, seg=32, rot=(rad(90), 0, 0)); o.parent = e; o = T.cyl('spc', r * .35, r, .12, (0, -.50, .62 + 1.24 * k + dz), C, seg=32, rot=(rad(90), 0, 0)); o.parent = e
            for f in range(hits_on % beat - beat, F + beat, beat):
                for d, v in ((-1, 1), (0, 1.12), (3, 1)): o.scale = (v, v, 1 + (v - 1) * 4); o.keyframe_insert('scale', frame=f + d)
    return e
def confetti(x, y, f0, F, n=110, rx=2.6, ry=3.0, top=6.8, seed=5):
    """Paper bits that come down from above the frame, first ones pass head height about 8 frames after f0."""
    r = random.Random(seed)
    for i in range(n):
        o = W.put(W._once(f'P_conf{i % 6}', lambda: [T.box('cf', (.07, .045, .004), (0, 0, 0), B.glow(f'Conf{i % 6}', W.NEON[i % 6], .8))]), (0, 0, -9)); o.visible_shadow = False; px, py = x + r.uniform(-rx, rx), y + r.uniform(-ry, ry); z = top + r.uniform(0, 5); v = r.uniform(.42, .62); a = [r.uniform(-3, 3) for _ in range(3)]
        if (px - x) ** 2 + (py - y) ** 2 < .8: px += 1.4
        for f in range(int(f0), F + 5, 4): t = f - f0; o.location = (px + .12 * math.sin(t * .7 + i), py, max(.012, z - v * t)); o.rotation_euler = [q + t * .35 * (1 if q > 0 else -1) for q in a]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


# ==================================================================================== FLAT SHADOWS
def joints(c, f0=None, f1=None):
    """Fills the gaps at neck and shoulders so a flat black figure reads as ONE silhouette. f0..f1 = they grow in (default: always there)."""
    U = c.U; k = W._ink(); q = [T.sphere(c.name + 'jt', .56 * U, (s * 1.12 * U, 0, 1.52 * U), k, (1.0, .8, .86), 18, 12) for s in (-1, 1)] + [T.cyl(c.name + 'jn', .42 * U, .42 * U, .6 * U, (0, 0, 2.05 * U), k, seg=20)]
    for o in q:
        o.parent = c.pelvis; o.visible_shadow = False; b = tuple(o.scale)
        if f0 is not None: [ks(o, f, tuple(v * m for v in b)) for f, m in ((1, .001), (f0, .001), (f1, 1))]

def dry_road(col='#8f7199'):
    """Bridge road: plain rough mauve instead of wet stone (the low sun made it glitter and flicker). Cars stay. Call after bridge()."""
    wet = W.wet_road(1.0); dry = M('RoadDry', col, .95); dry.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .05; n = 0
    for me_ in bpy.data.meshes:
        for i, m in enumerate(me_.materials):
            if m == wet: me_.materials[i] = dry; n += 1
    return n
