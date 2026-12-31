"""helpers of build agent r5 (shots 34 to 41)"""
from world import *
def loc(p, at, yaw, s=1.0):
    """world point (m) -> cm in the space of a figure put at `at` (x, y, z) with yaw, before its own scale s"""
    return tuple(ap(np.linalg.inv(Tr(*at) @ Rz(yaw) @ Sc(.01 * s)), A3(p)))
def glo(M, at, yaw):
    """matrix in a figure's cm space (hold, face, head ...) -> world position in m"""
    return ap(Tr(*at) @ Rz(yaw) @ Sc(.01), M[:3, 3] if np.ndim(M) == 2 else M)
def frame3(p, z, x):
    """matrix at p (m) in cm units: z axis along z, x as near as can be to x. for put(..., 0, 0, 0): F.M = this"""
    m = basis((0, 0, 0), z, x); m[:3, 3] = A3(p) * 100; return m
def legs(F, s, B, feet, n=((0, 0, 1), (0, 0, 1)), toe=((1, 0, 0), (1, 0, 0)), col='#e8697a'):
    """the pigeon's legs, drawn by hand: foot i at feet[i] (his units, sole), sole looks to -n[i], toes go along toe[i]. use with pigeon(legs=False)"""
    K = Sc(s); I = np.linalg.inv(K) @ B
    for i, f in enumerate(feet):
        q = 1 if i == 0 else -1; h = ap(I, (0, 8 * q, -15)); nn = unit(n[i]); f = A3(f); l_ = max(16.5, np.linalg.norm(f + nn * 2 - h) / 1.94); k, f2 = ik(h, f + nn * 2.0, l_, l_, (-1, 0, .3) if nn[2] > .8 else (.2, .15 * q, 1)); F.tube([h, k, f2], (4.2, 2.8, 2.4), col, 7, M=K, seed=i)
        a_ = unit(A3(toe[i]) - nn * (A3(toe[i]) @ nn)); b_ = np.cross(nn, a_)
        for a, l in ((-32, 12), (0, 14), (32, 12), (180, 7)): a = math.radians(a); d = a_ * math.cos(a) + b_ * math.sin(a); F.tube([f2, f2 + d * l * .6 - nn * .1, f2 + d * l - nn * .8], (2.1, 1.8, 1.0), col, 6, M=K, seed=i, lump=.08)
def lemon(F, M, r=6): i = len(F.P); orange(F, (0, 0, 0), r, M); dye(F, i, (1.0, 1.75, 2.2), i + 1); dye(F, i + 2, (1.0, 1.75, .9))
def spot(p, e=6, r=.12, col=(1, .8, .55)):
    """small warm lamp at p (m)"""
    ld = bpy.data.lights.new('spot5', 'POINT'); ld.energy = e; ld.shadow_soft_size = r; ld.color = col; o = bpy.data.objects.new('spot5', ld); bpy.context.scene.collection.objects.link(o); o.location = p; return o
def salad(F, r=25, seed=3, dz=0):
    """his plate: gold rim, a loose ring of curly lettuce, lemon slices, little tomatoes; free in the middle. top z 1.5"""
    dish(F, (0, 0, dz), r); q = np.random.RandomState(seed)
    for i in range(11):
        a = 2 * math.pi * i / 11 + q.uniform(-.12, .12); m = Tr(r * .60 * math.cos(a), r * .60 * math.sin(a), dz + 1.6 + .5 * (i % 2)) @ Rz(math.degrees(a)) @ Ry(-q.uniform(12, 30)); leaf(F, m, r * q.uniform(.50, .66), r * q.uniform(.24, .30), i)
    for i in range(4): a = .5 + 1.62 * i; F.blob((r * .74 * math.cos(a), r * .74 * math.sin(a), dz + 5.0), (2.6, 2.6, 2.5), '#e8261c', 3, .01, seed=i, mat='horn'); F.blob((r * .74 * math.cos(a), r * .74 * math.sin(a), dz + 7.4), (.9, .9, .3), '#2f8a3a', 1, .1, seed=i)
def leaf(F, M, l, w, seed=1):
    """one curly lettuce leaf from 0 along +x"""
    q = np.random.RandomState(seed); n, k = 9, 9; V = []; C = []
    for i in range(n):
        u = i / (n - 1); ww = w * math.sin(math.pi * min(.93, .16 + .80 * u)) ** .7
        for j in range(k): v = 2 * j / (k - 1) - 1; e = abs(v) ** 2 + max(0, u - .7) * 2; V.append((l * u * (1 - .10 * v * v), ww * v, l * .34 * u * u + w * .22 * v * v + e * w * .16 * math.sin(i * 2.4 + j * 2.1 + seed))); C.append(lerp(L('#e9f5b8')[None], L('#5fbf34'), np.array([min(1, .25 * u + .9 * abs(v) ** .8 + .25 * u)]))[0])
    T_ = [t for i in range(n - 1) for j in range(k - 1) for a in [i * k + j] for t in ((a, a + k, a + 1), (a + 1, a + k, a + k + 1))]; F.add(V, T_, np.array(C), 'clay', M, seed=seed, jit=.05)
def sparks(t, p, n=16, seed=1, d=(0, 0, 1), v=1.6, life=.42, k=1.0, fl=TOP, col=('#ffe9a0', '#ffb52e', '#ff7a1e')):
    """loose sparks from p (m), t = seconds since the hit"""
    if not 0 <= t < life * 1.3: return
    def f(F):
        for i in range(n):
            q = np.random.RandomState(seed * 100 + i); u = t / (life * q.uniform(.55, 1.25))
            if u >= 1: continue
            a = unit(A3(d) * q.uniform(.2, .9) + q.normal(0, .75, 3)); vv = v * q.uniform(.4, 1.3); w = lambda x: A3(p) * 100 + 100 * (a * vv * x * (1 - .8 * x) - A3((0, 0, 3.2)) * x * x); e = w(t); b = w(max(0, t - .035)); e[2] = max(e[2], fl * 100 + .4); b[2] = max(b[2], fl * 100 + .4); r = k * q.uniform(.35, .85) * (1 - u ** 2) * min(1, .35 + t * 12)
            F.tube([b, (b + e) / 2, e], (.15 * r, .7 * r, r), col[i % 3], 5, lump=0, mat='glow')
    put('sparks%d' % seed, f, 0, 0)
def damp(t, f=9, d=6): return math.sin(2 * math.pi * f * t) * math.exp(-d * t) if t > 0 else 0
def track(t, *k):
    """smooth path through (time, value) pairs, eased between them; values numbers or tuples"""
    if t <= k[0][0]: return A3(k[0][1]) if np.ndim(k[0][1]) else k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: u = ease((t - a) / (b - a)); return A3(x) * (1 - u) + A3(y) * u if np.ndim(x) else x * (1 - u) + y * u
    return A3(k[-1][1]) if np.ndim(k[-1][1]) else k[-1][1]
def bib5(F, o):
    """bib() without its second skin in the same plane (that one gives black flicker)"""
    i = len(F.P); bib(F, o); del F.P[i + 1]
def nowing(F, i0, i):
    """takes folded wing i (0 left, 1 right) off a pigeon(legs=False, wings=None) drawn since part i0"""
    a = i0 + 7 + 4 * i; del F.P[a:a + 4]
def arm(F, s, B, i, tip, curl=0, up=(-.3, 0, -1), fan=1.0, point=1):
    """a wing used like an arm: from shoulder i to `tip` (cm in the figure, after s). point=1: one long feather pokes, 0: three feathers side by side hold something. curl deg turns the feathers' flat side"""
    q = 1 if i == 0 else -1; K = Sc(s); I = np.linalg.inv(B); g = ap(I @ K, A3(tip) / s) if False else ap(I, A3(tip)); g = g; r0 = A3((10, 13.5 * q, 9)); D = g - r0; L_ = np.linalg.norm(D); fl = 17; w_ = g - unit(D) * fl; ln = max(22, np.linalg.norm(w_ - r0) / 1.9); el, w = ik(r0, w_, ln, ln, (-.4, .75 * q, -.55)); d_ = unit(g - w); c, c2 = '#5d6884', '#454e68'
    F.tube([r0, (r0 + el) / 2, el], (7.0, 6.6, 5.6), c, 8, .85, B, seed=4); F.tube([el, (el + w) / 2, w], (5.6, 5.0, 3.6), c, 8, .85, B, seed=5)
    for j in range(8):
        u = j / 7; b0 = r0 + (el - r0) * (.25 + 1.5 * u) if u < .5 else el + (w - el) * (2 * u - 1) * .9; dn = unit(A3(up) + d_ * .55 * u); l = 20 + 6 * u; e = b0 + dn * l * fan; F.tube([b0, (b0 + e) / 2, e], (3.8, 4.6, 1.8), (c2, c, mix(c, '#ffffff', .15))[j % 3], 7, .34, B, seed=j, side=unit(np.cross(dn, d_) + 1e-6))
    sd = unit(np.cross(d_, (0, 0, 1)) + A3((0, 0, 1e-6))); sd = unit((Rx(0)[:3, :3] @ sd) * math.cos(math.radians(curl)) + np.cross(d_, sd) * math.sin(math.radians(curl)))
    for j, (o, l, r) in enumerate(((0, 1.0, 3.0), (-1, .62, 2.8), (1, .52, 2.6)) if point else ((0, 1.0, 3.0), (-1, .92, 2.8), (1, .92, 2.8))): a = w - d_ * 2 + sd * o * 2.4; b = w + d_ * fl * l + sd * o * (4.0 if point else 3.4); F.tube([a, (a + b) / 2, b - d_ * 1.2], (3.0, r, .9), (c, c2, c2)[j], 7, .42, B, seed=j, side=unit(np.cross(d_, sd)))
def cousin(F, M=None, w=36, h=42):
    """gold frame, faces +x, middle at 0: her cousin, a hawk with a party hat and a birthday cake, smiling"""
    m = seg(M); bx(F, (-1.2, 0, 0), (1.6, w + 2, h + 2), '#6a4a2a', m); bx(F, (-.2, 0, 0), (.6, w, h), '#7fd0ee', m)
    for y in (-w / 2, w / 2): F.tube([(0, y, -h / 2 - 1), (0, y, h / 2 + 1)], 2.5, '#e8b030', 7, M=m, mat='horn', lump=.05)
    for z in (-h / 2, h / 2): F.tube([(0, -w / 2, z), (0, w / 2, z)], 2.5, '#e8b030', 7, M=m, mat='horn', lump=.05, side=(1, 0, 0))
    q = np.random.RandomState(5)
    for i in range(16): F.blob((.4, q.uniform(-w / 2 + 3, w / 2 - 3), q.uniform(-2, h / 2 - 3)), (.25, 1.0, 1.0), (RED, '#ffd24a', '#5fbf34', '#ff4f9a', '#ffffff')[i % 5], 1, .1, m, seed=i)
    o_ = F.M; F.M = o_ @ m @ Tr(1.2, 1.5, 0) @ Sc((.10, 1, 1)) @ Tr(-10, 0, -41.2) @ Rz(-8); S = .315; i_ = len(F.P)
    o = hawk(F, S, hip=(0, 0, 50), gown=0, pearls=0, hoops=0, rose=0, legs=0, lash=0, st=.06, head=(-6, 4, 8), open=.75, lid=.02, brow=.8, pup=.42, hk=1.12, puff=.96)
    HM = o['head'] @ Tr(-.05, 0, .82) @ Rx(-10); [F.tube([(0, 0, z0), (0, 0, z1)], (r0, r1), c, 14, M=HM, lump=0, ends=False) for z0, z1, r0, r1, c in ((0, .4, .66, .50, '#ff4f9a'), (.4, .8, .50, .33, '#ffd24a'), (.8, 1.2, .33, .17, '#ff4f9a'), (1.2, 1.6, .17, .02, '#ffd24a'))]; F.blob((0, 0, 1.62), (.2, .2, .2), '#ffffff', 2, .1, HM)
    W_ = o_ @ m; WI = np.linalg.inv(W_)                                      # nothing of him leaves the picture
    for j in range(i_, len(F.P)): v, *r_ = F.P[j]; v = ap(WI, v); v[:, 2] = np.clip(v[:, 2], -h / 2 + 1, h / 2 - 1.5); v[:, 1] = np.clip(v[:, 1], -w / 2 + 1, w / 2 - 1); F.P[j] = (ap(W_, v), *r_)
    F.M = o_ @ m @ Tr(1.6, 1.5, -h / 2 + 2.6) @ Sc((.14, 1, 1)); F.tube([(8, 0, 0), (8, 0, 6.5)], 9.5, '#fff3e0', 20, lump=0, ends=False); F.tube([(8, 0, 6.5), (8, 0, 10.5)], 6.5, '#ff9cc0', 20, lump=0, ends=False); F.tube([(8, 0, 4.4), (8, 0, 6.6)], 9.8, '#ff6fa8', 20, lump=0, ends=False)
    F.blob((8, 0, 6.6), (9.6, 9.6, .5), '#fff3e0', 2, 0); [F.tube([(12, y, 10.4), (12, y, 14)], .5, c, 6, lump=0) for y, c in ((-3.6, '#5fa8e8'), (0, '#ffd24a'), (3.6, '#5fbf34'))]; [F.tube([(12, y, 14.2), (12, y, 15), (12, y, 16.6)], (.4, .8, .1), '#ffb040', 6, lump=0, mat='glow') for y in (-3.6, 0, 3.6)]
    F.M = o_
def welled(F, HM, k, roll=(0, 0), r=.13):
    """hawk's wet eyes: a fat tear stands on each lower lid (k 0..1 = how full), roll 0..1 = how far it has run down the cheek (left, right)"""
    for i, sg in enumerate((1, -1)):
        if k < .05: continue
        u = roll[i]; F.blob((.93 - .02 * u, sg * (.60 + .10 * u), -.20 - .62 * u), (r * .8 * k, r * (1.25 - .35 * min(1, u * 4)) * k, r * (1 + .5 * min(1, u * 4)) * k), '#bfeaff', 3, .02, HM, seed=i, mat='wet'); F.blob((1.00 - .02 * u, sg * (.60 + .10 * u) - .05, -.15 - .62 * u), (.02 * k, .035 * k, .045 * k), '#ffffff', 2, 0, HM, mat='wet')
import clay as _clay, claybody as _cb
_clay.WHO['waiter'] = dict(_clay.WHO['cop'], skin='#d9a27e', hair='#1c1413', brow='#1c1413', beard='mous', nose=1.22, lips=.9, iris='#5a4630', w=.96, fat=.1, jaw=1.0); _cb.WEAR['waiter'] = dict(top='#1d1d26', st='#ffffff', pant='#1d1d26', shoe='#17171c', fat=-1)
def livery(F, o):
    """the waiter's white shirt front, black bow tie, long waxed moustache tips (o = what person() returned)"""
    suit(F, o['torso'], fork=0, shirt='#fbf8f2', tie='#fbf8f2', lapel='#34343f'); m = o['torso'] @ Tr(14.6, 0, 43.5) @ Ry(-20); [F.tube([(0, 1.0 * s, 0), (.5, 5.2 * s, .3), (.4, 8.4 * s, .3)], (1.8, 3.6, 4.4), '#101015', 8, .45, m, seed=3, lump=.04, side=(1, 0, 0)) for s in (1, -1)]; F.blob((1.0, 0, 0), (2.0, 2.0, 2.4), '#2a2a33', 2, .03, m)
    for s in (1, -1): F.tube([(11.2, .7 * s, -5.3), (11.1, 2.4 * s, -5.55), (10.0, 4.4 * s, -5.3), (9.3, 6.0 * s, -4.2), (9.5, 6.5 * s, -3.2)], (.55, .80, .55, .32, .10), '#1c1413', 8, M=o['head'], lump=.05, seed=2, mat='clay')
def fallb(u, h, e=.42, g=9.8):
    """height over the floor of a thing that falls from h at u = 0 and bounces; (z, bounces so far as a smooth 0..1 rest)"""
    if u <= 0: return h, 0
    T = math.sqrt(2 * h / g)
    if u < T: return h - .5 * g * u * u, 0
    v = g * T * e; u -= T
    for n in range(5):
        d = 2 * v / g
        if u < d: return v * u - .5 * g * u * u, (n + u / d) / 3
        u -= d; v *= e
    return 0, 2
def spaghetti(F, p, t, n=7, l=13, seed=1, amp=1.0):
    """noodles that hang from p (cm) and swing"""
    q = np.random.RandomState(seed); p = A3(p)
    for i in range(n): a = q.uniform(0, 6.28); r = q.uniform(.4, 1.8); L_ = l * q.uniform(.55, 1.15); f = lambda u: p + [r * math.cos(a) + amp * (2.2 * u * u * math.sin(6.5 * t + i * .5 + 1.5 * u)), r * math.sin(a) + amp * 2.6 * u * u * math.sin(5.2 * t + i * .7 + 1.2 * u), -L_ * u]; F.tube([f(u) for u in (0, .3, .6, .85, 1)], .52, ('#f6d98a', '#f0c868')[i % 2], 6, lump=.02, seed=i, mat='horn')
def bare(F, r=54, h=78):
    """the same round table without its cloth: wood top, one leg"""
    F.tube([(0, 0, h - 4), (0, 0, h)], r, '#8a5a34', 40, lump=0, ends=False, side=(1, 0, 0)); F.tube([(0, 0, h - .1), (0, 0, h + .02)], (r - 5, r - 5), '#9c6a40', 40, lump=0, ends=False, side=(1, 0, 0)); F.tube([(r * math.cos(a), r * math.sin(a), h - 2) for a in np.linspace(math.pi, 3 * math.pi, 41)], 1.9, '#6e4526', 7, lump=0, ends=False, side=(0, 0, 1))
    F.tube([(0, 0, 3), (0, 0, 20), (0, 0, 50), (0, 0, h - 3)], (7, 4.5, 5.5, 12), '#5a3620', 12, lump=.02, ends=False); [F.tube([(0, 0, 12), (18 * math.cos(a), 18 * math.sin(a), 6), (32 * math.cos(a), 32 * math.sin(a), 2)], (5, 4, 3), '#5a3620', 8, lump=.03, seed=i) for i, a in enumerate((.5, 2.07, 3.64, 5.21))]
def fountain(F, HM, t, n=17, k=1.0, v=1.0, out=1.0):
    """cartoon fountains of tears out of both eyes of the hawk (cm); loose, two arcs a side"""
    for i, sg in enumerate((1, -1)):
        R = HM[:3, :3] / np.linalg.norm(HM[:3, 0]); p0 = ap(HM, (.86, sg * .74, .06))
        for a in range(2):
            q = np.random.RandomState(3 + a + 10 * i); d = R @ A3((.35 + .3 * a, sg * (.95 - .35 * a) * out, 0)); f = lambda u: p0 + d * (78 * u * v) + A3((0, 0, (150 - 25 * a) * u * v - 270 * u * u))
            F.tube([f(u) + [0, 0, .5 * math.sin(30 * t + 20 * u)] for u in np.linspace(0, .20, 6)], (1.5, 1.9, 1.9, 1.7, 1.4, .6), '#9fdcff', 8, lump=.10, seed=int(t * 24) % 7, mat='wet')
            for j in range(n):
                u = (t * q.uniform(1.25, 1.6) + q.rand()) % 1 * .78; s_ = q.uniform(.8, 1.9) * k * min(1, u * 9); p = f(u) + q.normal(0, 1, 3) * (2 + 9 * u); vv = unit(d * 78 * v + A3((0, 0, (150 - 25 * a) * v - 540 * u))); F.tube([p - vv * 1.3 * s_, p, p + vv * 1.1 * s_], (.25 * s_, .85 * s_, .7 * s_), ('#9fdcff', '#c4ecff')[j % 2], 6, lump=.03, seed=j, mat='wet')
def sheet(F, P, w, amp=3.0, folds=5, n=26, m=17, col='#ffffff', side=None, t=0, over=None):
    """long cloth through the points P (m, world): w = widths in m at the points, folds run along it. over = (x, y, r, z) in m: stays on top of that round table"""
    P = np.array(P, float) * 100; w = np.array(w, float) * 100; x = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, n); C = np.stack([np.interp(u, x, P[:, i]) for i in range(3)], 1)
    for _ in range(3): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    W_ = np.interp(u, x, w); V = []
    for i in range(n):
        d = unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]); s_ = unit(np.cross(d, (0, 0, 1)) + 1e-6) if side is None else unit(side); up = unit(np.cross(s_, d))
        for j in range(m): v = 2 * j / (m - 1) - 1; V.append(C[i] + s_ * v * W_[i] / 2 + up * amp * math.sin(folds * v * 3 + 2.2 * u[i] * 3 + 5 * t) * (.4 + .6 * abs(math.sin(3 * u[i] + 1))) + up * amp * .5 * math.sin(9 * u[i] - 11 * t))
    V = np.array(V)
    if over: r = np.hypot(V[:, 0] - over[0] * 100, V[:, 1] - over[1] * 100); z0 = over[3] * 100 + .5 + .5 * (1 + np.sin(V[:, 1] * .31 + V[:, 0] * .17)); q_ = np.clip((over[2] * 100 + 14 - r) / 12, 0, 1); V[:, 2] = np.maximum(V[:, 2], z0 * (r < over[2] * 100 + 3)) * (1 - q_) + z0 * q_
    F.add(V, [q for i in range(n - 1) for j in range(m - 1) for a in [i * m + j] for q in ((a, a + m, a + 1), (a + 1, a + m, a + m + 1))], col, 'clay', jit=.02)
def shield(hip, lean, twist, roll, head, sob=0, off=(3.5, 1.5, 0)):
    """hands= for the hawk (s any) so that both wing tips cover her eyes: the same maths as hawk()"""
    B = Tr(*hip) @ Rz(twist) @ Rx(roll) @ Ry(lean); hc = ap(B, (9, 0, 97)); H = Tr(*hc) @ Rz(twist + head[0]) @ Ry(head[1]) @ Sc(22); return tuple(tuple(ap(H, (1.02 + off[0] / 22, sg * (.56 + off[1] / 22), .06 + .05 * sob * sg))) for sg in (1, -1))
