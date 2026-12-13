"""SHOT 05 (14.99-18.87 s): When a garbage truck rumbles past, Mervin's house wobbles like jelly.
Day. Wide, from across the road at road level, camera almost still (slow push + a little rumble shake). The green garbage
truck (7 on its door) rumbles past left to right, bouncing, wheels spinning, exhaust puffing, kicking up leaves; its rumble
sets Mervin's house wobbling side to side like jelly on its 40 red balls (balls squash, chimney sways late, smoke sways
along). Mervin leans out of the upper-right window waving, then giggles "wheee" as the house sways; the goose on the crate
steps honks at the truck; the 3 raccoons in the ball gaps bob along.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K
import prev_k1 as K1

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 47; KEYF = dict(a=1, b=24, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street(); K1.fix_gables()
H = st['mervin']; root = bpy.data.objects['MervinHouse']; fl = H['float']
K.holes_walls([K.WIN3_HOLE]); K.open_window(H['windows'][3])
UZ = K.upstairs(root)
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the wobble (shared with shot 6: one continuous motion)
K.key_wobble(H, FRAMES, lambda f: float(f))
K.smoke_follow('smoke', H, FRAMES)

# ---------------------------------------------------------------- garbage truck: rumbles past left to right in the house-side lane
TY = -8.25
tr = W.garbage_truck('Truck', (X0 if False else -2.84, TY, 0))
X0, X1 = -2.84, 32.6                                   # f1 .. FRAMES, a steady 0.77 m per key: in frame f3-f22
xf = lambda f: X0 + (X1 - X0) * (f - 1) / (FRAMES - 1)
for f in range(1, FRAMES + 1):
    tr.location = (xf(f), TY, 0.04 * (1 if f % 2 else -1) + 0.02)   # rumble: the whole truck judders
    tr.rotation_euler = (rad(0.8 * (1 if f % 4 < 2 else -1)), rad(0.6 * (1 if f % 3 else -1)), 0)
    tr.keyframe_insert('location', frame=f); tr.keyframe_insert('rotation_euler', frame=f)
LP.LINEAR.add(tr.name)
for i in range(6):
    w = bpy.data.objects[f'Truck_w{i}']
    for f in (1, FRAMES):
        w.rotation_euler = (rad(90), (xf(f) - X0) / 0.55, 0); w.keyframe_insert('rotation_euler', frame=f)
    LP.LINEAR.add(w.name)
for f in range(1, FRAMES + 1, 2):                        # beacon blinks
    b = bpy.data.objects['Truck_beacon']; sc = 1.3 if (f // 2) % 2 else 0.7; b.scale = (sc, sc, sc); b.keyframe_insert('scale', frame=f)
pipe = LP.empty('Truck_pipeTop', (2.05, 1.0, 3.35), tr)
LP.cyl('Truck_pipe', 0.09, 0.09, 1.0, (2.05, 1.0, 2.85), LP.mat('NeedleSteel', '#c9ced6', metal=0.6, rough=0.3), seg=6, parent=tr)
K.exhaust('Exh', pipe, 1, FRAMES - 4, every=2)
for k, x in enumerate((-6.0, 0.5, 6.5, 12.5)):          # leaves whirl up behind it along the road edge
    f0 = 1 + round((x - X0) / ((X1 - X0) / (FRAMES - 1)))
    K.leaves_burst(f'TLeaf{k}_', (x - 2.0, -6.9, 0.0), f0, n=6, seed=k + 3, spread=(1.6, 0.4), up=1.4, life=12)

# ---------------------------------------------------------------- Mervin leans out of the upper-right window: waves, then rides the wobble giggling
mv = W.mervin(); K.local(mv, root)
WX = 2.15 + 0.05
MLOC = Vector((WX, -2.38, UZ))
def MP(f, lean=40, nod=-30, turn=0, tilt=0, side=0, arms=None, ex='smile', eyes=None, pl=(0, 0), pr=(0, 0), bob=0.0):
    mv.place(MLOC, 0); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs={'L': (0, 5, 0), 'R': (0, 5, 0)})
    mv.expr(ex, eyes=eyes); K.pupils(mv, pl, pr); mv.key(f)
SILL = {'L': (60, 30, 40)}
wave = lambda k: {'R': (150, 40, 30 if k % 2 else 75), 'L': (70, 25, 50)}
MP(1, arms=wave(0), pl=(0.4, 0.3), pr=(-0.3, -0.3))
for k, f in enumerate(range(3, 14, 3)):                 # slow floppy waves at the street
    MP(f, arms=wave(k + 1), side=4 if k % 2 else -4, tilt=6 if k % 2 else -6, pl=(0.5, 0.3), pr=(-0.4, -0.3))
# the rumble arrives: grabs the sill, eyes pop, then giggles riding the sway
MP(15, arms={'R': (60, 30, 40), 'L': (60, 30, 40)}, ex='wide', lean=34, nod=-24)
for k, f in enumerate(range(18, FRAMES + 1, 4)):
    r, _, _ = K.wobble_at(f)
    MP(f, arms={'R': (150, 50, 20) if k % 2 else (60, 30, 40), 'L': (60, 30, 40) if k % 2 else (150, 50, 20)},
       ex='laugh' if k % 2 == 0 else 'smile', eyes='shut' if k % 2 == 0 else None,
       side=-r * 1.6, tilt=-r * 2.2, lean=40 + (4 if k % 2 else -2), bob=0.03 if k % 2 else -0.02, pl=(0.6, 0.5), pr=(-0.6, -0.4))
for i, f in enumerate(list(range(1, FRAMES + 1, 3)) + [FRAMES]):
    r, _, _ = K.wobble_at(f)
    W.duck_wobble(mv, f, amp=(1 if i % 2 else -1) * 0.7 + r * 0.35, phase=i * 0.9)

# ---------------------------------------------------------------- goose on the top crate step: honks at the truck, head follows it
g = W.goose(); g.place(Vector((6.0, -3.45, 1.14)), 0)
def tr_turn(f):
    d = Vector((xf(f) + 2.5 - 6.0, TY + 3.45)); return max(-80, min(80, math.degrees(math.atan2(d.x, -d.y))))
for f, kw in ((1, dict(neck=-8)), (8, dict(neck=0)), (12, dict(neck=14, head=-12, beak=35, wings=55, lean=-10)), (14, dict(neck=6, beak=0, wings=10)),
              (17, dict(neck=16, head=-14, beak=40, wings=60, lean=-12)), (19, dict(neck=8, beak=5, wings=15)), (22, dict(neck=18, head=-16, beak=40, wings=70, lean=-12)),
              (25, dict(neck=5, beak=0, wings=0)), (32, dict(neck=-5, head=6, wings=20, lean=10)), (38, dict(neck=0, head=4, wings=0)), (FRAMES, dict(neck=4))):
    g.pose(turn=tr_turn(f), **kw); g.key(f)

# ---------------------------------------------------------------- 3 raccoons in the front gaps of the ball bed, bobbing with the wobble
RC = K.raccoons([(3.6, -3.0), (6.72, -3.05), (7.78, -3.0)], s=0.85)
for i, r in enumerate(RC):
    for f in range(1, FRAMES + 1, 2):
        ro, _, _ = K.wobble_at(f - i)
        K.racc_key(r, f, z=abs(ro) * 0.012, nod=ro * 3, turn=(-25 + i * 25) if f < 14 else ro * 5, tail=-120 + ro * 6, roll=ro * 1.5)

# ---------------------------------------------------------------- camera: across the road, low, nearly still; small rumble shake as the truck passes
C = Vector((4.6, -17.6, 1.45)); L_ = Vector((5.6, 0.0, 5.9))
cam = LP.camera(C, L_, 24)
for f in range(1, FRAMES + 1):
    near = max(0.0, 1.0 - abs(xf(f) - 5.0) / 9.0)
    j = 0.035 * near * (1 if f % 2 else -1)
    p = C.lerp(Vector((4.75, -16.9, 1.5)), (f - 1) / (FRAMES - 1)) + Vector((0, 0, j))
    LP.cam_key(cam, f, p, L_ + Vector((j * 1.5, 0, 0)), lens=26)
LP.area('HouseFill', Vector((2.0, -12.0, 8.0)), Vector((5.5, -3.0, 5.0)), energy=600, rgb=(1.0, 0.9, 0.78), size=6)

LP.finish()
if os.environ.get('DRY'):
    K.screen(cam, [('ridge', Vector(H['ridge'])), ('ballL', Vector((2.4, -3.3, 0.0))), ('ballR', Vector((8.9, -3.3, 0.0))),
                   ('merv', lambda: mv.head.matrix_world.translation), ('truck', lambda: tr.matrix_world @ Vector((3.1, -1.2, 3.4))),
                   ('chim', lambda: H['chimney'].matrix_world @ Vector((0, 0, 4.1)))], [1, 12, 20, 24, 30, FRAMES], s)
    raise SystemExit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
