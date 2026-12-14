"""SHOT 10 (36.17-39.79 s, 3.62 s): Toby climbs the top finger and shoves tower 37 into the lava.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
The hand is tipped hard (z -30, tilt 24, CONTRACT). f1-12 ("Toby climbs the top finger"): Toby scrambles on hands and feet up
the steep middle finger between the Mayor's house and gold tower 37, the camera low in front of him looking back down the
slope (palm, wrist sunk in the lava, the giant far behind). f12-19: he pops up, steps to the tower, crouches (anticipation).
f20-23 ("and shoves"): both hands on the gold, he SHOVES (yell); the camera is low behind him looking up the tower ('37').
f23-30: the tower creaks over the curled fingertip; the camera cranes up over Toby and the bump. f30-37 ("into the lava"):
it falls past the camera, tumbling flat, f37 belly-flops into the lava: huge orange splash, flash, camera shake; Toby runs
to the tip to look."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K
import bpy
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 43; KEYF = dict(a=1, b=21, c=FRAMES)
HZ, TILT = -30.0, 24.0

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant()
H = W.hand(crowd_n=0)
K.hand_pose(H, 1, HZ, TILT); K.hand_pose(H, FRAMES, HZ, TILT)
W.smoke_clouds(centre=(0, -400, 0))
W.bubbles('bub', (30, 360), n=10, f0=1, f1=FRAMES, r=70, seed=3)
K.t37_plinth(H); K.t37_side_number(H)
T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), B.mat('RedPaint', '#e0231c')).parent = H['root']
# the city slid down toward the sunk wrist in shot 9: people piled on the low palm, none up on the fingertips
K.crowd(H, 260, 14, 130, seed=21, bias=1.8)          # mostly off-screen here: fewer = faster frames

# ---------------------------------------------------------------- Toby (hand space, rot_z 180 = facing +Y up the finger)
t = W.toby(); t.root.parent = H['root']
SCR = dict(la=(150, 12), ra=(55, 12), le=15, re=40, ll=(75, 0), rl=(-25, 0), lk=95, rk=20, body=(52, 0, 0), head=(-40, 0, 0), lift=-0.22)
SCR2 = dict(la=(55, 12), ra=(150, 12), le=40, re=15, ll=(-25, 0), rl=(75, 0), lk=20, rk=95, body=(52, 0, 0), head=(-40, 0, 0), lift=-0.22)
a0, a1 = Vector((33.1, 295.4, 0.4)), Vector((32.8, 300.3, 0.4))
for k, f in enumerate(range(1, 13, 2)):
    p = a0.lerp(a1, (f - 1) / 11.0)
    t.at(f, tuple(p), 183, 'stand', None, **(SCR if k % 2 == 0 else SCR2))
t.face(1, 'determined')
t.at(13, (30.6, 302.2, 0.4), 205, 'stand', None, la=(60, 15), ra=(30, 15), le=40, re=40, ll=(55, 0), rl=(5, 0), lk=75, rk=30, body=(42, 0, 0), head=(-30, 0, 0), lift=-0.2)
t.at(15, (28.4, 303.3, 0.4), 192, 'stand', None, la=(20, 10), ra=(-10, 10), le=30, re=30, ll=(25, 0), rl=(-15, 0), lk=25, rk=10, body=(14, 0, 0), head=(-16, 0, 0))
# anticipation: crouch, hands pulled back to the chest
t.at(17, (27.4, 303.5, 0.4), 180, 'stand', 'angry', la=(55, 12), ra=(55, 12), le=115, re=115, ll=(35, 0), rl=(-20, 0), lk=55, rk=25, body=(8, 0, 0), head=(-12, 0, 0), lift=-0.14)
# contact + SHOVE: solve the root so both hands touch the tower's -Y face (y 306 - bevel)
PUSH = dict(la=(92, 4), ra=(92, 4), le=4, re=4, ll=(38, 0), rl=(-42, 0), lk=32, rk=0, body=(28, 0, 0), head=(-18, 0, 0), lift=-0.06)
def hands_y():
    bpy.context.view_layer.update(); inv = H['root'].matrix_world.inverted()
    return [(inv @ t.hand_world(sd)) for sd in ('L', 'R')]
t.place((27.4, 304.4, 0.4), 180); t.pose(**dict(PUSH, la=(82, 6), ra=(82, 6), le=18, re=18, body=(16, 0, 0)))
hy = hands_y(); dy = 305.75 - max(h.y for h in hy); t.root.location.y += dy; t.key(19)
t.place((t.root.location.x, t.root.location.y, 0.4), 180); t.pose(**PUSH)
hy = hands_y(); dy = 305.85 - max(h.y for h in hy); t.root.location.y += dy; t.key(21); t.face(20, 'yell')
yp = t.root.location.y
t.at(23, (27.4, yp + 0.9, 0.4), 180, 'stand', None, **dict(PUSH, la=(100, 4), ra=(100, 4), body=(34, 0, 0), ll=(45, 0), rl=(-35, 0), lift=-0.1))
t.at(26, (27.4, yp + 1.2, 0.4), 180, 'stand', 'shock', la=(30, 20), ra=(30, 20), le=40, re=40, ll=(10, 0), rl=(-5, 0), lk=10, rk=5, body=(6, 0, 0), head=(-38, 0, 0))
B.walk(t, 28, 36, (27.4, yp + 1.2, 0.4), (26.6, min(yp + 1.9, 306.6), 0.4), period=8, rot_z=180)
yq = min(yp + 1.9, 306.6)
t.at(38, (26.6, yq, 0.4), 180, 'stand', 'grin', la=(10, 15), ra=(10, 15), le=20, re=20, body=(14, 0, 0), head=(-10, 0, 0))
t.at(40, (26.6, yq, 0.4), 180, 'stand', None, la=(10, 15), ra=(20, 160), le=20, re=30, body=(10, 0, 0), head=(-14, 0, 0), lift=0.06)
t.at(43, (26.6, yq, 0.4), 180, 'stand', None, la=(10, 15), ra=(25, 150), le=20, re=50, body=(10, 0, 0), head=(-14, 0, 0))
t.face(31, 'grin')

# ---------------------------------------------------------------- tower 37: tips over the curled fingertip, falls, belly-flops
t37 = H['tower37']; bpy.context.view_layer.update()
P0 = K.hw(H, (22, 320.0, 4.5))
E = B.empty('T37pivot', tuple(P0)); E.rotation_euler = (rad(TILT), 0, 0); bpy.context.view_layer.update()
mw = t37.matrix_world.copy(); t37.parent = E; t37.matrix_parent_inverse = E.matrix_world.inverted(); t37.matrix_world = mw
bpy.context.view_layer.update()
c_loc = E.matrix_world.inverted() @ (t37.matrix_world @ Vector((0, 0, 0)))        # tower centre in pivot space
def tkey(f, th, centre=None, loc=None):
    E.rotation_euler = (rad(th), 0, 0)
    if centre is not None:
        R = Euler((rad(th), 0, 0)).to_matrix(); E.location = Vector(centre) - R @ c_loc
    else: E.location = loc if loc is not None else P0
    E.keyframe_insert('location', frame=f); E.keyframe_insert('rotation_euler', frame=f)
tkey(1, TILT); tkey(20, TILT)
tkey(22, 20.5); tkey(24, 14); tkey(26, 6); tkey(28, -8)
tkey(30, -28, loc=P0 + Vector((0, 3.5, 1.5)))
tkey(32, -50, centre=(22, 313, 112)); tkey(34, -70, centre=(22, 329, 80)); tkey(36, -86, centre=(22, 344, 18))
tkey(37, -90, centre=(22, 350, -22.5)); tkey(39, -91, centre=(22, 350.5, -28.0)); tkey(41, -90, centre=(22, 351, -25.8)); tkey(43, -90.5, centre=(22, 351, -27.0))

# ---------------------------------------------------------------- the splash (f37) + flash
LZ = W.LAVA_Z
K.hot(W.lava_splash('splA', (22, 350, LZ), 37, n=16, spread=(34, 26), rise=42, size=4.2, dur=12, seed=4))
K.hot(W.lava_splash('splB', (22, 328, LZ), 37, n=7, spread=(26, 12), rise=26, size=3.0, dur=10, seed=8))
K.hot(W.lava_splash('splC', (22, 374, LZ), 37, n=7, spread=(26, 16), rise=28, size=3.0, dur=10, seed=12))
K.wave_ring('splashRing', (22, 350, LZ + 0.5), 37, 43, r0=34, r1=90, h0=14, h1=4)
fl = bpy.data.lights.new('SplashFlash', 'POINT'); fl.color = (1.0, 0.55, 0.15); fl.shadow_soft_size = 20
fo = bpy.data.objects.new('SplashFlash', fl); T.link(fo); fo.location = (22, 350, LZ + 25)
for f, e in ((36, 0.0), (37, 4.0e5), (39, 2.5e5), (43, 8.0e4)): fl.energy = e; fl.keyframe_insert('energy', frame=f)

# ---------------------------------------------------------------- camera (hand space -> world while the hand holds still)
cam = B.cam((0, 0, 0), (0, 1, 0), lens=22); cam.data.clip_start = 0.1; cam.data.clip_end = 30000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.5
def ck(f, loc, look, lens, focus, hand=True):
    L = K.hw(H, loc) if hand else Vector(loc); A = K.hw(H, look) if hand else Vector(look)
    F = K.hw(H, focus) if (hand and focus is not None and len(focus) == 3) else focus
    T.cam_key(cam, f, L, A, lens=lens, focus=F)
ck(1, (39.6, 292.2, 3.0), (31.9, 299.6, 2.5), 30, (33.1, 295.6, 0.9))
ck(9, (38.4, 295.4, 2.8), (30.8, 302.6, 2.8), 30, (32.9, 298.8, 0.9))
ck(15, (36.4, 299.6, 2.4), (28.6, 306.4, 4.2), 33, (28.4, 303.3, 0.9))
ck(19, (35.6, 300.8, 2.3), (28.4, 306.6, 4.0), 28, (27.6, 304.8, 1.0))
ck(22, (35.4, 301.1, 2.4), (28.3, 306.9, 4.2), 28, (27.6, 305.2, 1.0))
ck(25, (40.0, 299.0, 7.0), (25.0, 312.0, 15.0), 26, (28.0, 312.0, 12.0))
ck(29, (41.0, 300.0, 14.0), (23.0, 320.0, 22.0), 19, (28.0, 318.0, 22.0))
for f, cen, off in ((32, (22, 313, 112), (50, -18, 12)), (34, (22, 329, 80), (50, -18, 10)), (36, (22, 344, 18), (48, -22, 14)),
                    (37, (22, 350, -18), (46, -24, 28)), (40, (22, 351, -14), (45, -27, 24)), (43, (22, 352, -12), (44, -30, 20))):
    c_ = Vector(cen); T.cam_key(cam, f, c_ + Vector(off), c_ + Vector((0, 0, 4 if f >= 37 else 0)), lens=22, focus=Vector(off).length)

B.finish()
for o in [E]:                       # the fall must accelerate, not ease in and out at every key
    for fc in B._fcurves(o.animation_data.action):
        for k in fc.keyframe_points:
            if k.co.x >= 30: k.interpolation = 'LINEAR'
for o in bpy.data.objects:          # lava drift stays linear
    if o.name.startswith('LavaDrift'):
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
B.shake(cam, 20, 23, amp=0.006, freq=6, seed=2)
B.shake(cam, 37, 43, amp=0.02, freq=7, seed=5)

for o in bpy.data.objects:              # the lava sea's slow drift needs no motion blur (deforming 32k-quad grid = most of the frame cost)
    if o.name.startswith('Lava') and o.type == 'MESH':
        try: o.cycles.use_motion_blur = False
        except Exception: pass
if mode != 'anim':                      # stills use the same lean light paths the anim queue uses (T.render_anim)
    c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2); c.glossy_bounces = min(c.glossy_bounces, 2)
    c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
    c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
elif mode == 'abc':                     # the three key frames in one process (same outputs as a, b, c)
    for k in 'abc':
        s.frame_set(KEYF[k]); out = os.path.join(D, 'renders', f'shot{NN}-{k}.jpg'); T.render(out); print('wrote', out)
elif mode.startswith('multi'):          # several preview frames in one process: multi:30,34,37
    for f in [int(x) for x in mode.split(':')[1].split(',')]:
        s.frame_set(f); out = os.path.join(D, 'renders', 'tmp', f'shot{NN}-f{f:02d}.jpg'); T.render(out); print('wrote', out)
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
