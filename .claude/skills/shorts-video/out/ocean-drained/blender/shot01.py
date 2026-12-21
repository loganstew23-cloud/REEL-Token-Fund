"""SHOT 01 (0-3.73 s, F45): If the ocean drained overnight, what would we find at the bottom?
HOOK (user): the camera shows a beach with people, then zooms out: there is no water. One steady pull-back, constant feel, no roll.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 45; KEYF = dict(a=1, b=20, c=45)
s = W.setup('day', spp, pct); s.render.motion_blur_shutter = .12; gz = W.gz; rad = math.radians
W.terrain(); W.beach(); W.boats(); W.cliff(); W.spires(range(6))
# ---- camera path: one pull-back at a steady apparent speed, rising early so it glides OVER the coral (never through it)
D0, D1 = 5.5, 262.0
def path(f):
    t = min(1, (f - 1) / 43.0); u = .75 * T.ease(t) + .25 * t; d = D0 * (D1 / D0) ** u; el = rad(0.5 + 33.0 * T.ease(min(1, u / .55)) - 5 * T.ease(max(0, (u - .6) / .4))); az = rad(-1 - 8 * u)
    w = u ** 4.5; tgt = Vector((0.1 + 4.0 * w, 1.2 - 150 * w, 1.62 - 128 * w)); loc = tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d
    return loc, tgt, 30 - 8 * u
LANE = [(q.x, q.y, 1.5 + .10 * abs(q.y)) for q in (path(1 + k * .25)[0] for k in range(177)) if -75 < q.y < -4 and q.z - gz(q.x, q.y) < 9]
CLEAR = LANE[::3] + [(0, .3, 3.4), (11, -30, 8), (-13, -22, 6), (-4.6, -9.5, 2.6), (5.2, -13, 2.6), (2, -44, 3), (1, -84, 3), (10, -66, 15)] + [(-52 + j * 5.6, -100 - j * 15, 15) for j in range(-5, 6)]
W.reef(760, (-70, 75), (-128, -7), 1, CLEAR, (.7, 1.6), big=.10); W.reef(190, (-16, 18), (-34, -5.5), 5, CLEAR, (.45, .95)); W.reef(46, (-5.5, 6), (-6.5, -2.0), 9, CLEAR, (.16, .36), 1.0, 0); W.reef(150, (-9, 10), (-60, -4), 21, [c for c in CLEAR if c not in LANE[::3]], (.26, .55), .8, 0); W.reef(230, (-170, 170), (-185, -120), 2, CLEAR, (.9, 2.1))
B.clouds((0, 500, 0), 12, (300, 1100), (150, 300), (50, 100), 6)

T.anim_setup(FRAMES)
# ---- heroes at the old waterline: all dressed to swim, nothing to swim in
P = {}
def hero(key, c, x, y, rz, poses, faces, **over):
    P[key] = c
    for f, p, ov in poses: c.at(f, (x, y, gz(x, y)), rz, p, None, **{**over, **ov})
    for f, e in faces: c.face(f, e)
    return c
m = W.me(); W.floatie('meF', (0, 0, .35 * m.U), '#19c8c0', (0, 0, 0), .44, .16, m.pelvis)
hero('me', m, 0.05, 0.6, 4, [(1, 'stand', dict(la=(8, 62), ra=(8, 62), le=25, re=25)), (12, 'stand', dict(la=(10, 66), ra=(10, 66), le=30, re=30, head=(6, 0, 0))), (22, 'shrug', dict(head=(0, 18, 6))), (34, 'shrug', dict(head=(-4, -20, -6))), (45, 'shrug', dict(head=(0, 0, 0)))], [(1, 'open'), (20, 'worried')])
b = hero('surf', W.beach_folk(5), -1.75, 1.5, 10, [(1, 'stand', dict(ra=(6, 30), re=20, head=(4, -8, 0))), (18, 'stand', dict(ra=(6, 30), re=20, la=(120, 20), le=110, head=(8, 14, 0))), (45, 'stand', dict(ra=(6, 30), re=20, la=(125, 20), le=110, head=(4, -14, 4)))], [(1, 'shock')])
W.surfboard('sbH', (-2.62, 1.55, gz(-2.6, 1.5) + 1.12), (rad(3), rad(-4), rad(20)), '#ff5d8f', 2.25)
k = hero('kid', W.beach_folk(2), 1.45, 0.05, -14, [(1, 'stand', dict(ra=(60, 14), re=20, head=(20, 0, 0))), (14, 'stand', dict(ra=(95, 10), re=10, head=(-6, 10, 0))), (30, 'stand', dict(ra=(70, 14), re=30, head=(18, 0, 6))), (45, 'stand', dict(ra=(95, 10), re=10, head=(-6, -8, 0)))], [(1, 'worried')])
bk = B.empty('bucket'); T.cyl('bk1', .10, .15, .24, (0, 0, 0), B.mat('Bkt', '#ff4b4b', .35), seg=16).parent = bk; T.cyl('bk2', .135, .135, .02, (0, 0, .115), B.mat('BktIn', '#8f1f24', .6), seg=16).parent = bk; BT.hold(k, bk, 'R', (0, -.1, -1.5), (rad(150), 0, 0))
hero('lady', W.beach_folk(1), 2.75, 2.2, -10, [(1, 'point', dict(ra=(86, -14))), (20, 'point', dict(ra=(92, 6), head=(0, 16, 0))), (45, 'point', dict(ra=(88, -10), head=(0, -8, 0)))], [(1, 'scream')])
hero('gramp', W.beach_folk(6), -3.5, 3.0, 14, [(1, 'facepalm', {}), (22, 'facepalm', dict(head=(8, 0, 8))), (45, 'shrug', {})], [(1, 'flat')]); hero('girl', W.beach_folk(4), 1.05, 3.4, -4, [(1, 'panic_a', {}), (10, 'panic_b', {}), (20, 'panic_a', {}), (30, 'panic_b', {}), (45, 'panic_a', {})], [(1, 'scream')])
hero('man', W.beach_folk(0), -1.0, 4.2, 6, [(1, 'stand', dict(la=(125, 20), le=110)), (45, 'stand', dict(la=(125, 20), le=110, head=(0, 22, 0)))], [(1, 'open')]); hero('mum', W.beach_folk(3), 3.9, 0.9, -24, [(1, 'idle', {}), (24, 'shrug', {}), (45, 'idle', {})], [(1, 'shock')]); hero('boy', W.beach_folk(7), -3.1, 0.2, 16, [(1, 'point', dict(ra=(60, 0), head=(16, 0, 0))), (45, 'point', dict(ra=(70, 10), head=(8, -10, 0)))], [(1, 'open')])
fl = W.floatie('boyF', (-4.3, .2, gz(-4.3, .2) + .16), '#ffb02e'); W.castle('csH', (4.7, -.5, gz(4.7, -.5)), .75); W.ball('bbH', (2.2, -1.0, gz(2.2, -1.0) + .27))
for i, (x, y, kd, ci, sc) in enumerate([(-1.0, -1.5, 'star', 0, .55), (.75, -2.0, 'star', 1, .5), (-1.6, -.6, 'clam', 3, .28), (1.0, -.9, 'star', 3, .4), (.1, -1.1, 'star', 5, .35)]): W.put(W.coral_mesh(kd, ci), (x, y, gz(x, y)), (0, 0, i * 1.3), sc)
W.put(W.kelp_mesh(0), (-.4, -2.3, gz(-.4, -2.3)), (0, 0, 2.6), .28)
# ---- crowd: beach, promenade, pier
r = random.Random(8); sp = []
while len(sp) < 70:
    x, y = r.uniform(-60, 60), r.uniform(1.0, 23)
    if abs(x) < 5.5 and y < 7 or abs(x - 30) < 5.5 or abs(x + 15) < 3 and y < 13 or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 2.2 for q in sp) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 1.6 for q in W.H['umb']): continue
    sp.append((x, y, gz(x, y), r.uniform(-45, 45)))
sp += [(r.uniform(-90, 90), r.uniform(27.2, 27.9), 4.05, r.uniform(-30, 30)) for _ in range(26)] + [(25.9 + 8.2 * (j % 2), 16 - j * 6.1, 4.75, (-70 if j % 2 == 0 else 70)) for j in range(17)]
W.crowd(sp, 3)
W.H['wheel'].rotation_euler = (0, 0, 0); W.H['wheel'].keyframe_insert('rotation_euler', frame=1); W.H['wheel'].rotation_euler = (0, rad(16), 0); W.H['wheel'].keyframe_insert('rotation_euler', frame=FRAMES)
for c in W.H['cabins']:
    c.keyframe_insert('rotation_euler', frame=1); c.rotation_euler = (0, rad(-16), 0); c.keyframe_insert('rotation_euler', frame=FRAMES)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 30)
for f in range(1, FRAMES + 1, 2):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
B.finish()
A.render_block(s, mode, KEYF, __file__)
