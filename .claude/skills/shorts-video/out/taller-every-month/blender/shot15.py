"""SHOT 15 (50.45-54.10 s): Then the doctor finally calls back, and he doesn't sound calm.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
Back yard at dusk, house windows glowing. Me (m18) sit on the back lawn by the house, a blue tarp over my lap like a blanket.
The tiny phone in my big hand buzzes (shakes, screen flashing) on "Then the doctor"; I look down at it, lift it up to read it on
"finally calls back", answer and hold it to my ear; on "doesn't sound calm" my face goes from 'meh' to 'worried', I lean in.
Camera: slow push-in from the yard, ending medium on my face and the tiny phone."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 44; KEYF = dict(a=6, b=18, c=38)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.backyard()
me, ph, fl = K.seated_giant(18)
T.anim_setup(FRAMES)
SX, SY, _ = K.SEAT15

LAP = dict(la=(35, 6), ra=(38, 6), le=32, re=40)                       # hands resting on the tarp
LOOKPH = dict(la=(35, 6), ra=(70, -12), re=105)                           # phone up in front of my face
EAR = dict(la=(35, 6), ra=(100, 0, -48), re=150)                         # phone at my right ear
# 1-6 phone buzzing on my lap, I stare off ('meh')
K.seat_key(me, 1, head=(-4, 12, 0), **LAP); me.face(1, 'meh')
K.seat_key(me, 5, head=(-2, 10, 2), **LAP)
# 7-12 I look down at it
K.seat_key(me, 8, head=(30, -6, 4), body=(6, 0, 0), **LAP); me.face(8, 'open')
K.seat_key(me, 12, head=(28, -6, 6), body=(6, 0, 0), **LAP); me.face(11, 'meh')
# 13-18 lift it up to read it ("finally calls back")
K.seat_key(me, 15, head=(12, -20, 4), body=(2, 0, 0), **LOOKPH)
K.seat_key(me, 18, head=(10, -22, 2), body=(2, 0, 0), **dict(LOOKPH, re=112))
# 19-24 answer + to the ear
K.seat_key(me, 20, head=(4, -10, 0), body=(2, 0, 0), **dict(LOOKPH, re=118))
K.seat_key(me, 24, head=(4, 8, 22), body=(2, 0, -6), **EAR)
K.seat_key(me, 28, head=(6, 8, 24), body=(3, 0, -7), **EAR)
# 30-44 "he doesn't sound calm": worried, lean in, left hand grips the tarp
K.seat_key(me, 31, head=(-4, 8, 20), body=(8, 0, -6), **dict(EAR, la=(42, 6), le=26)); me.face(31, 'worried')
K.seat_key(me, 34, head=(-2, 8, 22), body=(10, 0, -7), **dict(EAR, la=(44, 6), le=24))
K.seat_key(me, 38, head=(-3, 10, 21), body=(10, 0, -6), **dict(EAR, la=(44, 6), le=24))
K.seat_key(me, FRAMES, head=(-2, 8, 22), body=(11, 0, -7), **dict(EAR, la=(44, 6), le=24))

# phone buzz: shake + flashing screen f2-19, steady (answered) after
ph.keyframe_insert('location', frame=1); ph.keyframe_insert('rotation_euler', frame=1)
base_loc, base_rot = ph.location.copy(), ph.rotation_euler.copy()
for f in range(2, 19):
    j = 1 if f % 2 else -1
    ph.location = base_loc + Vector((0.012 * j, 0.0, 0.006 * j)) * (1 if f < 17 else 0)
    ph.rotation_euler = (base_rot.x, base_rot.y + rad(6) * j * (1 if f < 17 else 0), base_rot.z)
    ph.keyframe_insert('location', frame=f); ph.keyframe_insert('rotation_euler', frame=f)
    B.FACE.add(ph.name)
for f in range(1, 21):
    K.key_vis(fl, f, f < 19 and f % 2 == 0)
K.key_vis(fl, 21, False)

# ---- camera: slow push-in from the yard to a medium on my face + the phone
cam = B.cam((0, 0, 0), (0, 0, -1), lens=28)
T.cam_key(cam, 1, Vector((SX + 1.2, SY + 12.0, 3.0)), Vector((SX, SY, 1.7)), lens=27, focus=12.0, fstop=5)
T.cam_key(cam, 16, Vector((SX + 1.0, SY + 10.0, 2.9)), Vector((SX, SY, 2.0)), lens=29, focus=9.5, fstop=4.5)
T.cam_key(cam, 30, Vector((SX + 0.8, SY + 8.6, 2.8)), Vector((SX - 0.1, SY, 2.35)), lens=32, focus=8.6, fstop=4)
T.cam_key(cam, FRAMES, Vector((SX + 0.7, SY + 7.6, 2.9)), Vector((SX - 0.15, SY, 2.45)), lens=34, focus=7.6, fstop=4)

B.finish()
K.render_block(s, mode, KEYF, __file__)
