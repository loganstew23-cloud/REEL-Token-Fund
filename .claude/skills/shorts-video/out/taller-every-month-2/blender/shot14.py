"""SHOT 14 (44.08-46.02 s): I asked him where that boy is now.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
NIGHT, FRONT LAWN. Close on my face: I (14 m) lie on my belly, chin on my folded hands, head toward +X ('worried'), asking
(mouth moves on the words), head tilted toward the scientist who stands small in the foreground. He still holds the old photo
up to my eye, then LOWERS it (fr 8-14) and turns his head away, not answering (fr 13-20). Camera: low, east of my face
behind the scientist's shoulder, slow push on my face (40 -> 46 mm)."""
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
FRAMES = 23; KEYF = dict(a=5, b=13, c=22)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
K.front_lawn_night(x0=-40, x1=40)
W2.van('van', (11.0, 15.5, 0.0), 160)

me = W2.giant(14.0)
sc = W2.scientist()
ph = W2.old_photo('photo'); W.hold(sc, ph, 'L', (0.0, -0.12, -1.05), (0, 0, rad(180)))
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- me: prone, asking; head leans toward him
RZ = 90
for f, hd, ex in ((1, (-60, -8, 6), 'worried'), (8, (-62, -10, 8), None), (14, (-60, -12, 9), None), (FRAMES, (-58, -12, 10), None)):
    K.prone(me, f, K.HEAD, RZ, head=hd, expr=ex)
K.talk(me, 4, 17, a='shock', b='worried', step=2); me.face(18, 'worried')
# a slow, worried blink at the end
me.face(19, 'tired'); me.face(20, 'worried')

# ---------------------------------------------------------------- the scientist: lowers the photo, looks away
SL = (K.SCI.x, K.SCI.y, 0.0); r0 = K.face_to(SL, K.HEAD)
UP = dict(la=(120, -10, 0), le=30, ra=(0, 6), head=(-30, 0, 0))
def sk(f, rz, expr=None, **pose):
    sc.root.location = SL; sc.root.rotation_euler = (0, 0, rad(rz)); sc.pose(**dict(dict(ra=(0, 6), re=8), **pose)); K.ground(sc, 0.0); sc.key(f)
    if expr: sc.face(f, expr)
sk(1, r0, 'flat', **UP)
sk(7, r0, None, **dict(UP, la=(118, -10, 0), head=(-29, 0, 0)))
sk(11, r0, None, la=(60, -8, 0), le=50, head=(-10, 0, 0))
sk(14, r0, 'frown', la=(18, 0, 0), le=30, head=(8, 0, 0))
sk(17, r0 + 10, None, la=(10, 2, 0), le=20, head=(14, 40, 0))
sk(FRAMES, r0 + 14, None, la=(8, 2, 0), le=18, head=(16, 52, -4))

# ---------------------------------------------------------------- camera: behind his shoulder, slow push on my face
bpy.context.view_layer.update()
FACE = Vector((K.HEAD.x + 1.6, K.HEAD.y, 0)); FACE.z = me.neck.matrix_world.translation.z + 1.6
K.fill('facefill', (14.0, 6.0, 6.0), FACE, 700, 8.0)
K.fill('rim', (-2.0, 20.0, 9.0), FACE + Vector((-2, 0, 1)), 500, 4.0, (1.0, 0.8, 0.55))
cam = B.cam((0, 0, 0), (0, 0, -1), lens=40)
for f, p, lens in ((1, (17.5, 8.4, 1.3), 46), (FRAMES, (16.0, 8.8, 1.4), 52)):
    T.cam_key(cam, f, Vector(p), FACE + Vector((0, 0, -1.5)), lens=lens, focus=FACE, fstop=4.0)

B.finish()
W2.lean()
K.render_block(s, mode, KEYF, __file__)
