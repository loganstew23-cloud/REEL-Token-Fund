"""SHOT 09 (32.34-36.17 s, 46 f): Then the hand tips, and the whole city slides toward the boiling wrist.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
Dusk. Hand z -21 -> -30, tilt 13 -> 24 (CONTRACT; lurch with overshoot). f1-14 ("Then the hand tips,"): WIDE 3/4-front drone shot
of the whole hand, forearm and the tired giant behind: the hand tips hard, the fingertips swing up, the wrist plunges into the
lava with a huge molten splash; the sea round the wrist boils. f15-46 ("and the whole city slides toward the boiling wrist"): the
camera swoops in over the middle finger and looks down the steep palm street toward the glowing wrist: everyone slides - the
crowd, rich on a gold lounger and a pool float, a snack cart, an umbrella - screaming and clawing back uphill (faces to us),
piling up against walls, toward the boiling lava."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 46; KEYF = dict(a=1, b=12, c=38)
rad = math.radians
BW = W.BW

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); G = W.giant(); CL = W.smoke_clouds(centre=(0, -400, 0))
H = W.hand(crowd_n=420)
R = H['root']
T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), B.mat('RedPaint', '#e0231c')).parent = R
# the tip: anticipation, a hard lurch with overshoot, settle at the CONTRACT pose (09: z -21 -> -30, x 13 -> 24)
K.hand_keys(H, [(1, -21, 13), (3, -21.3, 12.4), (12, -28.2, 23.0), (14, -28.9, 25.3), (19, -29.8, 23.5), (24, -30, 24), (FRAMES, -30, 24)])
for k, (f, a) in enumerate(((1, -35), (12, -30), (16, -42), (FRAMES, -38))):        # the giant's tired lids twitch at the jolt
    for lid in G['lids']: lid.rotation_euler = (rad(a), 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
s.frame_set(1)

# ---- the boiling wrist: molten sea round it, bubbles, the plunge splash
K.molten_pool('Molten', (0, -20), 120, [(1, W.LAVA_Z + 0.7), (FRAMES, W.LAVA_Z + 0.7)], 1, FRAMES, flow=(0.0, 0.9), stretch=(1.0, 0.8))
W.bubbles('bub', (0, -10), n=16, f0=1, f1=FRAMES, r=60, seed=5)
for k, (f0, x, y) in enumerate(((9, -40, -12), (10, 35, -8), (12, 0, -30), (13, -60, 4), (15, 62, 2), (22, -20, 8), (28, 25, 10), (35, -5, 6), (41, 40, 9))):
    W.lava_splash(f'plunge{k}', (x, y, W.LAVA_Z + 0.5), f0, n=16, spread=(14, 8), rise=22 if f0 < 20 else 12, size=3.2 if f0 < 20 else 2.0, dur=12, seed=k + 11)
K.recolor('plunge', K.hot_lava_mat())

# ---- everything slides: the crowd (stops against walls), heroes in the x 11 street + the knuckle street, props
LANE = 11.0
K.clear_crowd([(LANE + dx, y) for y in range(110, 215, 3) for dx in (-6, 0, 6)], r=3.4)
K.slide_crowd(H, 14, FRAMES, dist=(14, 48), seed=9, ymin=-5)
heroes = []
def ride(obj, f0, dist, period=3, spin=0.0):
    """Key a prop on the SAME frames + slide curve as its rider (slider), so rider and prop never part."""
    y0 = obj.location.y; rz = obj.rotation_euler.z
    for f in (1, f0 - 2):
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)
    for k, f in enumerate(range(f0, FRAMES + period + 1, period)):
        obj.location.y = y0 - K.slide_y(f, f0, FRAMES, dist); obj.rotation_euler.z = rz + spin * k
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)
def slider(c, x, y, f0, dist, poses=('panic_a', 'panic_b'), expr='scream', spin=0.0, z=0.4, rz=180, sit=None, period=3, **over):
    """A character sliding down the lane, facing uphill (rz 180 = facing +Y, to the camera), alternating panic poses."""
    c.root.parent = R
    if sit:
        c.sit_at((x, y, sit), rz, 'sit', f=1, expr='shock', head=(-10, 0, 0))
        c.sit_at((x, y, sit), rz, 'sit', f=f0 - 2, la=(60, 40), ra=(60, 40), head=(-5, 0, 0))
    else:
        c.at(1, (x, y, z), rz, 'stand', 'shock', head=(-10, 0, 0))
        c.at(f0 - 2, (x, y, z), rz, 'stand', 'shock', la=(40, 40), ra=(40, 40), lk=30, rk=30, ll=(20, 0), rl=(20, 0), lift=-0.2)
    for k, f in enumerate(range(f0, FRAMES + period + 1, period)):
        d = K.slide_y(f, f0, FRAMES, dist)
        p = poses[k % len(poses)]
        if sit: c.sit_at((x, y - d, sit), rz + spin * k, p, f=f, expr=expr if k == 0 else None, **over)
        else: c.at(f, (x + 0.25 * math.sin(k * 1.7), y - d, z), rz + spin * k + 8 * math.sin(k * 2.1), p, expr if k == 0 else None, **over)
    heroes.append(c); return c

# rich on a gold lounger (sitting, arms up) + the lounger itself
lg = BW.lounger('slLounger', (LANE - 0.4, 186.0, 0.4), 180, gold=True, parent=R)
ride(lg, 15, 18)
slider(W.rich(0, 'sr0'), LANE - 0.4, 185.8, 15, 18, poses=('sit',), sit=0.4 + 0.55, la=(160, 30), ra=(160, 30), le=20, re=20, head=(-15, 0, 0))
# sun-hat lady in a pink pool float
fl = BW.floatie('slFloat', (LANE + 2.6, 193.0, 0.62), '#ff6fa5', R)
ride(fl, 16, 22, spin=rad(12))
slider(W.rich(1, 'sr1'), LANE + 2.6, 193.0, 16, 22, poses=('sit',), sit=0.62 + 0.05, rz=180, la=(150, 40), ra=(120, 40), le=30, re=30, spin=12, period=3)
# snack cart (rolls, slews)
ct = K.cart('slCart', (LANE + 4.0, 178.0, 0.4), R, rot_z=90)
K.slide(ct, 14, FRAMES, K.slide_y(FRAMES, 14, FRAMES, 20), spin=0.5)
# standing / clawing sliders
slider(W.rich(2, 'sr2'), LANE - 3.0, 197.0, 17, 30)
slider(W.rich(3, 'sr3'), LANE + 5.0, 199.0, 18, 30, poses=('crawl_a', 'crawl_b'), expr='scream', z=0.4)
slider(W.rich(4, 'sr4'), LANE - 1.0, 170.0, 14, 24, poses=('panic_b', 'scream'))
slider(K.rich_extra(0, 'sx0'), LANE + 1.0, 164.0, 14, 24)
slider(K.rich_extra(4, 'sx1'), LANE - 0.5, 158.0, 15, 22, poses=('scream', 'panic_a'))
slider(K.rich_extra(6, 'sx2'), LANE + 7.0, 183.0, 15, 20, rz=200)
slider(K.rich_extra(2, 'sx3'), LANE - 6.0, 185.0, 16, 20, rz=160, poses=('crawl_a', 'crawl_b'))
slider(W.folk(2, 'sf0'), LANE - 0.2, 130.0, 14, 22, poses=('panic_a', 'panic_b'))
# a beach umbrella tumbling down after them
um = BW.umbrella('slUmb', (LANE + 8.5, 197.0, 0.4), '#ff9f43', R)
um.rotation_euler = (rad(70), 0, 0)
K.slide(um, 18, FRAMES, K.slide_y(FRAMES, 18, FRAMES, 22), spin=3.0)

# ---- camera: wide 3/4-front over the lava (the whole hand + the giant) -> swoops in over the middle finger and looks down
#      the steep palm street to the boiling wrist
cam = B.cam((0, 0, 0), (0, 1, 0), lens=18)
cam.data.clip_start = 0.3; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((175, 385, 125)), Vector((22, 75, -12)), lens=18)
T.cam_key(cam, 11, Vector((150, 340, 108)), Vector((0, 80, 2)), lens=18)
K.cam_hand(cam, H, 21, (40.0, 228.0, 22.0), (LANE, 150.0, 0.0), lens=20)
# the close track is keyed every 4 frames IN HAND SPACE: per-axis world-space easing on the 24 deg slope dipped the lens
# under the finger surface between sparse keys (black frame at f38)
P0, L0, F0 = Vector((13.5, 205.0, 5.0)), Vector((LANE, 135.0, 0.0)), Vector((LANE, 178.0, 1.0))
P1, L1, F1 = Vector((11.8, 174.0, 2.2)), Vector((LANE, 115.0, 2.5)), Vector((LANE, 168.0, 1.0))
for f in (29, 33, 37, 41, FRAMES):
    t = (f - 29) / (FRAMES - 29); e = t * t * (3 - 2 * t) * 0.35 + t * 0.65
    K.cam_hand(cam, H, f, tuple(P0.lerp(P1, e)), tuple(L0.lerp(L1, e)), lens=21 + t, focus_h=tuple(F0.lerp(F1, e)), fstop=5.0)
K.cam_hand(cam, H, 25, (26.0, 216.0, 11.0), (LANE, 140.0, -1.5), lens=20.5)
for cl in CL:
    if (cl.matrix_world.translation - cam.matrix_world.translation).length < 700:
        for o in [cl] + list(cl.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
B.finish()
K.relinear(['LavaDrift'])
B.shake(cam, 10, 20, amp=0.012, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
