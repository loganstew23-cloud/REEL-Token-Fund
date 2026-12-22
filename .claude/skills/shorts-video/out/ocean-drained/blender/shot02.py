"""SHOT 02 (3.73-8.56 s, F58): One morning, the beach just kept going. No waves. Not even a puddle.
Camera: one low sideways truck beside me down the sand, easing into a slow push in. keeps@16-25 I walk over the dried salt line onto the sea floor | No waves@34-37 stop, look left + right | puddle@52 tip the bucket: one shell.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as K
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 58; KEYF = dict(a=1, b=24, c=55); t0 = time.time()
s = W.setup('day', spp, pct); s.render.use_motion_blur = False; rad = math.radians; gz = W.gz
X0, YA, YB, FS = 8.6, 2.6, -3.1, 33
def my(f): return X0, K.lerp(YA, YB, min(1, (f - 1) / (FS - 1)))
def path(f):
    u = K.soft((f - 1) / 57.0, .22); y = K.lerp(YA - .35, YB - .10, min(1, 1.0 * (1 - (1 - min(1, (f - 1) / 44)) ** 1.35))); az = rad(41 - 13 * u); d = 4.5 - 1.45 * K.sm(.28, 1, u)
    c = Vector((X0, y, gz(X0, y) + 1.02 - .22 * K.sm(.6, 1, u))); loc = c + Vector((-math.cos(az) * d, -math.sin(az) * d, .10 - .02 * u)); return loc, c + Vector((0, 0, .10)), 28
# ---- cast + props first: every foot solve refreshes the scene, so it must still be small
T.anim_setup(FRAMES)
m = W.me()
hd = lambda f: (-2, -24 + 50 * K.sm(9, 13, f) * K.sm(22, 18, f), 0)
K.walk(m, 1, FS, my, lambda f: -6 - 10 * K.sm(20, 33, f), 8, 'smile', lambda f: dict(head=hd(f)))
m.face(16, 'grin'); m.face(25, 'smile')
P = lambda f, rz, pose, e=None, **k: K.at(m, f, X0, YB, rz, pose, e, **k)
RZ = -46
P(35, -28, 'stand', 'open', la=(10, 14), ra=(10, 14), head=(0, -10, 0)); P(37.5, -38, 'stand', None, la=(12, 40), ra=(12, 40), le=60, re=60, head=(-3, 50, 0)); P(39.5, -40, 'shrug', None, head=(-3, 52, 4)); P(42, -42, 'shrug', 'worried', head=(-2, -44, -4)); P(44, -42, 'shrug', None, head=(-2, -44, -4))
CR = dict(ll=(80, 6), lk=112, rl=(66, 6), rk=122)
P(46.5, RZ, 'stand', 'open', head=(26, 14, 0), body=(14, 0, 0)); P(48.5, RZ, 'stand', None, **CR, body=(32, 0, 0), head=(6, 14, 0), ra=(44, 14), re=70, la=(30, 6), le=8)
P(50.5, RZ, 'stand', None, **CR, body=(8, 0, 0), head=(12, 20, 0), ra=(36, 18), re=85, la=(62, 22), le=10); P(52, RZ, 'stand', None, **CR, body=(6, 0, 0), head=(12, 24, 0), ra=(36, 18), re=85, la=(72, 26), le=8); P(54, RZ, 'stand', 'worried', **CR, body=(6, 0, 0), head=(20, 24, 0), ra=(36, 20), re=85, la=(74, 26), le=8); P(58, RZ, 'stand', None, **CR, body=(4, 0, 0), head=(10, 4, 8), ra=(30, 34), re=95, la=(72, 26), le=10)
# followers: the same tide of people coming down behind me
def fo(i, x, ya, yb, f1, per, e, end):
    c = W.beach_folk(i); K.walk(c, 1, f1, lambda f: (x, K.lerp(ya, yb, min(1, (f - 1) / (f1 - 1)))), None, per, e); [K.at(c, f, x, yb, rz, p, ex, **k) for f, rz, p, ex, k in end]; return c
fo(5, 10.35, 6.9, .8, 41, 8, 'open', [(43, 8, 'stand', 'shock', dict(head=(0, 30, 0))), (48, 8, 'point', None, dict(ra=(80, -10))), (58, 8, 'point', None, dict(ra=(86, 10), head=(0, -14, 0)))])
fo(1, 7.0, 7.6, 2.4, 37, 8, 'smile', [(39, -10, 'stand', 'open', {}), (44, -10, 'shrug', None, {}), (58, -10, 'shrug', None, dict(head=(0, -20, 6)))])
fo(2, 9.9, 4.8, -1.1, 33, 6, 'grin', [(35, 6, 'stand', 'open', dict(head=(16, 0, 0))), (42, -8, 'shrug', 'worried', dict(head=(0, 20, 0))), (50, -14, 'stand', None, dict(head=(10, -24, 0))), (58, -14, 'stand', None, dict(head=(14, -30, 0)))])
fo(0, 12.6, 9.5, 4.6, 41, 8, 'open', [(44, 0, 'stand', 'shock', {}), (50, 0, 'scream', None, {}), (58, 0, 'scream', None, dict(head=(-6, 14, 0)))])
# bucket: waits on the sand, I grab the handle, lift it and tip it out: one shell. That is all the water there is
bk = K.bucket('bk', s=1.15)
B.finish()                                                              # ease first, so the prop follows the final hand path
Hq = {f / 2: K.hand_at(m, 'L', f / 2) for f in range(97, 119)}; g0 = Hq[48.5]; base = Vector((g0.x, g0.y, gz(g0.x, g0.y))); fw = Vector((math.sin(rad(RZ)), -math.cos(rad(RZ)), 0))
def bkt(f):
    if f <= 48.5: return base, (0, 0, rad(RZ)), None
    h = Hq[f]; tip = 168 * K.sm(50.3, 52.6, f) + (9 * math.sin((f - 53) * 2.6) if f > 53 else 0); k = min(1, tip / 165)      # handle grip -> flipped, hand on the bucket's bottom
    o = h - Vector((0, 0, K.lerp(.44, .15, k))) + fw * (.10 * math.sin(rad(min(tip, 180))))
    return o.lerp(base, max(0, 1 - (f - 48.5) / 1.5)), (rad(tip), 0, rad(RZ)), None
K.follow(bk, bkt, 1, 48, 47); K.follow(bk, bkt, 48.5, 58.5, .5)
sh = K.shell('sh1', .17, '#ff6fa5'); m0 = Hq[53.0] + Vector((0, 0, -.36)) + fw * .06; zg = gz(m0.x, m0.y) + .02
def shl(f):
    if f < 52.8: return (m0.x, m0.y, m0.z), (0, 0, .4), .0005
    t = (f - 52.8) / 12; z = m0.z - 14 * t * t; b = z < zg; t2 = max(0, t - math.sqrt(max(.001, (m0.z - zg) / 14))); z = z if not b else zg + max(0, 1.1 * t2 - 14 * t2 * t2)
    return (m0.x, m0.y, z), ((.75 if b else .75 + 6 * (math.sqrt((m0.z - zg) / 14) - t)), 0, rad(RZ) + (.5 if b else 0)), .2
K.follow(sh, shl, 1, 52.5, 51.5); K.follow(sh, shl, 52.5, 58.5, .5); K.spurt('sp', (m0.x, m0.y, zg), 55.4, 6, .22, .08, .012, 4, '#f3d9a4', 4)
print('cast', time.time() - t0)
# ---- sets
W.terrain(fx=(-10, 34), fy=(-26, 27), fine=.45); K.crisp_sand(16); W.beach(umbrellas=26)
CL = K.lane(path, FRAMES, .75) + [(X0, y, .75) for y in range(-4, 6)] + [(X0 - .4, YB - .5, .9), (X0 - 1.5, YB - 1.0, 1.0), (X0 - 1.0, YB - .7, .9)]
W.reef(420, (5, 60), (-60, -5), 1, CL, (.6, 1.4), big=.06); W.reef(120, (4, 24), (-9, -2.4), 5, CL, (.28, .7), 1.0, 0); W.reef(130, (5.2, 12), (-6.5, 1.5), 9, [(q[0], q[1], .5) for q in CL], (.10, .26), 1.0, 0)
for kd, ci, dx, dy, sc in (('star', 0, -1.25, -1.05, .28), ('anemone', 2, -.72, -1.22, .17), ('star', 4, -1.75, -.55, .22), ('star', 6, -.98, -.66, .2), ('star', 3, -1.35, -.35, .16), ('fan', 1, -.45, -1.05, .16), ('star', 1, -.35, -1.55, .3)): W.put(W.coral_mesh(kd, ci), (X0 + dx, YB + dy, gz(X0 + dx, YB + dy)), (0, 0, dx * 4), sc)
W.lean(W.fishing_boat('fbS', '#19a7ce', roof='#ff6b4a', s=.72), 17.6, -1.2, 62, 27, .12); W.lean(W.rowboat('rbS', '#ffd23f'), 12.4, 1.3, 48, 15, .05); W.lean(W.sailboat('sb4', '#19c8c0'), 47, -22, 20, 33, .4); W.lean(W.buoy('byS'), 13.6, -4.6, 20, 70, .45); W.chain('chS', (13.4, -4.0), (17.0, -1.6))
W.umbrella('umL', (10.9, 4.3, gz(10.9, 4.3) - .05), '#ff5d8f', '#ffffff', (5, -6)); tw = W.towel('twL', (10.6, 2.9, gz(10.6, 2.9)), 12, '#2f7fe0'); tw.rotation_euler.x = W.slope(10.6, 2.9)[0]; W.castle('csL', (7.35, 1.0, gz(7.35, 1.0)), .42); W.ball('bbL', (11.6, -.6, gz(11.6, -.6) + .27))
B.clouds((60, 60, 0), 14, (380, 1000), (90, 260), (45, 90), 6)
r = random.Random(8); sp = []
while len(sp) < 60:
    x, y = r.uniform(10, 62), r.uniform(1.5, 23)
    if x < 14.5 and y < 11 or abs(x - 30) < 5.5 or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 2.4 for q in sp) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 1.8 for q in W.H['umb']): continue
    sp.append((x, y, gz(x, y), r.uniform(-45, 45)))
sp += [(25.9, 17 - j * 3.3, 4.75, -80 + r.uniform(-30, 30)) for j in range(12)] + [(r.uniform(20, 90), 27.5, 4.05, r.uniform(-30, 30)) for _ in range(20)]
W.crowd(sp, 3)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 28); K.cam_keys(cam, path, FRAMES); 
B.finish(); A.linear([bk, sh])
print('build', time.time() - t0)
if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])
A.lean_paths(s, 1)
A.render_block(s, mode, KEYF, __file__); print('total', time.time() - t0)
