"""SHOT 02 (4.23-7.47 s): By Friday, our house only came up to my belly button.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
FRONT YARD, DAY. Me (12 m) stand right beside the WEST gable end of our house, so the roof ridge (z 5.6) reads at my belly
button side by side (from the street the house hid too much of me when I stood behind it, and the ridge is out of arm's reach
from the back yard). "By Friday": the front door swings open, Mom steps out over the porch onto the path. "our house": she shades her eyes and
looks up, up, up ('open'); I look down at her. "came up to my": I lift my left arm and lay the forearm on the roof ridge like a
kitchen counter, leaning on it; it lands on "belly button" (f30); tiny 'chill' smirk, head tilt.
Camera: on the road edge south-west of the house, 16 mm, low, starts on Mom at the door and tilts up to my face with a slight push."""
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
FRAMES = 39; KEYF = dict(a=9, b=21, c=33)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=1.0, downtown_on=False, school_on=False, x0=-42, x1=30)
W2.mountains(); K.hide_breather_eyes(); K.far_ground()
K.fix_lamps()
K.move_obj('hh_tree', (3.6, 11.2, 0))          # stood between the camera and me
K.move_obj('lampN1', (-27.0, 7.4, 0))          # lamp post right in front of the lens

me = W2.giant(12); U = me.U
mom = W.mom()
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- front door + MOM
door = H['door']
for f, a in ((1, 0), (2, 0), (5, 106), (6, 100)):
    door.rotation_euler = (0, 0, rad(a)); door.keyframe_insert('rotation_euler', frame=f)
PORCH = 0.2; MZ = 0.04                                          # porch top, path top
K.plant(mom, 1, (-1.95, 18.2, 0.1), 0, 'stand', 'smile')
K.walk(mom, 3, 7, (-1.95, 18.0, 0.1), (-1.95, 16.4, PORCH), period=8, rot_z=0, sw=24)
K.walk(mom, 8, 12, (-1.95, 16.0, PORCH), (-1.95, 14.4, MZ), period=8, rot_z=0, sw=24)
mom.face(3, 'smile')
RZ = -112                                                       # facing me (north-west), 3/4 to the camera
SH = dict(ra=(128, -30, 10), re=115, la=(0, 6))                 # right hand shading the eyes
K.plant(mom, 12, (-1.95, 14.4, MZ), RZ * 0.6, 'stand', None, head=(-4, -20, 0))
K.plant(mom, 15, (-1.95, 14.4, MZ), RZ, 'stand', 'open', head=(-12, 0, 0), **SH)
K.plant(mom, 17, (-1.95, 14.4, MZ), RZ, 'stand', None, head=(-24, 0, 4), body=(-3, 0, 0), **SH)        # up
K.plant(mom, 21, (-1.95, 14.4, MZ), RZ, 'stand', None, head=(-38, 0, -3), body=(-7, 0, 0), **SH)       # up
K.plant(mom, 25, (-1.95, 14.4, MZ), RZ, 'stand', 'shock', head=(-48, 0, 2), body=(-11, 0, 0), **SH)    # UP
K.plant(mom, 27, (-1.95, 14.4, MZ), RZ, 'stand', None, head=(-45, 0, 0), body=(-10, 0, 0), **SH)
K.plant(mom, FRAMES, (-1.95, 14.4, MZ), RZ, 'stand', None, head=(-46, 0, 3), body=(-10, 0, 0), **SH)
mom.face(31, 'open')

# ---------------------------------------------------------------- ME beside the gable end
GX, GY = -11.4, 22.0
RIDGE = Vector((-6.5, 22.0, 5.58 + 0.46 * U))                  # elbow joint height: forearm resting on the ridge top
def stand(f, expr=None, **over):
    d = dict(la=(-4, 5), ra=(-4, 5), le=8, re=8); d.update(over)
    K.plant(me, f, (GX + 0.74, GY, 0.0), 0, 'stand', expr, **d)        # = where the lean solve puts my feet (no slide)
def lean(f, side=9, expr=None, settle=0.0, **over):
    d = dict(ra=(-2, 4), re=10, body=(0, 4, side), ll=(0, side), rl=(0, -side)); d.update(over)
    me.root.location = (GX, GY, 0.0); me.root.rotation_euler = (0, 0, 0); me.P('stand', **d)
    me.pelvis.location.z += 0.0 - K.sole_z(me)
    K.arm_rest(me, 'L', RIDGE + Vector((0, 0, settle)), (1, 0, 0), solve_x=True)
    me.key(f)
    if expr: me.face(f, expr)
stand(1, 'chill', head=(4, 0, 2))
stand(12, None, head=(6, 4, 2))
stand(16, None, head=(20, 26, 4))                               # "our house": look down at Mom
stand(20, None, head=(24, 30, 6))
stand(24, None, head=(24, 30, 6), la=(40, 50), le=70)           # anticipation: arm up
lean(28, 9, None, settle=0.25, head=(24, 32, 8))
lean(30, 10, 'chill', settle=-0.05, head=(25, 32, 10))          # "belly button": forearm lands on the ridge
lean(32, 10, None, head=(24, 32, 9))
lean(36, 10, None, head=(22, 30, 13))                           # tiny head tilt, smirk
lean(FRAMES, 10, None, head=(22, 30, 13))
me.face(34, 'chill')

# ---------------------------------------------------------------- camera: sidewalk west of the house, tilt Mom -> my face
cam = B.cam((0, 0, 0), (0, 0, -1), lens=16)
T.cam_key(cam, 1, Vector((-13.6, 1.8, 0.8)), Vector((-4.0, 16.0, 4.2)), lens=16, focus=15, fstop=5)
T.cam_key(cam, 12, Vector((-13.5, 2.0, 0.8)), Vector((-4.6, 15.8, 4.6)), lens=16, focus=15, fstop=5)
T.cam_key(cam, 26, Vector((-13.3, 2.6, 0.85)), Vector((-6.6, 17.2, 6.4)), lens=16, focus=16, fstop=5)
T.cam_key(cam, FRAMES, Vector((-13.1, 3.3, 0.9)), Vector((-7.3, 17.6, 6.9)), lens=16, focus=16, fstop=5)

B.finish()
K.render_block(s, mode, KEYF, __file__)
