"""SHOT 04 (F48): My@3 baby@6 teeth@10 were@13 in@14 the@15 sink,@18 and@25 my@27 old@29 bike@31 was@34 ringing@37 to@40 get@41 in.@43
Bathroom at night, seen from the mirror. Twenty little white milk teeth hop and rattle in the sink; I lean over them, eyes wide. @25 I turn: behind the glass door, in blue moonlight, my small old red bike nudges the pane and rings its bell @31 @37 @43. I look back at the lens.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 48; KEYF = dict(a=12, b=32, c=46); sm = W.sm; L = Q.lerp
s = W.setup('indoor', spp, pct); T.anim_setup(F)
R = Q.bathroom(); Q.yard(); Q.sink(); sx, sy, sz = Q.SINK
# ---- twenty milk teeth, hopping
r = random.Random(8); spots = [(-.235 + .118 * i + r.uniform(-.015, .015), -.145 + .097 * j + r.uniform(-.012, .012)) for i in range(5) for j in range(4)]
def rest(): return r.choice((88, 88, -88, 70)), r.uniform(-14, 14)                                # mostly lying: the two roots show from above
for n, (x, y) in enumerate(spots):
    z0 = sz - .098 + .014 * (n % 3); o = Q.put(Q.tooth(n), (sx + x, sy + y, z0), (0, 0, 0), r.uniform(.84, .98)); f = 1 + r.uniform(0, 3); rz = r.uniform(-70, 70); tx, ty = rest(); Q.k(o, 0, (sx + x, sy + y, z0), (tx, ty, rz))
    while f < F + 4:
        amp = L(.08, .21, sm(3, 9, f)) * L(1, .45, sm(18, 26, f)) * r.uniform(.45, 1.15); d = 2.0 + 3.0 * math.sqrt(amp); rz2 = rz + r.uniform(-60, 60); jx, jy = x + r.uniform(-.012, .012), y + r.uniform(-.012, .012); t2, u2 = rest()
        Q.k(o, f, (sx + x, sy + y, z0), (tx, ty, rz)); Q.k(o, f + d * .5, (sx + (x + jx) / 2, sy + (y + jy) / 2, z0 + amp), ((tx + t2) / 2 + r.uniform(-25, 25), r.uniform(-25, 25), (rz + rz2) / 2)); x, y, rz, tx, ty = jx, jy, rz2, t2, u2; f += d; Q.k(o, f, (sx + x, sy + y, z0), (tx, ty, rz)); f += r.uniform(.3, 1.2)
# ---- me behind the sink
m = W.me(); U = m.U; X, Y = -.52, -.20; bpy.context.view_layer.update()
EDGE = [Vector((sx + s_ * .50, sy + .30, sz + .085)) for s_ in (1, -1)]          # hands on the counter: my left = camera right
def pose(f, loc, rz, body, head, hands=(1, 1), expr=None, free=None, bend=0):
    def post(c):
        for sd, tg, on in zip('LR', EDGE, hands):
            if on: Q.ik(c, sd, tg, (.6 if sd == 'L' else -.6, .7, .1))
    A.plant(m, f, loc, rz, 'stand', expr, post=post, body=(body, 0, 0), ll=(body, 4), rl=(body, 4), head=head, **(free or {}))
P0 = (X, Y, 0)
pose(-2, P0, 0, 20, (-8, 0, 0), expr='flat'); pose(3, P0, 0, 24, (-10, 0, 3)); m.face(5, 'open'); pose(8, P0, 0, 15, (-2, 0, -4)); pose(14, P0, 0, 23, (-9, 0, 6)); pose(18.5, P0, 0, 21, (-9, 3, 2)); m.face(17, 'worried')
pose(21.5, P0, 0, 14, (-4, 12, 0)); P1 = (-.14, .52, 0)                                          # let go, turn, two steps toward the door side
A.walk(m, 24, 30, P0, P1, period=6, rot_z=36, over=lambda f: dict(head=(-3, L(30, 58, sm(24, 28, f)), 0), la=(10, 9), ra=(10, 9), le=24, re=24))
N_ = (0, 0); m.face(31, 'shock'); pose(31.5, P1, 36, 0, (-3, 58, 0), N_, free=dict(la=(12, 9), ra=(12, 9), le=30, re=30))
pose(33, P1, 36, -6, (-6, 58, -3), N_, free=dict(la=(24, 12), ra=(24, 14), le=54, re=54)); pose(37, P1, 36, -3, (-4, 56, -3), N_, free=dict(la=(22, 12), ra=(22, 14), le=50, re=50)); pose(38.5, P1, 36, -7, (-6, 57, -4), N_, free=dict(la=(26, 12), ra=(26, 14), le=58, re=58)); pose(41, P1, 36, -5, (-3, 54, -4), N_, free=dict(la=(24, 12), ra=(24, 14), le=54, re=54))
END = dict(la=(30, 16), ra=(10, 5), le=62, re=28)
pose(44.5, P1, 34, -2, (0, -26, 6), N_, free=END); pose(47, P1, 34, -2, (0, -28, 8), N_, free=END); pose(54, P1, 34, -2, (1, -28, 8), N_, free=END); m.face(43, 'worried')
for f, x, z in ((1, 0, -.8), (12, .1, -.9), (19, 0, -.8), (22, .4, -.5), (24, 1.2, 0), (30, .9, 0), (40, .9, 0), (42.5, -.3, 0), (54, 0, 0)): m.gaze(f, x, z)
# ---- the bike: rolls up, nudges the pane, rings
BX, BYd = Q.DX - .06, Q.BBY + .06; bk = Q.KidBike((BX, 0, 0), 14, 1.6); NZ = BYd + .62 * 1.6 + .045; bk.ding(31, 37, 43)
def bike(f, d, roll=0, st=0): Q.k(bk.root, f, (BX, NZ + d, 0), (0, roll, -20)); Q.k(bk.front, f, rot=(0, 0, st)); Q.k(bk.wf, f, rot=(-d / .25 / 1.6 * 57, 0, 0)); Q.k(bk.wb, f, rot=(-d / .25 / 1.6 * 57, 0, 0))
for f, d, ro, st in ((1, .75, 0, 18), (18, .75, 0, 18), (26, .20, 0, 10), (28.5, .26, 2, 12), (31, 0, 0, 20), (32.5, .10, -3, 14), (34.5, .20, 2, 24), (37, 0, 0, 12), (38.5, .10, 3, 20), (40.5, .20, -2, 10), (43, 0, 0, 20), (44.5, .09, -3, 14), (47, .13, 2, 20), (49, 0, 0, 14), (54, .05, 0, 14)): bike(f, d, ro, st)
for e, sd in bk.stream:
    for j in range(0, 28): f = 1 + j * 2; Q.k(e, f, rot=(14 * math.sin(f * .9 + sd), sd * 10 * math.sin(f * .7), 12 * math.sin(f * .6 + sd)))
for f in (31, 37, 43): Q.rings((0, 0, .02), f, bk.bell)
for f0 in (31, 37, 43):
    for df, v in ((-.6, 0), (0, -1.6), (1, .9), (2, -.4), (3, 0)): Q.k(R['door'], f0 + df, rot=(0, 0, v))
# ---- light: warm mirror lamps on my face, blue moon on the bike
W.light('MirL', (sx - .75, -1.95, 1.95), 62, '#ffcf90', .25); W.light('MirR', (sx + 1.0, -2.0, 2.0), 52, '#ffcf90', .25); W.light('CeilL', (.35, .35, 2.35), 48, '#ffdca8', .3)
mo = BT.area('YardMoon', (Q.DX - 1.2, Q.BBY + 2.2, 3.4), 210, 1.6, (.50, .66, 1.0)); mo.rotation_euler = (Vector((Q.DX, Q.BBY + .9, .6)) - mo.location).to_track_quat('-Z', 'Y').to_euler(); W.light('BikeF', (Q.DX + .35, Q.BBY + .45, 1.75), 60, '#c0d4ff', .3); W.light('YardB', (Q.DX + 1.5, Q.BBY + 6, 4), 220, '#6f8cff', 1.0)
def path(f): t = .2 * sm(-6, 52, f) + .8 * sm(12, 44, f); return Vector((-.86, -2.06, 1.74)).lerp(Vector((.44, -1.86, 1.36)), t), Vector((-.50, .0, 1.00)).lerp(Vector((.46, .9, 1.17)), t), 23
cam = T.camera(*path(1)[:2], 23)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.block(s, mode, KEYF, __file__)
