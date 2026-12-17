"""SHOT 10 (31.09-35.29 s): Month six, seven six. I start ducking under every door.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
HERO HOUSE front door. Me (m6, 2.45 m; the door is 2.1 m) stride up the path onto the porch, push the door open and on
"seven six" (fr 15-16) walk face-first into the wall above the door: head snaps back, small camera shake, 'tired' wince, I rub my
forehead and look up at the door top ('meh'). Then on "ducking under every door" (fr 31-48) I turn sideways (face to camera),
squat and lean my head under the door top, and shuffle sideways into the house. Camera: from the lawn, three-quarter on the door,
swinging in from in front of me (walk) to the side (bonk), easing in on the squeeze."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=17, b=24, c=42)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-40, x1=30)
K.fix_lamps()
me = W.hero(6)
T.anim_setup(FRAMES)

DX = -2.0; PATH, PORCH, FLOOR = 0.04, 0.2, 0.1
K.open_front_door(H, 11, 14)                    # +100 deg = into the house (see kit_q3 note)

# ---------------------------------------------------------------- walk up the path (fr 1-9), step onto the porch (fr 11)
K.walk(me, 1, 9, (DX, 12.9, PATH), (DX, 15.2, PATH), period=8, rot_z=180, sw=26, arms=0.5, over=lambda f: dict(head=(-4, 0, 0)))
me.face(1, 'chill')
K.act(me, 11, (DX, 15.95, PORCH), 180, 'stand', None, ground=PORCH, ll=(30, 0), rl=(-10, 0), lk=20, rk=5, ra=(70, 4), re=15, la=(-10, 8), head=(-2, 0, 0))
K.act(me, 13, (DX, 16.3, PORCH), 180, 'stand', None, ground=PORCH, ll=(-10, 0), rl=(25, 0), lk=5, rk=25, ra=(84, 2), re=6, la=(10, 8), head=(0, 0, 0))
# ---------------------------------------------------------------- BONK (fr 15): face into the wall above the 2.1 m door
K.act(me, 15, (DX, 16.52, PORCH), 180, 'stand', None, ground=PORCH, ll=(18, 0), rl=(-8, 0), lk=12, rk=6, ra=(40, 6), re=20, la=(-6, 8), head=(4, 0, 0))
K.act(me, 16, (DX, 16.3, PORCH), 180, 'stand', 'tired', ground=PORCH, la=(8, 55), ra=(8, 55), le=30, re=30, head=(-34, 0, 0), body=(-12, 0, 0), ll=(-12, 0), rk=10)
K.act(me, 18, (DX, 16.22, PORCH), 180, 'stand', None, ground=PORCH, la=(4, 30), ra=(4, 30), le=25, re=25, head=(-8, 0, 0), body=(-3, 0, 0))
# rub the forehead, turned a little to the camera (fr 20-27)
RUB = dict(ra=(150, -12), re=130, la=(0, 8), le=10, head=(8, -18, 0), body=(4, -6, 0))
K.act(me, 20, (DX, 16.22, PORCH), 180, 'stand', None, ground=PORCH, **RUB)
K.act(me, 23, (DX, 16.22, PORCH), 180, 'stand', None, ground=PORCH, **dict(RUB, ra=(145, -18), head=(10, -22, 4)))
K.act(me, 26, (DX, 16.22, PORCH), 180, 'stand', 'meh', ground=PORCH, **RUB)
# look up at the door top, sigh (fr 28-31)
K.act(me, 29, (DX, 16.22, PORCH), 180, 'stand', None, ground=PORCH, la=(0, 6), ra=(0, 6), le=8, re=8, head=(-28, 0, 0))
K.act(me, 31, (DX, 16.24, PORCH), 180, 'stand', None, ground=PORCH, la=(4, 4), ra=(4, 4), le=10, re=10, head=(-20, 0, 0), body=(6, 0, 0), lift=-0.04)
# ---------------------------------------------------------------- DUCK: turn sideways (face camera), squat, lean head under, shuffle in
SX = DX - 0.4           # duck root x: the forward-leaning head clears the right jamb (x -1.5)
def squeeze(f, y, k):
    # 'duck' facing the camera (+X), sideways through the door: low sit-squat with BOTH FEET FLAT on the floor (shins vertical:
    # net thigh = fwd - lean = 90, lk = 90), back leaned 30 deg so the head passes under the 2.1 m door top; small shuffle steps.
    g = PORCH if y < 17.05 else FLOOR
    K.act(me, f, (SX, y, g), 90, 'duck', None, ground=g, ll=(120, 10 + 5 * k), rl=(120, 10 - 5 * k), lk=90, rk=90,
          la=(40, 6), ra=(40, 6), le=50, re=50, body=(30, 0, 3 * k), head=(-24, 0, -4 * k))
K.act(me, 33, (DX - 0.2, 16.1, PORCH), 120, 'duck', None, ground=PORCH, ll=(70, 6), rl=(70, 6), lk=60, rk=60, la=(25, 6), ra=(25, 6),
      le=30, re=30, body=(18, 0, 0), head=(-14, 0, 0))
squeeze(35, 16.1, 0)
for j, f in enumerate(range(37, FRAMES + 1, 2)):
    y = 16.1 + 1.3 * (f - 35) / (FRAMES - 35)
    squeeze(f, y, 1 if j % 2 == 0 else -1)
me.face(33, 'meh')

# ---------------------------------------------------------------- camera
cam = B.cam((0, 0, 0), (0, 0, -1), lens=26)
T.cam_key(cam, 1, Vector((0.7, 15.6, 1.35)), Vector((-2.0, 13.1, 1.5)), lens=27, focus=3.7, fstop=4)
T.cam_key(cam, 11, Vector((1.35, 12.0, 1.5)), Vector((-2.0, 16.4, 1.55)), lens=29, focus=5.6, fstop=5)
T.cam_key(cam, 16, Vector((1.4, 11.9, 1.55)), Vector((-2.0, 16.6, 1.6)), lens=30, focus=5.8, fstop=5)
T.cam_key(cam, 30, Vector((1.3, 12.1, 1.5)), Vector((-2.0, 16.75, 1.5)), lens=31, focus=5.7, fstop=5)
T.cam_key(cam, FRAMES, Vector((1.05, 12.6, 1.35)), Vector((-2.0, 16.9, 1.3)), lens=33, focus=5.3, fstop=5)

B.finish()
B.shake(cam, 15, 20, amp=0.025, freq=9.0)
K.render_block(s, mode, KEYF, __file__)
