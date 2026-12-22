"""SHOT 01 (0-4.32 s, F52): If you broke your basement wall and found a whole city, how far down would you go?
HOOK: I swing the sledge, my basement wall bursts, the lens follows me out onto a balcony. A giant dark city lights up floor by floor, down and down.
On the far side a stone giant turns its head and its eyes switch on.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 52; KEYF = dict(a=7, b=28, c=52); rad = math.radians
s = W.setup('shaft', spp, pct); W.shaft(); W.roof(58, 78); st = W.statue(); W.basement(); W.ledge(); w = W.brick_wall(); T.anim_setup(F)
HIT = 5
W.burst(w, HIT, F, 1.0, hit=(.35, 1.25));
W.light_down([(1, 14), (13, 14), (18, -6), (26, -50), (36, -130), (46, -245), (52, -260)])
W.statue_eyes(37, 40)
for f, r in ((1, 34), (28, 34), (47, -4), (52, -5)): st.pose(ra=(62, 34), re=34, la=(4, 6), le=8, head=(16, r, 0)); st.neck.keyframe_insert('rotation_euler', frame=f)
# warm flash through the hole
lf = bpy.data.objects['LedgeF'].data
for f, e in ((1, 500), (HIT, 1500), (HIT + 3, 1300), (24, 420), (52, 300)): lf.energy = e; lf.keyframe_insert('energy', frame=f)
for f, x in ((1, 0), (4, 0), (6, 13), (10, -11), (15, 9), (20, -6), (26, 3), (32, 0)): A.key_obj(W.H['bulb_e'], f, rot=(x, x * .5, 0))
# ---- me
m = W.me(); W.hammer(m); X = .05
for f, y, p in ((1, -1.42, dict(ra=(158, 4), re=26, la=(150, -20), le=30, body=(-10, 0, 0), head=(-6, 0, 0))), (2.5, -1.40, dict(ra=(150, 2), re=22, la=(140, -22), le=30, body=(-8, 0, 0), head=(-4, 0, 0))),
                (HIT, -1.30, dict(ra=(58, -4), re=8, la=(62, -30), le=26, body=(18, 8, 0), head=(-8, 0, 0), ll=(24, 0), rl=(-18, 0), lk=22, rk=8)), (HIT + 2, -1.28, dict(ra=(44, -4), re=8, la=(50, -28), le=26, body=(20, 10, 0), head=(-12, 0, 0), ll=(24, 0), rl=(-18, 0), lk=24, rk=8)),
                (HIT + 5, -1.30, dict(ra=(16, 8), re=14, la=(34, 24), le=60, body=(-6, 0, 0), head=(-6, 0, 0)))): A.plant(m, f, (X, y, 0), 180, 'stand', None, 0, **p)
A.walk(m, 11, 23, (X, -1.30, 0), (.95, 3.90, 0), 8, 180, dict(ra=(14, 10), re=16, head=(-4, 0, 0)))
for f, p in ((25, dict(ra=(10, 8), re=14, la=(58, 16), le=30, body=(5, 0, 0), head=(8, 0, 0))), (34, dict(ra=(8, 8), re=14, la=(60, 16), le=28, body=(13, 0, 0), head=(22, -6, 0))), (42, dict(ra=(8, 8), re=14, la=(60, 16), le=28, body=(12, 0, 0), head=(12, 4, 0))), (52, dict(ra=(10, 10), re=18, la=(66, 18), le=30, body=(2, 0, 0), head=(-8, 6, 0)))): A.plant(m, f, (.95, 3.95, 0), 180, 'stand', None, 0, **p)
for f, e in ((1, 'determined'), (HIT + 2, 'open'), (25, 'shock')): m.face(f, e)
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
P = [(1, (1.50, -4.05, 1.62), (.10, 0, 1.38), 23), (6, (1.42, -3.75, 1.66), (.14, 0, 1.38), 23), (12, (1.16, -2.60, 1.78), (.30, 2, 1.30), 22.5), (18, (.92, -1.05, 1.95), (.9, 12, -.6), 22), (24, (1.15, .42, 2.25), (2.0, 24, -4.5), 21.5), (30, (1.50, 1.05, 2.80), (3.2, 34, -12), 21), (38, (1.80, 1.60, 3.65), (4.4, 42, -21.5), 21), (46, (2.00, 2.00, 4.40), (5.2, 46, -28), 21), (54, (2.10, 2.20, 4.90), (5.4, 47, -32), 21)]
def path(f):
    """Catmull-Rom through the points: one smooth move, no stops."""
    i = max(0, min(len(P) - 2, next((k for k in range(len(P) - 1) if P[k][0] <= f <= P[k + 1][0]), 0))); f0, f1 = P[i][0], P[i + 1][0]; t = (f - f0) / (f1 - f0)
    def g(j):
        q = [Vector((*P[max(0, min(len(P) - 1, i + k))][j], 0) if j < 3 else (P[max(0, min(len(P) - 1, i + k))][3], 0, 0, 0)) for k in (-1, 0, 1, 2)]; ts = [P[max(0, min(len(P) - 1, i + k))][0] for k in (-1, 0, 1, 2)]
        m0 = (q[2] - q[0]) / max(1, ts[2] - ts[0]) * (f1 - f0); m1 = (q[3] - q[1]) / max(1, ts[3] - ts[1]) * (f1 - f0); return q[1] * (2 * t ** 3 - 3 * t * t + 1) + m0 * (t ** 3 - 2 * t * t + t) + q[2] * (3 * t * t - 2 * t ** 3) + m1 * (t ** 3 - t * t)
    return g(1).xyz, g(2).xyz, g(3)[0]
for f in range(1, F + 3): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
