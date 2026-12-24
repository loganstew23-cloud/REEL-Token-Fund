"""Helpers of shots 16-18: the tall man whose coat eats loaves."""
import math, numpy as np
import world as W
from world import *
from cast import FLIP
K = WHO['tall']; WD = K['wide']; UP, FO, FAT, LS = 14.5, 17.0, 18, 1.1; PRIMED = set(); PANEL = {}; ARM = {}; Q = W.Q
def frame_of(lean, bob): return chain(T(0, -48 + bob), Rot(lean))                               # hip frame of folk()
def reach(p, lean, bob, back=False):
    """(shoulder angle, elbow angle) that put the palm on figure point p; the elbow hangs down"""
    q = np.linalg.inv(frame_of(lean, bob)) @ [p[0], p[1], 1]; x, y = q[0] - (1.5 if back else -.8) * WD, q[1] + 29.4; d = min(UP + FO - .15, max(4, math.hypot(x, y))); f = math.degrees(math.atan2(x, y))
    al = math.degrees(math.acos((UP * UP + d * d - FO * FO) / (2 * UP * d))); be = math.degrees(math.acos((FO * FO + d * d - UP * UP) / (2 * FO * d))); return f - al, -(al + be)
def width(fat): return 1 + .05 * fat                                                         # how much wider the coat is than an empty one
def torso(lean, bob, fat): return chain(frame_of(lean, bob), S(WD * width(fat), 1 + .012 * fat))   # coat frame: x -8..8, y -31 (collar)..0 (hip)..35 (hem)
def coat_c(a): return mix(K['top'], K['top2'], min(1, max(0, (a + 26) / 40)))
def _lump(y): c = mix(K['top'], K['top2'], min(1, max(0, (y + 26) / 40))); return lambda a, b: mix(mix(c, '#ffffff', .3), mix(c, '#1c1440', .3), min(1, max(0, (b + 5) / 10)))
LUMPS = ((-6.5, -3, 35), (4.5, 5, -25), (-4, 14, 10), (-7.6, -15, 70), (7, 17, 60), (-7.4, 24, -30), (1.6, 25, 15), (7.2, -4, 80))      # x, y in the coat frame, turn
def big(key, x, y, h=2.0, yaw=0, flip=False, fat=0, lumps=0, loafF=None, loafB=None, stick=None, loafT=None, flap=0, inner=None, over=None, z=0, turn=1, prime=True, **pose):
    """The tall man. fat 0..22, lumps 0..8 (loaf shapes under the cloth), loafF / loafB = loaves going in, loafT = loaf held in front of the arm (matrices in figure units), stick = loaf poking out of the coat, flap = how far the coat front swings open, turn = width of the figure while he spins round (1 .. .2), inner / over(F, coat frame, its x stretch) draw behind / on the front panel."""
    if prime and key not in PRIMED:                                                          # freeze the depths in the fattest pose, with a loaf half inside
        PRIMED.add(key); b = torso(0, 2, FAT); L = lambda dx, dy: chain(T(*(b @ [2 + dx, dy, 1])[:2]), Rot(-35)); _fig(key, False, FAT, 8, L(0, -18), L(0, -18), L(-2, -27), L(8, -20), 0, inner, over, {**pose, 'lean': 0, 'bob': 2, 'head': 0, 'armF': 0, 'elbF': -70, 'armB': 20, 'elbB': -20}); ks = PANEL[key]; m = max(Q.DEPTH[key, n] for n in ks); Q.DEPTH.update({(key, n): m + .25 * j for j, n in enumerate(ks[::-1])})
        a, e = ARM[key]; m = max(Q.DEPTH[key, n] for n in range(a, e)); Q.DEPTH[key, e] = m + 2.2                # the held loaf lies in front of the whole arm, the thumbs in front of the loaf
        Q.DEPTH[key, e + 2] = m + 5.2; Q.DEPTH[key, e + 1] = Q.DEPTH[key, PANEL[key][0] - 2] + 3.2
    F, hd = _fig(key, flip, fat, lumps, loafF, loafB, stick, loafT, flap, inner, over, pose); o = F.build(key, (x, y, z), h, yaw); o.scale.x = turn; return hd
def _fig(key, flip, fat, lumps, lF, lB, st, lT, flap, inner, over, pose):
    F = Fig(key); p = {**dict(lean=0, bob=2), **pose}; r = folk(F, 0, 0, 'tall', {**p, 'breath': fat}, 'real', flip); X = FLIP if flip else np.eye(3); b = X @ torso(p['lean'], p['bob'], fat); sx = WD * width(fat); hide = b @ [-1, -14, 1]
    for n, (lx, ly, a) in enumerate(LUMPS):
        s = ease(lumps - n); F.push = -1.6 - 9 * (1 - s); F.draw(M('q5l%d' % n, [(-7.4, .4), (-6, -3), (-2, -4), (3, -3.9), (6.4, -2.6), (7.6, .4), (6, 3.2), (1.6, 4), (-3.6, 3.8), (-6.4, 2.8)], _lump(ly), puff=5.4, rings=3, seed=n + 2), chain(b, T(lx, ly), S(1 / sx, 1), Rot(a), S(.35 + .6 * s)))
    F.push = 0; F.draw(M('q5in', [(1, -30.6), (4.4, -30.8), (6.9, -24), (7.4, -12), (6.8, -1), (1, -1)], '#241a35', puff=.1), b, decal=True)
    for l in (st, lB, lF): loaf(F, chain(X, l, S(LS)) if l is not None else chain(T(*hide[:2]), S(.02)))
    if inner: inner(F, b, sx)
    fo = lambda q: q * (1 - .55 * flap)
    PANEL[key] = list(range(F.n, F.n + 4))
    for n in range(4):                                                                       # the front panel: quilted like the coat, loaves go in behind it
        y = -31.5 + 7.2 * n; e = [3.6, 4.7, 5.2, 5.1, 4.7][n]; F.draw(M('q5fl%d%.2f' % (n, flap), [(-7.6, y), (-2, y - .8), (fo(e - .5), y), (fo(e + .4), y + 4), (fo(e), y + 8.8), (-2, y + 9.6), (-7.6, y + 8.8), (-8.3, y + 4)], lambda x, yy, y=y: mix(mix(coat_c(y), '#ffffff', .26), mix(coat_c(y), '#1c1440', .34), min(1, max(0, (yy - y) / 8.5))), puff=3.2, rings=2, seed=n + 6), b); F.draw(M('q5zi%d%.2f' % (n, flap), [(fo(e - 1.7), y + .2), (fo(e - .7), y + .1), (fo(e + .1), y + 4), (fo(e - .2), y + 7.2), (fo(e - 1.2), y + 7.2), (fo(e - .9), y + 4)], K['tech'], puff=.1), b, decal=True)
    if over: over(F, b, sx)
    a0 = F.n; hd = r['hand'](); ARM[key] = (a0, F.n); U = X @ frame_of(p['lean'], p['bob']); Bh = chain(U, T(1.5 * WD, -29.4), Rot(-p.get('armB', 0)), T(0, UP), Rot(p.get('elbB', 0)), T(0, FO))
    loaf(F, chain(X, lT, S(LS)) if lT is not None else chain(T(*hide[:2]), S(.02)))                 # held in front of the arm
    for g, m in ((lB is not None, Bh), (lT is not None, hd)): F.draw(M('q5th', [(-2, -2.6), (2, -2.8), (2.6, 0), (1.4, 2.6), (-1, 2.8), (-2.6, .4)], mix(K['skin'], '#ffffff', .14), puff=1.4), chain(m if g else T(*hide[:2]), S(1 if g else .02)))
    return F, hd
def waddle(key, x, y, h, dist, yaw=0, flip=False, fat=18, z=0, st=7.0, **k):
    """the fat walk: dist = metres walked so far; he rocks from side to side on his bird feet, a loaf sticks out of the coat"""
    ph = dist / (4 * st * h / 100); q = step(ph, st, 4, 3); ro = math.sin(2 * math.pi * ph); q.update(lean=3 + 7 * ro, head=-5 * ro + k.pop('look', 0), armF=-16 + 9 * ro, armB=26 + 9 * ro, elbF=-14, elbB=-24); q.update(k)
    b = torso(q['lean'], q['bob'], fat); a = -50 + q['lean']; c = b @ [6.4, -23, 1]; return big(key, x, y, h, yaw, flip, fat=fat, lumps=8, stick=chain(T(*c[:2]), Rot(a)), wob=1.2, ph=ph * 12.6, z=z, **q)
def hero(x, y, z, key='pigeon', **pose):
    """W.bird with the lid depth frozen from a shut eye: frozen from a half-open one, a lid that sinks later stays behind the iris. Lid never below .05 (the part would vanish)."""
    if key not in PRIMED:
        PRIMED.add(key); W._pigeon(Fig(key), 0, 0, 1, lid=.95)
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32))); return bird(x, y, z, key=key, **pose)
