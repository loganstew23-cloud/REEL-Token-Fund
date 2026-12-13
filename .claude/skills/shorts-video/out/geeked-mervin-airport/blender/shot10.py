"""SHOT 10 (35.30-38.98 s): He hugs a trash can, screaming the plane is broken, too geeked to board.
Gate 17, wide, camera at waist height (three-quarter from Mervin's left). Mervin leaps on the dented trash can and clamps
arms + legs round it (lid pops off, a banana peel, a fish skeleton and a soda cup fly out), screaming, red eyes huge.
You grab his ankles and yank him towards the jet-bridge door: he tips flat and stretches out like a flag, flapping,
still clamped to the can. The goose pecks his boot. Travellers in pink chairs stare (one drops a giant pretzel, one films).
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, lowpoly as LP
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 48; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
gt = W.gate(); K.plane_clear(gt)
T.anim_setup(FRAMES)
G = W.GATE; plane = gt['plane']; can = gt['can']
C = can.location.copy()
DOOR = gt['door'].location.copy()
u = Vector((DOOR.x - C.x, DOOR.y - C.y, 0)).normalized()        # can -> jet-bridge door
XL = Vector((u.y, -u.x, 0))                                         # Mervin's left (towards the room / camera)
RZ = math.degrees(math.atan2(-u.x, u.y))                            # facing -u (towards the can)
FLAG_Z = 0.86

# ---- the wing outside keeps bobbing in the wind (continuity with shot 9)
for f in range(1, FRAMES + 1, 6):
    plane.bend(f, 9 * math.sin(f / 12 * 2 * math.pi) + 3)

# ---- Mervin rig: pivot at the can rim (towards the door), tilt empty rotates about Mervin's left axis (0 = upright koala
# hug, 90 = lying face-down flat like a flag pointing at the door), its local Z scale stretches him.
piv = LP.empty('MvPiv', C + u * 0.36 + Vector((0, 0, FLAG_Z)), None, (0, 0, rad(RZ)))
tilt = LP.empty('MvTilt', (0, 0, 0), piv)
mv = W.mervin(); mv.root.parent = tilt
ARMS_HUG = {'L': (80, 18, 70, 0), 'R': (80, 18, 70, 0)}
ARMS_UP = {'L': (172, 12, 25, 0), 'R': (172, 12, 25, 0)}
LEG_WRAP = {'L': (78, 42, 100), 'R': (78, 42, 100)}
LEG_STR = {'L': (0, 3, 0), 'R': (0, 3, 0)}

def MV(f, a, root, sc=1.0, lean=0, side=0, nod=0, turn=0, tilt_=0, arms=None, legs=None, expr='yell', eyes='wide', look=(0, 0), bob=0.0, yaw=0.0, roll=0.0):
    tilt.rotation_euler = (rad(a), rad(yaw), 0); tilt.scale = (1, 1, sc)
    tilt.keyframe_insert('rotation_euler', frame=f); tilt.keyframe_insert('scale', frame=f)
    mv.root.location = Vector(root); mv.root.rotation_euler = (0, 0, rad(roll)); mv.bob(bob)
    mv.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt_, arms=arms, legs=legs)
    mv.expr(expr, eyes=eyes); mv.look_at(*look); mv.key(f)

STAND = (0, 0.75, -FLAG_Z)              # standing on the carpet behind the can (f1)
KOALA = (0, 0.3, -FLAG_Z - 0.62)        # hips at ~0.62 m, legs round the can
FLAG = (0, 0.06, -2.2)                 # lying along the tilt Z, hands at the pivot
# 1-2 frozen stiff (end of shot 9) -> 3 crouch -> 5 leap + clamp -> trembling scream -> 14 ankles grabbed -> 16-19 yanked flat
MV(1, 0, STAND, lean=2, nod=-4, arms={'L': (10, 25, 5), 'R': (10, 25, 5)}, legs={'L': (0, 4, 0), 'R': (0, 4, 0)}, expr='open', eyes='wide', look=(0.2, 0.3))
MV(3, 0, STAND, bob=-0.2, lean=-15, nod=8, arms={'L': (-30, 20, 20), 'R': (-30, 20, 20)}, legs={'L': (35, 6, 60), 'R': (35, 6, 60)}, expr='open', eyes='wide')
MV(5, 0, (0, 0.35, -FLAG_Z - 0.45), lean=-42, nod=18, turn=20, arms=ARMS_HUG, legs=LEG_WRAP, expr='yell', eyes='wide', look=(0.3, 0.2))
for i, f in enumerate((7, 9, 11, 13)):      # trembling scream on the can
    sh = 1 if i % 2 else -1
    MV(f, 0, (sh * 0.03, 0.3, -FLAG_Z - 0.62 + 0.03 * sh), lean=-36 + 4 * sh, side=5 * sh, nod=14, turn=24 + 8 * sh, tilt_=6 * sh,
       arms=ARMS_HUG, legs=LEG_WRAP, expr='yell', eyes='wide', look=(0.35, 0.25))
MV(15, 4, (0, 0.28, -FLAG_Z - 0.66), lean=-34, side=-6, nod=16, turn=22, arms=ARMS_HUG,
   legs={'L': (40, 10, 30), 'R': (40, 10, 30)}, expr='yell', eyes='wide', look=(0.4, 0.2))
MV(17, 55, (0, 0.18, -1.8), sc=1.08, lean=-10, nod=30, arms={'L': (140, 14, 40), 'R': (140, 14, 40)}, legs=LEG_STR, expr='yell', eyes='wide', look=(0.4, 0.4), roll=15)
MV(19, 92, FLAG, sc=1.38, lean=4, nod=68, turn=10, arms=ARMS_UP, legs=LEG_STR, expr='yell', eyes='wide', look=(0.4, 0.5), roll=8)
MV(21, 88, FLAG, sc=1.24, lean=-2, nod=66, turn=12, arms=ARMS_UP, legs=LEG_STR, expr='yell', eyes='wide', look=(0.4, 0.5), roll=10)
# flapping like a flag in the wind: body ripples side to side, legs wave, stretch pulses with each yank
for i, f in enumerate(list(range(23, FRAMES, 3)) + [FRAMES]):
    sh = 1 if i % 2 else -1; yank = f in (32, 35)
    MV(f, 90 + 2 * sh, FLAG, sc=1.42 if yank else 1.3 + 0.03 * sh, lean=-3 * sh, side=7 * sh, nod=68 + 4 * sh, turn=12 + 6 * sh, tilt_=5 * sh,
       arms=ARMS_UP, legs={'L': (6 * sh, 3, 8), 'R': (-6 * sh, 3, 8)}, expr='yell', eyes='wide', look=(0.4, 0.5), yaw=6 * sh, roll=10 + 4 * sh)
for i, f in enumerate((1, 3, 5, 7, 9, 11, 13, 16, 19, 22, 26, 30, 34, 38, FRAMES)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * (0.5 if f < 4 else 1.6), phase=i * 0.9)

# ---- the can: shudders when he lands on it; lid pops off and spins down onto the carpet; trash flies out
lid = bpy.data.objects['Gate_can_lid']
for f, a in ((1, 0), (4, 0), (5, -5), (6, 4), (7, -3), (9, 2), (11, -2), (13, 1), (15, 0), (17, -6), (19, 4), (21, -2), (24, 0)):
    can.rotation_euler = (0, rad(a), 0); can.keyframe_insert('rotation_euler', frame=f)
lid_rest = Vector((0, 0, 0.92))
K.key_tf(lid, 1, loc=lid_rest, rot=(0, 0, 0)); K.key_tf(lid, 4, loc=lid_rest, rot=(0, 0, 0))
LIDLAND = C + (-u * 0.6 - XL * 1.0) + Vector((0, 0, 0.07))
# lid is a child of the can: convert world landing point into can space
Mi = can.matrix_world.inverted() if False else None
def to_can(p): return Vector(p) - C
for f, t, h in ((5, 0.0, 0.0), (6, 0.25, 0.8), (7, 0.5, 1.15), (8, 0.75, 0.8), (9, 1.0, 0.0)):
    p = lid_rest.lerp(to_can(LIDLAND), t) + Vector((0, 0, h))
    K.key_tf(lid, f, loc=p, rot=(rad(260 * t), rad(120 * t), rad(300 * t)))
for f, rx in ((9, (rad(180), 0, 0)), (10, (rad(186), rad(8), 0)), (11, (rad(176), rad(-5), 0)), (12, (rad(182), rad(3), 0)), (13, (rad(180), 0, 0))):
    K.key_tf(lid, f, loc=to_can(LIDLAND) + Vector((0, 0, 0.0)), rot=rx)
bits = K.trash_bits('Trash', C + Vector((0, 0, 0.7)))
K.toss(bits['banana'], 5, 11, C + Vector((0, 0, 0.8)), C - u * 1.3 + XL * 0.3, h=1.3, spin=(0, 300, 540), land_rot=(0, 0, 40))
K.toss(bits['fish'], 6, 12, C + Vector((0, 0, 0.8)), C - u * 0.5 + XL * 1.5 + Vector((0, 0, 0.02)), h=1.0, spin=(720, 0, 200), land_rot=(0, 0, 70))
K.toss(bits['cup'], 5, 10, C + Vector((0, 0, 0.8)), C + XL * 0.8 + u * 0.3, h=0.9, spin=(400, 300, 0), land_rot=(90, 0, 30))
for o in bits.values():                     # hidden inside the can until it pops
    K.key_vis(o, 1, False); K.key_vis(o, 5, True)

# ---- you: walk in from the door, grab his ankles (f14), lean back and yank, braced legs
yo = W.you()
def ankle(f):
    s.frame_set(f); bpy.context.view_layer.update()
    a = (mv.leg['L'][2].matrix_world.translation + mv.leg['R'][2].matrix_world.translation) / 2
    return a
RY = RZ
def YOU(f, root_xy, lean, arms, legs, expr='yell', eyes='open', bob=0.0, nod=0, turn=0, side=0):
    yo.place(Vector((root_xy.x, root_xy.y, 0)), RY); yo.bob(bob)
    yo.pose(lean=lean, nod=nod, turn=turn, side=side, arms=arms, legs=legs); yo.expr(expr, eyes=eyes); yo.key(f)
PULL_A = {'L': (62, 6, 0), 'R': (62, 6, 0)}
PULL_L = {'L': (-22, 4, 10), 'R': (30, 4, 25)}
start = C + u * 4.6
YOU(1, start, 0, {'L': (10, 15, 20), 'R': (10, 15, 20)}, {'L': (0, 0, 0), 'R': (0, 0, 0)}, expr='open', eyes='wide')
yo.walk(3, 11, start, C + u * 3.3, rot_z=RY, step=4, arms_swing=40, leg_swing=30)
# grab + yank: hands placed on the ankles by measuring where the mittens are
YK = ([(13, -25, -0.08, {'L': (20, 4, 30), 'R': (-10, 4, 20)}, 'open'), (15, 18, -0.1, PULL_L, 'yell'),
                               (17, 30, -0.12, PULL_L, 'yell'), (19, 26, -0.1, PULL_L, 'yell'), (21, 22, -0.09, PULL_L, 'yell')] +
                              [(f, 24 + (6 if (f in (32, 35)) else 0) + (2 if i % 2 else -2), -0.1, PULL_L, 'yell') for i, f in enumerate(list(range(23, FRAMES, 3)) + [FRAMES])])
for f, lean, bob, legs, ex in YK:
    YOU(f, C + u * 3.3, lean, PULL_A, legs, expr=ex, eyes='shut' if f in (17, 32, 35) else 'open', bob=bob, side=3 if f % 2 else -3)
    s.frame_set(f); bpy.context.view_layer.update()
    hand = (yo.arm['L'][2].matrix_world.translation + yo.arm['R'][2].matrix_world.translation) / 2
    tgt = ankle(f) + u * 0.12
    d = tgt - hand; r = yo.root.location + Vector((d.x, d.y, 0))
    YOU(f, r, lean, PULL_A, legs, expr=ex, eyes='shut' if f in (17, 32, 35) else 'open', bob=bob, side=3 if f % 2 else -3)

# ---- the goose: waddles after you, then pecks Mervin's boot again and again
gs = W.goose()
def boot(f): return ankle(f)
g0 = C + u * 5.2 + XL * 0.6
for f, p, kw in ((1, g0, dict(neck=10, head=-5)), (5, C + u * 4.4 + XL * 0.7, dict(neck=5, step=1, lean=8)), (9, C + u * 3.6 + XL * 0.75, dict(neck=0, step=-1, lean=8)),
                 (13, C + u * 3.0 + XL * 0.7, dict(neck=20, head=-15, beak=40, wings=60))):
    gs.place(Vector((p.x, p.y, 0)), RZ - 80); gs.pose(**kw); gs.key(f)
for i, f in enumerate(list(range(16, FRAMES, 3)) + [FRAMES]):
    b = boot(f); p = b + XL * 0.55 - u * 0.05
    gs.place(Vector((p.x, p.y, 0)), RZ - 90)
    if i % 2 == 0: gs.pose(neck=-55, head=35, lean=25, beak=30, wings=25)        # peck
    else: gs.pose(neck=15, head=-10, lean=-5, beak=0, wings=10)
    gs.key(f)

# ---- travellers in a pink chair row by the jet-bridge door: they turn and stare
seats = K.chair_row('Q4Chairs', G.x + 4.6, G.y + 5.55, 4)
tr = []
for i, (si, hs) in enumerate(((0, 1.1), (1, 0.85), (3, 1.0))):
    c = W.neighbour(i + 1, hs); tr.append((c, seats[si]))
W_ = tr
K.sun_hat(tr[0][0]); K.neck_pillow(tr[1][0])
prz = K.pretzel('Pretzel', tr[1][0].arm['R'][2], (0, -0.06, -0.1))
ph, flash = K.phone('Phone', tr[2][0].arm['L'][2])
for c, seat in tr:
    W_dir = (C + u * 1.5) - seat
    look_turn = -40
    K.sit(c, seat, 0, 1, turn=0, arms={'L': (30, 10, 70), 'R': (30, 10, 70)})
K.sit(tr[1][0], tr[1][1], 0, 1, arms={'L': (30, 10, 60), 'R': (40, 15, 100)}, expr='open')
K.sit(tr[2][0], tr[2][1], 0, 1, arms={'L': (40, 10, 60), 'R': (30, 10, 60)})
for k, (c, seat) in enumerate(tr):
    f0 = 6 + 2 * k
    arms_ = {'L': (30, 10, 70), 'R': (30, 10, 70)}
    if k == 1: arms_ = {'L': (30, 10, 60), 'R': (40, 15, 100)}
    if k == 2: arms_ = {'L': (100, 25, 60), 'R': (30, 10, 60)}       # phone up, filming
    K.sit(c, seat, 0, f0 - 1, turn=0, arms=arms_ if k != 2 else {'L': (40, 10, 60), 'R': (30, 10, 60)})
    K.sit(c, seat, 0, f0 + 1, turn=-58, nod=-6, lean=-8, arms=arms_, expr='wide', eyes='wide')
    K.sit(c, seat, 0, FRAMES, turn=-62, nod=-4, lean=-10, arms=arms_, expr='wide' if k != 0 else 'open', eyes='wide')
# the pretzel guy's jaw drops and the giant pretzel falls on the carpet
K.key_vis(prz, 1, True)
pz_land = tr[1][1] + Vector((-0.25, -0.5, 0.05))
for o in [prz]:
    pass
fl_on = [f for f in range(12, FRAMES + 1, 4)]
for f in range(1, FRAMES + 1):
    flash.hide_render = not (f in fl_on); flash.keyframe_insert('hide_render', frame=f)

# ---- light: warm key on the action from the camera side + pink bounce from the chairs
LP.area('Q4Key', C + XL * 3.5 - u * 1.5 + Vector((0, 0, 3.0)), C + u * 1.4 + Vector((0, 0, 0.8)), energy=420, rgb=(1.0, 0.9, 0.75), size=3)

# ---- camera: waist height, three-quarter from Mervin's left; slow push in + drift towards the door
cam = LP.camera((0, 0, 0), (0, 0, 0), 18)
LP.cam_key(cam, 1, C - u * 2.3 + XL * 1.9 + Vector((0, 0, 1.55)), C + u * 1.2 + Vector((0, 0, 1.2)), lens=21)
LP.cam_key(cam, 16, C - u * 2.1 + XL * 1.75 + Vector((0, 0, 1.5)), C + u * 1.5 + Vector((0, 0, 1.0)), lens=21)
LP.cam_key(cam, FRAMES, C - u * 1.9 + XL * 1.6 + Vector((0, 0, 1.45)), C + u * 1.6 + Vector((0, 0, 0.95)), lens=22)

if os.environ.get('Q4REPORT'):
    K.report(cam, {'head': lambda: mv.head.matrix_world.translation, 'can': C, 'ankle': lambda: ankle(s.frame_current),
                   'you': lambda: yo.head.matrix_world.translation, 'goose': lambda: gs.head.matrix_world.translation,
                   'tr0': lambda: tr[0][0].head.matrix_world.translation, 'tr2': lambda: tr[2][0].head.matrix_world.translation,
                   'door': DOOR}, [1, 5, 13, 19, 26, FRAMES])

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
