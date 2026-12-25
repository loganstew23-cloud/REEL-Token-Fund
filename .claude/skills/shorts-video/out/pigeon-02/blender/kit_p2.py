"""Helpers of shots 06-09, 27, 28: the hero in the air (own far wing, turning head, icicle, tongue, headband), geese that look round, moving sky, sweat, snow lumps, grass bits."""
import math, numpy as np, world as W, relief as Q, bpy
from world import *
from cast import pigeon as _pg
from kit_q1 import Bird
LEGS = ('pleg', 'ptoe0', 'ptoe1', 'ptoe2')
def solid_build(F, name, loc, height=1.75, yaw=0, units=100, tilt=0):
    """like kit_q1.Bird.build: back sides stay with their part (no ghost from below or behind)"""
    o = Q.Fig.build(F, name, loc, height, yaw, units, tilt); me = o.data; n = len(me.vertices); v = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    base = np.concatenate([np.full(len(a) * 3, a[..., 2].min()) for a in F.t]); v[n // 2:, 1] -= np.maximum(0, base - 1.5) * height / units; me.vertices.foreach_set('co', v.ravel()); me.update(); return o
def wide(u, a=.26): return u if abs(u) > a else math.copysign(a, u or 1)                       # a wing seen edge-on is only a sliver: skip that part of the beat
class P2(Bird):
    """hero with a turning head; up / upf = near and far wing 1..-1 (None = folded wing, standing); legs False = tucked"""
    up = upf = None; legs = True
    def draw(s, m, mat=None, tint=None, **k):
        n = next((q for q in (*LEGS, 'pwing', 'pbody') if m is FK_c.get(q)), None)
        if n in LEGS and not s.legs: return
        if s.up is not None:
            if n == 'pwing': s.on = s.lidn = False; s.push += 5; W._wing(s, 'pn', chain(s.UU, T(4, -16), S(1.6)), wide(s.up), '#a9b4d0', '#4d5675', 1); s.push -= 5; return
            if n == 'pbody': s.push -= 9; W._wing(s, 'pf', chain(s.UU, T(14, -18), S(1.6)), wide(s.upf), '#8b97b9', '#4d5675', .72); s.push += 9
        super().draw(m, mat, tint, **k)
def hero2(x, y, z, up=None, upf=None, s=.42, yaw=0, turn=1.0, tilt=0, key='pigeon', over=None, legs=None, under=None, **pose):
    """bird() / flyer() in one. tilt > 0 = nose down (turns about the feet point); rot = same but about the middle of the body"""
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32)))
    def one(key, up, upf, turn, pose, ov):
        F = P2(key); F.up = up; F.upf = up if upf is None else upf; F.turn = turn; F.legs = up is None if legs is None else legs; F.lid = pose['lid']; F.UU = chain(T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0)))
        F.px = (chain(F.UU, T(24, -48), Rot(pose.get('head', 0) * .35)) @ np.array([3, -44, 1.0]))[0]
        if under: under(F)
        _pg(F, 0, 0, 1, **pose); F.on = F.lidn = False
        if ov: ov(F)
        return F
    if key not in W.PRIMED:                                                                 # each part gets the depth that is enough for wings up AND wings down
        W.PRIMED.add(key); P0 = dict(lid=.95, rot=14 if up is not None else 0, gaze=(1, 0)); D = {}      # a fixed pose, so every render process gets the same depths
        for n, u in enumerate((1, -1, .3) if up is not None else (None,)):
            one(f'{key}~{n}', u, None, 1, P0, over)
            for (a, b), v in list(Q.DEPTH.items()):
                if a == f'{key}~{n}': D[b] = max(D.get(b, 0), v)
        for b, v in D.items(): Q.DEPTH[(key, b)] = v
    F = one(key, up, upf, turn, pose, over); return F.build(key, (x, y, z), s, yaw, tilt=tilt)
def beat(t, f, o=0, deep=1.0):
    """wing position: quick down, slower up"""
    p = (f * t + o) % 1; return deep * (math.cos(math.pi * p / .42) if p < .42 else -math.cos(math.pi * (p - .42) / .58))
# ---- things on him (call inside over=)
def icicles(F, k=1.0, lump=True):
    H = F.head; c = lambda a, b: mix('#e9f7ff', '#8fc6ea', min(1, max(0, (b + 50) / 16)))
    if lump: F.draw(M('p2ic', [(21, -57), (28, -56), (36, -50), (36.5, -45), (30, -43), (22, -45), (19, -51)], c, puff=4, rings=2, seed=3), H)
    for j, (a, l) in enumerate(((23, 9), (28.5, 17), (33.5, 11))): F.draw(M('p2id%d' % j, [(a - 1.9, -47), (a + 1.9, -47), (a + .9, -47 + l * .55), (a, -47 + l), (a - .9, -47 + l * .55)], c, puff=1.8, rings=1), chain(H, T(0, -47), S(1, max(.05, k)), T(0, 47)))
def icicle_loose(x, y, z, r, s=.42):
    F = Fig('icl'); F.head = T(-28, 47); icicles(F); F.build('icl', (x, y, z), s, tilt=r)
def tongue(F, sw=0, l=1.0): F.draw(M('p2to', [(-2.6, -1), (2.2, -1.4), (3, 6), (2.6, 13), (0, 15.4), (-2.6, 13), (-3, 6)], lambda a, b: mix('#e85a74', '#ff9aaa', min(1, max(0, b / 14))), puff=1.5, rings=2), chain(F.head, T(26, -49), Rot(18 + sw), S(1, l)))
def headband(F, t=0, wind=1.0, flower=True):
    """same tie-dye band as Kevin's, with tails that blow about (wind 0 = hang down)"""
    H = chain(F.head, T(3, -63), Rot(-6), S(2.6)); f = lambda n: 7 * math.sin(2 * math.pi * (2.6 * t + n)) * (.25 + wind)
    for n, (a, c) in enumerate(((0, '#ff3d8b'), (17, '#ffcf24'))):
        A = chain(H, T(-5.6, -1.6), Rot((62 if wind > .4 else 20) + a * .8 * (1 if wind > .4 else -1) + f(.3 * n))); F.draw(M('p2t%d' % n, [(-1.3, -.6), (1.2, -.6), (1.5, 6), (-1.4, 6)], c, puff=.8), A); F.draw(M('p2u%d' % n, [(-1.4, -.3), (1.5, -.3), (2.2, 6.4), (.2, 5), (-1.8, 6.8)], c, puff=.8), chain(A, T(0, 5.6), Rot(1.6 * f(.3 * n - .22))))
    F.draw(M('kb', [(-6.2, -3.4), (0, -2.6), (6.9, -3.6), (6.9, -.7), (0, .4), (-6.2, -.4)], lambda a, b: ('#ff3d8b', '#ffcf24', '#18c5c0', '#ff7a1c')[int((a + 7) / 2.1) % 4], puff=4.9, rings=2, seed=1), H)
    if flower:
        A = chain(H, T(-2.6, -3.6), S(.62))
        for j in range(6): F.draw(M('p2fl', [(-1.3, -.8), (-1.7, -4), (0, -5.6), (1.7, -4), (1.3, -.8)], '#fffaf2', puff=.8, rings=1), chain(A, Rot(60 * j + 8)))
        F.draw(M('p2fc', [(1.9 * math.cos(a * .785), 1.9 * math.sin(a * .785)) for a in range(8)], '#ffc21c', puff=1.4, rings=1), A)
# ---- geese
class GF(W.Fig):
    """goose Fig: turn 1..-1 = head turned, -1 looks back"""
    turn = 1.0; hd = False; px = 0; build = solid_build
    def draw(s, m, mat=None, tint=None, **k):
        if m is FK_c.get('gn'): s.px = (mat @ np.array([38, 0, 1.0]))[0]
        if m is FK_c.get('gkl'): s.hd = True
        if m is FK_c.get('wggn'): s.hd = False
        old = s.push; s.push += 5 if m is FK_c.get('wggn') else -7 if m is FK_c.get('wggf') else 0
        if s.hd and s.turn != 1: q = s.turn if abs(s.turn) > .2 else math.copysign(.2, s.turn or 1); mat = T(s.px, 0) @ S(q, 1) @ T(-s.px, 0) @ mat
        super().draw(m, mat, tint, **k); s.push = old
def goose2(*a, turn=1.0, key='goose', **k):
    old = W.Fig
    def mk(q): F = GF(q); F.turn = turn; return F
    try:
        W.Fig = mk
        if ('G', key) not in W.PRIMED:
            W.PRIMED.add(('G', key)); D = {}
            for u in (1, -1, .3):
                q = f'{key}~{u}'; o = goose(*a, key=q, **{**k, 'up': u, 'neck': 0, 'head': 0, 'honk': 0}); bpy.data.objects.remove(o)
                for (c, b), v in list(Q.DEPTH.items()):
                    if c == q: D[b] = max(D.get(b, 0), v)
            for b, v in D.items(): Q.DEPTH[(key, b)] = v
        return goose(*a, key=key, **{**k, 'up': wide(k.get('up', 0))})
    finally: W.Fig = old
# ---- air
def sky_props(pitch=28, yaw=0):
    """turn the photo sky down instead of the camera up: the figures stay square to the lens and the smeared half is out of the picture"""
    def go(): W._sky = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'MAPPING'][0]; pan(0, 0, pitch, yaw)
    return go
def pan(t, v=2.0, pitch=28, yaw=0): W._sky.inputs['Rotation'].default_value = (math.radians(pitch), 0, math.radians(yaw - v * t))      # the sky itself drifts to the left
def bank(name, x, y, z, r, alpha=.8, seed=0, n=5, sq=.72, col=(.97, .97, 1), glow=.35):
    """one cumulus: a wide soft foot and a few heads"""
    rr = np.random.RandomState(seed)
    for j in range(n): u = (j / max(1, n - 1) - .5) * 2; q = r * (1 - .45 * abs(u)) * (.8 + .35 * rr.rand()); cloud(f'{name}{j}', x + 1.55 * r * u, y + .3 * r * rr.randn(), z + .30 * q - .1 * r * abs(u), q, alpha, col, seed + j, sq, glow)
def drops(t, x, y, z, rate=7, life=.5, v=(-1.2, .9), seed=0, r=.011, key='sw', t0=-9):
    """sweat flying off his forehead, blown back"""
    for n in range(int(math.ceil(max(t0, t - life) * rate)), int(math.floor(t * rate)) + 1):
        a = t - n / rate; h = math.sin(n * 7.3 + seed); F = Fig(f'{key}'); F.draw(M('p2dr', [(-62, 0), (-20, -30), (18, -38), (46, -18), (46, 18), (18, 38), (-20, 30)], '#bfe6ff', puff=30, rings=2), np.eye(3)); vx, vz = v[0] * (1 + .4 * h), v[1] * (1 + .5 * math.sin(n * 3.1)) - 4.5 * a
        o = F.build(f'{key}{n}', (x + v[0] * (1 + .4 * h) * a, y - .02 - .1 * abs(h) * a, z + v[1] * (1 + .5 * math.sin(n * 3.1)) * a - 2.25 * a * a), r * 2 * (1 - .4 * a / life), tilt=math.degrees(math.atan2(-vz, vx)) + 180); o.visible_shadow = False
def honk_lines(x, y, z, k, d=1, s=.2, seed=0, key='hl', col='#ffffff'):
    """drawn sound streaks fanning out of an open beak; k 0..1 life, d = direction"""
    if not 0 < k < 1: return
    F = Fig()
    for j, a in enumerate((-32, 0, 32)): F.draw(M('p2hl', [(0, -2.2), (26, -4.4), (30, 0), (26, 4.4), (0, 2.2)], col, puff=1.6, rings=1), chain(S(d, 1), Rot(a), T(14 + 40 * k, 0), S(1.1 * math.sin(math.pi * k) + .05, 1 - .6 * k)))
    F.build(key, (x, y, z), s)
def lump(name, x, y, z, r, seed=0):
    """loose ball of snow"""
    if r < .002: return
    if 'snowcap' not in bpy.data.materials: bpy.data.objects.remove(snowcap('tmp', 0, 0, -9, .1, .1))
    v, f = W._icos.setdefault(3, W._ico(3)); q = Vector((seed, 0, 0)); W._obj(name, [p * r * (1 + .3 * W._nz.noise(p * 1.8 + q)) for p in v], f, bpy.data.materials['snowcap'], (x, y, z), True)
def heap(name, x, y, z, k=1.0, q=1.0):
    """soft pile of snow, underside at z; k size, q height"""
    snowcap(name + 'a', x, y, z, .20 * k, .17 * k, .085 * k * q, 2); snowcap(name + 'b', x - .012 * k, y - .005, z + .045 * k * q, .14 * k, .13 * k, .075 * k * q, 5); snowcap(name + 'c', x + .012 * k, y, z + .085 * k * q, .075 * k, .075 * k, .06 * k * q, 9)
def blades(t, t0, x, y, z=.03, n=16, v=(.8, 1.7), seed=0, d=1, key='bl', size=.09):
    """torn grass and dirt thrown up at time t0, falls back and stays lying for a while"""
    u = t - t0
    if u <= 0: return
    rr = np.random.RandomState(seed)
    for j in range(n):
        a, b, c, e = rr.rand(4); w = min(u, (v[1] * (.35 + b) + math.sqrt((v[1] * (.35 + b)) ** 2 + 4 * 4.9 * z)) / 9.8); X = x + d * v[0] * (a - .35) * w * 1.6; Z = z + v[1] * (.35 + b) * w - 4.9 * w * w
        F = Fig(); F.draw(M('p2b%d' % (j % 4), [(-50, -5), (0, -11), (50, 0), (0, 9), (-50, 6)] if j % 4 else [(-22, -8), (0, -20), (22, -6), (16, 14), (-14, 16)], ('#5a3f28', '#6fa23c', '#8fbf4a', '#4f8434')[j % 4], puff=8, rings=1), Rot(360 * e + 900 * (c - .5) * w)); F.build(f'{key}{j}', (X, y - .25 * (c - .3) * w * 2, max(.012, Z)), size * (.6 + .7 * e))
def strip(name, P, w, col=(.09, .055, .03), z=.012):
    """flat torn-up earth along the points P = [(x, y), ...]"""
    if len(P) < 2: return
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; V = []
    for i, (p, q) in enumerate(zip(P, d)): u = w * (.85 + .15 * math.sin(i * .9)) * min(1, .25 + i / 3); V += [(p[0] - q[1] * u, p[1] + q[0] * u, z), (p[0] + q[1] * u, p[1] - q[0] * u, z)]
    def mk(N, L, m): N['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); N['Principled BSDF'].inputs['Roughness'].default_value = 1
    _o = W._obj(name, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], W._mat(f'strip{col}', mk)); return _o
def feather2(x, y, z, r, s=.42, key='feather'):
    F = Fig(key); m = Rot(r); F.draw(M('p2f', [(-15, .6), (-9, -3), (4, -4.4), (14, -1), (6, 3), (-6, 3.2)], lambda a, b: mix('#8b97b9', '#dfe5f4', min(1, max(0, (a + 14) / 24))), puff=1, rings=2), m); F.draw(M('p2q', [(-21, .4), (10, -.9), (10, -.1), (-21, 1.2)], '#f3f0ea', puff=.2, rings=1), m, decal=True); return F.build(key, (x, y, z), s)
def daisy(F, m, k=1.0, col='#fffaf2'):
    if k < .02: return
    m = m @ S(k)
    for j in range(6): F.draw(M('p2fl' + col, [(-1.3, -.8), (-1.7, -4), (0, -5.6), (1.7, -4), (1.3, -.8)], col, puff=.8, rings=1), chain(m, Rot(60 * j + 8)))
    F.draw(M('p2fc', [(1.9 * math.cos(a * .785), 1.9 * math.sin(a * .785)) for a in range(8)], '#ffc21c', puff=1.4, rings=1), m)
def cushion(name, x, y, z, w, d, h, cols, seed=0, rot=0):
    """tie-dye floor cushion, underside at z (call it in props)"""
    v, f = W._icos.setdefault(4, W._ico(4)); P = [(math.copysign(abs(p.x) ** .6, p.x) * w / 2, math.copysign(abs(p.y) ** .6, p.y) * d / 2, h / 2 + p.z * h / 2 * (1 + .10 * W._nz.noise(p * 2 + Vector((seed, 0, 0))))) for p in v]
    o = W._obj(name, P, f, Q.paint(), (x, y, z), True); o.rotation_euler.z = math.radians(rot); at_ = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); C = []
    for q in o.data.polygons:
        for i in q.vertices: a, b, _ = P[i]; r = math.hypot(a / w, b / d) * 2; g = rgb(cols[int((math.atan2(b, a) / 6.283 * 2 * len(cols) + r * 3 + 40 + 2 * (P[i][2] / h)) % len(cols))]); C += [*(((c + .055) / 1.055) ** 2.4 for c in g), 1.0]
    at_.data.foreach_set('color', C); return o
