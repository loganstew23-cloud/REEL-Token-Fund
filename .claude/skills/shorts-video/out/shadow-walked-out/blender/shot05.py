"""SHOT 05 (15.32-19.55 s, F51): That@5 night,@7 I@10 went@12 looking,@14 and@23 there@25 it@27 was,@29 waiting@37 for@41 a@43 train.@44
Wet neon street at night: I look behind a vending machine and under a bench with a flashlight, then look up: high over the street stands the shadow on an elevated platform, in front of a glowing clock, with a suitcase; the train slides in behind it.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=17, b=26, c=49)
s = W.setup('night', spp, pct); T.anim_setup(F); W.street(F, cross=7.5, strings=False, lights=False)
PY, PZ = 5.2, 5.2; Q.station(PY, PZ); SX = .15; Q.clock(SX + .05, PY + 2.2, PZ + 1.50, 1.12, F, .3)
# ---- camera: from my back up to the platform, one rise
def path(f): t = W.sm(20, 46, f) * .94 + (f - 1) / (F - 1) * .06; return Vector((-.85, -5.0, 1.40)).lerp(Vector((.30, -1.3, 5.75)), t), Vector((-1.55, 1.6, 1.62)).lerp(Vector((.16, 5.6, 6.35)), t), 25 + 15 * t
# ---- me: peek behind the machine, under the bench, then up
m = W.me(); W.no_shadow(m); Q.flashlight(m, 'R', 90); W.vending(-3.05, .75, 0, 12, '#33a6e0'); Q.bench(-1.75, -1.75, 0, 180, False); W.potplant(-.42, -2.55, 0, 1.0, 1)
A.walk(m, 1, 5, (-1.5, -.55, 0), (-1.85, .1, 0), 8, -160, dict(ra=(66, 2), re=20), expr='worried')
A.plant(m, 7.5, (-1.9, .2, 0), -140, 'stand', None, ra=(74, 6), re=6, la=(30, 20), le=60, body=(16, 0, 10), head=(0, -14, 8), ll=(10, 8), rl=(-10, 8)); m.gaze(7, -.4, 0)
A.plant(m, 10, (-1.9, .2, 0), -132, 'stand', None, ra=(80, 14), re=0, la=(30, 24), le=60, body=(18, 0, 12), head=(0, -20, 10), ll=(12, 8), rl=(-12, 8))
A.plant(m, 12.4, (-1.8, -.35, 0), -40, 'stand', 'flat', ra=(50, 4), re=24, la=(20, 14), le=40, ll=(14, 4), rl=(-10, 4), lk=20)
low = dict(ll=(62, 12), rl=(62, 12), lk=92, rk=92, la=(34, 20), le=40)
A.plant(m, 14.5, (-1.75, -.72, 0), 4, 'stand', 'worried', ra=(26, 4), re=10, body=(44, 0, 0), head=(-14, 0, 0), **low); m.gaze(14, 0, -.6); A.plant(m, 17, (-1.75, -.72, 0), 4, 'stand', None, ra=(30, 14), re=6, body=(47, 0, 0), head=(-12, 14, 4), **low); A.plant(m, 19.5, (-1.75, -.72, 0), 4, 'stand', None, ra=(30, -10), re=6, body=(46, 0, 0), head=(-12, -14, -4), **low)
A.plant(m, 22, (-1.6, -.55, 0), 70, 'stand', 'flat', ra=(30, 6), re=20, body=(10, 0, 0), head=(-10, 20, 0)); m.gaze(21, 0, .3)
A.plant(m, 24, (-1.3, -.3, 0), 150, 'stand', 'shock', ra=(12, 10), re=16, la=(14, 14), le=20, head=(-20, 20, 0), body=(-4, 0, 0)); m.gaze(23, 0, .9)
for f, h in ((26, (-34, 14, 0)), (31, (-32, 12, 0)), (55, (-36, 12, 0))): A.plant(m, f, (-1.3, -.3, 0), 164, 'stand', None, ra=(8, 14), re=8, la=(18, 26), le=24, head=h, body=(-8, 0, 0))
# ---- the shadow: waits, taps a foot, checks its wrist, turns to the train
c = W.shade(hatc='#ff4f3c'); c.rig.location = (SX, PY + .62, PZ); Q.suitcase(c, 'R', 1.1)
rest = dict(ra=(0, 12), la=(0, 14), rl=(0, 9), body=(0, 0, -3))
f = 1
while f < 30: Q.move(c, f, rz=-26, ll=(16, 14), lk=8, head=(4, 0, 4), **rest); Q.move(c, f + 1.5, rz=-26, ll=(24, 14), lk=30, head=(0, 0, 3), **rest); f += 3
W_ = dict(ra=(0, 12), la=(46, 34), le=96, lo=-20, rl=(0, 9), body=(4, 0, -4))
Q.move(c, 32, rz=-22, ll=(16, 14), lk=8, head=(20, 24, 0), **W_); Q.move(c, 34, rz=-22, ll=(24, 14), lk=30, head=(24, 26, 0), **W_); Q.move(c, 36, rz=-22, ll=(16, 14), lk=8, head=(22, 26, 0), **W_); Q.move(c, 38, rz=-22, ll=(24, 14), lk=26, head=(16, 10, 0), **W_)
Q.move(c, 41, rz=-34, ll=(10, 12), lk=6, head=(-4, -34, 0), ra=(0, 12), la=(10, 20), rl=(0, 9), body=(0, 0, 0)); Q.move(c, 44, rz=-40, ll=(10, 14), lk=6, head=(-6, -38, 6), ra=(0, 14), la=(10, 128), lo=24, rl=(0, 10), body=(-4, 0, 5)); Q.move(c, 48, rz=-40, ll=(12, 14), lk=8, head=(-2, -36, 8), ra=(0, 16), la=(6, 140), lo=6, rl=(0, 10), body=(-4, 0, 6)); Q.move(c, 55, rz=-40, ll=(12, 14), lk=8, head=(0, -36, 9), ra=(0, 16), la=(6, 134), lo=20, rl=(0, 10), body=(-5, 0, 7))
# ---- the train slides in behind it, its lamps sweep the platform
t = Q.train(PY + 2.7 + 1.75, PZ - .62, 3); sw = W.light('Sweep', (0, -2.2, 2.0), 520, '#ffe0a0', .4, t)
for f, x in ((-2, -40), (30, -26), (36, -14), (40, -5.5), (44, 2.5), (48, 7.2), (52, 9.2), (56, 10)): t.location.x = x; t.keyframe_insert('location', frame=f)
for i, (x, rz, p, k) in enumerate(((-2.35, -20, 'phone', 3), (2.55, 25, 'idle', 6))): q = W.folk(k); q.at(1, (x, PY + 1.0, PZ), rz, p, 'smile'); q.at(38, pose=p); q.at(43, (x, PY + 1.0, PZ), rz - 30, 'stand', 'open', head=(0, -25, 0)); q.at(55, pose='stand', head=(0, -25, 0))
W.potplant(3.3, PY + .5, PZ, 1.0, 1); W.face_light((-1.5, -3.3, 1.9), 170, '#ffd0a0'); W.light('LA', (-4.2, 3.4, 3.2), 330, '#ff5a9a', .5); W.light('LB', (4.3, 1.4, 3.0), 330, '#38dce6', .5); W.light('LC', (1.9, 5.3, 8.0), 260, '#ffc880', .4); W.lanterns((-4.7, PY - .2, 4.5), (4.7, PY - .2, 4.5), 9, .35, s=.8); W.lanterns((-6.4, 13.5, 6.2), (6.4, 14.2, 6.0), 8, .9)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, k, le = path(f); T.cam_key(cam, f, l, k, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
