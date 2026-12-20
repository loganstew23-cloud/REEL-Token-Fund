"""SHOT 11 (33.68-36.74 s, F37): A man in a lab coat got out and knocked on my shoe.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, FRONT YARD, same spot as 10. The van's sliding door rolls open ("man", fr 4-8), a warm dome light comes on: the SCIENTIST
stands in the doorway, lab coat lit ("lab coat", fr 10-14), looks up at me. "got out" (fr 15-20): he steps down onto the lawn into
the gap between the van and my left sneaker (its side is a white wall twice his height, red sole stripe). "knocked" (fr 23-29): three
sharp knuckle knocks on the side of my shoe. "shoe" (fr 31): he looks up. Me above: 'worried', flinching at each knock.
Camera: low in the gap south of the shoe, the man in profile between my shoe (left) and the van (right); on "shoe" it tilts up
my leg to my worried face looking down."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W, T, B = W2.W, W2.T, W2.B
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # world2 puts Part 1's folder first: its kit_q3 would shadow ours
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 37; KEYF = dict(a=12, b=24, c=35)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = K.front_lawn_night(-40, 40)         # same lawn as 12-15 (no front tree / mailbox / street trees)
me, van = K.night_set(door=(4, 8))
sci = W2.scientist()
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- me (sitting, looking down at him)
K.seat(me, 1, 'worried', head=(40, 22, 0), body_extra=(12, 6, 0))
K.seat(me, 5, None, head=(42, 26, -2), body_extra=(12, 6, 0))
me.face(9, 'shock'); me.face(11, 'worried')                                   # the door opens: a man!
K.seat(me, 12, None, head=(44, 30, -4), body_extra=(13, 7, 0))
K.seat(me, 20, None, head=(46, 32, -4), body_extra=(14, 8, 0))
for k, f in enumerate((24, 26, 28)):                                         # flinch at each knock
    K.seat(me, f, None, head=(40, 30, -6 + 2 * k), body_extra=(11, 8, 0))
    K.seat(me, f + 1, None, head=(45, 32, -4), body_extra=(14, 8, 0))
me.face(24, 'shock'); me.face(26, 'worried'); me.face(28, 'shock'); me.face(30, 'worried')
K.seat(me, 33, None, head=(47, 33, -3), body_extra=(14, 8, 0))
K.seat(me, 37, None, head=(46, 33, -2), body_extra=(14, 8, 0))

bpy.context.view_layer.update()
shoe = bpy.data.objects['hero.shoeL']; bb = [shoe.matrix_world @ Vector(v) for v in shoe.bound_box]
SX = max(p.x for p in bb); SY0 = min(p.y for p in bb); SY1 = max(p.y for p in bb)
print('shoe side x', round(SX, 2), 'y', round(SY0, 2), round(SY1, 2), 'z', round(min(p.z for p in bb), 2), round(max(p.z for p in bb), 2))

# ---------------------------------------------------------------- the scientist
VX, VY = K.VAN_STOP[0], K.VAN_STOP[1]
DOOR = Vector((VX - 0.75, VY + 0.55, 0.40))        # standing in the doorway recess (floor z 0.40), facing west
KN = Vector((SX + 0.62, (SY0 + SY1) / 2, 0.0))     # where he knocks from
CROUCH = dict(la=(10, 6), ra=(10, 6), le=20, re=20, ll=(45, 0), rl=(45, 0), lk=70, rk=70, body=(22, 0, 0), head=(10, 0, 0))
K.plant(sci, 1, DOOR, -90, 'stand', 'flat', **CROUCH)                       # ducked inside the van (it's only 1.8 m tall)
K.plant(sci, 8, DOOR, -90, 'stand', None, **CROUCH)
STEP = Vector((VX - 1.3, VY + 0.55, 0.40))                                    # on the step plate, outside the roofline
K.plant(sci, 10, STEP, -90, 'stand', None, la=(4, 4), ra=(4, 4), body=(6, 0, 0), head=(-6, 0, 0))
K.plant(sci, 11, STEP, -90, 'stand', 'determined', la=(4, 4), ra=(4, 4), head=(-34, 16, 0))   # looks way up at me
K.plant(sci, 14, STEP, -90, 'stand', None, la=(4, 4), ra=(4, 4), head=(-30, 14, 0))
# step down and out (fr 15-20)
K.plant(sci, 16, STEP + Vector((-0.4, -0.05, 0.0)), -95, 'stand', None, ground=0.0, ll=(-10, 0), rl=(30, 0), rk=35, la=(-20, 8), ra=(25, 8), body=(6, 0, 0))
K.plant(sci, 18, Vector((STEP.x - 0.75, STEP.y - 0.2, 0.0)), -110, 'stand', None, ll=(-10, 0), rl=(25, 0), rk=30, la=(18, 8), ra=(-18, 8))
K.walk(sci, 19, 21, (STEP.x - 0.8, STEP.y - 0.3, 0.0), (KN.x, KN.y, 0.0), period=4)
K.plant(sci, 22, KN, -90, 'stand', 'determined', head=(-4, 0, 0))
# three knocks on the side of the shoe (knuckle to the shoe wall)
KT = Vector((SX + 0.06, KN.y, 1.5))
def knock(c):
    K.reach_grid(c, 'R', KT, fwds=range(50, 121, 4), outs=range(-30, 31, 4), bends=(0, 10, 20, 30, 40), la=(0, 4), head=(-6, 0, 0), body=(4, 0, 0))
for f in (24, 26, 28):
    K.plant(sci, f - 1, KN, -90, 'stand', None, ra=(70, 0), re=95, head=(-4, 0, 0), body=(-2, 0, 0))
    K.plant(sci, f, KN, -90, 'stand', None, post=knock, la=(0, 4), head=(-6, 0, 0), body=(4, 0, 0))
print('knock miss', round((sci.hand_world('R') - KT).length, 2))
K.plant(sci, 30, KN, -90, 'stand', None, ra=(30, 0), re=60, head=(-20, 10, 0))
K.plant(sci, 32, KN, -90, 'stand', 'flat', ra=(4, 4), re=10, head=(-38, 20, 0), body=(-4, 0, 0))   # looks up at me
K.plant(sci, 37, KN, -90, 'stand', None, ra=(4, 4), re=10, head=(-40, 21, 0), body=(-4, 0, 0))

# ---------------------------------------------------------------- camera: low in the gap, profile; tilt up to my face on "shoe"
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
FACE = Vector((1.0, 14.0, 8.4))
for f, p, look, lens, foc in ((1, (3.0, 4.3, 0.8), (5.0, 10.1, 1.9), 26, 6.3), (12, (3.05, 4.5, 0.78), (4.9, 10.0, 1.9), 27, 5.9),
                              (20, (3.05, 4.9, 0.75), (4.3, 9.7, 1.4), 28, 5.0), (29, (3.1, 5.2, 0.75), (4.1, 9.6, 1.5), 28, 4.6),
                              (33, (3.2, 5.3, 0.9), (2.8, 11.0, 5.0), 22, 7.0), (37, (3.3, 5.4, 1.0), FACE, 19, 10.5)):
    T.cam_key(cam, f, Vector(p), Vector(look), lens=lens, focus=foc, fstop=3.2)

B.finish()
K.render_block(s, mode, KEYF, __file__)
