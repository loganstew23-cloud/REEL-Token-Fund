"""SHOT 01 (0.00-6.22 s, F75): In this town, every time someone sneezes, whatever's in front of them gets ten times bigger.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
HOOK. Donut shop front. f1 = the approved look (me, donut held up, 'ah'). f1-9 the 'ah' builds; f10 ACHOO, the puff hits the donut,
it GROWS 10x (3.3 m) out of his hand (overshoot, lands on its edge f14, settles f17); the pop shoves him back 2 steps and he sits
down hard (f20). The giant donut tips back onto him; he catches it in both hands (f30), grins. Camera pulls back + cranes up to
reveal the square: a townie on the bench sneezes at the coffee in her hand on "ten" (f58) and it grows 10x too; she leans back.
f62-75: he leans in and takes a big bite out of the donut (bite notch), chews, happy."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 75; KEYF = dict(a=1, b=21, c=60)
rad = math.radians
F_ACHOO, F_TEN, F_BITE = 10, 58, 67

s = B.reset(spp=spp, pct=pct)
W.sky()
W.town(street_on=False, next_town_on=False)
for k in range(6):      # donuts in the shop window (as in the approved look)
    W.donut(f'disp{k}', 0.1, ['#ff7eb3', '#7b4a2a', '#ffffff'][k % 3]).location = (-17.0 + k * 0.45 + (k > 2) * 0.2, 19.8, 0.95 + (k > 2) * 0.5)

# ---------------------------------------------------------------- ME + the donut
# the giant donut ends standing on its edge with its plane turned PSI deg (icing toward the front-right camera); he ends sitting
# at its +rim end, facing its centre, and bites the rim in profile. SIT is solved so his mouth (bite pose) lands on the rim.
DCX, DCY, DCZ, PSI = -13.35, 13.25, 1.70, 60.0
RIMU = Vector((math.cos(rad(PSI)), math.sin(rad(PSI)), 0)); RIMN = Vector((math.sin(rad(PSI)), -math.cos(rad(PSI)), 0))
def rim_gap(m):
    p = m - Vector((DCX, DCY, DCZ)); a, b = p.dot(RIMU), p.z; rr = math.hypot(a, b)
    q = Vector((DCX, DCY, DCZ)) + (RIMU * a + Vector((0, 0, b))) * (1.1 / rr); return (m - q).length - 0.54, q
c = W.me()
BASE_SIT = None
P0 = (-12.6, 14.2, 0.05); R0 = -6
HOLD = dict(ra=(80, 0, -42), re=12)
base = K.pd('ah', **HOLD)                                     # the approved look frame
K.kp(c, 1, base, 'ah', P0, R0)
K.kp(c, 5, K.add(base, (-5, 0, 0), (-2, 0, 0), lift=0.03), 'ah', P0, R0)
K.kp(c, 9, K.add(base, (-12, 0, 0), (-5, 0, 0), lift=0.04), 'ah', P0, R0)
ach = K.pd('achoo', **HOLD); K.kp(c, F_ACHOO, ach, 'achoo', P0, R0)
d_small = W.donut('donut', 0.11); BT.hold(c, d_small, 'R', (0, 0, -1.32), (math.pi, 0, 0))
o_m = B.mouth_world(c, F_ACHOO)
s.frame_set(F_ACHOO); bpy.context.view_layer.update(); DW = d_small.matrix_world.copy(); dpos = DW.translation.copy()
B.puff('me_puff', o_m, (dpos - o_m).normalized(), F_ACHOO, reach=(dpos - o_m).length * 1.25, size=0.09, n=16, seed=3)
B.show(d_small, 1, True); B.show(d_small, F_ACHOO, False)

# the big donut: same mesh, world space, swapped in at the sneeze; grows about its centre while it jumps up (never below the
# cobbles), lands on its edge (f14 squash), settles upright (f17); then tips back onto him (pivot on its bottom tube, rolling)
CX, CY = DCX, DCY
piv = B.empty('donut_pivot', (CX, CY, 0.05 + 0.53))
big = W.donut('bigdonut', 0.11); big.parent = piv
UP = Vector((rad(90), 0, rad(PSI)))
def keyd(f, loc_w, rot, sc):
    big.location = Vector(loc_w) - piv.location; big.rotation_euler = tuple(rot); big.scale = (sc, sc, sc)
    for p in ('location', 'rotation_euler', 'scale'): big.keyframe_insert(p, frame=f)
r0 = DW.to_euler('XYZ')
keyd(1, dpos, r0, 1.0); keyd(F_ACHOO, dpos, r0, 1.0)
keyd(F_ACHOO + 0.5, (dpos.x, dpos.y - 0.05, dpos.z + 0.05), r0, 0.9)
keyd(11.5, (CX, CY - 0.05, 0.05 + 0.165 * 11.8 + 0.04), (rad(80), 0, rad(10)), 11.8)
keyd(14, (CX, CY, 0.05 + 0.165 * 9.4), (rad(93), 0, rad(42)), 9.4)
keyd(17, (CX, CY, 0.05 + 0.165 * 10.0), UP, 10.0)
B.show(big, 1, False); B.show(big, F_ACHOO, True)
# me: yanked by the pop, 2 steps back (to his left = +X), sits down hard, catches the tipping donut, grins
RS = A.face_to((0, 0), (-RIMU.x, -RIMU.y))
CATCH = K.ground_sit(lk=44, rk=38, body=(4, 0, 0), la=(70, 16), ra=(70, 16), le=30, re=30, head=(-12, 0, 0))
BITE = dict(CATCH, body=(32, 0, 0), head=(2, 0, 0), la=(60, 30), ra=(60, 30), le=40, re=40)
SIT = Vector((DCX, DCY, 0.05)) + RIMU * 1.9
for it in range(8):        # slide the sitter along the rim direction until the bite-pose mouth is 4 cm into the rim
    c.sit_at(SIT, RS, 'sit', None, None, **BITE); bpy.context.view_layer.update()
    U = c.U; m = c.neck.matrix_world @ Vector((0, -c.hr - 0.08 * U, c.hh / 2 + 0.04 * U - 0.22 * U))
    g, q = rim_gap(m); SIT = SIT - RIMU * (g + 0.04)
SIT = tuple(SIT); print('SIT', tuple(round(x, 2) for x in SIT), 'rot', round(RS, 1), 'gap', round(g, 3))
K.kp(c, 12, K.pd('stand', ra=(110, 10, -30), re=10, la=(40, 40), le=30, head=(-15, 0, 0), body=(-14, 0, 0)), 'shock',
     (-12.5, 14.5, 0.05), R0)                                   # shoved back by the pop
A.plant(c, 14, (-12.3, 14.82, 0.05), -10, 'panic_a', 'shock', body=(-18, 0, 0), ra=(60, 30), la=(120, 40))
A.plant(c, 16, (-12.15, 15.05, 0.05), -14, 'panic_b', None, body=(-24, 0, 0))
A.plant(c, 18, (SIT[0] + 0.05, SIT[1] + 0.12, 0.05), RS + 8, 'stand', None, ll=(50, 6), rl=(35, 6), lk=40, rk=50, body=(-25, 0, 0),
        la=(60, 50), ra=(60, 50), le=10, re=10, head=(10, 0, 0))
SITD = K.ground_sit(body=(-14, 0, 0), la=(-25, 25), ra=(-25, 25), le=10, re=10, head=(12, 0, 0))
K.sitk(c, 20, SIT, RS, SITD, 'shock', dz=-0.04)
K.sitk(c, 22, SIT, RS, dict(SITD, head=(-8, 0, 0)), None, dz=0.01)
K.sitk(c, 25, SIT, RS, K.ground_sit(body=(-6, 0, 0), la=(60, 20), ra=(60, 20), le=40, re=40, head=(-18, 0, 0)), 'shock')
K.sitk(c, 28, SIT, RS, CATCH)
K.sitk(c, 30, SIT, RS, dict(CATCH, body=(8, 0, 0)), 'flat')
HOLDD = dict(CATCH, head=(-8, -4, 4)); K.sitk(c, 33, SIT, RS, HOLDD, 'grin')
K.sitk(c, 44, SIT, RS, dict(HOLDD, head=(-6, 6, -3)))
K.sitk(c, 52, SIT, RS, dict(HOLDD, head=(-4, 40, 0)), 'meh')          # looks over at the bench lady
K.sitk(c, 60, SIT, RS, dict(HOLDD, head=(-6, 46, 3)), 'smirk')
K.sitk(c, 63, SIT, RS, dict(HOLDD, head=(-10, -8, 0)), 'happy')
K.sitk(c, F_BITE - 1, SIT, RS, BITE); c.face(F_BITE - 2, 'open'); K.sitk(c, F_BITE, SIT, RS, BITE, 'flat')
s.frame_set(F_BITE); m_bite = B.mouth_world(c, F_BITE)
POST = dict(CATCH, body=(2, 0, 0), head=(-10, -4, 0))
K.sitk(c, F_BITE + 2, SIT, RS, POST)
for k, f in enumerate(range(F_BITE + 3, FRAMES + 1, 2)):
    K.sitk(c, f, SIT, RS, dict(POST, head=(-10 + (5 if k % 2 else -4), -4, 0)), 'happy' if k % 2 == 0 else 'grin')

# bite notch on the donut where his mouth lands
dough_objs = [big, bpy.data.objects['bigdonut_icing']]
pts = K.mesh_world_pts([big], F_BITE); q, miss = K.closest(pts, m_bite)
print('BITE miss', round(miss, 3), 'mouth', tuple(round(x, 2) for x in m_bite), 'surf', tuple(round(x, 2) for x in q))
ctr = q + (m_bite - q) * 0.2
cut, _ = K.bite_cutter('bite', ctr, F_BITE, dough_objs, r=0.2, axis=(0, 0, 1))
cut.parent = None

# ---------------------------------------------------------------- the bench lady + her coffee (sneezes on "ten")
lady = W.townie(7, 'bench_lady')
SEAT = (-7.45, 13.98, 0.53)
bpy.data.objects['bin0'].location = (-5.2, 17.4, 0.05)     # was right beside him in the bite close-up
LB = dict(B.POSES['sit']); LB.update(la=(62, 55), le=12, head=(0, 18, 0))
lady.sit_at(SEAT, 0, 'sit', 1, 'smile', la=(62, 55), le=12, head=(0, 18, 0))
lady.sit_at(SEAT, 0, 'sit', 44, None, la=(62, 55), le=12, head=(-4, -30, 0))       # glances at the donut guy
lady.sit_at(SEAT, 0, 'sit', 50, None, la=(62, 55), le=12, head=(0, 30, 0))
cup = W.coffee('cup', 0.14)
K.hold_world(lady, cup, 'L', 50, (0, 0, -0.06), (0, 0, 0), fwd=0.03)
s.frame_set(F_TEN); bpy.context.view_layer.update()
def lady_key(f, d, expr=None):
    lady.sit_at(SEAT, 0, 'sit', None, None, **d); lady.key(f)
    if expr: lady.face(f, expr)
lb = dict(LB, head=(0, 34, 0))
lady_key(52, lb, 'flat')
lady_key(F_TEN - 4, K.add(lb, (-20, 0, 0), (-9, 0, 0)), 'ah')
lady_key(F_TEN - 1, K.add(lb, (-30, 0, 0), (-14, 0, 0)), 'ah')
lady_key(F_TEN, K.add(lb, (24, 0, 0), (14, 0, 0)), 'achoo')
o_l = B.mouth_world(lady, F_TEN); cup_top = cup.matrix_world.translation + Vector((0, 0, 0.08))
B.puff('lady_puff', o_l, (cup_top - o_l).normalized(), F_TEN, reach=(cup_top - o_l).length * 1.2, size=0.08, n=14, seed=5)
lady_key(F_TEN + 2, K.add(lb, (6, 0, 0), (2, 0, 0)), 'shock')
lady_key(F_TEN + 5, dict(LB, body=(-16, 0, 0), head=(-8, 22, 0), ra=(30, 40), re=70), 'shock')
lady_key(FRAMES, dict(LB, body=(-18, 0, 0), head=(-10, 18, 0), ra=(30, 40), re=70), None)
B.grow(cup, F_TEN, 10.0)

# a few townspeople far across the square (only in the wide)
W.extras([(0, (-3.6, 16.4, 0.05), 140, 'idle|stand', 'smile'), (6, (-4.6, 9.4, 0.05), 230, 'stand|idle', 'flat')], 1, FRAMES)

T.anim_setup(FRAMES)
# ---------------------------------------------------------------- camera: look push, pull back on the pop, crane up + right to the
# square, then swoop down to his bite
cam = B.cam((-12.0, 12.05, 1.32), (-12.5, 14.2, 1.45), lens=30, focus=2.2, fstop=3.2)
T.cam_key(cam, 1,  Vector((-12.0, 12.05, 1.32)), Vector((-12.5, 14.2, 1.45)), lens=30, focus=2.2, fstop=3.2)
T.cam_key(cam, 9,  Vector((-12.04, 12.32, 1.36)), Vector((-12.52, 14.2, 1.50)), lens=30, focus=1.95, fstop=3.2)
T.cam_key(cam, 11, Vector((-12.08, 12.0, 1.42)), Vector((-12.55, 14.0, 1.60)), lens=29, focus=2.0, fstop=3.5)
T.cam_key(cam, 15, Vector((-11.4, 9.9, 1.9)), Vector((-12.8, 13.5, 1.6)), lens=26, focus=3.8, fstop=4.5)
T.cam_key(cam, 20, Vector((-10.0, 9.6, 2.6)), Vector((-12.6, 14.0, 1.1)), lens=24, focus=5.0, fstop=5.6)
T.cam_key(cam, 30, Vector((-8.0, 9.4, 4.6)), Vector((-11.4, 14.2, 0.9)), lens=24, focus=6.6, fstop=6)
T.cam_key(cam, 44, Vector((-7.6, 9.0, 3.6)), Vector((-10.4, 14.2, 1.0)), lens=24, focus=6.0, fstop=6)
T.cam_key(cam, 52, Vector((-8.3, 9.9, 2.4)), Vector((-7.7, 14.0, 1.15)), lens=28, focus=4.3, fstop=5)
T.cam_key(cam, 58, Vector((-8.5, 10.2, 2.2)), Vector((-7.5, 14.0, 1.35)), lens=28, focus=4.0, fstop=5)
T.cam_key(cam, 62, Vector((-8.6, 9.8, 2.6)), Vector((-7.4, 14.0, 1.7)), lens=26, focus=4.4, fstop=5)
T.cam_key(cam, 66, Vector((-8.5, 11.8, 1.7)), Vector((-12.4, 14.5, 0.9)), lens=32, focus=4.6, fstop=4.5)
T.cam_key(cam, FRAMES, Vector((-9.1, 12.45, 1.3)), Vector((-12.55, 14.5, 0.85)), lens=36, focus=4.0, fstop=4)

B.finish()
K.snap_keys(dough_objs, 'modifiers')
B.shake(cam, F_ACHOO, F_ACHOO + 5, amp=0.03, freq=8, seed=1)
B.shake(cam, F_TEN, F_TEN + 3, amp=0.012, freq=6, seed=2)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
