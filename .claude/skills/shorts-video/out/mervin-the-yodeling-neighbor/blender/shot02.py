"""SHOT 02 (5.09-8.95 s): You just want one night of sleep, but Mervin keeps the whole street awake.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 46; KEYF = dict(a=1, b=23, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street(lit_windows=True, bedroom_lit=False)
K.holed_walls('YourHouse', W.YOUR_HOUSE['w'], W.YOUR_HOUSE['d'], W.YOUR_HOUSE['h'], (-2.9, -1.7, 1.05, 2.15))
K.fix_gables()
win = st['your']['windows'][0]; K.open_window(win)
bed = K.bedroom()
T.anim_setup(FRAMES)

# ================================================================ YOU: in bed, pillow over the head, eyes wide -> sit up -> stare
you = W.you()
TOP = bed['bed_top']; BX = K.BED['x']
ROOT = Vector((BX, -1.8, TOP + 0.12))                     # feet end; body lies along +Y, face up

def Y(f, lean, nod=0, turn=0, tilt=0, arms=None, ex='wide', eyes=None, twist=0, side=0):
    you.root.location = ROOT; you.root.rotation_euler = (rad(-90), 0, 0)
    you.pose(lean=-lean, nod=-nod,   # LP.pose signs are reversed vs its doc: here lean>0 = forward, nod>0 = chin down
              turn=turn, tilt=tilt, twist=twist, side=side, arms=arms, legs={'L': (0, 4, 0), 'R': (0, 4, 0)})
    you.expr(ex, eyes=eyes); you.key(f)

press = lambda k=0: {'L': (150 + k, 8 + k, 30 + k), 'R': (150 + k, 8 + k, 30 + k)}
down = {'L': (12, 14, 18), 'R': (12, 14, 18)}
Y(1, 6, nod=-6, arms=press(), ex='neutral', eyes='wide')
Y(3, 6, nod=-4, arms=press(6), ex='neutral', eyes='wide', tilt=8)          # squeeze the pillow tighter, toss the head
Y(5, 6, nod=-6, arms=press(0), ex='neutral', eyes='wide', tilt=-8)
Y(7, 6, nod=-4, arms=press(6), ex='neutral', eyes='wide', tilt=6)
Y(9, 2, nod=-2, arms=press(10), ex='neutral', eyes='wide')                     # anticipation: sink in
Y(11, 100, nod=-6, arms={'L': (60, 40, 20), 'R': (60, 40, 20)}, ex='open', eyes='wide')   # SIT UP, pillow flies
Y(13, 84, nod=4, arms=down, ex='neutral', eyes='wide')
Y(14, 90, nod=0, arms=down, ex='neutral', eyes='wide')
Y(17, 92, nod=-34, arms=down, ex='neutral', eyes='wide')                         # stare at the ceiling
Y(19, 90, nod=-30, arms=down, ex='neutral', eyes='wide')
Y(27, 91, nod=-32, tilt=4, arms=down, ex='neutral', eyes='shut')                # slow heavy blink
Y(28, 91, nod=-32, tilt=4, arms=down, ex='neutral', eyes='wide')
Y(FRAMES, 95, nod=-28, tilt=-3, arms={'L': (8, 12, 14), 'R': (8, 12, 14)}, ex='neutral', eyes='wide')
# duvet slides down to the lap as you sit up
dv = bed['duvet']
for f, sz in ((1, 1.0), (10, 1.0), (12, 0.74), (13, 0.8), (14, 0.78)):
    dv.scale = (1, 1, sz); dv.keyframe_insert('scale', frame=f)
# nightcap tip flops on the sit-up
for f, a in ((1, (-20, 70, 0)), (10, (-20, 70, 0)), (12, (-60, 40, 0)), (14, (-5, 85, 0)), (16, (-25, 65, 0)), (FRAMES, (-20, 70, 0))):
    you.cap_tip.rotation_euler = tuple(rad(x) for x in a); you.cap_tip.keyframe_insert('rotation_euler', frame=f)

# pillow pressed over the head, then flung off to the floor on the left
po = bed['toss']
def PO(f, loc, rot, sc=(0.75, 0.38, 0.17)):
    po.location = loc; po.rotation_euler = tuple(rad(a) for a in rot); po.scale = sc
    po.keyframe_insert('location', frame=f); po.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('scale', frame=f)
HEAD0 = Vector((BX, -0.27, TOP + 0.35))
PB = (0.9, 0.44, 0.26); PS = (0.96, 0.46, 0.2)                 # puffy pillow, squashed when you press it down
PO(1, HEAD0, (-28, 0, 0), PB); PO(3, HEAD0 + Vector((0, 0, -0.03)), (-28, 0, 0), PS); PO(5, HEAD0, (-28, 0, 0), PB)
PO(7, HEAD0 + Vector((0, 0, -0.03)), (-28, 0, 0), PS); PO(9, HEAD0 + Vector((0, 0, -0.04)), (-28, 0, 0), (0.98, 0.46, 0.18))
PO(11, Vector((BX - 0.55, -0.7, TOP + 1.25)), (20, 60, 40)); PO(13, Vector((BX - 0.95, -1.0, 0.75)), (0, 140, 80))
PO(14, Vector((-10.22, -1.05, 0.39)), (0, 180, 90), (0.75, 0.38, 0.15)); PO(15, Vector((-10.22, -1.05, 0.385)), (0, 180, 90))

# ================================================================ MERVIN far away, still yodeling on his roof (+ goose)
mv = W.mervin(); g = W.goose()
rx, ry, rz = st['mervin']['ridge']; FEET = Vector((rx, -1.2, rz + 0.05))
wide = lambda up: {'L': (10 + up, 75 + up, 25), 'R': (10 + up, 75 + up, 25)}
breaks = list(range(1, FRAMES + 1, 4))
for i, f in enumerate(breaks + [FRAMES]):
    hi = i % 2 == 0
    mv.place(FEET, -25); mv.bob(0.03 if hi else -0.03)
    mv.pose(lean=-8 if hi else -3, nod=-34 if hi else -18, tilt=6 if hi else -6, turn=8 if i % 4 == 0 else -6, arms=wide(16 if hi else 4),
            legs={'L': (0, 6, 6 if hi else 0), 'R': (0, 6, 0 if hi else 6)})
    mv.expr('yell' if hi else 'open'); mv.key(f)
    W.duck_wobble(mv, f, amp=1.0 if i % 2 else -1.0, phase=i * 0.9)
g.place(FEET + Vector((0.0, 1.5, 0.0)), -15)
for f, kw in [(1, dict(neck=12, head=-8, beak=20)), (8, dict(neck=15, head=-10, wings=60, beak=35)), (14, dict(neck=8, wings=0, beak=0)),
              (26, dict(neck=18, head=-20, wings=70, beak=35, lean=-6)), (32, dict(neck=10, beak=5, wings=0)), (40, dict(neck=15, head=-10, beak=30)), (FRAMES, dict(neck=8, beak=0))]:
    g.pose(**kw); g.key(f)

# ================================================================ windows pop on down the street, neighbours lean out
bpy.context.view_layer.update()
nbw = st['nb_windows']
pos = {w.name: w.matrix_world.translation.copy() for w in nbw}
near = sorted([w for w in nbw if pos[w.name].x > 0], key=lambda w: (pos[w.name].x, pos[w.name].z))
far_ = [w for w in nbw if pos[w.name].x < 0]
back = [o for o in bpy.data.objects if re.fullmatch(r'bk\d+w\d', o.name)]
rr = random.Random(5)
order = near + far_
f0 = 29
for k, wnd in enumerate(order):
    K.window_pop(wnd, f0 + round(k * 1.2))
for k, wnd in enumerate(sorted(back, key=lambda o: rr.random())):
    K.window_pop(wnd, 33 + (k % 9))
NB = [(0, 0), (2, 1), (5, 2), (3, 3), (7, 4)]                     # (index into `near`, look)
for k, (wi, look) in enumerate(NB):
    if wi >= len(near): continue
    wnd = near[wi]; c = W.neighbour(look, 1.15 if k % 2 else 1.0)
    fpop = f0 + round(wi * 1.2)
    K.lean_out(c, wnd, fpop + 1, FRAMES, sc=1.7)

# ================================================================ camera: close on you in bed -> straight back out of the window -> up over the street
HEADC = Vector((BX, -0.52, TOP + 0.15))                # top-down on your face (image up = towards the headboard)
cam = LP.camera(Vector((BX, -0.6, 2.3)), HEADC, 24)
LP.cam_key(cam, 1, Vector((BX, -0.6, 2.3)), HEADC, lens=24)
LP.cam_key(cam, 7, Vector((BX, -0.6, 2.18)), HEADC + Vector((0, 0.02, 0)), lens=24)
LP.cam_key(cam, 11, Vector((BX, -2.0, 2.2)), Vector((BX, -1.0, 1.3)), lens=24)
LP.cam_key(cam, 15, Vector((BX, -2.45, 1.98)), Vector((BX, -1.1, 1.4)), lens=24)
LP.cam_key(cam, 20, Vector((BX, -3.35, 1.62)), Vector((BX, -1.1, 1.35)), lens=24)
LP.cam_key(cam, 28, Vector((BX - 1.4, -8.0, 4.2)), Vector((BX + 1.5, -1.5, 1.8)), lens=24)
LP.cam_key(cam, 37, Vector((-14.5, -13.5, 7.6)), Vector((4.0, 0.0, 3.2)), lens=24)
LP.cam_key(cam, FRAMES, Vector((-16.5, -14.5, 8.4)), Vector((14.0, 1.0, 3.4)), lens=24)

LP.snowfall('snow', Vector((-4, -12, 5)), (26, 14, 14), 650, FRAMES,
            avoid=[Vector((BX - 1.4, -8.0, 4.2)), Vector((-14.5, -13.5, 7.6)), Vector((-16.5, -14.5, 8.4))])
K.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)
LP.moon(Vector((-16.5, -14.5, 8.4)), Vector((0.925, 0.163, 0.342)), dist=420, r=28)

LP.finish()
if os.environ.get('DRY'): raise SystemExit(0)      # build + key only (debug probes)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
