"""SHOT 15 (F51): But@4 I forgot@7 to ask@13 one thing:@19 Does@28 the baby@32 have a brother?@40
LOOP: the beam of shot 1 at night. I chew happily, stop (@13-19), the clouds open (@28) and a hand in a BLUE striped sleeve closes round the Moon (@40-46) exactly where and how the purple one took the Sun; last frame = shot 1 at its grip.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=8, b=36, c=49); rad = math.radians; Z = 168.0
c0 = list(W.MODES['city']); c0[0], c0[1], c0[2], c0[11] = '#0a1650', '#1f3f96', '#4a55b0', .34; W.MODES['city'] = tuple(c0)   # calm deep-blue night, only a breath of northern lights
s = W.setup('city', spp, pct); T.anim_setup(F); W.city(F, eye=(0, -6, Z + 2), room=9.0)
W.state(None, night=1.0, frost=0.0, lit=1.0)
# ---- camera: shot 1's slow push; it ENDS exactly on shot 1's framing at its grip (f10.5), so the loop cut lands on the same picture
CAM0, CAM1 = Vector((.55, -7.1, Z + 1.75)), Vector((.15, -6.1, Z + 2.15))
def path01(f): t = T.ease((f - 1) / 40) * .6 + (f - 1) / 40 * .4; return CAM0.lerp(CAM1, t), Vector((.5, 60, Z + 10.5 + 3.0 * t)), 25
E_, L_ = path01(10.5)[:2]; S_ = Vector((.95, -8.05, Z + 1.42))
def path(f): t = min(1, T.ease((f - 1) / 49) * .6 + (f - 1) / 49 * .4); return S_.lerp(E_, t), Vector((.5, 60, Z + 8.6)).lerp(L_, t), 25
# ---- Moon + the brother's hand
mo, ball = Q.moon(W.SUN, W.SUN_R, E_); h = W.hand('Brother', W.SUN_R, sleeve='#2f7df0', cuff='#ffffff', stripe='#d9f0ff'); S0 = W.SUN; RZ = 28
for f, dz, dx, g, rz in ((1, 1150, 40, 0, -8), (26, 1150, 40, 0, -8), (31, 560, 32, 0, -8), (36, 215, 24, 0, -8), (40.5, 40, 6, .05, -3), (43, 6, 0, .5, 0), (45.5, 0, 0, 1, 0), (47, 0, 0, 1.03, -2), (49, 0, 0, 1.0, 0), (54, 0, 0, 1.02, 7)):
    h.at(f, S0 + Vector((dx, 0, dz)), RZ + rz); h.grip(f, g)
for f, z, r_ in ((1, 0, 0), (43, 0, 0), (45, -5, -2), (47, 1, -2), (49, 0, 0), (54, 0, 7)): mo.location = S0 + Vector((0, 0, z)); mo.keyframe_insert('location', frame=f); ball.rotation_euler = (0, 0, rad(20 + r_)); ball.keyframe_insert('rotation_euler', frame=f)

W.aurora(F)
CL = ((60, 790, 900, 165), (-90, 830, 930, 150), (190, 860, 930, 160), (0, 700, 960, 140), (-330, 900, 640, 95), (340, 1000, 560, 90), (-420, 1300, 420, 120), (480, 1400, 380, 120))
for k, (x, y, z, sz) in enumerate(CL):
    c = B.cloud(f'cl{k}', (x, y, z), sz, 40 + k, 14); d = [(-70, 10), (-90, 5), (90, 8), (40, 45)][k] if k < 4 else (12 * (1 if x > 0 else -1), 0)
    for f, t in ((1, -.12), (26, 0), (32, .75), (38, 1), (53, 1.1)): c.location = (x + d[0] * t, y, z + d[1] * t); c.keyframe_insert('location', frame=f)
bl = W.blimp((-92, 330, Z + 62), rz=70); [(setattr(bl, 'location', (-122 + f * .5, 330, Z + 62)), bl.keyframe_insert('location', frame=f)) for f in (1, 53)]
# ---- steel frame (same as shot 1)
W.beam((-9, 0, Z), (9, 0, Z)); W.beam((-4.4, 0, Z - .3), (-4.4, 34, Z - .3)); W.beam((5.2, 0, Z - .3), (5.2, 34, Z - .3)); W.beam((-4.4, 9, Z), (5.2, 9, Z), .5)
for x in (-4.4, 5.2): W.beam((x, 9, Z - 60), (x, 9, Z + .2), .6)
T0 = Z + .31
# ---- me
BR = B.mat('Bread', '#e8b468', .9); ST_ = B.empty('sand'); [setattr(o, 'parent', ST_) for o in (B.rbox('sb1', (.26, .17, .045), (0, 0, .045), BR, None, .02), B.rbox('sb2', (.26, .17, .045), (0, 0, -.045), BR, None, .02), B.rbox('sl', (.29, .20, .022), (0, 0, .012), B.mat('Lettuce', '#6fd04a', .7), None, .01), B.rbox('st', (.27, .18, .022), (0, 0, -.012), B.mat('Tomato', '#ff4a3a', .5), None, .01))]
m = W.me(scarf_=False, lamp=False); BT.hold(m, ST_, 'R', (0, -.05, -1.28), (rad(-90), 0, 0)); SEAT = (0.15, -.12, T0); W_ = dict(ll=(82, 7), rl=(82, 7))   # hold() works in body units
def P(f, ex=None, **k): m.sit_at(SEAT, 0, 'sit', f, ex, **{**W_, **k})
REST = dict(ra=(50, -8), re=92, la=(10, 14), le=20); BITE = dict(ra=(66, -22), re=122, la=(10, 14), le=20)
P(1, 'smile', head=(2, 0, 0), lk=78, rk=92, **REST); P(4, 'open', head=(6, -4, 0), lk=86, rk=84, **BITE); P(6, 'happy', head=(4, -4, 0), lk=92, rk=76, **BITE)
for k, f in enumerate((8, 10, 12)): P(f, None, head=((-3, 5)[k % 2], 0, (5, -5)[k % 2]), lk=(84, 78, 84)[k], rk=(86, 92, 86)[k], **REST)
P(14, 'flat', head=(0, 0, 0), lk=84, rk=84, **REST); P(18, 'meh', head=(2, 24, 5), lk=84, rk=84, ra=(46, -4), re=86, la=(12, 14), le=22); P(21, 'meh', head=(1, -26, -5), lk=83, rk=85, ra=(46, -4), re=86, la=(12, 14), le=22)
P(27, 'flat', head=(-2, -6, 0), lk=84, rk=84, ra=(46, -4), re=86, la=(12, 14), le=22); P(32, 'worried', head=(-14, 10, 4), lk=86, rk=82, ra=(42, 0), re=78, la=(16, 18), le=26); P(37, 'worried', head=(-10, 20, 3), body=(-2, 4, 0), lk=84, rk=84, ra=(40, 2), re=76, la=(20, 20), le=30)
P(44, 'shock', head=(-10, 38, 2), body=(-3, 10, 0), lk=86, rk=86, ra=(38, 6), re=72, la=(30, 26), le=40); P(49, None, head=(-15, 50, 2), body=(-5, 14, 0), lk=88, rk=88, ra=(38, 8), re=70, la=(36, 32), le=46); P(54, None, head=(-16, 54, 2), body=(-5, 15, 0), lk=87, rk=88, ra=(38, 8), re=70, la=(36, 32), le=46)
# ---- two sleepy crew: heads sink, one jerks awake, both stare up at the end
hats = ['#ff7a2f', '#3f8fe8']; sh = [('#ffb02e', '#4a3a72', '#8d5a3a'), ('#3f8fe8', '#5a4030', '#c98d5e')]
for k, x in enumerate((-1.20, 1.48)):
    c = B.Blocky(f'crew{k}', (1.70, 1.84)[k], shirt=sh[k][0], sleeves=sh[k][0], pants=sh[k][1], skin=sh[k][2], hat='hardhat', shoes='#6a4a30', hair='#3a2418', hair_style=('long', 'short')[k]); bpy.data.materials[f'crew{k}_hat'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*B.lin(hats[k]), 1); U = c.U
    for sx in (-1, 1): B.rbox(f'v{k}{sx}', (.2 * U, 1.06 * U, 1.96 * U), (sx * .55 * U, 0, 1.0 * U), B.mat('Vest', '#ff8a1f', .7), c.pelvis, .02)
    B.rbox(f'vb{k}', (2.06 * U, 1.08 * U, .2 * U), (0, 0, .75 * U), B.mat('VestS', '#eaff6a', .5), c.pelvis, .02); q = (x, -.12, T0)
    S = lambda f, ex=None, **kk: c.sit_at(q, 0, 'sit', f, ex, **{**dict(ll=(82, 6), rl=(82, 6), lk=86, rk=84, la=(30, 2), ra=(30, 2), le=44, re=44), **kk})
    if k == 0:
        S(1, 'sleep', head=(16, 6, 6), body=(5, 0, 2)); S(9, None, head=(24, 6, 9), body=(8, 0, 3)); S(17, None, head=(17, 6, 7), body=(5, 0, 2)); S(25, None, head=(24, 6, 9), body=(8, 0, 3)); S(33, 'meh', head=(4, 0, 2), body=(2, 0, 0)); S(39, 'meh', head=(-4, 24, 0)); S(45, 'shock', head=(-14, 52, 0), body=(-4, 12, 0), la=(44, 14), le=60, ra=(34, 20), re=50); S(54, None, head=(-17, 58, 0), body=(-5, 14, 0), la=(44, 14), le=60, ra=(34, 20), re=50)
    else:
        S(1, 'meh', head=(6, -8, -4)); S(6, 'ah', head=(-14, -6, -4), body=(-4, 0, 0), ra=(70, -20), re=130); S(12, None, head=(-16, -6, -4), body=(-4, 0, 0), ra=(72, -20), re=132); S(16, 'sleep', head=(12, -8, -6), body=(4, 0, -2)); S(24, None, head=(20, -8, -9), body=(7, 0, -3)); S(30, None, head=(13, -8, -6), body=(4, 0, -2)); S(38, None, head=(19, -8, -8), body=(6, 0, -3)); S(42, 'open', head=(-6, 10, 0), body=(-3, 0, 0)); S(47, 'scream', head=(-14, -48, 0), body=(-4, -12, 0), la=(120, 24), ra=(40, 10), le=70, re=60); S(54, None, head=(-17, -54, 0), body=(-5, -14, 0), la=(126, 24), ra=(40, 10), le=76, re=60)
for k, (x, c) in enumerate(((-.42, '#ff4f6d'), (.86, '#3fb8ff'))): B.rbox(f'lb{k}', (.30, .20, .20), (x, .10, T0 + .10), B.mat(f'LBox{c}', c, .35), None, .03); T.tube(f'lh{k}', [(x - .07, .10, T0 + .2), (x - .05, .10, T0 + .26), (x + .05, .10, T0 + .26), (x + .07, .10, T0 + .2)], .012, B.mat('LBh', '#fff3dc', .4))
W.light('FaceL', (1.6, -3.6, Z + 2.6), 300, '#ffd9a8', .6); W.light('FaceW', (-2.0, -1.6, T0 + .7), 60, '#ffb45a', .25)
W.light('MoonHand', S0 + Vector((-40, -170, 40)), 2.6e6, '#cfe0ff', 40); W.light('MoonUp', S0 + Vector((60, -260, 420)), 5.0e6, '#a9c0ff', 60)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
