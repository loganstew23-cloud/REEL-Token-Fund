"""SHOT 17 (50.76-52.54 s): Follow for part three.
usage: /opt/bpy/bin/python shot17.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, THE MOUNTAINS, straight on from shot 16's last frame (same camera, the closed-eye creases on the breather's face).
"Follow" (fr 3): the creases vanish and the rock lids lift: its EYES OPEN (fr 4-9, W2.open_eyes) and glow yellow, lighting the
slope; the hill draws a breath. The camera SNAPS a fast push-in up to the eyes (fr 3-10, shake on arrival) and holds on them."""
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
FRAMES = 21; KEYF = dict(a=3, b=8, c=18)
rad = math.radians
OPEN = 4

s = B.reset(spp=spp, pct=pct)
K.mountain_night(eyes_at=OPEN)
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the eyes open, the hill breathes in
W2.open_eyes(OPEN, OPEN + 5)
K.breath_keys([(1, 0.55), (OPEN, 0.3), (12, 1.0), (FRAMES, 0.85)], amp=0.05)
K.eye_lights([(1, 0.0), (OPEN, 0.0), (OPEN + 5, 5500.0), (14, 4200.0), (FRAMES, 5000.0)])
K.shake_trees([OPEN + 2, 12], amp=4.0)

# ---------------------------------------------------------------- camera: 16's end frame, then a fast push-in to the eyes, hold
cam = B.cam((0, 0, 0), (0, 0, -1), lens=27)
EYES = Vector((-64.0, 346.0, 78.0))         # aimed a hair left of centre: the moon sits whole in the top-left corner
T.cam_key(cam, 1, Vector((-45.0, 158.0, 4.4)), Vector((-58.0, 470.0, 123.0)), lens=27, focus=322.0, fstop=16)
T.cam_key(cam, 3, Vector((-45.0, 158.5, 4.5)), Vector((-58.0, 470.0, 123.0)), lens=27, focus=322.0, fstop=16)
T.cam_key(cam, 9, Vector((-59.0, 196.0, 64.0)), EYES + Vector((0, 0, -1)), lens=27, focus=150.0, fstop=16)
T.cam_key(cam, 10, Vector((-59.5, 199.0, 67.0)), EYES, lens=28, focus=147.0, fstop=16)
T.cam_key(cam, FRAMES, Vector((-60.0, 206.0, 70.0)), EYES, lens=29, focus=140.0, fstop=16)

B.finish()
B.shake(cam, 9, 15, amp=0.02, freq=9, seed=4)
W2.lean()
K.render_block(s, mode, KEYF, __file__)
