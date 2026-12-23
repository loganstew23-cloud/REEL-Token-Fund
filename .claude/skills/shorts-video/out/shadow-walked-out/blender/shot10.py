"""SHOT 10 (F36): so@5 I@7 hugged@9 a@12 pole@13 until@22 it@25 looked@27 down.@30
From the tower top, past the shadow's shoulder and hat, down the lit cable: a tiny yellow dot clinging to a lamp post. The hat turns, the head bends down to me, its shoulders drop.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 36; KEYF = dict(a=6, b=26, c=35)
s = W.setup('bridge', spp, pct); T.anim_setup(F)
Q.bridge(F); Q.dress_top(F)
for o in list(W.H['linear']):                          # no cars beside me: they would give my size away
    if -352 < o.location.y < -262 and o.location.x > 0 or -335 < o.location.y < -285: [setattr(x, 'hide_render', True) for x in [o, *o.children_recursive]]
P = Q.POST; S0 = Q.SEAT_OLD; BIG = 5.8            # BIG: me + my post are drawn bigger, so I read from 210 m away
# ---- camera: slow push over its shoulder toward me
def path(f):
    t = W.sm(-8, 44, f); ey = Vector((2.62, -148.1, 195.75)).lerp(Vector((2.44, -149.75, 195.22)), t); me_ = Vector((P.x, P.y, P.z + 3)); d = (me_ - ey).normalized()
    side = Vector((-1, 0, 0)); up = Vector((0, 0, 1)); return ey, ey + d * 10 + side * (1.05 - .08 * t) + up * (.1 - .75 * t), 34 + 18 * t
# ---- the shadow on the beam, big and near on the right
c = W.shade()
def sit(f, lg=0, **o):
    d = dict(ll=(88, 9), rl=(88, 9), lk=82 + 2 * lg, rk=82 - 2 * lg, la=(-14, 22), ra=(-14, 22), le=6, re=6); d.update(o); c.sit_at(S0, 0, 'sit', f, **d)
sit(1, 5, head=(-6, -34, 0), body=(-4, 0, 0)); sit(9, -5, head=(-8, -30, 4), body=(-5, 0, 0)); sit(18, 4, head=(-6, -36, 0), body=(-4, 0, 0)); sit(20.5, 2, head=(-8, -38, -3), body=(-5, 0, 0))
sit(23.5, 0, head=(-4, 8, 4), body=(-3, 3, 0)); sit(25, 0, head=(4, 14, 2), body=(0, 4, 0)); sit(27.4, 0, head=(24, 27, 4), body=(11, 5, -2), la=(-6, 20), ra=(-6, 20)); sit(29, 0, head=(20, 27, 4), body=(9, 5, -2), la=(-6, 20), ra=(-6, 20))
sit(31, 0, head=(24, 28, 6), body=(15, 5, -3), la=(4, 9), ra=(4, 9), le=14, re=14); sit(40, 0, head=(25, 28, 8), body=(16, 5, -3), la=(5, 8), ra=(5, 8), le=16, re=16)
# ---- me, far below
m = W.me(); W.no_shadow(m); m.root.scale = (BIG,) * 3; pm = W.put(Q.post_mesh(), P + Vector((0, 0, 0)), (0, 0, math.radians(90)), BIG)
for k in range(2 * F + 6): f = 1 + k * .5; Q.hug(m, f, P, 150, z=.16 * BIG, s=BIG, shake=1.6 if k % 2 else -1.6, head=(-38, -20, 0), expr='worried' if k == 0 else None)
W.light('MeL', P + Vector((-2.0, 7, 12)), 16000, '#ffd9a0', .6)
W.light('Rim', (6.0, -152.8, 195.4), 45, '#ff9a5a', .5)
Q.cam_path(path, F); W.finish(); A.render_block(s, mode, KEYF, __file__)
