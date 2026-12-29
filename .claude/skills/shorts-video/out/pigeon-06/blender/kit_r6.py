"""kit r6: the hero as judge. robe(F, o, s) = the judge's robe on the bird, wings through big sleeves; wham = gavel held by a wing tip; jbird = all in one"""
from world import *; import shot01 as S
BLK, LIME = '#23222c', '#c8ff3a'
RINGS = ((-.5, -3, 56, 46), (3, -3, 51, 41), (12, -3, 45, 35), (28, -3, 41.5, 30.5), (44, -2, 39.5, 28.5), (54, 2, 34.5, 26.5), (61, 9, 27, 23), (66, 15, 20.5, 19.5), (70, 17.5, 17.6, 17.6))
def robe(F, o, s=.5, wings=None, puff=1.0, seed=4, t=0, h=0):
    """o = out of pigeon(..., pitch, roll). Loft round body, tail, collar; folds grow towards the hem, pooled on the floor. wings = same tuple as pigeon(); h = how high he floats (hem hangs free)"""
    K = Sc(s); B = o['body']; N = 28; rnd = np.random.RandomState(seed); ph = rnd.uniform(-.25, .25, (len(RINGS), N))
    def P(i, a, off=0):
        z, cx, rx, ry = RINGS[i]; f = max(0, 1 - z / 58); w = 1 + f * (.085 * math.sin(7 * a + 1.1) + .03 * math.sin(3 * a + 2 * t)); p = A3((cx + (rx * w + off) * math.cos(a), (ry * w * puff + off) * math.sin(a), z))
        k = ease(z / 40); return ap(K, p) * (1 - k) + ap(B, p - [0, 0, 40]) * k
    V = [P(i, 2 * math.pi * (j + .5 * (i % 2)) / N, .55 * ph[i, j]) for i in range(len(RINGS)) for j in range(N)]; T_ = []
    for i in range(len(RINGS) - 1):
        for j in range(N): a, b = i * N + j, i * N + (j + 1) % N; T_ += [(a, b, a + N), (b, b + N, a + N)] if i % 2 == 0 else [(a, b, b + N), (a, b + N, a + N)]
    F.add(V, T_, BLK, seed=seed)
    for q in (1, -1):                                                       # lime lining down the front, a white bib at the throat
        V, T_ = [], []; n = len(RINGS)
        for i in range(n): c = q * (.05 + .05 * max(0, 1 - RINGS[i][0] / 70)); V += [P(i, c - .055, 1.5), P(i, c + .055, 1.5)]
        for i in range(n - 1): a = 2 * i; T_ += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
        F.add(V, T_, LIME, seed=5); F.tube([ap(B, (33.5, 1.5 * q, 29)), ap(B, (36.8, 5.5 * q, 19)), ap(B, (38.5, 6.5 * q, 9))], (3.0 * s, 5.0 * s, 6.0 * s), '#ffffff', 7, .3, side=(1, 0, 0), lump=.03, seed=6)
    F.tube([P(8, 2 * math.pi * j / 20, .9) for j in range(21)], 1.7 * s, '#ffffff', 6, lump=.06, seed=7, side=(0, 0, 1), ends=False)
    if wings:
        for i, q in enumerate((1, -1)):
            r0, r1, r2 = wing(wings[i], q); d = unit(r1 - r0); b = A3((-9, 0, -1.5)); up = np.cross(d, (1, 0, 0))
            c = [r0 - d * 6 + b * .5, r0 + d * 8 + b, r0 + d * 21 + b * 1.2, r1 + d * 5 + b * 1.35]; F.tube(c, (13, 15, 18.5, 23), BLK, 12, .46, B, seed=8 + i, side=up, lump=.05, ends=False)
            F.tube([c[-1] - d * 2.5, c[-1] + d * 1.2], (23.2, 24.2), LIME, 12, .48, B, seed=10 + i, side=up, lump=.02, ends=False)
def wing(deg, q):
    """root, elbow, tip of a spread wing, in body units (same sums as pigeon())"""
    a = math.radians(deg); a2 = a * .55 + math.radians(4); r0 = A3((9, 14 * q, 8)); r1 = r0 + 30 * A3((.10, q * math.cos(a), math.sin(a))); return r0, r1, r1 + 36 * A3((-.22, q * math.cos(a2), math.sin(a2)))
def wham(F, o, deg, q=-1, tilt=60, k=.62, back=0):
    """gavel held by the wing tip: tilt = degrees the handle stands above level, leaning out sideways; three feathers wrap round the handle"""
    B = o['body']; r0, r1, r2 = wing(deg, q); u = r1 + (r2 - r1) * .86; p = ap(B, u + [2.5, 0, 0]); sc = np.linalg.norm(B[:3, 0])
    M = Tr(*p) @ Rz(90 * q) @ Rx(0) @ Ry(-tilt) @ Rx(90 + back) @ Sc(k * sc / .5); hammer(F, M @ Tr(-5, 0, 0))
    for j in range(3): F.tube([ap(M, (-2.5 + 3 * j, -2.6, -2.2)), ap(M, (-2 + 3 * j, .3, 2.8)), ap(M, (-1.5 + 3 * j, 2.9, -.6))], (1.7 * sc / .5 * k, 1.9 * sc / .5 * k, 1.1 * sc / .5 * k), ('#454e68', '#5d6884', '#7d87a3')[j], 7, .6, seed=j)
    return M
def jbird(F, t, s=.54, wings=(-48, 30), ham=1, tilt=70, **k):
    """hero in the robe with the hammer in his right wing"""
    o = hero(F, s, wings=wings, **k); robe(F, o, s, wings, t=t); ham and wham(F, o, wings[1], -1, tilt); return o
def bangarm(q):
    """q 0 = hammer up .. 1 = on the desk: (right wing angle, handle tilt)"""
    return 52 - 82 * q, 95 - 95 * q
def kwings(t, f=9, up=1.0):
    """flapping wings (angle, angle); up 0..1 = how much"""
    a = 12 + 52 * math.sin(2 * math.pi * f * t); return (a * up + 5, a * up + 5)
def loaves(at, n=5, seed=3):
    """small heap of loaves on a flat place at = (x, y, z) m"""
    def g(F):
        q = np.random.RandomState(seed)
        for i in range(n): r = 0 if i < 3 else 1; loaf(F, Tr((i % 3 - 1 + .5 * r) * 10, q.uniform(-2, 2), 4.4 + 7.6 * r) @ Rz(90 + q.uniform(-9, 9)))
    put('loaves', g, *at)
def judgebird(t, y, s=.56, z=1.58, yaw=-90, x=0, q=0, wl=-50, ham=1, st=.05, name='jhero', **k):
    """hero on the desk in the robe. q = hammer: 0 up .. 1 down"""
    a, b = bangarm(q); put(name, lambda F: jbird(F, t, s, (wl, a), ham, b, st=st, **k), x, y, z, yaw)
KX, WX = (-.20, .98, 1.22), (.20, 1.10, 1.22)
def kevin(t, X, yaw, **k): x, y, z = X; put('kevin', lambda F: hero(F, .5, chain=True, puff=1.12, **(dict(st=.045) | k)), x, y, z, yaw, cast=KEVIN)
def wife(t, X, yaw, s=.44, **k):
    x, y, z = X
    def g(F): o = hero(F, s, **(dict(st=.045, lid=.2) | k)); bow(F, o['head'])
    put('wife', g, x, y, z, yaw, cast=WIFE)
def jblock(): put('blk', lambda F: block(F, (0, 0, 0)), -.43, S.JY + .08, 1.58)
def rays(p, k, t, r=1.0, n=14, yaw=-90, col='#ffd45a'):
    """gold sunburst behind the new judge: p = centre in m, k 0..1 grows, turns slowly"""
    if k < .02: return
    def g(F):
        for i in range(n):
            a = 2 * math.pi * (i + .35 * t) / n; l = r * 100 * k * (1 if i % 2 else .72); d = A3((0, math.cos(a), math.sin(a))); e = A3((0, -math.sin(a), math.cos(a))); w = .13 if i % 2 else .09
            F.add([d * 16, d * l + e * l * w, d * l - e * l * w], [(0, 1, 2), (0, 2, 1)], col, 'glow')
    put('rays', g, *p, yaw)
KIT_BR = dict(ln=17, le=11, r=8.6, hs=1.62, nk=8, lr=2.9); KIT_COL = dict(col='#f2a04a', c2='#fff4e2', iris='#58c23a')
def kitten(F, p=None, M=None, **k):
    """tiny ginger kitten: the cat with a big head. p = kpose() / dogpose('cat'), M = extra matrix"""
    b, d = claybody.BR['cat'], claybody.DOG['cat']; b0, d0 = dict(b), dict(d); b.update(KIT_BR); d.update(KIT_COL); m = F.M; F.M = m if M is None else m @ M
    try:
        o = cat(F, p(b) if callable(p) else p or dogpose('cat', 'sit'), **k)
        if k.get('lid', 0) < .45:                                          # huge baby eyes with a light in them
            for q in (1, -1):
                F.eyeball((1.25, 2.95 * q, 1.25), 1.95, (1, .16 * q, .03), '#4fc24a', o['head'], ir=.84, pr=.62)
                F.blob((3.02, 2.95 * q + .85, 2.0), (.30, .46, .46), '#ffffff', 2, 0, o['head'], mat='glow'); F.tube([(1.5 , (2.95 + 1.9 * math.sin(a)) * q, 1.25 + 1.95 * math.cos(a)) for a in np.linspace(-1.2, 1.5, 7)], .26, '#3a2212', 6, M=o['head'], lump=0, mat='horn')
    finally: b.clear(); b.update(b0); d.clear(); d.update(d0); F.M = m
    return o
def dangle(t):
    """held under the arms: body hangs straight down, legs swing a little"""
    w = 1.6 * wave(t, 1.8); return dict(z=0, x=0, pitch=-80, neck=78, nod=0, tail=.1, squash=1, feet=[[13, 6.5, 3 + w], [13, -6.5, 3 - w], [6 + w, 5, -24], [6 - w, -5, -24]])
