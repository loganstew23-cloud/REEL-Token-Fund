"""SHOT 01 (0.00-5.09 s): Your neighbor Mervin yodels on his roof at 3 a.m., wearing 7 rubber ducks as a hat.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 61; KEYF = dict(a=1, b=30, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
M = W.MERVIN_HOUSE
rx, ry, rz = st['mervin']['ridge']
FEET = Vector((rx, -1.2, rz + 0.05))           # on the snow ridge cap

mv = W.mervin(); g = W.goose()
T.anim_setup(FRAMES)

# ---- Mervin: settle, wind-up, throw head back + arms wide, yodel with breaks (mouth + head bobs + duck sway)
def P(f, lean=0, nod=0, turn=0, tilt=0, arms=None, expr='neutral', bob=0.0, wink=None, legs=None):
    mv.place(FEET, 0); mv.bob(bob)
    mv.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs or {'L': (0, 6, 0), 'R': (0, 6, 0)}); mv.expr(expr, wink=wink); mv.key(f)

wide = lambda up: {'L': (10 + up, 75 + up, 25), 'R': (10 + up, 75 + up, 25)}
P(1, nod=-12, arms=wide(0), expr='open')                       # already yodeling on the cut (the yodel SFX starts at 0)
P(4, nod=-30, lean=-6, arms=wide(12), expr='yell', bob=0.02)
breaks = [7, 11, 15, 19, 24, 28, 33, 37, 42, 47, 52, 57]
for i, f in enumerate(breaks):
    hi = i % 2 == 0
    P(f, nod=-34 if hi else -18, lean=-8 if hi else -3, tilt=6 if hi else -6, turn=8 if i % 4 == 0 else -6,
      arms=wide(16 if hi else 4), expr='yell' if hi else 'open', bob=0.03 if hi else -0.03,
      legs={'L': (0, 6, 6 if hi else 0), 'R': (0, 6, 0 if hi else 6)})
P(FRAMES, nod=-26, lean=-6, arms=wide(14), expr='yell', bob=0.02)
for i, f in enumerate([1] + breaks + [FRAMES]):
    W.duck_wobble(mv, f, amp=1.0 if i % 2 else -1.0, phase=i * 0.9)

# ---- goose on the ridge behind him: looks up at him, flaps once, honks along
g.place(FEET + Vector((0.0, 1.5, 0.0)), -15)
for f, kw in [(1, dict(neck=-5, head=5)), (14, dict(neck=10, head=-15)), (20, dict(neck=15, head=-10, wings=70, beak=30, lean=-8)),
              (24, dict(neck=12, head=-5, wings=10, beak=5)), (28, dict(neck=15, head=-10, wings=65, beak=35, lean=-6)),
              (34, dict(neck=0, head=0, wings=0, beak=0)), (47, dict(neck=18, head=-20, beak=35)), (52, dict(neck=8, head=0, beak=0)), (FRAMES, dict(neck=12, head=-8, beak=20))]:
    g.pose(**kw); g.key(f)

# ---- face light from the street (warm) + cool moon rim from behind
LP.area('FaceKey', FEET + Vector((-3.0, -6.0, 1.0)), FEET + Vector((0, 0, 2.0)), energy=420, rgb=(1.0, 0.78, 0.55), size=3)
LP.area('Rim', FEET + Vector((2.0, 5.0, 4.0)), FEET + Vector((0, 0, 2.0)), energy=260, rgb=(0.6, 0.7, 1.0), size=3)

# ---- camera: low under the roof edge, rises and pushes in, then orbits right
head = FEET + Vector((0, 0, 2.15))
C0 = head + Vector((-1.05, -2.7, -1.9)); C1 = head + Vector((-1.8, -2.35, -0.75)); C2 = head + Vector((-2.45, -1.55, -0.5))
cam = LP.camera(C0, head, 22)
LP.cam_key(cam, 1, C0, head + Vector((0, 0, -0.15)), lens=22)          # low 3/4 from his left side: the mouth stays clear of the nose
LP.cam_key(cam, 30, C1, head + Vector((0, 0, -0.2)), lens=22)
LP.cam_key(cam, FRAMES, C2, head + Vector((0, 0, -0.25)), lens=22)
LP.snowfall('snow', head + Vector((0, -0.5, -0.5)), (10, 10, 7), 420, FRAMES, avoid=[C0, C1, C2])
import kit_q1 as K
K.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)
LP.moon(C0, Vector((-0.12, 0.5, 0.86)), dist=420, r=30)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
