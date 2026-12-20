"""SHOT 14 (47.01-49.54 s, F30): I've been holding mine in for three days.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
BEDROOM at night (dimmed: warm desk lamp + cool moonlight, ceiling light way down). Me sitting on the edge of the bed (facing
west, feet tucked against the bed frame), right hand pressed under my nose (forearm up, the hand covers the mouth line),
left hand gripping the blanket; face 'strain'. Used tissues all over the floor, a tissue box beside me.
"holding" (f7): I clamp the hand harder (head dips into it, shoulders up). "mine in" (f11-18): trembling (2-frame head/body
jitters), the sneeze tries to come (head creeps back, eyes flick to 'ah' at f15) and I force it down (f17 hunch, 'strain').
"three days" (f20-24): on the wall calendar behind me three days pop crossed out in red, one per beat (f20, f22, f24).
Camera: slow push in from the front-left, 35 mm, DOF on me."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 30; KEYF = dict(a=5, b=15, c=26)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(night=True)
K.night_bedroom(room=float(os.environ.get('RK', 0.0)), slit=float(os.environ.get('SK', 0.12)), lamp=float(os.environ.get('LK', 0.55)),
                moon_key=float(os.environ.get('MK', 28)), fill=float(os.environ.get('FK', 2)), fill_loc=(79.3, 298.6, 1.7))
K.tissue_mess()
K.wall_calendar((82.19, 299.55, 1.78), 3, f_pop=(20, 22, 24))
c = W.me()

T.anim_setup(FRAMES)

X, Y, ROT = 81.32, 299.72, -72        # pelvis on the blanket near the west edge, body turned a little toward the camera (WSW)
log = []
HT = -22      # head turned into the right hand (blocky arms only reach the face this way), net face ~ west
def hk(f, lean=12, twist=0, side=0, head=(14, 0, 0), expr=None, lk=108, **kw):
    pose = K.sit_pose(lean=lean, twist=twist, side=side, head=(head[0], HT + head[1], head[2]), lk=lk, **kw)
    K.hold_pose(c, f, X, Y, ROT, pose, expr, face_x=-0.2, face_z=-0.24, left='thigh', report=log)

hk(1, expr='strain')
hk(4, lean=13, head=(15, -1, 2))
hk(6, lean=16, head=(16, -1, 0))                                          # "holding": clamps down, hunches into the hand
hk(7, lean=17, head=(17, -2, -1))
hk(9, lean=15, head=(13, 0, 2))
# "mine in": trembling, 2-frame jitters
for k, f in enumerate(range(11, 15)):
    j = 1 if k % 2 == 0 else -1
    hk(f, lean=14 + 0.6 * j, side=0.8 * j, head=(12 + j, 1.5 * j, 1.5 * j))
hk(15, lean=9, head=(4, 2, 0), expr='ah')                                # it tries to come out: head creeps back, eyes heavy
hk(16, lean=7, head=(0, 3, 2))
hk(17, lean=18, head=(17, -2, -2), expr='strain')                        # forced back down
hk(18, lean=16, side=-0.8, head=(14, -1, 1.5))
for k, f in enumerate(range(19, 31, 2)):
    j = 1 if k % 2 == 0 else -1
    hk(f, lean=15 + j * 0.5, side=0.7 * j, head=(13 + j, 1.5 * j, 1.5 * j))
print('HAND MISS (f, right, left) m:', log)

# ---- camera: slow push in from the front-left (south-west of me), 35 mm
cam = B.cam((0, 0, 0), (0, 0, -1), lens=35)
T.cam_key(cam, 1,      Vector((78.30, 298.15, 1.52)), Vector((81.10, 299.70, 1.10)), lens=35, focus=3.15, fstop=2.8)
T.cam_key(cam, 15,     Vector((78.95, 298.38, 1.51)), Vector((81.12, 299.66, 1.22)), lens=35, focus=2.45, fstop=2.8)
T.cam_key(cam, FRAMES, Vector((79.48, 298.58, 1.50)), Vector((81.15, 299.64, 1.30)), lens=35, focus=1.95, fstop=2.8)

B.finish()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
