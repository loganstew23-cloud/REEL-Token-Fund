"""SHOT 08 (27.38-30.68 s): "Even his skeleton is geeked," you laugh at the red-eyed X-ray.
Security checkpoint, day. Camera behind you and the tall guard, looking over your shoulders at the X-ray monitor (big in
frame, hot-pink bezel). The glowing green skeleton of Mervin hugging the goose (7 duck skulls) slides onto the screen from
the right behind a scan line; its two red eyes POP. You squint, jolt, point at the screen, then laugh so hard (bend, knee
slap, shoulders bouncing) that you topple sideways against the guard, who stays stiff and deadpan.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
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

s = W.setup_inside(spp, pct)
sec = W.security(); O = W.SEC
T.anim_setup(FRAMES)
scr = sec['screen']; SC = scr.location.copy()          # screen centre (world), faces -Y
HW, HH = 0.49, 0.34

# ---- the X-ray picture: slides in from the right (Mervin rides the belt -X), keeps creeping left, eyes pop and blink
xr = W.xray_skeleton(scr); root = xr['root']
root.scale = (0.85, 1, 0.85)
for f, x in ((1, 0.68), (4, 0.5), (8, 0.26), (12, 0.1), (14, 0.06), (16, 0.09), (FRAMES, 0.05)):
    root.location = (x, -0.012, 0); root.keyframe_insert('location', frame=f)
bones = [o for o in K.tree(root)[1:] if o.type == 'MESH']
for e in xr['eyes']:                                     # eyes: dim dots -> POP -> throb + one stupid blink
    for f, sc in ((1, 1.0), (12, 1.0), (13, 2.6), (15, 1.6), (19, 2.0), (23, 1.5), (27, 2.1), (30, 0.15), (31, 2.0), (35, 1.5), (39, 2.1), (FRAMES, 1.6)):
        e.scale = (sc, 0.3, sc); e.keyframe_insert('scale', frame=f)
ducks = [bpy.data.objects[f'Xr_duck{k}'] for k in range(7)] + [bpy.data.objects[f'Xr_duckH{k}'] for k in range(7)]
for k in range(7):                                       # duck skulls bob like a wobbly tower (the skeleton is geeked too)
    for o in (bpy.data.objects[f'Xr_duck{k}'], bpy.data.objects[f'Xr_duckH{k}']):
        z0 = o.location.z
        for f in range(14, FRAMES + 1, 3):
            o.location.z = z0 + 0.012 * math.sin(f * 0.9 + k * 0.8); o.keyframe_insert('location', frame=f)
        o.location.z = z0; o.keyframe_insert('location', frame=13)
skull = [bpy.data.objects[n] for n in ('Xr_skull', 'Xr_nose')] + xr['eyes']
for o in skull:                                          # skull giggles (little up-down bounce)
    z0 = o.location.z
    for i, f in enumerate(range(16, FRAMES + 1, 2)):
        o.location.z = z0 + (0.01 if i % 2 else -0.004); o.keyframe_insert('location', frame=f)
    o.location.z = z0; o.keyframe_insert('location', frame=15)
K.scan_bar('Q3_scan', scr, HW, HH, -6, 12, FRAMES)
K.screen_frame(sec)
LP.duck('Q3_monDuck', 0.16, None, (SC.x - 0.32, SC.y + 0.1, 1.95), -20)   # dumb rubber duck on the monitor
# clip after all screen motion is keyed (done below, after LP keys are set)

# ---- the tall guard (left) and you (right) in front of the desk, backs to the camera
yo = W.you(); gd = W.guard(0)
YP = Vector((SC.x + 0.3, SC.y - 0.8, 0)); GP = Vector((SC.x - 0.8, SC.y - 0.55, 0))
def Y(f, loc=YP, rz=180, lean=0, side=0, nod=0, turn=0, tilt=0, arms=None, legs=None, expr='neutral', eyes=None, bob=0.0, roll=0.0):
    yo.place(loc, rz); yo.root.rotation_euler = (0, rad(roll), rad(rz)); yo.bob(bob)
    yo.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs); yo.expr(expr, eyes=eyes); yo.key(f)
rest = {'L': (8, 10, 15), 'R': (8, 10, 15)}
point = {'L': (10, 12, 20), 'R': (108, -12, 5)}
slapA = {'L': (25, 10, 70), 'R': (100, -10, 10)}; slapB = {'L': (-15, 15, 10), 'R': (95, -10, 15)}   # left hand slaps the knee, right keeps pointing
Y(1, lean=-6, nod=-4, arms=rest, turn=-6)
Y(6, lean=-14, nod=-8, arms={'L': (20, 10, 60), 'R': (20, 10, 60)}, turn=-4)            # leans in, squints
Y(12, lean=-18, nod=-10, arms={'L': (20, 10, 60), 'R': (20, 10, 60)}, turn=-2)
Y(14, lean=10, nod=12, arms={'L': (40, 35, 40), 'R': (40, 35, 40)}, expr='wide', bob=0.05)          # jolts back at the red eyes
Y(16, lean=4, nod=6, arms={'L': (30, 25, 40), 'R': (112, -14, 5)}, expr='open', eyes='wide', turn=20, rz=195)
pointS = {'L': (10, 12, 20), 'R': (30, 100, 0)}                                                     # right arm points sideways back at the screen
Y(18, lean=6, nod=10, arms=pointS, expr='laugh', turn=25, rz=240)                                   # spins to the guard, points, laughs
Y(20, lean=-10, nod=-4, arms=pointS, expr='laugh', turn=30, rz=265, bob=0.02)
slapA = {'L': (25, 10, 70), 'R': (25, 98, 5)}; slapB = {'L': (-15, 15, 10), 'R': (35, 92, 10)}
for i, f in enumerate(range(22, 32, 2)):                                                              # bend, knee slap, shoulders bounce
    Y(f, rz=275, lean=-30 if i % 2 else 10, nod=-6 if i % 2 else 14, arms=slapA if i % 2 else slapB, legs={'L': (30 if i % 2 else 10, 0, 40), 'R': (0, 0, 0)},
      expr='laugh', turn=30, tilt=8 if i % 2 else -6, bob=0.03 if i % 2 else -0.04)
FALL = YP + Vector((-0.62, 0.12, 0))
Y(32, loc=YP.lerp(FALL, 0.45), rz=285, roll=-6, lean=16, side=-4, arms={'L': (40, 40, 30), 'R': (60, 60, 20)}, legs={'L': (25, 10, 30), 'R': (-10, 0, 10)}, expr='laugh', turn=30, tilt=-8)   # stumbles sideways
Y(33, loc=YP.lerp(FALL, 0.85), rz=292, roll=-12, lean=12, side=-6, arms={'L': (40, 50, 30), 'R': (60, 60, 20)}, legs={'L': (-5, 15, 10), 'R': (20, 0, 30)}, expr='laugh', turn=30, tilt=-10)
Y(35, loc=FALL + Vector((-0.05, 0.02, 0)), rz=300, roll=-24, lean=6, side=-8, arms={'L': (70, 60, 60), 'R': (30, 80, 20)}, expr='laugh', turn=35, tilt=-14)   # topples onto the guard
Y(37, loc=FALL, rz=300, roll=-20, lean=8, side=-6, arms={'L': (80, 45, 90), 'R': (40, 70, 40)}, expr='laugh', turn=32, tilt=-12, bob=-0.03)
for i, f in enumerate(range(39, FRAMES + 1, 2)):
    Y(f, loc=FALL, rz=300, roll=-20 + (2 if i % 2 else -1), lean=8, side=-6, arms={'L': (80, 45, 90 + (25 if i % 2 else 0)), 'R': (40, 70, 40 + (30 if i % 2 else 0))},
      expr='laugh', turn=32, tilt=-12, bob=0.02 if i % 2 else -0.02)
for f, fl in ((1, 0), (14, 0), (15, 40), (17, -30), (19, 20), (22, -25), (26, 30), (30, -20), (35, 60), (38, 20), (FRAMES, 30)):
    yo.cap_tip.rotation_euler = (rad(-20), rad(70 + fl * 0.5), rad(fl)); yo.cap_tip.keyframe_insert('rotation_euler', frame=f)

fold = {'L': (35, -20, 80), 'R': (35, -20, 80)}
def G(f, loc=GP, rz=180, lean=0, side=0, nod=0, turn=0, tilt=0, arms=fold, expr='neutral', eyes=None):
    gd.place(loc, rz); gd.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt, arms=arms); gd.expr(expr, eyes=eyes); gd.key(f)
G(1, nod=-8)                                                     # arms folded, staring at the screen
G(14, nod=6, eyes='wide')
G(16, nod=-6)
G(20, nod=-14, turn=-30)                                         # glances down at you, unimpressed
G(33, nod=-16, turn=-38)
G(35, loc=GP + Vector((-0.06, 0, 0)), side=-5, nod=-18, turn=-42, eyes='wide')   # takes the hit, stiff as a plank
G(37, loc=GP + Vector((-0.03, 0, 0)), side=-3, nod=-20, turn=-42)
G(FRAMES, loc=GP + Vector((-0.03, 0, 0)), side=-3, nod=-20, turn=-40, tilt=4)

# ---- light: warm back/side light on you two
LP.area('Q3_rim', SC + Vector((-1.6, -2.6, 1.4)), SC + Vector((0, -0.9, 0)), energy=160, rgb=(1.0, 0.86, 0.7), size=2.0)

# ---- camera: behind-left of you two, the screen big in frame; slow push in
cam = LP.camera((0, 0, 0), (0, 0, 0), 22)
LP.cam_key(cam, 1, SC + Vector((-0.6, -2.55, 0.3)), SC + Vector((0.0, -0.35, -0.22)), lens=21)
LP.cam_key(cam, 16, SC + Vector((-0.55, -2.4, 0.27)), SC + Vector((0.0, -0.35, -0.24)), lens=21)
LP.cam_key(cam, 30, SC + Vector((-0.55, -2.32, 0.25)), SC + Vector((-0.05, -0.38, -0.26)), lens=21)
LP.cam_key(cam, FRAMES, SC + Vector((-0.95, -2.4, 0.32)), SC + Vector((-0.35, -0.45, -0.22)), lens=20)

LP.finish()
K.clip_to_screen(bones, scr, HW, HH, FRAMES, margin=0.0)
if os.environ.get('Q3CHECK'):
    K.screen({'scrL': SC + Vector((-HW, 0, 0)), 'scrR': SC + Vector((HW, 0, 0)), 'scrT': SC + Vector((0, 0, HH)), 'scrB': SC + Vector((0, 0, -HH)),
              'youHead': lambda: yo.head.matrix_world.translation, 'gHead': lambda: gd.head.matrix_world.translation}, [1, 22, FRAMES], cam)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
