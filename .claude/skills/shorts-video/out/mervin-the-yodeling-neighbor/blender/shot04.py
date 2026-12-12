"""SHOT 04 (12.47-16.13 s): "Mervin, the only thing freezing tonight is my patience," you yell.
Mervin's doorstep at night, the closed green door of the purple house behind you. Camera pushes in slowly from a low angle.
You hold the spoon of snow in one hand and yell up at the closed door, shaking your other fist; a white breath puff bursts
from your mouth; your nightcap flops forward over one eye.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 44; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
M = W.MERVIN_HOUSE
T.anim_setup(FRAMES)

# ---- you on the brick path in front of Mervin's (shut) door, turned a little towards the camera
FEET = Vector((6.1, -4.35, 0.06)); RZ = 234
y = W.you()
spoon = K.spoon('Spoon', y.arm['R'][2], 1.35)

SPOON_ARM = (22, 16, 58, 10)               # right forearm forward, spoon bowl up at the belly
def P(f, lean=0, nod=0, turn=0, tilt=0, fist=(20, 10, 20), expr='neutral', bob=0.0, side=0, look=None, legs=None, spoon_arm=None):
    y.place(FEET, RZ); y.bob(bob)
    y.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, side=side, arms={'R': spoon_arm or SPOON_ARM, 'L': fist},
           legs=legs or {'L': (0, 4, 0), 'R': (0, 4, 0)})
    y.expr(expr); y.key(f)

FIST_UP = lambda a, o=0: (150 + a, 22 + o, 55 - a, 0)            # raised fist, shaking
WIDE = {'L': (-6, 9, 6), 'R': (8, 9, 4)}                         # planted stance for the yell
# 1-3: still staring at the spoon from shot 3 -> snap the head up at the door, inhale (anticipation)
P(1, lean=6, nod=28, expr='neutral')
P(3, lean=-8, nod=-22, expr='open', bob=0.03, fist=(40, 20, 80), legs=WIDE)
# 4: "MERVIN" - lean in, yell up at the door, fist shoots up
P(5, lean=14, nod=-30, turn=-14, expr='yell', bob=-0.03, fist=FIST_UP(10), legs=WIDE)
P(7, lean=10, nod=-26, turn=-12, tilt=6, expr='yell', fist=FIST_UP(-15, 6), legs=WIDE)
# talking-yell with the fist shaking on the stressed words
beats = [(9, 'open', 12, -8), (11, 'yell', 8, 6), (13, 'open', 12, -6), (15, 'yell', 10, 8), (17, 'open', 9, -8), (19, 'yell', 13, 6),
         (21, 'open', 11, -6), (23, 'yell', 9, 8), (25, 'open', 12, -8), (27, 'yell', 14, 6)]
for i, (f, e, ln, a) in enumerate(beats):
    P(f, lean=ln, nod=-24 - (6 if e == 'yell' else 0), tilt=a * 0.8, turn=-14 + a * 0.5, expr=e, bob=-0.02 if e == 'yell' else 0.0,
      fist=FIST_UP(a * 2, 4 if i % 2 else -4), legs=WIDE)
# "PATIENCE": biggest yell, up on the toes, fist punches high -> the cap flops
P(29, lean=-6, nod=-14, expr='open', bob=0.04, fist=FIST_UP(-30, 10), legs=WIDE)
P(31, lean=18, nod=-34, turn=-16, expr='yell', bob=-0.04, fist=FIST_UP(20, -6), legs=WIDE)
P(33, lean=16, nod=-30, turn=-12, tilt=-8, expr='yell', fist=FIST_UP(-18, 8), legs=WIDE)
P(35, lean=14, nod=-30, turn=-14, tilt=6, expr='yell', fist=FIST_UP(16, -4), legs=WIDE)
# 37-44: huff, fist still clenched, glaring at the door from under the flopped cap
P(37, lean=8, nod=-20, expr='neutral', bob=0.01, fist=(95, 30, 95, 0), legs=WIDE)
P(40, lean=6, nod=-18, tilt=-4, expr='neutral', fist=(85, 30, 100, 0), legs=WIDE)
P(FRAMES, lean=7, nod=-19, tilt=-5, expr='neutral', fist=(88, 30, 98, 0), legs=WIDE)

# nightcap: normal -> flops forward over the left eye on "patience" (overshoot, settle)
for f, fl in ((1, 0.0), (29, 0.05), (31, 0.15), (33, 1.15), (35, 0.92), (37, 1.02), (FRAMES, 1.0)):
    K.cap_key(y, f, fl)

# ---- breath puffs: from the yell mouth, up towards the door
mouth_at = lambda f: K.mouth_world(y, s, f)
door_pt = Vector((M['x'], -3.0, 2.6))
for nm, f, n, sz in (('BreathA', 5, 10, 0.1), ('BreathB', 31, 12, 0.12), ('BreathC', 15, 5, 0.06), ('BreathD', 23, 5, 0.06)):
    p = mouth_at(f); K.breath(nm, p, (door_pt - p), f, n=n, size=sz, travel=1.3 if sz > 0.1 else 0.7, life=10 if sz > 0.1 else 6, seed=f)
s.frame_set(1)

# ---- light: warm porch lamp on the face, cool moon rim from behind
LP.area('FaceKey', FEET + Vector((-1.6, -1.8, 2.6)), FEET + Vector((0, 0, 1.2)), energy=140, rgb=(1.0, 0.8, 0.6), size=2)
LP.area('Rim', FEET + Vector((1.8, 2.0, 3.0)), FEET + Vector((0, 0, 1.2)), energy=90, rgb=(0.6, 0.7, 1.0), size=2)

# ---- camera: low, front-left; slow push in on the face, the door and porch lamp over your shoulder
head = FEET + Vector((0, 0, 1.25))
C0 = Vector((2.75, -3.95, 0.28)); L0 = head + Vector((-0.6, 0.55, 0.35))
C1 = Vector((3.15, -3.98, 0.36)); L1 = head + Vector((-0.5, 0.45, 0.3))
C2 = Vector((3.6, -4.02, 0.45)); L2 = head + Vector((-0.4, 0.35, 0.25))
cam = LP.camera(C0, L0, 20)
LP.cam_key(cam, 1, C0, L0, lens=20)
LP.cam_key(cam, 22, C1, L1, lens=21)
LP.cam_key(cam, FRAMES, C2, L2, lens=22)
LP.snowfall('snow', head + Vector((0, 0.5, 0.5)), (8, 8, 6), 360, FRAMES, avoid=[C0, C1, C2], avoid_r=1.0)
LP.smoke('smoke', st['mervin']['smoke_base'], FRAMES)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
