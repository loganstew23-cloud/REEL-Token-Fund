"""Kit q3 (shots 09-12, giant bridge; dress_top + seats also used by q4 in shot 13).   import kit_q3 as Q
TOP    Q.dress_top(F) small red lamps, rail stumps, rivets, plates, sleeping gull on the near tower's top beam -> gull root | Q.SEAT_SHADE, Q.SEAT_ME = sit_at() seats on its -Y edge, rot_z 0, legs dangling
BRIDGE Q.bridge(F) = W.bridge with open water under the near side span, the near shore moved back, a cable foot (anchor block) and MY lamp post at Q.POST
RIG    Q.climb(c, f0, f1, d0, d1) walk up the side-span cable (d = metres along Y from the foot) | Q.hug(c, f, post, rz) arms + legs round a post | Q.one_eye(c) adds the face 'peek' (one eye shut, one wide open)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_act as A, blocky_look as LK
rad = math.radians; M = B.mat; sm = W.sm
EDGE = -W.TY - 1.8                                         # front (-Y) edge of the beam's top; top z = W.TOP.z, beam x -9.5..9.5
SEAT_SHADE = Vector((.95, EDGE + .17, W.TOP.z))            # where the shadow sits at the end of shot 11
SEAT_ME = Vector((2.10, EDGE + .17, W.TOP.z))              # the free, warm place next to it (+X side)
SEAT_OLD = Vector((1.85, EDGE + .17, W.TOP.z))              # shadow in shot 10 and at the start of 11, before it moves over
GULL_TOP = Vector((3.25, -W.TY - .55, W.TOP.z))           # the sleeping gull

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
    L += [((.14, .10, 1.72), (-9.1 + k * 1.3, y0 - .04, z - 1.18), R) for k in range(15)]             # ribs on the front face, warm bulbs under the lower trim
    W.put(W.boxes('Q3Plates', L), (0, 0, 0)); bb = W._once('Q3_beambulb', lambda: [T.sphere('b', .07, (0, -.06, -.09), B.glow('BrBulb', '#ffd070', 2.4), seg=12, ring=8), T.cyl('c', .045, .045, .08, (0, -.06, 0), Dk, seg=8)])
    for k in range(15): W.put(bb, (-9.1 + k * 1.3 + .65, y0 - .05, z - 2.2))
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
POST = Vector((7.62, -314.25, W.DECK))                     # the lamp post I hug in 9 and 10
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
    for s_ in (-1, 1): T.tube('mcf', [W.cable(y, s_) for y in (-299.5, -306, -310, -314.5)], .62, W.two('BrCable', '#e85a3c', '#ff7a4a', 1.4, .45)); W.put(W._once('Q3_anchor', lambda: [B.rbox('a', (1.62, 2.6, .55), (0, 0, .2), Tm, None, .10), B.rbox('b', (1.50, .34, 1.62), (0, .95, .62), Dk, None, .10), B.rbox('b2', (1.56, .10, 1.68), (0, .72, .62), Tm, None, .04)]), (s_ * W.CX, FOOT_Y + .45, D - .28))
    pm = post_mesh()
    for k in range(9): [W.put(pm, (s_ * POST.x, POST.y - 24 * k, D), (0, 0, rad(90 if s_ > 0 else -90)), 1.0) for s_ in (-1, 1)]
    bl = bpy.data.meshes.get('P_bulb')
    if bl: [W.put(bl, (s_ * 8.8, -307.6 - (k > 0) * 2.4 - k * 8, D + .6), (0, 0, 0), 1.0) for k in range(28) for s_ in (-1, 1)]
    if cars:
        r = random.Random(9)
        for k in range(12): y = -330 - k * 24 + r.uniform(-6, 6); s_ = r.choice((-1, 1)); c = W.car(s_ * 3.2, y, 0 if s_ < 0 else 180, k + 3, D + .1); [(setattr(c, 'location', (s_ * 3.2, y + s_ * .55 * f, D + .1)), c.keyframe_insert('location', frame=f)) for f in (-1, F + 4)]; W.H.setdefault('linear', []).append(c)
    if shore:
        bk = lambda x, y: 3 + 70 * sm(330, 900, abs(y)) + 14 * sm(0, 300, abs(x)) * sm(300, 420, abs(y)) + 6 * W.n2(x, y, 80, 2)
        nr = lambda x, y: -3 + 9 * sm(400, 425, abs(y) + 9 * W.n2(x, 0, 40, 5)) + bk(x, abs(y) - 110) - 3
        W.hill((-520, 520), (270, 900), 560, 8, 0, bk, lambda x, y: abs(x) > 22, s=1.7); W.hill((-520, 520), (-1000, -385), 640, 6, 0, nr, lambda x, y: abs(x) > 22 and y < -432, s=1.7)
        W.water(F)

# ==================================================================================== ACTING
def climb(c, f0, f1, d0, d1, dx=0.0, per=9.0, ph0=.1, over=None, sc=1.0, duty=.62):
    """Stroll up the cable: feet planted on the slope (leg IK), body upright, facing +Y. over(f) = pose overrides."""
    U = c.U * sc; v = (d1 - d0) / (f1 - f0); X = v * per * duty / 2 / U; tn = .80; f = f0; pel = Vector((0, 0, 0))
    def foot(p):
        p %= 1.0
        if p < duty: x = X * (1 - 2 * p / duty); return x, tn * x
        u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); x = X * (2 * e - 1); return x, tn * x + .52 * math.sin(math.pi * u ** .8)
    def leg(x, z, H):
        dz = H - z; D = min(math.hypot(x, dz), 1.99); k = 2 * math.acos(D / 2); return math.degrees(math.atan2(x, dz) + k / 2), math.degrees(k)
    while f <= f1 + 1e-6:
        p = ph0 + (f - f0) / per; C = math.cos(math.tau * 2 * (p - .30)); H = 1.68 + .05 * C; d = d0 + v * (f - f0); s = math.sin(math.tau * p); pose = dict(body=(9, 5 * math.cos(math.tau * p), 2.5 * s), head=(-10, 0, -2 * s))
        for i, (a, b) in enumerate((('ll', 'lk'), ('rl', 'rk'))): x, z = foot(p + .5 * i); h, k = leg(x, z, H); pose[a] = (h + 9, 0); pose[b] = k
        if over: pose.update(over(f) if callable(over) else over)
        c.root.location = ctop(d, dx) + Vector((0, 0, .13)); c.root.rotation_euler = (0, 0, rad(180)); c.pose(lift=(H - 2) * c.U, **pose); c.key(f); f += .5
    return c
def hug(c, f, post=POST, rz=0, z=.0, expr=None, shake=0.0, head=(0, 28, 0), up=0.0, s=1.0, **over):
    """Cling to a thin post: it stands .30 m in front of my chest; arms cross behind it, legs wrapped round it, feet off the ground by z."""
    q = Vector((math.sin(rad(rz)), -math.cos(rad(rz)), 0)) * (.78 * c.U * s); c.root.location = Vector((post.x, post.y, post.z + z)) - q; c.root.rotation_euler = (0, 0, rad(rz))
    p = dict(la=(82 + shake, 0, -40), ra=(68 - shake, 0, -40), le=26, re=26, ll=(74, 16), rl=(62, 16), lk=86, rk=74, head=head, body=(4 + shake * .4, shake, 0), lift=up); p.update(over); c.pose(**p); c.key(f)
    if expr: c.face(f, expr)
    return c
def one_eye(c):
    """Adds c.faces['eyes_peek']: its left eye wide open, its right eye squeezed shut. Use with c.set_face('frown', 'eyes_peek', 'brow_worried', f=...)."""
    g = B.empty(f'{c.name}.f_eyes_peek', (0, 0, 0), c.head); B.FACE.add(g.name); c.faces['eyes_peek'] = g
    for key, left in (('eyes_wide', True), ('eyes_shut', False)):
        for o in c.faces[key].children_recursive:
            if o.type != 'MESH': continue
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x > 0) != left], context='VERTS'); me = o.data.copy(); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new(o.name + '.pk', me); T.link(q); q.parent = g; q.matrix_parent_inverse = o.matrix_parent_inverse.copy(); q.location = o.location; q.rotation_euler = o.rotation_euler; q.scale = o.scale
    g.scale = (.001,) * 3; return c
def cam_path(path, F, step=2):
    cam = T.camera(*path(1)[:2], path(1)[2])
    for f in range(1, F + 3, step): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    return cam
def dust(loc, f, n=6, s=.09, seed=1, c='#ffd9b0'):
    """Little soft puffs from a pat on steel."""
    r = random.Random(seed); m = M('Q3Dust', c, 1.0, emit=.25); D_ = T.sphere('d0', 1, (0, 0, -999), m, seg=12, ring=8).data
    for k in range(n):
        a = r.uniform(0, math.tau); o = W.put(D_, loc); d = Vector((math.cos(a), math.sin(a) * .6, .35)) * r.uniform(.16, .34); q = s * r.uniform(.5, 1); o.visible_shadow = False
        for ff, t, z in ((-1, 0, .0001), (f - .2, 0, .0001), (f + .6, .45, q), (f + 2.6, .85, q * .8), (f + 5.5, 1, .0001)): o.location = Vector(loc) + d * t; o.scale = (z,) * 3; o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
def lone_arm(c, side='R'):
    """Only one arm of a shadow person (reaching in from outside the frame) + a thumb so the hand reads as open. key(f, shoulder, hand, roll) aims it: world points."""
    keep = set(c.sh[side].children_recursive); U = c.U; ink = W._ink(); sx = 1 if side == 'L' else -1
    for o in c.root.children_recursive:
        if o.type in ('MESH', 'CURVE') and o not in keep: o.hide_render = True
    B.rbox('q3up', (.94 * U, .94 * U, 3.0 * U), (0, 0, 1.45 * U), ink, c.sh[side], .08 * U); B.rbox('q3upr', (.94 * U + .034, .94 * U + .034, 3.0 * U), (0, 0, 1.45 * U), c.rimmat, c.sh[side], .10 * U)
    for nm, (w, d, h), lc, ry in (('th', (.34, .36, .62), (sx * -.60, 0, -.88), 34), ('f1', (.25, .34, .60), (-.31, 0, -1.28), 7), ('f2', (.25, .34, .70), (0, 0, -1.32), 0), ('f3', (.25, .34, .60), (.31, 0, -1.28), -7)):
        for k, m in ((0, ink), (.036, c.rimmat)):
            o = B.rbox('q3' + nm, (w * U + k, d * U + k, h * U + k), tuple(x * U for x in lc), m, c.el[side], .09 * U, (0, rad(ry * (-sx if nm == 'th' else 1)), 0))
            if k: o.visible_shadow = False
    for o in bpy.data.objects:
        if o.name.startswith('q3upr'): o.visible_shadow = False
    def key(f, sh, to, roll=0, bend=6):
        c.root.location = (0, 0, 0); c.pose(**({'re': bend} if side == 'R' else {'le': bend})); c.rig.matrix_world = Matrix(); bpy.context.view_layer.update(); p = c.sh[side].matrix_world.translation.copy()
        v = (Vector(to) - Vector(sh)).normalized(); R = v.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(rad(roll), 4, 'Z'); mw = Matrix.Translation(sh) @ R @ Matrix.Translation(-p)
        prev = c.rig.rotation_euler.copy(); c.rig.location = mw.translation; c.rig.rotation_euler = mw.to_euler('XYZ', prev); c.key(f); [c.rig.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]
    return key
