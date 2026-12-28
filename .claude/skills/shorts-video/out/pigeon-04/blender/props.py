"""PIGEON 04 props and dress-up. cm, +x ahead. HM = head matrix (person()['head'], pigeon()['head']), T0 = person()['torso'].
stone paint: i0 = len(F.P); person(F, ...); stone(F, i0, amt, wipe=...)     hats for people: person(..., hat=police_cap | church_hat | beanie)"""
from claybody import *
STONE = '#b7b2a6'
def stone(F, i0=0, amt=1.0, wipe=None, tint=STONE):
    """turns everything added to F since part i0 into painted stone; eyes stay alive. wipe = [((x, y, z), (rx, ry, rz)), ...] in HEAD space (human: cm, brow (8,0,4) cheek (6,4.5,-3); pigeon: head units): there the real colour shows again"""
    S = L(tint)
    for i in range(i0, len(F.P)):
        w, t, c, m, r = F.P[i]
        if MATS[m] in ('wet', 'glow'): continue
        lum = c @ np.array([.3, .6, .1]); g = S * (.50 + .62 * np.sqrt(np.clip(lum, 0, 1)))[:, None] * (1 + .10 * noise(r, .35, 9) + .05 * noise(r, 1.7, 4))[:, None]; a = np.full(len(c), float(amt))
        if MATS[m] == 'skin': a = a * (1 - ss(2.6, 4.5, c[:, 0] / (c[:, 2] + 1e-4)) * (lum < .06) * (c[:, 0] > .05) * .9)              # inside of the mouth
        if wipe and MATS[m] in ('skin', 'hair', 'horn'):
            for q, rad in wipe: d = np.sqrt((((r - np.array(q)) / np.array(rad)) ** 2).sum(1)); a = a * ss(.80, 1.08, d + .10 * noise(r / np.max(rad), 9, 2))
        F.P[i] = (w, t, lerp(np.array(c, float), g, a), m, r)
def splat(F, M, field, at, n=None, r=2.0, k=1.0, drip=1.0, seed=1, th=.16, down=(0, 0, -1), col='#f6f4ec'):
    """neat white splat hugging a sculpted head. M = head matrix, field = head_field(WHO[who]) (cm) or _pf() for the pigeon (r about .35, th .03); at = point near the surface in head space, k 0..1 spreads it, drip = length of the drip in r"""
    if k <= .02: return
    at = np.array(at, f32); at = snapto(field, at[None], 4)[0]; nn = grad(field, at[None].astype(f32), th * .3)[0]; dn = np.array(down, float); dn = dn - nn * (dn @ nn); dn /= np.linalg.norm(dn) + 1e-9; sd = np.cross(nn, dn); q = np.random.RandomState(seed); A, R_ = 84, 9; an = 2 * np.pi * np.arange(A) / A
    ln = 1 + (.16 * np.sin(an * 5 + q.uniform(0, 6)) + .08 * np.sin(an * 7 + q.uniform(0, 6))) * 1.0 + .10 * np.sin(an * 3 + q.uniform(0, 6)); ln = ln + drip * 1.0 * np.exp(-(((an + np.pi) % (2 * np.pi) - np.pi) / .24) ** 2) + drip * .45 * np.exp(-((an - .80) / .20) ** 2); V = [at]
    for i in range(1, R_ + 1): u = i / R_; V += [at + r * k * u * ln[j] * (dn * math.cos(an[j]) + sd * math.sin(an[j])) for j in range(A)]
    V = snapto(field, np.array(V, f32), 3); g = grad(field, V.astype(f32), th * .3); u = np.concatenate([[0], np.repeat(np.arange(1, R_ + 1) / R_, A)]); V = V + g * (th * np.sqrt(np.clip(1 - u ** 4, 0, 1)) * (1 + .5 * np.exp(-((u - .75) / .2) ** 2)) - th * .3 * (u > .99))[:, None]
    T_ = [(0, 1 + j, 1 + (j + 1) % A) for j in range(A)]
    for i in range(R_ - 1):
        for j in range(A): a, b = 1 + i * A + j, 1 + i * A + (j + 1) % A; T_ += [(a, a + A, b), (b, a + A, b + A)]
    F.add(V, T_, col, 'horn', M)
def drop(F, p, r=1.6, col='#f6f4ec'): F.tube([A3(p) + [0, 0, r * 2.4], A3(p) + [0, 0, r], A3(p)], (.1 * r, .7 * r, r), col, 8, lump=.02, mat='horn')
# ------------------------------------------------------------------ hats and clothes
def police_cap(F, M, c='#1a2a58'):
    M = M @ Tr(-.5, 0, 1.5) @ Ry(-5)
    F.tube([(-1.2, 0, 4.6), (-1.2, 0, 8.6)], (9.9, 10.1), c, 16, .93, M, seed=2, lump=.01, ends=False, side=(0, 1, 0)); F.tube([(-1.2, 0, 8.2), (-1.0, 0, 9.6), (-.8, 0, 11.8), (-1.0, 0, 13.2)], (10.2, 13.2, 13.0, 7), c, 16, .95, M, seed=3, lump=.02, side=(0, 1, 0)); F.tube([(-1.2, 0, 4.4), (-1.2, 0, 6.0)], 10.15, '#14161c', 16, .93, M, lump=0, ends=False, side=(0, 1, 0))
    F.blob((8.6, 0, 4.2), (5.0, 6.8, .7), '#101218', 2, .02, M @ Ry(16), mat='horn'); star(F, M @ Tr(10.4, 0, 9.4) @ Ry(-8), 2.6)
def star(F, M, r=3.0, col='#ffc52e'):
    """badge, faces +x"""
    V = [(.9, 0, 0)] + [(0, q * math.sin(a), q * math.cos(a)) for i in range(10) for a, q in [(math.pi * i / 5, r if i % 2 == 0 else r * .45)]]; F.add(V, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], col, 'horn', M)
def church_hat(F, M, c='#ffd21f'):
    M = M @ Tr(-.9, 0, 1.4) @ Ry(-9)
    F.tube([(-1.5, 0, 5.2), (-1.5, 0, 9), (-1.6, 0, 13.6)], (9.9, 9.8, 7.4), c, 16, .94, M, seed=2, lump=.015, side=(0, 1, 0)); F.tube([(-1.5, 0, 6.2), (-1.5, 0, 8.2)], 10.25, '#7a2fb8', 16, .94, M, lump=0, ends=False, side=(0, 1, 0))
    A = 28; V = [(-1.5 + q * math.cos(a), q * .95 * math.sin(a), 5.6 + z + 1.7 * math.sin(2 * a + .6) * (q > 12)) for z in (0, .7) for q in (8.5, 13, 18.5) for a in np.linspace(0, 2 * math.pi, A, endpoint=False)]; T_ = []
    for z in (0, 1):
        for i in range(2):
            for j in range(A): a, b = (z * 3 + i) * A + j, (z * 3 + i) * A + (j + 1) % A; q = [(a, a + A, b), (b, a + A, b + A)]; T_ += q if z else [t[::-1] for t in q]
    T_ += [t for j in range(A) for a, b in [(2 * A + j, 2 * A + (j + 1) % A)] for t in ((a, b, a + 3 * A), (b, b + 3 * A, a + 3 * A))]; F.add(V, T_, c, 'clay', M, seed=5)
    for i in range(6): a = i * math.pi / 3; F.blob((4.2 + 1.9 * math.cos(a), 8.4 + .8 * math.cos(a), 8.4 + 2.1 * math.sin(a)), (1.7, 1.2, 1.7), '#ff5aa8', 1, .06, M, seed=i)
    F.blob((5.2, 9.0, 8.4), (1.3, 1.1, 1.3), '#ffffff', 1, .05, M)
def beanie(F, M, c='#ff4f9a'): F.tube([(-1.4, 0, 4.4), (-1.4, 0, 8.4), (-1.6, 0, 12.4), (-1.8, 0, 14.4)], (10.0, 10.2, 7.6, 3), c, 14, .94, M, seed=2, lump=.03, side=(0, 1, 0)); F.tube([(-1.4, 0, 4.2), (-1.4, 0, 7)], 10.7, mix(c, '#ffffff', .3), 14, .94, M, lump=.02, ends=False, side=(0, 1, 0))
def top_hat(F, M, k=1.0, col='#17171c', band='#e0342e'):
    """k = cm per hat unit (brim radius 10). On the pigeon: top_hat(F, HM @ Tr(-.18, 0, .82) @ Ry(-8), .072)"""
    M = M @ Sc(k); F.tube([(0, 0, 0), (0, 0, 1.0)], 10, col, 18, M=M, seed=2, lump=.01, side=(1, 0, 0)); F.tube([(0, 0, .5), (0, 0, 7), (0, 0, 13)], (6.2, 6.1, 6.9), col, 18, M=M, seed=3, lump=.01, side=(1, 0, 0)); F.tube([(0, 0, 1.2), (0, 0, 3.6)], 6.5, band, 18, M=M, lump=0, ends=False, side=(1, 0, 0))
def coat(F, T0, c='#8a8a8a'):
    """old general's coat over a person: skirt, buttons, epaulettes, sash, collar"""
    F.tube([(-3, 0, -24), (-2, 0, -12), (.5, 0, 3)], (20, 18.5, 16), c, 14, 1.18, T0, seed=4, lump=.05, ends=False); F.tube([(-1, 0, 44), (-1.6, 0, 52)], (11.5, 11.0), c, 12, 1.15, T0, seed=8, lump=.02, ends=False)
    for s in (1, -1):
        F.blob((-.5, 19.5 * s, 45), (7.5, 8, 3.2), c, 2, .05, T0, seed=5)
        for j in range(7): a = -1.2 + .4 * j; F.tube([(-.5 + 6.6 * math.sin(a), (19.5 + 6.8 * math.cos(a)) * s, 45), (-.5 + 6.8 * math.sin(a), (19.5 + 7.2 * math.cos(a)) * s, 39.5)], 1.2, '#b0b0b0', 5, M=T0, seed=j)
        for z in (12, 22, 32): F.blob((17.2 - abs(z - 20) * .08, 6 * s, z), (1.5, 1.7, 1.7), '#c8c8c8', 1, .02, T0)
    star(F, T0 @ Tr(16.0, 11, 35) @ Ry(-10), 3.6, '#c8c8c8')
def sash(F, B, col='#e0342e', st=1.0):
    """mayor's sash on the pigeon: flat ribbon that lies on the body, left shoulder -> across the chest -> right hip, under the wings; B = pigeon()['body']"""
    E_ = [((0, 0, 0), (33, 19, 21)), ((14, 0, 3), (19, 16.5, 19))]; C0 = A3((8, 0, 1))
    def surf(p, up):                                                        # point on the skin in the direction of p, lifted by up
        d = unit(A3(p) - C0); far = 0
        for c, r in E_:
            o = (C0 - A3(c)) / r; v = d / r; a, b, c_ = v @ v, 2 * o @ v, o @ o - 1; h = b * b - 4 * a * c_
            if h > 0: far = max(far, (-b + math.sqrt(h)) / (2 * a))
        return C0 + d * (far + up)
    K_ = [A3(p) for p in ((21, 14, 13), (30, 8, 6), (33, -2, -2), (27, -11, -9), (12, -16, -11), (-3, -19, -3), (-10, -14, 12), (-7, -2, 20), (6, 9, 19))]; n = len(K_); P_ = []
    for i in range(n):
        p0, p1, p2, p3 = K_[i - 1], K_[i], K_[(i + 1) % n], K_[(i + 2) % n]
        for u in (0, .2, .4, .6, .8): P_.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    P_ = [surf(p, 0) for p in P_]; m = len(P_); V, T_ = [], []
    for i, p in enumerate(P_):
        w = unit(np.cross(P_[(i + 1) % m] - P_[i - 1], p - C0)) * 3.6; V += [surf(p - w, -.6), surf(p - w, 1.3), surf(p, 1.9), surf(p + w, 1.3), surf(p + w, -.6)]
    for i in range(m):
        for j in range(4): a, b = 5 * i + j, 5 * ((i + 1) % m) + j; T_ += [(a, a + 1, b), (a + 1, b + 1, b)]
    F.add(V, T_, col, 'clay', B, seed=2); F.blob(surf((31.5, 5, 4), 2.4), (2.2, 3.4, 3.4), '#ffc52e', 1, .05, B)
# ------------------------------------------------------------------ square
def tally(F, M, n, col='#4a463e', h=5.0, gap=1.5, cols=6, th=.32, seed=1):
    """n scratches in groups of five on the plane y (right) / z (down), facing +x, starting at M"""
    q = np.random.RandomState(seed)
    for g in range((n + 4) // 5):
        m = min(5, n - 5 * g); y = -(g % cols) * gap * 5.4; z = -(g // cols) * h * 1.5
        for i in range(min(m, 4)): e = q.uniform(-.25, .25); F.tube([(0, y - gap * i + e, z), (0, y - gap * i - e, z - h)], th, col, 4, M=M, lump=0)
        if m == 5: F.tube([(.1, y + gap * .7, z - h * .8), (.1, y - gap * 3.8, z - h * .15)], th, col, 4, M=M, lump=0)
def plinth(F, marks=1, col='#c9c2b2'):
    """45 cm high stone base; stand on z = 45. Tally scratches on the front (+x) and right (-y) faces"""
    bx(F, (0, 0, 5), (112, 112, 10), mix(col, '#000000', .08), seed=1); bx(F, (0, 0, 24), (92, 92, 28), col, seed=2); bx(F, (0, 0, 41.5), (100, 100, 7), mix(col, '#ffffff', .12), seed=3)
    if marks: tally(F, Tr(46.2, 38, 34.5), 90, cols=9, h=5.4); tally(F, Tr(38, -46.2, 34.5) @ Rz(-90), 90, cols=9, h=5.4, seed=3)
def notebook(F, M, n=60, turn=0, full=1, k=1.0):
    """open book lying in the xy plane of M, spine along x, pages face +z, top of the page at +x; each page 15 x 11 (x k). turn 0..1 = one page going over from the right (-y) to the left"""
    M = M @ Sc(k); ink = '#23262e'
    for s in (1, -1):
        R = M @ Rx(9 * s); bx(F, (0, 5.9 * s, -.9), (16.4, 12.0, .5), '#a5342c', R, seed=2); bx(F, (0, 5.6 * s, -.1), (15.2, 11.0, 1.3), '#f3ecd8', R, seed=3)
        if full: tally(F, R @ Tr(6.6, 5.6 * s + 4.6, .62) @ Ry(-90), n, ink, 2.0, .42, 4, .11, seed=5 + s)
    if 0 < turn < 1: a = -180 * turn; R = M @ Rx(-9 + a * -1 * -1 + 18 * turn); bx(F, (0, -5.6, .75), (15.0, 10.8, .12), '#fbf5e4', R); tally(F, R @ Tr(6.6, -1, .85) @ Ry(-90), 60, ink, 2.0, .42, 4, .11, seed=9)
def pencil(F, tip, tail, k=1.0): tip, tail = A3(tip), A3(tail); d = unit(tail - tip); F.tube([tip + d * 2.2 * k, tail], .55 * k, '#ffb52e', 6, lump=0); F.tube([tip, tip + d * 2.2 * k], (.08 * k, .55 * k), '#e9c79a', 6, lump=0); F.blob(tail, (.7 * k,) * 3, '#ff7a8a', 1, 0)
def ticket(F, M, bites=0):
    """paper in the yz plane of M facing +x, 9 wide, 20 high, held at the top (0,0,0); bites 0..1 eats it from below"""
    h = 20 * (1 - bites)
    if h < 1: return
    n = 8; V = [(.9 * math.sin(i / n * 2.4), y, -h * i / n + (.5 * (j % 2) * (i == n))) for i in range(n + 1) for j, y in enumerate((-4.5, -1.5, 1.5, 4.5))]; T_ = [t for i in range(n) for j in range(3) for a in [i * 4 + j] for t in ((a, a + 4, a + 1), (a + 1, a + 4, a + 5), (a, a + 1, a + 4), (a + 1, a + 5, a + 4))]; F.add(V, T_, '#fff6d8', 'clay', M, jit=.01)
    f = lambda z: .9 * math.sin(-z / h * 2.4) + .12
    if h > 5: F.tube([(f(-2), -4.2, -2.4), (f(-2), 4.2, -2.4)], 1.3, '#e0342e', 5, .3, M, lump=0, side=(1, 0, 0))
    for j in range(int((h - 6) / 2)): z = -5.5 - 2 * j; F.tube([(f(z), 3.4, z), (f(z), 3.4 - (6.6, 4.4, 5.6)[j % 3], z)], .28, '#55586a', 4, M=M, lump=0)
def cone(F, p, melt=0): p = A3(p); F.tube([p, p + [0, 0, 11]], (.5, 3.4), '#d9a04e', 8, seed=2); F.blob(p + [0, 0, 13], (4, 4, 3.8), '#ff9cc4', 2, .06); F.blob(p + [0, 0, 18], (3.2, 3.2, 3.2), '#fff2d8', 2, .06)
# ------------------------------------------------------------------ jail
def bars(F, w=200, h=230, gap=13, col='#3c424e', r=2.0, skip=(), dx=0):
    """bars across y, centred at y = dx; skip = (from, to) in y keeps a door hole free"""
    n = int(w / gap)
    for i in range(n + 1):
        y = -w / 2 + i * w / n + dx
        if skip and skip[0] < y < skip[1]: continue
        F.tube([(0, y, 0), (0, y, h)], r, col, 8, lump=.01, seed=i, mat='horn', ends=False)
    for z in (4, h * .5, h - 4): bx(F, (0, dx, z), (5, w + 5, 6), col, mat='horn') if not skip else [bx(F, (0, (a + b) / 2, z), (5, b - a, 6), col, mat='horn') for a, b in ((-w / 2 + dx, skip[0]), (skip[1], w / 2 + dx))]
def bunk(F, ln=180, blanket='#5a7fb8'):
    """bed along y, 80 deep in x, mattress top z 47, pillow at +y end"""
    for x in (-36, 36):
        for y in (-ln / 2, ln / 2): F.tube([(x, y, 0), (x, y, 60)], 2.6, '#4a505c', 7, mat='horn')
    bx(F, (0, 0, 34), (76, ln, 6), '#4a505c', mat='horn'); F.tube([(0, -ln / 2 + 6, 42), (0, 0, 41.5), (0, ln / 2 - 6, 42)], (35, 36, 35), '#d8d4c8', 10, .20, side=(0, 0, 1), lump=.03, seed=2); F.tube([(0, -ln / 2 + 4, 43), (0, -10, 43), (0, ln * .16, 43)], (37, 38, 37), blanket, 10, .20, side=(0, 0, 1), lump=.05, seed=3); pillow(F, (0, ln / 2 - 26, 51))
def pillow(F, p, col='#f6f2ea', k=1.0): p = A3(p); F.tube([p + [-24 * k, 0, 0], p, p + [24 * k, 0, 0]], (13 * k, 17 * k, 13 * k), col, 12, .42, side=(0, 0, 1), lump=.05, seed=4)
def tray(F, M):
    """60 x 40, three little meals: corn, bread, peas"""
    bx(F, (0, 0, 0), (40, 62, 2), '#aeb6c2', M, mat='horn'); q = np.random.RandomState(2)
    for i, c in enumerate(('#ffcf3a', '#d99a4a', '#6fbf4a')):
        y = (i - 1) * 20; F.tube([(0, y, 1.2), (0, y, 3)], (7, 8.8), '#f4f4f2', 14, M=M, side=(1, 0, 0), lump=.01, mat='horn', ends=False)
        if i == 1: bread(F, M @ Tr(0, y, 6) @ Rz(90) @ Sc(.62))
        else: [F.blob((a * math.cos(b), y + a * math.sin(b), 4 + 2.4 * (1 - a / 7)), (1.5,) * 3, c, 1, .08, M, seed=j) for j in range(26) for a, b in [(6.4 * math.sqrt(q.rand()), q.uniform(0, 6.28))]]
# ------------------------------------------------------------------ town hall and the rest
def candle(F, p, t=0, seed=0, h=13):
    p = A3(p); F.tube([p, p + [0, 0, h]], 1.7, '#fbf3df', 8, seed=2); w = 1 + .12 * math.sin(t * 17 + seed * 5) + .08 * math.sin(t * 29 + seed); q = p + [0, 0, h + 1]; F.tube([q, q + [0, 0, 1.6], q + [.5 * math.sin(t * 6 + seed), 0, 5.4 * w]], (.7, 1.35, .1), '#ffb040', 7, lump=0, mat='glow')
def bird_picture(F, M, mayor=False):
    """gold frame 46 x 54 in the yz plane of M facing +x, centre at 0, with a flat clay portrait of the hero"""
    bx(F, (-1, 0, 0), (2, 42, 50), '#7fd0ee', M)
    for y in (-22, 22): F.tube([(0, y, -27), (0, y, 27)], 2.8, '#e8b030', 7, M=M, mat='horn', lump=.05)
    for z in (-27, 27): F.tube([(0, -22, z), (0, 22, z)], 2.8, '#e8b030', 7, M=M, mat='horn', lump=.05, side=(1, 0, 0))
    m = F.M; F.M = m @ M @ Tr(.5, 5, -22) @ Sc((.16, 1, 1)) @ Rz(-90); pigeon(F, .44, st=.12, lid=.36, legs=True); F.M = m
def podium(F, col='#8a5a34'):
    """speaker stands on z = 100 behind it (x < 0); front faces +x"""
    bx(F, (0, 0, 4), (52, 62, 8), mix(col, '#000000', .2)); bx(F, (0, 0, 50), (38, 48, 88), col, seed=2); bx(F, (0, 0, 96.5), (48, 60, 7), mix(col, '#ffffff', .15), seed=3); bx(F, (19.6, 0, 52), (2, 34, 62), mix(col, '#ffffff', .18), seed=4); star(F, Tr(21, 0, 56), 13)
def mic(F, a, b): a, b = A3(a), A3(b); F.tube([a, (a + b) / 2 + [2, 0, 3], b], .9, '#2a2c34', 6, lump=0, mat='horn'); F.blob(b, (3, 3, 3.6), '#4a4e5a', 2, .03, mat='horn')
def cushion(F, p, col='#c8264a', k=1.0):
    p = A3(p); F.tube([p + [-26 * k, 0, 0], p, p + [26 * k, 0, 0]], (22 * k, 29 * k, 22 * k), col, 12, .30, side=(0, 0, 1), lump=.04, seed=4)
    for x in (-1, 1):
        for y in (-1, 1): F.blob(p + [27 * k * x, 22 * k * y, -2], (3 * k,) * 3, '#ffc52e', 1, .05); F.tube([p + [28 * k * x, 23 * k * y, -3], p + [29 * k * x, 24 * k * y, -12 * k]], (1.4 * k, 2.6 * k), '#ffc52e', 7)
def whiskers(F, HM): [F.tube([(3.4, 1.3 * s, -2.4 - .4 * i), (3.8, 5.6 * s, -1.8 - .9 * i), (2.8, 9.2 * s, -2.2 - 1.3 * i)], (.09, .08, .02), '#ffffff', 4, M=HM, lump=0) for s in (1, -1) for i in range(3)]
def cat(F, p, **k): o = dog(F, 'cat', p, **({'collar': None} | k)); whiskers(F, o['head']); return o
def ugly_statue(F, M):
    """the sculptor's proud, terrible little pigeon, 30 cm high"""
    i0 = len(F.P); F.blob((0, 0, 11), (9, 7.5, 10), '#b7b2a6', 1, .16, M, seed=3); F.blob((5, 1, 24), (7.5, 6, 6.2), '#b7b2a6', 1, .18, M, seed=5); F.tube([(10, 1, 23), (19, 3, 26)], (2.6, .8), '#b7b2a6', 5, M=M); F.blob((9, 6, 27), (2.6,) * 3, '#d8d4c8', 1, .1, M); F.blob((10, -3, 25), (1.5,) * 3, '#d8d4c8', 1, .1, M); F.tube([(-7, 0, 9), (-15, 0, 15)], (4, 1.6), '#b7b2a6', 5, M=M); F.tube([(0, 7, 12), (2, 13, 19)], (2.4, 1.0), '#b7b2a6', 5, M=M)
    for y in (-4, 4): F.tube([(0, y, 3), (2, y * 1.2, 0)], 1.4, '#b7b2a6', 5, M=M)
    stone(F, i0)
def lamp_post(F, h=230):
    """old street lamp; a bird can stand on z = h + 46"""
    F.tube([(0, 0, 0), (0, 0, 14)], (13, 9), '#2b3a34', 8, lump=0, side=(1, 0, 0)); F.tube([(0, 0, 10), (0, 0, h)], (5, 3.4), '#2b3a34', 8, lump=0, side=(1, 0, 0)); F.tube([(0, 0, h), (0, 0, h + 4)], 8, '#2b3a34', 8, lump=0, side=(1, 0, 0)); F.tube([(0, 0, h + 4), (0, 0, h + 32)], (8, 13), '#ffeec2', 6, lump=0, side=(1, 0, 0), mat='horn', ends=False)
    F.tube([(0, 0, h + 32), (0, 0, h + 38), (0, 0, h + 46)], (16, 12, 5), '#2b3a34', 6, lump=0, side=(1, 0, 0))
def column(F, h, col='#c9c2b2'):
    """round stone column on the plinth (z 45) that carries the mayor; top at z = 45 + h, 30 cm wide"""
    bx(F, (0, 0, 49), (46, 46, 8), col, seed=4); F.tube([(0, 0, 53), (0, 0, 45 + h * .5), (0, 0, 45 + h - 10)], (15.5, 14.5, 13.2), col, 16, lump=.01, ends=False, side=(1, 0, 0)); F.tube([(0, 0, 45 + h - 12), (0, 0, 45 + h - 7)], (13.5, 17), col, 16, lump=.01, ends=False, side=(1, 0, 0)); bx(F, (0, 0, 45 + h - 3.5), (38, 38, 7), mix(col, '#ffffff', .1), seed=6)
