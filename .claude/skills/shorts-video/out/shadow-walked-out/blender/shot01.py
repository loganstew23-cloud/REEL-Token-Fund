"""SHOT 01 (0-2.97 s, F36): What@2 would@4 you@7 do@10 if@13 your@15 shadow@18 got@23 up@25 and@27 left?@29
HOOK: low evening sun, wet shopping street. I walk home, my long shadow copies me on the ground; then it peels itself off the road, stands up as tall as a house, dusts off its hands, turns and walks away up the street. I look up at it, mouth open.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 36; KEYF = dict(a=5, b=20, c=29)
s = W.setup('evening', spp, pct); T.anim_setup(F)
W.street(F, -7, 91, 1, 1.0, strings=False)
for k in range(5): W.lanterns((-6.4, 34 + k * 11, 8.6), (6.4, 35 + k * 11, 8.2), 8, .9)
# ---- camera: one move, back and up-tilt, so the thing that stands up fits
def path(f): t = W.sm(6, 27, f) * .85 + (f - 1) / (F - 1) * .15; return Vector((.55, -4.6, 2.75)).lerp(Vector((.95, -6.3, 1.15)), t), Vector((.75, 3.4, 1.25)).lerp(Vector((.25, 9, 6.1)), t), 23 - 2.0 * t
# ---- me: walk home, stop, slowly look round and up
m = W.me(); W.no_shadow(m); X = -.55; A.walk(m, 1, 13, (X, 1.5, 0), (X, 0, 0), 9, 0, dict(head=(2, 6, 0)), expr='smile')
A.plant(m, 15, (X, 0, 0), 0, 'stand', 'flat', head=(6, 24, 0)); m.gaze(16, -.8, -.3); A.plant(m, 19, (X, 0, 0), 24, 'stand', 'open', head=(4, 50, 0), la=(6, 14), ra=(6, 14))
A.plant(m, 24, (X, 0, 0), 38, 'stand', 'shock', head=(-22, 48, 0), body=(-5, 0, 0), la=(24, 30), ra=(24, 30), le=50, re=50); A.plant(m, 29, (X, 0, 0), 38, 'stand', None, head=(-27, 44, 0), body=(-8, 0, 0), la=(28, 34), ra=(28, 34), le=58, re=58); A.plant(m, 37, (X, 0, 0), 38, 'stand', None, head=(-24, 52, 0), body=(-7, 0, 0), la=(26, 32), ra=(26, 32), le=54, re=54)
# ---- the shadow: long and flat at my feet, copies the walk, stops, peels off, stands, dusts off, leaves
c = W.shade(t=.012, hat=None, hair='#101011'); S_ = 6.8; Y1 = 10.0
B.walk(c, 1, 13, (0, 0, 0), (0, 0, 0), rot_z=0, period=9); c.at(15, (0, 0, 0), 0, 'stand')
RZ = -24; G = lambda f: (X + .04, 1.5 * (1 - (f - 1) / 12) + .12, .03)            # lies to the right-hand back side, clear of me
for f in range(1, 14, 2): W.lay(c, f, G(f), RZ, 90, .004, 4.6, 1.25)
W.lay(c, 15, G(13), RZ, 90, .004, 4.6, 1.25)
for f, x, y, rz, tl, th, sz, wd in ((17, .1, .9, -20, 86, .02, 5.0, 2.0), (19.5, .7, 4.2, -14, 60, .25, 5.8, 4.2), (22, 1.0, 8.0, -7, 25, .7, 6.4, 6.0), (24, 1.1, Y1, 0, -5, 1, S_ * 1.03, S_), (25.5, 1.1, Y1, 0, 0, 1, S_, S_), (38, 1.1, Y1, 0, 0, 1, S_, S_)): W.lay(c, f, (x, y, .02), rz, tl, th, sz, wd)
for f, v in ((1, 0), (16, 0), (20, 1)): W.rim(c, f, v)
c.at(17, pose='stand', la=(0, 24), ra=(0, 24), head=(0, 0, 0)); c.at(19.5, pose='stand', la=(-30, 40), ra=(-30, 40), le=30, re=30, head=(24, 0, 0), body=(16, 0, 0)); c.at(22, pose='stand', la=(-12, 34), ra=(-12, 34), le=20, re=20, head=(20, 0, 0), body=(10, 0, 0)); c.at(24.5, pose='stand', la=(0, 16), ra=(0, 16), head=(-10, 0, 0), body=(-5, 0, 0))
c.at(26, pose='stand', la=(62, -16), ra=(74, -14), le=66, re=50, head=(14, 0, 0)); c.at(27.2, pose='stand', la=(76, -14), ra=(58, -16), le=50, re=68, head=(14, 0, 0)); c.at(28.4, pose='stand', la=(60, -16), ra=(74, -14), le=68, re=50, head=(8, 0, 5))
c.at(29.6, (0, 0, 0), 60, 'stand', la=(16, 10), ra=(-14, 10), le=20, re=20, head=(-6, 20, 0), ll=(14, 0), rl=(-10, 0), lk=16); B.walk(c, 31, 39, (0, .02, 0), (-.62, .42, 0), rot_z=-122 + 360, period=9)
# ---- foreground detail near the lens, warm light on my face
W.potplant(-1.55, -2.15, 0, 1.0, 1); W.scooter(-4.7, 2.2, rz=16, c='#ffb02e'); W.face_light((1.9, -2.6, 2.3), 75, '#ffc890'); W.crowd([(-5.2, 13, .16, 30), (5.3, 17, .16, -40), (5.0, 9.5, .16, -30), (-5.4, 21, .16, 20), (-4.9, 6.5, .16, 40)], ('idle', 'point', 'scream', 'stand'), ('open', 'shock'), 3)
cam = T.camera(*path(1)[:2], 23)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
