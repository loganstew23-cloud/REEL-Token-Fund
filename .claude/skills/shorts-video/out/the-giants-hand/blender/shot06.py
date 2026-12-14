"""SHOT 06 (21.13-22.50 s, 1.37 s): Toby keeps counting.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
Hand z -18, tilt 9 (CONTRACT). Quick close-up at the end of his red line: Toby, unsmiling and determined, holds up his hands
and keeps counting the gold towers on his fingers: 4 fingers up at f1, the thumb pops (5) at f4, the right hand comes up
with one finger (6) at f7, then 7 at f10 and 8 at f13; his eyes dart left to right with each count, a small nod on each.
Camera low in front of him, pushing in and drifting a little; shallow DOF: the gold fingertip towers far up the hand
glow out of focus behind his head."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 16; KEYF = dict(a=2, b=8, c=15)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); W.giant()
H = W.hand(crowd_n=420); R = H['root']
W.smoke_clouds(centre=(0, -400, 0))
K.dry_line(-2.6)
R.location.z = -18; R.rotation_euler.x = rad(9)
R.keyframe_insert('location', frame=1); R.keyframe_insert('rotation_euler', frame=1)
bpy.context.view_layer.update(); MW = R.matrix_world.copy()
def HW(p): return MW @ Vector(p)

TX, TY = -58.3, -50.55                                       # where shot 04 left him (end of the red line)
K.clear_line(H, keep_out=((TX, TY, 6.0),))
line = K.red_line(H)
K.wrist_dressing(H, spatter=(-50, -28), crates=((-64.2, -46.8, 12, 0.8), (-63.4, -45.9, 40, 0.6), (-50.6, -46.6, -8, 0.7)),
                 barrels=((-53.8, -55.4, 0), (-62.8, -56.2, 0)), rocks=((-56, -57.5, 6), (-48, -48, 4), (-65, -50, 5)))
bk = K.paint_bucket('bucketDown', parent=R); bk.location = (-58.65, -50.24, 0.87); bk.rotation_euler = (0, 0, rad(25))

# camera + the sight line to the towers: wrist/palm buildings standing in that narrow wedge are left out of the render,
# so the out-of-focus gold fingertip towers show beside his head (from the low wrist the palm town hides them otherwise).
CAM0 = Vector((TX - 0.05, TY - 2.9, 1.25)); LOOK = Vector((TX - 0.02, TY, 1.5))
hid = K.sight_line(H, (CAM0.x, CAM0.y), (-20.0, 285.0), half_deg=11.0, near=3.0)
print('hidden from camera', hid)

# ---------------------------------------------------------------- Toby counts
toby = W.toby(); toby.root.parent = R
fsL = K.fingers(toby, 'L'); fsR = K.fingers(toby, 'R')
TW = 60.0
_v = [float(v) for v in os.environ.get('HV', '26,30,60,126').split(',')]
UPL = dict(la=(_v[0], _v[1], _v[2]), le=_v[3]); UPR = dict(ra=(_v[0], _v[1], _v[2]), re=_v[3]); DOWNR = dict(ra=(8, 10, 0), re=20)
K.count(fsL, 1, 4, pop=False); K.count(fsR, 1, 0, pop=False)
toby.at(1, (TX, TY, 0.4), -8, 'stand', 'determined', **UPL, **DOWNR, head=(8, 6, 0), body=(2, 0, 0))
counts = ((4, 5, 0), (7, 5, 1), (10, 5, 2), (13, 5, 3))       # (frame, left fingers, right fingers)
darts = (-12, -4, 4, 12)
for k, (f, nl, nr) in enumerate(counts):
    rr = UPR if nr else dict(ra=(14, 14, 20), re=60) if f == 4 else DOWNR
    toby.at(f - 1, None, -8, 'stand', None, **UPL, **rr, head=(4, 4 - 3 * k, 0), body=(1, 0, 0))
    toby.at(f, None, -8, 'stand', None, **dict(UPL, la=(_v[0] + 3, _v[1], _v[2])), **(dict(UPR, ra=(_v[0] + 3, _v[1], _v[2])) if nr else rr),
            head=(11, 3 - 3 * k, 2), body=(3, 0, 0), lift=-0.015)
    K.count(fsL, f, nl, pop=(nr == 0)); K.count(fsR, f, nr, pop=nr > 0)
    K.eyes_dart(toby, f, darts[k])
K.eyes_dart(toby, 1, -16)
toby.at(FRAMES, None, -8, 'stand', None, **UPL, **UPR, head=(6, -6, 0), body=(2, 0, 0))

# ---------------------------------------------------------------- camera: low close-up, push in + drift, towers in the bokeh
cam = B.cam(tuple(HW(CAM0)), tuple(HW(LOOK)), lens=50)
cam.data.clip_end = 30000; cam.data.clip_start = 0.05
HEADP = HW((TX, TY, 1.62))
T.cam_key(cam, 1, HW(CAM0), HW(LOOK), lens=34, focus=HEADP, fstop=2.4)
T.cam_key(cam, 8, HW(CAM0 + Vector((-0.15, 0.22, 0.02))), HW(LOOK + Vector((0, 0, -0.02))), lens=34.5, focus=HEADP)
T.cam_key(cam, FRAMES, HW(CAM0 + Vector((-0.38, 0.42, 0.05))), HW(LOOK + Vector((0.02, 0, -0.03))), lens=35, focus=HEADP)
B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    s.render.motion_blur_shutter *= 0.5          # stills: the blur of one real 24 fps frame (keys are stretched x2 for the anim)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
