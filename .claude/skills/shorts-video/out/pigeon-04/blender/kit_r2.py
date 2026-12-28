"""helpers of agent r2 (shots 08-12)"""
from world import *
from p3_r3 import path
from p3_r5 import wpos
WIPE = [((8, 0, 4.5), (5, 6, 3.6)), ((7, 4, -1.5), (3, 3, 2.6))]
def tm(hip, lean=0, twist=0): return Tr(*hip) @ Rz(twist) @ Ry(lean)
def hang(T0, i, dx=0, fat=0): s = 1 if i == 0 else -1; return ap(T0, (6 + dx, (26 + fat) * s, -8 + abs(dx) * .16))
def mixp(a, b, u): return A3(a) * (1 - u) + A3(b) * u
def dirv(yaw): a = math.radians(yaw); return A3((math.cos(a), math.sin(a), 0))
def step(t, *k):
    """foot: k = (t0, t1, (x, y, z), lift) steps after the first point k[0]; returns x, y, z, toe pitch"""
    p = A3(k[0]); r = 0
    for t0, t1, q, h in k[1:]:
        q = A3(q)
        if t >= t1: p = q; continue
        if t > t0: u = (t - t0) / (t1 - t0); e = ease(u); z = p[2] + (q[2] - p[2]) * ease(u * 1.25 - .25) + h * math.sin(math.pi * u); p = A3((p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e, z)); r = 20 * (1 - ease(u * 2)) * ease(u * 6) - 12 * ease(u * 2 - 1) * (1 - ease(u * 6 - 5))
        break
    return (*p, r)
def flap(t, f=7, a=52, m=14): return (m + a * math.sin(2 * math.pi * f * t),) * 2
