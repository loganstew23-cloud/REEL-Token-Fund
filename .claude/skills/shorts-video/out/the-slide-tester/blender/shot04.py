"""SHOT 04 (12.75-16.95 s): It's ninety feet tall, and the lifeguard at the bottom is wearing a helmet.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
fr 1-24: the camera starts on the yellow '90' sign on the stair tower (readable fr 1-9, "90" fr 10), then rockets up the stair
tower to the launch capsule on top (platform banner '90' + capsule, fr 20-24, "tall").
fr 25-50: whip down to the LIFEGUARD CHAIR by the pool: the lifeguard sits in his white crash helmet, knocks on it twice with his
knuckles (fr 32-39, "wearing"), then gives a slow, nervous thumbs up ('worried', "helmet" fr 44)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=5, b=22, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

# ---- LIFEGUARD in his chair: knock knock on the helmet, then a slow nervous thumbs up
lg = W.lifeguard(); th = K.thumb(lg, 'R')
rt = W.rescue_tube('rt'); W.hold(lg, rt, 'L', (0, -0.1, -0.85), (rad(80), 0, 0))
SEAT = Vector((12.6, 6.0, 2.11))
H['chair'].rotation_euler.z = rad(-90)        # world.lifeguard_chair(rot_z=90) actually faces +X (away from the pool): turn it to the pool
def sit(f, expr=None, **over):
    d = dict(la=(45, 10), le=50); d.update(over); lg.sit_at(SEAT, -90, 'sit', f=f, expr=expr, **d)
sit(1, 'flat', head=(0, 0, 0)); sit(26, None, head=(-4, 0, 0)); sit(29, None, head=(-6, 0, 0), ra=(120, 25), re=110)
for f, re, hd in ((31, 95, (4, 0, -6)), (33, 122, (6, 0, -10)), (35, 92, (4, 0, -6)), (37, 122, (6, 0, -10)), (39, 95, (2, 0, -4))):
    sit(f, None, ra=(160, 28), re=re, head=hd)              # knuckles on the helmet, twice
sit(42, 'frown', ra=(25, 8), re=60, head=(-2, 0, 4))
sit(45, None, ra=(32, 8), re=66, head=(0, 6, 8))           # thumbs up (slow, nervous wobble)
sit(48, None, ra=(30, 8), re=64, head=(-2, -6, 4))
sit(FRAMES, None, ra=(32, 8), re=66, head=(0, 4, 8))
lg.face(1, 'flat'); lg.face(31, 'determined'); lg.face(40, 'frown')
K.thumb_key(th, 1, False); K.thumb_key(th, 43, True)
# a couple of swimmers in the pool behind him (life, not clutter)
W.extras([('kid', 1, (8.0, 3.2, -0.75), 120, 'swim', 'grin'), ('guest', 2, (6.5, 8.2, -0.95), 60, 'idle', 'smile')], 1, FRAMES)

# ---- CAMERA: on the '90' sign -> rockets up the stair tower to the capsule -> whip down to the lifeguard
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
SG = H['sign90'].location
T.cam_key(cam, 1, Vector((SG.x + 0.4, SG.y - 5.6, SG.z - 0.7)), SG + Vector((0, 0, 0.1)), lens=30, focus=5.6, fstop=5)
T.cam_key(cam, 8, Vector((SG.x + 0.2, SG.y - 5.2, SG.z - 0.2)), SG + Vector((0, 0, 0.4)), lens=30, focus=5.2, fstop=5)
T.cam_key(cam, 14, Vector((4.6, 31.5, 15.0)), Vector((2.0, 40.0, 20.0)), lens=26, focus=10.0, fstop=8)
T.cam_key(cam, 20, Vector((2.4, 30.2, 25.4)), Vector((-1.5, 40.5, 27.6)), lens=26, focus=11.0, fstop=8)
T.cam_key(cam, 24, Vector((2.0, 30.6, 26.6)), Vector((-1.5, 40.8, 27.9)), lens=27, focus=10.8, fstop=8)
T.cam_key(cam, 27, Vector((6.5, 14.0, 12.0)), Vector((12.6, 6.0, 3.0)), lens=28, focus=12.0, fstop=8)
T.cam_key(cam, 30, Vector((9.0, 4.9, 3.25)), Vector((12.6, 6.2, 2.85)), lens=35, focus=3.6, fstop=3.5)
T.cam_key(cam, FRAMES, Vector((9.45, 5.2, 3.1)), Vector((12.6, 6.25, 2.9)), lens=38, focus=3.0, fstop=3.5)

B.finish()
B.shake(cam, 29, 31, amp=0.006, freq=6)
K.render_block(s, mode, KEYF, __file__)
