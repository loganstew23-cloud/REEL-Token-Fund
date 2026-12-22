"""SHOT 01 (0-3.41 s, F41): If someone@4 stole@10 the sun,@16 how@26 would you steal@31 it back?@36
HOOK: lunch on a steel beam high over a bright tower city, legs over the edge. Behind us a hand as big as a hill reaches out of the clouds, takes the Sun like a light bulb (grip @10, twists, pop @17) and lifts it away; the light drains, the towers light up window by window, northern lights appear, I turn back to the lens.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 41; KEYF = dict(a=6, b=17, c=39); rad = math.radians; Z = 168.0
s = W.setup('city', spp, pct); T.anim_setup(F); W.city(F, eye=(0, -6, Z + 2), room=9.0)
# ---- camera: one slow push toward the beam with a small rise
CAM0, CAM1 = Vector((.55, -7.1, Z + 1.75)), Vector((.15, -6.1, Z + 2.15))
def path(f): t = T.ease((f - 1) / (F - 1)) * .6 + (f - 1) / (F - 1) * .4; return CAM0.lerp(CAM1, t), Vector((.5, 60, Z + 10.5 + 3.0 * t)), 25
# ---- Sun + hand
su = W.sun(cam_loc=CAM0); h = W.hand('Thief', W.SUN_R); S0 = W.SUN; RZ = 28
for f, dz, dx, g, rz in ((1, 210, 26, 0, -8), (5, 100, 10, 0, -4), (8.5, 8, 0, .45, 0), (10.5, 0, 0, 1, 0), (12.5, 0, 0, 1.02, 24), (13.2, 0, 0, 1.0, 24), (15.5, 0, 0, 1.02, -12), (17, 14, 0, 1, 8), (20, 75, 4, 1, 10), (26, 310, 14, 1, 6), (33, 720, 30, 1, 2), (42, 1000, 40, 1, 0)):
    p = S0 + Vector((dx, 0, dz)); h.at(f, p, RZ + rz); h.grip(f, g)
    if f >= 10: su.location = p; W.H['sunball'].rotation_euler = (0, 0, rad(rz)); W.H['sunball'].keyframe_insert('rotation_euler', frame=f)
    su.keyframe_insert('location', frame=f)
for f, v in ((1, 1), (15.8, 1), (16.4, .45), (17, 1.05), (17.8, .55), (18.6, .95), (34, .9)): W.key_power(f, v)
# ---- the light goes: flicker at the pop, then it drains
for f, n in ((1, 0), (15.8, 0), (16.4, .30), (17, .04), (17.8, .34), (18.6, .16), (21, .34), (26, .74), (31, .96), (34, 1), (43, 1)): W.state(f, night=n)
for f, l in ((1, 0), (20, 0), (36, 1), (43, 1)): W.state(f, lit=l)
for f, l in ((1, 0), (29, 0), (43, .30)): W.state(f, frost=l)
W.aurora(F)
for k, (x, y, z, sz) in enumerate(((60, 790, 900, 165), (-90, 830, 930, 150), (190, 860, 930, 160), (0, 700, 960, 140), (-330, 900, 640, 95), (340, 1000, 560, 90), (-420, 1300, 420, 120), (480, 1400, 380, 120))): B.cloud(f'cl{k}', (x, y, z), sz, 40 + k, 14)
bl = W.blimp((-92, 330, Z + 62), rz=70); [(setattr(bl, 'location', (-96 + f * .5, 330, Z + 62)), bl.keyframe_insert('location', frame=f)) for f in (1, 43)]
# ---- steel frame: the lunch beam across the avenue, the frame it belongs to, crane cable
W.beam((-9, 0, Z), (9, 0, Z)); W.beam((-4.4, 0, Z - .3), (-4.4, 34, Z - .3)); W.beam((5.2, 0, Z - .3), (5.2, 34, Z - .3)); W.beam((-4.4, 9, Z), (5.2, 9, Z), .5)
for x in (-4.4, 5.2): W.beam((x, 9, Z - 60), (x, 9, Z + .2), .6)
T0 = Z + .31
# ---- lunch crew: me in the middle, faces to the lens, feet over the street
ST_ = B.empty('sand'); [setattr(o, 'parent', ST_) for o in (B.rbox('sb1', (.26, .17, .045), (0, 0, .045), B.mat('Bread', '#e8b468', .9), None, .02), B.rbox('sb2', (.26, .17, .045), (0, 0, -.045), B.mat('Bread', '#e8b468', .9), None, .02), B.rbox('sl', (.29, .20, .022), (0, 0, .012), B.mat('Lettuce', '#6fd04a', .7), None, .01), B.rbox('st', (.27, .18, .022), (0, 0, -.012), B.mat('Tomato', '#ff4a3a', .5), None, .01))]
m = W.me(scarf_=False, lamp=False); ST_.scale = (1.35,) * 3; BT.hold(m, ST_, 'R', (0, -.05, -1.28), (0, 0, rad(20))); SEAT = (0.15, -.12, T0)
def P(f, ex=None, **k): m.sit_at(SEAT, 0, 'sit', f, ex, **k)
W_ = dict(ll=(82, 7), rl=(82, 7))
P(1, 'smile', ra=(50, -8), re=92, la=(18, 2), le=24, head=(2, 0, 0), lk=78, rk=88, **W_); P(6, None, ra=(56, -10), re=108, la=(18, 2), le=24, head=(-3, 0, 3), lk=92, rk=74, **W_); P(12, 'smile', ra=(48, -6), re=88, la=(18, 2), le=24, head=(0, 6, 0), lk=78, rk=88, **W_)
P(16, 'open', ra=(44, 0), re=80, la=(18, 6), le=26, head=(-6, 40, 0), lk=86, rk=82, **W_); P(19, 'shock', ra=(40, 6), re=74, la=(30, 26), le=40, head=(-16, 128, 0), body=(-4, 26, 0), lk=84, rk=84, **W_); P(27, None, ra=(38, 8), re=70, la=(34, 30), le=44, head=(-24, 134, 0), body=(-6, 28, 0), lk=84, rk=84, **W_)
P(32, 'open', ra=(44, 4), re=80, la=(20, 24), le=26, head=(-6, 40, 0), body=(-2, 8, 0), lk=82, rk=86, **W_); P(35, 'flat', ra=(48, 0), re=88, la=(14, 20), le=22, head=(4, 0, 0), lk=86, rk=80, **W_); P(38, None, ra=(48, 2), re=88, la=(40, 22), le=74, head=(2, -4, 7), lk=80, rk=86, **W_); P(42, None, ra=(48, 2), re=88, la=(42, 26), le=82, head=(1, -5, 8), lk=86, rk=80, **W_)
hats = ['#ffd23f', '#ff7a2f', '#3f8fe8', '#ffffff']; sh = [('#ff5a5f', '#2f4a8f', '#f2c9a0'), ('#ffb02e', '#4a3a72', '#8d5a3a'), ('#3f8fe8', '#5a4030', '#c98d5e'), ('#ff7ac8', '#2f6f6a', '#f5d3b0')]
for k, x in enumerate((-2.48, -1.20, 1.48, 2.74)):
    c = B.Blocky(f'crew{k}', (1.78, 1.70, 1.84, 1.68)[k], shirt=sh[k][0], sleeves=sh[k][0], pants=sh[k][1], skin=sh[k][2], hat='hardhat', shoes='#6a4a30', hair='#3a2418', hair_style=('short', 'long', 'short', 'bun')[k]); c_h = bpy.data.materials.get(f'crew{k}_hat'); c_h.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*B.lin(hats[k]), 1); U = c.U
    for sx in (-1, 1): B.rbox(f'v{k}{sx}', (.2 * U, 1.06 * U, 1.96 * U), (sx * .55 * U, 0, 1.0 * U), B.mat('Vest', '#ff8a1f', .7), c.pelvis, .02)
    B.rbox(f'vb{k}', (2.06 * U, 1.08 * U, .2 * U), (0, 0, .75 * U), B.mat('VestS', '#eaff6a', .5), c.pelvis, .02); c.EXPR = dict(c.EXPR, shock=('open', 'eyes_wide', None), scream=('scream', 'eyes_wide', None)); q = (x, -.12, T0); d = k % 2; S = lambda f, ex=None, **kk: c.sit_at(q, 0, 'sit', f, ex, **kk)
    if k in (0, 3): cup = T.cyl(f'cup{k}', .06, .05, .15, (0, 0, 0), B.mat('Cup', '#fff3dc', .5), seg=16); cup.scale = (1.3,) * 3; BT.hold(c, cup, 'L', (0, -.05, -1.32))
    else: ap = T.sphere(f'ap{k}', .075, (0, 0, 0), B.mat('Apple', '#ff3b3b', .3), seg=18, ring=12); ap.scale = (1.35,) * 3; BT.hold(c, ap, 'L', (0, -.05, -1.30))
    lk = [(78, 90), (90, 78)]; hh = (14, -12, 14, -14)[k]; sg = 1 if x < 0 else -1
    S(1, 'smile', la=(46, -4), le=86, ra=(20, 2), re=20, head=(0, hh * sg, 0), lk=lk[d][0], rk=lk[d][1]); S(8, 'open', la=(54, -8), le=104, ra=(20, 16), re=30, head=(-4, hh * sg, 0), lk=lk[1 - d][0], rk=lk[1 - d][1]); S(14 + k % 3, None, la=(46, -4), le=86, ra=(20, 2), re=20, head=(0, hh * sg * .5, 0), lk=lk[d][0], rk=lk[d][1])
    S(18 + k % 3, 'shock', la=(36, 6), le=66, ra=(30, 20), re=44, head=(-16, 120 * sg, 0), body=(-4, 22 * sg, 0)); S(29, None, la=(36, 6), le=66, ra=(34, 24), re=50, head=(-24, 130 * sg, 0), body=(-5, 26 * sg, 0)); S(35 + k % 3, 'scream', la=(40, 10), le=70, ra=(160, 10), re=84, head=(-6, 14 * sg, 0)); S(42, None, la=(40, 10), le=70, ra=(166, 8), re=92, head=(-10, -10 * sg, 0))
# lunch things on the beam
for k, (x, c) in enumerate(((-.42, '#ff4f6d'), (1.86, '#3fb8ff'), (-1.60, '#ffd23f'))): B.rbox(f'lb{k}', (.30, .20, .20), (x, .10, T0 + .10), B.mat(f'LBox{c}', c, .35), None, .03); T.tube(f'lh{k}', [(x - .07, .10, T0 + .2), (x - .05, .10, T0 + .26), (x + .05, .10, T0 + .26), (x + .07, .10, T0 + .2)], .012, B.mat('LBh', '#fff3dc', .4))
L = W.light('FaceL', (1.6, -3.6, Z + 2.6), 1, '#ffd9a8', .6).data
for f, v in ((1, 160), (16, 160), (24, 110), (33, 330), (43, 330)): L.energy = v; L.keyframe_insert('energy', frame=f)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
