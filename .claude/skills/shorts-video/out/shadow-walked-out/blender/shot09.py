"""SHOT 09 (F62): After@5 that,@9 it@11 climbed@13 a@17 bridge,@19 and@28 that's@30 where@33 it@34 lost@36 me.@40 I@48 can't@50 do@53 heights,@55
My shadow strolls up the giant cable like a staircase, hands at its pockets. One long crane down the cable to its foot: I run in, take two steps up, look over the edge (62 m of air, black water), back off, shake my head and cling to the lowest lamp post. The tower leans over tiny me.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 62; KEYF = dict(a=13, b=44, c=60)
s = W.setup('bridge', spp, pct); T.anim_setup(F)
Q.bridge(F); D = W.DECK; P = Q.POST
# ---- camera: one crane, down along the cable, outside the bridge
def path(f):
    t = W.sm(4, 50, f) * .94 + (f - 1) / (F - 1) * .06
    return Vector((11.2, -296.3, D + 16.6)).lerp(Vector((10.0, -318.5, D + 2.95)), t), Vector((8.1, -290.6, D + 18.0)).lerp(Vector((6.75, -308.6, D + 3.60)), t), 27 - 5.0 * t
# ---- the shadow: up, relaxed, never looks back
c = W.shade(); D0, D1 = 20.6, 31.5
def st(f): k = math.sin(math.tau * f / 9); return dict(la=(-12 + 10 * k, 20), ra=(-12 - 10 * k, 20), le=34, re=34, head=(-9, 16 * math.sin(f / 9), 5))
Q.climb(c, -1, F + 3, D0, D1, over=st)
# ---- me: run in, two steps up, look down, back off, cling
m = W.me(); W.no_shadow(m); Z = D
if True:
    A.walk(m, 1, 28, (6.9, -345, Z), (6.9, -338, Z), 9, 180)
    B.run(m, 28, 38, (7.0, -324.5, Z), (7.95, Q.FOOT_Y - .1, Z), period=6, rot_z=180 - 5, expr='open')
    B.run(m, 38.5, 42, Q.ctop(-.05), Q.ctop(1.15), period=7, rot_z=180, expr='open')
    E_ = Q.ctop(1.15); EE = E_ + Vector((.10, 0, 0)); sl = dict(ll=(30, 0), lk=46)
    A.plant(m, 43.3, EE, 100, 'stand', 'open', la=(24, 40), ra=(24, 40), body=(14, 0, 0), head=(20, 10, 0), **sl)
    A.plant(m, 45, EE, 62, 'stand', 'shock', la=(10, 72), ra=(10, 72), le=20, re=20, body=(22, 0, 0), head=(26, 6, 0), **sl)
    A.plant(m, 46.2, EE, 62, 'stand', None, la=(-24, 98), ra=(20, 84), le=20, re=20, body=(12, 0, 8), head=(22, 6, 0), **sl)
    A.plant(m, 47.4, EE, 58, 'stand', 'scream', la=(20, 84), ra=(-24, 98), le=20, re=20, body=(-8, 0, -8), head=(-4, -14, 0), **sl)
    w0 = Q.ctop(-.02) + Vector((-.15, 0, 0)); w1 = Vector((P.x + .05, P.y + .62, Z))
    B.run(m, 48.2, 50.4, EE, w0, period=5, rot_z=60, expr='shock')
    Q.LK.gait(m, 50.8, 53.4, w0, w1, 'run', 5, 24, 'worried', over=lambda f: dict(head=(0, 30 if f % 2 else -30, 0)))
    RZ = -14
    for k in range(20):
        f = 55 + k * .5; sh = (2.2 if k % 2 else -2.2) if k > 1 else 0
        Q.hug(m, f, P, RZ, z=.0 if k == 0 else .16, shake=sh, head=(2, 44 if k < 7 else (52 if k % 4 < 2 else 46), 6), expr='worried' if k == 0 else None)
    m.gaze(56, .2, -.6); m.gaze(60, .7, .7)
L = W.light('PostL', P + Vector((.62, 0, 3.0)), 90, '#ffd49a', .25); W.face_light((9.0, -317.6, D + 2.4), 60, '#ffd9b0')
W.light('ShadBack', Q.ctop(33) + Vector((-3, 3, 5)), 500, '#ff9a5a', .6)
Q.cam_path(path, F); W.finish(); A.render_block(s, mode, KEYF, __file__)
