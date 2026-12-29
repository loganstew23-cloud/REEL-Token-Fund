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
