"""helpers of agent r3 (shots 11-14)"""
from world import *
import numpy as np
from scipy.interpolate import PchipInterpolator as _P
_C = {}
def path(t, *k):
    """smooth way through (time, value or point) keys, still before the first and after the last"""
    ts = [a for a, _ in k]; i = tuple((a, tuple(np.atleast_1d(b))) for a, b in k); f = _C.setdefault(i, None) or _P(ts, np.array([np.atleast_1d(b) for _, b in k], float)); _C[i] = f; v = f(clamp(t, ts[0], ts[-1])); return float(v[0]) if len(v) == 1 else v
def mixpose(a, b, u):
    m = lambda x, y: [m(i, j) for i, j in zip(x, y)] if isinstance(x, (list, tuple)) else x + (y - x) * u
    return {k: m(a[k], b[k]) for k in a}
def world_pt(p, x, y, yaw, z=0): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return np.array([x + (p[0] * c - p[1] * s) * .01, y + (p[0] * s + p[1] * c) * .01, z + p[2] * .01])
def model_pt(w, x, y, yaw): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = np.asarray(w, float) - (x, y, 0); return np.array([d[0] * c + d[1] * s, -d[0] * s + d[1] * c, d[2]]) * 100
def fly(t, a, b, t0, t1, g=9.8): u = t - t0; T = t1 - t0; a, b = np.asarray(a, float), np.asarray(b, float); return a + (b - a) * (u / T) + np.array([0, 0, .5 * g * u * (T - u)])   # thrown at a (t0), at b at t1
def dball(p, r=.05, spin=0): put('ball', lambda F: ball(F, (0, 0, 0), r * 100, spin=spin), *p)
class Null(Fig):                                                           # measures a pose, builds nothing
    pass
def dog_mouth(breed, pose_, head, off):
    F = Fig(); o = dog(F, breed, pose_, head=head, st=.9); return ap(o['head'], off)
