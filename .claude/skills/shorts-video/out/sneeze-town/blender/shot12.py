"""SHOT 12 (42.57-45.05 s, F30): Mrs. Patterson sneezed at a bee.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
SQUARE by the bakery. Mrs. Patterson (handbag in her left hand) faces east; a small bee buzzes in front of her face. 'ah' builds
f9-16 (on "Patterson" the camera finds her face), ACHOO on "sneezed" (f17): the puff hits the bee and it GROWS 10x (3 m), rising
as it grows so it never touches her, then hovers over her looking down, wings buzzing. On "bee" (f25) she backs away step by step,
clutching the bag to her chest ('worried'). Camera: profile two-shot (her face + the little bee), then drops low and slides behind her shoulder, tilting up to the giant bee."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=12, b=23, c=28)
rad = math.radians
SNZ = 17
G = 0.05

s = B.reset(spp=spp, pct=pct)
W.sky()
W.ground(fields=False); W.square(statue_on=False)
K.pollen_air('pollen', (5.5, 14.0, 2.0), (8.0, 6.0, 4.0), n=120, f0=1, f1=FRAMES, drift=(0.4, -0.3, 0.1), r=(0.006, 0.014), seed=8)
W.extras([(0, (10.5, 9.0, G), 140, 'idle', 'flat'), (4, (12.0, 17.5, G), -120, 'idle', 'meh'), (9, (1.5, 9.5, G), 30, 'idle', 'flat')], 1, FRAMES)
T.anim_setup(FRAMES)

# ---- Mrs. Patterson facing +X (rot 90); bag in the left hand, later hugged to her chest
pat = W.patterson(); P0 = (3.5, 14.0, G); RZ = 90
bag = dict(la=(14, 6), le=25)
A.plant(pat, 1, P0, RZ, 'stand', 'smile', head=(-4, 0, 0), **bag)
A.plant(pat, 6, P0, RZ, 'stand', 'flat', head=(-8, 6, 0), **bag)            # eyes on the bee
K.sneeze(pat, SNZ, P0, RZ, build=8, expr_after='shock', keep=bag, after_over=dict(head=(-26, 0, 0)), seed=4,
         puff_kw=dict(n=16, reach=1.0, size=0.08), head=(-18, 0, 0))
hug = dict(la=(60, -25), le=115)
# looks up at it, then backs away (-X) in small steps, clutching the bag
steps = [(22, 3.5), (25, 3.22), (27, 2.95), (FRAMES, 2.7)]
A.plant(pat, 22, P0, RZ, 'stand', 'worried', head=(-30, 0, 0), body=(-6, 0, 0), **hug)
for k, (f, x) in enumerate(steps[1:]):
    lift = k % 2 == 0
    A.plant(pat, f - 1, (x + 0.12, 14.0, G), RZ, 'stand', None, head=(-30, 0, 0), body=(-8, 0, 0),
            ll=(-14, 0) if lift else (0, 0), rl=(0, 0) if lift else (-14, 0), lk=25 if lift else 0, rk=0 if lift else 25, **hug)
    A.plant(pat, f, (x, 14.0, G), RZ, 'stand', None, head=(-28, 0, 0), body=(-6, 0, 0), **hug)

# ---- the bee: buzzes in front of her face, grows 10x on the sneeze while rising up + back, hovers looking down at her
bee = W.bee('bee', 1.0); br = bee['root']
fx = Vector((3.5 + 0.62, 14.0, 1.40))
import random; rr = random.Random(3)
for f in range(1, SNZ - 1, 2):
    A.key_obj(br, f, loc=fx + Vector((rr.uniform(-0.05, 0.05), rr.uniform(-0.08, 0.08), rr.uniform(-0.05, 0.05))), rot=(0, 0, -90 + rr.uniform(-12, 12)))
A.key_obj(br, SNZ - 1, loc=fx, rot=(0, 0, -90)); A.key_obj(br, SNZ, loc=fx + Vector((0.05, 0, 0)), rot=(-10, 0, -90))
up = Vector((5.9, 14.0, 3.6))
A.key_obj(br, SNZ + 2, loc=up + Vector((0, 0, 0.3)), rot=(8, 0, -90)); A.key_obj(br, SNZ + 4, loc=up, rot=(18, 0, -90))
for k, f in enumerate(range(SNZ + 6, FRAMES + 1, 3)):
    A.key_obj(br, f, loc=up + Vector((-0.25 * k, 0.12 * (1 if k % 2 else -1), 0.12 * (1 if k % 2 else -1))), rot=(20, 0, -90 + (5 if k % 2 else -5)))
B.grow(br, SNZ, 10)
W.flap(bee, 1, FRAMES, per=1, amp=50)

# ---- camera: 3/4 front of her face + the little bee, then low behind her shoulder tilting up to the giant bee
cam = B.cam((0, 0, 0), (0, 0, -1), lens=45)
T.cam_key(cam, 1,  Vector((3.95, 10.9, 1.25)), Vector((3.62, 14.0, 1.36)), lens=38, focus=3.1, fstop=3.5)
T.cam_key(cam, 9,  Vector((3.85, 11.1, 1.25)), Vector((3.62, 14.0, 1.38)), lens=40, focus=2.9, fstop=3.5)
T.cam_key(cam, 14, Vector((3.75, 11.3, 1.25)), Vector((3.65, 14.0, 1.40)), lens=42, focus=2.7, fstop=3.5)
T.cam_key(cam, 23, Vector((3.0, 10.9, 0.85)), Vector((4.6, 14.1, 2.4)), lens=24, focus=4.0, fstop=5)
T.cam_key(cam, FRAMES, Vector((1.50, 12.4, 0.5)), Vector((5.30, 14.2, 3.2)), lens=24, focus=4.4, fstop=6)

B.finish()

A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
