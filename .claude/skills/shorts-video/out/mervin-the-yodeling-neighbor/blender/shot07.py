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

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 43; KEYF = dict(a=1, b=22, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street(sweater=True)
T.anim_setup(FRAMES)
yu = W.you()
PORCH_Z = 0.245                                  # top of the porch deck
FEET = Vector((-6.4, -4.45, PORCH_Z))
FACE = -25                                        # body 3/4 to camera; left arm points back over the shoulder at the house

# ---- you: point + talk ("Nice sweater, Mervin. Does your house get cold feet too?"), then laugh: bend over, slap knee
def P(f, lean=0, nod=0, turn=0, tilt=0, twist=0, side=0, arms=None, legs=None, expr='neutral', bob=0.0, rot=FACE):
    yu.place(FEET, rot); yu.bob(bob)
    yu.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, twist=twist, side=side, arms=arms, legs=legs or {'L': (0, 4, 0), 'R': (0, 4, 0)})
    yu.expr(expr); yu.key(f)

hipR = (12, 30, 70)                               # right fist on the hip
point = lambda up=0, fw=-50: {'L': (fw, 80 + up, 0), 'R': hipR}
P(1, turn=52, nod=-4, arms={'L': (0, 10, 10), 'R': hipR}, expr='smile')
P(3, turn=56, nod=4, lean=4, arms={'L': (-15, 20, 40), 'R': hipR}, expr='smile', bob=-0.02)          # anticipation: arm cocks back
P(5, turn=62, nod=-6, lean=-4, side=4, arms=point(8), expr='open', bob=0.01)                            # point! (overshoot)
P(7, turn=60, nod=-2, side=3, arms=point(0), expr='smile')
P(9, turn=58, nod=-4, side=3, arms=point(2), expr='open')                                               # "Nice sweater,
P(11, turn=56, nod=0, side=3, arms=point(0), expr='smile')
P(13, turn=52, nod=-4, side=2, arms=point(3), expr='open')                                              #  Mervin."
P(15, turn=-18, nod=2, tilt=-8, side=2, arms=point(0, -45), expr='smile')                                  # head swings to us, smug
P(17, turn=-26, nod=-2, tilt=-12, side=2, arms=point(2, -45), expr='open')                                # "Does your house
P(19, turn=-24, nod=2, tilt=-10, side=2, arms=point(0, -45), expr='smile')
P(21, turn=-22, nod=-4, tilt=-12, side=2, arms=point(4, -42), expr='open', bob=0.01)                       #  get cold feet
P(23, turn=-26, nod=0, tilt=-8, side=2, arms=point(2, -42), expr='open')                                  #  too?"
P(25, turn=0, nod=-10, lean=-10, tilt=0, arms={'L': (30, 60, 40), 'R': (20, 40, 40)}, expr='smile', bob=0.02)   # wind-up: lean back
P(27, turn=0, nod=-16, lean=-14, arms={'L': (40, 60, 60), 'R': (30, 45, 50)}, expr='laugh', bob=0.03)
# bend over laughing, right mitten slaps the right knee (x3), left hand clutches the belly
slap = {'L': (40, 25, 95), 'R': (28, 12, 0)}; lift = {'L': (40, 25, 95), 'R': (75, 25, 30)}
bend = {'L': (8, 0, 14), 'R': (14, 0, 18)}
for f, a, ln, nd, b in ((29, lift, 30, 10, -0.03), (31, slap, 44, 18, -0.07), (33, lift, 32, 6, -0.04), (35, slap, 46, 20, -0.07),
                        (37, lift, 30, 8, -0.04), (39, slap, 44, 16, -0.07), (41, lift, 34, 6, -0.05), (FRAMES, slap, 42, 14, -0.06)):
    P(f, lean=ln, nod=nd, turn=-18, tilt=6 if f % 4 == 1 else -6, arms=a, legs=bend, expr='laugh', bob=b)
for f in range(1, FRAMES + 1, 2):                 # floppy nightcap tip bounces with the laugh
    yu.cap_tip.rotation_euler = (rad(-20 + (12 if f % 4 == 1 else -8) * (1 if f > 26 else 0.4)), rad(70), 0); yu.cap_tip.keyframe_insert('rotation_euler', frame=f)

# ---- goose: head pokes out of the near sleeve cuff, swivels to you, stares (no blink), honks back after the laugh
g, piv, cuff, down = K.goose_in_sleeve(st, -1)
to_you = (FEET + Vector((0, 0, 1.2)) - cuff); to_you.z = 0; to_you.normalize()
out_dir = (down * 0.55 + to_you * 0.45).normalized()
piv.rotation_euler = out_dir.to_track_quat('Z', 'Y').to_euler()      # neck grows out of the cuff along out_dir
hidden = cuff - out_dir * 0.45; peek = cuff + out_dir * 0.02; outp = cuff + out_dir * 0.12
for f, loc in ((1, hidden), (12, hidden), (14, peek), (16, outp + out_dir * 0.03), (17, outp), (FRAMES, outp)):
    piv.location = loc; piv.keyframe_insert('location', frame=f)
# neck curls so the head is level and the beak points at you
for f, kw in ((1, dict(neck=0, head=0)), (12, dict(neck=0, head=0)), (14, dict(neck=-20, head=-40, turn=30)),
              (16, dict(neck=-35, head=-60, turn=-10)), (17, dict(neck=-30, head=-55, turn=0)), (36, dict(neck=-30, head=-55, turn=0)),
              (38, dict(neck=-22, head=-66, turn=0)), (39, dict(neck=-40, head=-40, beak=45)), (41, dict(neck=-38, head=-44, beak=40)),
              (FRAMES, dict(neck=-32, head=-52, beak=8))):
    g.pose(**kw); g.key(f)

# ---- light: soft key on your face from the street side, cool sky fill
LP.area('FaceKey', FEET + Vector((-2.5, -4.0, 2.4)), FEET + Vector((0, 0, 1.0)), energy=260, rgb=(1.0, 0.93, 0.85), size=3)

# ---- camera: low on the front path, the sweater house behind you; drifts slowly in towards you
def cpos(ang, d, z): return FEET + Vector((math.cos(rad(ang)) * d, math.sin(rad(ang)) * d, z))
C0 = cpos(219, 11.0, 1.55); C1 = cpos(219, 9.6, 1.5)
look0 = FEET + Vector((3.4, 1.2, 2.9)); look1 = FEET + Vector((3.0, 1.0, 2.65))
cam = LP.camera(C0, look0, 45)
LP.cam_key(cam, 1, C0, look0, lens=45)
LP.cam_key(cam, FRAMES, C1, look1, lens=45)
LP.snowfall('snow', FEET + Vector((2.0, 1.0, 1.0)), (14, 12, 7), 360, FRAMES, avoid=[C0, C1], avoid_r=1.6)
LP.smoke('smoke', st['mervin']['smoke_base'], FRAMES)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    hd = lambda: yu.head.matrix_world.translation
    K.screen({'you_feet': FEET, 'you_head': hd, 'cuff': cuff, 'gooseHead': lambda: g.head.matrix_world.translation,
              'roof': (6, 0, 10.6), 'houseL': (2.5, -3, 3), 'houseR': (8.5, -3, 3), 'mail': (-9.2, -6.2, 1.2)}, [1, 22, FRAMES])
    K.visible({'cuff': cuff + Vector((-0.3, -0.3, -0.1)), 'gooseHead': lambda: g.head.matrix_world.translation}, [1, 22, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
