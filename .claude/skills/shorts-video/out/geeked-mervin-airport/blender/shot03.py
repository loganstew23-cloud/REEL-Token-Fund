"""SHOT 03 (9.74-12.78 s, 41 key frames): So you race home, and his passport is frozen in the ice tray.
Mervin's purple kitchen, day. Camera at counter height facing the lumpy fridge-freezer. You burst in from the right, panting,
jump and yank the freezer door open: icy fog pours out at the camera and blasts the goose awake in its bed. You jump again,
pull out the ice tray and hold it up: the navy passport is frozen solid in one giant ice cube. Behind you Mervin licks a neon
ice lolly (tongue out) and giggles.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 41; KEYF = dict(a=1, b=16, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
k = W.kitchen(); O = k['origin']
T.anim_setup(FRAMES)
FX, FY = O.x - 2.4, O.y + 1.75
door, tray = k['door'], k['tray']

# ---- freezer door: yanked open (negative Z swings it out towards the camera-left), overshoot + wobble
for f, a in ((1, 0), (12, 0), (13, -60), (14, -128), (15, -108), (17, -118), (19, -113), (FRAMES, -115)):
    door.rotation_euler = (0, 0, rad(a)); door.keyframe_insert('rotation_euler', frame=f)
gl = LP.point('FreezerGlow', Vector((FX, FY - 0.6, 1.75)), 0, (0.6, 0.9, 1.0), 0.3)
for f, e in ((1, 0), (12, 0), (14, 260), (20, 160), (FRAMES, 140)):
    gl.data.energy = e; gl.data.keyframe_insert('energy', frame=f)
# dumb freezer contents: two frozen rubber ducks and a frozen fish next to the tray
for i, x in enumerate((-0.38, 0.38)):
    LP.duck(f'FrozenDuck{i}', 0.16, None, (FX + x, FY + 0.05, 1.46), 15 - 30 * i)
fish = LP.ball('FrozenFish', 0.08, (FX, FY + 0.15, 1.95), LP.mat('Fish', '#7fb8d8'), None, (2.2, 0.8, 0.7), seg=6, ring=4)
LP.cyl('FrozenFishTail', 0.0, 0.08, 0.12, (FX + 0.22, FY + 0.15, 1.95), LP.mat('Fish', '#7fb8d8'), seg=4, rot=(0, rad(-90), 0)).scale = (1, 0.3, 1)

# ---- tray (with the giant cube + passport): in the freezer, then pulled out and shown to the camera
T0 = tray.location.copy()
YR_SHOW = 22
def show_pt(base, rot_deg, fwd=0.38, z=1.02):
    a = rad(rot_deg); return base + Vector((math.sin(a) * fwd, -math.cos(a) * fwd, 0)) + Vector((0, 0, z))
YS = Vector((O.x - 2.05, O.y + 0.82, 0))                    # where you stand to show the tray
TRAY = [(1, T0, 0), (19, T0, 0), (20, T0 + Vector((0, -0.25, 0.0)), 0), (22, T0 + Vector((0.1, -0.6, -0.25)), 10),
        (24, show_pt(YS, YR_SHOW, 0.42, 0.86), YR_SHOW + 8), (26, show_pt(YS, YR_SHOW, 0.4, 0.92), YR_SHOW - 6),
        (28, show_pt(YS, YR_SHOW, 0.42, 0.88), YR_SHOW + 6), (31, show_pt(YS, YR_SHOW, 0.4, 0.92), YR_SHOW - 5),
        (34, show_pt(YS, YR_SHOW, 0.42, 0.88), YR_SHOW + 4), (37, show_pt(YS, YR_SHOW, 0.4, 0.92), YR_SHOW - 4),
        (FRAMES, show_pt(YS, YR_SHOW, 0.41, 0.9), YR_SHOW)]
for f, p, rz in TRAY:
    tray.location = p; tray.rotation_euler = (rad(8 if f >= 24 else 0), 0, rad(rz))
    tray.keyframe_insert('location', frame=f); tray.keyframe_insert('rotation_euler', frame=f)

# ---- You: race in from the right, panting; jump + yank the door; jump + grab the tray; hold it up, horrified
yu = W.you(); K.neck_pillow(yu)
def Y(f, **kw): K.pose(yu, f, **kw)
def run(c, f, i, ph):
    return dict(expr='yell' if i % 2 else 'open', nod=8, arms={'L': (50 * ph, 10, 70), 'R': (-50 * ph, 10, 70)})
YA = Vector((O.x + 0.05, O.y - 0.45, 0)); YB = Vector((FX + 0.62, FY - 0.82, 0))
K.walk(yu, 1, 9, YA, YB, step=2, leg=45, kn=60, lean=22, bob=0.06, extra=run)
Y(10, loc=YB, rot=165, lean=6, bob=-0.14, nod=-10, expr='open', arms={'L': (-30, 20, 40), 'R': (-30, 20, 40)},
  legs={'L': (40, 0, 70), 'R': (40, 0, 70)})                                   # crouch (anticipation)
def handle_world(f):
    s.frame_set(f); bpy.context.view_layer.update(); return door.matrix_world @ Vector((1.0, -0.06, 0.0))
prevY = {'L': (150, 10, 10), 'R': (150, 10, 10)}
def grab(f, loc, rot, side, tgt, bob, other, **kw):
    def body(a):
        arms = {side: a, ('R' if side == 'L' else 'L'): other}
        Y(f, loc=loc, rot=rot, bob=bob, key=False, arms=arms, **kw)
    sol, e = K.reach(yu, side, tgt, body, start=prevY[side]); prevY[side] = sol; yu.key(f); return sol, e
LP.finish()
h12 = handle_world(12); h13 = handle_world(13)
grab(12, YB, 170, 'R', h12, 0.42, (120, 40, 20), lean=-4, nod=-12, expr='yell', legs={'L': (10, 0, 50), 'R': (-10, 0, 60)})
grab(13, YB + Vector((0.08, -0.12, 0)), 160, 'R', h13, 0.2, (90, 50, 20), lean=-14, nod=-8, expr='yell', legs={'L': (20, 0, 30), 'R': (0, 0, 20)})
Y(14, loc=YB + Vector((0.18, -0.3, 0)), rot=150, lean=-22, nod=-14, bob=-0.04, expr='wide',
  arms={'L': (60, 70, 10), 'R': (110, 60, 10)}, legs={'L': (30, 0, 10), 'R': (-20, 0, 30)})      # yanked: stumbles back
Y(16, loc=YB + Vector((0.18, -0.32, 0)), rot=160, lean=-12, nod=-10, bob=-0.02, expr='wide',
  arms={'L': (40, 60, 30), 'R': (50, 60, 30)}, legs={'L': (20, 0, 10), 'R': (-10, 0, 20)})
# jump at the tray (both hands on its front corners), land with it
YT = Vector((FX + 0.15, FY - 0.68, 0))
def tray_grab(f, loc, rot, bob, **kw):
    s.frame_set(f); bpy.context.view_layer.update(); M = tray.matrix_world
    for side, sx in (('L', 1), ('R', -1)):
        tgt = M @ Vector((sx * 0.3, -0.16, 0.03))
        other = prevY['R' if side == 'L' else 'L']
        def body(a, s_=side, o_=other):
            arms = {s_: a, ('R' if s_ == 'L' else 'L'): o_}
            Y(f, loc=loc, rot=rot, bob=bob, key=False, arms=arms, **kw)
        sol, e = K.reach(yu, side, tgt, body, start=prevY[side]); prevY[side] = sol
    Y(f, loc=loc, rot=rot, bob=bob, arms=dict(prevY), **kw)
Y(17, loc=YT, rot=178, lean=10, bob=-0.12, nod=-14, expr='open', arms={'L': (-20, 20, 30), 'R': (-20, 20, 30)}, legs={'L': (40, 0, 70), 'R': (40, 0, 70)})
prevY = {'L': (140, 10, 10), 'R': (140, 10, 10)}
tray_grab(19, YT, 180, 0.42, lean=-4, nod=-16, expr='yell', legs={'L': (10, 0, 40), 'R': (-6, 0, 50)})
tray_grab(20, YT, 180, 0.38, lean=-8, nod=-14, expr='yell', legs={'L': (10, 0, 40), 'R': (-6, 0, 50)})
tray_grab(22, YT.lerp(YS, 0.5), 110, 0.05, lean=-6, nod=-2, expr='open', legs={'L': (20, 0, 30), 'R': (-10, 0, 30)})
for f, ex, nd, tl, bob in ((24, 'wide', 10, 6, -0.06), (26, 'yell', 4, -8, 0.04), (28, 'wide', 12, 8, -0.03), (31, 'yell', 4, -8, 0.04),
                           (34, 'wide', 10, 6, -0.03), (37, 'yell', 4, -6, 0.03), (FRAMES, 'wide', 8, 4, 0.0)):
    tray_grab(f, YS, YR_SHOW, bob, lean=6, nod=nd, tilt=tl, expr=ex, legs={'L': (8, 6, 10), 'R': (-8, 6, 10)})

# ---- fog pouring out of the freezer at the camera (and over the goose)
K.fog('Fog', Vector((FX, FY - 0.4, 1.6)), 13, n=26, frames=FRAMES, to=Vector((-0.5, -1.5, -1.3)), r=0.1, life=16, every=1)

# ---- goose asleep in its bed; the fog blasts it awake: honk, wings, shivers
g = W.goose(); GB = O + Vector((-2.8, 0.6, 0.0))
def G(f, **kw):
    g.place(GB + Vector((0, 0, 0.12)), 25); g.pose(**kw); g.key(f)
G(1, neck=-80, head=60, lean=-5); G(14, neck=-80, head=60, lean=-5)
G(16, neck=40, head=-30, wings=85, beak=45, lean=-15)
G(18, neck=25, head=-15, wings=40, beak=20)
for i, f in enumerate(range(20, FRAMES + 1, 2)):
    G(f, neck=10 + (6 if i % 2 else -6), head=-5, turn=(-25 if i % 2 else -15), wings=12 if i % 2 else 4, beak=30 if f in (26, 34) else 0,
      lean=3 if i % 2 else -3)

# ---- Mervin behind you: leans on the counter licking a neon ice lolly, tongue out, then giggles
mv = W.mervin(); MP = O + Vector((-1.45, 1.42, 0)); MR = -28
lol = K.lolly('Lolly', mv.arm['L'][2], (0, -0.02, -0.07), (rad(180), 0, rad(0)))
tg = K.tongue(mv)
def M(f, **kw):
    kw.setdefault('loc', MP); kw.setdefault('rot', MR); K.pose(mv, f, legs={'L': (-8, 6, 4), 'R': (6, 4, 0)}, **kw)
LICK = {'L': (70, 8, 128), 'R': (4, 22, 30)}; DOWN = {'L': (50, 10, 110), 'R': (4, 22, 30)}
def tongue(f, sc):
    tg.scale = (max(sc, 0.001),) * 3; tg.keyframe_insert('scale', frame=f)
for f, arms, nd, tl, ex, ts in ((1, DOWN, 6, 4, 'smile', 0), (4, LICK, 14, 8, 'open', 1.0), (6, LICK, 4, 2, 'open', 1.0),
                                (8, DOWN, 2, 6, 'smile', 0), (11, LICK, 14, 10, 'open', 1.0), (13, LICK, 4, 4, 'open', 1.0),
                                (15, DOWN, 0, 8, 'smile', 0), (18, LICK, 14, 8, 'open', 1.0), (20, LICK, 4, 2, 'open', 1.0),
                                (23, DOWN, 2, 6, 'smile', 0)):
    M(f, arms=arms, nod=nd, tilt=tl, expr=ex, look=(0.4, -0.5) if ts else (0.6, 0.2)); tongue(f, ts)
for i, f in enumerate(range(26, FRAMES + 1, 2)):                   # giggle: shoulders bounce, laugh, slurp
    M(f, arms=DOWN if i % 2 else {'L': (55, 12, 115), 'R': (8, 26, 40)}, nod=8 if i % 2 else -2, tilt=10 if i % 2 else 2,
      lean=6 if i % 2 else 2, bob=-0.03 if i % 2 else 0.01, expr='laugh' if i % 2 else 'smile', look=(0.5, 0.3))
    tongue(f, 0)
for i, f in enumerate(range(1, FRAMES + 1, 4)):
    W.duck_wobble(mv, f, amp=(1 if i % 2 else -1) * 0.5, phase=i)

# ---- light: cool key from the fridge side + warm fill on Mervin
LP.area('KitKey', O + Vector((-0.6, -2.2, 2.4)), O + Vector((-2.0, 1.0, 1.2)), energy=300, rgb=(1.0, 0.9, 0.78), size=3)

# ---- camera: counter height facing the fridge-freezer, slow push in onto the frozen passport
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LP.cam_key(cam, 1, O + Vector((-1.2, -2.2, 1.25)), O + Vector((-2.05, 1.3, 1.3)), lens=19)
LP.cam_key(cam, 16, O + Vector((-1.25, -1.9, 1.25)), O + Vector((-2.05, 1.1, 1.3)), lens=20)
LP.cam_key(cam, FRAMES, O + Vector((-1.35, -1.35, 1.25)), O + Vector((-1.95, 0.9, 1.15)), lens=22)

LP.finish()
if os.environ.get('CHECK'):
    K.screen({'you': lambda: yu.head.matrix_world.translation, 'merv': lambda: mv.head.matrix_world.translation,
              'tray': lambda: tray.matrix_world.translation, 'goose': lambda: g.head.matrix_world.translation,
              'lolly': lambda: lol.matrix_world.translation}, [1, 9, 14, 20, 26, FRAMES])
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'none': sys.exit(0)
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
