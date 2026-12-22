"""SHOT 12 (F59): It was a giant@7 baby@9, and it was scared@28 of the dark.@34 Our@43 sun@46 was its nightlight.@54
Behind the door: a nursery as big as a city. A giant baby hugs our Sun, sobs, bathtub tears roll and splash. I stand on the crib rail, tiny, glasses pushed up. @28 it looks at the dark corner and hugs tighter, @46 the Sun glows warmer, it calms and sniffs.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 59; KEYF = dict(a=14, b=34, c=56); rad = math.radians; HR = Q.RAIL
s = W.setup('nursery', spp, pct); T.anim_setup(F); Q.nursery(F)
# ---- camera: slow rise from behind me, up to the wet face
C0, C1 = Vector((1.9, -6.0, HR + 1.0)), Vector((2.3, -14.0, HR + 4.9)); L0, L1 = Vector((-.2, 40, 19.5)), Vector((0, 40, 22.4))
def path(f): t = T.ease((f - 1) / (F - 1)) * .7 + (f - 1) / (F - 1) * .3; return C0.lerp(C1, t), L0.lerp(L1, t), 25
# ---- Sun + baby
S0 = Vector((0, 41.5, 16.0)); su = W.sun(S0, Q.SR, C1, 3.2); b = Q.Baby(); b.hug_hands()
def key(f, lean=12, nod=10, turn=0, tilt=0, lift=0.0, sq=0.0, sun=(0, 0, 0), side=0, twist=0):
    p = S0 + Vector(sun); su.location = p; su.keyframe_insert('location', frame=f); b.body(f, lean, twist, side, nod, turn, tilt, lift); b.hug(f, p, squeeze=sq)
for f, k in ((1, {}), (4, dict(lift=.7, nod=4, sun=(0, .3, .5))), (6, dict(nod=12)), (9, dict(lift=.8, nod=5, tilt=3, sun=(0, .3, .5))), (11, dict(nod=13, tilt=4)), (15, dict(lift=.6, nod=8, tilt=5, sun=(0, .2, .4))), (17, dict(nod=13, tilt=5)), (24, dict(nod=11, tilt=4)),
             (28, dict(nod=4, turn=26, tilt=0, lean=10)), (31, dict(nod=5, turn=32, tilt=-3, lean=11, sq=3, twist=4, sun=(-.3, .8, .3))), (35, dict(nod=8, turn=30, tilt=-5, lean=14, sq=6, twist=2, sun=(-.4, 1.2, .5))), (41, dict(nod=12, turn=6, tilt=6, lean=15, sq=5, sun=(-.2, 1.2, .4))),
             (46, dict(nod=16, turn=0, tilt=11, lean=15, sq=4, sun=(0, 1.2, .3))), (50, dict(nod=14, tilt=12, lean=14, sq=4, lift=.4, sun=(0, 1.2, .5))), (52, dict(nod=17, tilt=12, lean=15, sq=4, sun=(0, 1.2, .3))), (57, dict(nod=15, tilt=12, lean=15, sq=4, lift=.25, sun=(0, 1.2, .4))), (62, dict(nod=16, tilt=12, lean=15, sq=4, sun=(0, 1.2, .3)))): key(f, **k)
# ---- face
for f, a_ in ((1, -4), (4, -26), (6, 6), (9, -28), (11, 4), (15, -34), (22, -40), (24, 58), (25.5, -44), (28, -62), (36, -60), (38, 50), (40, -40), (46, -26), (49.5, -30), (51, 56), (52.5, -34), (62, -32)): b.lids(f, a_, 15, 1.0 if f < 46 else .8)
for f, u, g in ((1, .02, 24), (9, .05, 28), (24, .02, 24), (28, .07, 32), (36, .07, 32), (46, .0, 20), (62, .01, 17)): b.brow(f, u, g)
for f, k in ((1, dict(op=.9)), (4, dict(op=.45)), (6, dict(op=1)), (9, dict(op=.4)), (11, dict(op=1)), (14, dict(op=.3)), (16, dict(op=0, wob=1)), (18, dict(wob=0)), (20, dict(wob=1)), (22, dict(wob=0)), (24, dict(wob=1)), (27, dict(wob=0)), (29, dict(op=.35, w=.7)), (33, dict(op=.42, w=.7)), (36, dict(op=0, wob=1)), (38, dict(wob=.2)), (40, dict(wob=1)), (43, dict(wob=.2)), (47, dict(flat=.4)), (53, dict(flat=.8)), (62, dict(flat=.9, smile=.12))): b.mouth(f, **k)
Q.tears(b, [('L', 1, 6), ('R', 5, 6), ('L', 12, 7), ('R', 20, 8), ('L', 31, 8), ('R', 38, 9), ('L', 50, 14)], F=F + 2)
# ---- me on the rail
m = W.me(); U = m.U; Q.shades(m); Q.rope(m); P0 = Vector((-.25, -.2, HR + .02))
A.walk(m, 1, 9, P0 + Vector((.45, -1.35, 0)), P0, period=8, rot_z=162, up=.03)
for f, ex, k in ((11, 'open', dict(head=(-16, -6, 0), la=(6, 10), ra=(6, 10), le=16, re=16)), (16, None, dict(head=(-26, -8, 0), la=(16, 20), ra=(16, 20), le=40, re=40, body=(-5, 0, 0))), (26, None, dict(head=(-26, -6, 3), la=(12, 14), ra=(12, 14), le=26, re=26, body=(-4, 0, 0)))): A.plant(m, f, P0, 200, 'stand', ex, **k)
for f, ex, k in ((30, 'worried', dict(head=(-18, 10, 0), la=(20, 14), ra=(60, -16), le=40, re=110)), (40, None, dict(head=(-22, 6, 4), la=(14, 10), ra=(62, -18), le=30, re=112)), (46, 'frown', dict(head=(-20, 24, 6), la=(8, 8), ra=(20, 6), le=16, re=30)), (51, None, dict(head=(-10, 78, 8), la=(6, 8), ra=(6, 8), le=14, re=14, body=(0, 16, 0))), (62, None, dict(head=(-10, 82, 9), la=(6, 8), ra=(6, 8), le=14, re=14, body=(0, 18, 0)))): A.plant(m, f, P0 + Vector((-.1, -.25, 0)), 200, 'stand', ex, **k)
sl = Q.sled(); sl.location = (1.30, -.15, HR + .02); sl.rotation_euler = (0, 0, rad(150))
# ---- toys in the crib
Q.cookie((1.55, -1.45, HR + .045), .62, 20)
Q.pacifier((3.55, .15, HR), .82, -24)
Q.block((-24, 15, 2.8), 7.5, 0, 24); Q.block((-26, 24, 2.6), 6.5, 1, -12); Q.block((25, 13, 2.8), 7.0, 3, -20)
# ---- light: gold from the Sun (breathes), soft peach on the face so it never looks lit from below only, cool window, lilac corner
g = W.light('SunIn', S0, 1, '#ffbe4a', 5); g2 = W.light('SunFront', S0 + Vector((0, -26, 12)), 1, '#ffc65a', 4)
for f, k in ((1, 1), (20, .92), (30, .74), (36, .72), (43, .85), (49, 1.35), (62, 1.42)):
    g.data.energy = 42000 * k; g.data.keyframe_insert('energy', frame=f); g2.data.energy = 12000 * k; g2.data.keyframe_insert('energy', frame=f); W.key_power(f, .80 + .22 * k)
fl = W.light('Face', (-10, 8, 54), 60000, '#ffd6c8', 6).data
for f, v in ((1, 60000), (27, 58000), (32, 30000), (38, 30000), (48, 66000), (62, 70000)): fl.energy = v; fl.keyframe_insert('energy', frame=f)
W.light('WinL', (-46, 150, 66), 5.0e5, '#6fb0ff', 14); W.light('Back', (-6, 104, 78), 1.1e5, '#c08aff', 10); W.light('MeK', (3.0, -5.0, HR + 4.0), 170, '#ffdcb8', .6)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
