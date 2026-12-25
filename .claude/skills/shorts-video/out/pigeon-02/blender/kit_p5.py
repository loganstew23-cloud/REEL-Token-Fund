"""Helpers for shots 19-23: moss on the tree, a hero with big pupil / pink ring / no legs / lying down, big bare feet, crumb, leaf, snail, butterfly, coloured light."""
from world import *
import world as W, relief as Q
from cast import pigeon as _pg
from kit_q1 import Bird
from mathutils import Vector
from kit_q3 import reach
LX, LY = 1.84, 5.0; LEGS = ('pleg', 'ptoe0', 'ptoe1', 'ptoe2')
def lerp(a, b, k): return a + (b - a) * k
def _solid(s, name, loc, height=1.75, yaw=0, units=100, tilt=0):
    """the back of every part stays with its part (see kit_q1.Bird.build): no ghost edges on people either"""
    o = Q.Fig.build(s, name, loc, height, yaw, units, tilt); k = height / units; me = o.data; n = len(me.vertices); v = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    base = np.concatenate([np.full(len(a) * 3, a[..., 2].min()) for a in s.t]); v[n // 2:, 1] -= np.maximum(0, base - 1.5) * k; me.vertices.foreach_set('co', v.ravel()); me.update(); return o
W.Fig.build = _solid; Bird.build = _solid                                                    # only inside this process
class Dove(Bird):
    """kit_q1.Bird (turning head) plus: pup = pupil size, pink 0..1 = eye ring and white go red, legs False = he lies, neck = laid down on the ground"""
    pup = 1.0; pink = 0; legs = True; neck = None      # neck = (x, y, degrees): the neck comes out at this place of the body, laid down by so many degrees
    def draw(s, m, mat=None, tint=None, **k):
        n = next((q for q in ('pleg', 'ptoe0', 'ptoe1', 'ptoe2', 'ppup', 'pspk', 'pring') if m is FK_c.get(q)), None)
        if n in LEGS and not s.legs: mat = mat @ S(.01)
        if s.neck:
            if m is FK_c.get('pneck'): mat = s.nm
            elif s.on and m is not FK_c.get('pwing') or m is FK_c.get('ptuft0'): mat = s.hx @ mat
        if n == 'ppup' and s.pup != 1: mat = mat @ S(s.pup)
        if n == 'pspk' and s.pup != 1: mat = mat @ T(.6, -.7) @ S(1.25)
        if n == 'pring' and s.pink: tint = 1 - s.pink * (1 - np.array([1.0, .50, .55]))
        super().draw(m, mat, tint, **k)
def dove(x, y, z, s=.42, yaw=0, key='pigeon', turn=1.0, tilt=0, flip=False, over=None, pup=1.0, pink=0, legs=True, jaw=True, neck=None, **pose):
    """hero(...) of kit_q1 with the extras of Dove. Returns (object, figure): the head matrix is figure.head"""
    if key not in W.PRIMED: W.PRIMED.add(key); _pg(W.Fig(key), 0, 0, 1, lid=.95)
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32))); F = Dove(key); F.lid = pose['lid']; F.turn, F.jaw, F.pup, F.pink, F.legs = turn, jaw, pup, pink, legs
    F.px = (chain(S(-1, 1) if flip else np.eye(3), T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0)), T(24, -48), Rot(pose.get('head', 0) * .35)) @ np.array([3, -44, 1.0]))[0]
    if neck:
        U0 = chain(T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0))); h = pose.get('head', 0); hh = lambda ax, ay, n: chain(U0, T(ax, ay), Rot(n), T(5, -40), Rot(h - n), T(-5, 40))
        F.neck = neck; F.nm = chain(U0, T(*neck[:2]), Rot(neck[2]), S(1.06, .80)); F.hx = hh(*neck) @ np.linalg.inv(hh(24, -48, h * .35))
    _pg(F, 0, 0, 1, flip=flip, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt), F
def strut(x, stride=.16):
    """walk of the hero at place x: feet turn with the way he goes, head bobs back and forth"""
    ph = x / stride; q = (2 * ph) % 1; return dict(step=ph if abs(ph) > 1e-6 else 1e-6, bob=1.2 * abs(math.sin(2 * math.pi * ph)), head=9 - 20 * ease(q / .22) + 20 * ease((q - .45) / .5))
def moss_hug(t, yaw=0, sq=0, dx=-.40, y=LY - .36, h=1.8, key='mosshug', pat=0, **face):
    """he stands at the camera side of the trunk, cheek on it, front arm right round it"""
    ro = wave(t, .36); rb = wave(t, .75, .1)
    p = dict(lean=8 + 1.2 * ro + 1.4 * sq, head=8 + 4 * rb, lid=1, gaze=(1, 0), mouth=.1, smile=1, brow=.9 + .25 * rb, blush=1, breath=.8 * sq, armF=20 - 2 * ro - 3 * sq, elbF=-68 - 4 * sq + 10 * pat, wrF=-14 - 25 * pat, armB=52 - 2 * ro, elbB=-92, wrB=10, bob=2 + .8 * sq)
    p.update(foot('F', -2, 0, p['bob'])); p.update(foot('B', -13, 0, p['bob'])); p.update(face)
    return person('moss', LX + dx, y, h, yaw, key=key, **p)
def butterfly(x, y, z, flap, s=.10, r=0, col=('#ff7a1c', '#ffcf24'), key='bfly'):
    """flap 0 = wings open .. 1 = shut"""
    F = Fig(key); m = Rot(r); k = max(.15, 1 - flap); a, b = col
    for sd, d in ((1, .75), (-1, 1)):
        Wm = chain(m, Rot(-18 * sd), S(sd * k, 1)); F.draw(M('bw1' + a, [(0, -4), (10, -34), (30, -40), (38, -24), (26, -6), (2, 0)], lambda u, v: b if math.hypot(u - 24, v + 24) < 8 else a, puff=1.5, rings=3), Wm, tint=(d,) * 3); F.draw(M('bw2' + a, [(1, 0), (24, -2), (28, 12), (14, 22), (2, 10)], b, puff=1.5, rings=2), Wm, tint=(d,) * 3)
    F.draw(M('bbo', [(-2, -16), (2, -16), (2.4, 0), (1, 16), (-1, 16), (-2.4, 0)], '#2b2130', puff=2, rings=1), m); F.build(key, (x, y, z), s)
def leaf(x, y, z, r, s=.06, col='#8fbf3f', key='leaf'):
    F = Fig(key); F.draw(M('lf' + col, [(-50, 0), (-26, -20), (10, -24), (50, 0), (10, 22), (-26, 18)], lambda a, b: mix(col, '#ffffff' if b < 0 else '#2f5a1c', .22), puff=4, rings=2), Rot(r)); F.build(key, (x, y, z), s)
# ---- big bare feet, drawn for close-ups (100 units = one foot; k = its length in metres)
SK = '#c48a68'; TOES = ((90, -14.5, 1.85, 20), (75.5, -9.5, 1.20, 31), (62.5, -7.6, 1.10, 37), (50.5, -6.4, 1.0, 44), (40, -5.4, .90, 52))      # x, y, size, angle: big toe (far side) .. little toe (near side)
def bigfoot(F, m, wig=lambda j: 0, tint=1, dirt=1.0, tag=''):
    """one foot, toes to the right, heel at (0, 0). wig(j) = degrees toe j is lifted"""
    fd = lambda a, b: mix(mix(SK, '#ffe9d2', .16), mix(SK, '#6b3550', .34), min(1, max(0, (b + 62) / 66))); D = lambda n, p, c, mm=m, puff=1.0, rings=1, dec=False, sd=3: F.draw(M('bf' + n, p, c, puff=puff, rings=rings, seed=sd), mm, tint=(tint,) * 3, decal=dec)
    D('an', [(2, -175), (44, -175), (42, -110), (39, -56), (42, -40), (4, -34), (5, -58)], fd, puff=9, rings=3)
    D('bo', [(0, -1), (-5, -10), (-3, -24), (5, -36), (22, -47), (41, -45), (52, -38), (66, -31), (82, -26), (90, -18), (84, -8), (72, -5), (60, -3), (49, -2), (38, -1), (30, -3), (16, 1), (6, 2)], fd, puff=11, rings=3, sd=7)
    D('kn', [(11, -30), (17, -35), (24, -32), (24, -25), (17, -22), (11, -25)], mix(SK, '#ffe9d2', .2), puff=2.6, rings=2)                       # ankle bone
    if dirt:
        d = lambda q: mix(SK, '#33210f', min(.92, q * 1.15))
        for n, (p, c) in enumerate((([(-4, -9), (4, -13), (13, -7), (24, -6), (32, -3.4), (17, .8), (6, 1.8), (0, -.6)], d(.72)), ([(66, -24), (74, -26), (80, -21), (73, -18)], d(.6)), ([(34, -30), (41, -36), (49, -33), (52, -26), (45, -23), (37, -24)], d(.40)), ([(54, -26), (60, -28), (64, -23), (58, -19)], d(.5)), ([(2, -24), (7, -30), (10, -22), (5, -18)], d(.45)))): D('di%d' % n, p, c, puff=.15, dec=True)
        for n, (x, y) in enumerate(((36, -14), (29, -20), (60, -17), (46, -16), (52, -20))): D('dd', [(-1.4, 0), (0, -1.2), (1.5, .2), (.2, 1.3)], d(.8), m @ T(x, y), .1, 1, True)
    for j, (x, y, s, a) in enumerate(TOES):                                                    # on top of the foot, big toe first
        A = chain(m, T(x - 8 * s, y), Rot(a - wig(j)), S(s))
        D('t%d' % j, [(-1, -4.6), (3, -6.2), (9, -7.2), (15, -6.6), (19, -2.6), (18, 3), (13, 5.6), (5, 4.6), (-1, 3.4)], lambda u, v, j=j: mix(mix(SK, '#ffe9d2', .22), mix(SK, '#6b3550', .30), min(1, max(0, (v + 7) / 13))), A, 4, 2, sd=2)
        D('n%d' % j, [(9, -6.4), (14.4, -5.9), (17.4, -2.4), (16.2, -.4), (10.6, -1.6), (8.4, -3.8)], '#f0d4bf', A, .3, 1, True); D('nd%d' % j, [(14.4, -6.0), (17.6, -2.4), (16.4, -.2), (15.6, -2.4), (13.6, -5.2)], '#5a4128', A, .2, 1, True)
        dirt and D('tdi%d' % j, [(3, 2.6), (9, 1.2), (14, 3), (17.4, 1.4), (17, 4), (13, 6.2), (5, 5.2)], mix(SK, '#33210f', .80), A, .15, 1, True)
HEM = (-17, -21)                                                                            # back corner of the hem (figure units of the foot)
def bell(F, m, tint=1, key='', hem=None, top=-330):
    """bell-bottom trouser leg over a bigfoot; hem = where its back corner is (figure units before m), None = hanging. The knee stays put"""
    px, py = 22, -170; tx, ty = hem or HEM; ky = (ty - py) / (HEM[1] - py); kx = (tx - HEM[0]) / (HEM[1] - py); c = '#7a4f2c'
    fd = lambda a, b: mix(mix(c, '#ffffff', .16), mix(c, '#2b2140', .45), min(1, max(0, (b + 190) / 180))); D = lambda n, p, cc, mm, puff, rings=1, dec=False: F.draw(M('bl' + n, p, cc, puff=puff, rings=rings, seed=4), mm, tint=(tint,) * 3, decal=dec)
    D('up', [(-8, -150), (-14, -240), (-18, top), (62, top), (58, -240), (54, -150)], fd, m, 18, 3)
    A = chain(m, T(px, py), np.array([[1, kx, 0], [0, ky, 0], [0, 0, 1.0]]), T(-px, -py)); D('sh', [(-6, -178), (22, -186), (52, -178), (54, -130), (62, -74), (74, -26), (50, -17), (18, -14), (-17, -21), (-14, -62), (-6, -120)], fd, A, 20, 3)
    D('he', [(-16.6, -27), (18, -20), (50, -23), (73.4, -32), (74, -26), (50, -17), (18, -14), (-17, -21)], '#e8a53a', A, .6, 1, True)
    st = lambda r: [((r if j % 2 == 0 else r * .45) * math.sin(j * math.pi / 5), -(r if j % 2 == 0 else r * .45) * math.cos(j * math.pi / 5)) for j in range(10)]
    for n, (x, y, r, a) in enumerate(((26, -62, 17, 12), (6, -104, 11, -20), (42, -118, 12, 30), (20, -152, 9, 0))): D('st%d' % n, st(r), '#f7d23c', A @ T(x, y) @ Rot(a), .3, 1, True)
    for n, (x, y, r, a) in enumerate(((36, -206, 15, 20), (4, -238, 11, -10))): D('su%d' % n, st(r), '#f7d23c', m @ T(x, y) @ Rot(a), .3, 1, True)
def beak_tip(head, rot=0, bob=0, p=(34, -47.5)):
    """tip of the beak in pigeon units from the feet (x right, y down), as cast.pigeon places it"""
    return (chain(T(0, -26 + bob), Rot(rot), T(24, -48), Rot(head * .35), T(5, -40), Rot(head * .65), T(-5, 40)) @ np.array([*p, 1.0]))[:2]
def fly(x, y, z, t, s=.05, key='fly'):
    F = Fig(key); w = .5 + .5 * abs(math.sin(40 * t)); F.draw(M('fyw', [(-2, 0), (-16, -26), (0, -34), (6, -14)], '#e8f0ff', puff=1, rings=1), S(1, w)); F.draw(M('fyb', [(-14, 0), (-6, -8), (8, -8), (16, 0), (8, 8), (-6, 8)], '#2a2630', puff=6, rings=2)); F.draw(M('fye', [(8, -5), (14, -5), (16, 0), (10, 2)], '#c8323a', puff=2, rings=1)); F.build(key, (x, y, z), s)
def spark(name, x, y, z, s, col=(1, .86, .45), power=3.0):
    """four-pointed glowing star, seen from the front"""
    if s < .0008: return
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = power
    P = [((s if j % 2 == 0 else .2 * s) * math.sin(j * math.pi / 4), 0, (s if j % 2 == 0 else .2 * s) * math.cos(j * math.pi / 4)) for j in range(8)]; o = W._obj(name, P, [tuple(range(8))], W._mat(f'spark{col}{power}', mk), (x, y, z)); o.visible_shadow = False; return o
def crumb(x, y, z, r=.035, glow=.35):
    """one bread crumb: pale inside, a brown bit of crust"""
    v, f = W._icos.setdefault(3, W._ico(3)); P = [p * r * (1 + .30 * W._nz.noise(p * 1.5 + Vector((3, 1, 0))) + .16 * W._nz.noise(p * 4.1) - .10 * max(0, W._nz.noise(p * 6.3))) for p in v]
    def mk(c, e):
        def g(N, L, m):
            b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .85; no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 90; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c[0], 1); mx.inputs[7].default_value = (*c[1], 1)
            tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], no.inputs['Vector']); L.new(no.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*c[1], 1); b.inputs['Emission Strength'].default_value = e
        return g
    g = round(glow, 2); o = W._obj('crumb', P, f, W._mat(f'crumb{g}', mk(((.72, .42, .14), (1, .80, .42)), g)), (x, y, z)); o.data.materials.append(W._mat(f'crust{g}', mk(((.30, .12, .03), (.55, .26, .07)), g * .3)))
    d = Vector((-.35, -.3, .85)).normalized(); [setattr(p, 'material_index', 1) for p in o.data.polygons if p.center.normalized().dot(d) > .62 + .16 * W._nz.noise(p.center * 60)]; return o
def snail(x, y, z, t, s=.10, flip=True, key='snail'):
    F = Fig(key); B = S(-1, 1) if flip else np.eye(3); q = 1 + .06 * wave(t, 1.5); D = lambda n, p, c, puff, m=B, r=2, **k: F.draw(M('sn' + n, p, c, puff=puff, rings=r), m, **k); o = lambda r, x0=0, y0=0: [(x0 + r * math.cos(a * .628), y0 + r * math.sin(a * .628)) for a in range(10)]
    D('b', [(-46, 0), (-30, -8), (10, -12), (26, -16), (34, -30), (46, -32), (52, -22), (46, -8), (38, 0)], '#d9b48a', 8, B @ S(q, 1))
    for n, (dx, a) in enumerate(((40, 8), (47, 26))): D('t%d' % n, [(-1.2, 0), (1.2, 0), (1.4, -18), (3, -21), (0, -24), (-3, -21), (-1.4, -18)], '#c79a6e', 2, chain(B, S(q, 1), T(dx, -29), Rot(a + 6 * wave(t, 1.1, n * .3))), 1)
    D('s', o(26, -4, -26), lambda a, b: mix('#e58a4a', '#8a4a2a', min(1, max(0, (b + 50) / 50))), 12)
    for n in range(14): a, b = 1.1 * n * .62, 1.1 * (n + 1) * .62; r1, r2 = 20 - 1.35 * n, 20 - 1.35 * (n + 1); D('w%d' % n, [(-4 + r1 * math.cos(a), -26 + r1 * math.sin(a)), (-4 + r2 * math.cos(b), -26 + r2 * math.sin(b)), (-4 + (r2 - 2.6) * math.cos(b), -26 + (r2 - 2.6) * math.sin(b)), (-4 + (r1 - 2.6) * math.cos(a), -26 + (r1 - 2.6) * math.sin(a))], '#5e2f1c', .3, B, 1, decal=True)
    F.build(key, (x, y, z), s)
def mushroom(x, y, k, s=.16, key='mush'):
    """k 0..1 = how far it has grown out of the ground"""
    if k < .02: return
    F = Fig(key); w = .55 + .45 * k; F.draw(M('mst', [(-9, 6), (-7, -30), (-6, -62), (6, -62), (7, -30), (10, 6)], '#f3e7d0', puff=6, rings=2), S(w, k)); C = T(0, -58 * k) @ S(w * (.6 + .4 * k), w * (.75 + .25 * k)); F.draw(M('mca', [(-36, 4), (-34, -12), (-20, -30), (0, -37), (20, -30), (34, -12), (36, 4), (0, 10)], lambda a, b: mix('#f0563a', '#a82a22', min(1, max(0, (b + 34) / 40))), puff=13, rings=3), C)
    for n, (a, b, r) in enumerate(((-18, -14, 5.5), (2, -26, 5), (18, -12, 6), (-2, -8, 4))): F.draw(M('mdo%d' % n, [(r * math.cos(j * .9), r * .8 * math.sin(j * .9)) for j in range(7)], '#fff4e2', puff=.6, rings=1), C @ T(a, b), decal=True)
    F.build(key, (x, y, 0), s)
def sunset(k, turn=0, high=42):
    """k 0 = the day light of the woods, 1 = gold evening. turn = degrees the sun has walked, high = its height"""
    s = bpy.context.scene; l = bpy.data.objects['sun']; l.rotation_euler = (math.radians(90 - high), 0, math.radians(-50 + turn)); l.data.color = tuple(lerp(np.array([1, .9, .76]), np.array([1, .50, .17]), k)); l.data.energy = lerp(4.2, 5.2, k)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = lerp(1.0, .50, k); v = s.view_settings
    if hasattr(v, 'use_white_balance'): v.use_white_balance = True; v.white_balance_temperature = lerp(6500, 9000, k)
def groundleaf(x, y, r=0, s=.24, col=(.16, .36, .06)):
    """a real leaf lying flat on the ground, edges a little up"""
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .5
    def mv(N, L, m): N['Principled BSDF'].inputs['Base Color'].default_value = (.42, .58, .20, 1)
    n = 12; a = math.radians(r); V_, F_ = [], []
    for i in range(n + 1):
        u = i / n; w = .27 * math.sin(math.pi * min(1, u * 1.02)) ** .8 * (1.15 - .4 * u); j = .012 * (-1) ** i
        for v, h in ((-1, .10), (-.5, .035), (0, .012), (.5, .035), (1, .10)): px, py = (u - .5), v * (w + abs(v) * j); V_.append(((px * math.cos(a) - py * math.sin(a)) * s + x, (px * math.sin(a) + py * math.cos(a)) * s + y, (h * w * 2 + .05 * (2 * u - 1) ** 2) * s + .002))
    F_ = [(5 * i + q, 5 * i + q + 1, 5 * i + q + 6, 5 * i + q + 5) for i in range(n) for q in range(4)]; W._obj('gleaf', V_, F_, W._mat(f'gleaf{col}', mk))
    V2 = [(x + ((i / n - .5) * math.cos(a) - q * math.sin(a)) * s, y + ((i / n - .5) * math.sin(a) + q * math.cos(a)) * s, V_[5 * i + 2][2] + .0015) for i in range(n + 1) for q in (-.007, .007)]; W._obj('gvein', V2, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], W._mat('gvein', mv))
