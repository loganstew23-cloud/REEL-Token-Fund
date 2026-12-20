"""SHOT 02 (6.22-9.41 s, F38): So nobody covers their mouth. We aim.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
SQUARE, north row behind. Three townspeople in a row line their faces up at a target like snipers ('determined'):
A (townie 2) leans over a coffee cup on a bin lid, B (townie 5) crouches at a garden gnome on the cobbles, C (townie 9) holds a
gold coin out at arm's length. On "nobody covers" (f8-13) the old lady at the end (townie 4) lifts her elbow to cover; the three
turn and glare ('angry'); she lowers it, worried (f19-23). 'ah' f26-31, on "aim" (f32) all three ACHOO: cup, gnome and coin grow
10x (pops f32 / f33 / f34); they cheer. Camera: drone sweep along the row at chest height, then pulls back to the whole row, 24 mm."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 38; KEYF = dict(a=5, b=16, c=37)
rad = math.radians
F_COVER, F_GLARE, F_DOWN, F_AIM = 8, 13, 20, 32
G = 0.05

s = B.reset(spp=spp, pct=pct)
W.sky()
W.ground(fields=False); W.square(statue_on=False)

RZ = 60.0; DIR = Vector((math.sin(rad(RZ)), -math.cos(rad(RZ)), 0))       # the row faces +X, turned a bit toward the camera
YR = 11.5
def ahead(p, d): return Vector((p[0], p[1], G)) + DIR * d

# ---------------------------------------------------------------- targets
PA, PB, PC, PL = (-2.7, YR, G), (-0.8, YR, G), (1.1, YR, G), (3.0, YR + 0.25, G)
binp = ahead(PA, 0.95); W.bin_('aim_bin', tuple(binp))
cup = W.coffee('aim_cup', 0.14); cup.location = (binp.x, binp.y, G + 0.91); cup.rotation_euler = (0, 0, rad(RZ))
gn = W.gnome('aim_gnome', 0.3); gp = ahead(PB, 1.25); gn.location = tuple(gp); gn.rotation_euler = (0, 0, rad(RZ + 180))
cn = K.coin('aim_coin', 0.04)

# ---------------------------------------------------------------- cast
a = W.townie(2, 'aimA'); b = W.townie(5, 'aimB'); cc = W.townie(9, 'aimC'); old = W.townie(4, 'oldlady')
AIM_A = K.pd('stand', body=(16, 0, 0), head=(16, 0, 0), la=(-8, 10), ra=(-8, 10), le=20, re=20)
A.plant(b, 1, PB, RZ, 'duck', 'determined', head=(-22, 0, 0), la=(30, 10), ra=(30, 10), le=60, re=60)
AIM_B = K.pd('duck', head=(-22, 0, 0), la=(30, 10), ra=(30, 10), le=60, re=60, lift=b.pelvis.location.z - 2.0 * b.U)
AIM_C = K.pd('stand', la=(96, 0, 0), le=4, ra=(-4, 8), re=10, head=(-4, 0, 0))
for c, p, d in ((a, PA, AIM_A), (b, PB, AIM_B), (cc, PC, AIM_C)):
    K.kp(c, 1, d, 'determined', p, RZ); K.kp(c, F_COVER + 1, K.add(d, (2, 0, 0)), None, p, RZ)
K.hold_world(cc, cn, 'L', 1, (0, 0, 0.0), (0, 0, RZ - 35))
# the old lady covers -> glares -> lowers it
LR = 20
K.kp(old, 1, K.pd('idle'), 'smile', PL, LR)
K.kp(old, F_COVER - 2, K.pd('idle', head=(-8, 0, 0)), 'ah', PL, LR)
K.kp(old, F_COVER + 3, K.pd('stand', ra=(100, -38, 0), re=128, head=(10, -10, 0), body=(6, 0, 0)), 'ah', PL, LR)    # elbow up to cover
K.kp(old, F_GLARE + 1, K.pd('stand', ra=(96, -38, 0), re=128, head=(4, -30, 0), body=(2, 0, 0)), 'worried', PL, LR)  # notices the glares
K.kp(old, F_DOWN + 3, K.pd('stand', ra=(4, 4), re=10, la=(10, 6), le=40, head=(14, -20, 6), body=(4, 0, 0)), 'worried', PL, LR)
K.kp(old, FRAMES, K.pd('stand', ra=(4, 4), re=10, la=(10, 6), le=40, head=(12, 10, 4), body=(2, 0, 0)), 'frown', PL, LR)
# the three turn their heads to glare at her, then back to their targets
for c, p, d, turn in ((a, PA, AIM_A, 38), (b, PB, AIM_B, 30), (cc, PC, AIM_C, 26)):
    K.kp(c, F_GLARE, K.add(d, (-10 - d['head'][0] * 0.5, turn, 0), (-4, 6, 0)), 'angry', p, RZ)
    K.kp(c, F_DOWN, K.add(d, (-10 - d['head'][0] * 0.5, turn + 4, 0), (-4, 6, 0)), None, p, RZ)
    K.kp(c, F_DOWN + 4, d, 'determined', p, RZ)

# ---------------------------------------------------------------- "We aim." all three sneeze together; pops staggered by 1 frame
tg = [(a, PA, AIM_A, cup, Vector((binp.x, binp.y, G + 0.91 + 0.1)), 0), (b, PB, AIM_B, gn, gp + Vector((0, 0, 0.17)), 1),
      (cc, PC, AIM_C, cn, None, 2)]
CHEER = {0: K.pd('cheer', body=(-12, 0, 0)), 1: K.pd('stand', la=(20, 150), ra=(20, 150), le=20, re=20, body=(-14, 0, 0), head=(-14, 0, 0)),
         2: K.pd('stand', la=(96, 0, 0), le=4, ra=(20, 150), re=15, body=(-10, 0, 0), head=(-12, 0, 0))}
for c, p, d, obj, tgt, k in tg:
    if tgt is None:
        s.frame_set(F_AIM); bpy.context.view_layer.update(); tgt = cn.matrix_world.translation + Vector((0, 0, 0.04))
    after = K.add(d, (-14, 0, 0), (-14, 0, 0)) if k != 1 else K.add(d, (-20, 0, 0), (-18, 0, 0))
    K.kp(c, F_AIM - 7, d, None, p, RZ)
    K.sneeze(c, F_AIM, d, tgt, build=6, after=after, after_expr='shock', puff_kw=dict(size=0.07, n=14), seed=k + 3, loc=p, rot=RZ,
             keep_start=True)
    if k != 1: K.kp(c, FRAMES, CHEER[k], 'grin', p, RZ)
    else: A.plant(c, FRAMES, p, RZ, 'stand', 'grin', la=(20, 150), ra=(20, 150), le=20, re=20, body=(-10, 0, 0), head=(-12, 0, 0))
    B.grow(obj, F_AIM + k, 10.0)

T.anim_setup(FRAMES)
cam = B.cam((-5.6, 7.4, 1.4), (-3.6, 11.3, 1.1), lens=24)
T.cam_key(cam, 1,  Vector((-5.4, 7.5, 1.35)), Vector((-3.0, 11.3, 1.05)), lens=24, focus=4.4, fstop=4)
T.cam_key(cam, 9,  Vector((-2.4, 7.0, 1.45)), Vector((0.6, 11.4, 1.15)), lens=24, focus=4.8, fstop=4)
T.cam_key(cam, 16, Vector((0.4, 6.9, 1.5)), Vector((2.4, 11.5, 1.2)), lens=24, focus=5.0, fstop=4.5)
T.cam_key(cam, 22, Vector((0.6, 5.6, 1.8)), Vector((1.2, 11.4, 1.2)), lens=24, focus=6.0, fstop=5)
T.cam_key(cam, 29, Vector((0.25, 5.2, 1.8)), Vector((0.2, 11.3, 1.3)), lens=20, focus=6.2, fstop=5.6)
T.cam_key(cam, FRAMES, Vector((0.15, 4.6, 2.0)), Vector((0.2, 11.3, 1.6)), lens=20, focus=6.8, fstop=5.6)

B.finish()
B.shake(cam, F_AIM, F_AIM + 4, amp=0.02, freq=7, seed=4)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
