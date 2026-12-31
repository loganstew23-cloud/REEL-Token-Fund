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
