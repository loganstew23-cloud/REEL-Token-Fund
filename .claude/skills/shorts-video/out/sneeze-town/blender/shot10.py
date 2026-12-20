"""SHOT 10 (35.19-38.43 s, F39): The whole town sneezed at the exact same time.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
SQUARE, high wide from south of the statue, pollen in the air + the pollen cloud on the hills behind the north row. 30 people
(named cast + townies) idle, then from "whole" (f6) every head tilts back into the 'ah' (slightly unsynced starts f3-8), and on
"sneezed" (f15) ALL ACHOO at once: puffs everywhere, a white shock ring from the square (r 60), the small pigeons burst up, the roof
donut + town flag jolt, camera shake. Then the first things pop 10x: a pigeon (f17), a garden gnome (f18), the kid sneezes up at his
balloon: it pops 10x (f19) and lifts him off his feet. From "exact" people look round in shock. Camera: crane down + push, 22 mm."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 39; KEYF = dict(a=11, b=16, c=30)
rad = math.radians
SNZ = 15

s = B.reset(spp=spp, pct=pct)
sun = W.sky()
sun.data.color = (1.0, 0.92, 0.72)
W.ground(fields=False); W.square()
W.pollen_cloud('pcloud', (-30, 240, 32), size=45, n=10, dots=0)
K.pollen_air('pollen', (0, -2, 4.0), (36, 34, 7), n=240, f0=1, f1=FRAMES, drift=(0.8, -0.5, 0.2), r=(0.04, 0.08), seed=5)
G = 0.05; GM = 0.09          # plaza / fitness-mat tops
T.anim_setup(FRAMES)
rr = random.Random(10)

# ---------------------------------------------------------------- cast
people = []      # (c, loc, rz, build, sneeze-overrides, puff n)
def add(c, x, y, rz, g=G, build=None, n=8, **over):
    people.append((c, (x, y, g), rz, build or rr.choice((8, 9, 10, 11, 12)), over, n))
    return c
KID = (-2.5, -8.3, G); ARM = dict(ra=(158, 4), re=4)
kid = add(W.kid(), -2.5, -8.3, 0, n=12, build=10, head=(-48, 0, 0), body=(0, 0, 0))
add(W.townie(8, 'hatguy'), -5.6, -11.6, 10, build=9)
add(W.me(), 2.5, -10.0, -15, n=12)
add(W.cop(), 5.5, -4.0, 20, n=10)
add(W.patterson(), -6.5, 3.0, -20, n=10)
add(W.gym_bro(0), 11.0, -11.0, 50, GM, n=10)
add(W.gym_bro(1), 12.6, -12.5, 35, GM, n=10)
add(W.dad(), -10.4, -6.0, -40, n=10)
add(W.mom(), -7.5, -8.5, 10, n=10)
add(W.neighbour(), 6.0, 4.4, -30, n=10)
gsn = add(W.townie(2, 'gnomer'), 4.5, -6.0, 0, build=10)
psn = add(W.townie(5, 'pigeoner'), 9.5, 8.9, 0, build=11)
spots = [(-13, 6.5), (-5.5, 10.5), (-2.0, 7.0), (2.5, 9.0), (6.0, 10.5), (-9.0, 9.7), (13.5, 2.5), (10.5, -2.5), (-5.0, -3.0),
         (-9.5, -13.5), (5.0, -15.2), (-8.0, -16.5), (9.5, -17.5), (0.5, -5.0), (3.5, 4.0), (-3.0, 3.5), (14.5, -6.0), (-13.5, 12.5), (1.0, 13.5), (7.0, -14.5), (14.5, 11.0)]
for k, (x, y) in enumerate(spots):
    i = [0, 1, 3, 4, 6, 7, 9][k % 7] + 10 * (k // 7)
    c = W.townie(i, f'tw{k}'); K.low_detail(c)
    add(c, x, y, rr.uniform(-65, 65))

for k, (c, loc, rz, build, over, n) in enumerate(people):
    kp = ARM if c is kid else {}
    A.plant(c, 1, loc, rz, 'idle', rr.choice(('flat', 'meh', 'smile')), head=(rr.uniform(-6, 4), rr.uniform(-25, 25), 0), **kp)
    A.plant(c, max(2, SNZ - build - 3), loc, rz, 'idle', None, head=(rr.uniform(-6, 4), rr.uniform(-25, 25), 0), **kp)
    sz = 0.11 * c.h / 1.8 * 2.3
    K.sneeze(c, SNZ, loc, rz, build=build, puff_kw=dict(n=n, size=sz, reach=1.9 * c.h / 1.8), seed=k + 3, expr_after='shock',
             ah_extra=rr.uniform(-3, 5), keep=kp, after_over=kp, **over)
    if c is kid: continue
    t1, t2 = rr.uniform(-45, 45), rr.uniform(-45, 45)
    A.plant(c, 25 + rr.choice((0, 1, 2)), loc, rz, 'stand', None, head=(-6, t1, 0), la=(10, 20), ra=(10, 20), le=40, re=40)
    A.plant(c, 32 + rr.choice((0, 1, 2)), loc, rz, 'stand', 'worried' if k % 3 else 'shock', head=(-4, t2, 0), la=(15, 25), ra=(15, 25), le=50, re=50)

# kid: sneezes UP at his balloon (f15); it pops 10x (f19) from the string end and lifts him off his feet, legs dangling
U = kid.U; hang = dict(ARM, ra=(172, 4), re=0, ll=(12, 0), rl=(-6, 0), lk=25, rk=10, head=(-30, 0, 0))
A.plant(kid, 20, KID, 0, 'stand', 'shock', **dict(ARM, head=(-30, 0, 0)))
A.plant(kid, 22, KID, 0, 'stand', None, G + 0.05, **hang)
A.plant(kid, 27, KID, 0, 'stand', 'scream', G + 0.45, **dict(hang, ll=(-10, 0), rl=(14, 0)))
A.plant(kid, 33, KID, 0, 'stand', None, G + 0.8, **dict(hang, ll=(14, 0), rl=(-8, 0), body=(0, 0, 4)))
A.plant(kid, FRAMES, KID, 0, 'stand', 'open', G + 1.05, **dict(hang, ll=(-6, 0), rl=(10, 0), body=(0, 0, -3)))
bp = B.empty('balloon_piv', (0, 0, -0.9 * U - 1.0), kid.el['R'])      # string end (1 m past the fist, along the raised arm)
T.tube('balloon_string', [(0, 0, -0.95 * U), (0.02, 0, -0.9 * U - 0.5), (0, 0, -0.9 * U - 1.0)], 0.014, B.mat('String', '#ffffff'), kid.el['R'])
T.sphere('balloon', 0.2, (0, 0, -0.21), B.mat('Balloon', '#ff3b5c', rough=0.15), (1, 1, 1.15), seg=24, ring=16).parent = bp
T.cyl('balloon_knot', 0.03, 0.015, 0.04, (0, 0, -0.01), B.mat('Balloon', '#ff3b5c'), seg=8).parent = bp
B.grow(bp, 19, 10)

# ---------------------------------------------------------------- props that pop
gn = W.gnome('gnome', 0.45); gn.location = (4.5, -7.6, G)
B.grow(gn, 18, 10)
gp = W.pigeon('gpig', 1.0); gp['root'].location = (9.3, 7.3, G); gp['root'].rotation_euler = (0, 0, rad(90))
for k, w in enumerate(gp['wings']): w.rotation_euler = (0, 0, rad((-1 if k == 0 else 1) * 80))
B.grow(gp['root'], 17, 10)
for f, a in ((1, 0), (6, 20), (10, -5), (14, 15), (20, -25), (26, 10), (33, -20), (FRAMES, 0)):
    gp['head'].rotation_euler = (rad(-15 if f in (6, 14) else 0), 0, rad(a)); gp['head'].keyframe_insert('rotation_euler', frame=f)
# small pigeons peck, then burst up on the sneeze
for k, (x, y, rz) in enumerate([(-1.0, -7.5, 30), (4.0, -1.5, -60), (-4.5, 6.4, 120), (1.5, 10.8, 200), (9.0, -8.5, 80)]):
    p = W.pigeon(f'pig{k}', 1.0); r0 = p['root']; r0.location = (x, y, G); r0.rotation_euler = (0, 0, rad(rz))
    for f in (1, SNZ - 1):
        for j, w in enumerate(p['wings']):
            w.rotation_euler = (0, 0, rad((-1 if j == 0 else 1) * 80)); w.keyframe_insert('rotation_euler', frame=f)
    for f in range(1, SNZ, 3):
        p['head'].rotation_euler = (rad(35 if (f // 3) % 2 else -5), 0, 0); p['head'].keyframe_insert('rotation_euler', frame=f)
    ang = rad(rz) + rr.uniform(-0.6, 0.6); dvec = Vector((-math.sin(ang), math.cos(ang), 0))   # away from its face (-Y local)
    A.key_obj(r0, SNZ, loc=(x, y, G)); A.key_obj(r0, SNZ + 4, loc=Vector((x, y, 1.6)) - dvec * 1.5)
    A.key_obj(r0, FRAMES, loc=Vector((x, y, 9 + k)) - dvec * 9)
    A.key_obj(r0, SNZ, rot=(0, 0, rz)); A.key_obj(r0, SNZ + 3, rot=(-25, 0, rz + 180))
    W.flap(p, SNZ + 1, FRAMES, per=2, amp=65)

# ---------------------------------------------------------------- the blast: ring, jolts
B.ring('shock_ring', (0, 0, 1.1), SNZ, r1=60, life=9, thick=0.3)
rd = bpy.data.objects['roof_donut']
for f, rx in ((SNZ - 1, 78), (SNZ + 1, 64), (SNZ + 3, 86), (SNZ + 6, 76), (SNZ + 9, 78)):
    A.key_obj(rd, f, rot=(rx, 0, 0))
fl = bpy.data.objects['th_flag']
for f, rz in ((SNZ - 1, 0), (SNZ + 1, 18), (SNZ + 3, -12), (SNZ + 6, 6), (SNZ + 9, 0)):
    A.key_obj(fl, f, rot=(0, 0, rz))

# ---------------------------------------------------------------- camera: crane down + push, 22 mm
cam = B.cam((0, 0, 0), (0, 0, -1), lens=22)
T.cam_key(cam, 1, Vector((0.0, -24.5, 16.0)), Vector((0.0, 1.0, 0.0)), lens=22)
T.cam_key(cam, SNZ, Vector((0.3, -20.0, 9.6)), Vector((0.0, -1.5, 0.6)), lens=22)
T.cam_key(cam, 27, Vector((0.5, -17.8, 6.6)), Vector((0.0, 2.0, 1.7)), lens=22)
T.cam_key(cam, FRAMES, Vector((0.6, -16.6, 5.3)), Vector((0.0, 3.0, 2.0)), lens=22)
K.veil(cam, 0.06)

B.finish()
B.shake(cam, SNZ, SNZ + 7, amp=0.03, freq=8)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
