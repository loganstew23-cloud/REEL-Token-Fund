"""SHOT 06 (F49): He@3 held@6 me@9 up,@12 squinted,@20 and@32 dropped@34 me@38 in@39 his@40 bucket.@43
His big calm face fills the sky; I dangle by the hood between his thumb and finger; one eye narrows@20; the fingers open@34 and I drop into the bucket on his knees (splash@43). The camera follows me down.
usage: python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 49; KEYF = dict(a=9, b=25, c=48)
s = W.setup('lake', spp, pct); T.anim_setup(F); rad = math.radians; up = lambda: bpy.context.view_layer.update()
B.mat('JetW', '#a4f0fb', .08, emit=.22); W.lake(F, keep=lambda x, y: math.hypot(x, y) > 85)
g = W.fisher(rod_=False, leaks=False); G = g.g; U = G.U; Q.add_squint(G)
St = W.two('StrawQ', '#f2cd7c', '#dda94e', 1.1, .9); [o.data.materials.__setitem__(0, St) for o in G.hat.children if 'brim' in o.name or 'crown' in o.name]
G.hat.rotation_euler = (rad(-40), 0, 0); [setattr(o, 'scale', (.70, .70, 1)) for o in G.hat.children if 'brim' in o.name]; G.hat.scale = (.86,) * 3; G.hat.location.y += .10 * U
# ---- he sits, both hands round the bucket on his knees... and a close-up hand (own model) that holds me
P0 = Vector((-.15, -6.6, 42.95)); HD = Q.close_hand(s=.66)
def giant(f, head, expr=None):
    G.sit_at(W.seat() + Vector((0, 0, 1.1)), 0, 'sit', f, expr, head=head, la=(44, 2), le=34, ra=(20, 14), re=30, lk=78, rk=78)
for f, hd, e in ((-4, (4, 0, 0), 'smile'), (10, (4, 0, 0), None), (16, (4, 0, 0), None), (22, (7, 7, 7), None), (29, (7, 7, 8), None), (34, (8, 4, 3), None), (42, (22, 0, 0), None), (F + 4, (25, 0, 0), None)): giant(f, hd, e)
G.face(15, 'flat'); G.face(20, 'squint'); G.face(33, 'smile')
[G.gaze(f, x, z) for f, x, z in ((1, 0, -.6), (30, .1, -.6), (36, 0, -.9), (F + 4, 0, -.9))]
for f, z in ((-4, -1.6), (2, -.55), (8, .12), (12, 0), (24, .08), (34, 0), (F + 4, .3)): W.fkey(HD.root, f, location=P0 + Vector((0, 0, z)))
for f, v in ((-4, 0), (33.3, 0), (35, .9), (37, 1), (F + 4, .9)): HD.open(f, v)
def pin(f): s.frame_set(int(f), subframe=f % 1); up(); return HD.root.matrix_world.translation.copy()
# ---- the bucket on his knees, people in it look up
BC = Vector((P0.x, P0.y - .7, 23.2)); pl = Q.pail(BC, 7.4, 8.5, 12.5); WZ = BC.z + .95; FL = BC.z + .30; print('dbg pinch', P0, 'pail', BC)
r_ = [(5.6, 100), (5.2, 72), (5.9, 48), (5.5, 20), (5.8, -8), (5.3, -165), (5.9, 168), (5.4, 140), (5.8, 122), (4.1, 86), (4.3, 152), (4.2, 28), (4.4, -178), (5.0, -62), (5.6, -88), (5.2, -118), (4.6, -140), (5.7, -35)]
for k, (R, an) in enumerate(r_):
    x, y = BC.x + R * math.cos(rad(an)), BC.y + R * math.sin(rad(an)); c = W.folk(k + 3); rz = A.face_to((x, y), (BC.x, BC.y - 2)); up_ = k % 3
    A.plant(c, -3, (x, y, FL), rz, 'idle', 'smile', head=(-34, 0, 0)); A.plant(c, 33 + up_, (x, y, FL), rz, 'idle', None, head=(-36, 6 - 5 * up_, 0)); A.plant(c, 38 + up_, (x, y, FL), rz, 'idle', 'open', head=(-30, 0, 0), la=(30 + 20 * up_, 30), ra=(20, 24)); A.plant(c, 45 + up_, (x, y, FL), rz, 'idle', 'smile', head=(-16, 0, 0), la=(12, 14), ra=(8, 12) if k % 2 else (150, 16)); A.plant(c, F + 4, (x, y, FL), rz, 'idle', None, head=(-20, 0, 0), la=(8, 14), ra=(8, 12) if k % 2 else (152, 28))
# ---- me
m = W.me(); Q.hood(m); [Q.peak(m, f, v) for f, v in ((-4, 1), (34, 1), (36, .5), (39, .001))]
hold = lambda f: pin(f) + Vector((0, -.02, .06))
for f in range(-4, 34, 2):
    w = math.sin(f * math.tau / 17); k = 1 - .5 * W.sm(6, 24, f); Q.hang(m, f, hold(f), 14 + 7 * w * k, (4 * k * math.sin(f * math.tau / 13), 5 * w * k), la=(10 + 5 * w, 20), ra=(6 - 5 * w, 18), ll=(8 + 7 * w, 5), rl=(0 - 7 * w, 5), lk=18, rk=14, head=(-4, 10 * W.sm(14, 18, f) + 14 * W.sm(20, 26, f), 0))
Q.hang(m, 34, hold(34), 14, (0, 0), head=(-2, 20, 0)); z0 = m.root.location.z; xy = m.root.location.copy(); H_ = z0 - (FL - 2.0 * m.U + .62 * m.U); G_ = H_ / 81
for f in (35, 36, 37, 38, 39, 40, 41, 42, 43): t = f - 34; q = W.sm(34, 43, f); m.root.rotation_euler = (rad(-10 * q), 0, rad(14 - 14 * q)); m.root.location = (xy.x, xy.y - .3 * q, z0 - G_ * t * t); k = math.sin(f * 1.9); m.pose(la=(10, 40 + 85 * q + 8 * k), ra=(10, 40 + 85 * q - 8 * k), le=12, re=12, ll=(10 + 60 * q, 8), rl=(4 + 62 * q, 8), lk=20, rk=26, head=(-14 * q, 0, 0)); m.key(f)
sx, sy = xy.x, xy.y - .3
for f, dz, hd, la, ra in ((45, -.05, (10, 0, 0), (60, 40), (60, 40)), (47, 0, (-26, 0, 0), (112, 30), (30, 24)), (F + 4, 0, (-46, 0, 0), (120, 26), (26, 22))): m.sit_at((sx, sy, FL + dz), 0, 'sit', f, None, ll=(88, 10), rl=(88, 10), lk=4, rk=4, head=hd, la=la, ra=ra, le=12, re=12, body=(-12, 0, 0))
for f, e in ((-4, 'open'), (12, 'flat'), (34, 'open'), (43, 'sleep'), (45.5, 'flat'), (47, 'smile')): m.face(f, e)
Q.note(m, -4, F + 4, F=F)
Q.splash((sx, sy, WZ), 42.5, .80, 44, up=6.0, far=4.2, floor=WZ, seed=5); Q.drip(lambda f: [m.root.location + Vector((0, 0, -.1))] if 0 else [hold(20) - Vector((.1, .1, 2.0)), hold(20) - Vector((-.2, .1, 2.0))], 2, 30, 14, floor=WZ, size=.03)
W.face_light((P0.x + 2.4, P0.y - 4.4, P0.z + .4), 60); W.light('PailL', (BC.x - 5.2, BC.y - 4.4, BC.z + 13.5), 4600, '#ffe6c0', 2.5); W.light('GiantL', (7, -13, 50), 5200, '#ffe0c0', 3.0)
# ---- camera: quiet push back, then it tips over the rim and follows me down
L0, L1, L2 = P0 + Vector((.75, -4.6, 1.2)), P0 + Vector((.7, -5.5, 1.9)), Vector((BC.x + .5, BC.y - 6.6, 46.0)); T0, T1, T2 = P0 + Vector((.35, 9, 1.45)), P0 + Vector((.3, 9, 1.5)), Vector((BC.x, BC.y + .9, WZ))
def ang(l, t): d = (t - l).normalized(); return math.atan2(d.x, d.y), math.asin(d.z)
def path(f):
    t = (f - 1) / 48 * .7 + W.sm(1, 40, f) * .3; u = W.sm(28, 50, f); l = L0.lerp(L1, t).lerp(L2, u); a0, e0 = ang(L0, T0); a1, e1 = ang(L1, T1); a2, e2 = ang(L2, T2); a_ = W.lerp(W.lerp(a0, a1, t), a2, u); e_ = W.lerp(W.lerp(e0, e1, t), e2, u); return l, l + Vector((math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_))) * 10, 24 + 6 * u
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2 if 0 else 1): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
