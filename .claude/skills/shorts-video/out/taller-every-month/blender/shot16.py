"""SHOT 16 (54.10-56.87 s): He says five inches a month was the slow part.
usage: /opt/bpy/bin/python shot16.py -- a|b|c|anim|<frame> [pct] [spp]
Back yard at dusk, close-up on my face, the tiny phone at my ear. "He says" - listening, worried; on "five inches" my eyes go
WIDE ('shock', small head jerk back); frozen, a faint tremble; on "the slow part" I slowly lower the phone from my ear.
Camera: dolly-zoom (moves back while the lens zooms 35 -> 70 mm) so the house and roof behind me loom and stretch."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 33; KEYF = dict(a=4, b=13, c=30)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.backyard()
me, ph, fl = K.seated_giant(18)
for o in fl: o.scale = (0.001,) * 3          # call already answered: no flashing
T.anim_setup(FRAMES)
SX, SY, _ = K.SEAT15

EAR = dict(la=(44, 6), le=24, ra=(100, 0, -48), re=150)
LOW1 = dict(la=(44, 6), le=24, ra=(70, 0, -30), re=125)      # phone coming down
LOW2 = dict(la=(44, 6), le=24, ra=(45, 0, -12), re=80)       # phone down by my chest
# 1-8 "He says": listening, worried
K.seat_key(me, 1, head=(-2, 8, 22), body=(10, 0, -7), **EAR); me.face(1, 'worried')
K.seat_key(me, 6, head=(-1, 6, 21), body=(10, 0, -6), **EAR)
# 9-14 "five inches": SHOCK, head jerks back (anticipation 1 frame), then frozen
K.seat_key(me, 8, head=(2, 6, 22), body=(11, 0, -6), **EAR)
K.seat_key(me, 10, head=(-12, 4, 16), body=(4, 0, -5), **EAR); me.face(9, 'shock')
K.seat_key(me, 12, head=(-9, 4, 17), body=(5, 0, -5), **EAR)
# 15-24 frozen, a faint tremble
for k, f in enumerate(range(14, 25, 2)):
    j = 1 if k % 2 else -1
    K.seat_key(me, f, head=(-9 + 0.6 * j, 4 + 0.8 * j, 17), body=(5, 0, -5 + 0.3 * j), **EAR)
# 25-33 "the slow part": slowly lower the phone, mouth open, eyes wide
K.seat_key(me, 27, head=(-6, 2, 10), body=(5, 0, -3), **LOW1)
K.seat_key(me, 31, head=(-4, 0, 4), body=(6, 0, -1), **LOW2)
K.seat_key(me, FRAMES, head=(-4, 0, 3), body=(6, 0, -1), **dict(LOW2, re=84))

# ---- camera: dolly-zoom on my face (keep the face the same size: distance ~ lens)
FACE = Vector((SX + 0.4, SY + 0.35, 2.7))
def dz(f, lens, d, dzz=0.0):
    p = FACE + Vector((0.35, d, -0.25 + dzz))
    T.cam_key(cam, f, p, FACE + Vector((0, 0, 0.05)), lens=lens, focus=(p - FACE).length, fstop=2.8)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=35)
dz(1, 35, 4.6); dz(9, 38, 5.0); dz(14, 50, 6.6); dz(24, 62, 8.2); dz(FRAMES, 70, 9.2)

B.finish()
K.render_block(s, mode, KEYF, __file__)
