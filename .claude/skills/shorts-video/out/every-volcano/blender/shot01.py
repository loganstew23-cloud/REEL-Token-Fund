"""SHOT 01 (0-4.23 s, F51): If every volcano erupted at the same time, where would we live?
HOOK: sunny town, me eats toast on the porch. The mountain behind the roof blows. The camera lifts over the roof: volcano after volcano, to the horizon.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=8, b=26, c=51); rad = math.radians
s = W.setup('day', spp, pct); W.town(); h = W.my_house(); P = W.porch_set(h); W.H['porch_fill'].data.energy = 420
F0 = [11, 17, 21, 24, 27, 30, 32, 34, 36, 38, 39, 41, 42, 44]
V = W.field(range(14), F0, F); W.boom(V[0], 11, 30, .035); [W.boom(V[k], F0[k], 12, .045, k) for k in (1, 2, 3)]
B.clouds((0, 900, 0), 9, (500, 1500), (380, 620), (60, 120), 6)
T.anim_setup(F)
# ---- me: toast at the breakfast table on the porch; the boom makes me jump and turn around
m = W.me(); SX, SY = .55, -1.95
toast = B.rbox('toastH', (.15, .035, .14), (0, 0, 0), B.mat('Toast', '#e0a050', .8), None, .012); BT.hold(m, toast, 'R', (0, -.10, -1.12), (rad(20), 0, 0))
STEP = [(1, 'stand', -8, dict(ra=(44, 6, -50), re=70, la=(6, 8), head=(2, 0, 0)), 0), (5, 'stand', -8, dict(ra=(67, 8, -60), re=61, la=(6, 8), head=(6, 0, 0)), 0), (9, 'stand', -8, dict(ra=(42, 6, -50), re=66, la=(6, 8), head=(-2, 0, 0)), 0),
        (12, 'scream', -14, dict(head=(-10, 0, 0)), .22), (15, 'scream', -60, dict(head=(-14, 0, 0)), .03), (20, 'point', -148, dict(ra=(128, 6), head=(-24, 0, 0)), 0), (34, 'point', -156, dict(ra=(134, 4), head=(-26, 0, 0)), 0), (51, 'point', -150, dict(ra=(130, 6), head=(-26, 0, 0)), 0)]
for f, p, rz, ov, up in STEP: m.at(f, (SX, SY, .5 + up), rz, p, None, **ov)
for f, e in ((1, 'smile'), (4, 'open'), (6, 'smile'), (9, 'grin'), (12, 'scream')): m.face(f, e)
for f in range(1, F + 3, 3): A.key_obj(m.tail, f, rot=(-20 - 14 * math.sin(f * .7), 0, 10 * math.sin(f * .5)))
k = W.kid()
for f, p, rz, ov, up in [(1, 'stand', 40, dict(ra=(60, 0), re=60, la=(60, 0), le=60, head=(14, 0, 0)), 0), (10, 'stand', 40, dict(ra=(66, 0), re=70, la=(60, 0), le=60, head=(10, 0, 0)), 0), (12, 'scream', 20, {}, .25), (16, 'panic_a', -20, {}, 0), (22, 'panic_b', -120, {}, 0), (28, 'panic_a', -150, {}, .05), (34, 'panic_b', -150, {}, 0), (40, 'panic_a', -150, {}, .05), (46, 'panic_b', -150, {}, 0), (51, 'panic_a', -150, {}, 0)]: k.at(f, (2.75, -1.9, .5 + up), rz, p, None, **ov)
for f, e in ((1, 'grin'), (12, 'scream')): k.face(f, e)
# table things jump with the shock, ferns swing
for n, o in P.items():
    if n.startswith('fern'): [A.key_obj(o, f, rot=(0, (0 if f < 11 else 16 * math.exp(-(f - 11) / 16) * math.sin((f - 11) * .9)), 0)) for f in range(1, F + 1, 2)]
    elif n in ('cereal', 'milk', 'juice', 'plate', 'bowl'):
        p0 = Vector(o.location); d = Vector((random.Random(n).uniform(-.1, .1), .02, 0)); [A.key_obj(o, f, p0 + d * u + Vector((0, 0, z)), (r_, 0, r_ * .6)) for f, u, z, r_ in ((1, 0, 0, 0), (11, 0, 0, 0), (13, .5, .16, 12), (15, 1, 0, -5), (17, 1, .05, 3), (19, 1, 0, 0))]
# ---- neighbours in the street look up
r = random.Random(5); W.crowd([(x, y, .12, 180 + r.uniform(-50, 50)) for x, y in ((-6.2, -9.2), (-13, -9.4), (9.5, -9.1), (14.8, -9.3), (22, -9.2), (-21, -9.3), (-3.8, -18.6), (4.5, -18.8), (12.0, -18.7), (-11, -18.7), (27, -18.6), (18.5, -14.8), (-17, -13.2), (31, -9.3), (-29, -9.2))], 4)
cam = T.camera((0, -12, 2), (0, 0, 3), 26)
def path(f):
    t = max(0, min(1, (f - 1) / 49.0)); v = .22 * t + .78 * T.ease(max(0, (t - .06) / .94))
    loc = Vector((-.55 + .55 * v, -10.0 - 40.5 * v ** 1.3, 1.95 + 56 * v ** 1.3)); tgt = Vector((1.35, -1.6, 2.95)).lerp(Vector((9, 60, 56)), T.ease(min(1, v * 1.05)) ** .8); return loc, tgt, 27 - 4 * v
for f in range(1, F + 3, 2):
    loc, tgt, le = path(f); q = .10 * math.exp(-(f - 11) / 5) if f >= 11 else 0; T.cam_key(cam, f, loc + Vector((q * math.sin(f * 2.3), 0, q * math.cos(f * 2.9))), tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
