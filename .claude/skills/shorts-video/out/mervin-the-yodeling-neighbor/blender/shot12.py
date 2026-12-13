"""SHOT 12 (42.53-47.11 s): So you sleep in Mervin's sweater house, in a duck hat, as the goose yodels.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, lowpoly as LP
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 55; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street(sweater=True)
import kit_q3 as K3; K3.fix_thermo()                    # same wider porch-thermometer board as shots 7/9 (your porch is in the wide end frame)
LR = K.mervin_living_room()
# world.py's left sweater sleeve + cuff reach x 3.32, i.e. through the leaning wall and into this room: hang it 0.5 m further out
bpy.data.objects['SweaterSleeve-1'].location.x -= 0.5
FZ = LR['floor_z']
T.anim_setup(FRAMES)
YODEL_END = 38

# ---- you: asleep on the couch under a knitted blanket, head on a pillow, a tower of rubber ducks on your head
you = W.you()
K.hide('You_cap')                                        # the duck hat replaces the nightcap tonight
for t in ('You_tuft1', 'You_tuft2'):                      # front tufts poke over the face when lying (read as a moustache)
    K.hide(t)
SEAT = FZ + 0.56; BODY_Y = 1.8
FEET = Vector((5.42, BODY_Y, SEAT + 0.1))
LIE = K.lie_matrix(180, roll_deg=-30, pitch_deg=16)
def Y(f, expr='sleep', chest=0.0, nod=0.0, eyes=None):
    you.place(FEET + Vector((0, 0, chest)), 0); you.root.rotation_euler = LIE
    you.pose(nod=nod, arms={'L': (6, 3, 8), 'R': (6, 3, 8)}, legs={'L': (0, 3, 4), 'R': (0, 3, 4)})   # arms tucked under the blanket
    you.expr(expr, eyes=eyes); you.key(f)
for f in range(1, YODEL_END + 1, 6):                     # sleeping straight through the yodel: slow breathing
    Y(f, chest=0.0 if (f // 6) % 2 == 0 else 0.012)
SN = [(40, 'sleep', 0.0), (44, 'open', 0.02), (48, 'sleep', 0.0), (52, 'open', 0.02), (FRAMES, 'open', 0.015)]   # whistling snore
for f, e, ch in SN:
    Y(f, e, chest=ch, nod=4 if e == 'open' else 0, eyes='shut')
hat = LP.empty('YouHat', (0, 0, you.head_r * 1.9), you.head)
ducks = LP.duck_tower('YouDucks', hat, 5, 0.17, tag=False)
for f in range(1, FRAMES + 1, 3):                         # tower curls up to the ceiling and trembles to the yodel / snore
    k = 1.0 if f <= YODEL_END else 0.5
    for i, p in enumerate(ducks):
        p.rotation_euler = (rad(15 + k * 3 * math.sin(f * 1.3 + i)), rad(k * 4 * math.sin(f * 0.9 + i * 0.7)), 0)
        p.keyframe_insert('rotation_euler', frame=f)
Knit = LP.mat('KnitGreen', '#ffffff', LP.pix_knit('knitG', '#2f8a3e', '#f4f0e6'), 1.6)
blanket = LP.ball('Blanket', 1.0, (4.85, BODY_Y - 0.03, SEAT + 0.2), Knit, ico=True, scale=(0.72, 0.47, 0.24))
LP.cyl('BlanketHem', 0.07, 0.07, 0.86, (4.2, BODY_Y - 0.03, SEAT + 0.22), LP.mat('KnitRibG', '#26702f'), seg=6, rot=(rad(90), 0, 0))   # folded-over top edge
LP.ball('Pillow', 1.0, (3.95, BODY_Y + 0.05, SEAT + 0.16), LP.mat('Pillow', '#f0e6d2', LP.pix_noise('pil', 8, 0.9, 1.0), 3), ico=True, scale=(0.22, 0.34, 0.14),
        rot=(0, rad(-30), 0))

# ---- the goose on the armrest: throws its head back and yodels, beak wide open
g = W.goose()
ARM_X = 4.6 + 2.3 / 2 - 0.13                           # right armrest (couch centre x + half length - half arm)
g.place(Vector((ARM_X, BODY_Y + 0.05, FZ + 0.87)), -18)
beats = [1, 4, 7, 10, 14, 17, 21, 24, 28, 31, 35]
for i, f in enumerate(beats):
    hi = i % 2 == 0
    g.pose(neck=-22 if hi else -10, head=-50 if hi else -25, beak=55 if hi else 25, wings=45 if hi else 15, lean=-10 if hi else -4,
           turn=8 if i % 4 == 0 else -8)
    g.key(f)
g.pose(neck=-8, head=-15, beak=10, wings=5, lean=-2); g.key(YODEL_END)
g.pose(neck=5, head=10, beak=0, wings=0, turn=-30); g.key(YODEL_END + 4)          # done: looks down at you, satisfied
g.pose(neck=5, head=12, beak=0, wings=0, turn=-34); g.key(FRAMES)

# ---- Mervin knits in the armchair and nods along
mv = W.mervin()
ch = LR['chair']['root']; rz = -45
back = Vector((-math.sin(rad(rz)), math.cos(rad(rz)), 0))
SEATPOS = ch.location + back * 0.1
needle_objs, knit = K.needles(mv)
def M(f, flip, nod, expr='smile'):
    mv.place(SEATPOS, rz, drop=0.37)
    a, b = (88, 70) if flip else (70, 88)
    mv.pose(lean=-6, nod=-nod, turn=12, arms={'L': (38, 14, a, 10), 'R': (38, 14, b, 10)}, legs={'L': (82, 6, 82), 'R': (82, 6, 82)})
    mv.expr(expr); mv.key(f)
for f in range(1, FRAMES + 1, 2):
    beat = ((f - 1) // 4) % 2 == 0
    M(f, (f // 2) % 2 == 0, nod=14 if beat and f <= YODEL_END + 2 else 2, expr='smile')
for i, f in enumerate(range(1, FRAMES + 1, 4)):
    W.duck_wobble(mv, f, amp=0.5 if i % 2 else -0.5, phase=i * 0.8)

K.flicker(LR['fire'], FRAMES)

# ---- outside: snow, chimney smoke, moon
WIN = LR['win_centre']
HEAD0 = Vector((4.2, BODY_Y, SEAT + 0.6))                # your face + the duck tower
ACT = Vector((5.25, 1.2, 1.3))                            # middle of the room action (you, goose, Mervin)
END = Vector((2.4, -31.0, 6.6)); LOOK_OUT = Vector((5.6, 0.0, 4.6))
dl = (WIN - END).normalized()                             # outside line, through the window centre
S1 = Vector((3.95, -0.55, 1.65))                            # close on you
W_in = WIN + dl * 0.7
# path: cubic from S1 to W_in (arriving along -dl), then straight out through the window to END; sampled by arc length
def cubic(a, b, c, d, t): return a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3
pts = [cubic(S1, S1 + Vector((1.1, -1.4, 0.15)), W_in + dl * 1.4 + Vector((0.5, 0, 0)), W_in, i / 60) for i in range(61)]   # swing right (reveal Mervin), then out the window
pts += [W_in.lerp(END, i / 120) for i in range(1, 121)]
acc = [0.0]
for p0, p1 in zip(pts, pts[1:]): acc.append(acc[-1] + (p1 - p0).length)
Ltot = acc[-1]; D_WIN = acc[60] + 0.7
def at(dist):
    for i in range(1, len(acc)):
        if acc[i] >= dist:
            t = (dist - acc[i - 1]) / max(1e-6, acc[i] - acc[i - 1]); return pts[i - 1].lerp(pts[i], t)
    return pts[-1]
cam = LP.camera(S1, HEAD0, 26); cpath = []
for f in range(1, FRAMES + 1):
    u = T.ease((f - 1) / (FRAMES - 1)); c0 = 2.0
    dist = c0 * ((1 + Ltot / c0) ** u - 1)
    loc = at(dist)
    look = HEAD0.lerp(ACT, T.ease((f - 5) / 15)).lerp(LOOK_OUT, T.ease((dist - D_WIN) / 12.0))   # pan to the room by f20, then to the house
    LP.cam_key(cam, f, loc, look, lens=24); cpath.append(loc.copy())
LP.snowfall('snow', Vector((4.5, -19.0, 4.0)), (34, 29, 14), 900, FRAMES, avoid=cpath[::2], avoid_r=0.9)
import kit_q1 as K1
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)       # LP.smoke drifts off the chimney in long shots
K1.fix_gables()                                                   # world gable_house(ridge='x') leaves gable ends open
LP.moon(END, Vector((0.35, 0.8, 0.5)), dist=420, r=30)

LP.finish()
# camera: keep the per-frame path exact (no overshoot through the window frame)
for fc in LP.fcurves(cam):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

if os.environ.get('Q4HIDE'):
    for n in os.environ['Q4HIDE'].split(','): K.hide(n)
if mode == 'who':                                         # debug: which meshes sit by the window, inside the room
    bpy.context.view_layer.update()
    for n in ('SweaterSleeve1', 'SweaterSleeve-1', 'SweaterCuff-1'):
        o = bpy.data.objects[n]; vs = [o.matrix_world @ v.co for v in o.data.vertices]
        print('BB', n, [round(min(v[i] for v in vs), 2) for i in range(3)], [round(max(v[i] for v in vs), 2) for i in range(3)])
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render:
            c = o.matrix_world.translation
            if 2.4 < c.x < 3.6 and -3.3 < c.y < -1.5 and 0.5 < c.z < 3.5: print('WHO', o.name, tuple(round(v, 2) for v in c), o.active_material.name if o.active_material else None)
    sys.exit(0)
if mode == 'proj':
    K.report(cam, dict(head=lambda: you.head.matrix_world @ Vector((0, 0, 0.2)), duckTop=lambda: ducks[-1].matrix_world.translation,
                       goose=lambda: g.head.matrix_world.translation, mervin=lambda: mv.head.matrix_world.translation,
                       house_top=Vector((6.0, 0, 12.0)), house_bl=Vector((2.3, -3.2, 0))), [1, 10, 20, 24, 26, 28, 32, 40, FRAMES])
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
