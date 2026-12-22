"""SHOT 09 (32.55-37.15 s, F55): We only saw the volcanoes. And they were all starting to lean the same way.
Dark ash world, lookout end of our porch: me at the brass telescope, kid at the rail, rows of glowing volcanoes below. @33-50 every one of them bends slowly to the right; me swings away from the telescope, turns to the kid, points.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time()
import world as W, kit_q3 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 55; KEYF = dict(a=10, b=40, c=53); rad = math.radians; M = W.M
s = W.setup('ash', spp, pct); hz = list(T.HAZE); T.HAZE[:] = [B.lin('#a03a68'), 300, 1700, .93]; W.lava_sea(-260, F); T.HAZE[:] = hz; Q.lookout()
# ---- rows of volcanoes standing in the lava sea
SPOT = [(-92, 330, 0), (66, 345, 0), (-190, 540, 1), (-18, 560, 1), (158, 535, 1), (-300, 850, 2), (-100, 870, 2), (98, 860, 2), (296, 845, 2), (-400, 1300, 3), (-190, 1330, 3), (30, 1310, 3), (250, 1320, 3), (460, 1300, 3)]
V = []
for i, (x, y, row) in enumerate(SPOT):
    h = [168, 200, 226, 250][row] * [1, 1.06, .95][i % 3]; v = W.volcano(f'V{i}', (x, y, -261), h, h * .60, i + 3, [2, 1, 2, 1][(i + row) % 4], cap=False, ns=120 if row < 2 else 80, nr=40 if row < 2 else 28)
    W.erupt(v, -40, plume=0, F=F, reach=.92); Q.fix_rest(v); Q.column(v, F, [.62, .75, .8, .9][row], [13, 12, 10, 8][row], .8, 34, i); V.append(v); f0 = 32 + row * 1.2 + (i % 3) * .5
    for t, q in ((0, 0), (4, .05), (8, .19), (12, .37), (16, .54), (20, .66), (25, .74)): W.lean(v, f0 + t, q)
    if row < 2: Q.crumble(v, f0 + 7, 10, i, F)
    if row > 1: bpy.data.objects.remove(v['light'])
T.anim_setup(F)
W.ash_deck(170, F, 60, (-500, 500), (60, 1500), (60, 110), drift=(14, 0)); W.black_snow(F, (-6, 6, 3.6, 26), (-6, 12), 700)
# ---- lookout dressing: lantern string on the rail, crate with cocoa + lantern, fern, coil of rope
W.garland((-3, 6.28, 1.40), (0, 6.28, 1.40), 4, .10, name='gA', s=.62); W.garland((0, 6.28, 1.40), (3, 6.28, 1.40), 4, .10, name='gB', s=.62)
Q.dress(1.22, 4.72); Q.rug((-.50, 4.75, .5), 1.05)
W.light('warm', (1.6, 4.2, 3.3), 170, '#ffb45a', .5); W.light('face', (-.9, 2.6, 3.0), 120, '#ffdcb8', .7); W.light('lavaR', (2.5, 11.5, -1.0), 420, '#ff6a2a', 1.5)
# ---- telescope: pans slowly, then he lets go and it dips
PIV = Vector((.62, 5.52, 1.90)); tele = Q.telescope(PIV, -30, -10); TP = [(1, -34, -10), (12, -30, -10), (20, -38, -9), (30, -38, -9), (34, -40, -12), (38, -46, -34), (42, -44, -25), (46, -45, -30), (55, -45, -29)]
for f, y, p in TP: A.key_obj(tele, f, rot=(p, 0, y))
def tube(f, t, off=(0, 0, 0), x=0, z=0):                                                       # world point on the tube at frame f
    for (f0, y0, p0), (f1, y1, p1) in zip(TP, TP[1:]):
        if f <= f1: u = T.ease((f - f0) / (f1 - f0)); y, p = y0 + (y1 - y0) * u, p0 + (p1 - p0) * u; break
    return Q.MX(PIV, (rad(p), 0, rad(y))) @ Vector((x, t, z)) + Vector(off), y
me, kid = W.me(), W.kid()
def look(f, **k):                                                                    # eye on the eyepiece, hands on the tube
    e, y = tube(f, -.64); d = Vector((-math.sin(rad(y)), math.cos(rad(y)), 0)); sd = Vector((d.y, -d.x, 0)); p = e - d * .235 - sd * .075
    Q.act(me, f, (p.x, p.y, .5), 180 + y, 'stand', None, L=tube(f, -.47, x=-.33, z=-.16)[0], R=tube(f, -.47, x=.33, z=-.16)[0], **k); return p
for f in (1, 6, 12, 16, 20, 25, 30): p = look(f, head=(9, 0, 0))
p = (p.x, p.y, .5); q = (-.02, 4.92, .5)
Q.act(me, 32, p, 140, 'stand', 'open', L=tube(32, -.47, x=-.33, z=-.16)[0], R=tube(32, -.47, x=.33, z=-.16)[0], head=(-10, 0, 0), body=(-3, 0, 0))
Q.act(me, 35, (.06, 4.98, .5), 132, 'stand', 'shock', ra=(74, 6), re=20, la=(24, 14), le=40, head=(-6, 0, 0), body=(-5, 0, 0), rl=(-14, 0), rk=12)
Q.act(me, 39, q, 118, 'stand', None, la=(20, 16), le=50, ra=(24, 14), re=46, head=(2, 6, 10), body=(-4, 0, 0))
Q.act(me, 43, q, 112, 'stand', 'worried', la=(20, 14), le=50, ra=(24, 14), re=46, head=(4, 8, 16), body=(0, 0, 4))
Q.act(me, 46, q, 34, 'stand', None, la=(30, 30), le=60, ra=(16, 10), re=40, head=(-12, -40, 0))
Q.act(me, 49, q, -6, 'stand', 'shock', la=(6, 112), le=0, ra=(16, 12), re=40, head=(-20, -36, 0), body=(-3, 0, 6))
Q.act(me, 52, q, 0, 'stand', None, la=(4, 100), le=0, ra=(18, 12), re=46, head=(-18, -34, 0), body=(-3, 0, 3))
Q.act(me, 55, q, 0, 'stand', None, la=(6, 106), le=0, ra=(16, 12), re=40, head=(-20, -38, 3), body=(-3, 0, 5))
for f, e in ((1, 'flat'),): me.face(f, e)
Q.flutter(me, F, .7)
# ---- kid: leans on the rail, counts volcanoes, jumps back, looks at me, then where I point
k0 = (-1.12, 6.02, .5); k1 = (-1.35, 5.42, .5); RL = lambda x: (x, 6.36, 1.58)
Q.act(kid, 1, k0, 172, 'stand', 'flat', L=RL(-1.44), R=RL(-.80), head=(4, -8, 0), body=(8, 0, 0))
Q.act(kid, 6, k0, 172, 'stand', None, L=RL(-1.44), R=RL(-.80), head=(4, 10, 6), body=(8, 0, 0))
Q.act(kid, 10, k0, 164, 'stand', 'open', L=RL(-1.44), ra=(98, 4), re=0, head=(-2, -14, 0), body=(5, 0, 0), up=.0)
Q.act(kid, 15, k0, 150, 'stand', None, L=RL(-1.44), ra=(94, 8), re=0, head=(-2, -10, 0), body=(5, 0, 0))
Q.act(kid, 20, k0, 164, 'stand', 'flat', L=RL(-1.44), R=RL(-.80), head=(6, 4, 0), body=(8, 0, 0))
Q.act(kid, 32, k0, 166, 'stand', None, L=RL(-1.44), R=RL(-.80), head=(4, -6, 4), body=(8, 0, 0))
Q.act(kid, 35, (-1.2, 5.7, .5), 160, 'stand', 'shock', la=(60, 30), le=60, ra=(60, 30), re=60, head=(-8, -10, 0), body=(-6, 0, 0), up=.14)
Q.act(kid, 38, k1, 140, 'stand', None, la=(52, 14), le=95, ra=(52, 14), re=95, head=(-2, -10, 12), body=(-3, 0, 4))
Q.act(kid, 44, k1, 112, 'stand', 'worried', la=(50, 12), le=95, ra=(50, 12), re=95, head=(-4, -14, 20), body=(0, 0, 7))
Q.act(kid, 48, (-1.2, 4.95, .5), 78, 'stand', None, la=(56, 8), le=60, ra=(56, 8), re=60, head=(-20, 0, 0))
Q.act(kid, 52, (-1.08, 4.8, .5), 96, 'stand', 'shock', la=(62, 4), le=30, ra=(66, 4), re=30, head=(-8, 6, 6), body=(4, 0, 0))
Q.act(kid, 55, (-1.08, 4.8, .5), 98, 'stand', None, la=(62, 4), le=34, ra=(66, 4), re=34, head=(-8, 6, 9), body=(4, 0, 0))
cam = T.camera((0, -2, 3), (0, 40, 0), 27)
def path(f): t = (f - 1) / (F - 1.0); u = .35 * t + .65 * T.ease(min(1, max(0, t))); return Vector((.10, .15 + 1.0 * u, 3.45 + .55 * u)), Vector((.10, 40, -5.2 - .6 * u))
for f in range(1, F + 3, 2): l, t = path(f); T.cam_key(cam, f, l, t, lens=27)
W.finish(); print('built', round(time.time() - t0), 's'); A.render_block(s, mode, KEYF, __file__)
