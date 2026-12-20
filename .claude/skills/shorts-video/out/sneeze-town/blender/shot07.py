"""SHOT 07 (24.79-29.19 s, F53): So this town has one rule. No flowers. Ever.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
NO-FLOWERS SIGN (-6, -21) facing -Y. f1-21: camera pushes in on the sign (board fills the frame on "one rule", f18-21).
f22-31: tilt down / pull back; the KID walks in from the left holding a TULIP up at face height, beaming ("No" f31).
f30-34: the COP strides in from the right and plucks it out of his hand on "flowers" (f34); kid 'frown'.
f36-46: the cop steps to the bin (-3.9, -21.9), flips the lid, drops the tulip in, SLAMS the lid (f46).
f47-53: on "Ever." (f48) he turns and stares straight into the camera, arms crossed, 'angry'. Camera: push, then a small whip
in to his stare (40 mm)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 53; KEYF = dict(a=18, b=35, c=50)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=46, azim=-30)
W.ground(fields=False)
W.square(statue_on=True)
W.south_street(x0=-40, x1=30, houses=False, cars=False)
T.anim_setup(FRAMES)

GZ = 0.05
kid = W.kid(); cop = W.cop()
tk = W.tulip('tulip_kid', 0.58); tc = W.tulip('tulip_cop', 0.58); tf = W.tulip('tulip_fall', 0.58)
bin_root, lid = K.hinged_bin('nf_bin', (-3.9, -21.75, GZ))

# ---------------------------------------------------------------- KID: walks in from the left, tulip held up proudly
BT.hold(kid, tk, 'R', (0, 0, -0.9))
UP = dict(ra=(120, 12), re=55)
def tkrot(f, ra0, re0):
    tk.rotation_euler = (rad(ra0 + re0), 0, 0); tk.keyframe_insert('rotation_euler', frame=f)
A.plant(kid, 1, (-10.5, -22.4, GZ), 90, 'stand', 'smile', GZ, **UP); tkrot(1, 120, 55)
A.walk(kid, 22, 31, (-10.4, -22.4, GZ), (-6.75, -22.4, GZ), period=8, rot_z=90, expr='happy', over=dict(UP, head=(-6, 0, 0)))
for f in (22, 31): tkrot(f, 120, 55)
A.plant(kid, 33, (-6.7, -22.4, GZ), 90, 'stand', 'happy', GZ, head=(-10, -20, 0), ra=(135, 10), re=45); tkrot(33, 135, 45)  # shows it off
A.plant(kid, 35, (-6.75, -22.4, GZ), 90, 'stand', 'shock', GZ, head=(-14, 20, 0), ra=(110, 10), re=30, body=(-6, 0, 0))
A.plant(kid, 38, (-6.8, -22.4, GZ), 90, 'stand', 'frown', GZ, head=(-12, 40, 0), ra=(20, 8), re=20, la=(10, 8), body=(-3, 0, 0))
A.plant(kid, 44, (-6.8, -22.4, GZ), 90, 'stand', None, GZ, head=(-6, 50, 0), ra=(10, 8), re=15, la=(8, 8), le=15)
A.plant(kid, 53, (-6.8, -22.4, GZ), 90, 'stand', None, GZ, head=(-4, 54, 4), ra=(8, 8), re=15, la=(8, 8), le=15)
B.show(tk, 1, True); B.show(tk, 35, False)

# ---------------------------------------------------------------- COP: strides in from the right, plucks it, bins it, stares
BT.hold(cop, tc, 'R', (0, 0, -0.9)); B.show(tc, 1, False); B.show(tc, 35, True); B.show(tc, 43, False)
def tcrot(f, ra0, re0):
    tc.rotation_euler = (rad(ra0 + re0), 0, 0); tc.keyframe_insert('rotation_euler', frame=f)
A.plant(cop, 1, (-1.0, -22.45, GZ), -90, 'stand', 'angry', GZ)
A.walk(cop, 27, 33, (-2.6, -22.45, GZ), (-5.75, -22.45, GZ), period=6, rot_z=-90, expr='angry', sw=34, kn=50)
A.plant(cop, 34, (-5.85, -22.45, GZ), -90, 'stand', 'angry', GZ, ra=(82, -4), re=22, body=(10, 0, 0), head=(14, 0, 0))   # plucks it
tcrot(34, 82, 22)
A.plant(cop, 36, (-5.8, -22.45, GZ), -90, 'stand', None, GZ, ra=(100, -10), re=50, body=(-2, 0, 0), head=(-6, 0, 0))
tcrot(36, 100, 50)
A.plant(cop, 38, (-5.5, -22.4, GZ), 20, 'stand', None, GZ, ra=(60, 10), re=40, ll=(20, 0), rl=(-15, 0), lk=25)          # turns to the bin
tcrot(38, 60, 40)
A.plant(cop, 41, (-4.55, -22.2, GZ), 80, 'stand', None, GZ, ra=(70, 5), re=30, la=(70, -5), le=20)    # left hand flips the lid
tcrot(41, 70, 30)
A.plant(cop, 43, (-4.55, -22.2, GZ), 80, 'stand', None, GZ, ra=(62, 8), re=20, la=(95, -5), le=10, head=(14, 0, 0))   # drops it
A.plant(cop, 45, (-4.55, -22.2, GZ), 80, 'stand', None, GZ, ra=(5, 8), re=10, la=(110, -5), le=15, head=(10, 0, 0), body=(8, 0, 0))
A.plant(cop, 46, (-4.55, -22.2, GZ), 80, 'stand', None, GZ, ra=(5, 8), re=10, la=(55, -5), le=10, head=(14, 0, 0), body=(16, 0, 0))   # SLAM
CROSS = dict(la=(30, 4, -90), ra=(24, 4, -90), le=95, re=95)
A.plant(cop, 48, (-4.6, -22.2, GZ), 0, 'stand', 'angry', GZ, head=(-4, 0, 0), body=(-3, 0, 0), **CROSS)              # "Ever.": stare
A.plant(cop, 53, (-4.6, -22.2, GZ), 0, 'stand', None, GZ, head=(-6, 0, 3), body=(-3, 0, 0), **CROSS)
# lid: flips open, then SLAM
for f, a in ((1, 0), (40, 0), (42, 105), (45, 110), (46, 0), (47, -4), (48, 0)):
    lid.rotation_euler = (rad(a), 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
# the falling tulip: appears in his hand at f43, drops into the bin
B.show(tf, 1, False); B.show(tf, 43, True); B.show(tf, 46, False)
bpy.context.scene.frame_set(43); h = cop.hand_world('R')
A.key_obj(tf, 43, loc=(h.x, h.y, h.z - 0.05), rot=(0, 0, 0))
A.key_obj(tf, 45, loc=(-3.9, -21.75, GZ + 0.55), rot=(25, 0, 40))

# ---------------------------------------------------------------- camera
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1,  Vector((-6.6, -30.0, 2.3)), Vector((-6.0, -21.0, 2.55)), lens=30, focus=9.0, fstop=5.6)
T.cam_key(cam, 12, Vector((-6.35, -27.6, 2.5)), Vector((-6.0, -21.0, 2.62)), lens=32, focus=6.6, fstop=5.6)
T.cam_key(cam, 20, Vector((-6.1, -25.9, 2.6)), Vector((-6.0, -21.0, 2.65)), lens=34, focus=4.9, fstop=5.6)
T.cam_key(cam, 24, Vector((-6.1, -26.3, 2.3)), Vector((-6.1, -21.5, 2.0)), lens=30, focus=4.4, fstop=5.6)
T.cam_key(cam, 31, Vector((-5.9, -27.4, 1.95)), Vector((-6.0, -21.8, 1.65)), lens=27, focus=5.1, fstop=5.6)
T.cam_key(cam, 38, Vector((-5.6, -27.3, 1.9)), Vector((-5.5, -21.8, 1.5)), lens=27, focus=5.2, fstop=5.6)
T.cam_key(cam, 46, Vector((-5.0, -26.9, 1.85)), Vector((-4.6, -21.9, 1.4)), lens=29, focus=4.8, fstop=5.6)
T.cam_key(cam, 49, Vector((-4.65, -25.0, 1.78)), Vector((-4.6, -22.2, 1.62)), lens=40, focus=2.8, fstop=4)
T.cam_key(cam, FRAMES, Vector((-4.63, -24.8, 1.77)), Vector((-4.6, -22.2, 1.63)), lens=42, focus=2.6, fstop=4)

B.finish()
A.linear([tf])
B.shake(cam, 46, 49, amp=0.015, freq=8, seed=3)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
