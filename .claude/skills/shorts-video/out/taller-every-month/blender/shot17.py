"""SHOT 17 (56.87-58.54 s): Follow for part two.
usage: /opt/bpy/bin/python shot17.py -- a|b|c|anim|<frame> [pct] [spp]
Wide back yard at dusk: I sit by the tiny house, phone down on my lap. The ground shudders (camera shake, roof rattles) and I
POP a little bigger (root scale 1.0 -> 1.09 -> 1.06); I look down at my hands, then straight at the camera, eyebrows up
('shock' -> 'worried'). Hold on that look (cliffhanger)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 20; KEYF = dict(a=2, b=8, c=16)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.backyard()
me, ph, fl = K.seated_giant(18)
for o in fl: o.scale = (0.001,) * 3
T.anim_setup(FRAMES)
SX, SY, _ = K.SEAT15

LAPD = dict(la=(44, 6), le=24, ra=(45, 0, -12), re=84)          # phone down at my chest (end of 16)
HANDS = dict(la=(62, 14), le=62, ra=(62, 14), re=62)             # both hands up in front, looking at them
# 1-3 still, staring (end of 16)
K.seat_key(me, 1, 1.0, head=(-4, 0, 3), body=(6, 0, -1), **LAPD); me.face(1, 'shock')
# 3-7 RUMBLE + POP bigger (anticipation squash, overshoot, settle)
K.seat_key(me, 3, 1.0, head=(-2, 0, 0), body=(8, 0, 0), **LAPD)
K.seat_key(me, 5, 1.13, head=(-14, 0, 0), body=(-4, 0, 0), **dict(LAPD, la=(30, 20), le=10)); me.face(4, 'open')
K.seat_key(me, 7, 1.07, head=(-8, 0, 0), body=(0, 0, 0), **LAPD)
K.seat_key(me, 8, 1.08, head=(10, 0, 0), body=(4, 0, 0), **HANDS)
# 8-11 look down at my hands (turning them)
K.seat_key(me, 10, 1.08, head=(32, 0, 0), body=(8, 0, 0), **dict(HANDS, la=(66, 10), ra=(66, 10))); me.face(9, 'worried')
# 11-13 snap up to the camera, eyebrows up
K.seat_key(me, 12, 1.08, head=(-8, 0, 0), body=(2, 0, 0), **dict(HANDS, la=(50, 14), ra=(50, 14), le=50, re=50)); me.face(12, 'shock')
K.seat_key(me, 13, 1.08, head=(-6, 0, 0), body=(2, 0, 0), **dict(HANDS, la=(48, 14), ra=(48, 14), le=48, re=48))
# 14-20 hold the look
K.seat_key(me, FRAMES, 1.08, head=(-5, 0, 2), body=(2, 0, 0), **dict(HANDS, la=(46, 14), ra=(46, 14), le=46, re=46)); me.face(16, 'worried')

# roof shingles rattle on the rumble
roof = bpy.data.objects['hh_roof']; r0 = roof.location.copy()
for f in range(1, 13):
    a = 0.05 if 3 <= f <= 9 else 0.0
    roof.location = r0 + Vector((0, 0, a * (1 if f % 2 else -1))); roof.keyframe_insert('location', frame=f)
B.FACE.add(roof.name)

# ---- camera: wide from the yard, slow push; it shakes with the ground
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
T.cam_key(cam, 1, Vector((SX + 2.1, SY + 10.8, 3.1)), Vector((SX + 0.3, SY, 2.5)), lens=25, focus=10.9, fstop=6)
T.cam_key(cam, FRAMES, Vector((SX + 1.8, SY + 9.4, 3.0)), Vector((SX + 0.2, SY, 2.7)), lens=27, focus=9.5, fstop=6)

B.finish()
B.shake(cam, 3, 10, amp=0.025, freq=10, seed=4)
K.render_block(s, mode, KEYF, __file__)
