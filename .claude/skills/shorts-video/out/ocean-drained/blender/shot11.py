"""SHOT 11 (F34): They weren't going in. They were coming out.
Camera drifts backward along the chain of prints (toes point away from the hole), slides over me and the kid on the rock tongue and ends out over the black trench.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 34; KEYF = dict(a=1, b=18, c=34); rad = math.radians
s = D.setup('deep', spp, pct); K.FOG[:] = [-12, -330, .97]; K.prints(); D.ground(); D.walls(); K.town(); D.flora(420, y=(-318, 300), seed=2, s=(1.5, 5.0)); K.trench(200, 60); K.spur()
sz, gz = K.spz, K.gz; tip = K.spine(.955)
# ---- camera: one backward glide, slows down at the end
U = K.pace(FRAMES, 5, 12, 33, .12)
END = Vector((tip.x - 2.0, tip.y - 14.5, tip.z + 16.0)); START = Vector((96, -262, 108))
def path(f):
    u = min(1, U(f)); loc = START.lerp(END, u); loc.z = START.z + (END.z - START.z) * u ** 1.5; el = rad(-39 + 6 * u); az = rad(8 - 21 * u)
    d = Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); return loc, loc + d * 60, 23 - 3 * u
if mode == 'path':
    for f in range(1, 35, 3): l, t, _ = path(f); print(f, [round(x, 1) for x in l], 'tip', round((l - tip).length, 1))
    sys.exit()
T.anim_setup(FRAMES)
K.garden(130, lambda r: (lambda t: (K.spine(t).x + r.choice((-1, 1)) * K.sp_w(t) * r.uniform(.5, .9), K.spine(t).y))(r.uniform(.02, .9)), sz, 3, (.16, .6), .4)
r = random.Random(6); q = []
while len(q) < 420:                                            # small sea life on the open mud between the prints
    x, y = r.uniform(-120, 230), D.TR_Y + 330 * r.random() ** 1.3
    if y < D.edge(x) + 3 or math.hypot(x, y) < 57 or abs(K.pt(x, y)) > .04 or min(list(K._near(x, y)) + [99]) < 3 or abs(x - K.SP_X) < 9 and y < -315: continue
    q.append((x, y))
it = iter(q); K.garden(400, lambda r: next(it), gz, 4, (.8, 3.0), .5)
for k in range(46):                                            # broken slabs torn up round the heel of the first print + along the lip
    x = r.uniform(-60, 190); y = D.edge(x) + r.uniform(1, 9); W.put(W.rock_mesh(r.randrange(6)), (x, y, gz(x, y)), (r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(0, 6)), r.uniform(1.2, 5.5))
P = lambda c, f, x, y, rz, pose='stand', e=None, **o: A.plant(c, f, (x, y, sz(x, y)), rz, pose, e, **o)
m = W.me(); x, y = tip.x - .2, tip.y + .5
P(m, 1, x, y, 172, 'stand', 'flat', head=(4, 0, 0)); P(m, 14, x, y, 172, 'point', None, ra=(70, 0), head=(6, -10, 0)); P(m, 20, x, y, 172, 'point', 'worried', ra=(62, -4), head=(8, 0, 0)); P(m, 23, x, y, 172, 'stand', None, head=(0, 46, 0), la=(6, 20), ra=(10, 20))
P(m, 26, x, y, 40, 'stand', 'shock', head=(6, -20, 0), la=(14, 34), ra=(14, 34), le=30, re=30); P(m, 30, x, y, 14, 'stand', None, head=(26, 0, 0), la=(24, 50), ra=(24, 50), le=60, re=60); P(m, 34, x, y, 10, 'stand', None, head=(20, 0, 0), la=(30, 52), ra=(30, 52), le=70, re=70, body=(-5, 0, 0), ll=(5, 0), rl=(5, 0))
k = W.beach_folk(2); x, y = tip.x + 1.15, tip.y + 1.5
P(k, 1, x, y, 176, 'stand', 'open'); P(k, 16, x, y, 176, 'stand', None, head=(8, -20, 0)); P(k, 24, x, y, 176, 'stand', 'worried', head=(0, -46, 0)); P(k, 28, x, y, -20, 'stand', 'shock', head=(16, 0, 0), la=(40, 20), ra=(40, 20), le=90, re=90); P(k, 34, x, y, -8, 'stand', None, head=(24, 0, 0), la=(46, 16), ra=(46, 16), le=100, re=100)
W.crowd([(px + q[0], py + q[1], gz(px + q[0], py + q[1]), q[2]) for px, py, _ in D.PRINTS[:3] for q in ((-9, 4, 20), (-6, -8, 200), (8, 12, 100), (0, -36, 60), (-44, -4, 90), (-42, 6, 100))], 3)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 23)
for f in range(1, FRAMES + 1, 2):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
loc, tgt, le = path(FRAMES); T.cam_key(cam, FRAMES, loc, tgt, lens=le)
B.finish(); K.quiet(s)
A.render_block(s, mode, KEYF, __file__)
