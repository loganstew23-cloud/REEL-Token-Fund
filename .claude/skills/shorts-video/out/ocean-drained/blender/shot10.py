"""SHOT 10 (F61): And in the mud next to it, there were footprints. Each one was bigger than our town.
Starts low on me and folk wading through glowing plants on dark mud; one steady rise shows we stand INSIDE a footprint, then that it dwarfs the town.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 61; KEYF = dict(a=1, b=30, c=61); rad = math.radians
s = D.setup('deep', spp, pct); K.prints(); D.ground(); D.walls(); K.town(); D.flora(300, seed=2)
gz = K.gz; PX, PY, PA = D.PRINTS[2]                       # the print next to the town
C0 = Vector((PX - 4, PY - 16, -17.0))                     # where we stand: the arch of the foot
# ---- camera: one rise, constant apparent speed; looks from the outer side of the print toward the town
V = Vector((-.90, .44, 0)).normalized()
U = K.pace(FRAMES, 6, 14, 53, .10)
def path(f):
    u = min(1, U(f)); d = 4.5 * (228 / 4.5) ** u; el = rad(6 + 57 * T.ease(min(1, u / .60)) - 7 * T.ease(max(0, (u - .60) / .40)))
    w = u ** 3.6; P0 = C0 + Vector((0, 0, 1.2)); tgt = P0 + w * (Vector((44, -12, 0)) - P0) + Vector((0, 0, .75 * (1 - T.ease(min(1, u / .3))))); loc = tgt - V * d * math.cos(el) + Vector((0, 0, d * math.sin(el))); return loc, tgt, 27 - 5 * u
if mode == 'path':
    for f in range(1, 62, 4): l, t, _ = path(f); print(f, [round(x, 1) for x in l], 'over ground', round(l.z - gz(l.x, l.y), 1))
    sys.exit()
T.anim_setup(FRAMES)
# ---- squashed sea life on the print floor + glowing plants we wade through
R = Vector((V.y, -V.x, 0)); near = lambda d, sx: (C0.x + V.x * d + R.x * sx, C0.y + V.y * d + R.y * sx)
CL = [near(-k * .6, 0) for k in range(0, 34)]                 # camera lane (low part of the rise)
LANE = [(*q, .75 + .13 * k) for k, q in enumerate(CL)]
FEET = [(*near(q, k), .5) for q in (-.6, .2, 1., 2., 3., 4.2, 5.4) for k in (-1.7, -.9, -.3, .4, 1.0, 1.8)]
K.garden(150, lambda r: (lambda d: near(d, r.choice((-1, 1)) * (.8 + abs(r.gauss(0, 2.2 + .35 * abs(d))))))((lambda g: g if g > -4.2 else r.uniform(-4, 22))(r.gauss(5, 7))), gz, 5, (.2, .6), .5, LANE + FEET)
K.garden(240, lambda r: (PX + r.uniform(-30, 30), PY + r.uniform(-54, 56)), gz, 8, (.5, 1.9), .5, [(C0.x, C0.y, 9)] + [(q[0], q[1], q[2] + 1.2) for q in LANE])
r = random.Random(11)
K.lamp('fgw', (*near(-3.6, 1.7), -14.0), '#ffb878', 480, .6); K.lamp('fgc', (*near(-3.0, -2.2), -14.6), '#58e0ff', 90, .5)
K.garden(60, lambda r: near(r.uniform(-4.0, -.6), r.choice((-1, 1)) * r.uniform(.62, 2.6)), gz, 21, (.10, .30), .45)
for k in range(230):                                         # tiny shells and stars everywhere on the mud, also under the lens
    x, y = near(r.uniform(-9, 8), r.uniform(-5, 5)); W.put(W.coral_mesh(r.choice(['star', 'star', 'clam', 'brain']), r.randrange(8)), (x, y, gz(x, y)), (0, 0, r.uniform(0, 6)), r.uniform(.06, .19))
for k, (d, sx, q) in enumerate(((-2.0, .75, .55), (-1.5, -1.0, .7), (-3.6, -.2, .6), (.8, 2.6, .9), (3.8, -3.6, 1.3), (-5.5, 1.6, 1.0), (-7.5, -1.4, 1.4), (7, 3.4, 1.8))): x, y = near(d, sx); K.puddle(f'pd{k}', x, y, gz(x, y) + .012, q, k)
for k, (d, sx, c, e) in enumerate(((-1.6, 2.2, '#5ff5ff', 60), (-1.2, -2.3, '#ff6bd6', 60), (4.5, 3.6, '#ffd76b', 140), (6, -4.5, '#5ff5ff', 200), (10, 1, '#ff6bd6', 320))): x, y = near(d, sx); K.lamp(f'bl{k}', (x, y, gz(x, y) + 1.1), c, e)
for x, y, c in ((PX + 10, PY + 25, '#ffd76b'), (PX - 14, PY + 18, '#5ff5ff'), (PX + 8, PY - 44, '#ff6bd6'), (PX + 14, PY, '#5ff5ff')): K.lamp(f'pl{x}', (x, y, -12), c, 1500, 3)
# ---- cast
m = W.me(); P = lambda c, f, x, y, rz, pose='stand', e=None, **o: A.plant(c, f, (x, y, gz(x, y)), rz, pose, e, **o)
yaw = A.face_to((0, 0), -V)                                # facing the camera
def walker(c, d0, sx0, d1, sx1, f1, exprs, rz_end, end, lam=0, period=8):
    p, q = near(d0, sx0), near(d1, sx1); A.walk(c, 1, f1, (*p, gz(*p)), (*q, gz(*q)), period, over=dict(head=(12, 0, 0)))
    for f, pose, e, o in end: P(c, f, *q, rz_end, pose, e, **o)
    for f, e in exprs: c.face(f, e)
walker(m, 2.6, -.5, .2, -.15, 13, [(1, 'smile')], yaw + 8, [(16, 'stand', 'flat', dict(head=(34, 0, 0), la=(6, 30), ra=(6, 30), body=(6, 0, 0))), (20, 'stand', 'worried', dict(head=(36, 0, 0), la=(20, 44), ra=(20, 44), rl=(40, 0), rk=50)), (24, 'stand', None, dict(head=(20, 40, 0), la=(10, 34), ra=(10, 34))), (28, 'stand', 'shock', dict(head=(-10, -45, 0), la=(14, 40), ra=(14, 40))), (33, 'panic_a', 'scream', {}), (37, 'panic_b', None, {}), (41, 'panic_a', None, {}), (46, 'panic_b', None, {}), (61, 'panic_a', None, {})])
k = W.beach_folk(2); walker(k, 3.4, .9, .5, .85, 13, [(1, 'smile')], yaw - 14, [(17, 'point', 'open', dict(ra=(40, 6), head=(30, 0, 0))), (23, 'point', None, dict(ra=(46, 20), head=(26, 20, 0))), (29, 'panic_a', 'shock', {}), (36, 'panic_b', None, {}), (43, 'panic_a', None, {}), (61, 'panic_b', None, {})])
g = W.beach_folk(5); walker(g, 5.2, -1.9, 2.2, -1.55, 13, [(1, 'flat')], yaw + 16, [(17, 'stand', 'worried', dict(head=(26, 14, 0), ra=(50, 18), re=40)), (26, 'stand', None, dict(head=(-14, 40, 0), ra=(60, 20), re=40)), (61, 'stand', None, dict(head=(-20, -40, 0), ra=(60, 20), re=40))]); K.lantern('lan1', g, 'R', 160)
h = W.beach_folk(3); walker(h, 6.4, 1.7, 3.0, 2.3, 13, [(1, 'smile')], yaw - 24, [(18, 'shrug', 'open', {}), (30, 'scream', 'scream', {}), (61, 'scream', None, {})]); K.lantern('lan2', h, 'L', 160)
r = random.Random(4); sp = []
while len(sp) < 26:
    x, y = PX + r.uniform(-32, 28), PY + r.uniform(-52, 38)
    if gz(x, y) > -16.5 or (Vector((x, y, 0)) - Vector((C0.x, C0.y, 0))).length < 8 or any(math.hypot(x - q[0], y - q[1]) < q[2] + 1.5 for q in LANE): continue
    sp.append((x, y, gz(x, y), r.uniform(0, 360)))
for _ in range(60):
    q = rad(r.uniform(0, 360)); d = r.choice((14.8, 24, 31, 34, 45, 50)) + r.uniform(-.6, .6); sp.append((math.cos(q) * d, math.sin(q) * d, .1, r.uniform(0, 360)))
for q in range(0, 360, 14):                                   # people lined up on the pushed-up rim, looking in
    for k in range(20, 70):
        x, y = PX + math.cos(rad(q)) * k, PY + math.sin(rad(q)) * k * 1.1
        if gz(x, y) > 4.0: sp.append((x, y, gz(x, y), A.face_to((x, y), (PX, PY)))); break
W.crowd(sp, 3)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 27)
for f in range(1, FRAMES + 1, 2):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
B.finish(); K.quiet(s)
A.render_block(s, mode, KEYF, __file__)
