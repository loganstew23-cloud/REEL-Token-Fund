"""SHOT 01 (0.00-4.23 s): The doctor was right. Now I grow a whole foot every single day.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
EARLY MORNING. Camera LOW on the front street, looking up over the house roof ridge at the morning sky (mountains far north).
Me (10 m) asleep on my back on the back lawn under Part 1's blue tarp (now it only covers my chest), birds on my chest.
f3-12 "The doctor was right": I SIT UP behind the house, my head rising over the ridge like a sunrise; the birds burst up and
flap over the roof past the camera; the tarp slides to my lap; the camera cranes up over the roof. "grow a whole foot" (f23-33):
big stretch, both arms straight up ('cheer' -> straight), yawn (mouth open, eyes shut). Arms come down (f34-37).
"every single day" (f37-51): I scratch my head, then look down at the tiny house, flat 'meh'."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
import bpy
from mathutils import Vector
W = W2.W; T, B = W2.T, W2.B
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # world2 puts Part 1's folder (its own kit_q1) first
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=9, b=31, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=18, azim=-80)
H = W.town(detail=1.0, downtown_on=False, school_on=False, x0=-50, x1=50)
W2.mountains()
K.fix_lamps(); K.clear_backyard(); K.back_door(); K.hide_breather_eyes(); K.far_ground()
K.move_obj('vt7', (15.5, 9.8, 0))          # street tree beside the camera filled the right third

me = W2.giant(10); U = me.U
HIP = Vector((0.6, 31.6, 0.5 * U))
import functools
K.situp_key = functools.partial(K.situp_key, knees=40)     # knees up: I sit close behind the house
# tarp: on my chest while I sleep (pelvis space), slides to my lap when I sit up
tarp = T.box('tarp', (4.4, 2.6, 0.035), (0, 0, 0), B.mat('Tarp#2e86de', '#2e86de', rough=0.6)); tarp.parent = me.pelvis
birds = [K.bird('bird0', '#2e86de', s=2.2), K.bird('bird1', '#e74c3c', s=2.2), K.bird('bird2', '#f1c40f', '#ffffff', s=2.0),
         K.bird('bird3', '#2e86de', s=2.0)]
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- ME
SLEEP = dict(la=(0, 14), ra=(0, 14), le=10, re=10)
K.situp_key(me, 1, HIP, 0, **SLEEP, head=(0, 0, 4)); me.face(1, 'sleep')
K.situp_key(me, 2, HIP, -2, **SLEEP, head=(-4, 0, 2))                                       # anticipation: settle back
# sit up (fast, a little overshoot), hands push off the lawn
K.situp_key(me, 4, HIP, 30, la=(-30, 20), ra=(-30, 20), le=20, re=20, head=(18, 0, 0))
K.situp_key(me, 7, HIP, 78, la=(-20, 18), ra=(-20, 18), le=15, re=15, head=(8, 0, 0)); me.face(7, 'meh')
K.situp_key(me, 9, HIP, 96, la=(5, 14), ra=(5, 14), le=25, re=25, head=(-6, 0, 0))
K.situp_key(me, 11, HIP, 88, la=(10, 12), ra=(10, 12), le=30, re=30, head=(-2, 0, 2))
K.situp_key(me, 19, HIP, 86, la=(12, 12), ra=(12, 12), le=32, re=32, head=(0, -6, 4))           # "Now I grow" - groggy hold
# big STRETCH: arms up (cheer) then straight up, lean back, yawn
K.situp_key(me, 22, HIP, 84, la=(30, 60), ra=(30, 60), le=60, re=60, head=(4, 0, 0))            # anticipation: elbows in
K.situp_key(me, 26, HIP, 80, la=(140, 30), ra=(140, 30), le=25, re=25, head=(-14, 0, 0))
me.face(26, 'meh')
K.situp_key(me, 30, HIP, 76, la=(168, 12), ra=(168, 12), le=4, re=4, head=(-24, 0, 0))
K.situp_key(me, 33, HIP, 74, la=(176, 8), ra=(176, 8), le=0, re=0, head=(-28, 0, 3))             # "foot": full stretch
K.set_face_raw(me, 28, 'open', 'eyes_shut')                                                     # yawn
K.situp_key(me, 35, HIP, 82, la=(110, 40), ra=(110, 40), le=40, re=40, head=(-10, 0, 0)); me.face(35, 'meh')
K.situp_key(me, 37, HIP, 88, la=(12, 14), ra=(12, 14), le=30, re=30, head=(2, 0, 0))             # arms down
# "every single day": scratch my head (right hand on top), then look down at the house
SCR = dict(la=(12, 14), le=30, ra=(150, 30, 0), head=(4, 0, -14))
K.situp_key(me, 39, HIP, 88, re=120, **SCR)
K.situp_key(me, 41, HIP, 88, re=95, **SCR)
K.situp_key(me, 43, HIP, 88, re=120, **SCR)
K.situp_key(me, 45, HIP, 90, la=(12, 14), le=30, ra=(18, 14), re=30, head=(26, 0, 0), body=(6, 0, 0)); me.face(45, 'meh')
K.situp_key(me, FRAMES, HIP, 90, la=(12, 14), le=30, ra=(16, 14), re=28, head=(28, 2, 2), body=(7, 0, 0))

# tarp: chest -> slides down -> lap
K.key_obj(tarp, 1, loc=(0, -0.5 * U - 0.03, 1.25 * U), rot=(90, 0, 0))
K.key_obj(tarp, 5, loc=(0, -0.5 * U - 0.03, 1.1 * U), rot=(90, 0, 0))
K.key_obj(tarp, 8, loc=(0, -0.6 * U, 0.95 * U), rot=(30, 0, 3))
K.key_obj(tarp, 11, loc=(0, -0.27 * U, 0.88 * U), rot=(-40, 0, 5))          # lies along my raised thighs

# birds: asleep on my chest, burst up over the roof and past the camera when I sit up
bpy.context.view_layer.update()
CH = HIP + Vector((0, 1.4 * U, 0.5 * U + 0.15))
starts = [CH + Vector((-1.2, 0.0, 0.0)), CH + Vector((0.6, 0.8, 0.0)), CH + Vector((1.4, -0.4, 0.0)), CH + Vector((-0.2, 1.6, 0.0))]
ends = [Vector((-9, 12, 11)), Vector((6, 13, 12.5)), Vector((12, 15, 9.0)), Vector((-3, 8, 13.5))]
for k, (b, a, e) in enumerate(zip(birds, starts, ends)):
    t0 = 3 + k
    mid = a.lerp(e, 0.35) + Vector((0, 0, 5.0))
    K.fly(b, [(1, tuple(a), 0, False), (t0, tuple(a), 0, True), (t0 + 6, tuple(mid), 0, True), (t0 + 14, tuple(e), 0, True),
              (FRAMES, tuple(e + (e - mid).normalized() * 12), 0, True)])

# ---------------------------------------------------------------- camera: low in the street, cranes up over the roof
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
T.cam_key(cam, 1, Vector((3.0, 7.0, 2.6)), Vector((0.8, 30, 7.4)), lens=26, focus=24, fstop=8)
T.cam_key(cam, 10, Vector((2.8, 9.0, 5.4)), Vector((0.7, 31, 6.8)), lens=26, focus=22, fstop=8)
T.cam_key(cam, 24, Vector((3.0, 15.5, 8.2)), Vector((0.6, 31.5, 6.4)), lens=25, focus=16, fstop=7)
T.cam_key(cam, 38, Vector((3.2, 19.0, 8.8)), Vector((0.6, 31.5, 6.0)), lens=24, focus=12.6, fstop=7)
T.cam_key(cam, FRAMES, Vector((3.4, 20.6, 8.9)), Vector((0.6, 31.5, 5.4)), lens=24, focus=11.4, fstop=7)

B.finish()
B.shake(cam, 5, 12, amp=0.012, freq=8, seed=2)
K.render_block(s, mode, KEYF, __file__)
