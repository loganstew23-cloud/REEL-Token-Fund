"""SHOT 10 (30.40-33.68 s, F39): Then one night, a black van pulled up on our lawn.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, FRONT YARD. Me (14 m) sit on the front lawn, back against the house roof, legs out, sneakers standing up like walls.
"one night": I gaze up at the moon, bored ('meh'). "black van" (fr 17-22): headlights come along Maple Street from the west, I look
down at them. "pulled up" (fr 26-29): it swings off the road, BUMPS over the kerb (nose kicks up), the beams sweep up my legs and
across my face: I squint and lift a hand to shade my eyes. "lawn" (fr 31-33): it rocks to a stop on the grass beside my left
sneaker; I lower the hand and look down at it ('worried').
Camera: low on the neighbour's lawn east of me, looking west down the street: the van drives toward the lens (beams
flaring), then swings left up onto our lawn; the camera pans right with it onto me."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W, T, B = W2.W, W2.T, W2.B
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # world2 puts Part 1's folder first: its kit_q3 would shadow ours
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 39; KEYF = dict(a=18, b=26, c=36)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = K.front_lawn_night(-40, 40)         # same lawn as 12-15 (no front tree / mailbox / street trees)

me, van = K.night_set()
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the van: down the street, swing up onto the lawn, bump, stop
#   f, x, y, z, yaw (deg, 90 = heading east, 180 = north), pitch (deg, - = nose up)
VK = [(1, -19.0, 2.2, 0.03, 90, 0), (9, -11.0, 2.2, 0.03, 90, 0), (17, -3.2, 2.2, 0.03, 90, 0), (20, -0.4, 2.2, 0.03, 90, 1.5),
      (23, 2.9, 2.6, 0.03, 104, 0.5), (25, 4.8, 3.9, 0.05, 132, 0), (26, 5.5, 4.9, 0.12, 148, -7), (27, 5.85, 5.9, 0.19, 160, -3),
      (28, 6.05, 7.0, 0.16, 170, 3), (30, 6.25, 8.5, 0.04, 178, -1.5), (32, 6.3, 9.4, 0.0, 180, 0), (33, 6.3, 9.58, 0.0, 180, 2.4),
      (35, 6.3, 9.6, 0.0, 180, -0.9), (37, 6.3, 9.6, 0.0, 180, 0.3), (39, 6.3, 9.6, 0.0, 180, 0)]       # ends at K.VAN_STOP
for f, x, y, z, yaw, pit in VK:
    K.key_obj(van, f, loc=(x, y, z), rot=(pit, 0, yaw))
K.van_wheel_spin('van', VK)

# ---------------------------------------------------------------- me
HEADP = Vector((K.SEAT[0], K.SEAT[1], 9.5))
def vlook(f):
    """head turn (deg) toward the van at frame f (my facing is -Y; + = my left / +X)."""
    p = next(Vector(v[1:4]) for v in VK if v[0] >= f)
    d = p - HEADP; return max(-80, min(80, math.degrees(math.atan2(d.x, -d.y))))
K.seat(me, 1, 'meh', head=(-22, -16, 4))                                    # gazing up at the stars, bored
K.seat(me, 8, None, head=(-20, -12, 2))
me.face(11, 'sleep'); me.face(12, 'meh')                                    # slow bored blink
K.seat(me, 15, None, head=(-14, -6, 2))
K.seat(me, 18, 'flat', head=(30, -8, 0))                                    # headlights on the street: look down at them
K.seat(me, 22, None, head=(36, 10, 0))
# the beams swing up across my face: squint + shade the eyes with the left hand
K.seat(me, 24, 'flat', head=(20, 24, 4))
K.seat(me, 25, 'tired', head=(12, 26, 6), shade='L')
K.seat(me, 28, None, head=(10, 24, 8), shade='L')
K.seat(me, 30, None, head=(22, 30, 4), la=(70, -10, 10), le=60)
K.seat(me, 32, 'worried', head=(40, 40, 0), body_extra=(10, 6, 0))       # sit up, look down at it beside my sneaker
K.seat(me, 35, None, head=(44, 44, -4), body_extra=(12, 7, 0))
K.seat(me, 39, None, head=(43, 43, -3), body_extra=(12, 7, 0))

# ---------------------------------------------------------------- camera: low on the lawn, panning left with the van
cam = B.cam((0, 0, 0), (0, 0, -1), lens=16)
for f, p, look, lens in ((1, (18.2, 9.0, 0.8), (-2.0, 6.2, 6.4), 21), (17, (17.9, 9.05, 0.82), (-1.0, 8.6, 6.8), 21),
                         (24, (17.6, 9.1, 0.85), (0.4, 11.8, 7.2), 21.5), (30, (17.2, 9.15, 0.88), (1.4, 13.0, 7.0), 22),
                         (39, (16.7, 9.2, 0.9), (1.8, 13.4, 6.8), 23)):
    T.cam_key(cam, f, Vector(p), Vector(look), lens=lens, focus=15.0, fstop=4.0)

B.finish()
K.linear_after_finish_wheels('van')
B.shake(cam, 25, 30, amp=0.008, freq=9, seed=4)       # the kerb bump
K.render_block(s, mode, KEYF, __file__)
