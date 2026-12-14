"""SHOT 08 (27.76-32.34 s, 55 f): Meanwhile, lava splashes over Toby's red line, and the hand starts to tilt.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
The wrist, dusk. Hand z -18 -> -21, tilt 9 -> 13 (CONTRACT). f1-9 ("Meanwhile,"): low and close on Toby's red line at the lava's
edge, Toby and wrist folk watching it, worried; the lava boils. f10-35 ("lava splashes over Toby's red line"): glowing lava waves
splash up over the line (blobs + a lava sheet creeping up the wrist top); everyone jumps back screaming; Toby backs away,
staring at the lava eating his line. f36-55 ("and the hand starts to tilt"): the hand lurches (creak shake), sinks and tilts,
the sea floods up the wrist between the shacks; Toby stumbles, runs up the wrist, stops and looks up at the heavy gold
fingertips high above. Camera: close on the line -> pulls back and up -> swings round low behind Toby looking up the palm."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 55; KEYF = dict(a=1, b=16, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); W.giant(); CL = W.smoke_clouds(centre=(0, -400, 0))
H = W.hand(crowd_n=420)
R = H['root']
T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), B.mat('RedPaint', '#e0231c')).parent = R
# hand: steady, then the lurch on "starts to tilt" (f37-40), settling into the slow tilt (CONTRACT 08: z -18 -> -21, x 9 -> 13)
K.hand_keys(H, [(1, -18, 9), (33, -18.5, 9.2), (37, -18.7, 9.4), (40, -19.5, 10.9), (43, -19.4, 10.6), (FRAMES, -21, 13)])
s.frame_set(1)

# ---- lava: waves splash over the line, a lava sheet creeps up the wrist top; the sea boils
SPL = [(12, -11.0, 1.5, 8.5), (13, -15.5, 1.3, 7.5), (16, -9.0, 1.2, 7.0), (15, 1.0, 1.1, 6.5), (18, -18.0, 1.0, 6.0), (23, 3.0, 1.2, 7.0), (27, -14.0, 1.0, 6.5), (31, -2.0, 1.1, 6.0), (38, -11.0, 1.3, 8.0), (45, -16.0, 1.2, 7.0)]
for k, (f0, x, sz, rise) in enumerate(SPL):
    W.lava_splash(f'spl{k}', (x, -53.5, -0.3), f0, n=12, spread=(5.0, 2.6), rise=rise, size=sz, dur=9, seed=k + 3, parent=R)
K.recolor('spl', K.hot_lava_mat())
CAMNEAR = Vector((-5.8, -56.5, 4.5))           # the camera's spot early in the shot: no splash blob flies through the lens
for o in [o for o in bpy.data.objects if o.name.startswith('spl')]:
    fc = [f for f in B._fcurves(o.animation_data.action) if f.data_path == 'location']
    pts = [Vector([fc[i].keyframe_points[k].co[1] for i in range(3)]) for k in range(len(fc[0].keyframe_points))]
    if min((p - CAMNEAR).length for p in pts) < 4.5: bpy.data.objects.remove(o)
# the sea sits ~1 m lower until the first wave (the line starts dry at the lava's edge), then surges up to W.LAVA_Z
K.sea_level([(1, W.LAVA_Z - 1.2), (10, W.LAVA_Z - 1.2), (15, W.LAVA_Z + 0.2), (19, W.LAVA_Z)])
# the sea right round the wrist glows molten (boiling), riding just over the crust; it surges with the first wave
K.molten_pool('Molten', (0, -62), 95, [(1, W.LAVA_Z - 0.5), (10, W.LAVA_Z - 0.5), (15, W.LAVA_Z + 0.9), (19, W.LAVA_Z + 0.7)], 1, FRAMES,
              flow=(0.0, 0.5), stretch=(1.0, 0.75))
K.lava_sheet(H, [(1, -56.0), (10, -55.0), (14, -49.6), (18, -48.6), (22, -47.4), (28, -45.6), (34, -43.6), (44, -37.5), (FRAMES, -30.0)])
W.bubbles('bub', (-10, -100), n=12, f0=1, f1=FRAMES, r=34, seed=3)

# ---- Toby + wrist folk on the strip between the line and the shacks (feet z 0.4, hand space; rot 0 = facing the lava)
K.clear_crowd([(x, y) for x in range(-22, 4, 3) for y in range(-52, 2, 3)], r=2.5)
toby = W.toby(); toby.root.parent = R
TX = -8.0
toby.at(1, (TX, -48.6, 0.4), 12, 'stand', 'worried', head=(14, 0, 0), la=(5, 8), ra=(5, 8))
toby.at(7, None, None, 'idle', None, head=(18, -6, 0))
toby.at(11, (TX, -48.6, 0.4), 12, 'stand', 'shock', la=(40, 30), ra=(40, 30), le=40, re=40, head=(-4, 0, 0), lift=-0.08)
toby.at(13, (TX, -48.2, 0.4), 10, 'stand', 'scream', la=(110, 30), ra=(110, 30), le=30, re=30, lk=45, rk=45, ll=(30, 0), rl=(30, 0), lift=-0.3, body=(10, 0, 0))
toby.at(15, (TX + 0.2, -46.0, 0.4 + 1.1), 8, 'panic_a', 'scream', ll=(-30, 0), rl=(20, 0), lk=60, rk=30, body=(-14, 0, 0))
toby.at(17, (TX + 0.4, -43.6, 0.4), 8, 'panic_b', 'scream', lk=55, rk=55, ll=(35, 0), rl=(35, 0), lift=-0.3, body=(12, 0, 0))
toby.at(19, None, None, 'stand', 'worried', la=(40, 30), ra=(40, 30), le=30, re=30, lk=15, rk=15, ll=(10, 0), rl=(10, 0))
y = -43.6
for k, f in enumerate(range(22, 35, 3)):          # backs away, staring at the lava eating his line
    y += 1.9; st = 1 if k % 2 else -1
    toby.at(f, (TX + 0.1 * k, y, 0.4), 6 + 4 * st, 'stand', 'worried' if k < 3 else 'shock', la=(35, 25), ra=(35, 25), le=35, re=35,
            ll=(st * -18, 0), rl=(st * 18, 0), lk=12, rk=12, head=(10, 5 * st, 0))
toby.at(37, (TX + 0.6, y + 0.4, 0.4), 0, 'stand', 'shock', la=(20, 70), ra=(20, 80), le=10, re=10, body=(0, 0, 14), ll=(0, 18), rl=(0, 8), head=(-5, 20, 0))
toby.at(40, (TX + 1.4, y + 0.9, 0.4), 30, 'panic_a', 'scream', body=(10, 0, -18), lift=-0.1)
B.run(toby, 42, 51, (TX + 1.4, y + 1.0, 0.4), (-11.5, -14.6, 0.4), period=6, expr='scream')
toby.at(52, (-11.5, -14.0, 0.4), 165, 'stand', 'worried', la=(15, 18), ra=(15, 18), le=20, re=20, lk=20, rk=20, lift=-0.1, head=(-20, 0, 0))
toby.at(55, (-11.5, -14.0, 0.4), 150, 'stand', 'worried', la=(8, 14), ra=(8, 14), le=12, re=12, head=(-38, -8, 0))
# wrist folk: watch, jump back from the splashes, then flee up the wrist
FOLK = [(-12.0, -47.6, 15, 13, (-12.5, -19.0)), (-15.5, -46.6, 22, 16, (-16.0, -11.0)), (-4.3, -45.2, -10, 19, (-2.5, -6.0)), (-11.0, -44.2, 10, 14, (-10.0, -4.0)), (-18.0, -44.6, 28, 30, (-18.5, -16.0))]
for i, (x, yy, rz, fj, dest) in enumerate(FOLK):
    c = W.folk(i, f'folk{i}'); c.root.parent = R
    c.at(1, (x, yy, 0.4), rz, 'idle' if i % 2 else 'stand', 'worried' if i % 2 else 'frown', head=(12, 0, 0))
    c.at(fj - 2, None, None, 'stand', 'shock', la=(50, 30), ra=(50, 30), le=40, re=40, lk=35, rk=35, ll=(25, 0), rl=(25, 0), lift=-0.25)
    c.at(fj, (x, yy + 2.0, 1.4), rz, 'scream', 'scream', ll=(-25, 0), rl=(25, 0), lk=50, rk=20, body=(-12, 0, 0))
    c.at(fj + 2, (x, yy + 3.6, 0.4), rz + 20, 'panic_b', 'scream', lk=40, rk=40, lift=-0.25)
    B.run(c, fj + 4, fj + 4 + 22, (x, yy + 4.0, 0.4), (dest[0], dest[1], 0.4), period=6, expr='scream')
    c.at(min(FRAMES + 4, fj + 30), (dest[0], dest[1] + 1.0, 0.4), 170, 'panic_a', 'scream')

# ---- camera: low and close on the red line -> pulls back and up as the lava floods -> low behind Toby looking up the palm
cam = B.cam((0, 0, 0), (0, 1, 0), lens=24)
cam.data.clip_start = 0.2; cam.data.clip_end = 30000
K.cam_hand(cam, H, 1, (-5.0, -56.2, 3.0), (-8.5, -46.5, 1.0), lens=26, focus_h=(TX, -48.6, 1.0), fstop=4.5)
K.cam_hand(cam, H, 12, (-5.4, -56.6, 3.4), (-8.5, -46.0, 0.9), lens=26, focus_h=(TX, -48.4, 1.0), fstop=4.5)
K.cam_hand(cam, H, 24, (-7.0, -56.4, 8.5), (-8.0, -42.0, 0.6), lens=25, focus_h=(TX, -42.0, 1.0), fstop=5.0)
K.cam_hand(cam, H, 31, (-9.0, -55.5, 13.5), (-7.5, -40.0, 0.0), lens=26, focus_h=(TX, -36.0, 1.0), fstop=5.6)
K.cam_hand(cam, H, 37, (-12.0, -50.0, 16.0), (-7.0, -32.0, 0.0), lens=24, focus_h=(TX, -34.0, 1.0), fstop=5.6)
K.cam_hand(cam, H, 46, (-14.0, -38.0, 12.0), (-9.0, -18.0, 1.5), lens=24, focus_h=(-9.0, -24.0, 1.0), fstop=5.0)
K.cam_hand(cam, H, FRAMES, (-9.6, -22.5, 2.0), (-11.0, 240.0, 62.0), lens=24, focus_h=(-11.5, -14.0, 1.6), fstop=5.0)
for cl in CL:
    if (cl.matrix_world.translation - cam.matrix_world.translation).length < 900:
        for o in [cl] + list(cl.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
B.finish()
K.relinear(['LavaDrift'])
B.shake(cam, 37, 55, amp=0.01, freq=6)
B.shake(cam, 12, 17, amp=0.006, freq=8, seed=2)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
