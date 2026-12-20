"""SHOT 16 (48.95-50.76 s): And one of them was breathing.
usage: /opt/bpy/bin/python shot16.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, THE MOUNTAINS. Static wide from the fields south of the range (a few dark pines in the foreground for depth), the moon
above. The middle mountain, the BREATHER (eyes CLOSED), slowly fills with a breath: the whole hill rises (peak on "breathing",
fr 14) and starts to sink; its pines shiver, dust puffs roll out at its foot, birds burst off its slope. Dread.
Camera: static, a very slow push and a hair of tilt up (no cuts, no shake)."""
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
FRAMES = 22; KEYF = dict(a=3, b=14, c=21)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.mountain_night()
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the breath: still... in (peak on "breathing") ... out
K.breath_keys([(1, 0.0), (3, 0.0), (14, 1.0), (FRAMES, 0.55)], amp=0.05)
K.shake_trees([5, 10, 14], amp=5.0)
K.dust_puffs('dust', (-60.0, 292.0, 2.0), n=16, f0=7, f1=FRAMES, r0=10.0, r1=70.0, rise=6.0, size=(6.0, 12.0),
             spread=(math.pi * 1.05, math.pi * 1.95))
K.birds('bird', (-60.0, 340.0, 70.0), n=10, f0=8, f1=FRAMES, spread=70.0, rise=70.0, size=2.6)

# ---------------------------------------------------------------- camera: static wide, a very slow push
cam = B.cam((0, 0, 0), (0, 0, -1), lens=26)
T.cam_key(cam, 1, Vector((-44.0, 150.0, 4.0)), Vector((-58.0, 470.0, 122.0)), lens=26, focus=330.0, fstop=16)
T.cam_key(cam, FRAMES, Vector((-45.0, 158.0, 4.4)), Vector((-58.0, 470.0, 123.0)), lens=27, focus=322.0, fstop=16)

B.finish()
W2.lean()
K.render_block(s, mode, KEYF, __file__)
