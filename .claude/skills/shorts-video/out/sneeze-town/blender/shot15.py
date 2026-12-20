"""SHOT 15 (49.54-52.51 s, F36): And right now, I'm looking at you.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
BEDROOM at night, same seat as 14. Me in profile (facing west), hand still clamped under my nose, 'strain' + trembles.
"right now" (f6-16): I slowly swivel on the bed toward the camera, eyes open heavy ('meh'), hand still on my face.
"I'm looking" (f18-19): I let go of my nose (hand drops to my thigh) and look straight into the lens, dry 'chill'.
"at you" (f23-34): the sneeze comes: nose up, head and chest tilt back slowly, face 'ah' (open mouth, heavy eyes, worried brows).
f35-36: the head snaps back to the max 'ah' (the sneeze is about to hit the viewer). End on that frame, no achoo.
Camera: from my left side (south), slow push to an extreme close-up of the face, 40 -> 50 mm, DOF on the face."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=3, b=20, c=36)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(night=True)
K.night_bedroom(room=float(os.environ.get('RK', 0.0)), slit=float(os.environ.get('SK', 0.12)), lamp=float(os.environ.get('LK', 0.55)),
                moon_key=float(os.environ.get('MK', 28)), fill=float(os.environ.get('FK', 5)), fill_loc=(80.7, 298.25, 1.75))
K.tissue_mess()
K.wall_calendar((82.19, 299.55, 1.78), 3)          # the three crossed-out days from 14 (static)
c = W.me()

T.anim_setup(FRAMES)

X, Y = 81.32, 299.72
HT = -22      # head turned into the right hand while holding (blocky arms only reach the face this way)
def hold(f, rot, lean=14, side=0, head=(13, 0, 0), expr=None):
    pose = K.sit_pose(lean=lean, side=side, head=(head[0], HT + head[1], head[2]))
    K.hold_pose(c, f, X, Y, rot, pose, expr, face_x=-0.2, face_z=-0.24, left='thigh')
def free(f, rot, lean=4, side=0, head=(0, 0, 0), expr=None, **kw):
    pose = K.sit_pose(lean=lean, side=side, head=head, **kw)
    K.rest_right(c, f, X, Y, rot, pose, expr, left='thigh')

ROT = -78      # facing west (legs over the bed edge); the head turns 78 deg to look into the lens (camera south)
# profile, still holding it in (trembles)
hold(1, ROT, expr='strain')
hold(3, ROT, lean=15, side=0.7, head=(14, 1.5, 1.5))
hold(5, ROT, lean=14, side=-0.7, head=(12, -1.5, -1.5))
# "right now": eyes open (heavy) and slide toward the lens, hand still on the face
hold(7, ROT, head=(11, 0, 0), expr='meh')
hold(10, ROT, lean=12, head=(9, 10, 0))
# let go (hand drops to the thigh) and turn the head into the lens: square on "looking" (f19)
free(13, ROT, lean=8, head=(5, 30, 0))
free(16, ROT, lean=6, head=(2, 62, 0), expr='chill')
free(19, ROT, lean=5, head=(0, 78, 0))
free(22, ROT, lean=4, head=(-2, 78, 1))
# "at you": the sneeze builds, nose up, head + chest tilt back slowly
free(24, ROT, lean=3, head=(-8, 78, 0), expr='ah')
free(28, ROT, lean=1, head=(-15, 78, 1))
free(32, ROT, lean=-1, head=(-22, 78, 0))
free(34, ROT, lean=-2, head=(-26, 78, -1))
# snap to the max 'ah' on the last 2 frames
free(35, ROT, lean=-4, head=(-36, 78, 0), la=(-8, 16), ra=(-8, 16))
free(36, ROT, lean=-4, head=(-39, 78, 0), la=(-8, 16), ra=(-8, 16))

# ---- camera: from my left (south), slow push to an extreme close-up of the face
cam = B.cam((0, 0, 0), (0, 0, -1), lens=38)
T.cam_key(cam, 1,      Vector((80.12, 298.22, 1.62)), Vector((80.95, 299.75, 1.36)), lens=38, focus=1.72, fstop=2.8)
T.cam_key(cam, 10,     Vector((80.55, 298.34, 1.64)), Vector((81.03, 299.70, 1.43)), lens=40, focus=1.42, fstop=2.8)
T.cam_key(cam, 19,     Vector((81.18, 298.47, 1.66)), Vector((81.25, 299.50, 1.57)), lens=45, focus=1.03, fstop=2.8)
T.cam_key(cam, 28,     Vector((81.27, 298.72, 1.71)), Vector((81.32, 299.58, 1.64)), lens=48, focus=0.86, fstop=2.8)
T.cam_key(cam, FRAMES, Vector((81.35, 298.98, 1.76)), Vector((81.38, 299.72, 1.66)), lens=50, focus=0.74, fstop=2.8)

B.finish()
B.shake(cam, 34, FRAMES, amp=0.012, freq=6)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
