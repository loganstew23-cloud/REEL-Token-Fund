"""SHOT 02 (3.82-9.67 s): Most days it's easy, just the lazy river, the baby slide, and the tube that smells like feet.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
One continuous drone fly-over of the kiddie area (three copies of me, one in view at a time):
fr 1-30 LAZY RIVER: me lies back in a pink tube, arms behind head, bored, slowly spinning; yawns on "easy".
fr 34-47 BABY SLIDE: me (way too big) squats on the tiny slide, knees at his chin, scoots, slides, plops into the baby pool
         (small splash) while a toddler watches, unimpressed.
fr 51-70 TUBE SLIDE: me shoots out of the green tube mouth pinching his nose, face scrunched; splash; sits up still pinching,
         green stink lines wobbling up out of the mouth ("smells like feet")."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 70; KEYF = dict(a=14, b=37, c=64)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.park(detail=0.5, kiddie=True, twisty=False)
BS = K.fix_baby_slide()
TP = K.tube_splash_pool(H)
T.anim_setup(FRAMES)
up = Vector((0, 0, 1))

# ================================================================ 1) LAZY RIVER (fr 1-30)
LC = H['lazy']['centre']; LR = H['lazy']['r']
A0, A1 = rad(-68), rad(-57)
K.clear_lazy_tubes(H, A0, A1)
h1 = W.hero('hero1')
ring = W.tube_ring('mytube', (0, 0, 0), '#ff6fa5', 0.62, 0.24)
LAZY_POSE = dict(la=(165, 40), ra=(165, 40), le=150, re=150, ll=(75, 10), rl=(82, 6), lk=35, rk=45, body=(-52, 0, 0), head=(22, 0, 0))
def lazy_at(f):
    u = (f - 1) / 29.0; a = A0 + (A1 - A0) * u
    return Vector((LC.x + math.cos(a) * LR, LC.y + math.sin(a) * LR, 0)), 15 + 45 * u
for f in range(1, 33, 3):
    p, rz = lazy_at(f)
    ring.location = p + Vector((0, 0, W.WATER_Z + 0.06)); ring.keyframe_insert('location', frame=f)
    bob = 0.03 * math.sin(f * 0.8)
    h1.root.location = p + Vector((0, 0.0, -0.95 + bob)) + Euler((0, 0, rad(rz))).to_matrix() @ Vector((0, 0.18, 0))
    h1.root.rotation_euler = (0, 0, rad(rz))
    d = dict(LAZY_POSE)
    if 12 <= f <= 19: d.update(head=(-2, 0, 0), la=(170, 30), ra=(170, 30))        # big yawn on "easy"
    h1.pose(**d); h1.key(f)
h1.face(1, 'flat'); h1.face(12, 'open'); h1.face(20, 'sleep'); h1.face(26, 'flat')

# ================================================================ 2) BABY SLIDE (fr 34-47)
h2 = W.hero('hero2')
R32 = Euler((rad(32), 0, 0)).to_matrix()
slope = (BS['top'] - BS['low']).normalized()                 # up the chute
nrm = Vector((0, -slope.z, slope.y)) if slope.y > 0 else Vector((0, slope.z, -slope.y))
nrm = (up - slope * up.dot(slope)).normalized()
SQUAT = dict(la=(55, -12), ra=(55, -12), le=70, re=70, ll=(125, 12), rl=(125, 12), lk=155, rk=155, body=(12, 0, 0), head=(-8, 0, 0))
def on_chute(f, u, pose, rx=32, rz=0):
    seat = BS['top'].lerp(BS['low'], u) + nrm * 0.07
    R = Euler((rad(rx), 0, rad(rz))).to_matrix()
    h2.root.location = seat + R @ Vector((0, 0, 0.49 * h2.U - 2.0 * h2.U)); h2.root.rotation_euler = (rad(rx), 0, rad(rz))
    h2.pose(**pose); h2.key(f)
on_chute(1, 0.0, SQUAT); on_chute(34, 0.0, SQUAT)
on_chute(36, 0.02, dict(SQUAT, body=(4, 0, 0), head=(-14, 0, 0)))                   # scoot (anticipation)
on_chute(37, 0.06, dict(SQUAT, body=(16, 0, 0)))
on_chute(38, 0.08, dict(SQUAT, body=(6, 0, 0)))
on_chute(41, 0.75, dict(SQUAT, la=(80, 30), ra=(80, 30), le=30, re=30, body=(-4, 0, 0), head=(-12, 0, 0)))
on_chute(42, 1.0, dict(SQUAT, la=(100, 40), ra=(100, 40), le=20, re=20, ll=(100, 12), rl=(100, 12), lk=120, rk=120))
BP = Vector((-22.0, -22.35, 0))
h2.at(43, BP + Vector((0, 0, -0.95)), 0, 'sit', None, la=(120, 40), ra=(120, 40), le=20, re=20, ll=(85, 10), rl=(85, 10), lk=40, rk=40)   # plop
h2.at(45, BP + Vector((0, 0, -1.08)), 0, 'sit', None, la=(30, 20), ra=(30, 20), le=30, re=30, ll=(85, 10), rl=(85, 10), lk=40, rk=40, head=(6, 0, 6))
h2.at(FRAMES, BP + Vector((0, 0, -1.06)), 0, 'sit', None, la=(30, 20), ra=(30, 20), le=30, re=30, ll=(85, 10), rl=(85, 10), lk=40, rk=40, head=(6, 0, 6))
h2.face(1, 'smile'); h2.face(34, 'determined'); h2.face(39, 'open'); h2.face(44, 'flat')
W.splash('bsplash', (BP.x, BP.y, W.WATER_Z), 43, size=0.7, n=10, seed=7, life=7)
tod = W.kid(3, 'toddler'); tod.root.scale = (0.78,) * 3     # toddler-size (same look, smaller)
for f, hd in ((1, (0, 0, 0)), (34, (0, -10, 0)), (40, (-6, -30, 0)), (44, (12, -45, 8)), (FRAMES, (12, -45, 8))):
    tod.at(f, (-23.9, -20.15, 0), 70, 'stand', None, la=(0, 10), ra=(0, 10), le=10, re=10, head=hd)
tod.face(1, 'flat'); tod.face(44, 'smirk')

# ================================================================ 3) TUBE SLIDE (fr 51-70)
h3 = W.hero('hero3')
MO = H['tube']['mouth']; MD = H['tube']['mouth_dir']; PERP = Vector((MD.y, -MD.x, 0))
PINCH = dict(la=(165, 25), le=15, ra=(90, 0, -55), re=110, ll=(0, 8), rl=(0, 8), head=(-25, 0, 0))
e = K.lie_key(h3, 1, MO - MD * 2.2 + Vector((0, 0, 0.0)), MD, up, PINCH)                  # waiting inside the tube
e = K.lie_key(h3, 51, MO - MD * 2.2, MD, up, PINCH, e)
e = K.lie_key(h3, 53, MO + MD * 0.4 + Vector((0, 0, -0.1)), MD, up, PINCH, e)              # shoots out
e = K.lie_key(h3, 55, TP + MD * 0.2 + Vector((0, 0, -0.35)), MD, up, dict(PINCH, la=(175, 40)), e)   # splash
SP = TP + PERP * 0.0
face_cam = math.degrees(math.atan2(MD.x + PERP.x * 0.6, -(MD.y + PERP.y * 0.6)))
h3.at(57, SP + Vector((0, 0, -1.7)), face_cam, 'stand', None, ra=(90, 0, -55), re=110)
h3.at(60, SP + Vector((0, 0, -0.75)), face_cam, 'stand', None, la=(40, 30), le=40, ra=(90, 0, -55), re=110, head=(6, 0, -8))   # sits up, still pinching
for f, tl in ((63, 8), (66, -6), (FRAMES, 6)):
    h3.at(f, SP + Vector((0, 0, -0.8)), face_cam, 'stand', None, la=(60, 40), le=60, ra=(90, 0, -55), re=110, head=(8, 12 * (tl > 0) - 6, tl))
h3.face(1, 'frown'); h3.face(53, 'tired'); h3.face(58, 'frown')
W.splash('tsplash', (TP.x, TP.y, W.WATER_Z), 55, size=1.0, n=12, seed=9, life=8)
K.stink_wobble(H['tube']['stink'], 1, FRAMES)
stink2 = []                                                   # extra stink off me once I'm out
for k in range(2):
    base = SP + Vector(((k - 0.5) * 0.5, 0.2 * k, 0.9))
    q = [tuple(base + Vector((0.1 * math.sin(j * 1.7), 0, 0.16 * j))) for j in range(6)]
    o = T.tube(f'mystink{k}', q, 0.03, B.mat('Stink', '#b9f27a', rough=0.6, emit=0.4)); stink2.append(o)
    K.curve_origin_bottom(o); K.key_vis([o], 1, 0); K.key_vis([o], 59, 0); K.key_vis([o], 62, 1)
K.stink_wobble(stink2, 62, FRAMES)

# ================================================================ CAMERA: drone fly-over with whips between the three
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
for f in (1, 12, 22, 30):
    p, rz = lazy_at(f); fwd = Euler((0, 0, rad(rz))).to_matrix() @ Vector((0, -1, 0))
    cp = p + fwd * 3.4 + Vector((0.8, -0.6, 2.3)) + Vector((0, 0, 0.25 * (f / 30)))
    T.cam_key(cam, f, cp, p + Vector((0, 0, 0.2)), lens=30, focus=(cp - p).length, fstop=4)
T.cam_key(cam, 34, Vector((-19.4, -24.6, 2.3)), Vector((-22.0, -20.6, 0.8)), lens=30, focus=4.6, fstop=4)
T.cam_key(cam, 42, Vector((-19.8, -25.0, 2.0)), Vector((-22.0, -21.2, 0.5)), lens=30, focus=4.4, fstop=4)
T.cam_key(cam, 47, Vector((-20.0, -25.4, 2.1)), Vector((-22.3, -21.6, 0.4)), lens=30, focus=4.4, fstop=4)
CT = MO + MD * 1.6 + Vector((0, 0, 0.3))
C51 = MO + MD * 6.0 + PERP * 2.6 + Vector((0, 0, 1.8))
T.cam_key(cam, 51, C51, CT, lens=28, focus=(C51 - CT).length, fstop=4)
T.cam_key(cam, 58, MO + MD * 5.6 + PERP * 2.2 + Vector((0, 0, 1.5)), TP + Vector((0, 0, 0.5)), lens=30, focus=3.4, fstop=4)
T.cam_key(cam, FRAMES, MO + MD * 5.0 + PERP * 1.8 + Vector((0, 0, 1.4)), TP + Vector((0, 0, 0.6)), lens=32, focus=2.8, fstop=4)

B.finish()
B.shake(cam, 54, 57, amp=0.008, freq=6)
K.render_block(s, mode, KEYF, __file__)
