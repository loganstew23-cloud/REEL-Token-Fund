"""SHOT 17 (53.68-56.58 s): The next morning, the rich threw a party to thank the captain.
usage: /opt/bpy/bin/python shot17.py -- a|b|c|anim|<frame> [pct] [spp]
Morning sun deck party (low warm sun, long shadows): confetti rains, balloons bob, the rich clap and cheer around the pool;
the camera swoops in over the rail and across the pool to the little stage where the CAPTAIN waves, bows ("party") and lifts a gold
trophy ("thank the captain"). Cut (marker f27) low to the floor at the edge of the deck: a hatch lid flips open and LOUIS's sooty
head rises out of it, watching the party; he turns to camera with a flat, unimpressed face while focus racks from the party to him.
Voice: "The next morning" 0.16-0.86 s, "the rich threw a party" ~1.0-1.75 s, "to thank the captain" ~1.85-2.72 s."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, random
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=6, b=22, c=34)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=15, azim=-18, energy=3.3, top='#5f9fdc', mid='#f3c9a4', horizon='#ffe2bd', amb=0.95)
sun.data.color = (1.0, 0.84, 0.66)
oc = W.ocean(1, FRAMES, z=-80, wake_foam=False, rep=10, res=8)
H = W.sun_deck(night=False)
B.clouds(centre=(0, 0, -80), n=10, r=(500, 1500), z=(120, 260), size=(50, 90), seed=7)

# ---- stage + captain + trophy
st = K.stage('Stage', (0, 9.6))
cap = W.captain()
tro = K.trophy('Trophy', cap.el['R'], (0, -0.02, -0.98 * cap.U), (math.pi, 0, 0), s=1.8)
CP = (0, 9.6, st.z)
K.gkey(cap, 1, CP, 0, 'wave_a', 'smile', la=(0, 6))
K.gkey(cap, 4, CP, 0, 'wave_b', None, la=(0, 6))
K.gkey(cap, 7, CP, 0, 'wave_a', None, la=(0, 6))
K.gkey(cap, 10, CP, 0, 'wave_b', None, la=(0, 6))
K.gkey(cap, 13, CP, 0, 'wave_a', 'grin', la=(0, 6))
K.gkey(cap, 15, CP, 0, 'stand', None, ra=(40, 10), re=80, la=(10, 10), body=(-4, 0, 0))                    # gather (anticipation)
K.gkey(cap, 18, CP, 0, 'bow', 'happy', body=(40, 0, 0), la=(-10, 8), ra=(55, -25), re=95)                  # deep bow ("party")
K.gkey(cap, 20, CP, 0, 'bow', None, body=(36, 0, 0), la=(-10, 8), ra=(55, -25), re=95)
K.gkey(cap, 22, CP, 0, 'stand', 'grin', ra=(120, 10), re=40, la=(20, 30), body=(-6, 0, 0), head=(-6, 0, 0))
K.gkey(cap, 24, CP, 0, 'stand', None, ra=(178, 6), re=4, la=(60, 60), le=20, body=(-10, 0, 0), head=(-14, 0, 0), lift=0.06)   # trophy up!
K.gkey(cap, 26, CP, 0, 'stand', None, ra=(172, 6), re=10, la=(55, 60), le=25, body=(-8, 0, 0), head=(-12, 0, 0))
K.gkey(cap, 29, CP, 0, 'stand', None, ra=(178, 4), re=2, la=(70, 60), le=20, body=(-10, 0, 0), head=(-14, 0, 0), lift=0.05)
K.gkey(cap, 32, CP, 0, 'stand', None, ra=(170, 6), re=12, la=(60, 60), le=25, body=(-8, 0, 0), head=(-12, 0, 0))
K.gkey(cap, 35, CP, 0, 'stand', None, ra=(178, 4), re=2, la=(70, 60), le=20, body=(-10, 0, 0), head=(-14, 0, 0), lift=0.04)
K.glint('tGlint', (-0.55, 9.3, 3.55), 25, size=0.45)

W.extras([('rich', 0, (-12.5, 0.5, 0), 126, 'stand', 'clap_a|clap_b', 'happy'), ('rich', 1, (-13, 4.5, 0), 111, 'stand', 'cheer|clap_a', 'grin'), ('rich', 2, (-11.5, 8.5, 0), 95, 'stand', 'wave_a|wave_b', 'smile'), ('rich', 3, (12.5, 1.0, 0), -125, 'stand', 'clap_a|clap_b', 'happy'), ('rich', 4, (13, 5, 0), -109, 'stand', 'cheer|clap_a', 'grin'), ('rich', 5, (12, 9, 0), -93, 'stand', 'wave_a|wave_b', 'smile'), ('rich', 0, (-5, -6.2, 0), 162, 'stand', 'clap_a|clap_b', 'happy'), ('rich', 1, (-2, -6.5, 0), 173, 'stand', 'cheer|clap_a', 'grin'), ('rich', 2, (5.5, -6.0, 0), -161, 'stand', 'wave_a|wave_b', 'smile'), ('rich', 3, (8, -5.6, 0), -152, 'stand', 'clap_a|clap_b', 'happy'), ('rich', 4, (-8, 10.5, 0), 84, 'stand', 'cheer|clap_a', 'grin'), ('rich', 5, (7, 11, 0), -79, 'stand', 'wave_a|wave_b', 'smile'), ('rich', 0, (-13.5, -4.5, 0), 136, 'stand', 'clap_a|clap_b', 'happy'), ('rich', 1, (13.5, -4, 0), -135, 'stand', 'cheer|clap_a', 'grin')], 1, FRAMES)   # more people (user 2026-12-14): a packed party
# ---- the rich: clapping, cheering, facing the stage
crowd = [(0, (-6.5, 7.0), 112, 'clap'), (1, (9.5, 3.0), 235, 'cheer'), (2, (-10.0, 3.5), 121, 'clap'),
         (3, (10.5, 6.8), 255, 'clap'), (4, (-9.5, -1.0), 138, 'cheer'), (5, (9.4, -1.5), 218, 'clap')]
for i, (x, y), rz, act in crowd:
    r = W.rich(i); ph = i % 2
    for f in range(1, FRAMES + 2, 2):
        k = (f // 2 + ph) % 2
        if act == 'clap':
            K.gkey(r, f, (x, y, 0), rz, 'clap_a' if k else 'clap_b', ('happy' if f == 1 else None), head=(-8, 0, 0))
        else:
            K.gkey(r, f, (x, y, 0), rz, 'cheer', ('grin' if f == 1 else None), lift=0.0,
                   la=(20, 150 + 12 * k), ra=(20, 150 + 12 * (1 - k)), le=10 + 20 * k, re=10 + 20 * (1 - k), body=(-4 * k, 0, 3 * (k - 0.5)))
# floatie in the pool + drinks on the bar
W.floatie('PartyRing', (-3.5, 1.8, H['pool_z'] + 0.05), '#ff6fa5', None)
W.floatie('PartyRing2', (4.0, -0.5, H['pool_z'] + 0.05), '#ffd166', None)
for i, x in enumerate((10.0, 11.4, 13.2)): W.drink(f'bdrink{i}', (x, 8.6, 1.21))

# ---- balloons, confetti
cols = ['#ff4d6d', '#ffd166', '#4cc9f0', '#f72585', '#06d6a0', '#ffffff', '#9b5de5']
k = 0
for (bx, by, bz) in ((-2.9, 8.4, st.z), (2.9, 8.4, st.z), (-16, -14, 1.25), (16, -14, 1.25), (-8, -14, 1.25), (8, -14, 1.25), (-12.5, 9.2, 1.17), (14.5, 9.2, 1.17)):
    for j in range(3):
        K.balloon(f'bal{k}', (bx + (j - 1) * 0.12, by, bz), cols[k % len(cols)], 1, FRAMES, seed=k, string=1.3 + 0.35 * j); k += 1
K.confetti(170, (-11, 11), (-8, 11), (8.5, 0.02), 2, FRAMES, seed=3)

# ---- Louis's hatch at the deck edge: lid flips open at f27, his sooty head rises, watches, turns to camera, flat face
HC = (-5.6, -11.3); HS = (1.1, 1.1)
floor0 = bpy.data.objects['DFloor0']
K.cut_hole(floor0, HC, HS, depth=3.0, name='Hatch')
K.frame_rim(HC, HS, B.mat('HatchRim', '#8d9196', rough=0.45, metal=0.6), 'HatchRim')
lid = B.empty('HatchLid', (HC[0] + HS[0] / 2 + 0.09, HC[1], 0.04))         # hinged on the far (+X) edge: flips open away from the camera
T.box('HatchLidPlate', (HS[0] + 0.1, HS[1] + 0.1, 0.06), (-(HS[0] + 0.1) / 2, 0, 0.0), B.mat('HatchLidM', '#9aa0a8', rough=0.45, metal=0.5)).parent = lid
for i in range(4):
    T.sphere(f'LidRivet{i}', 0.03, (-0.1 - (i % 2) * (HS[0] - 0.1), (i // 2 - 0.5) * (HS[1] - 0.1), 0.04), B.mat('DuctRivet', '#6e6258'), seg=8, ring=6).parent = lid
for f, a in ((1, 0), (26, 0), (27, 60), (28, 150), (29, 178), (30, 172)):
    lid.rotation_euler = (0, rad(a), 0); lid.keyframe_insert('rotation_euler', frame=f)
L = W.louis()
LZ = -1.3
L.at(1, (HC[0], HC[1], LZ - 0.9), 180, 'stand', 'flat')
L.at(26, (HC[0], HC[1], LZ - 0.9), 180, 'stand', None)
L.at(28, (HC[0], HC[1], LZ - 0.2), 180, 'stand', None, head=(-8, 10, 0))
L.at(29, (HC[0], HC[1], LZ + 0.04), 180, 'stand', None, head=(-10, 12, 0))
L.at(30, (HC[0], HC[1], LZ), 180, 'stand', None, head=(-8, 10, 0))
L.at(31, (HC[0], HC[1], LZ), 186, 'stand', None, head=(-6, 8, 0))
L.at(33, (HC[0], HC[1], LZ), 258, 'stand', 'flat', head=(-4, 58, 0))
L.at(35, (HC[0], HC[1], LZ), 262, 'stand', None, head=(-3, 62, 2))

# ---- cameras: swoop over the rail and the pool to the stage; cut to the floor-level hatch
T.anim_setup(FRAMES)
cam1 = B.cam((5, -24, 7), (0, 2, 1.5), lens=22); cam1.name = 'CamParty'
T.cam_key(cam1, 1, Vector((6.0, -25, 7.5)), Vector((0, 3, 1.2)), lens=21)
T.cam_key(cam1, 9, Vector((3.4, -15.2, 3.4)), Vector((0, 5, 1.5)), lens=22)
T.cam_key(cam1, 18, Vector((1.3, -3.6, 2.1)), Vector((0, 9.6, 2.0)), lens=26, focus=Vector((0, 9.2, 2.2)), fstop=5)
T.cam_key(cam1, 26, Vector((0.5, 1.6, 1.9)), Vector((0, 9.6, 2.4)), lens=30, focus=Vector((0, 9.2, 2.4)), fstop=5)
cam2 = B.cam((-6.6, -12.95, 0.45), (-4, 9, 1.4), lens=24, focus=20.0, fstop=2.8); cam2.name = 'CamHatch'
T.cam_key(cam2, 27, Vector((-6.8, -13.3, 0.42)), Vector((-3.0, 9.0, 1.7)), lens=24, focus=20.0, fstop=2.8)
T.cam_key(cam2, 29, Vector((-6.75, -13.2, 0.44)), Vector((-3.6, 4.0, 1.2)), lens=24, focus=14.0)
T.cam_key(cam2, 31, Vector((-6.7, -13.1, 0.45)), Vector((-4.6, -8.2, 0.55)), lens=25, focus=4.0)
T.cam_key(cam2, 33, Vector((-6.62, -13.0, 0.46)), Vector((-4.75, -8.5, 0.45)), lens=27, focus=1.95)
T.cam_key(cam2, 35, Vector((-6.55, -12.9, 0.46)), Vector((-4.85, -8.7, 0.42)), lens=28, focus=1.85)
K.cuts([(1, cam1), (27, cam2)])
B.finish()
B.shake(cam1, 1, 26, amp=0.004, freq=3)

DD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    K.markers_for_anim(); T.render_anim(os.path.join(DD, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f); K.cam_at(s, f)
    out = os.path.join(DD, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
