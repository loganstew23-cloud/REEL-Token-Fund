"""SHOT 16 (47.87-50.54 s): Greg moved the nacho stand closer.   (final image)
usage: /opt/bpy/bin/python shot16.py -- a|b|c|anim|<frame> [pct] [spp]
Next morning. The snack bar now stands on a little tiled island IN the main pool, its counter facing the slide's lip, right
where riders land (the old spot is empty). A kid shoots off the lip and lands face first in the nacho tray (fr 10, "nacho"):
chips burst. He pops up onto the island cheering with a chip in his mouth. Greg stands beside the stand, clipboard under his
arm, thumbs up, proud nods. Me, on the deck behind by the runout, one flip-flop missing, gives a tired thumbs up.
Camera: from over the pool (south-east), push in on the landing, then ease back wide for the final image."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 32; KEYF = dict(a=10, b=18, c=30)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=28, azim=-60)
H = W.park(detail=0.5, kiddie=False, twisty=False)
K.hide_tree(H['snack']['root'])                       # the stand has MOVED: old spot empty
K.island('island', (1.5, 3.0), (8.6, 8.0), top=0.0)    # x -2.8..5.8, y -1.0..7.0, deck height
K.hide_floats_in(-2.8, 5.8, -1.0, 7.0)
S2 = W.snack_bar(loc=(1.5, 3.5, 0), name='Snack2')    # counter front y 5.85, faces the lip (+Y)
T.anim_setup(FRAMES)

# ---- a kid rides the runout, launches off the lip and lands face first in the nacho tray
k = W.kid(1, 'rider')
m = W.SLIDE['marks']
W.ride(k, 1, 5, m['lip'] - 6.5, m['lip'], power=1.0, arms='up')
k.face(1, 'happy')
TRAY = S2['tray'].matrix_world.translation if False else Vector((1.5, 5.4, 1.15))
U = k.U; h = k.h
r0 = Vector(k.root.location); e0 = k.root.rotation_euler.copy()
LANDK = Vector((1.5, TRAY.y + 0.86 * h, 1.15 + 0.16))  # feet-root: head centre over the tray
for f, u in ((6, 0.25), (7, 0.5), (8, 0.72), (9, 0.9), (10, 1.0)):
    p = r0.lerp(LANDK, u) + Vector((0, 0, 0.9 * 4 * u * (1 - u)))
    k.root.location = p
    k.root.rotation_euler = (e0.x + (rad(90) - e0.x) * u, e0.y * (1 - u), e0.z * (1 - u))      # tips over into a dive
    k.pose(la=(0, 165 - 40 * u), ra=(0, 165 - 40 * u), le=5, re=5, ll=(0, 10), rl=(0, 10), head=(-20 * u, 0, 0)); k.key(f)
k.face(7, 'open')
k.root.location = LANDK; k.root.rotation_euler = (rad(90), 0, 0)
k.pose(la=(0, 100), ra=(0, 96), le=25, re=25, ll=(60, 8), rl=(66, 8), lk=20, rk=10, head=(10, 0, 0)); k.key(12)
k.key(14)
# pops up onto the island, cheering, chip in mouth
STAND = Vector((1.7, 6.55, 0))
k.at(16, STAND + Vector((0, 0, 0.25)), -156, 'cheer', 'grin', lift=0.0)
k.at(18, STAND, -156, 'cheer', None, lift=-0.04)
for i, f in enumerate(range(20, FRAMES + 1, 3)):
    k.at(f, STAND + Vector((0, 0, 0.12 if i % 2 == 0 else 0)), -156 + 8 * (-1) ** i, 'cheer', None,
         la=(20, 150 + 10 * (-1) ** i), ra=(20, 160 - 10 * (-1) ** i))
mc = T.tri_obj('mouthchip', [(-0.07, 0, 0), (0.07, 0, 0), (0, 0, 0.12)], [(0, 1, 2)], B.mat('Chip', '#f6c445', rough=0.6), None, solid=0.012)
mc.parent = k.head; mc.location = (0.0, -k.hr - 0.01, k.hh * 0.32); mc.rotation_euler = (rad(100), 0, rad(-15))
B.show(mc, 1, False); B.show(mc, 15, True)
K.chip_burst(S2['tray'], 10, n=10, up=1.5, spread=1.0, life=9)

# ---- Greg beside the stand: clipboard under his arm, thumbs up, proud nods
g = W.greg(); cb = W.clipboard('cb'); W.hold(g, cb, 'L', (0, -0.05, -0.8), (rad(-80), 0, rad(90)))
GP = Vector((4.5, 6.45, 0))
UNDER = dict(la=(8, 18), le=25)
g.at(1, GP, -145, 'stand', 'smile', **UNDER, ra=(5, 8), re=10, head=(0, 10, 0))
g.at(8, GP, -145, 'stand', None, **UNDER, ra=(5, 8), re=10, head=(-8, 25, 0))                 # watches the kid fly
g.at(12, GP, -145, 'stand', 'grin', **UNDER, ra=(5, 8), re=10, head=(8, 40, 0))
g.at(16, GP, -147, 'stand', None, **UNDER, ra=(40, 10), re=60, head=(0, 10, 0))
g.at(19, GP, -148, 'stand', 'smirk', **UNDER, ra=(78, 12), re=88, head=(-6, 0, 0), body=(-4, 0, 0))   # thumbs up
for i, f in enumerate(range(21, FRAMES + 1, 3)):
    g.at(f, GP, -148, 'stand', None, **UNDER, ra=(78, 12), re=88, head=((10 if i % 2 == 0 else -4), 0, 0), body=(-4, 0, 0))
g.face(26, 'grin')

# ---- me at the island's corner (camera can't see the deck from here): tired thumbs up, one flip-flop missing
h = W.hero(); K.lose_right_flipflop(h)
MP = Vector((-0.9, 6.55, 0))
h.at(1, MP, -162, 'tired', 'tired')
h.at(14, MP, -162, 'tired', None, head=(20, 0, 8))
h.at(18, MP, -162, 'tired', 'flat', ra=(60, 10), re=80, head=(12, 0, 6))
h.at(21, MP, -162, 'tired', None, ra=(70, 12), re=92, head=(10, 0, 4))
h.at(FRAMES, MP, -162, 'tired', None, ra=(68, 12), re=90, head=(12, 0, 6))
for sd in ('R',):                  # thumb: a small skin block on the fist
    th = B.rbox(f'hero.thumb{sd}', (0.25 * h.U, 0.25 * h.U, 0.45 * h.U), (0, -0.1 * h.U, -1.05 * h.U), B.mat('skin#f0c9a0', '#f0c9a0'), h.el[sd], 0.06 * h.U)
for c, sd in ((g, 'R'),):
    B.rbox(f'{c.name}.thumb{sd}', (0.25 * c.U, 0.25 * c.U, 0.45 * c.U), (0, -0.1 * c.U, -1.05 * c.U), B.mat('skin#e8b98c', '#e8b98c'), c.el[sd], 0.06 * c.U)

W.extras([('guest', 1, (-9.6, 8.8, 0), 160, 'clap_a|clap_b', 'grin'), ('kid', 6, (-8.6, 10.6, 0), 150, 'cheer|stand', 'grin'),
          ('kid', 2, (7.4, 12.8, 0), 120, 'cheer|idle', 'happy')], 1, FRAMES)

# ---- camera: over the pool, push in on the landing, ease back wide for the final image
# (camera stays below the loop's tube: at y > 13 the loop runs at x ~ -1.5..0, z >= 4.2)
cam = B.cam((-1.0, 13.6, 3.9), (1.6, 5.5, 1.2), lens=24, focus=9.5, fstop=6)
T.cam_key(cam, 1, Vector((-1.0, 13.6, 3.9)), Vector((1.4, 5.8, 1.4)), lens=24, focus=9.0, fstop=6)
T.cam_key(cam, 11, Vector((-0.9, 12.8, 4.0)), Vector((1.5, 5.4, 1.2)), lens=26, focus=8.0)
T.cam_key(cam, 20, Vector((-1.1, 12.6, 4.3)), Vector((1.4, 5.4, 1.3)), lens=25, focus=8.0)
T.cam_key(cam, FRAMES, Vector((-2.4, 12.4, 6.0)), Vector((1.4, 4.9, 1.4)), lens=22, focus=9.8)

B.finish()
K.relinear()
B.shake(cam, 10, 13, amp=0.008, freq=8)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
