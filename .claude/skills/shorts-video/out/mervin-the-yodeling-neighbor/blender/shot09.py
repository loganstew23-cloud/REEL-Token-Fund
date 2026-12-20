"""SHOT 09 (31.18-35.32 s): Then the big freeze hits, and your porch thermometer drops to minus 31.
Your front porch at night in a blizzard (dense sideways snow). The camera pushes in fast on the porch thermometer: the red
column steps down from -2 and stops exactly on the -31 mark, the glass frosts at the edges, the mailbox frosts over.
Mervin's sweater house glows warm and cozy in the background.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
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
FRAMES = 50; KEYF = dict(a=1, b=25, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night', fog_start=8, fog_full=70)       # blizzard haze: shorter fog than the clear nights
LP.sky(W.NIGHT['stops'], ambient=W.NIGHT['amb'], amb_strength=1.0, stars=False)   # blizzard: no stars behind the storm
st = W.street(sweater=True)
K1.fix_gables()
T.anim_setup(FRAMES)
K.sweater_glow(st)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

# ---- the thermometer: -2 ... bloop, bloop, bloop ... -31 (a small dip past the mark, then it settles exactly on -31)
th = st['your']['thermo']; set_temp = st['your']['set_temp']; K.fix_thermo()
for f, t in ((1, -2), (8, -2), (11, -12), (14, -12), (17, -21), (20, -21), (23, -28.5), (26, -28.5), (28, -32), (30, -31), (FRAMES, -31)):
    set_temp(t, f)
K.thermo_frost(th, 14, 40, w=K.THERMO_W)
bpy.context.view_layer.update()
TH = th.matrix_world.translation.copy()                       # board centre (world)
MARK = th.matrix_world @ Vector((0, 0, -0.35 + 0.08 + (-31 + 40) / 70 * (0.35 - 0.05 - (-0.35 + 0.08))))

# ---- the mailbox frosts over: frost plates creep up its sides, a white crust grows over the round top
MB = Vector((-9.2, -6.2, 0.0))
K.frost_box('MailFrost', MB + Vector((0, 0, 1.12)), (0.3, 0.5, 0.28), 2, 7, n=44, faces=('-y', '+x', '-x', '+y'), cap=False)
crust = LP.cyl('MailCrust', 0.168, 0.168, 0.54, MB + Vector((0, 0, 1.262)), LP.mat('Snow', '#e9eef8', LP.pix_snow(), 0.5), seg=6, rot=(rad(90), 0, 0))
for f, sc in ((1, 0.85), (2, 0.85), (5, 0.97), (7, 1.0)):
    crust.scale = (sc, 0.62 * sc if sc < 1 else 0.68, 1.0 if sc >= 0.97 else 0.9); crust.keyframe_insert('scale', frame=f)

# ---- light: warm porch lamp is on (world), cold rim from the storm, a little fill on the thermometer
LP.area('StormRim', TH + Vector((-3.0, -2.0, 2.5)), TH, energy=60, rgb=(0.55, 0.65, 1.0), size=2)

# ---- camera: wide from the front walk (mailbox, porch, thermometer, sweater house glowing behind) -> fast push between
#      the porch posts onto the thermometer, ending square on the -31 mark
C0 = Vector((-10.5, -8.9, 1.85)); L0 = Vector((-4.6, -3.6, 2.7))
C1 = TH + Vector((-1.2, -3.0, 0.1)); L1 = TH + Vector((0.15, 0, 0.0))
C2 = TH + Vector((-0.3, -0.92, 0.0)); L2 = MARK.lerp(TH, 0.62)
cam = LP.camera(C0, L0, 18)
LP.cam_key(cam, 1, C0, L0, lens=18)
LP.cam_key(cam, 6, C0.lerp(C1, 0.06), L0.lerp(L1, 0.06), lens=18.5)
LP.cam_key(cam, 20, C1, L1, lens=24)
LP.cam_key(cam, 34, C2, L2, lens=30)
LP.cam_key(cam, FRAMES, C2 + (TH - C2) * 0.07, L2, lens=31)

# ---- blizzard: dense snow blowing sideways (+X) across the porch for the whole shot
path = [C0.lerp(C1, k / 30) for k in range(31)] + [C1.lerp(C2, k / 20) for k in range(21)] + [C2.lerp(TH, k / 6) for k in range(6)]
K.blizzard('bliz', (-6.5, -5.5, 2.0), (14, 10, 5.0), 4200, FRAMES, wind=(22, 2.0), fall=4.0, flake=(0.016, 0.04), avoid=path, avoid_r=0.65)
K.blizzard('blizF', (-1.0, -2.0, 4.0), (34, 22, 9.0), 3000, FRAMES, wind=(26, 2.0), fall=5.0, flake=(0.05, 0.09), seed=23,
           avoid=path, avoid_r=1.5)                                  # far layer: storm in front of the houses
K.blizzard('blizG', (-6.0, -5.5, 0.35), (12, 8, 0.7), 700, FRAMES, wind=(30, 1.0), fall=0.3, flake=(0.02, 0.04), seed=24, streak=4.0,
           avoid=path, avoid_r=0.5)                                  # ground drift: spindrift racing along the snow
K.blizzard('blizN', (-6.4, -3.75, 1.6), (3.0, 1.3, 1.4), 1600, FRAMES, wind=(10, 0.5), fall=2.0, flake=(0.01, 0.022),
           avoid=[C2, C2 + (TH - C2) * 0.07], avoid_r=0.3, seed=22)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    K.screen({'thermo': TH, 'mark': MARK, 'mail': MB + Vector((0, 0, 1.2)), 'sweater': (6, -3, 4), 'swTop': (6, 0, 10.6), 'swL': (2.5, -3, 3)},
             [1, 10, 20, 34, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
