"""SHOT 04 (13.38-16.91 s, 3.53 s): So Toby paints a red line on the wrist and counts the gold towers.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
Hand z -18, tilt 9 (CONTRACT). Low drone shot right on the wrist rock, looking along the red line: f1-21 ("So Toby paints a red
line on the wrist") Toby jogs toward camera pushing a big red paint roller (pole in his left fist), a dripping bucket of red
paint swinging in his right; the RedLine grows behind the drum, its far end stretching away across the whole wrist.
f22 he lunges the drum onto the line's end (x -60), f24 hold, f25-26 lets the pole drop and sets the bucket down.
f27-42 ("and counts the gold towers") he spins round to face up the hand, jabs his right arm at tower after tower while the
fingers of his raised left hand pop up 1-2-3-4; the camera swings round behind him and up the palm to the shining gold
towers on the fingertips (focus racks from Toby to the towers)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as K
import bpy
from mathutils import Vector, Euler
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
TW = 60.0                                     # forearm twist: the counting fingers face the camera
FRAMES = 42; KEYF = dict(a=12, b=31, c=41)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); W.giant()
H = W.hand(crowd_n=420); R = H['root']
W.smoke_clouds(centre=(0, -400, 0))
DZ = -2.6; K.dry_line(DZ)                                   # the line must sit on DRY rock before shot 08's splash
R.location.z = -18; R.rotation_euler.x = rad(9)
R.keyframe_insert('location', frame=1); R.keyframe_insert('rotation_euler', frame=1)
bpy.context.view_layer.update(); MW = R.matrix_world.copy()
def HW(p): return MW @ Vector(p)
for b in W.bubbles('bub', (-30, -80), n=10, f0=1, f1=FRAMES, r=30, seed=4): b.location.z += DZ

TY = -50.75                                                 # Toby's lane, beside the line (line y -52.6..-51.4)
K.clear_line(H, keep_out=((-57, -50.5, 7.5), (-62, -52, 5), (-55, -46, 4)))
line = K.red_line(H)
K.wrist_dressing(H, spatter=(-50, -28), crates=((-64.2, -46.8, 12, 0.8), (-63.4, -45.9, 40, 0.6), (-50.6, -46.6, -8, 0.7)),
                 barrels=((-53.8, -55.4, 0), (-62.8, -56.2, 0)), rocks=((-56, -57.5, 6), (-48, -48, 4), (-65, -50, 5)))

# ---------------------------------------------------------------- cast
toby = W.toby(); toby.root.parent = R
fsL = K.fingers(toby, 'L'); K.count(fsL, 1, 0, pop=False)
fsR = K.fingers(toby, 'R'); K.count(fsR, 1, 0, pop=False); K.count(fsR, 28, 1)     # right index finger: pointing
bucket = K.paint_bucket('bucket', s=1.0); K.hold(toby, bucket, 'R', local=(0, 0, 0.02))
bucket2 = K.paint_bucket('bucketDown', s=1.0, parent=R)    # the same bucket once it is set down (swap at f26)
ro = K.roller('roller', parent=R); ro['head'].rotation_euler = (0, 0, rad(90))     # drum axis along hand-space +Y
grip = K.hand_empty(toby, 'L')
dt = ro['pole'].constraints.new('DAMPED_TRACK'); dt.target = grip; dt.track_axis = 'TRACK_Z'
ro['pole'].location = (ro['width'] / 2 + 0.07, 0, 0)       # frame + pole come off the drum's +y end (Toby's side)
T.tube('roller_axle', [(ro['width'] / 2 - 0.02, 0, 0), (ro['width'] / 2 + 0.07, 0, 0)], 0.02, B.mat('RollerFrame', '#c9ced3'), ro['head'])

folk = W.BW.extras([('worker', 1, (-55.2, -46.3, 0.4), 15, 'stand', 'idle', 'worried'),
                           ('worker', 3, (-61.4, -46.0, 0.4), -20, 'stand', 'shrug', 'frown'),
                           ('worker', 4, (-52.6, -45.2, 0.4), 30, 'stand', 'tired', 'flat')], 1, FRAMES, seed=7)
for c in folk: c.root.parent = R

# ---------------------------------------------------------------- Toby: paint (f1-24)
CARRY = dict(la=(52, 4, 0), le=12, ra=(4, 14, 0), re=12)
fr = K.stride(toby, 1, 21, (-52.6, TY, 0.4), (-57.4, TY, 0.4), CARRY, period=8, kind='run', expr='determined',
              head=(16, 14, 0))
toby.at(22, (-58.0, TY, 0.4), -90, 'stand', None, la=(72, 4, 0), le=0, ra=(-6, 16, 0), re=10, ll=(30, 0), rl=(-28, 0), lk=10, rk=25,
        body=(22, 0, 0), head=(18, 14, 0), lift=-0.05)
toby.at(24, (-58.1, TY, 0.4), -90, 'stand', 'happy', la=(66, 4, 0), le=4, ra=(0, 16, 0), re=10, ll=(22, 0), rl=(-20, 0), lk=6, rk=16,
        body=(14, 0, 0), head=(10, 10, 0), lift=-0.03)
# f25-26 let the pole go, crouch, set the bucket down at his right side
toby.at(25, None, -90, 'stand', 'determined', la=(48, 26, 0), le=40, ra=(14, 14, 0), re=8, ll=(26, 0), rl=(26, 0), lk=44, rk=44,
        body=(18, 0, 0), head=(18, -10, 0), lift=-0.05)
toby.at(26, None, -92, 'stand', None, la=(30, 30, 0), le=50, ra=(22, 12, 0), re=4, ll=(34, 0), rl=(34, 0), lk=62, rk=62,
        body=(24, 0, 0), head=(14, -14, 0), lift=-0.085)
# f27-29 spin round to face up the hand (+y), look up
toby.at(27, (-58.05, TY + 0.05, 0.4), -140, 'stand', None, la=(30, 26, 0), le=80, ra=(40, 10, 0), re=50, ll=(-10, 0), rl=(18, 0), lk=10, rk=30,
        body=(4, 0, 0), head=(-6, 0, 0), lift=0.03)
toby.at(28, (-58.0, TY + 0.1, 0.4), -186, 'stand', None, la=(26, 28, TW * 0.6), le=110, ra=(120, 14, 0), re=40, body=(-4, 0, 0), head=(-18, 0, 0))
for k, f in enumerate((29, 31, 33, 35, 37)):          # one jab + one finger per tower, sweeping left to right (5th = thumb)
    tw = 4 - 7 * k
    toby.at(f, None, -184, 'stand', None, la=(26, 30, TW), le=126, ra=(132, -8, 0), re=0, body=(-8, tw, 0), head=(-24, tw * 0.7, 0), lift=0.03)
    toby.at(f + 1, None, -184, 'stand', None, la=(28, 28, TW), le=122, ra=(122, -4, 0), re=26, body=(-5, tw - 2, 0), head=(-20, tw * 0.6 - 2, 0))
    K.count(fsL, f, k + 1)
toby.at(42, None, -184, 'stand', None, la=(26, 30, TW), le=126, ra=(130, -8, 0), re=6, body=(-6, -30, 0), head=(-22, -20, 0))
toby.face(27, 'determined')

# f22: shift Toby (all keys from f22 on) so the drum lands exactly on the line's end (x -60)
inv = R.matrix_world.inverted(); Lg = ro['L'] - 0.13; py = -52 + ro['width'] / 2 + 0.07; zc = K.LINE_TOP + ro['R']
s.frame_set(22); bpy.context.view_layer.update(); h = inv @ grip.matrix_world.translation
shift = -60.0 - (h.x - math.sqrt(max(0.05, Lg * Lg - (h.y - py) ** 2 - (h.z - zc) ** 2)))
fcx = [c for c in B._fcurves(toby.root.animation_data.action) if c.data_path == 'location' and c.array_index == 0][0]
for kp in fcx.keyframe_points:
    if kp.co.x > 21.5: kp.co.y += shift; kp.handle_left.y += shift; kp.handle_right.y += shift
fcx.update(); print('toby end shift', round(shift, 3))

# bucket hangs plumb from the fist while he jogs; swap to the one on the ground at f26
K.hang(toby, bucket, fr + [22, 24, 25, 26], 'R', lag=0.8)
s.frame_set(26); bpy.context.view_layer.update()
bw = R.matrix_world.inverted() @ bucket.matrix_world
bottom = bw @ Vector((0, 0, -0.47))
bucket2.location = (bottom.x, bottom.y, 0.4 + 0.47); bucket2.rotation_euler = (0, 0, rad(25))
print('bucket down at', tuple(round(v, 2) for v in bucket2.location)); B.show(bucket, 1, True); B.show(bucket, 26, False); B.show(bucket2, 1, False); B.show(bucket2, 26, True)

# ---------------------------------------------------------------- roller follows the fist; the line grows under the drum
X0 = None
def place_drum(f, x_force=None):
    global X0
    s.frame_set(f); bpy.context.view_layer.update()
    h = inv @ grip.matrix_world.translation
    dx = math.sqrt(max(0.05, Lg * Lg - (h.y - py) ** 2 - (h.z - zc) ** 2))
    x = h.x - dx if x_force is None else x_force
    if X0 is None: X0 = x
    ro['head'].location = (x, -52, zc); ro['head'].keyframe_insert('location', frame=f)
    ro['drum'].rotation_euler = ((X0 - x) / ro['R'], 0, 0); ro['drum'].keyframe_insert('rotation_euler', frame=f)
    K.grow_line(line, f, x); return x
for f in fr: place_drum(f)
for f in (22, 24, 25): place_drum(f, -60.0 if f > 22 else None)
# f25 release: freeze the tracked pole, then it falls flat beside the line (bounce)
s.frame_set(25); bpy.context.view_layer.update()
pw = ro['pole'].matrix_world.to_quaternion(); hq = ro['head'].matrix_world.to_quaternion()
pole = ro['pole']; pole.rotation_mode = 'QUATERNION'
loc_q = hq.inverted() @ pw
d = pw @ Vector((0, 0, 1)); dh = Vector((d.x, d.y, 0)).normalized()
def lying(drop_deg):
    tgt = (dh * math.cos(rad(drop_deg)) + Vector((0, 0, -math.sin(rad(drop_deg))))).normalized()
    return hq.inverted() @ Vector((0, 0, 1)).rotation_difference(tgt)
lie = math.degrees(math.asin(min(0.99, (zc - 0.43) / ro['L'])))
for f, q, inf in ((1, loc_q, 1.0), (25, loc_q, 1.0), (26, loc_q, 0.0), (27, lying(lie * 0.4), 0.0), (28, lying(lie), 0.0), (29, lying(lie - 7), 0.0),
                  (30, lying(lie), 0.0)):
    pole.rotation_quaternion = q; pole.keyframe_insert('rotation_quaternion', frame=f)
    dt.influence = inf; dt.keyframe_insert('influence', frame=f)

# ---------------------------------------------------------------- camera: low along the line -> swing round behind him, up to the towers
cam = B.cam(tuple(HW((-62.6, -49.6, 1.0))), tuple(HW((-55, -51.2, 0.95))), lens=26)
cam.data.clip_end = 30000; cam.data.clip_start = 0.05
TOBY_HEAD = lambda x: HW((x, TY, 1.55))
T.cam_key(cam, 1, HW((-57.0, -50.0, 2.15)), HW((-49.5, -50.9, 0.5)), lens=30, focus=TOBY_HEAD(-52.6), fstop=4.5)
T.cam_key(cam, 12, HW((-60.1, -50.0, 2.0)), HW((-52.6, -50.9, 0.5)), lens=30, focus=TOBY_HEAD(-55.3))
T.cam_key(cam, 22, HW((-62.9, -50.15, 1.85)), HW((-55.6, -51.0, 0.55)), lens=31, focus=TOBY_HEAD(-58.3))
T.cam_key(cam, 26, HW((-62.0, -52.9, 1.75)), HW((-58.4, -50.7, 1.0)), lens=31, focus=TOBY_HEAD(-58.4))
T.cam_key(cam, 29, HW((-60.0, -54.7, 2.2)), HW((-52.0, -20.0, 5.5)), lens=34, focus=TOBY_HEAD(-58.3), fstop=5.6)
T.cam_key(cam, 35, HW((-58.9, -55.4, 2.45)), HW((-36.0, 160.0, 4.0)), lens=46, focus=TOBY_HEAD(-58.3))
T.cam_key(cam, FRAMES, HW((-58.6, -55.6, 2.5)), HW((-24.0, 285.0, 9.0)), lens=52, focus=TOBY_HEAD(-58.3), fstop=6.3)
# from the low wrist the fingertip towers hide behind the palm town: clear a street-canyon sight line toward them
print('sight line hid', K.sight_line(H, (-58.7, -55.5), (-12.0, 285.0), half_deg=9.0, near=5.0))
B.finish()
for o in (line,):                              # paint grows linearly with the drum, no ease overshoot past the drum
    for fc in B._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
B.shake(cam, 1, 22, amp=0.004, freq=3)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    s.render.motion_blur_shutter *= 0.5
    if os.environ.get('DBG'):                     # debug close-up on Toby's left hand
        hp = toby.el['L'].matrix_world @ Vector((0, 0, -0.9 * toby.U)); cam.animation_data_clear(); cam.data.dof.use_dof = False
        cam.location = hp + Vector([float(v) for v in os.environ['DBG'].split(',')]); T.aim(cam, hp); cam.data.lens = 50          # stills: the blur of one real 24 fps frame (keys are stretched x2 for the anim)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
