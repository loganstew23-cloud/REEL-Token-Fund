"""Helpers of shots 02-05: dollar bills, a pigeon with fists and a tuft that stands up, a nest that gives way."""
import world as W; from world import *; import cast as CA
def once(key, fn):
    """run fn one time per process: freezes the depths of a figure state that is not on at t = 0"""
    if key not in W.PRIMED: W.PRIMED.add(key); fn()
# ---- money (units of a person: 1.76 cm)
G = '#3fae62 #2f9653 #57c477 #36a35b #4bb86c'.split()
def bill(F, m, n=0, k=1.0):
    c = G[n % 5]; m = m @ S(k); F.draw(M('bi' + c, [(-4.6, -2), (0, -2.25), (4.6, -2), (4.6, 2), (0, 1.8), (-4.6, 2)], lambda a, b: mix(c, '#1c6a3c', min(.6, max(0, (b + 2) / 6))), puff=.35, rings=1), m)
    F.draw(M('bif', [(-4.1, -1.5), (4.1, -1.5), (4.1, 1.45), (-4.1, 1.45)], mix(c, '#eafbd8', .55), puff=.05, rings=1), m, decal=True); F.draw(M('bii', [(-3.7, -1.15), (3.7, -1.15), (3.7, 1.1), (-3.7, 1.1)], c, puff=.05, rings=1), m, decal=True)
    F.draw(M('bio', [(1.05 * math.cos(q * .785), 1.05 * math.sin(q * .785)) for q in range(8)], '#e6f7cf', puff=.05, rings=1), m, decal=True)
def fan(F, m, n=5, spread=17, a0=-90, k=1.0):
    """n bills held at one end in m, spread like cards round the direction a0 (-90 = up)"""
    for j in range(n): bill(F, chain(m, Rot(a0 + spread * (j - (n - 1) / 2)), T(4.2 * k, 0)), j, k)
def fingers(F, H, skin, n=4):
    f = lambda a, b: mix(mix(skin, '#ffffff', .1), mix(skin, '#3a1a20', .3), min(1, max(0, (b + 1) / 3)))
    for j in range(n): F.draw(M('p1fi' + skin, [(-1.7, -.7), (1, -.8), (1.7, 0), (1, .8), (-1.7, .7)], f, puff=.9, rings=2), H @ T(-.6, -.2 + 1.35 * j) @ Rot(6 - 5 * j) @ S(.9))
def shine(F, r):
    """bald head polish; F.top = the spot in figure units"""
    H = r['head']; F.draw(M('shi', [(-3.6, -13.2), (-1.4, -14.7), (1.6, -14.8), (1.2, -13.9), (-1.2, -13.6), (-3, -12.2)], '#fff3dd', puff=.1, rings=1), H, decal=True)
    s_ = T(-3.0, -15.6); F.top = (H @ s_ @ [0, 0, 1])[:2]
def twinkle(x, y, z, r, t, a):
    """white four-point star that flashes at time a"""
    q = pop(t, a, .10, .06, .22)
    if q > .02: from kit_q2 import glow; glow('twk', [[((1 if j % 2 == 0 else .16) * r * q * math.sin(j * math.pi / 4 + 1.0 * q), (1 if j % 2 == 0 else .16) * r * q * math.cos(j * math.pi / 4 + 1.0 * q)) for j in range(8)]], (x, y, z), (1, .97, .88), 5)
# ---- pigeon with arms
class Boxer(P1.Bird):
    """arms = None (folded wing) or dict(f=(x, y), b=(x, y), kf=1, kb=1): fists in bird units (feet 0, eye about (30, -131)); tuft = height of the head feathers"""
    arms, tuft, legs = None, 1.0, True
    def _arm(s, sh, h, k, dim):
        d = np.array(h, float) - sh; L = min(57, max(8, math.hypot(*d))); d = d / math.hypot(*d) * L; l = 29.0; b = math.sqrt(max(0, l * l - L * L / 4)); n = np.array([-d[1], d[0]]) / L; el = np.array(sh) + d / 2 + n * b; H = np.array(sh) + d; tn = (dim,) * 3
        def seg(a, c, m): v = c - a; return chain(T(*a), Rot(math.degrees(math.atan2(v[1], v[0]))), S(math.hypot(*v) / 29, 1))
        w = lambda a, b: mix('#b3bdd8', '#8593b8', min(1, max(0, (b + 9) / 18)))
        super().draw(M('p1up', [(-10, -12), (4, -15), (20, -13), (31, -10), (35, 0), (31, 10), (18, 14), (2, 16), (-12, 11)], w, puff=8, rings=3, seed=2), seg(np.array(sh, float), el, 0), tn)
        A = seg(el, H, 0)
        for j, (y, l_) in enumerate(((13, 15), (12, 23), (10, 30))): super().draw(M('p1fr%d' % j, [(0, -3), (l_, 0), (l_ - 4, y), (l_ - 13, y + 4), (0, y - 3)], ('#39415c', '#6a779c', '#39415c')[j], puff=2, rings=1, seed=j), A @ T(-4, 0), tn)
        super().draw(M('p1fo', [(-8, -11), (6, -12), (22, -10), (31, -8), (31, 8), (20, 11), (4, 12), (-9, 8)], w, puff=8, rings=3, seed=4), A, tn)
        Fm = chain(T(*H), Rot(math.degrees(math.atan2(*(H - el)[::-1]))), S(k * 1.35))
        super().draw(M('p1fi', [(-7, -8), (2, -11), (10, -9), (14, -2), (13, 6), (6, 10.5), (-4, 9.5), (-9, 2)], lambda a, b: mix('#c3cce3', '#8593b8', min(1, max(0, (b + 10) / 20))), puff=9, rings=3, seed=5), Fm, tn)
        for j in range(3): super().draw(M('p1kn%d' % j, [(-3, -2.6), (6, -2.9), (8.6, 0), (6, 2.9), (-3, 2.6)], ('#4d5675', '#39415c', '#4d5675')[j], puff=2.6, rings=2, seed=j), Fm @ T(4, -5.6 + 5.6 * j) @ Rot(-10 + 10 * j), tn)      # feathers curled in like knuckles
        super().draw(M('p1th', [(-6, -2.6), (4, -3), (7, 0), (4, 3), (-6, 2.4)], '#a9b4d0', puff=2.6, rings=2), Fm @ T(-1, 7) @ Rot(-24), tn)
    def draw(s, m, mat=None, tint=None, **k):
        if s.arms and m is FK_c.get('ptail'): s._arm((33, -70), s.arms['b'], s.arms.get('kb', 1), .74)
        if s.arms and m is FK_c.get('pwing'): s._arm((14, -66), s.arms['f'], s.arms.get('kf', 1), 1.0); s.on = False; s.lidn = False; return
        if not s.legs and (m is FK_c.get('pleg') or any(m is FK_c.get('ptoe%d' % q) for q in range(3))): mat = mat @ T(0, -20) @ S(.01)      # sits: legs tucked in
        for q in range(3):
            if m is FK_c.get('ptuft%d' % q): mat = mat @ T(0, 5) @ S(1 + .12 * (s.tuft - 1), s.tuft) @ T(0, -5)
        super().draw(m, mat, tint, **k)
def boxer(x, y, z, s=.42, yaw=0, turn=1.0, tilt=0, key='pigeon', arms=None, tuft=1.0, over=None, build=True, legs=True, **pose):
    """world.hero with arms and tuft"""
    if arms: once(key + 'arms', lambda: boxer(x, y, z, s, key=key, arms=dict(f=(56, -84), b=(74, -98)), lid=.95, build=False)); key += '_a'
    if key not in W.PRIMED: W.PRIMED.add(key); _prime(key, arms)
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32))); F = Boxer(key); F.arms, F.tuft, F.turn, F.legs = arms, tuft, turn, legs; F.px = (chain(T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0)), T(24, -48), Rot(pose.get('head', 0) * .35)) @ np.array([3, -44, 1.0]))[0]
    CA.pigeon(F, 0, 0, 1, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt) if build else F
def _prime(key, arms): F = Boxer(key); F.arms = arms and dict(f=(56, -84), b=(74, -98)); CA.pigeon(F, 0, 0, 1, lid=.95)
def bliss(F, k):
    """the smiling line of a shut eye (use as over= when the lid is down, turn 1)"""
    if k > .5: F.draw(M('p1bl', [(-7.4, -2.6), (-4, 1.6), (0, 3), (4, 1.6), (7.4, -2.6), (7.9, -1.4), (4.4, 3.6), (0, 5.2), (-4.4, 3.6), (-7.9, -1.4)], '#2b2140', puff=.2, rings=1), F.head @ T(6.5, -57), decal=True)
# ---- nest that gives way: sq 0..1 = pressed down (keeps its foot on the gutter)
def softnest(front, sq=0, y=None, z=1.42, k=.75, **a):
    o = hairnest(0, (1.34 if front else 1.42) if y is None else y, z, k, front, **a); o.scale = (1 + .13 * sq, 1, 1 - .26 * sq); o.location.z -= .13 * k * .26 * sq; return o
def spring(t, a, f=2.4, d=4.5): return math.exp(-d * (t - a)) * math.cos(2 * math.pi * f * (t - a)) if t > a else 0
