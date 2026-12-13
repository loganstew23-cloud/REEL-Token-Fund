"""SHOT 07 (23.84-27.43 s): "Nice sweater, Mervin. Does your house get cold feet too?" you laugh.
Grey snowy afternoon. You on your porch point at the sweater house, talk, then laugh: bend over, slap your knee.
Behind you the goose pokes its head out of the near sweater sleeve and stares without blinking, then honks back.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K
import kit_q1 as K1                               # lead's shared fixes: looping chimney smoke, filled gables

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 43; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street(sweater=True)
K1.fix_gables()
K.fix_thermo()                                    # same wider thermometer board as shot 9
T.anim_setup(FRAMES)
yu = W.you()
PORCH_Z = 0.245                                  # top of the porch deck
FEET = Vector((-6.65, -4.3, PORCH_Z))
CAM_ANG = int(os.environ.get("CA", 213))                                     # camera direction seen from you (deg): close, front-left of the porch
FACE = CAM_ANG - 270 - 2                          # body faces the camera; left arm points screen-right at the sweater house

# ---- you: point + talk ("Nice sweater, Mervin. Does your house get cold feet too?"), then laugh: bend over, slap knee
def P(f, lean=0, nod=0, turn=0, tilt=0, twist=0, side=0, arms=None, legs=None, expr='neutral', bob=0.0, rot=FACE):
    yu.place(FEET, rot); yu.bob(bob)
    # LP.pose really has lean>0 = bend BACK and nod>0 = face UP (its docstring says the opposite): flip here so lean>0 = forward, nod>0 = down
    yu.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, twist=twist, side=side, arms=arms, legs=legs or {'L': (0, 4, 0), 'R': (0, 4, 0)})
    yu.expr(expr); yu.key(f)

LR = FACE - 40
hipR = (12, 30, 70)                               # right fist on the hip
point = lambda up=0, fw=-8: {'L': (fw, 150 + up, 0), 'R': hipR}
P(1, turn=38, nod=-4, arms={'L': (0, 10, 10), 'R': hipR}, expr='smile')
P(3, turn=42, nod=4, lean=4, arms={'L': (-15, 20, 40), 'R': hipR}, expr='smile', bob=-0.02)          # anticipation: arm cocks back
P(5, turn=48, nod=-6, lean=-4, side=4, arms=point(8), expr='open', bob=0.01)                            # point! (overshoot)
P(7, turn=46, nod=-2, side=3, arms=point(0), expr='smile')
P(9, turn=44, nod=-4, side=3, arms=point(2), expr='open')                                               # "Nice sweater,
P(11, turn=42, nod=0, side=3, arms=point(0), expr='smile')
P(13, turn=38, nod=-4, side=2, arms=point(3), expr='open')                                              #  Mervin."
P(15, turn=2, nod=2, tilt=-8, side=2, arms=point(0, -4), expr='smile')                                  # head swings to us, smug
P(17, turn=-6, nod=-2, tilt=-12, side=2, arms=point(2, -4), expr='open')                                # "Does your house
P(19, turn=-4, nod=2, tilt=-10, side=2, arms=point(0, -4), expr='smile')
P(21, turn=-2, nod=-4, tilt=-12, side=2, arms=point(4, -2), expr='open', bob=0.01)                       #  get cold feet
P(23, turn=-6, nod=0, tilt=-8, side=2, arms=point(2, -2), expr='open')                                  #  too?"
P(25, turn=-8, nod=-10, lean=-10, tilt=0, arms={'L': (30, 60, 40), 'R': (20, 40, 40)}, expr='smile', bob=0.02)   # wind-up: lean back
P(27, turn=30, nod=-16, lean=-14, arms={'L': (40, 60, 60), 'R': (30, 45, 50)}, expr='laugh', bob=0.03, rot=LR + 6)
# bend over laughing, right mitten slaps the right knee (x3), left hand clutches the belly
LR = FACE - 40                                     # laugh: body swings side-on so the bend + knee slap read, face turned to us
slap = {'L': (62, 14, 105), 'R': (30, 12, 4)}; lift = {'L': (62, 14, 105), 'R': (88, 30, 45)}
bend = {'L': (14, 0, 22), 'R': (18, 0, 26)}
for f, a, ln, nd, b in ((29, lift, 38, -22, -0.05), (31, slap, 56, -30, -0.09), (33, lift, 40, -24, -0.06), (35, slap, 58, -32, -0.09),
                        (37, lift, 40, -22, -0.06), (39, slap, 56, -30, -0.09), (41, lift, 42, -24, -0.06), (FRAMES, slap, 54, -28, -0.08)):
    P(f, lean=ln, nod=nd, turn=38, tilt=8 if f % 4 == 1 else -8, arms=a, legs=bend, expr='laugh', bob=b, rot=LR)
for f in range(1, FRAMES + 1, 2):                 # floppy nightcap tip bounces with the laugh
    yu.cap_tip.rotation_euler = (rad(-20 + (12 if f % 4 == 1 else -8) * (1 if f > 26 else 0.4)), rad(70), 0); yu.cap_tip.keyframe_insert('rotation_euler', frame=f)

# ---- goose: pokes its head out from under the sweater's ribbed hem at the near front corner (the sleeves hang out of view
#      behind your house from this close camera), swivels to you, stares (no blink), honks back after the laugh
GS, GN = 2.0, 1.5                                   # puppet x2 + cartoon periscope neck: reads at ~11 m
g, piv, _cuff, _down = K.goose_in_sleeve(st, -1, GS, GN)
L = g.neck_len
HEM = Vector((2.25, -2.75, 0.22))                   # west (your-side) face of the sweater hem, near the front corner
eye = FEET + Vector((0, 0, 1.3))
to_you = eye - HEM; to_you.z = 0; to_you.normalize()
up = Vector((0, 0, 1)); out = Vector((-1, 0, 0))
d_peek = (out * 0.8 + up * 0.6).normalized(); mid = (out * 0.35 + to_you * 0.35 + up * 0.75).normalized()
fwd = (out * 0.3 + to_you * 0.6 + up * 0.55).normalized()
inside = lambda d, k: HEM - d * k
for f, loc, nd, tilt, beak in ((1, inside(d_peek, L + 0.15), d_peek, 0, 0), (12, inside(d_peek, L + 0.15), d_peek, 0, 0),
                               (14, inside(d_peek, L - 0.3), d_peek, 25, 0),                 # head pops out of the hem
                               (16, inside(mid, 0.05), mid, -12, 0),                         # neck shoots up towards you (overshoot)
                               (17, inside(mid, 0.15), mid, 0, 0), (36, inside(mid, 0.15), mid, 0, 0),    # stare, no blink
                               (38, inside(mid, 0.25), mid, 8, 0),                           # anticipation
                               (39, inside(fwd, 0.05), fwd, -6, 50), (41, inside(fwd, 0.08), fwd, 4, 42), # HONK back
                               (FRAMES, inside(mid, 0.15), mid, 0, 10)):
    K.key_sleeve_goose(g, piv, f, loc, nd, eye, tilt, beak)
cuff = HEM

# ---- light: soft key on your face from the street side, cool sky fill
LP.area('FaceKey', FEET + Vector((-2.5, -4.0, 2.4)), FEET + Vector((0, 0, 1.0)), energy=260, rgb=(1.0, 0.93, 0.85), size=3)

# ---- camera: low on the front path, the sweater house behind you; drifts slowly in towards you
def cpos(ang, d, z): return FEET + Vector((math.cos(rad(ang)) * d, math.sin(rad(ang)) * d, z))
C0 = cpos(CAM_ANG, 3.8, 1.95); C1 = cpos(CAM_ANG - 1, 3.25, 1.85)
look0 = FEET + Vector((2.1, 0.65, 1.82)); look1 = FEET + Vector((1.8, 0.55, 1.62))
cam = LP.camera(C0, look0, 24)
LP.cam_key(cam, 1, C0, look0, lens=24)
LP.cam_key(cam, FRAMES, C1, look1, lens=24)
LP.snowfall('snow', FEET + Vector((2.0, 1.0, 1.0)), (14, 12, 7), 360, FRAMES, avoid=[C0, C1], avoid_r=1.2)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    hd = lambda: yu.head.matrix_world.translation
    K.screen({'you_feet': FEET, 'you_head': hd, 'cuff': cuff, 'gooseHead': lambda: g.head.matrix_world.translation,
              'roof': (6, 0, 10.6), 'houseL': (2.5, -3, 3), 'houseR': (8.5, -3, 3), 'mail': (-9.2, -6.2, 1.2), 'post': (-5.4, -4.67, 1.5)}, [1, 22, FRAMES])
    K.visible({'hem': HEM + Vector((0, -0.1, 0.1)), 'gooseHead': lambda: g.head.matrix_world.translation}, [1, 22, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
