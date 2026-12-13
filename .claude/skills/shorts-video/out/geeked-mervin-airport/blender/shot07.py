"""SHOT 07 (23.80-27.10 s): Then he rides the X-ray belt himself, hugging his goose like luggage.
Security checkpoint, day. Camera low beside the X-ray belt (infeed end). Mervin lies flat on his back on the running belt,
hugging the goose on his chest like a bag, giggling, and slides -X (screen left) into the tunnel through the rubber flaps,
duck tower first, boots waving in the air last. The short guard behind the belt clutches an empty bin and gapes (double
take, cap pops off); the tall guard in the back facepalms; a beacon on the machine spins orange; green X-ray glow inside.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 44; KEYF = dict(a=1, b=24, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
sec = W.security(); O = W.SEC
T.anim_setup(FRAMES)
BY, BZ = sec['belt_y'], sec['belt_z']

# ---- the belt runs -X: chevron studs ride it the whole shot (same speed as Mervin)
X0, X1 = O.x + 5.95, O.x + 2.85                    # Mervin's hip x, start -> end
SPEED = (X0 - X1) / (FRAMES - 1)
K.belt_studs('Q3_stud', sec, FRAMES, SPEED, n=16)

# ---- Mervin lies on the belt, hugging the goose, giggling, boots kicking in the air
mv = W.mervin(); LIFT = 0.19
hug = {'L': (62, -24, 105, 0), 'R': (62, -24, 105, 0)}
def hip_x(f): return X0 - (f - 1) * SPEED
def P(f, nod=0, turn=0, tilt=0, arms=None, legs=None, expr='smile', look=(0, 0), lean=0, side=0, eyes=None):
    K.lie(mv, (hip_x(f), BY, BZ + LIFT), 180)
    mv.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt, arms=arms or hug, legs=legs)
    mv.expr(expr, eyes=eyes); mv.look_at(*look); mv.key(f)
for f in range(1, FRAMES + 1, 2):
    ph = math.sin(f / 6.0 * 2 * math.pi)                  # kick cycle: 6 frames
    ph2 = math.sin(f / 6.0 * 2 * math.pi + math.pi)
    legs = {'L': (38 + 22 * ph, 6, 45 - 30 * ph), 'R': (38 + 22 * ph2, 6, 45 - 30 * ph2)}
    gig = (f // 4) % 2                                    # giggle beat every 4 frames
    expr = 'laugh' if (gig and f < 34) else 'smile'
    arms = {k: (v[0] + (6 if gig else -4), v[1], v[2] + (8 if gig else 0), 0) for k, v in hug.items()}
    turn = -38 if f < 30 else -20                         # face rolls towards the camera
    P(f, nod=-14 + (6 if gig else 0), turn=turn, tilt=6 if gig else -4, arms=arms, legs=legs, expr=expr,
      look=(-0.5, 0.4), lean=-3 if gig else 2)
# last frames: a little wave of both boots as they vanish into the flaps
for i, f in enumerate((FRAMES - 2, FRAMES)):
    legs = {'L': (55, 10, 20 if i else 60), 'R': (55, 10, 60 if i else 20)}
    P(f, nod=-8, turn=-20, arms=hug, legs=legs, expr='smile', look=(-0.5, 0.4))
for i, f in enumerate(range(1, FRAMES + 1, 3)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * 0.7, phase=i * 0.8)

# ---- goose on his chest like a bag (keyed on the same frames as Mervin, so it rides with him); honks twice
g = W.goose()
def G(f, **kw):
    g.place(Vector((hip_x(f) - 0.42, BY - 0.02, BZ + LIFT + 0.03)), 35); g.pose(**kw); g.key(f)
G(1, neck=-5, head=5, turn=10)
G(5, neck=-5, head=5, turn=40)
G(8, neck=25, head=-20, beak=40, wings=45, turn=40)       # honk
G(11, neck=0, head=0, beak=0, wings=0, turn=30)
G(20, neck=-10, head=10, turn=-30)
G(28, neck=-15, head=8, turn=-50)
G(31, neck=30, head=-25, beak=45, wings=60, turn=-20)     # honk at the flaps
G(34, neck=5, head=0, beak=5, wings=5, turn=10)
G(FRAMES, neck=0, head=5, turn=20)

# ---- rubber flaps: shoved -X as the duck tower, the body and the boots pass
K.flap_push(sec['flaps'], [(1, 6), (5, 28), (9, 14), (14, 30), (20, 22), (26, 32), (32, 24), (38, 36), (41, 30), (FRAMES, 34)])

# ---- short guard behind the belt: clutches an empty bin, double take, jaw drops, cap pops
gd = W.guard(1); cap = K.cap_rig(gd)
GD = Vector((O.x + 4.3, BY - 1.2, 0)); GROT = 62
bn = K.bin_tray('Q3_bin', (0, -0.52, 0.12), gd.spine, (rad(-10), 0, 0))
hold = {'L': (58, -12, 38, 0), 'R': (58, -12, 38, 0)}
def H(f, rz=GROT, lean=0, nod=0, turn=0, tilt=0, expr='neutral', eyes=None, bob=0.0, arms=None, look=(0, 0)):
    gd.place(GD, rz); gd.bob(bob); gd.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms or hold)
    gd.expr(expr, eyes=eyes); gd.key(f)
H(1, turn=-30, nod=5)
H(5, turn=-40, nod=10)                                    # looks away, bored (anticipation)
H(7, turn=20, nod=-10, expr='wide', bob=0.06, lean=-6)    # double take
H(9, turn=15, nod=-6, expr='open', eyes='wide', bob=-0.02, lean=8)
H(18, turn=25, nod=-4, expr='open', eyes='wide', lean=10)
H(30, turn=45, nod=0, expr='yell', eyes='wide', lean=14, tilt=6)
H(FRAMES, turn=55, nod=2, expr='open', eyes='wide', lean=16, tilt=8)
for f, z, rx in ((1, 0, 0), (7, 0, 0), (9, 0.35, -25), (12, 0.42, 20), (15, 0.06, 4), (16, 0, 0), (FRAMES, 0, 0)):
    K.key_tf(cap, f, loc=(0, 0, gd.head_r * 1.86 + z), rot=(rad(rx), 0, 0))

# ---- tall guard in the back facepalms; two travellers gawk; the 10-suitcase tower waits by the wall
tg = W.guard(0)
for f, kw in ((1, dict(arms={'L': (10, 8, 10), 'R': (10, 8, 10)}, nod=0)), (10, dict(arms={'L': (10, 8, 10), 'R': (10, 8, 10)}, nod=-8)),
              (14, dict(arms={'L': (10, 8, 10), 'R': (95, -28, 125)}, nod=14, expr='sleep')),
              (FRAMES, dict(arms={'L': (10, 8, 10), 'R': (100, -30, 128)}, nod=18, expr='sleep'))):
    tg.place((O.x + 5.2, BY + 2.6, 0), -20); tg.pose(**{k: v for k, v in kw.items() if k != 'expr'}); tg.expr(kw.get('expr', 'neutral')); tg.key(f)
for i, (x, y, rz) in enumerate(((O.x + 6.4, BY + 1.9, -40), (O.x + 2.6, BY + 2.6, 15))):
    nb = W.neighbour(i + 2)
    for f, kw in ((1, dict(nod=0, turn=0)), (12, dict(nod=-6, turn=-15)), (FRAMES, dict(nod=-4, turn=-30, lean=8))):
        nb.place((x, y, 0), rz); nb.pose(arms={'L': (20, 10, 40), 'R': (20, 10, 40)}, **kw); nb.expr('open' if f > 1 else 'neutral', eyes='wide'); nb.key(f)
W.luggage_tower('Lug', (O.x - 0.8, O.y + 6.8, 0), 10)

# ---- spinning orange beacon on the X-ray machine + green glow in the tunnel
bc = LP.empty('Q3_beacon', (sec['tunnel_x'] + 0.7, BY, 2.25))
LP.cyl('Q3_beaconBase', 0.12, 0.12, 0.06, (0, 0, 0.03), LP.mat('MonitorCase', '#2a2d33'), seg=7, parent=bc)
LP.ball('Q3_beaconDome', 0.11, (0, 0, 0.1), LP.glow_mat('Beacon', W.ORANGE, 4.0), bc, (1, 1, 1.2), seg=7, ring=4)
spin = LP.empty('Q3_beaconSpin', (0, 0, 0.1), bc)
bl = LP.area('Q3_beaconLight', Vector((0, 0, 0)), Vector((1, 0, 0)), energy=120, rgb=(1.0, 0.5, 0.1), size=0.2); bl.parent = spin; bl.location = (0.15, 0, 0)
for f in (1, FRAMES):
    spin.rotation_euler = (0, 0, rad((f - 1) * 40)); spin.keyframe_insert('rotation_euler', frame=f)
LP.LINEAR.add(spin.name)
LP.point('Q3_tunnelGlow', (sec['tunnel_x'], BY, 1.55), 90, (0.4, 1.0, 0.55), 0.4)

# ---- light: warm key on Mervin's face along the belt
LP.area('Q3_faceKey', Vector((O.x + 6.0, BY - 3.0, 2.6)), Vector((O.x + 4.0, BY, 1.1)), energy=260, rgb=(1.0, 0.88, 0.7), size=2.5)

# ---- camera: low beside the belt infeed, drifting left with Mervin and pushing in on the flaps
cam = LP.camera((0, 0, 0), (0, 0, 0), 22)
LP.cam_key(cam, 1, Vector((O.x + 8.6, BY - 1.9, 1.95)), Vector((O.x + 4.6, BY + 0.2, 1.15)), lens=19)
LP.cam_key(cam, 22, Vector((O.x + 7.9, BY - 1.9, 1.9)), Vector((O.x + 4.1, BY + 0.2, 1.15)), lens=20)
LP.cam_key(cam, FRAMES, Vector((O.x + 7.0, BY - 1.8, 1.8)), Vector((O.x + 3.5, BY + 0.2, 1.15)), lens=21)

LP.finish()
if os.environ.get('Q3CHECK'):
    K.screen({'head': lambda: mv.head.matrix_world.translation, 'hip': lambda: mv.hips.matrix_world.translation,
              'bootL': lambda: mv.leg['L'][2].matrix_world.translation, 'goose': lambda: g.head.matrix_world.translation,
              'guard': lambda: gd.head.matrix_world.translation, 'flaps': Vector((sec['tunnel_x'] + 1.12, BY, 1.3)),
              'tall': lambda: tg.head.matrix_world.translation, 'lug': Vector((O.x - 0.8, O.y + 6.8, 2.5)), 'nb0': Vector((O.x + 6.4, BY + 1.9, 1.6)), 'nb1': Vector((O.x + 2.6, BY + 2.6, 1.6))}, [1, 12, 24, 34, FRAMES], cam)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
