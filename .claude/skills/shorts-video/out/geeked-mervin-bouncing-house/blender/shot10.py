"""SHOT 10 (35.70-39.83 s): But Mervin's house rolls gently while Mervin naps, too geeked to notice.
Inside Mervin's purple living room at night. Through the window the street shakes violently and circus elephants stampede
past (one trumpets); the room only sways gently, the lamp swings softly. Mervin naps on the couch, red eyes half open,
goofy smile, a snot bubble growing and shrinking on his nose, the goose asleep on his belly, the duck tower bobbing.
He lazily pats the goose and slow-blinks: too geeked to notice.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame>|proj [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q4 as K
import kit_q3 as K3        # fix_elephant: saddle cloth + numbers on it (matches shot 9)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=1, b=25, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
LR = W.living_room()
O = LR['origin']
K.lr_setup(LR, couch_x=401.6, couch_len=3.0, chair=(397.6, 0.2, -30), lamp=(400.55, 1.35))
K.lr_dressing(LR)
T.anim_setup(FRAMES)
CH = LR['couch']; SEAT = O.z + CH['seat_z']

# ---- Mervin asleep on his back along the couch: head on the left armrest, boots over the right one
mv = W.mervin()
FEET = Vector((402.55, 2.02, SEAT + 0.14))
LIE = K.lie_matrix(180, roll_deg=-40, pitch_deg=14)
g = W.goose()
sway = K.sway_rig(LR, extra=[mv.root, g.root])
BREATH = 12
# NOTE: LPChar.pose lean>0 bends BACK, nod>0 tilts the head BACK (signs reversed vs its docstring).
def M(f, breath=0.0, pat=0.0, blink=False, expr='smile'):
    mv.place(FEET, 0); mv.root.rotation_euler = LIE
    mv.pose(lean=-6 - 3 * breath, nod=15, turn=-22, tilt=4,
            arms={'L': (150, 25, 110, 0), 'R': (22 + 25 * pat, 12, 65 - 35 * pat, 0)},
            legs={'L': (8, 4, 6), 'R': (40, -6, 75)})
    mv.expr(expr)
    if blink: mv.expr(expr, eyes='shut')
    else: K.half_eyes(mv, 0.5)
    mv.look_at(0.25, -0.2)
    mv.key(f)
pats = {25: 1.0, 27: 0.0, 29: 1.0, 31: 0.0}
blinks = (39, 41, 43)
for f in range(1, FRAMES + 1, 2):
    br = 0.5 - 0.5 * math.cos(2 * math.pi * (f - 1) / BREATH)
    M(f, br, pats.get(f, 0.0), f in blinks)
for i, f in enumerate(range(1, FRAMES + 1, 4)):
    W.duck_wobble(mv, f, amp=0.35 if i % 2 else -0.35, phase=i * 0.9)
K.nose_bubble(mv, period=BREATH, f0=1, f1=FRAMES, size=0.085)

# ---- the goose asleep on his tummy, in profile: facing his face, neck stretched out, chin resting on his chest, eyes shut
bpy.context.view_layer.update()
tum = mv.hips.matrix_world @ Vector((0, -0.2, 0.12))
GZ = tum.z - 0.22
for sx in (1, -1):
    e = bpy.data.objects[f'{g.name}_eye{sx}']; e.scale = (0.25, 1.5, 1.0)
for f in range(1, FRAMES + 1, BREATH // 2):
    up = ((f - 1) // (BREATH // 2)) % 2 == 1
    g.place(Vector((tum.x + 0.05, tum.y - 0.02, GZ + (0.025 if up else 0.0))), -90)
    g.pose(neck=-75, head=55, beak=0, wings=3 if up else 0, lean=12)
    for side in 'LR': g.leg[side].rotation_euler = (rad(-120), 0, 0)
    g.key(f)
# ---- outside: the street shakes like mad, elephants stampede past the window (they live on the backdrop, so they shake too)
bd = LR['outside']
ELE = []
RUN = [(1, -10, 2.2, 1.1), (2, 1, 2.9, 1.15), (3, 8, 2.1, 1.05), (4, 15, 2.8, 1.2), (5, 22, 2.2, 1.1), (6, 29, 3.0, 1.15), (7, 36, 2.3, 1.25)]
for i, (num, f0, y, sc) in enumerate(RUN):
    e = W.Elephant(f'OutEle{num}', num, sc, (0, 0, 0), 0); K3.fix_elephant(e)
    e.root.parent = bd
    x0, x1 = -10.0, 12.0; dur = 26
    for f in range(max(1, f0 - 1), min(FRAMES, f0 + dur) + 1):
        u = (f - f0) / dur
        e.root.location = (x0 + (x1 - x0) * u, y, -0.86); e.root.rotation_euler = (0, 0, 0)
        if num == 4 and 27 <= f <= 31: e.trumpet(f)
        else: e.trot(f, (f - f0) / 7.0 + i * 0.3)
    LP.LINEAR.add(e.root.name)
    ELE.append(e)
K.shake_outside(bd, FRAMES, amp=0.3)

# ---- the room sways gently as one piece (rolls on the balls), the lamp swings softly a beat behind
for f in range(1, FRAMES + 1, 3):
    a = math.sin(2 * math.pi * (f - 1) / 26)
    sway.rotation_euler = (rad(0.4 * math.cos(2 * math.pi * f / 26)), rad(1.3 * a), 0)
    sway.location = Vector((O.x, O.y + 2.0, O.z)) + Vector((0.05 * a, 0, 0))
    sway.keyframe_insert('rotation_euler', frame=f); sway.keyframe_insert('location', frame=f)
    lamp = LR['lamp']; lamp.rotation_euler = (rad(2 * math.cos(2 * math.pi * f / 26)), rad(-7 * math.sin(2 * math.pi * (f - 5) / 26)), 0)
    lamp.keyframe_insert('rotation_euler', frame=f)

# ---- light: warm lamp + fill are in the room; a cold moon spill through the window
LP.area('MoonWin', Vector((401.8, 4.2, 2.6)), Vector((401.6, 1.5, 0.6)), energy=60, rgb=(0.55, 0.65, 1.0), size=1.6)
LP.point('FaceKey', Vector((400.4, 0.6, 1.9)), 40, (1.0, 0.8, 0.6), 0.4)

# ---- camera: steady, slow push in towards the couch and the window
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LP.cam_key(cam, 1, Vector((400.75, -1.05, 1.32)), Vector((401.4, 2.2, 1.58)), lens=20)
LP.cam_key(cam, FRAMES, Vector((400.75, -0.6, 1.26)), Vector((401.25, 2.2, 1.5)), lens=20)

LP.finish()
K.set_interp([cam], 'LINEAR')

if mode == 'proj':
    K.report(cam, dict(head=lambda: mv.head.matrix_world @ Vector((0, 0, 0.2)), feet=lambda: mv.root.matrix_world.translation,
                       duckTop=lambda: mv.ducks[-1].matrix_world.translation, goose=lambda: g.body.matrix_world.translation,
                       winL=Vector((400.6, 2.93, 1.0)), winR=Vector((403.0, 2.93, 2.7)), lamp=lambda: LR['lamp'].matrix_world @ Vector((0, 0, -1.2)),
                       **{f'num{i+1}': (lambda e=e: e.body.matrix_world @ Vector((0, -1.27 * e.s, 0.05 * e.s))) for i, e in enumerate(ELE)}), list(range(1, FRAMES + 1, 3)))
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
