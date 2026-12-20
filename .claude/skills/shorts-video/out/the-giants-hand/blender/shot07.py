"""SHOT 07 (22.50-27.76 s, 63 f): Then the rich build solid gold tower 37 and cheer, "Our gold weighs less than your worrying!"
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
Middle fingertip, dusk. Hand z -18, tilt 9 (CONTRACT). f1-27 ("the rich build solid gold tower thirty-seven"): a yellow tower
crane lowers the LAST gold block (with the gold cap) onto tower 37; the '37' on its -Y face reads the whole time; the rich watch
from the plaza, pointing up, holding their breath; the block swings a little and lands with a thud (f27, gold dust puff, camera
bump). f28-37 ("and cheer"): they crouch, jump, cheer, gold confetti bursts off the tower top. f38-63 (the quote): two bottles of
champagne pop (corks + foam), confetti rains over the plaza, the rich bounce and chant (mouths yelling), the Mayor laughs and
cheers on his gold balcony. Camera: low behind the crowd looking up at the crane, then orbits right and comes down to the
cheering crowd with tower 37 behind them."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 63; KEYF = dict(a=1, b=27, c=50)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.lava_sky(); W.no_cirrus()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); W.giant(); CL = W.smoke_clouds(centre=(0, -400, 0))
H = W.hand(crowd_n=320)
R = H['root']
K.hand_keys(H, [(1, -18, 9), (FRAMES, -18, 9)])
s.frame_set(1)

# ---- tower 37 in two pieces + the crane
TW = K.tower37_split(H)
CR = K.crane(H, base=(37.0, 312.0), top_z=92.0, hook_x=22.0)
REST = TW['top_rest_z']
K.lower_block(CR, TW, [(1, REST + 25, -2.0), (9, REST + 15, 2.5), (17, REST + 6.5, -1.5), (23, REST + 1.6, 0.6),
                       (27, REST, 0.0), (29, REST + 0.25, 0.0), (31, REST, 0.0), (FRAMES, REST, 0.0)])
# gold dust puff where the block lands
Mdust = B.mat('GoldDust', '#ffe39a', rough=0.6, emit=0.6)
rr = random.Random(4)
for i in range(18):
    a = i / 18 * 2 * math.pi; x, y = 22 + math.cos(a) * 6.2, 312 + math.sin(a) * 6.2
    p = T.sphere(f'dust{i}', 1.0, (x, y, 44.6), Mdust, seg=10, ring=6); p.parent = R
    p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=26); p.keyframe_insert('location', frame=26)
    p.scale = (1.1,) * 3; p.keyframe_insert('scale', frame=28)
    p.location = (22 + math.cos(a) * 10.5, 312 + math.sin(a) * 10.5, 45.6 + rr.uniform(0, 1.5)); p.scale = (0.001,) * 3
    p.keyframe_insert('location', frame=35); p.keyframe_insert('scale', frame=35)

# ---- the rich on the plaza in front of the Mayor's house (feet z 0.4, hand space). rot 180 = facing the tower (+Y)
SPOTS = [(15.0, 265.0), (19.5, 262.5), (23.0, 268.0), (12.5, 260.0), (18.0, 271.5), (25.5, 262.0), (13.5, 269.5), (21.0, 258.0)]
K.clear_crowd([(x, y) for x, y in SPOTS] + [(22, 312), (37, 312), (22, 300), (22, 290)], r=5.0)
K.clear_crowd([(22, 312)], r=14.0)
for o in K.crowd_objs():            # nobody inside the Mayor's house / on the tower's plinth / in the crane footing
    if 280 < o.location.y < 300 and 10 < o.location.x < 34: bpy.data.objects.remove(o)
# two tip palms stood right in the camera's path: moved to the finger's edges (same palms, 6-9 m over)
bpy.data.objects['tippalm2_2'].location = (9.0, 276.5, 0.4)
bpy.data.objects['tippalm2_1'].location = (35.0, 274.0, 0.4)
SPOTS += [(10.5, 264.5), (16.5, 275.5), (26.5, 270.5), (28.5, 265.5), (11.5, 274.5), (21.5, 276.0), (24.5, 274.0), (29.5, 275.0)]
K.clear_crowd(SPOTS, r=3.0)
rich = []
for i, (x, y) in enumerate(SPOTS):
    c = (W.rich(i, f'rich{i}') if i < 6 else K.rich_extra(i - 6, f'richx{i}')); c.root.parent = R; rich.append(c)
bottles = [K.champagne('bottle0', rich[0], 'R'), K.champagne('bottle1', rich[2], 'R'), K.champagne('bottle2', rich[7], 'L')]
mayor = W.mayor(); mayor.root.parent = R

look_up = dict(head=(-28, 0, 0))
for i, c in enumerate(rich):
    x, y = SPOTS[i]; rz_w = 180 + (x - 20) * 2.5          # watching the tower, slightly fanned
    rz_c = math.degrees(math.atan2(23.5 - x, -(254.0 - y))) + (6 if i % 2 else -6)   # cheer straight at the camera (its spot at c)
    ph = i % 3
    # f1-24 watch: point up / hands together / hold breath
    if i in (1, 4): c.at(1, (x, y, 0.4), rz_w, 'point', 'open', ra=(150, 5), head=(-30, 0, 0))
    elif i in (0, 2, 7): c.at(1, (x, y, 0.4), rz_w, 'hold', 'smile', head=(-26, 0, 0))
    else: c.at(1, (x, y, 0.4), rz_w, 'clap_a', 'open', head=(-28, 0, 0))
    c.at(9 + ph, None, None, 'point' if i in (1, 4) else 'hold' if i in (0, 2, 7) else 'clap_b', None,
         ra=(140, 8) if i in (1, 4) else (40, 5), head=(-33, 6 * (ph - 1), 0))
    c.at(20 + ph, None, None, 'hold' if i in (0, 2, 7) else 'clap_a', 'open', head=(-36, 0, 0), lift=0.0)
    c.at(26, None, None, 'hold' if i in (0, 2, 7) else 'clap_a', None, head=(-36, 0, 0))
    # f28-37 landing -> crouch -> jump cheer
    c.at(30, (x, y, 0.4), rz_w + (rz_c - rz_w) * 0.4, 'hold', 'happy', lk=50, rk=50, ll=(35, 0), rl=(35, 0), lift=-0.35, body=(18, 0, 0))
    c.at(33, (x, y, 0.4 + 0.9), rz_c, 'cheer', 'grin', lift=0.1, ll=(-10, 4), rl=(20, 4), lk=30, rk=60)
    c.at(36, (x, y, 0.4), rz_c, 'cheer', 'yell', lk=25, rk=25, ll=(20, 0), rl=(20, 0), lift=-0.15)
    # f38-63 chant: bounce + yell / grin, arms pumping
    f = 38 + ph; k = 0
    while f <= FRAMES + 3:
        up = k % 2 == 0
        pose = 'cheer' if (k + i) % 3 else ('clap_a' if up else 'clap_b')
        if i in (0, 2, 7): pose = 'cheer'
        c.at(f, (x, y, 0.4 + (0.45 if up else 0.0)), rz_c + (8 if up else -8), pose, 'yell' if up else 'grin',
             head=(-14 if up else -4, 10 * (1 if up else -1), 0), lift=0.06 if up else -0.08, lk=10 if up else 30, rk=10 if up else 30)
        f += 3; k += 1

# ---- the Mayor on his gold balcony, facing -Y down the hand: hands on belly, then cheers and laughs
bal = H['balcony']
mayor.at(1, (bal.x, bal.y, bal.z), 0, 'hold', 'smile', la=(30, 10), ra=(30, 10), le=80, re=80, head=(-20, 20, 0))
mayor.at(14, None, None, 'hold', 'smile', la=(30, 10), ra=(30, 10), le=80, re=80, head=(-24, 25, 0))
mayor.at(27, None, None, 'hold', 'open', la=(30, 10), ra=(30, 10), le=80, re=80, head=(-30, 30, 0))
mayor.at(31, None, None, 'cheer', 'grin', lift=0.1)
for k, f in enumerate(range(34, FRAMES + 4, 4)):
    mayor.at(f, None, None, 'cheer' if k % 2 else 'scream', 'happy' if k % 2 else 'yell', body=(-12 if k % 2 else -4, 0, 0), head=(-18, 8 * (1 if k % 2 else -1), 0), lift=0.06 * (k % 2))

# ---- champagne pops + confetti
B.finish()
for k, (b, c, f) in enumerate(((bottles[0], rich[0], 38), (bottles[1], rich[2], 41), (bottles[2], rich[7], 44))):
    K.pop(f'pop{k}', b, f, seed=k + 1, up=3.5, n=12)
K.confetti('confT', (22, 312, 53.5), 29, FRAMES, n=190, box=(70, 70, 22), fall=1.25, parent=R, seed=5, size=1.1)
K.confetti('confP', (23, 264, 2.5), 34, FRAMES, n=150, box=(24, 22, 16), fall=0.42, parent=R, seed=8, size=0.4)

# ---- camera: low behind the crowd looking up at the crane -> orbit right + down onto the cheering crowd, tower behind
cam = B.cam((0, 0, 0), (0, 1, 0), lens=20)
cam.data.clip_start = 0.3; cam.data.clip_end = 30000
K.cam_hand(cam, H, 1, (11.0, 251.0, 2.6), (22.0, 312.0, 33.0), lens=18, focus_h=(22, 300, 40), fstop=5.6)
K.cam_hand(cam, H, 16, (12.0, 251.5, 3.4), (22.5, 312.0, 38.0), lens=18, focus_h=(22, 306, 44), fstop=5.6)
K.cam_hand(cam, H, 28, (13.5, 252.5, 4.2), (22.0, 312.0, 36.0), lens=19, focus_h=(22, 306, 44), fstop=5.6)
K.cam_hand(cam, H, 40, (22.0, 252.0, 3.6), (21.0, 298.0, 22.0), lens=20, focus_h=(18, 265, 1.5), fstop=5.0)
K.cam_hand(cam, H, FRAMES, (25.0, 256.0, 2.2), (18.5, 291.0, 18.0), lens=20, focus_h=(18, 265, 1.5), fstop=5.0)
for cl in CL:                         # a smoke cloud hung right over the tower as a big flat blob: drop clouds near this camera
    if (cl.matrix_world.translation - cam.matrix_world.translation).length < 1100:
        for o in [cl] + list(cl.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
B.finish()
K.relinear(['LavaDrift'])
B.shake(cam, 26, 31, amp=0.012, freq=7)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
