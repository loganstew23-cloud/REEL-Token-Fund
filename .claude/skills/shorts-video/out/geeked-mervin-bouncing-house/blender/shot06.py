"""SHOT 06 (18.87-22.27 s): "Even your house is geeked," you laugh, and the street laughs.
Day. Low and wide from the road: you on the sidewalk in front of Mervin's still-wobbling house, the street running off to
the right. You point at the house and talk ("even your house is geeked"), then crack up: bend over, slap your knee, cap
flopping, the goose honk-laughs at your feet. On "the street laughs" the neighbours on their lawns and porches burst out one
after another: bend, slap knees, point at Mervin's house; one rolls on the grass. Mervin giggles and waves from his window,
the 3 raccoons roll about between the balls, and the house slowly stops wobbling. Camera: slow low push + pan right.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K
import prev_k1 as K1
import prev_k2 as P2

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 41; KEYF = dict(a=1, b=20, c=FRAMES)
rad = math.radians
LAUGH = 17                       # "...geeked," -> you laugh
STREET = 25                      # "and the street laughs"

s = W.setup(spp, pct, 'day')
st = W.street(); K1.fix_gables()
H = st['mervin']; root = bpy.data.objects['MervinHouse']
K.holes_walls([K.WIN3_HOLE]); K.open_window(H['windows'][3])
UZ = K.upstairs(root)
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the wobble continues from shot 5 and dies away by f38
T_OF = lambda f: 46.0 + f
K.key_wobble(H, FRAMES, T_OF, fade_end=T_OF(38))
K.smoke_follow('smoke', H, FRAMES)

# ---------------------------------------------------------------- YOU: point + talk, then crack up: bend, knee slaps, cap flops
y = W.you(); YF = Vector((1.35, -5.75, 0.08)); YRZ = -38
LRZ = 4                          # laughing: turned 3/4 so the bend reads as a silhouette
def YP(f, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, legs=None, ex='neutral', eyes=None, bob=0.0, key=True, rz=None):
    y.place(YF, YRZ if rz is None else rz); y.bob(bob)
    y.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs or {'L': (4, 6, 6), 'R': (-4, 6, 6)})
    y.expr(ex, eyes=eyes)
    if key: y.key(f)
# solve the knee slap (right mitten onto the right knee) in the bent laugh pose before any keys
BENT = dict(rz=LRZ, lean=50, nod=-24, tilt=8, ex='laugh', bob=-0.06, legs={'L': (14, 8, 24), 'R': (14, 8, 24)})
YP(0, arms={'L': (30, 40, 60), 'R': (20, 10, 30)}, key=False, **BENT); bpy.context.view_layer.update()
knee = y.leg['R'][0].matrix_world.translation.lerp(y.leg['R'][1].matrix_world.translation, 0.8) + (y.root.matrix_world.to_3x3() @ Vector((0, -0.12, 0.0)))
SLAP, e = K.reach2(y, 'R', knee, lambda a: YP(0, arms={'L': (30, 40, 60), 'R': a}, key=False, **BENT))
print('slap err', round(e, 3), [round(v) for v in SLAP])
talk = [(1, 'open', 0), (3, 'neutral', 1), (5, 'open', 0), (7, 'smile', 1), (9, 'open', 0), (11, 'neutral', 1), (13, 'open', 0), (15, 'smile', 1)]
for f, ex, k in talk:
    YP(f, lean=-4, nod=-10, turn=30 if k else 38, tilt=6 if k else -4, arms={'L': (-15 + 6 * k, 95, 5), 'R': (20 + 8 * k, 10, 40)}, ex=ex,
       bob=0.01 * k)
YP(LAUGH - 1, rz=LRZ * 0.6 + YRZ * 0.4, lean=-10, nod=-22, turn=-10, arms={'L': (40, 60, 90), 'R': (40, 30, 90)}, ex='smile', eyes='shut', bob=0.03)      # inhale
up_ = dict(rz=LRZ, lean=26, nod=-28, tilt=-6, ex='laugh', bob=-0.02, legs={'L': (10, 8, 16), 'R': (10, 8, 16)})
for i, f in enumerate(range(LAUGH + 1, FRAMES + 1, 3)):
    if i % 2 == 0: YP(f, arms={'L': (30, 40, 60), 'R': SLAP}, **BENT)                                  # SLAP
    else: YP(f, arms={'L': (30, 25, 100), 'R': (30, 25, 100)}, turn=-14 if i % 4 == 1 else 6, **up_)     # up, shaking, mittens on the belly
for f, fl in ((1, 0.0), (LAUGH, 0.0), (LAUGH + 1, 0.6), (LAUGH + 3, 1.05), (LAUGH + 5, 0.9), (FRAMES, 1.0)):
    P2.cap_key(y, f, fl)

# ---------------------------------------------------------------- GOOSE at your feet: honk-laughs with you, wings flapping
g = W.goose(); g.place(Vector((2.65, -6.25, 0.08)), -20)
g.pose(neck=0, head=0, turn=-20); g.key(1); g.key(LAUGH)
for i, f in enumerate(range(LAUGH + 2, FRAMES + 1, 2)):
    up = i % 2 == 0
    g.pose(neck=22 if up else 8, head=-28 if up else -6, turn=-15, beak=45 if up else 8, wings=70 if up else 15, lean=-12 if up else 10); g.key(f)

# ---------------------------------------------------------------- NEIGHBOURS: burst out laughing one after another, pointing at the house
HOUSE = Vector((5.5, 0.0, 4.0))
NB = [  # (index, feet, height scale, start offset, act)
    (0, Vector((9.7, -4.5, 0.0)), 0.95, 0, 'point'),
    (1, Vector((11.3, -5.75, 0.08)), 1.15, 2, 'slap'),
    (2, Vector((12.8, -3.7, 0.0)), 0.9, 1, 'point'),
    (3, Vector((14.6, -5.4, 0.08)), 1.2, 3, 'slap'),
    (4, Vector((16.0, -3.4, 0.0)), 1.0, 4, 'roll'),
    (5, Vector((18.0, -4.6, 0.0)), 1.05, 5, 'point')]
CAM0 = Vector((-3.2, -9.4, 0.6))                    # the street lamp at x -1.5 stays just off the left edge
nbs = []
for i, loc, hs, off, act in NB:
    c = W.neighbour(i, hs); nbs.append(c)
    d = HOUSE - loc; rz_house = math.degrees(math.atan2(d.x, -d.y)); d = CAM0 - loc; rz_cam = math.degrees(math.atan2(d.x, -d.y))
    rz = rz_house * 0.35 + rz_cam * 0.65                       # mostly to the camera, a bit towards the house
    def NP(f, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, ex='neutral', eyes=None, bob=0.0, legs=None, roll=None, c=c, loc=loc, rz=rz):
        c.place(loc, rz); c.bob(bob)
        if roll is not None:
            c.root.rotation_euler = (rad(roll[0]), rad(roll[1]), rad(rz)); c.root.location = loc + Vector((0, 0, roll[2]))
        c.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs); c.expr(ex, eyes=eyes); c.key(f)
    # turned towards the house, watching it wobble (hands on hips / chin)
    NP(1, nod=-6, turn=12, arms={'L': (10, 30, 70), 'R': (10, 30, 70)})
    NP(STREET - 3 + off, nod=-8, turn=14, tilt=6, arms={'L': (10, 30, 70), 'R': (10, 30, 70)}, ex='smile')
    f0 = STREET + off
    NP(f0, lean=-8, nod=-18, arms={'L': (60, 40, 80), 'R': (60, 40, 80)}, ex='open', eyes='wide', bob=0.04)       # snort, rear back
    for k, f in enumerate(range(f0 + 2, FRAMES + 1, 3)):
        hi = k % 2 == 0
        if act == 'point':
            NP(f, lean=30 if hi else 18, nod=-22, turn=26, tilt=8 if hi else -8, bob=-0.03 if hi else 0.0, ex='laugh' if hi else 'yell',
               arms={'L': (95, 35, 5), 'R': (25, 10, 20) if hi else (50, 20, 70)}, legs={'L': (10, 6, 16), 'R': (10, 6, 16)})
        elif act == 'slap':
            NP(f, lean=44 if hi else 22, nod=-24, turn=10, tilt=-8 if hi else 8, bob=-0.05 if hi else 0.0, ex='laugh' if hi else 'yell',
               arms={'L': (18, 12, 12) if hi else (70, 30, 80), 'R': (18, 12, 12) if hi else (70, 30, 80)}, legs={'L': (16, 8, 26), 'R': (16, 8, 26)})
        else:   # 'roll': laughing so hard he drops onto his back and kicks his legs
            if k == 0: NP(f, lean=40, nod=-20, ex='laugh', bob=-0.25, arms={'L': (30, 20, 60), 'R': (30, 20, 60)}, legs={'L': (60, 10, 90), 'R': (60, 10, 90)})
            else:
                NP(f, lean=-10, nod=-10, ex='laugh', arms={'L': (160, 40, 20) if hi else (120, 60, 40), 'R': (20, 30, 50)},
                   legs={'L': (80 if hi else 40, 10, 60), 'R': (40 if hi else 80, 10, 60)}, roll=(-88, 8 if hi else -8, 0.32))
    nbs[-1].act = act

# ---------------------------------------------------------------- MERVIN giggles + waves in the window; RACCOONS roll about laughing
mv = W.mervin(); K.local(mv, root); MLOC = Vector((2.2, -2.38, UZ))
for k, f in enumerate(range(1, FRAMES + 1, 3)):
    r, _, _ = K.wobble_at(T_OF(f), T_OF(38)); hi = k % 2 == 0
    mv.place(MLOC, 0); mv.bob(0.03 if hi else -0.02)
    mv.pose(lean=-(42 if hi else 36), nod=26, side=-r * 1.6, tilt=-r * 2.2 + (8 if hi else -8),
            arms={'R': (150, 45, 25 if hi else 75), 'L': (60, 30, 40)}, legs={'L': (0, 5, 0), 'R': (0, 5, 0)})
    mv.expr('laugh' if hi else 'smile', eyes='shut' if hi else None); K.pupils(mv, (0.6, 0.5), (-0.6, -0.4)); mv.key(f)
    W.duck_wobble(mv, f, amp=(1 if hi else -1) * 0.8 + r * 0.35, phase=k * 0.9)
RC = K.raccoons([(3.6, -3.0), (6.72, -3.05), (7.78, -3.0)], s=0.85)
for i, r in enumerate(RC):
    K.racc_key(r, 1, nod=0, turn=-20 + i * 20)
    K.racc_key(r, STREET - 1 + i, nod=-10, turn=0, tail=-100)
    for k, f in enumerate(range(STREET + 1 + i, FRAMES + 1, 3)):     # rolled on their backs, paws up, tails thumping
        K.racc_key(r, f, z=0.05 if k % 2 else 0.0, nod=-25 if k % 2 else 10, roll=(-70 if k % 2 else -55) * (1 if i % 2 else -1),
                   tail=-60 if k % 2 else -140)

# ---------------------------------------------------------------- light + camera: low on the road, slow push in + pan right to the neighbours
LP.area('StreetFill', Vector((4.0, -14.0, 6.0)), Vector((6.0, -4.0, 1.5)), energy=500, rgb=(1.0, 0.9, 0.78), size=6)
LP.area('YouKey', YF + Vector((-1.8, -3.0, 2.2)), YF + Vector((0, 0, 0.9)), energy=120, rgb=(1.0, 0.88, 0.72), size=2)
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LP.cam_key(cam, 1, CAM0, Vector((5.4, -3.6, 3.8)), lens=19)
LP.cam_key(cam, LAUGH, CAM0 + Vector((0.15, 0.2, 0.0)), Vector((5.6, -3.6, 3.6)), lens=19)
LP.cam_key(cam, STREET + 4, CAM0 + Vector((0.3, 0.3, 0.05)), Vector((7.4, -4.2, 3.3)), lens=20)
LP.cam_key(cam, FRAMES, CAM0 + Vector((0.45, 0.45, 0.08)), Vector((8.6, -4.2, 2.9)), lens=23)
for k in range(2):                 # leaves drift across the lawn
    K.leaves_burst(f'DLeaf{k}_', (3.0 + 8 * k, -4.6, 0.0), 4 + 14 * k, n=5, seed=20 + k, spread=(3.0, 0.8), up=0.9, life=18)

LP.finish()
if os.environ.get('DRY'):
    pts = [('lamp', Vector((-1.5, -6.6, 2.5))), ('you', lambda: y.head.matrix_world.translation), ('ridge', lambda: Vector(H['ridge'])), ('merv', lambda: mv.head.matrix_world.translation),
           ('goose', lambda: g.head.matrix_world.translation)] + [(f'nb{i}', (lambda c=c: c.head.matrix_world.translation)) for i, c in enumerate(nbs)]
    K.screen(cam, pts, [1, LAUGH, 20, STREET + 4, 33, FRAMES], s)
    raise SystemExit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
