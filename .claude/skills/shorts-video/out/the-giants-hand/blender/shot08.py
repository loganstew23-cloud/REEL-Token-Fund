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
import kit_q2 as K2                                   # continuity with shots 04-06: same red-line paint film, same shacks cleared off the line
K2.red_line(H, thin=True)
K2.clear_line(H)
# hand: steady, then the lurch on "starts to tilt" (f37-40), settling into the slow tilt (CONTRACT 08: z -18 -> -21, x 9 -> 13)
K.hand_keys(H, [(1, -18, 9), (33, -18.5, 9.2), (37, -18.7, 9.4), (40, -19.5, 10.9), (43, -19.4, 10.6), (FRAMES, -21, 13)])
s.frame_set(1)

# ---- lava: waves splash over the line, a lava sheet creeps up the wrist top; the sea boils
SPL = [(12, 6.0, 1.4, 8.0), (13, 1.0, 1.3, 7.5), (15, 9.5, 1.2, 7.0), (16, -4.0, 1.1, 6.5), (18, 3.5, 1.0, 6.0), (23, 7.5, 1.2, 7.0),
       (27, -1.0, 1.0, 6.5), (31, 11.0, 1.1, 6.0), (38, 4.0, 1.3, 8.0), (45, 8.0, 1.2, 7.0)]
for k, (f0, x, sz, rise) in enumerate(SPL):
    W.lava_splash(f'spl{k}', (x, -53.5, -0.3), f0, n=12, spread=(5.0, 2.6), rise=rise, size=sz, dur=9, seed=k + 3, parent=R)
K.recolor('spl', K.hot_lava_mat())
# the sea sits a little lower until the first wave: the line is dry, lava lapping 3 m beyond it; then it surges up to W.LAVA_Z
K.sea_level([(1, W.LAVA_Z - 0.6), (10, W.LAVA_Z - 0.6), (15, W.LAVA_Z + 0.2), (19, W.LAVA_Z)])
# the sea right round the wrist glows molten (boiling), riding just over the crust; it surges with the first wave
K.molten_pool('Molten', (0, -62), 95, [(1, W.LAVA_Z - 0.45), (10, W.LAVA_Z - 0.45), (15, W.LAVA_Z + 0.9), (19, W.LAVA_Z + 0.7)], 1, FRAMES,
              flow=(0.0, 0.5), stretch=(1.0, 0.75))
K.lava_sheet(H, [(1, -56.0), (10, -55.0), (14, -49.6), (18, -48.6), (22, -47.4), (28, -45.6), (34, -43.6), (44, -37.5), (FRAMES, -30.0)])
W.bubbles('bub', (10, -100), n=12, f0=1, f1=FRAMES, r=34, seed=3)

# ---- Toby + wrist folk in the shack cluster on the strip between the line and the shacks (shack21 left, shacks 27/4 at the
#      lava's edge right, shack33 + Toby's shack + laundry behind). feet z 0.4, hand space; rot 0 = facing the lava
K.clear_crowd([(x, y) for x in range(-4, 27, 3) for y in range(-52, 4, 3)], r=2.5)
toby = W.toby(); toby.root.parent = R
TX = 10.3
CAMF = (11.5, -56.5)                                 # camera spot at the start: everyone half-turned to it
def face_cam(x, y, extra=0.0): return math.degrees(math.atan2(CAMF[0] - x, -(CAMF[1] - y))) + extra
r0 = face_cam(TX, -48.4, -8)
toby.at(1, (TX, -48.4, 0.4), r0, 'stand', 'worried', head=(14, 0, 0), la=(5, 8), ra=(5, 8))
toby.at(7, None, None, 'idle', None, head=(18, -6, 0))
toby.at(11, (TX, -48.4, 0.4), r0, 'stand', 'shock', la=(40, 30), ra=(40, 30), le=40, re=40, head=(-4, 0, 0), lift=-0.08)
toby.at(13, (TX, -48.0, 0.4), r0, 'stand', 'scream', la=(110, 30), ra=(110, 30), le=30, re=30, lk=45, rk=45, ll=(30, 0), rl=(30, 0), lift=-0.3, body=(10, 0, 0))
toby.at(15, (TX + 0.2, -45.8, 0.4 + 1.1), r0, 'panic_a', 'scream', ll=(-30, 0), rl=(20, 0), lk=60, rk=30, body=(-14, 0, 0))
toby.at(17, (TX + 0.4, -43.4, 0.4), r0, 'panic_b', 'scream', lk=55, rk=55, ll=(35, 0), rl=(35, 0), lift=-0.3, body=(12, 0, 0))
toby.at(19, None, None, 'stand', 'worried', la=(40, 30), ra=(40, 30), le=30, re=30, lk=15, rk=15, ll=(10, 0), rl=(10, 0))
y = -43.4
for k, f in enumerate(range(22, 35, 3)):          # backs away fast, staring at the lava eating his line
    y += 2.2; st = 1 if k % 2 else -1
    toby.at(f, (TX + 0.15 * k, y, 0.4), r0 + 4 * st, 'stand', 'worried' if k < 3 else 'shock', la=(35, 25), ra=(35, 25), le=35, re=35,
            ll=(st * -20, 0), rl=(st * 20, 0), lk=14, rk=14, head=(10, 5 * st, 0))
toby.at(37, (TX + 0.8, y + 0.4, 0.4), 10, 'stand', 'shock', la=(20, 70), ra=(20, 80), le=10, re=10, body=(0, 0, 14), ll=(0, 18), rl=(0, 8), head=(-5, 20, 0))
toby.at(39, (TX + 1.0, y + 0.9, 0.4), 160, 'panic_a', 'scream', body=(10, 0, -18), lift=-0.1)
B.run(toby, 40, 48, (TX + 1.0, y + 1.2, 0.4), (11.0, -15.6, 0.4), period=4, expr='scream')
toby.at(49, (11.0, -15.0, 0.4), 178, 'stand', 'worried', la=(15, 18), ra=(15, 18), le=20, re=20, lk=25, rk=25, lift=-0.12, head=(-10, 0, 0))
toby.at(51, None, None, 'stand', 'worried', la=(8, 14), ra=(8, 14), le=12, re=12, head=(-34, -10, 0))
toby.at(55, (11.0, -15.0, 0.4), 174, 'stand', 'shock', la=(10, 16), ra=(10, 16), le=14, re=14, head=(-40, -6, 0))
# wrist folk: crowd round Toby, jump back from the splashes, flee up the lane then veer off to the sides (clear of the end view)
FOLK = [(6.4, -48.0, 13, (12.0, -14.0), (2.5, -7.0)), (13.4, -47.6, 16, (13.0, -16.0), (21.0, -6.0)), (7.2, -45.2, 19, (11.5, -18.0), (3.0, -9.5)),
        (12.6, -44.8, 14, (12.8, -20.0), (22.5, -10.5)), (5.4, -50.2, 30, (10.5, -22.0), (1.0, -12.0)), (14.4, -50.6, 21, (13.5, -24.0), (20.0, -9.0))]
for i, (x, yy, fj, mid, dest) in enumerate(FOLK):
    c = W.folk(i, f'folk{i}'); c.root.parent = R; rz = face_cam(x, yy, 18 * (1 if i % 2 else -1))
    c.at(1, (x, yy, 0.4), rz, 'idle' if i % 2 else 'stand', 'worried' if i % 2 else 'frown', head=(12, 0, 0))
    c.at(fj - 2, None, None, 'stand', 'shock', la=(50, 30), ra=(50, 30), le=40, re=40, lk=35, rk=35, ll=(25, 0), rl=(25, 0), lift=-0.25)
    c.at(fj, (x, yy + 2.0, 1.4), rz, 'scream', 'scream', ll=(-25, 0), rl=(25, 0), lk=50, rk=20, body=(-12, 0, 0))
    c.at(fj + 2, (x, yy + 3.6, 0.4), rz + 20, 'panic_b', 'scream', lk=40, rk=40, lift=-0.25)
    B.run(c, fj + 4, fj + 4 + 18, (x, yy + 4.0, 0.4), (mid[0], mid[1], 0.4), period=6, expr='scream')
    B.run(c, fj + 4 + 18 + 1, fj + 4 + 30, (mid[0], mid[1] + 0.5, 0.4), (dest[0], dest[1], 0.4), period=6)
    c.at(fj + 4 + 33, (dest[0], dest[1] + 0.6, 0.4), 175, 'panic_a', 'scream')

# ---- camera: low at the lava's edge among the shacks, on Toby and the line -> cranes up as the lava floods -> follows the run ->
#      low behind Toby, long lens up the x 11 street: the tilted fingertips with tower 37 and the gold towers above the roofs
cam = B.cam((0, 0, 0), (0, 1, 0), lens=24)
cam.data.clip_start = 0.2; cam.data.clip_end = 30000
K.cam_hand(cam, H, 1, (CAMF[0], CAMF[1] - 2.0, 4.2), (8.8, -46.5, 0.4), lens=22, focus_h=(TX, -48.4, 1.0), fstop=4.5)
K.cam_hand(cam, H, 12, (11.2, -58.0, 4.5), (8.8, -46.0, 0.6), lens=22, focus_h=(TX, -48.0, 1.0), fstop=4.5)
K.cam_hand(cam, H, 24, (12.0, -57.0, 8.5), (9.5, -42.0, 0.6), lens=23, focus_h=(TX, -40.0, 1.0), fstop=5.0)
K.cam_hand(cam, H, 31, (12.0, -55.5, 13.5), (9.5, -38.0, 0.0), lens=24, focus_h=(TX, -36.0, 1.0), fstop=5.6)
K.cam_hand(cam, H, 37, (14.0, -50.0, 16.0), (10.0, -30.0, 0.0), lens=24, focus_h=(TX, -34.0, 1.0), fstop=5.6)
K.cam_hand(cam, H, 44, (15.5, -40.0, 10.0), (11.5, -20.0, 1.5), lens=26, focus_h=(11.0, -24.0, 1.0), fstop=5.0)
K.cam_hand(cam, H, 49, (12.6, -23.5, 2.6), (11.5, 60.0, 16.0), lens=28, focus_h=(11.0, -15.0, 1.4), fstop=5.0)
K.cam_hand(cam, H, 52, (12.8, -25.0, 12.0), (15.0, 250.0, 34.0), lens=34, focus_h=(16.0, 250.0, 30.0), fstop=8.0)
K.cam_hand(cam, H, FRAMES, (13.0, -27.0, 26.0), (18.0, 300.0, 38.0), lens=44, focus_h=(18.0, 290.0, 40.0), fstop=8.0)
for cl in CL:
    if (cl.matrix_world.translation - cam.matrix_world.translation).length < 900:
        for o in [cl] + list(cl.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
B.finish()
K.relinear(['LavaDrift'])
# splash blobs that pass within 8 m of the lens fill the frame as yellow balls: drop them (keep the waves crashing over the line)
blobs = [o for o in bpy.data.objects if o.name.startswith('spl')]; drop = set()
for f in range(10, FRAMES + 1):
    s.frame_set(f); cpos = cam.matrix_world.translation
    for o in blobs:
        if o.name not in drop and o.matrix_world.to_scale().x > 0.05 and (o.matrix_world.translation - cpos).length < 8.0: drop.add(o.name)
for n in drop: bpy.data.objects.remove(bpy.data.objects[n])
print('dropped near-lens splash blobs:', len(drop), 'of', len(blobs))
B.shake(cam, 37, 55, amp=0.01, freq=6)
B.shake(cam, 12, 17, amp=0.006, freq=8, seed=2)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
