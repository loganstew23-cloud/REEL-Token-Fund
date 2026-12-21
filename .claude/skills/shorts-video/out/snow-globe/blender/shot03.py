"""SHOT 03 (9.58-14.06 s, F54): The sky here is made of glass. You can touch it from the clock tower.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
f1 low at the plaza Christmas tree, the camera tilts up and rises in a full 360 SPIRAL around the clock tower (clock faces whip
past, the glass sky closes in, glare streak, fog beyond), f1-40. Me is already on the roof platform, standing on a little snowy
crate (the platform is 2.1 m under the glass: from the crate he reaches it). f30 I look up; f34 lift my arm; on "touch" (f37)
my palm presses FLAT on the glass, fingers spread, and a frost ring spreads from the hand. The camera arrives behind + below me,
so close the curved glass fills the top of the frame. f45 I look back over my shoulder at the camera and smile."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 54; KEYF = dict(a=1, b=24, c=50)
rad = math.radians
F_UP, F_LIFT, F_TOUCH, F_BACK = 30, 34, 37, 45

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']
ROOF = W.PLAT_Z + 0.08                                  # top of the roof's snow layer
ME = Vector((0.3, 0.5, ROOF)); RZ = 180.0                # faces north (+Y); the camera ends behind him (south)
crate = K.crate('StepCrate', (ME.x, ME.y, ROOF), (0.78, 0.6, 0.25), t)
FEET = Vector((ME.x, ME.y, ROOF + 0.25))
c = W.me(); c.root.parent = t; U = c.U
# the touch point on the glass, up + a little ahead of him, and the hand pose that puts the hand flat under it
TP = Vector((ME.x + 0.47, ME.y + 0.08, 0)); TP.z = W.glass_z(TP.x, TP.y)
HAND_T = TP - Vector((0, 0, 0.075))
LOOKUP = dict(head=(-38, 0, 0), body=(-6, 0, 0))
A.plant(c, 1, tuple(FEET), RZ, 'stand', 'smile', **dict(B.POSES['idle'], head=(-12, 10, 0)))
A.plant(c, 12, tuple(FEET), RZ, 'stand', None, **dict(B.POSES['idle'], head=(-16, -8, 0)))
A.plant(c, 22, tuple(FEET), RZ, 'stand', None, **dict(B.POSES['idle'], head=(-20, 6, 0)))
A.plant(c, F_UP, tuple(FEET), RZ, 'stand', 'open', la=(0, 8), ra=(10, 10), le=10, re=20, **LOOKUP)
A.plant(c, F_LIFT, tuple(FEET), RZ, 'stand', None, la=(0, 8), ra=(120, 15), re=60, **LOOKUP)
# solve the right arm so the hand lands flat on the glass (he stands on the crate)
c.root.location = FEET; c.root.rotation_euler = (0, 0, rad(RZ))
best = A.reach_grid(c, 'R', HAND_T, fwds=range(150, 200, 2), outs=range(-30, 31, 3), bends=(0, 6, 12, 20, 30), la=(0, 8), le=10, lift=0.0, **LOOKUP)
miss, fw, ou, be = best; print('touch miss', round(miss, 3), fw, ou, be)
TOUCH = dict(la=(0, 8), le=10, ra=(fw, ou), re=be, lift=0.0, **LOOKUP)
def keyp(f, expr=None, **d):
    c.root.location = FEET; c.root.rotation_euler = (0, 0, rad(RZ)); c.pose(**d); c.key(f)
    if expr: c.face(f, expr)
keyp(F_TOUCH - 1, None, **dict(TOUCH, ra=(fw - 4, ou), re=be + 6))
keyp(F_TOUCH, 'open', **TOUCH)
keyp(F_TOUCH + 1, None, **dict(TOUCH, re=be + 3))
keyp(41, 'smile', **dict(TOUCH, head=(-34, 6, 0)))
keyp(F_BACK - 1, None, **dict(TOUCH, head=(-20, 34, 0), body=(-6, 6, 0)))
keyp(F_BACK + 1, 'grin', **dict(TOUCH, head=(-8, 82, 6), body=(-6, 12, 0)))       # looks back over his shoulder at the camera
keyp(FRAMES, None, **dict(TOUCH, head=(-6, 86, 8), body=(-6, 13, 0)))
c.face(50, 'happy'); c.face(52, 'grin')
fr = K.frost_ring('Frost', TP + Vector((0, 0, 14.0)), F_TOUCH, r1=1.0, life=12)

# ---------------------------------------------------------------- calm snow, dense near the platform
W.snow(n=20000, size=(0.045, 0.1))
W.snow('SnowNear', n=600, size=(0.018, 0.035), half=3.5, centre=(ME.x, ME.y - 1.0, 14 + ROOF + 1.0), seed=12)
T.anim_setup(FRAMES)
W.snow_fall(1, FRAMES, 0.8, 1.6)

# ---------------------------------------------------------------- camera: 360 spiral up the tower, ending behind + below me
rig = K.Rig((0, -11.5, 2.0), (0, -7.2, 4.5), lens=20, fstop=4.0)
def sp(f, th, r, z, look, lens, roll=0.0, focus=None):
    loc = Vector((r * math.cos(rad(th)), r * math.sin(rad(th)), z)); look = Vector(look)
    rig.key(f, loc, look, roll, lens, focus=focus if focus is not None else (look - loc).length)
HEAD = FEET + Vector((0, 0, 1.4))
sp(1, -90, 11.5, 1.8, (0, -7.2, 4.0), 20)
sp(5, -76, 11.2, 4.6, (0, -6.8, 10.5), 20, -4)
sp(10, -42, 10.2, 9.5, (0, 0, 16), 20, -8)
sp(15, 0, 9.2, 14.5, (0, 0, 20.5), 20, -10)
sp(20, 45, 8.2, 19.0, (0, 0, 24.5), 19, -12)
sp(25, 96, 7.3, 23.4, (0, 0, 27.2), 18, -12)
sp(30, 146, 6.5, 26.8, (0, 0, 30.0), 18, -10)
sp(34, 196, 5.7, 29.6, tuple(HEAD + Vector((0, 0.3, 0.6))), 18, -7)
sp(37, 240, 4.6, 31.1, tuple(HAND_T), 18, -4)
sp(F_TOUCH + 3, 270, 2.2, 32.35, tuple(HAND_T - Vector((0, 0, 0.35))), 18, -2, focus=HEAD)
rig.key(F_BACK, Vector((0.2, -1.95, 32.42)), HAND_T - Vector((0.05, 0, 0.55)), -1, 18, focus=HEAD)
rig.key(FRAMES, Vector((-1.1, -1.35, 32.5)), HAND_T - Vector((0.1, 0, 0.7)), 0, 18, focus=HEAD)
W.face_light(HEAD + Vector((0, 0, 0.1)), Vector((-1.0, -1.6, 32.9)), 45, 1.2)

B.finish()
B.shake(rig.cam, F_TOUCH, F_TOUCH + 3, amp=0.006, freq=6.0, seed=4)
if os.environ.get('CHECK'):
    K.check_cam(rig, 1, FRAMES, [o for o in bpy.data.objects if o.name.startswith(('Tw_post', 'Tw_bal', 'Tw_rail'))], 0.25)
    for f in (1, 20, 34, 37, 40, 54): print('cam', f, tuple(round(v, 2) for v in K.cam_world(rig, f)))
    print('TP', TP, 'glass dist from me head', TP.z - HEAD.z)
    for f in (37, 40, 46, 54): s.frame_set(f); print('hand', f, c.hand_world('R'), 'frost', fr.matrix_world.translation)
    if os.environ.get('DRY'): sys.exit()
K.lean(s)
A.render_block(s, mode, KEYF, __file__)
