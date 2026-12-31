"""r3 helpers (18 to 25): sparkles, ribbons, sheets of stills"""
from world import *
def sparkle(F, p, r=4, col='#fff6c8', turn=0, mat='glow'):
    """four-point star, flat, faces +x"""
    if r < .15: return
    P = [(r if i % 2 == 0 else r * .20) * A3((0, math.sin(a), math.cos(a))) for i, a in enumerate(np.arange(8) * math.pi / 4 + math.radians(turn))]; V = [A3(p) + (r * .14, 0, 0), A3(p) - (r * .14, 0, 0)] + [A3(p) + q for q in P]
    F.add(V, [t for i in range(8) for j in [(i + 1) % 8] for t in ((0, 2 + j, 2 + i), (1, 2 + i, 2 + j))], col, mat)
def ribbon(F, pts, w, col, up=(0, 0, 1), M=None, seed=2, cup=.12):
    """thin cloth strip along pts, w wide (number or list) along `up`, both sides, slightly cupped"""
    P = A3(pts); n = len(P); W = np.broadcast_to(np.array(w, float), (n,)); V = []; T_ = []; m = 5
    for i in range(n):
        d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = unit(A3(up) - d * (A3(up) @ d)); s = np.cross(d, u)
        for j in range(m): a = 2 * j / (m - 1) - 1; V.append(P[i] + u * W[i] * a * .5 + s * W[i] * cup * (1 - a * a))
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; T_ += [(a, a + m, a + 1), (a + 1, a + m, a + m + 1)]
    F.add(V, T_ + [t[::-1] for t in T_], col, 'clay', M, seed=seed)
def puffs(F, p, t, seed=0, k=1.0, n=7, h=34, col='#ffffff'):
    """steam: loose soft puffs, each its own size, speed and way"""
    for i in range(n):
        r = np.random.RandomState(seed * 57 + i); u = (t * r.uniform(.35, .8) + r.rand()) % 1; s = k * r.uniform(1.6, 4.6) * math.sin(math.pi * u ** .7) ** .8; a = r.uniform(0, 6.28)
        s > .25 and F.blob(A3(p) + k * A3((3.5 * math.cos(a) + 3 * math.sin(4 * u + a), 7 * math.sin(a) + 4 * u * math.sin(5 * u + 2 * a), h * u * r.uniform(.7, 1.2))), (s, s * r.uniform(.9, 1.3), s * r.uniform(.8, 1.2)), col, 2, .07, seed=i)
def kitchen(t, y=3.75, wall='#d9a24a', stripe='#c98c36', sx=-.62, sz=0):
    """her flat: striped wallpaper, wooden floor, stove with two pots that cook over (middle x = sx), a framed roast chicken. Closed box, so nothing of the photo shows"""
    def w(F):
        bx(F, (-6, 0, 150), (10, 640, 330), wall); [bx(F, (-.8, -300 + 30 * i, 165), (1, 13, 300), stripe, seed=i) for i in range(21)]; bx(F, (.6, 0, 9), (3, 640, 16), '#fbf1dd'); bx(F, (120, 0, -3), (260, 640, 6), '#8a5a34'); [bx(F, (120, -300 + 22 * i, .2), (258, .8, .8), '#6b4226', seed=i) for i in range(28)]
    put('kwall', w, 0, y, 0, -90)
    def st(F):
        bx(F, (28, 0, 42), (56, 76, 82), '#f6f1e6', seed=1); bx(F, (57, 0, 34), (3, 60, 42), '#e8dfcd', seed=2); bx(F, (58.8, 0, 32), (1.4, 46, 26), '#23242e', mat='horn'); F.tube([(61, -24, 60), (61, 24, 60)], 1.5, '#c9ced8', 8, lump=0, mat='horn'); [F.tube([(56, y_, 72), (60, y_, 72)], 3.2, RED, 12, lump=0, ends=False) for y_ in (-26, -13, 0, 13, 26)]; bx(F, (28, 0, 84), (58, 79, 3), '#3a3c46', mat='horn'); bx(F, (3, 0, 100), (5, 76, 32), '#f6f1e6', seed=3)
        for i, (y_, r, h, c) in enumerate(((-17, 16, 25, '#2f8f86'), (20, 14, 17, RED))):
            F.tube([(30, y_, 85.6), (30, y_, 87)], r * .8, '#ff6a1e', 18, lump=0, ends=False, mat='glow'); F.tube([(30, y_, 87.4), (30, y_, 87.4 + h)], (r * .97, r), c, 20, lump=.004, ends=False, mat='horn'); [F.tube([(30, y_ + (r + 1) * s, 87 + h * .75), (30, y_ + (r + 5) * s, 87 + h * .8)], 1.8, INK, 7, lump=0) for s in (1, -1)]
            u = (t * 2.3 + .4 * i) % 1; j = 4.5 * abs(math.sin(math.pi * u)); m = Tr(30, y_, 88 + h + j) @ Rx((9 if i else -9) * math.sin(2 * math.pi * u)); F.tube([(0, 0, 0), (0, 0, 1.4), (0, 0, 4)], (r + .8, r + .8, r * .4), mix(c, '#ffffff', .18), 20, M=m, lump=0, ends=False, mat='horn'); F.blob((0, 0, 6), (2.2, 2.2, 2.0), INK, 2, 0, m)
            [F.blob((30 + r * math.cos(a), y_ + r * math.sin(a), 87.5 + h + .5 * math.sin(7 * t + a)), (2.6, 2.6, 2.0), '#fff6e6', 2, .08, seed=k) for k, a in enumerate(np.linspace(-1.3, 1.3, 5) + i)]; puffs(F, (30, y_, 92 + h), t * 1.3, i + 3, 1.7, 8)
    put('stove', st, sx, y, sz, -90)
    def pic(F):
        bx(F, (1, 0, 0), (3, 44, 36), GOLD, seed=1, mat='horn'); bx(F, (2.2, 0, 0), (2, 37, 29), '#bfe3ea', seed=2); F.blob((3.6, 0, -4), (1.2, 15, 3.5), '#ffffff', 3, 0); F.blob((4, 0, 0), (1.6, 10, 6.5), '#c8742c', 3, .03); [F.tube([(4.6, 7 * s, 1), (4.8, 11 * s, 6)], (3.2, 1.6), '#b86424', 8, .5, seed=3, side=(1, 0, 0)) for s in (1, -1)]; [F.blob((5, 12.5 * s, 8), (1.4, 1.8, 1.8), '#ffffff', 2, 0) for s in (1, -1)]
    put('kpic', pic, .66, y, 1.92, -90)
