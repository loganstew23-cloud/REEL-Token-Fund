"""SHOT 06 (19.55-24.01 s, F54): I@4 nearly@6 yelled.@12 It@22 just@24 looked@27 so@30 happy@34 that@39 I@40 got@42 on@44 behind@46 it.@50
Night train: I open my mouth to yell and clap my hand over it @12; the camera slides along the carriage to the shadow, happy as a kid at the big window; I tiptoe up, drop into the seat behind it and hide behind a newspaper.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 54; KEYF = dict(a=12, b=32, c=53)
s = W.setup('night', spp, pct); T.anim_setup(F); Q.carriage(F)
# ---- camera: one slow slide along the carriage
def path(f): t = W.sm(11, 32, f) * .95 + (f - 1) / (F - 1) * .05; return Vector((-3.0, -3.35, 1.45)).lerp(Vector((.32, -3.84, 1.50)), t), Vector((-2.98, .2, 1.10)).lerp(Vector((.27, .2, .98)), t), 30
SX, SY = -.44, -.30                                      # my seat
Q.seat(SX, SY); [Q.seat(x, y) for x, y in ((-1.22, .72), (-2.75, .85), (-3.75, .85), (-4.9, .85), (2.9, .85), (3.8, .85))]
# ---- me
m = W.me(); W.no_shadow(m); X = -3.05; Y = -.55
A.plant(m, 1, (X, Y, 0), 52, 'stand', 'open', la=(6, 10), ra=(10, 14), head=(-2, 20, 0)); m.gaze(1, .7, 0)
A.plant(m, 4, (X, Y, 0), 52, 'stand', 'open', la=(-14, 16), ra=(20, 30), re=40, head=(-10, 20, 0), body=(-6, 0, 0))
A.plant(m, 8, (X, Y, 0), 52, 'stand', 'yell', la=(-20, 24), ra=(34, 128), re=10, head=(-14, 20, 0), body=(-4, 0, 0), ll=(12, 4), rl=(-12, 4)); A.plant(m, 10.4, (X, Y, 0), 52, 'stand', None, la=(-20, 26), ra=(38, 134), re=14, head=(-15, 20, 0), body=(-3, 0, 0), ll=(12, 4), rl=(-12, 4))
hush = dict(la=(70, 40, -40), le=60, ra=(80, -20, -60), re=60)
m.set_face('flat', 'eyes_wide', 'brow_worried', f=11.5); A.plant(m, 12, (X, Y, 0), 46, 'stand', None, head=(6, 10, 0), body=(8, 0, 0), **hush); A.plant(m, 14, (X, Y, 0), 46, 'stand', None, head=(2, 10, 0), body=(4, 0, 0), **hush); m.gaze(12, 0, 0); m.gaze(16, 1, 0)
A.plant(m, 20, (X, Y, 0), 48, 'stand', None, head=(2, 22, 3), body=(4, 0, 0), **hush); A.plant(m, 23, (X, Y, 0), 80, 'stand', 'worried', head=(0, 6, 0), la=(60, 4), le=70, ra=(60, 4), re=70)
ti = lambda f: dict(la=(58 + 8 * math.sin(f), 14), ra=(58 - 8 * math.sin(f), 14), le=76, re=76, body=(12, 0, 0), head=(-8, -8, 0))
A.walk(m, 24, 39, (X, Y, 0), (SX + .02, SY - .78, 0), 6, 92, ti, up=.05); A.plant(m, 41, (SX + .30, SY - .50, 0), 100, 'stand', None, la=(30, 24), ra=(30, 24), le=50, re=50, body=(14, 0, 0), head=(-6, 0, 0), lk=20, rk=20, ll=(12, 0), rl=(12, 0))
top = (SX + .02, SY, .46); RZ = 42
sit = lambda f, rz=RZ, **k: m.sit_at(top, rz, 'sit', f, **k)
pap = dict(la=(60, 40, -20), ra=(60, 40, -20), le=20, re=20)
sit(43.4, la=(20, 40), ra=(20, 40), le=20, re=20, body=(-6, 0, 0), head=(10, 0, 0)); sit(45, expr='flat', la=(38, 2), ra=(38, 2), le=50, re=50, head=(12, 10, 0)); sit(47.4, head=(16, 6, 0), **pap); sit(49, head=(16, 6, 0), **pap); sit(51, expr='open', head=(-4, 14, 0), **pap); sit(58, head=(-5, 16, 0), **pap); m.gaze(46, 0, 0); m.gaze(50.5, .9, .1)
# ---- newspaper: lies folded on the seat, opened in front of me
e, pl, pr = Q.newspaper(m.root); h = m.h
for f, loc, rot, op in ((-2, (0, -.55, .60), (-84, 0, 0), 84), (43, (0, -.55, .60), (-84, 0, 0), 84), (45, (0, -.46, .80), (-60, 0, 0), 60), (47.4, (0, -.54, 1.13), (-14, 0, 0), 16), (58, (0, -.54, 1.13), (-14, 0, 0), 14)):
    A.key_obj(e, f, loc, rot, .30 if f < 44 else 1.0); A.key_obj(pl, f, None, (0, 0, op)); A.key_obj(pr, f, None, (0, 0, -op))
B.show(e, 0, False); B.show(e, 43.4, True)
# ---- the shadow at the big window: hands on the glass, bounces, kicks one foot
c = W.shade(); c.rig.location = (1.05, .78, 0); f = 1; k = 0
while f <= F + 4:
    s_ = 1 if k % 2 else -1; hd = 26 * math.sin(k * .55)
    Q.move(c, f, x=.05 * s_, rz=166 + 5 * s_, ll=(0, 7), rl=(-6, 10), rk=16, la=(92, 40 + 22 * s_), ra=(88, 46 - 22 * s_), body=(6, 0, 6 * s_), head=(-10, hd, 7 * s_)); Q.move(c, f + 1.5, x=0, rz=166, ll=(0, 7), rl=(-14, 12), rk=78, la=(94, 34), ra=(90, 40), body=(6, 0, 0), head=(-14, hd, 0), up=.06); f += 3; k += 1
Q.oranges(1.10, -1.18, F, ((.45, -1.30, .30, 0), (.30, -1.62, .22, .5), (-2.3, -1.05, .35, 1))); Q.luggage(-1.45, -1.30, 14, 0); Q.luggage(-3.95, -1.0, -20, 1)
# ---- granny + passengers
g = B.Blocky('gran', 1.50, shirt='#b06af0', sleeves='#b06af0', accent='#ffd0ec', pants='#7a4a8a', skin='#f2c9a0', shoes='#e8505a', hair='#f0ecf6', hair_style='bun', outfit='vest')
gs = lambda f, **k: g.sit_at((-1.20, .72, .46), 78, 'sit', f, **dict(dict(la=(34, 0), ra=(34, 0), le=44, re=44), **k))
gs(1, expr='smile'); gs(26, head=(0, 0, 0)); gs(30, expr='open', head=(-4, 12, 0)); gs(39, head=(-4, 12, 0)); gs(43, head=(0, -40, 0)); gs(47, expr='open', head=(2, -42, 0)); gs(50, expr='flat', head=(24, -34, 0)); gs(58, head=(25, -34, 0)); g.gaze(29, .8, 0); g.gaze(42, -.6, 0); g.gaze(49, -.5, -.9)
for i, (x, y, k) in enumerate(((-3.75, .85, 4), (3.8, .85, 9))):
    q = W.folk(k); q.sit_at((x + .02, y, .46), 70, 'sit', 1, 'sleep' if i == 0 else 'smile', la=(34, 0), ra=(34, 0), le=44, re=44, head=(18, 0, 8)); q.sit_at((x + .02, y, .46), 70, 'sit', 30, None, la=(34, 0), ra=(34, 0), le=44, re=44, head=(22, 0, 10))
# ---- light: warm lamps, cool window, a street light that sweeps by every second
W.light('W1', (-3.1, -1.6, 1.95), 85, '#ffc070', .3); W.light('W2', (.3, -1.7, 1.95), 95, '#ffc070', .3); W.light('Cool', (1.2, 2.2, 1.6), 60, '#7a8aff', .5); w = W.light('Swp', (0, 2.0, 2.0), 170, '#ff9ad0', .2)
for n in range(-1, 5):
    for d, x in ((0, 7), (12.4, -8)): w.location.x = x; w.keyframe_insert('location', frame=n * 13 + d)
fl = W.face_light((-2.5, -2.6, 1.7), 80, '#ffd9b0')
for f in range(1, F + 3, 3): fl.location = (path(f)[0].x + .3, -2.7, 1.7); fl.keyframe_insert('location', frame=f)
cam = T.camera(*path(1)[:2], 30)
for f in range(1, F + 3, 2): l, k, le = path(f); T.cam_key(cam, f, l, k, lens=le)
W.finish(); Q.linear_mats(); A.linear([w]); A.render_block(s, mode, KEYF, __file__)
