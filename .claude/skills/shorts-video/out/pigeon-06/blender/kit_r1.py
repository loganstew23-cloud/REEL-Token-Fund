"""helpers of agent r1 (shots 02-07)"""
from world import *
def loc(p, x, y, yaw, z=0):
    """world point (m) -> cm in the frame of a figure put at (x, y, z, yaw)"""
    d = A3(p) - A3((x, y, z)); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return ((d[0] * c + d[1] * s) * 100, (-d[0] * s + d[1] * c) * 100, d[2] * 100)
def wld(p, x, y, yaw, z=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return (x + (p[0] * c - p[1] * s) / 100, y + (p[0] * s + p[1] * c) / 100, z + p[2] / 100)
def to(c, x, y, yaw, lim=80):
    """head yaw (deg) so that a figure at (x, y, yaw) faces the world point c"""
    a = math.degrees(math.atan2(c[1] - y, c[0] - x)) - yaw; return clamp((a + 180) % 360 - 180, -lim, lim)
def mixp(a, b, w): return tuple(p + (q - p) * w for p, q in zip(a, b))
def sandwich(F, M, k=1.0, slip=0):
    """big sandwich, flat in x y, bitten end towards -x. slip = cm the tomato slice has slid down"""
    M = M @ Sc(k)
    for z, s in ((-2.6, 1), (2.6, 2)): F.tube([(0, -7, z), (0, 0, z + .2), (0, 7, z)], 6.2, '#e0a860', 10, .24, M, side=(0, 0, 1), seed=s, lump=.04)
    F.tube([(.6, -8, -.4), (1.2, 0, -.2), (.6, 8, -.4)], 6.8, '#6fcf3a', 9, .13, M, side=(0, 0, 1), seed=5, lump=.16); F.tube([(0, -7, .8), (0, 7, .8)], 6.6, '#ffc52e', 8, .10, M, side=(0, 0, 1), seed=6, lump=.05)
def tomato(F, p, tilt=0, r=4.2): M = Tr(*p) @ Ry(tilt); F.tube([(0, 0, -.6), (0, 0, .6)], r, '#e0342e', 14, M=M, lump=.02, mat='wet'); F.tube([(0, 0, -.75), (0, 0, .75)], r * .7, '#ff7a5e', 12, M=M, lump=.03)
def papers(F, M, t=0, n=5, bend=0):
    """sheaf of paper held at the origin, sticks out along +x (30 cm), face z"""
    for i in range(n):
        a = (i - n / 2) * 7; b = bend + 3 * math.sin(9 * t + i); F.tube([(-3, 0, 0), (8, 0, .4 * i), (18, 0, .5 * i + b * .4), (29, 0, .6 * i + b)], 10.5, ('#ffffff', '#f3efe4', '#fff7dc')[i % 3], 6, .03, M @ Rz(a), side=(0, 0, 1), seed=i, lump=.01)
def sheet(F, p, a, b, k=1.0, col='#ffffff'):
    """one loose paper in the air"""
    F.tube([(-14, 0, 2), (-5, 0, 0), (5, 0, 0), (14, 0, 2.5)], 10, col, 6, .03, Tr(*p) @ Rz(a) @ Ry(b) @ Rx(b * .7) @ Sc(k), side=(0, 0, 1), lump=.01)
def strap(F, P, w, col): F.tube(P, w, col, 6, .25, side=(0, 1, 0), lump=.02, seed=3)
def eye_hammer(F, HM, k=1.0, turn=0, gaze=(0, 0)):
    """the hammer mirrored in both eyes of the hero (HM = pigeon()['head']), painted on the ball of the eye. k = size, 1 = as wide as the iris"""
    T = Fig(); a = dict(lump=0, mat='horn'); ln = lambda a, b: [mixp(a, b, i / 9) for i in range(10)]; T.tube(ln((-15, -13, 0), (3, 3, 0)), 2.4, '#ffd9a8', 8, **a); T.tube(ln((-4, 14, 0), (14, -4, 0)), 7.0, '#e8843c', 12, **a)
    for q in (0, 1): c = A3((-4, 14, 0)) if q == 0 else A3((14, -4, 0)); d = A3((1, -1, 0)) * .7; T.tube([c - d * 1.6, c + d * 1.6], 8.8, '#ffd23a', 12, **a)
    T.P.insert(0, None)
    for s in (1, -1):
        n = unit((.62 + .1 * gaze[0] * s, s * .80 + .28 * gaze[0], .30 * gaze[1])); u = unit(np.cross((0, 0, 1), n)); v = np.cross(n, u); r = math.radians(turn); C = A3((.50, s * .60, .16))
        for i, q in enumerate(T.P):
            if q is None: D = 28; A = np.linspace(0, 2 * math.pi, D, endpoint=False); d = [n] + [unit(n + .85 * (j / 5) * (math.cos(b) * u + math.sin(b) * v)) for j in range(1, 6) for b in A]; F.add([C + .3535 * e for e in d], [(0, 1 + j, 1 + (j + 1) % D) for j in range(D)] + [f for r_ in range(4) for j in range(D) for f in ((1 + r_ * D + j, 1 + r_ * D + D + j, 1 + r_ * D + (j + 1) % D), (1 + r_ * D + (j + 1) % D, 1 + r_ * D + D + j, 1 + r_ * D + D + (j + 1) % D))], '#0c0a10', 'horn', HM); continue
            w, t, c, m, _ = q
            x = (w[:, :1] * math.cos(r) - w[:, 1:2] * math.sin(r)) * .034 * k; y = (w[:, :1] * math.sin(r) + w[:, 1:2] * math.cos(r)) * .034 * k; d = n + x * u + y * v; d = d / np.linalg.norm(d, axis=1)[:, None]
            F.add(C + d * (.361 + .0012 * w[:, 2:3] + .002 * i), t, c, 'horn', HM)
