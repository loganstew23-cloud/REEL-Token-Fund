"""SHOT 04 (13.47-17.61 s, F50): The gym guys sneeze at their arms, which honestly isn't fair.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
FITNESS CORNER (12, -14). Brad (black tank, red headband) and Chad (yellow tank, black cap) flex a bicep each, admiring it.
Brad puts his face to his right arm and ACHOOs on "gym" (f5): the arm bulks up ~3x thick (squash, overshoot, settle); its weight
tips him over sideways onto the mat (f11-18, 'shock'). Chad ACHOOs on his left arm on "arms" (f21): same bulk-up, he admires it
('smirk'). "which honestly isn't fair" (f34-50): the camera dollies to ME hanging from the pull-up bar, normal arms, two failed
pull-ups ('meh'), then I drop onto the mat. Camera: orbit around the bros, then dolly to me, 26 mm."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=6, b=26, c=42)
rad = math.radians
F_BRAD, F_CHAD, MAT = 5, 21, 0.09

s = B.reset(spp=spp, pct=pct)
W.sky()
W.ground(fields=False); W.square(statue_on=False)

brad, chad, me = W.gym_bro(0), W.gym_bro(1), W.me()
PBR, RBR = (11.3, -15.0, MAT), -22
PCH, RCH = (13.15, -15.35, MAT), 24
# bicep flex: arm out sideways, forearm up, fist by the head; the other hand on the hip; head turned to admire the bicep
FLEX_R = K.pd('stand', ra=(90, 0, 90), re=120, la=(8, 30), le=95, head=(8, -62, 0), body=(0, 0, -4))
FLEX_L = K.pd('stand', la=(90, 0, 90), le=120, ra=(8, 30), re=95, head=(8, 62, 0), body=(0, 0, 4))

def plant_d(c, f, loc, rot, d, expr=None):
    A.plant(c, f, loc, rot, 'stand', expr, **{k: v for k, v in d.items()})

# ---------------------------------------------------------------- BRAD: sneeze on "gym", arm bulks, tips over
plant_d(brad, 1, PBR, RBR, K.add(FLEX_R, (-16, 0, 0), (-6, 0, 0)), 'ah')
plant_d(brad, F_BRAD - 1, PBR, RBR, K.add(FLEX_R, (-26, 8, 0), (-10, 0, 0)), 'ah')
plant_d(brad, F_BRAD, PBR, RBR, K.add(FLEX_R, (26, 10, 0), (12, 0, 0)), 'achoo')
s.frame_set(F_BRAD); bpy.context.view_layer.update()
tgt = bpy.data.objects['brad.uarmR'].matrix_world.translation; o = B.mouth_world(brad, F_BRAD)
B.puff('brad_puff', o, (tgt - o).normalized(), F_BRAD, reach=(tgt - o).length * 1.3, size=0.07, n=14, seed=4)
plant_d(brad, F_BRAD + 3, PBR, RBR, K.add(FLEX_R, (0, 4, 0), (-4, 0, 0)), 'open')
K.bulk_arm(brad, 'R', F_BRAD)
# the huge arm drags him over to his right (root tilt about his front-back axis), he lands on the mat on his side
def tip(f, ang, d, expr=None, push=0.0):
    brad.root.location = PBR; brad.root.rotation_euler = (0, rad(ang), rad(RBR)); brad.pose(**d)
    parts = K.arm_parts(brad, 'R'); keep = [o.scale.copy() for o in parts]
    for o, fc in zip(parts, ((3.0, 3.0, 1.4), (2.4, 2.4, 1.15), (2.1, 2.1, 1.3))): o.scale = fc   # lie on the BIG arm
    z = K.lowest_z(brad); brad.root.location.z += MAT - z
    for o, k in zip(parts, keep): o.scale = k
    brad.key(f)
    if expr: brad.face(f, expr)
plant_d(brad, 10, PBR, RBR, K.add(FLEX_R, (0, -10, 0), (0, 0, -8)), 'worried')
TIPD = K.pd('stand', ra=(0, 80, 60), re=90, la=(60, 60), le=20, ll=(0, 20), rl=(0, 0), head=(-10, 20, 20))
tip(12, -14, TIPD, 'shock')
tip(14, -42, TIPD)
tip(16, -78, dict(TIPD, la=(90, 90), head=(-14, 30, 10)))
tip(17, -92, dict(TIPD, la=(80, 90), head=(-10, 30, 10)))
LIE = dict(TIPD, la=(60, 70), le=30, ll=(10, 14), lk=20, head=(-6, 34, 8))
tip(19, -86, LIE, 'shock')
tip(30, -87, dict(LIE, la=(50, 60)), 'worried')
tip(FRAMES, -87, dict(LIE, la=(40, 60), head=(-10, 20, 6)), 'frown')

# ---------------------------------------------------------------- CHAD: flexes, watches Brad fall, sneezes on "arms", admires
plant_d(chad, 1, PCH, RCH, FLEX_L, 'smirk')
plant_d(chad, 10, PCH, RCH, K.add(FLEX_L, (0, 4, 0)), None)
plant_d(chad, 13, PCH, RCH, K.add(FLEX_L, (-6, -40, 0)), 'open')            # looks over at Brad going down
plant_d(chad, 15, PCH, RCH, K.add(FLEX_L, (-2, -6, 0)), 'smirk')
plant_d(chad, F_CHAD - 4, PCH, RCH, K.add(FLEX_L, (-18, 0, 0), (-7, 0, 0)), 'ah')
plant_d(chad, F_CHAD - 1, PCH, RCH, K.add(FLEX_L, (-28, -6, 0), (-11, 0, 0)), 'ah')
plant_d(chad, F_CHAD, PCH, RCH, K.add(FLEX_L, (26, -10, 0), (12, 0, 0)), 'achoo')
s.frame_set(F_CHAD); bpy.context.view_layer.update()
tgt = bpy.data.objects['chad.uarmL'].matrix_world.translation; o = B.mouth_world(chad, F_CHAD)
B.puff('chad_puff', o, (tgt - o).normalized(), F_CHAD, reach=(tgt - o).length * 1.3, size=0.07, n=14, seed=6)
K.bulk_arm(chad, 'L', F_CHAD)
plant_d(chad, F_CHAD + 3, PCH, RCH, K.add(FLEX_L, (-6, 0, 0), (-4, 0, 0)), 'open')
plant_d(chad, F_CHAD + 7, PCH, RCH, K.add(FLEX_L, (6, 6, 0)), 'smirk')
plant_d(chad, 36, PCH, RCH, K.add(FLEX_L, (10, 10, 0), (0, 0, 4)), 'grin')
plant_d(chad, FRAMES, PCH, RCH, K.add(FLEX_L, (8, 4, 0), (0, 0, 2)), 'smirk')

# ---------------------------------------------------------------- ME on the pull-up bar: hang, fail twice, drop
BX, BY, BZ = 10.0, -12.8, 2.55
def hang(f, bend, expr=None, sway=0.0):
    me.root.location = (BX, BY, 0); me.root.rotation_euler = (0, 0, 0)
    me.pose(la=(178, -10 + bend * 0.1), ra=(178, -10 + bend * 0.1), le=bend, re=bend, ll=(8 + sway, 4), rl=(4 - sway, 4), lk=12, rk=16,
            head=(-6 - bend * 0.15, 0, 0), body=(sway * 0.3, 0, 0))
    bpy.context.view_layer.update()
    hz = (me.hand_world('L').z + me.hand_world('R').z) / 2; me.root.location.z += BZ - hz - 0.02
    me.key(f)
    if expr: me.face(f, expr)
hang(1, 0, 'meh'); hang(20, 0, None, 3); hang(32, 0, 'meh', -3)
hang(35, 30, 'strain'); hang(37, 40, None); hang(39, 0, 'meh')
hang(41, 34, 'strain'); hang(42, 42, None); hang(44, 0, 'flat', 2)
A.plant(me, 46, (BX, BY, MAT), 0, 'stand', 'meh', la=(150, 10), ra=(150, 10), lk=50, rk=50, ll=(30, 4), rl=(30, 4), body=(10, 0, 0))
A.plant(me, 48, (BX, BY, MAT), 0, 'stand', None, la=(10, 10), ra=(10, 10), lk=20, rk=20, ll=(12, 4), rl=(12, 4))
A.plant(me, FRAMES, (BX, BY, MAT), 0, 'pockets', 'meh')

T.anim_setup(FRAMES)
cam = B.cam((11.2, -19.6, 1.8), (11.8, -15.0, 1.45), lens=26)
T.cam_key(cam, 1,  Vector((10.6, -19.4, 1.75)), Vector((11.7, -15.0, 1.45)), lens=26, focus=4.5, fstop=4)
T.cam_key(cam, 9,  Vector((9.9, -19.2, 1.7)), Vector((11.3, -15.0, 1.3)), lens=26, focus=4.4, fstop=4)
T.cam_key(cam, 14, Vector((10.1, -19.3, 1.75)), Vector((10.9, -15.0, 0.95)), lens=26, focus=4.5, fstop=4.5)
T.cam_key(cam, 19, Vector((10.6, -19.6, 1.85)), Vector((10.9, -14.9, 0.75)), lens=26, focus=4.7, fstop=4.5)
T.cam_key(cam, 24, Vector((12.6, -19.9, 1.95)), Vector((12.7, -15.3, 1.5)), lens=26, focus=4.6, fstop=4.5)
T.cam_key(cam, 31, Vector((13.9, -19.2, 2.0)), Vector((12.2, -14.6, 1.5)), lens=26, focus=5.0, fstop=5)
T.cam_key(cam, 38, Vector((8.9, -17.6, 2.35)), Vector((10.0, -12.8, 1.7)), lens=26, focus=4.9, fstop=5)
T.cam_key(cam, FRAMES, Vector((9.3, -16.9, 2.05)), Vector((10.0, -12.8, 1.3)), lens=26, focus=4.1, fstop=4.5)

B.finish()
B.shake(cam, F_BRAD, F_BRAD + 3, amp=0.015, freq=7, seed=5)
B.shake(cam, 17, 20, amp=0.02, freq=8, seed=6)
B.shake(cam, F_CHAD, F_CHAD + 3, amp=0.015, freq=7, seed=7)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
