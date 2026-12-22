"""SHOT 03 (8.56-12.75 s, F50): It was sand for about fifty miles, and then a giant drop.
Camera: one glide, low behind the walkers over long sand -> up over their heads -> tips over the rim into the 1300 m drop. sand@8 miles@23 giant@39 drop@43.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as K, deep as D
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 50; KEYF = dict(a=1, b=26, c=50); t0 = time.time()
s = W.setup('day', spp, pct); s.render.use_motion_blur = False; rad = math.radians; K.side_sun(); K.flat_rim(); gz = W.gz
E0 = W.edge_y(0)                                                       # -168
def path(f):
    u = K.soft((f - 1) / 48.0, .16); y = E0 + 20.5 - 19.7 * u; up = K.sm(.34, 1.0, u); x = .7 - .5 * u
    z = gz(x, E0 + 12) + 1.55 + .3 * u + 7.2 * up; loc = Vector((x, y, z)); pit = rad(-5 - 58 * K.sm(.40, 1.0, u)); yaw = rad(2 - 4 * u)
    return loc, loc + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * 10, 27 - 3.5 * K.sm(.4, 1, u)
ey = W.edge_y
# ---- cast first (small scene = fast foot solves)
T.anim_setup(FRAMES)
m = W.me(); f5 = W.beach_folk(5); f2 = W.beach_folk(2); f1 = W.beach_folk(1)
g2 = lambda x, d: (x, ey(x) + d, gz(x, ey(x) + d))
def go(c, x, d0, d1, n, sw=30, over=None, per=8): K.walk(c, 1, n, lambda f: g2(x, K.lerp(d0, d1, (f - 1) / (n - 1)))[:2], None, per, None, over)
for c, e in ((m, 'smile'), (f5, 'open'), (f2, 'grin'), (f1, 'smile')): c.face(1, e)
# me: walks, looks round at everyone with an arm out over the endless sand, reaches the rim, leans, kicks a pebble, jumps back
for i, f in enumerate(range(1, 34, 2)):      # walks BACKWARDS facing us, arms opening over the endless sand, then spins round to see where he is going
    q = [1, 0, -1, 0][i % 4]; t = (f - 1) / 32; bk = f < 24; w = K.sm(5, 10, f) * K.sm(25, 21, f); p_ = g2(.15, 6.6 - 5.65 * t); rz_ = 180 + 180 * K.sm(20, 26.5, f)
    A.plant(m, f, p_, rz_, 'stand', None, la=(-q * 24 * (1 - w) + 14 * w, 8 + 76 * w), ra=(q * 24 * (1 - w) + 14 * w, 8 + 76 * w), le=16, re=16, ll=(q * 26, 0), rl=(-q * 26, 0), lk=[10, 30, 42, 30][i % 4], rk=[42, 30, 10, 30][i % 4], body=(-2 if bk else 5, q * 5, 0), head=(-4 * w, 14 * math.sin(f * .42) * w, 3 * q))
m.face(1, 'grin'); m.face(13, 'open'); m.face(19, 'grin')
R = lambda c, f, x, d, rz, pose, e=None, **k: A.plant(c, f, g2(x, d), rz, pose, e, **k)

R(m, 35, .15, .95, 360, 'stand', 'open', body=(8, 0, 0), head=(14, 0, 0)); R(m, 38, .15, .95, 360, 'stand', None, body=(20, 0, 0), head=(26, 0, 0), la=(-25, 35), ra=(-25, 35)); R(m, 39.5, .15, .95, 360, 'stand', None, body=(4, 0, 0), head=(24, 0, 0), la=(-10, 45), ra=(10, 45), rl=(-30, 0), rk=35)
R(m, 41, .15, .95, 360, 'stand', 'shock', body=(-6, 0, 0), head=(26, 0, 0), la=(10, 50), ra=(-10, 50), rl=(48, 0), rk=5); R(m, 43.5, .15, .95, 360, 'stand', None, body=(24, 0, 0), head=(28, 0, 0), la=(-30, 60), ra=(-30, 60)); R(m, 46, .15, 1.3, 360, 'stand', 'scream', body=(-10, 0, 4), head=(20, 0, 0), la=(40, 95), ra=(20, 95), le=20, re=20, rl=(-18, 0)); R(m, 50, .15, 1.3, 360, 'stand', None, body=(-4, 0, -3), head=(26, 0, 0), la=(20, 85), ra=(40, 85), le=30, re=30, rl=(-18, 0))
go(f5, 1.7, 7.2, 1.35, 35, 32); R(f5, 38, 1.7, 1.35, 0, 'stand', 'open', body=(14, 0, 0), head=(20, 0, 0)); R(f5, 42, 1.7, 1.35, 0, 'point', 'shock', body=(18, -10, 0), head=(24, 0, 0), ra=(48, 8)); R(f5, 50, 1.7, 1.35, 0, 'point', None, body=(14, -14, 0), head=(20, 10, 0), ra=(40, -4))
go(f2, -1.55, 6.2, 2.4, 29, 34, None, 6); R(f2, 32, -1.55, 1.9, 0, 'stand', 'shock', body=(20, 0, 0), head=(14, 0, 0)); R(f2, 36, -1.55, 1.25, 0, 'stand', None, ll=(78, 0), lk=92, rl=(20, 0), rk=112, body=(38, 0, 0), head=(10, 0, 0), la=(62, 10), ra=(62, 10)); R(f2, 50, -1.55, 1.25, 0, 'stand', None, ll=(78, 0), lk=92, rl=(20, 0), rk=112, body=(44, 0, 0), head=(14, -12, 0), la=(64, 14), ra=(60, 14))
go(f1, 3.0, 7.6, 1.8, 35, 30); R(f1, 38, 3.0, 1.8, 0, 'stand', 'shock', body=(12, 0, 0), head=(18, 0, 0)); R(f1, 42, 3.0, 1.8, -8, 'scream', 'scream', head=(16, 0, 0), body=(6, 0, 0)); R(f1, 50, 3.0, 2.1, -10, 'scream', None, head=(12, 8, 0), body=(-4, 0, 4))
cr = K.crab('crab', .95); K.crab_walk('crab', 1, 34)
for f, x, d in ((1, -3.4, 6.6), (34, -3.35, 2.0), (50, -3.35, 2.0)): cr.location = g2(x, d); cr.rotation_euler = (0, 0, rad(98)); cr.keyframe_insert('location', frame=f); cr.keyframe_insert('rotation_euler', frame=f)
for c_, sx in zip(W.H['crab_c'], (-1, 1)):
    for f, v in ((34, 0), (38, 45), (41, 15), (44, 45), (47, 15), (50, 40)): c_.rotation_euler = (rad(-v), 0, 0); c_.keyframe_insert('rotation_euler', frame=f)
# the pebble: rests at my toe, kicked at 40.5, sails over the rim and drops out of sight between the clouds
pb = W.put(W.join([T.sphere('pbs', .15, (0, 0, 0), B.mat('PebY', '#ffe04a', .5), (1.2, 1, .8), seg=10, ring=7)], 'pebm'), g2(-.12, .35)); p0 = Vector(g2(-.12, .35)) + Vector((0, 0, .1))
def drop(f):
    t = max(0, f - 40.6) / 12; return p0 + Vector((-.6 * t, -5.5 * t, 2.2 * t - 34 * t * t)), (7 * t, 3 * t, 0), 1.0 + 2.2 * min(1, t / .5)
K.follow(pb, drop, 40, FRAMES + 1, 1); K.spurt('kick', g2(-.12, .5), 40.6, 10, 1.1, .5, .05, 3, '#e8b98a', 7, (0, -1.2))
# ---- sets
W.terrain(x=(-300, 300), y=(-200, -60), fx=(-40, 40), fy=(-172, -140), fine=.5); K.crisp_sand(); K.sheer_cliff(ledge_coral=300, glow=260); W.spires(range(12)); hz = list(T.HAZE); T.HAZE[:] = [B.lin('#e6b3c4'), 300.0, 2400.0, .70]; K.far_wall(D.rock_mat('FarRock', -1330, -60)); T.HAZE[:] = hz
CL = K.lane(path, FRAMES, 1.5) + [(0, E0 + k, 3.4) for k in range(0, 14, 2)]
W.reef(230, (-46, 46), (-175, -146), 3, CL, (.45, 1.3), big=.05); W.reef(90, (-9, 9), (-169, -148), 8, CL, (.22, .5), .9, 0); W.reef(230, (-6.5, 6.5), (-166.5, -145), 11, [(q[0], q[1], .45) for q in K.lane(path, 12, 1)] + [(x_, ey(x_) + k_ / 2, .42) for x_ in (.15, 1.7, 3, -1.55, -3.4) for k_ in range(0, 17)], (.12, .34), 1.0, 0); W.reef(120, (-150, 150), (-190, -120), 4, CL, (1.0, 2.4), big=.12)
W.lean(W.sailboat('sbR', '#ff5d8f', .85), 6.9, ey(6.9) + 7.0, -28, 30, .3); W.lean(W.buoy('byR', '#ffb02e'), -5.0, ey(-5.0) + 6.2, 200, 66, .45); W.chain('chR', (-4.6, ey(-4.6) + 7.4), (-3.4, ey(-3.4) + 15.5)); W.lean(W.rowboat('rbR', '#19c8c0'), 5.3, ey(5.3) + 12.2, 50, 16, .05)
for i, (x, d, kd, ci, sc) in enumerate([(-2.2, 15.4, 'star', 0, .5), (.6, 14.6, 'star', 1, .4), (-.9, 11.2, 'star', 6, .42), (1.0, 9.4, 'clam', 2, .22), (-.5, 8.0, 'anemone', 3, .2), (.4, 6.9, 'star', 5, .35), (-2.0, 6.2, 'brain', 2, .22), (2.4, 18.2, 'anemone', 2, .5), (3.1, 16.0, 'tubes', 3, .55), (-3.0, 15.2, 'fan', 1, .6), (-1.6, 12.6, 'star', 4, .45), (2.7, 12.0, 'brain', 6, .45), (-3.6, 11.0, 'branch', 0, .7), (3.9, 9.0, 'clam', 7, .6)]): W.put(W.coral_mesh(kd, ci), (x, ey(x) + d, gz(x, ey(x) + d)), (0, 0, i * 1.1), sc)
# low treasures all along the glide path (under the lens, never in front of it) so the long sand always has something new
rs = random.Random(21); put_ = []
while len(put_) < 46:
    x, d = rs.uniform(-4.2, 4.2), rs.uniform(1.6, 17.5)
    if any((x - a_) ** 2 + (d - b_) ** 2 < 1.0 for a_, b_ in put_) or d < 8 and any(abs(x - q) < .5 for q in (.15, 1.7, 3.0, -1.55, -3.4)): continue
    put_.append((x, d)); kd = rs.choice(['star', 'star', 'anemone', 'fan', 'tubes', 'brain', 'branch', 'clam', 'rock', 'kelp']); q = (x, ey(x) + d, gz(x, ey(x) + d)); sc = rs.uniform(.16, .30)
    W.put(W.rock_mesh(rs.randrange(6)) if kd == 'rock' else W.kelp_mesh(rs.randrange(6)) if kd == 'kelp' else W.coral_mesh(kd, rs.randrange(8)), q, (0, 0, rs.uniform(0, 6)), sc * (1.4 if kd == 'star' else 1.0))
# ---- depth cues inside the hole: a wreck on a rock tower, clouds and gulls far BELOW our feet, glowing gardens on the floor

for k, c_, rz, ln, sc in ((4, 1, 64, 11, 1.7), (5, 2, -50, -12, 1.7), (1, 0, 20, 9, 1.0)): sx, sy, st, sr = W.SPIRES[k]; W.put(D.galleon_mesh(c_), (sx - 1, sy + 2, st + .6), (rad(3), rad(ln), rad(rz)), sc)
K.wisps('wsp', [(-30, -262, -330, 17), (40, -238, -300, 13), (2, -300, -470, 26), (-74, -372, -400, 30), (78, -390, -420, 34), (10, -520, -560, 48)], 7, FRAMES)
print('glows', K.deep_glow(path(50), 110))
for i, p in enumerate([[(-22, -205, -70), (24, -216, -62)], [(30, -230, -110), (-14, -212, -100)], [(-40, -262, -140), (22, -250, -150)], [(12, -186, -47), (-16, -190, -44)]]): g = K.gull(f'gu{i}', 1.5); K.fly(f'gu{i}', g, p, 1, FRAMES + 2, 5)
for i, (x, y, z, sz) in enumerate([(-170, -900, 150, 70), (120, -1000, 230, 90), (330, -1100, 130, 80), (-20, -1300, 120, 95), (-330, -800, 260, 80)]): B.cloud(f'cl{i}', (x, y, z), sz, i + 3)
print('sets', time.time() - t0)
cam = T.camera((0, -140, -20), (0, -170, -25), 27); K.cam_keys(cam, path, FRAMES)
print('build', time.time() - t0)
B.finish()
if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])
A.lean_paths(s, 1)
A.render_block(s, mode, KEYF, __file__); print('total', time.time() - t0)
