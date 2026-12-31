"""helpers of agent r2 (shots 10 to 17): chili, flame, nuts, a wing that can point and touch, big pupils, moon and stars"""
from world import *
from clay import _HC
G9, D9, D29 = '#8f9bb8', '#5d6884', '#454e68'
def rnd(i): return np.random.RandomState(int(i))
def hop(u): return 0 if u <= 0 or u >= 1 else 4 * u * (1 - u)
def lag(t, t0, f=3, d=5): return 0 if t < t0 else math.exp(-d * (t - t0)) * math.sin(2 * math.pi * f * (t - t0))       # settle wobble after a hit
def pop(t, t0, d=.16): u = clamp((t - t0) / d); return 0 if t <= t0 else ease(u) * (1 + .22 * math.sin(math.pi * u)) + .06 * lag(t, t0 + d, 4, 7)
# ------------------------------------------------------------------ food
CH = np.array([(0, -8.6, .6), (0, -6.4, 0), (0, -2.4, -.55), (0, 2.0, -.35), (0, 6.0, .9), (0, 9.4, 3.0)]); CR = (1.35, 2.05, 2.0, 1.65, 1.05, .12)
def chili(F, M=None, k=1.0, cut=None, stem=1, seed=1):
    """fat red chili along y, stem at -y, tip bends up at +y, 20 long. cut = (y0, y1): only this piece, seeds show on the cut"""
    m = seg(M) @ Sc(k); P, R_ = CH, np.array(CR); y0, y1 = cut or (-99, 99); ys = [y for y in P[:, 1] if y0 < y < y1]; ys = ([y0] if y0 > -9 else []) + ys + ([y1] if y1 < 9.4 else []); at = lambda y: A3([np.interp(y, P[:, 1], P[:, i]) for i in range(3)]); r_ = lambda y: float(np.interp(y, P[:, 1], R_))
    yy = sorted(set([*np.linspace(ys[0], ys[-1], 11)])); F.tube([at(y) for y in yy], [r_(y) for y in yy], '#e0121c', 18, M=m, lump=.02, seed=seed, mat='horn', ends=False, side=(1, 0, 0))
    for y, s, on in ((ys[0], -1, y0 > -9), (ys[-1], 1, y1 < 9.4)):
        if on: c = at(y) + [0, .06 * s, 0]; F.blob(c, (r_(y) * .93, .18, r_(y) * .93), '#ffb59a', 2, .02, m); [F.blob(c + [r_(y) * .5 * math.cos(a), .2 * s, r_(y) * .5 * math.sin(a)], (.30, .16, .38), '#fff2c4', 1, .02, m) for a in (.3, 1.6, 2.9, 4.1, 5.3)]
    if stem and y0 <= -9: a = at(-8.6); F.tube([a + [0, .9, 0], a, a - [0, .8, 0]], (1.9, 1.75, .8), '#3f9a38', 8, M=m, lump=.08, seed=3, side=(1, 0, 0)); F.tube([a, a + [0, -2.4, .8], a + [0, -4.0, 2.4]], (.55, .5, .6), '#4fae3a', 7, M=m, lump=.04)
FL = (np.array([1, .06, .0]) * .35, np.array([1, .24, .004]) * .42, np.array([1, .62, .08]) * .45)       # linear, for the glow material: red, orange, yellow
RAMP = np.array([(1, .74, .20), (1, .50, .04), (1, .20, .004), (.85, .055, .0), (.60, .015, .0)]) * .42
def flame(F, M, t, k=1.0, seed=1):
    """fire out of a beak along +x of M (cm): one fat body and loose licking tongues, yellow at the beak, orange, red at the tips"""
    if k < .03: return
    i0 = len(F.P); l = 21 * k; F.tube([(0, 0, 0), (l * .16, 0, 0), (l * .34, .3 * math.sin(t * 31), .2), (l * .52, .5 * math.sin(t * 29), .5), (l * .68, .8 * math.sin(t * 23), 1.0), (l * .84, 1.2 * math.sin(t * 25), 2.0)], (.8 * k, 2.7 * k, 4.2 * k, 4.6 * k, 3.4 * k, 1.2 * k), '#ffffff', 18, .9, M, seed=2, lump=.03, mat='glow')
    for i in range(13):
        q = rnd(seed * 97 + i); a = 2.4 * i + .8 * q.rand(); u = (t * q.uniform(3.0, 5.0) + q.rand()) % 1; b = (3.6 + .8 * q.rand()) * k; L_ = l * (.62 + .50 * u + .10 * math.sin(t * 33 + i)); w = math.sin(math.pi * min(1, .25 + .8 * (1 - u))); c_, s_ = math.cos(a), math.sin(a)
        F.tube([(L_ * .30, b * .55 * c_, b * .55 * s_), (L_ * .55, b * .92 * c_, b * .92 * s_ + .2), (L_ * .78, b * 1.12 * c_, b * 1.12 * s_ + .9), (L_ * .95, b * 1.2 * c_ + .7 * math.sin(t * 27 + i), b * 1.2 * s_ + 2.0), (L_ * 1.10, b * 1.25 * c_ + 1.2 * math.sin(t * 27 + i), b * 1.25 * s_ + 3.6)], (1.2 * k, 2.1 * k, 1.7 * k * w, 1.0 * k * w, .06), '#ffffff', 9, .9, M, seed=i, lump=.03, mat='glow')
    for j in range(i0, len(F.P)):
        v, t_, c, m, r = F.P[j]; x = np.clip(r[:, 0] / l * 3.6 + .30 * noise(r, .55, 4) + .35, 0, 3.999); n = x.astype(int); f = (x - n)[:, None]; F.P[j] = (v, t_, RAMP[n] * (1 - f) + RAMP[n + 1] * f, m, r)
def peanut(F, M=None, k=1.0, seed=1, col='#d9a45c'):
    """peanut in its shell, along z, 9 high"""
    m = seg(M) @ Sc(k); F.tube([(0, 0, -4.2), (0, 0, -2.4), (0, .1, 0), (0, 0, 2.3), (0, 0, 3.9)], (1.5, 2.45, 1.65, 2.15, 1.2), col, 12, M=m, seed=seed, lump=.05)
    for a in np.linspace(0, 2 * math.pi, 8)[:-1]: F.tube([(r * math.cos(a), r * math.sin(a), z) for r, z in ((1.55, -4.2), (2.5, -2.4), (1.72, 0), (2.2, 2.3), (1.25, 3.9))], .20, mix(col, '#6b3f16', .45), 5, M=m, lump=.2, seed=seed)
    for z, r in ((-3.4, 2.05), (-2, 2.42), (-.9, 2.1), (1.2, 1.98), (2.6, 2.05)): ring(F, (0, 0, z), r + .02, .13, mix(col, '#6b3f16', .35), 'z', m, n=14)
def walnut(F, M=None, k=1.0, seed=1):
    """walnut in its shell, r about 5, seam all round (plane y = 0), point up"""
    key = ('wal', seed)
    if key not in _HC:
        v, t = ico(5); n1, n2 = noise(v * (1, 1, .55) + seed, 7.5, 2), noise(v * (1, 1, .6) + 3 * seed, 13, 5); g = np.exp(-(n1 / .16) ** 2) + .45 * np.exp(-(n2 / .16) ** 2); y = np.abs(v[:, 1]); sm_ = np.exp(-(y / .055) ** 2); g = g * (1 - np.exp(-(y / .11) ** 2))
        w = 1 - .042 * g + .075 * sm_ - .03 * np.exp(-((y - .13) / .05) ** 2) + .13 * np.clip(v[:, 2], 0, 1) ** 14; c = lerp(tone('#d0995c', '#7a4a20', .95 * np.clip(g, 0, 1)), L('#e2b478'), .7 * sm_); _HC[key] = (v * w[:, None] * (5.2, 4.8, 5.4), t, c * (1 + .10 * noise(v, 3, 8))[:, None])
    v, t, c = _HC[key]; F.add(v, t, c, 'skin', seg(M) @ Sc(k))
# ------------------------------------------------------------------ the bird
def eyes(F, HM, pup=.6, gaze=(0, 0), only=None, iris='#ff7a12', k=1.0, r=.3445):
    """bigger pupils: a new eyeball just over the old one; k > 1 = the eyes pop out; r .357 when the gaze is not the same as in hero()"""
    for s in ((1, -1) if only is None else (only,)): F.eyeball((.50 + .10 * (k - 1), s * (.60 + .16 * (k - 1)), .16 + .10 * (k - 1)), r * k, (.62 + .1 * gaze[0] * s, s * .80 + .28 * gaze[0], .30 * gaze[1]), iris, HM, ir=.80, pr=pup, white='#f3e6d8')
def unwing(F, i0, i, legs=True):
    """takes folded wing i (0 = his left, 1 = right) away again; i0 = len(F.P) before pigeon()"""
    a = i0 + (10 if legs else 0) + 7 + 4 * i
    for j in range(a, a + 4): v, t, c, m, r = F.P[j]; F.P[j] = (v[:3] * 0 + v.mean(0), np.array([[0, 1, 2]]), c[:3], m, r[:3])
def blade(F, M, a, b, nrm, w, col, seed=1, bend=0):
    """flat feather a -> b, flat side looks along nrm"""
    a, b = A3(a), A3(b); d = b - a; n = unit(A3(nrm)); F.tube([a, a + d * .4 + n * bend * .8, a + d * .78 + n * bend, b], (w * .62, w, w * .95, w * .30), col, 8, .24, M, side=n, seed=seed, lump=.04)
def arm(F, o, sg, to, fan=None, pole=(-.5, .7, -.6), l=(27, 27), nrm=(1, 0, 0), sleeve=1, w=3.9, S=.5):
    """a wing that reaches: sg 1 = his left, -1 right. `to` = wrist in cm of the Fig (o = what pigeon() returned). fan = feather tips (cm) that spread from the wrist, flat side along nrm. Returns the wrist"""
    B = o['body']; I = np.linalg.inv(B); r0 = A3((8, 15 * sg, 7)); wr = ap(I, A3(to)); el, wr = ik(r0, wr, l[0], l[1], (pole[0], pole[1] * sg, pole[2])); n = unit(I[:3, :3] @ A3(nrm)); F.tube([r0 - [6, 0, 1], r0, (r0 + el) / 2, el], (5, 7.2, 6.4, 5.0), D9, 9, M=B, seed=4); F.tube([el, (el + wr) / 2, wr], (5.0, 4.4, 3.2), D9, 9, M=B, seed=5)
    if sleeve:
        for j in range(8):
            u = j / 7; b0 = r0 + (el - r0) * u * 2 if u < .5 else el + (wr - el) * (u * 2 - 1); d = unit(wr - el); dn = unit(A3((-.45, .12 * sg, -1)) + d * .3 * u - unit(el - r0) * .25 * (1 - u)); blade(F, B, b0, b0 + dn * (25 - 9 * u), np.cross(dn, d), 4.5, (D29, D9, mix(D9, '#ffffff', .12))[j % 3], j)
    for j, tip in enumerate(fan or ()): p = ap(I, A3(tip)); blade(F, B, wr + n * (.35 * j), p + n * (.35 * j), n, w, (D9, mix(D9, '#ffffff', .15), D29, mix(D9, '#ffffff', .08))[j % 4], j + 20, 1.0)
    return ap(B, wr)
def spin_tie(F, o, a=0, col=RED, k=1.0, up=0): c = Tr(_chest(0, 17) + 5.4, 0, 17) @ Ry(-24); bowtie(F, dict(body=o['body'] @ c @ Tr(4.2 * min(1, a / 60), 0, up) @ Rx(a) @ np.linalg.inv(c)), col, k)
from props7 import _chest
# ------------------------------------------------------------------ light and night
def lamp(name, p, e, col, size=.3, at=None):
    """light that stays (call it from props=)"""
    ld = bpy.data.lights.new(name, 'AREA' if at else 'POINT'); ld.energy = e; ld.color = col
    if at: ld.size = size
    else: ld.shadow_soft_size = size
    l = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(l); l.location = p
    if at: l.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    return l
from mathutils import Vector
def moon(x, y, z, r=1.0): put('moon', lambda F: F.blob((0, 0, 0), (r * 100, r * 100, r * 100), lambda v: tone('#fff0c4', '#c9b27c', .75 * ss(.12, .5, noise(v + 1, 8.5, 6))) * .26, 5, 0, mat='glow'), x, y, z)
def stars_(t, n=60, y=60, w=26, z=(6, 60), seed=5):
    def f(F):
        for i in range(n): q = rnd(seed * 100 + i); r = q.uniform(4, 13) * (.75 + .35 * math.sin(t * q.uniform(2, 6) + 9 * q.rand())); F.blob((0, q.uniform(-w, w) * 100, q.uniform(*z) * 100), (r, r, r), '#fff4d8', 1, 0, mat='glow')
    put('stars', f, 0, y, 0, -90)
def bow9(F, M, k=1.0, col='#ff4f9a'):
    """little ribbon bow, faces +x"""
    m = seg(M) @ Sc(k); [F.tube([(0, .6 * s, 0), (.5, 3.4 * s, 1.0), (.3, 5.8 * s, 1.5)], (1.2, 2.7, 2.9), col, 9, .5, m, seed=3, lump=.04, side=(1, 0, 0)) for s in (1, -1)]; [F.tube([(-.2, .5 * s, -.6), (0, 2.0 * s, -3.2), (.2, 3.0 * s, -5.6)], (.7, 1.0, 1.2), mix(col, '#000000', .12), 7, .3, m, seed=4, lump=.03, side=(1, 0, 0)) for s in (1, -1)]; F.blob((.8, 0, 0), (1.3, 1.4, 1.5), mix(col, '#000000', .2), 2, .02, m)
def miss_plank(F, M=None, k=.85):
    """the wooden match, dressed for the date: pink bow on one corner of her head, a string of pearls"""
    m = seg(M) @ Sc(k); plank(F, m); F.blob((0, 4.6, 49.5), (2.25, 2.25, 2.0), '#c98f52', 2, .03, m); bow9(F, m @ Tr(2.6, 12.5, 39.5) @ Rx(-18), 1.25)
    for i in range(13): y = -15 + 2.5 * i; F.blob((3.0 + .2 * (i % 2), y, 6.2 + .021 * y * y), (1.15, 1.15, 1.15), '#fffaf2', 2, .01, m, seed=i, mat='horn')
def ridge(F, w=420, n=8):
    """top of a tiled roof: the ridge runs along y at z 0 (its cap is 0 high), tiles fall towards +x"""
    F.add([(-4, -w / 2, -12.5), (-4, w / 2, -12.5), (6 + 21 * n, w / 2, -12.5 - 7.2 * n * 2.08), (6 + 21 * n, -w / 2, -12.5 - 7.2 * n * 2.08)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)], '#2e1512', 'clay')
    for r in range(n):
        for c in range(int(w / 20)): y = -w / 2 + 10 + 20 * c + (r % 2) * 10; x0, z0 = 6 + 21 * r, -7 - 15 * r; F.tube([(x0 - 6, y, z0 + 5.2), (x0 + 22, y, z0 - 13.0)], (9.2, 10.2), ('#7d3a30', '#6c3029', '#8a4436', '#74362d')[(c * 5 + r * 3) % 4], 9, .5, seed=c + 7 * r, side=(.6, 0, .8), lump=.03)
    for c in range(int(w / 26)): y = -w / 2 + 13 + 26 * c; F.tube([(0, y - 13.5, -6.8), (0, y + 11, -7.4)], (8.0, 6.9), ('#8f4a3a', '#81402f')[c % 2], 12, seed=c, lump=.03, side=(1, 0, 0), ends=False)
def garland(F, t, a, b, sag=22, n=9):
    """string of warm bulbs from a to b (cm)"""
    a, b = A3(a), A3(b); p = lambda u: a + (b - a) * u - A3((0, 0, sag * 4 * u * (1 - u))); F.tube([p(u) for u in np.linspace(0, 1, 15)], .35, '#1a1a20', 5, lump=0)
    for i in range(n): c = p((i + .5) / n); F.tube([c, c - [0, 0, 1.8]], .8, '#1a1a20', 7, lump=0); F.blob(c - [0, 0, 4.0], (1.7, 1.7, 2.3), np.array([1, .52, .14]) * (.80 + .10 * math.sin(3 * t + 2 * i)), 2, 0, mat='glow')
def bistro(F, col='#c8283a', wood='#2c2a33', w=15, seat=46.8, high=86):
    """little street cafe chair, faces +x, round seat top at z seat, back at -x"""
    F.tube([(0, 0, seat - 3.4), (0, 0, seat - 1.0), (0, 0, seat)], (w * .97, w, w * .94), col, 22, lump=.0, seed=3, ends=False); ring(F, (0, 0, seat - 3.6), w * .95, 1.0, wood, 'z', n=26)
    for x, y in ((9, 10), (9, -10), (-10, 10), (-10, -10)): F.tube([(x, y, seat - 3), (x * 1.35, y * 1.3, 0)], (1.3, 1.0), wood, 8, lump=0, mat='horn')
    F.tube([(-10, 11, seat - 3), (-15, 13, seat + 14), (-18, 11, high - 8), (-19, 0, high), (-18, -11, high - 8), (-15, -13, seat + 14), (-10, -11, seat - 3)], 1.3, wood, 8, lump=0, mat='horn', side=(1, 0, 0)); [F.tube([(-12 - .1 * (z - seat), -12.4, z), (-14 - .1 * (z - seat), 0, z), (-12 - .1 * (z - seat), 12.4, z)], 2.4, col, 8, .35, side=(1, 0, 0), lump=0) for z in (seat + 12, seat + 20, seat + 28)]
def heart2(F, M=None, r=8, col=RED, fat=.42):
    """smooth pillow heart, faces +x, r = half its width (17)"""
    if 'h2' not in _HC:
        n, V, T_ = 48, [], []; a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; Y = np.sin(a) ** 3; Z = (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16 + .12; K_ = [1, .97, .88, .74, .55, .32, .12]
        for s in (1, -1):
            o = len(V); V += [(s * (1 - q ** 2.6) ** .5, q * y, q * z + .06 * (1 - q)) for q in K_ for y, z in zip(Y, Z)]; V.append((s, 0, .06)); c = len(V) - 1
            for g in range(len(K_) - 1): T_ += [t for i in range(n) for j in [(i + 1) % n] for t in ((o + g * n + i, o + g * n + j, o + (g + 1) * n + i), (o + g * n + j, o + (g + 1) * n + j, o + (g + 1) * n + i))]
            T_ += [(o + (len(K_) - 1) * n + i, o + (len(K_) - 1) * n + (i + 1) % n, c) for i in range(n)]
        _HC['h2'] = np.array(V, float), np.array(T_)
    v, t = _HC['h2']; F.add(v * (r * fat, r, r), t, col, 'horn', seg(M))
