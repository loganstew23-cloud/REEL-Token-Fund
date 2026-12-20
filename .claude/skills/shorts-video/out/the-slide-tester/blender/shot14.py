"""SHOT 14 (41.07-45.29 s): Greg walks over, looks at me, looks at the slide, and writes something down.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
At the snack bar. Me lies face down across the counter, head in the nacho tray, a chip stuck in my hair, legs dangling.
Greg (clipboard in his LEFT hand) walks in from the left of frame (fr 1-14), stops next to me, bends to look down at me
(fr 16-24), turns round and cranes his head way up at the big slide behind the camera (fr 26-34), turns back, lifts the
clipboard and writes with a pen, deadpan (fr 38-51). The vendor peeks from the serving window. My foot twitches.
Camera: medium two-shot from the pool side (north-west), slow push in, a small crane up while Greg looks up."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=10, b=21, c=44)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False)
SN = H['snack']
SN['tray'].location.y = 1.75
vspot = K.snack_open(SN)
K.crumbs(SN)
T.anim_setup(FRAMES)
# the main tray's chips are gone (they burst in shot 13): squashed cheese only
for o in SN['tray'].children:
    if o.name.startswith(SN['tray'].name + '_c') and not o.name.endswith('_ch'): o.hide_render = True
ch = bpy.data.objects[SN['tray'].name + '_ch']; ch.scale = (ch.scale.x * 1.6, ch.scale.y * 1.5, ch.scale.z * 0.5)

# ---- me: face down on the counter (same pose shot 13 ends on), chip in my hair, a foot twitch
h = W.hero(); K.lose_right_flipflop(h); K.head_chip(h)
P = K.pivot(h, 'heroPiv'); K.kp(P, 1, K.LAND, K.LAND_ROT)
h.pose(**K.DANGLE); h.key(1, root=False); h.face(1, 'tired')
h.pose(**K.DANGLE); h.key(30, root=False)
h.pose(**dict(K.DANGLE, rl=(60, 8), rk=40)); h.key(32, root=False)          # twitch
h.pose(**K.DANGLE); h.key(35, root=False); h.key(FRAMES, root=False)

# ---- Greg: walk in, look down at me, turn and look way up at the slide, turn back and write
g = W.greg()
cb = W.clipboard('cb'); W.hold(g, cb, 'L', (0, -0.3, -0.85), (1.2, 0, 0))
pen = W.pen('pen'); W.hold(g, pen, 'R', (0, -0.1, -0.95), (rad(-60), 0, 0))
GP = Vector((3.05, -14.15, 0))
B.walk(g, 1, 13, (8.6, -13.3, 0), GP, period=8, expr='flat')
HOLD = dict(la=(42, 6), le=62)                                    # clipboard at the belly
g.at(13, GP, -70, 'stand', 'flat', **HOLD, ra=(5, 8), re=10)
g.at(15, GP, -60, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(6, 0, 0))
g.at(17, GP, -58, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(34, -8, 4), body=(14, 0, 0))          # looks down at me
g.at(21, GP, -58, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(38, -12, 8), body=(16, 0, 0))
g.at(24, GP, -58, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(36, -10, 6), body=(15, 0, 0))
g.at(26, GP, -70, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(10, 0, 0), body=(4, 0, 0))            # anticipation
g.at(29, GP, -168, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(-38, 8, 0), body=(-8, 0, 0))        # turns round, cranes up
g.at(33, GP, -172, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(-42, 4, 0), body=(-10, 0, 0))
g.at(36, GP, -150, 'stand', None, **HOLD, ra=(5, 8), re=10, head=(-10, 0, 0), body=(-2, 0, 0))
WRITE = dict(la=(62, -8, -20), le=88, ra=(55, -28, 0), re=92)
g.at(38, GP, -142, 'stand', None, **WRITE, head=(24, 0, 0), body=(4, 0, 0))                           # clipboard up, pen on it
for i, f in enumerate(range(40, FRAMES + 1, 2)):
    w = (-1) ** i
    g.at(f, GP, -142, 'stand', None, la=(62, -8, -20), le=88, ra=(55 + 3 * w, -28 + 5 * w, 0), re=92 - 4 * w,
         head=(24 + (i % 3), 0, 0), body=(4, 0, 0))
g.face(17, 'flat'); g.face(29, 'open'); g.face(34, 'flat'); g.face(44, 'smirk'); g.face(48, 'flat')

# ---- vendor peeking from the window, hands coming down slowly
v = W.guest(4, 'vendor'); vp = vspot + Vector((-1.3, -0.4, 0))
v.at(1, vp, 185, 'stand', 'shock', la=(150, 34), ra=(155, 32), le=30, re=25, head=(10, -10, 0), body=(-6, 0, 0))
v.at(12, vp, 185, 'stand', None, la=(100, 30), ra=(110, 28), le=40, re=40, head=(18, -14, 0), body=(4, 0, 0))
v.at(24, vp, 182, 'stand', 'worried', la=(40, 10), ra=(45, 10), le=60, re=60, head=(22, -18, 0), body=(10, 0, 0))
v.at(34, vp, 175, 'stand', None, la=(40, 10), ra=(45, 10), le=60, re=60, head=(-6, 20, 0), body=(2, 0, 0))
v.at(FRAMES, vp, 170, 'stand', 'flat', la=(40, 10), ra=(45, 10), le=60, re=60, head=(-2, 24, 0), body=(2, 0, 0))

W.extras([('guest', 1, (9.2, -21.0, 0), -60, 'stand|idle', 'open'), ('kid', 4, (8.2, -22.2, 0), -50, 'point', 'grin')], 1, FRAMES)

# ---- camera: two-shot from the pool side (NW), slow push, small crane up on the look up
cam = B.cam((-2.3, -10.7, 1.75), (1.8, -15.0, 1.5), lens=26, focus=6.0, fstop=4)
T.cam_key(cam, 1, Vector((-2.4, -10.6, 1.75)), Vector((2.0, -15.0, 1.55)), lens=26, focus=6.2, fstop=4)
T.cam_key(cam, 24, Vector((-1.9, -11.1, 1.7)), Vector((1.8, -15.0, 1.5)), lens=27, focus=5.4)
T.cam_key(cam, 33, Vector((-1.7, -11.3, 2.05)), Vector((1.7, -14.9, 1.75)), lens=27, focus=5.1)
T.cam_key(cam, FRAMES, Vector((-1.1, -11.9, 1.8)), Vector((1.7, -14.9, 1.6)), lens=30, focus=4.3)

B.finish()
K.relinear()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
