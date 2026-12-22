"""SHOT 05 (F54): Everything below us was on fire, but up here, we had a whole city.
Over my shoulder and the porch rail, straight down on the burning world; then one crane move up and back: the whole flying city.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 54; KEYF = dict(a=10, b=31, c=52); rad = math.radians
s = W.setup('sky', spp, pct); Q.bluer_sky(); W.lava_sea(F=F); W.underlight(); T.anim_setup(F)
# ---- the burning world 260 m below: small cones with fountains, black islands with the rests of the old town
Z = -262
for k, (x, y, h, R, lk) in enumerate(((-34, 205, 70, 72, 2), (76, 262, 84, 84, 1), (6, 372, 100, 104, 2), (-150, 420, 130, 140, 1), (170, 520, 150, 150, 2), (40, 640, 170, 170, 1))): Q.burn_volcano(f'S{k}', (x, y, Z), h, R, k + 1, lk, F, .34, .95, 12, hi=k < 3, top_z=1.0)
Q.scorched([(-40, 92, 26), (52, 128, 30), (6, 246, 24), (-100, 250, 30), (120, 180, 34), (66, 420, 40), (-60, 480, 44), (150, 380, 40), (-20, 800, 70)], -260)
for k, (x, y, h, R, lk) in enumerate(((390, 1250, 470, 430, 1), (-250, 1500, 540, 480, 2), (760, 1900, 600, 560, 2), (170, 2500, 640, 600, 1), (-900, 2300, 700, 660, 1), (1250, 2700, 760, 720, 1))): Q.burn_volcano(f'B{k}', (x, y, Z), h, R, k + 7, lk, F, .36, .9, 16, hi=k < 1, drift=(.22, 0), top_z=1.7)
# ---- our house with the look-out deck: me and my sister lean on the rail, the lens looks down between us
h = W.my_house(fly=True); P = W.porch_set(h); Q.side_deck(h); Q.planter((5.6, -3.27, 0), (10.2, -3.27, 0), 1.05, h)
m = W.me(); k = W.kid(); m.root.parent = h; k.root.parent = h; MX, KX = 8.62, 10.02
RL = dict(la=(52, 10), ra=(52, 10), le=22, re=22)
for f, p, rz, ov, up in ((1, 'stand', 180, dict(RL, body=(13, 0, 0), head=(26, 0, 0)), 0), (12, 'stand', 180, dict(RL, body=(16, 0, 0), head=(30, 14, 0)), 0), (22, 'stand', 178, dict(RL, body=(14, 0, 0), head=(22, -14, 0)), 0), (30, 'stand', 180, dict(RL, body=(2, 0, 0), head=(-12, 0, 0)), 0), (37, 'wave_a', 160, dict(la=(50, 10), le=20), 0), (41, 'wave_b', 120, dict(la=(20, 10), le=20), 0), (45, 'wave_a', 70, dict(la=(20, 10), le=20), 0), (49, 'wave_b', 40, dict(la=(20, 10), le=20), 0), (54, 'wave_a', 30, dict(la=(20, 10), le=20), 0)): m.at(f, (MX, -.62, .5 + up), rz, p, None, **ov)
m.face(1, 'worried'); m.face(30, 'grin'); Q.tailflap(m, F)
KR = dict(la=(70, 6), ra=(70, 6), le=18, re=18)
for f, p, rz, ov, up in ((1, 'stand', 175, dict(KR, head=(16, -10, 0)), 0), (9, 'point', 178, dict(la=(70, 6), le=18, ra=(48, 0), head=(20, 0, 0)), 0), (20, 'point', 178, dict(la=(70, 6), le=18, ra=(42, 8), head=(20, 8, 0)), 0), (30, 'stand', 178, dict(KR, head=(-14, 0, 0)), 0), (34, 'cheer', 180, {}, .25), (38, 'cheer', 150, dict(lk=20, rk=20, ll=(10, 0), rl=(10, 0)), 0), (42, 'cheer', 110, {}, .28), (46, 'cheer', 60, dict(lk=20, rk=20, ll=(10, 0), rl=(10, 0)), 0), (50, 'cheer', 20, {}, .28), (54, 'cheer', 10, {}, 0)): k.at(f, (KX, -.52, .5 + up), rz, p, None, **ov)
k.face(1, 'shock'); k.face(30, 'grin')
# ---- the city: hand-placed for this lens so every depth is full and school + wheel stay clear
CITY = [(35, 14, -17, 1, -22), (17, 41, -15, 5, 12), (-16, 40, 2, 3, 24), (-7, 62, 14, 6, -10), (62, 98, 27, 7, -26), (-24, 92, -8, 2, 20), (30, 112, 25, 9, 8), (0, 122, 24, 4, 14), (74, 74, -16, 0, -24), (-46, 122, 26, 1, 22), (48, 132, -6, 8, -12), (12, 150, 40, 2, -8), (90, 150, 6, 3, -24), (-26, 164, 6, 5, 10), (58, 178, 48, 6, -12), (-70, 186, 14, 7, 24), (26, 196, 6, 1, 4), (-8, 214, 44, 0, -18), (100, 210, 40, 4, 10), (46, 236, 22, 5, 20), (-56, 236, 40, 8, -6), (14, 262, 24, 3, 14), (78, 262, 60, 2, -10),
        (-30, 82, -84, 2, 12), (46, 92, -96, 7, -14)]
r = random.Random(4)
for j, (x, y, z, i, rz) in enumerate(CITY):
    o = W.float_house(i, (x, y, z), 1.0, rz, name=f'c{j}'); W.bob(o, F, j * 1.7, .3, .9)
    if y < 126: Q.wavers([(-3.2 + 2.6 * q + r.uniform(-.5, .5), -1.3 - r.uniform(0, .6), 0, r.uniform(-25, 25)) for q in range(3)], j * 5, 1.12, o)
W.M('WheelW', '#12c9bd', .4); W.M('WheelP', '#fff4dc', .4)
sc = Q.isle('SchI', (10, 76, 0), 32, 26, [(-13, 8, 24, 7.6), (13, 9, 26, 8.2), (0, 12, 33, 8)], 0); W.school(sc, (-1, 2, 0), 10); W.bob(sc, F, 1, .2, .4); Q.swing(W.H['bell'], F)
Q.wavers([(x, y_, 0, r.uniform(-40, 40)) for x, y_ in ((-11, -8), (-8.5, -10), (-5, -8.5), (-2, -11), (1.5, -9), (4, -10.5), (7, -8), (-12, -3), (11, -7))], 71, 1.15, sc)
wh = Q.isle('WhI', (39, 58, -7), 34, 20, [(-15, 7, 26, 6.6), (15, 7, 24, 7.2)], 1); W.K.wheel('Wheel', (0, 0, 0), 12).parent = wh; W.H['wheel'] = W.K.H['wheel']; W.H['cabins'] = W.K.H['cabins']; Q.spin(F, .9); W.bob(wh, F, 2, .2, .4)
Q.wavers([(x, y_, 0, r.uniform(-40, 40)) for x, y_ in ((-11, -6), (-8, -7), (-4, -6), (3.5, -7), (6, -6), (10, -6), (12.5, -3))], 72, 1.15, wh)
for j, (px, py) in enumerate(((-14, -3), (14, 0), (-12, 4))): W.put(W.tree_mesh(j + 1), (px, py, 0), (0, 0, j), .8, wh); W.put(W.tree_mesh(j), (px, py - 3, 0), (0, 0, j), .8, sc)
BR = [((3.5, 8.8, 0), (12.6, 40, -15), 2.0), ((22, 43, -15), (30, 49, -7), .8), ((17, 50, -15), (10, 63.5, 0), 1.2), ((34, 66, -7), (25.4, 74, 0), .8), ((-5.5, 8, 0), (-14, 38, 2), 1.6), ((-11, 44, 2), (-5.4, 70, 0), 1.6), ((37, 19, -17), (42, 48.4, -7), 2.0), ((56, 62, -7), (68, 74, -16), 1.0)]
for j, (p, q, sg) in enumerate(BR):
    pos = W.bridge(f'br{j}', p, q, sg); d = Vector(q) - Vector(p); rz = math.degrees(math.atan2(d.x, -d.y)); Q.wavers([(*pos(t), rz + 90 * (1 if (j + int(t * 10)) % 2 else -1)) for t in (.3, .5, .75)], 80 + j, 1.1)
for j, (p, q) in enumerate((((-11, 42, 9), (-4, 78, 8)), ((21, 42, -9), (36, 52, 0)), ((13, 70, 12), (33, 58, 14)), ((-3, 64, 24), (4, 78, 14)), ((44, 58, 12), (62, 98, 36)))): Q.bunting(p, q, 2.6, 26, .95, None, f'bt{j}', j)
for j, (loc, d_) in enumerate((((13.5, -8, -15), (2, 2, 1)), ((-13, 12, -14), (4, 0, 1)), ((27, 26, -2), (-3, 2, 1)), ((22, 40, 21), (3, 1, 1.5)), ((-14, 52, 30), (3, 0, 1)), ((52, 70, 34), (-4, 0, 1)), ((36, 88, 14), (2, 3, 2)), ((12, 112, 44), (4, 0, 0)))): Q.basket(j, loc, 1.0, F, d_, people=j < 6)
W.city(F, 120, 5, False, False, False, keep=())
W.light('faceF', (9.3, 1.2, 1.4), 45, '#ffb070', .6, h); W.light('backF', (9.3, -4.6, 3.2), 110, '#ffe0c0', .8, h)
W.bob(h, F, .4, .10, .25)
cam = T.camera((0, -12, 2), (0, 0, 3), 26)
def path(f):
    t = max(0, (f - 1) / 25.0); g = T.ease(max(0, min(1, (f - 17) / 36.0))); u = .06 * min(1, t) * 0 + g ** 1.25
    loc = Vector((9.36, -.40 - .62 * t, 3.22 + .36 * t)).lerp(Vector((12.3, -39, 20.5)), u); pitch = -56 + 5 * min(t, 1.4) + 41.3 * T.ease(max(0, min(1, (f - 16) / 31.0))); yaw = 4 * g
    d = Vector((math.sin(rad(yaw)) * math.cos(rad(pitch)), math.cos(rad(yaw)) * math.cos(rad(pitch)), math.sin(rad(pitch)))); return loc, loc + d * 50, 24 + 2 * g
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
