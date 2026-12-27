"""SHOT 12 (F50): Everyone@4 hid.@9 Biscuit@18 wagged@23 his@26 tail@28 and@34 ran@36 straight@40 for@44 it.@46
Night lane full of lost things. People bolt indoors, doors and shutters slam, windows go dark house by house up the hill; one man squats under an umbrella, one shuts himself in a trunk. Biscuit alone under the last street lamp looks up the hill, wags, and gallops straight for the huge golden glow behind the mountain.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q5 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 50; KEYF = dict(a=5, b=27, c=47); sm = W.sm
s = W.setup('night', spp, pct); T.anim_setup(F)
Q.street(); W.scatter(20, (-3.2, 3.2, .5, 11), 4, keep=lambda x, y: abs(x) > 1.1 and not (1.1 < x < 3.4 and 4.0 < y < 7.2) and not (-3.4 < x < -1.0 and 3.8 < y < 6.6))
Q.dark_houses(3, 1.35)
for side, i, f in ((-1, 1, 3), (1, 1, 4), (-1, 2, 5), (1, 2, 6), (-1, 3, 8), (1, 3, 9)): Q.shutters(side, i, f)
# people
P = [W.folk(k, f'p{k}') for k in (2, 5, 9, 14, 17)]
Q.bolt(P[0], -1, 2, (.7, 8.8), 1, 10, 12, 14); Q.door(-1, 2, 15)
Q.bolt(P[1], 1, 2, (.3, 11.4), 2, 11.5, 13, 15); Q.door(1, 2, 16)
Q.bolt(P[2], -1, 3, (1.0, 15.0), 1, 9.5, 11, 13); Q.door(-1, 3, 14)
Q.bolt(P[3], 1, 3, (.0, 18.6), 2, 11, 12.5, 14.5); Q.door(1, 3, 15.5)
Q.bolt(P[4], 1, 1, (-1.3, 6.4), 0, 9.5, 11.5, 13.5); Q.door(1, 1, 14.5)
um = W.folk(7, 'um'); UX = (2.4, 5.7, 0); u = Q.mushroom(um, UX, 0)
Q.mush(um, 1, UX, 200, 0, 'shock'); Q.mush(um, 3, UX, 190, 0, None, head=(-14, 0, 0)); Q.mush(um, 7, UX, 150, 1, 'worried')
for f in range(9, F + 3, 2): Q.mush(um, f, UX, 150, 1, None, shake=(f % 4 - 1))
tr = W.folk(3, 'tr'); TX = (-2.3, 5.2, 0); box, lid = Q.trunk(TX, 24)
A.plant(tr, 1, (TX[0], TX[1], .05), 30, 'cheer', 'scream', la=(150, 20), ra=(150, 20), le=30, re=30)
for f, z in ((3, .05), (7, -1.02), (F, -1.3)): A.plant(tr, f, (TX[0], TX[1], z), 30, 'stand', None, ground=z, la=(165, -4), ra=(165, -4), le=50, re=50, head=(6, 0, 0))
for f, an in ((1, 104), (5, 100), (8.4, 0), (9.2, 9), (10, 0), (15, 0), (16, 7), (18, 7), (19, 0)): Q.lid_key(lid, f, an)
# Biscuit
D = (0.0, 2.7, 0); d = W.Dog('biscuit', D, 28, 1.12)
d.stand(1, head=(4, 14, 0), ears=(4, 4), jaw=8); d.stand(4, head=(6, 30, 6), ears=(16, 10), jaw=4); d.stand(8, head=(8, -24, -4), ears=(10, 16), jaw=4); d.stand(12, head=(6, -10, 12), ears=(6, 6), jaw=2)
d.stand(14.5, head=(8, 0, 6), ears=(24, 24), jaw=2); st = lambda f, rz, q, **k: (d.stand(f, D, rz, legs=(14 * q, -14 * q, -14 * q, 14 * q), shins=(18 * max(0, q), 18 * max(0, -q), 18 * max(0, -q), 18 * max(0, q)), **k), Q.paws(d, f))
st(16, 62, 1, head=(8, 26, 0), ears=(12, 12)); st(17.5, 100, -1, head=(10, 20, 0), ears=(10, 10)); st(19, 134, 1, head=(12, 10, 0), ears=(10, 10)); st(20.5, 158, 0, head=(20, 0, 0), ears=(20, 20), neck=(-6, 0, 0))
d.stand(23, D, 160, head=(24, -6, 8), ears=(26, 26), neck=(-8, 0, 0), jaw=10); d.stand(27, D, 160, head=(22, 14, -10), ears=(20, 20), neck=(-8, 0, 0), jaw=14); d.stand(30, D, 164, head=(24, 0, 0), ears=(26, 26), neck=(-8, 0, 0), jaw=14)
d.stand(32.6, D, 176, body=(3, 0, 0), legs=(34, 34, 26, 26), shins=(46, 46, 52, 52), head=(14, 0, 0), ears=(8, 8), jaw=10); Q.paws(d, 32.6)
E = (.1, 11.6, 0); Q.gallop(d, 34, 53, D, E, 4.8, z=lambda x, y: W.lz(y))
d.tail_still(1, -10, 0); d.tail_still(15, 0, 4); d.wag(17, 53, 46, 2.5, 26)
# light: every house lamp goes, the lamp over the dog stays; gold grows behind the mountain
import bpy
for n, f in (('LaneL0', 5), ('LaneL1', 7), ('LaneL2', 10)):
    o = bpy.data.objects[n]; e = o.data.energy; Q.power(o, f, e); Q.power(o, f + 3, e * (.35 if n == 'LaneL0' else .04))
for o in Q.lamps():
    y = o.location.y
    if y > 7: Q.tint(o, 6 + y * .2, (1, 1, 1)); Q.tint(o, 7.5 + y * .2, (.05, .05, .09))
Q.halo('#ffc050', '#d070b0', k=2.1); [Q.halo_key(f, v) for f, v in ((1, .10), (12, .16), (20, .6), (30, .82), (40, 1.0), (52, 1.12))]
bs = Q.back_sun(); [Q.power(bs, f, e) for f, e in ((1, .15), (12, .3), (21, 1.7), (32, 2.4), (52, 3.2))]
W.light('DogSpot', (1.2, 1.2, 3.4), 70, '#ffd9a0', .6); W.light('Moon', (6, 6, 16), 1500, '#a8c0ff', 3)
def path(f):
    y = -1.6 + 1.2 * f / 52 + 5.6 * sm(20, 64, f); t = (y + 1.6) / 6
    return Vector((.55 - .2 * t, y, .80 + .12 * t)), Vector((-.05, y + 9.4, 3.0 + .5 * t)), 22
cam = T.camera(*path(1)[:2], 22)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
