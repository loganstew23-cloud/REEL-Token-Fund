"""SHOT 13 (40.56-44.08 s): Thirty years ago, a boy my age just kept growing.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
FLASHBACK, DAY (normal colours; the lead adds sepia + grain in post). The same Maple Street. BOY30 (12 m) stands in the road
facing +X (toward the camera), staring down at his huge open hands ('worried'), turning them over. A red car has braked at his
toes; townspeople stand FROZEN on the sidewalks (stiff, 'shock'). "kept growing" (fr 32 / 35): he POPS taller twice
(scale 1.0 -> 1.05 -> 1.1, overshoot + settle; the car and the people jolt, camera shakes), then lifts his head and looks
straight into the camera. Camera: low on the road in front of him, slow push in, tilting up with the growth."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # Part 1's folder (added by world2) has its own kit_q4
import kit_q4 as K
W, T, B, H = W2.W, W2.T, W2.B, W2.H

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 42; KEYF = dict(a=10, b=33, c=41)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=40, azim=-60, seed=9)
W.town(detail=1.0, downtown_on=False, school_on=False, x0=-80, x1=30); K.fix_lamps()

ROAD = 0.03
BX = -22.0                                  # the boy's feet (x), in the middle of the road
boy = W2.boy30(12.0)

# the car that braked at his toes (nose toward him), and townspeople frozen on the sidewalks
K.remove(['pcar1'])                          # the parked blue car would hide his feet
car = W.car('fcar', (BX + 5.2, -2.3, 0.0), 90, '#e74c3c')
folk = []
for k, (i, x, y, rz, pose, over) in enumerate([
        (4, BX + 10.5, -4.4, -95, 'scream', dict(head=(-25, 0, 0))),
        (1, BX + 10.0, -0.2, -100, 'stand', dict(la=(40, 10), ra=(40, 10), le=110, re=110, head=(-22, 0, 0))),
        (2, BX + 7.5, -4.9, -70, 'point', dict(ra=(150, 5), head=(-28, 0, 0))),
        (6, BX + 9.0, 1.6, -120, 'stand', dict(la=(10, 30), ra=(10, 30), le=20, re=20, body=(-8, 0, 0), head=(-30, 0, 0))),
        (0, BX + 6.2, 2.6, -105, 'stand', dict(ra=(70, -20), re=130, la=(0, 6), head=(-20, 0, 0)))]):
    c = W.townie(i, f'folk{k}'); folk.append((c, (x, y, K.street_z(y)), rz, pose, over))

T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the frozen townspeople (+ a jolt on each growth pop)
for c, loc, rz, pose, over in folk:
    for f, lift in ((1, 0.0), (31, 0.0), (32, 0.12), (34, 0.0), (35, 0.0), (36, 0.12), (38, 0.0)):
        c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.P(pose, **over); K.ground(c, loc[2] + lift); c.key(f)
    c.face(1, 'shock')
for f, z in ((1, 0.0), (31, 0.0), (32, 0.18), (34, 0.0), (35, 0.0), (36, 0.18), (38, 0.0)):
    K.key_obj(car, f, loc=(BX + 5.2, -2.3, z))

# ---------------------------------------------------------------- the boy
HANDS_UP = dict(la=(32, -6, -36), ra=(32, -6, -36), le=48, re=48, head=(40, 0, 0))       # palms up, staring down at them
HANDS_OVER = dict(la=(38, -4, -28), ra=(38, -4, -28), le=58, re=58, head=(44, 6, 4))       # turned over (backs of the hands)
def bk(f, sc, expr=None, **pose):
    boy.root.scale = (sc, sc, sc); boy.root.keyframe_insert('scale', frame=f)
    boy.root.location = (BX, 0.0, ROAD); boy.root.rotation_euler = (0, 0, rad(90)); boy.pose(**pose); K.ground(boy, ROAD); boy.key(f)
    if expr: boy.face(f, expr)

bk(1, 1.0, 'worried', **HANDS_UP)
bk(6, 1.0, None, **dict(HANDS_UP, le=54, re=54, head=(32, -4, -3)))
bk(10, 1.0, None, **HANDS_OVER)
bk(14, 1.0, None, **dict(HANDS_OVER, head=(30, 3, 3)))
bk(17, 1.0, None, **dict(HANDS_UP, le=44, re=44, head=(28, 0, 0)))            # "boy": palms up again, a slow, sick look
bk(24, 1.0, None, **dict(HANDS_UP, le=42, re=42, head=(26, -3, 2)))
bk(29, 1.0, None, **dict(HANDS_UP, la=(30, 4, -30), ra=(30, 4, -30), le=38, re=38, head=(24, 0, 0)))
# "kept" -> POP 1
bk(31, 1.0, 'shock', **dict(HANDS_UP, la=(38, 14, -20), ra=(38, 14, -20), le=30, re=30, head=(20, 0, 0)))
bk(32, 1.07, None, **dict(HANDS_UP, la=(30, 30, -10), ra=(30, 30, -10), le=20, re=20, head=(12, 0, 0)))
bk(34, 1.05, None, **dict(HANDS_UP, la=(30, 26, -10), ra=(30, 26, -10), le=24, re=24, head=(14, 0, 0)))
# "growing" -> POP 2
bk(35, 1.05, None, **dict(HANDS_UP, la=(30, 26, -10), ra=(30, 26, -10), le=24, re=24, head=(14, 0, 0)))
bk(36, 1.12, None, **dict(la=(20, 34), ra=(20, 34), le=16, re=16, head=(0, 0, 0)))
bk(38, 1.10, 'worried', **dict(la=(12, 22), ra=(12, 22), le=14, re=14, head=(-6, 0, 0)))
# ...and looks straight at us
bk(42, 1.10, None, **dict(la=(8, 14), ra=(8, 14), le=12, re=12, head=(-12, 0, 0)))

# ---------------------------------------------------------------- camera: low on the road in front of him, slow push
cam = B.cam((0, 0, 0), (0, 0, -1), lens=20)
for f, x, y, z, lz, lens in ((1, BX + 19.0, -3.2, 0.55, 6.6, 20), (30, BX + 17.2, -2.9, 0.65, 7.2, 20),
                             (36, BX + 16.6, -2.8, 0.7, 8.4, 20), (FRAMES, BX + 15.6, -2.6, 0.75, 9.4, 20)):
    T.cam_key(cam, f, Vector((x, y, z)), Vector((BX, 0.0, lz)), lens=lens, focus=Vector((BX + 1.5, 0, 6)), fstop=9)

B.finish()
B.shake(cam, 31, 35, amp=0.012, freq=8, seed=2)
B.shake(cam, 35, 40, amp=0.014, freq=8, seed=5)
W2.lean()
K.render_block(s, mode, KEYF, __file__)
