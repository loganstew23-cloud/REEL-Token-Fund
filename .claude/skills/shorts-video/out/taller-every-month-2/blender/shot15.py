"""SHOT 15 (46.02-48.95 s): He didn't answer. He just pointed at the mountains.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, FRONT LAWN, same layout as 14 (me prone, head at K.HEAD facing +X; the scientist east of my face; the van on the drive).
"didn't answer" (fr 1-9): he stands silent, eyes down, won't look at me; I stare at him ('worried'). Then he slowly turns north
and raises his free (right) arm, pointing over the house at the mountains (lands on "pointed", fr 21). My head lifts and turns to follow
(fr 15-25, 'shock'). Camera: from behind us (south), low; then rises and tilts up over the roofs to the mountain range under the
moon, ending wide on the range with us small at the bottom (fr 22-35). The breather (eyes closed) sits among the peaks."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # Part 1's folder (added by world2) has its own kit_q4
import kit_q4 as K
W, T, B, H = W2.W, W2.T, W2.B, W2.H

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=6, b=22, c=35)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.front_lawn_night(x0=-60, x1=50)
W2.mountains(); K.eyes_shut(); K.far_ground()
W2.van('van', (11.0, 15.5, 0.0), 160)

me = W2.giant(14.0)
sc = W2.scientist()
ph = W2.old_photo('photo'); W.hold(sc, ph, 'L', (0.0, -0.12, -1.05), (0, 0, rad(180)))
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- me: staring at him, then my head lifts and turns north to follow
RZ = 90
K.prone(me, 1, K.HEAD, RZ, head=(-58, 0, -12), expr='worried')
K.prone(me, 9, K.HEAD, RZ, head=(-60, 0, -14))
K.prone(me, 15, K.HEAD, RZ, head=(-62, 0, -10))
K.prone(me, 18, K.HEAD, RZ, pitch=73, head=(-66, 0, 18), expr='shock')
K.prone(me, 23, K.HEAD, RZ, pitch=70, head=(-72, 0, 46))
K.prone(me, 26, K.HEAD, RZ, pitch=70, head=(-70, 0, 42))
K.prone(me, FRAMES, K.HEAD, RZ, pitch=70, head=(-72, 0, 44))
me.face(30, 'worried')

# ---------------------------------------------------------------- the scientist: silent, then turns and points north
SL = (K.SCI.x, K.SCI.y, 0.0); r0 = K.face_to(SL, K.HEAD); rN = 180.0        # 180 = facing +Y (north)
rN = r0 + ((rN - r0 + 180) % 360 - 180)
def sk(f, rz, expr=None, **pose):
    sc.root.location = SL; sc.root.rotation_euler = (0, 0, rad(rz)); sc.pose(**dict(dict(la=(8, 4), le=20, ra=(4, 6), re=10), **pose))
    K.ground(sc, 0.0); sc.key(f)
    if expr: sc.face(f, expr)
sk(1, r0 + 14, 'frown', head=(16, 40, -4))
sk(8, r0 + 16, None, head=(20, 44, -6))
sk(11, r0 + 20, 'flat', head=(10, 30, 0))
sk(15, r0 + (rN - r0) * 0.6, None, ra=(40, 6), re=30, head=(-4, 10, 0))
sk(19, rN, None, ra=(100, 4), re=10, head=(-10, 0, 0))
sk(21, rN, None, ra=(126, 2), re=0, head=(-18, 0, 0), body=(-4, 0, 0))        # "pointed": arm straight, up toward the peaks
sk(23, rN, None, ra=(122, 2), re=0, head=(-17, 0, 0), body=(-4, 0, 0))
sk(FRAMES, rN, None, ra=(124, 2), re=0, head=(-18, 0, 0), body=(-4, 0, 0))

# ---------------------------------------------------------------- camera: behind us, then rises and tilts up to the range
bpy.context.view_layer.update()
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
MID = Vector((4.2, 11.4, 3.0)); RANGE = Vector((-30.0, 470.0, 52.0))
for f, p, look, lens, foc in ((1, (12.8, -0.6, 2.0), MID, 28, 12.5), (12, (12.4, -1.4, 2.3), MID + Vector((0, 0, 0.3)), 28, 12.5),
                              (19, (12.0, -2.4, 2.8), MID + Vector((-0.5, 4, 1.5)), 27, 14.0),
                              (23, (11.7, -3.2, 3.6), MID + Vector((-1, 8, 2.8)), 27, 15.0),
                              (30, (9.4, -9.5, 11.5), RANGE + Vector((10, -170, -30)), 25, 200.0),
                              (FRAMES, (7.5, -16.0, 17.0), RANGE, 24, 480.0)):
    T.cam_key(cam, f, Vector(p), look, lens=lens, focus=foc, fstop=8.0)

B.finish()
W2.lean()
K.render_block(s, mode, KEYF, __file__)
