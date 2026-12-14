"""SHOT 10 (32.73-36.86 s): They float in pools, sip cold drinks, and they've never even seen a shark.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]
Sun deck, bright, slow and lazy. fr 1-15 a rich woman in a sun hat drifts on a pink ring in the turquoise pool, eyes shut, smug.
fr 15-29 the top-hat man reclines on a GOLD lounger and sips an icy drink through a straw (slow, satisfied).
fr 29-50 a rich guy at the glass rail laughs with his back to the open sea while far behind and below him a huge shark fin
cuts across the water - nobody looks. The camera glides past them all."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=48, azim=-25, energy=3.4)
oc = W.ocean(1, FRAMES, z=-80, wake_foam=False, flow=1.2)
H = W.sun_deck(night=False)
B.clouds(centre=(0, -400, -40), n=8, r=(300, 1200), z=(60, 200), size=(40, 80), seed=8)
T.anim_setup(FRAMES)
PZ = H['pool_z']

# woman floating on the pink ring (slow drift + bob + spin)
ring = W.floatie('Ring', (-2.5, 1.6, PZ + 0.05), '#ff6fa5')
woman = W.rich(1, 'floater')
for f, (x, y, rz) in ((1, (-2.6, 1.5, 20)), (25, (-1.6, 1.9, 45)), (FRAMES, (-0.7, 2.2, 70))):
    for df, bob in ((0, 0.0),):
        ring.location = (x, y, PZ + 0.05); ring.rotation_euler = (0, 0, rad(rz)); ring.keyframe_insert('location', frame=f); ring.keyframe_insert('rotation_euler', frame=f)
        woman.sit_at((x, y, PZ + 0.2), rz, 'lounge', f=f, la=(-20, 70), ra=(-20, 70), le=30, re=30, head=(30, 0, 0))
for f in range(5, FRAMES, 10):
    ring.location.z = PZ + 0.1; ring.keyframe_insert('location', index=2, frame=f)
woman.face(1, 'happy'); woman.face(30, 'smirk')
# top-hat man sips on a gold lounger (x = -2 in W.sun_deck), cold drink in hand
GX = -2.0
man = W.rich(0, 'tophat'); dr = K.drink_in(man, col='#ff9f43')
LOUNGE = dict(la=(-10, 50), le=120, ll=(38, 8), rl=(42, 8), lk=4, rk=12)
man.sit_at((GX, -8.8 - 0.2, 0.55), 0, 'lounge', f=1, expr='smirk', ra=(20, 30), re=90, **LOUNGE)
man.sit_at((GX, -9.0, 0.55), 0, 'lounge', f=14, ra=(25, 25), re=95, **LOUNGE)
man.sit_at((GX, -9.0, 0.55), 0, 'lounge', f=19, ra=(62, -32), re=122, head=(10, 0, 0), **LOUNGE)       # glass up to the lips
man.set_face('smirk', 'eyes_shut', None, f=19)
man.sit_at((GX, -9.0, 0.55), 0, 'lounge', f=25, ra=(64, -32), re=124, head=(6, 0, 0), **LOUNGE)
man.sit_at((GX, -9.0, 0.55), 0, 'lounge', f=30, ra=(30, 25), re=95, head=(18, 0, 0), **LOUNGE)
man.face(29, 'happy')
man.sit_at((GX, -9.0, 0.55), 0, 'lounge', f=FRAMES, ra=(28, 25), re=95, head=(20, 0, 0), **LOUNGE)
# rich guy at the rail: back to the sea, laughing big (bouncing), drink in hand; the shark fin cuts the sea behind him
guy = W.rich(2, 'laugher'); K.drink_in(guy, col='#7ad3ff')
GP = (-8.0, -12.9, 0)
for j, f in enumerate(range(1, FRAMES + 1, 3)):
    up = j % 2
    guy.at(f, GP, 180 + (4 if up else -3), 'stand', None, la=(40 if up else 30, 30), le=95 if up else 80, ra=(55, -10), re=110,
           head=(-22 if up else -14, 0, 4 if up else -4), body=(-10 if up else -4, 0, 0), lift=0.04 if up else 0.0)
guy.face(1, 'grin'); guy.face(26, 'happy'); guy.face(38, 'grin')
pal = W.rich(5, 'pal'); pal.at(1, (-10.2, -11.8, 0), 220, 'stand', 'grin', la=(0, 8), ra=(55, -10), re=110)
K.drink_in(pal, col='#ffd166')
for f in range(1, FRAMES + 1, 4):
    pal.at(f, (-10.2, -11.8, 0), 220, 'stand', None, la=(0, 8), ra=(55, -10), re=110, head=(-16 if (f // 4) % 2 else -8, 0, 0), lift=0.03 if (f // 4) % 2 else 0)
# the megalodon: only its dorsal fin above the sea (z -80), sliding across behind the laughing guy
L = 220.0
sh = W.shark('Meg', L, (-200, -600, -80 - 0.12 * L), rot_z=-90)
sh['root'].keyframe_insert('location', frame=1); sh['root'].location.x = -40; sh['root'].keyframe_insert('location', frame=FRAMES)
for fc in B._fcurves(sh['root'].animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
W.swim(sh, 1, FRAMES, period=24, amp=6)
# a white V of foam trailing the fin
Mf = B.mat('FinFoam', '#f4fbff', rough=0.6)
foam = T.tri_obj('FinFoam', [(0, 0, 0), (70, -14, 0), (70, 14, 0)], [(0, 1, 2)], Mf); foam.location = (-200 - 0.05 * L, -600, -79.4)
foam.keyframe_insert('location', frame=1); foam.location.x = -40 - 0.05 * L; foam.keyframe_insert('location', frame=FRAMES)

# ---- camera: glide past the pool float -> the gold lounger sip -> round to the laughing guy, the fin far behind him
cam = B.cam((-6.5, -4.0, 1.3), (-2.4, 1.6, 0.4), lens=26)
T.cam_key(cam, 1, Vector((-6.8, -4.2, 1.5)), Vector((-2.5, 1.5, 0.5)), lens=26, focus=7.2, fstop=5.0)
T.cam_key(cam, 13, Vector((-4.6, -6.6, 1.3)), Vector((-2.0, 0.0, 0.6)), lens=26, focus=6.0, fstop=5.0)
T.cam_key(cam, 24, Vector((-2.6, -12.6, 1.15)), Vector((-2.0, -8.9, 0.95)), lens=30, focus=3.7, fstop=4.5)
T.cam_key(cam, 33, Vector((-5.6, -9.9, 1.6)), Vector((-8.0, -13.4, 1.4)), lens=26, focus=4.2, fstop=5.0)
T.cam_key(cam, FRAMES, Vector((-6.9, -8.9, 2.1)), Vector((-8.2, -13.6, 1.4)), lens=26, focus=4.0, fstop=5.0)
B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
