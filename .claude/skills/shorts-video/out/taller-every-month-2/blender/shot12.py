"""SHOT 12 (36.74-40.56 s, F46): He said I'm not the first. It happened in this town once before.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, FRONT LAWN, same layout as q4's shots 14-15 (kit_q4: K4.HEAD, K4.SCI, K4.prone): I (14 m) lie on my belly in a sphinx pose,
chin on my forearms, head at (1.5, 11.8) facing EAST, body running west over the lawn; the van parked on the drive (11, 15.5) rot 160.
The SCIENTIST stands east of my face (K4.SCI) and holds W2.old_photo up to my eye in his LEFT hand (a giant boy beside a small house).
"He said" (fr 3-5): he lifts the photo, talking. "first" (fr 13): my eyes go WIDE, a little jolt. "It happened in this town"
(fr 22-31): he keeps the photo up, talking. "once before" (fr 34-37): he nods slowly, twice. Ends in the pose shot 14 starts from.
Camera: starts wider (my huge face, him tiny, the van), pushes in over his left shoulder: the photo in focus, my huge eye behind
it; focus racks to my eyes on "first", back to the photo for "once before"."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W, T, B = W2.W, W2.T, W2.B
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q3 as K
import kit_q4 as K4          # the shared prone pose + layout of the night lawn (shots 12, 14, 15 must match)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 46; KEYF = dict(a=3, b=15, c=36)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = K.front_lawn_night(-40, 40)               # == kit_q4.front_lawn_night(-40, 40) as in shot 14
van = W2.van('van', (11.0, 15.5, 0.0), 160); K.van_hubs('van')
me = W2.giant(14.0)
sci = W2.scientist()
photo = W2.old_photo('photo'); K.photo_back('photo')
W.hold(sci, photo, 'L', (0.0, -0.10, -1.55), (0, 0, rad(180)))      # shots 14-15 use -1.05 (photo in the fist); held up at the fingertips here so the over-shoulder camera sees it
T.anim_setup(FRAMES)
U = me.U

# ---------------------------------------------------------------- me: sphinx on the lawn, looking at him
RZ = 90
K4.prone(me, 1, K4.HEAD, RZ, head=(-60, -6, 4), expr='worried')
K4.prone(me, 6, K4.HEAD, RZ, head=(-61, -7, 5))
K4.prone(me, 11, K4.HEAD, RZ, head=(-60, -8, 5))
K4.prone(me, 13, K4.HEAD, RZ, pitch=75, head=(-55, -6, 2), expr='open')        # "first": eyes WIDE, head jerks back
K4.prone(me, 16, K4.HEAD, RZ, head=(-58, -7, 3))
me.face(20, 'sleep'); me.face(21, 'open')                                       # one stunned blink
K4.prone(me, 26, K4.HEAD, RZ, head=(-59, -8, 5))
me.face(30, 'worried')
K4.prone(me, 36, K4.HEAD, RZ, head=(-60, -8, 6))
K4.prone(me, FRAMES, K4.HEAD, RZ, head=(-60, -8, 6))                          # = shot 14's first pose
bpy.context.scene.frame_set(13); bpy.context.view_layer.update()
EYE = me.neck.matrix_world @ Vector((-0.26 * U, -me.hr, 0.84 * U))           # my right eye (the south one, camera side)
FACEC = me.neck.matrix_world @ Vector((0.0, -me.hr, 0.65 * U))
print('eye', EYE, 'face', FACEC)

# ---------------------------------------------------------------- the scientist: photo up in his left hand, talks, nods
SL = (K4.SCI.x, K4.SCI.y, 0.0); r0 = K4.face_to(SL, K4.HEAD)
UP = dict(la=(120, -10, 0), le=30, ra=(0, 6), re=8, head=(-30, 0, 0))          # shot 14 starts from this
def sk(f, expr=None, **pose):
    sci.root.location = SL; sci.root.rotation_euler = (0, 0, rad(r0)); sci.pose(**dict(dict(ra=(0, 6), re=8), **pose))
    K4.ground(sci, 0.0); sci.key(f)
    if expr: sci.face(f, expr)
sk(1, 'flat', la=(40, -6, 0), le=70, head=(-24, 0, 0))
sk(4, None, **dict(UP, la=(126, -10, 0)))
sk(6, None, **UP)
sk(14, None, **dict(UP, head=(-28, 2, 0)))
sk(30, None, **UP)
sk(33, None, **UP)
sk(36, None, **dict(UP, head=(-10, 0, 0), body=(6, 0, 0), la=(114, -10, 0)))   # "once before": slow nod
sk(39, None, **UP)
sk(42, None, **dict(UP, head=(-12, 0, 0), body=(5, 0, 0), la=(116, -10, 0)))
sk(FRAMES, None, **UP)
for f in range(3, 31, 2):                                                       # he talks
    sci.face(f, 'open' if (f // 2) % 2 else 'flat')
sci.face(31, 'flat')

# ---------------------------------------------------------------- light: same fills as shot 14 (face reads at night)
K4.fill('facefill', (14.0, 6.0, 6.0), FACEC, 700, 8.0)
K4.fill('rim', (-2.0, 20.0, 9.0), FACEC + Vector((-2, 0, 1)), 500, 4.0, (1.0, 0.8, 0.55))

# ---------------------------------------------------------------- camera: wide -> over his left shoulder; focus racks
bpy.context.scene.frame_set(14); bpy.context.view_layer.update()
PH = photo.matrix_world.translation.copy()
print('photo', PH)
d = (Vector((EYE.x, EYE.y, 0)) - Vector((SL[0], SL[1], 0))).normalized()       # his facing (to my eye), flat
side = Vector((-d.y, d.x, 0))                                                   # his left (photo side)
SH = Vector(SL) + side * 0.5 - d * 1.5 + Vector((0, 0, 1.35))                  # behind his left shoulder, a touch low
C0 = Vector(SL) + side * 2.6 - d * 5.0 + Vector((0, 0, 1.3))                    # wide: him tiny, my face huge, the van behind
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
def lk(t, x=0.0): return PH.lerp(EYE, t) + side * x
for f, p, look, lens, foc, fs in ((1, C0, FACEC.lerp(PH, 0.35) + Vector((0, 0, -0.4)), 20, (FACEC - C0).length, 5.6),
                                  (4, C0.lerp(SH, 0.15), FACEC.lerp(PH, 0.45), 20, (FACEC - C0).length - 0.5, 5.6),
                                  (11, SH + side * 0.08 - d * 0.3, lk(0.4, 0.1), 20, (PH - SH).length + 0.3, 4.0),
                                  (13, SH + side * 0.05 - d * 0.18, lk(0.42, 0.1), 21, (EYE - SH).length, 3.2),
                                  (20, SH + side * 0.03 - d * 0.08, lk(0.42, 0.1), 21, (EYE - SH).length, 3.2),
                                  (25, SH, lk(0.38, 0.1), 22, (PH - SH).length + 0.2, 3.2),
                                  (FRAMES, SH + d * 0.12, lk(0.38, 0.1), 23, (PH - SH).length + 0.1, 3.2)):
    T.cam_key(cam, f, Vector(p), Vector(look), lens=lens, focus=foc, fstop=fs)

B.finish()
B.shake(cam, 12, 16, amp=0.005, freq=10, seed=7)     # the jolt on "first"
K.render_block(s, mode, KEYF, __file__)
