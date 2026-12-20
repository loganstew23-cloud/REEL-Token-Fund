"""SHOT 10 (35.32-37.61 s): At 3 a.m., your pipes burst.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 27; KEYF = dict(a=1, b=13, c=FRAMES)
rad = math.radians
face_deg = lambda v: math.degrees(math.atan2(v.x, -v.y))     # LPChar rot_z that faces direction v

s = W.setup(spp, pct, 'night')
yk = W.your_kitchen(clock_hour=3)
O = yk['origin']
T.anim_setup(FRAMES)
K.frost_pipe(yk['pipe_pts'])
K.fridge('Fridge', O + Vector((2.2, 2.05, 0)))           # under the clock: fills the right of the sink wall
K.kitchen_rug('KRug', O + Vector((0.0, 1.05, 0)))
P = K.split_pipe(yk, u=0.22)
SRC = P['src']
BURST = 6

# ---- the pipe: trembles and bulges, then splits open at BURST (sproing)
for f in range(1, BURST):
    k = (f - 1) / (BURST - 1)
    P['bulge'].scale = (1 + 1.3 * k * k,) * 3; P['bulge'].keyframe_insert('scale', frame=f)
    j = 2.5 * k * (1 if f % 2 else -1)
    for piv in (P['lo'], P['hi']):
        piv.rotation_euler = (rad(j), rad(-j), 0); piv.keyframe_insert('rotation_euler', frame=f)
P['bulge'].scale = (0.001,) * 3; P['bulge'].keyframe_insert('scale', frame=BURST)
for f, a in ((BURST, 22), (BURST + 1, 15), (BURST + 2, 19), (BURST + 4, 17)):
    P['lo'].rotation_euler = (rad(-a * 0.4), rad(a), 0); P['lo'].keyframe_insert('rotation_euler', frame=f)
    P['hi'].rotation_euler = (rad(a * 0.3), rad(-a * 0.6), 0); P['hi'].keyframe_insert('rotation_euler', frame=f)
for p in P['petals']:
    p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=BURST - 1)
    p.scale = (1.2, 1.2, 1.2); p.keyframe_insert('scale', frame=BURST); p.scale = (1, 1, 1); p.keyframe_insert('scale', frame=BURST + 1)
LP.STEP.update(p.name for p in P['petals']); LP.STEP.add(P['bulge'].name)
# burst puff of spray at the split
puff = LP.ball('BurstPuff', 0.16, SRC, LP.mat('Mist', '#dff0ff', floor=0.8), ico=True)
for f, sc in ((BURST - 1, 0.001), (BURST, 1.0), (BURST + 1, 1.5), (BURST + 3, 0.001)):
    puff.scale = (sc,) * 3; puff.keyframe_insert('scale', frame=f)

# ---- you: slide in on the wet floor (arms windmilling), skid, get blasted in the face, fall flat on your back
you = W.you()
rz_az = lambda az: face_deg(Vector((math.cos(rad(az)), math.sin(rad(az)), 0)))   # rot_z facing a world azimuth (0 = +X)
P0 = O + Vector((2.6, -1.6, 0)); P1 = O + Vector((0.85, 0.85, 0))
TRAV = rz_az(200)               # sliding sideways like a surfer, chest to the camera
FACE = rz_az(155)               # leaning in to peek at the cabinet: the jet hits the face from its front-right
LIE_AZ = 80                     # the blast spins you round: the body lies towards az 260 (towards the camera), head nearest the lens
LIE_RZ = rz_az(LIE_AZ)
while LIE_RZ - FACE > 180: LIE_RZ -= 360          # spin the short way round
while LIE_RZ - FACE < -180: LIE_RZ += 360
# NOTE: LPChar.pose lean>0 bends BACK and nod>0 tilts the head BACK (signs reversed vs its docstring); values below use that.
def Y(f, loc, rz, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, legs=None, expr='wide', bob=0.0, rx=0.0, z=0.0):
    you.place(loc + Vector((0, 0, z)), rz); you.root.rotation_euler.x = rad(rx); you.bob(bob)
    you.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs); you.expr(expr); you.key(f)
slide_legs = {'L': (12, 32, 4), 'R': (-6, 30, 8)}                 # wide surfer stance
Y(1, P0, TRAV, lean=6, side=6, arms={'L': (10, 85, 15), 'R': (10, 85, 15)}, legs=slide_legs, bob=-0.1)
Y(BURST - 2, P0, TRAV, lean=6, side=6, arms={'L': (10, 85, 15), 'R': (10, 85, 15)}, legs=slide_legs, bob=-0.1)
Y(7, P0.lerp(P1, 0.5), TRAV, lean=10, side=12, turn=-20, arms={'L': (-20, 110, 10), 'R': (30, 55, 30)}, legs=slide_legs, bob=-0.12)
Y(9, P0.lerp(P1, 0.86), TRAV - 10, lean=4, side=-12, turn=-30, arms={'L': (40, 55, 30), 'R': (-25, 115, 10)}, legs=slide_legs, bob=-0.12)
Y(11, P1, FACE, lean=-18, nod=-8, arms={'L': (35, 60, 40), 'R': (35, 60, 40)}, legs={'L': (20, 8, 25), 'R': (-10, 8, 35)}, bob=-0.1)     # skid stop
Y(12, P1, FACE, lean=-28, nod=-12, arms={'L': (10, 25, 50), 'R': (10, 25, 50)}, legs={'L': (25, 8, 35), 'R': (0, 8, 40)}, expr='wide', bob=-0.12)  # peeks in
# blasted in the face: head snaps back, mouth open, arms fly up
Y(13, P1 + Vector((0.07, -0.03, 0)), FACE, lean=18, nod=40, tilt=10, arms={'L': (70, 125, 50), 'R': (80, 115, 40)}, legs={'L': (5, 8, 10), 'R': (0, 8, 10)},
  expr='yell', bob=-0.03)
Y(14, P1 + Vector((0.16, -0.06, 0)), FACE - 15, lean=30, nod=45, tilt=-10, arms={'L': (100, 145, 30), 'R': (110, 135, 30)}, legs={'L': (30, 8, 5), 'R': (20, 8, 5)},
  expr='yell')
back = Vector((math.cos(rad(LIE_AZ + 180)), math.sin(rad(LIE_AZ + 180)), 0))      # the way you fall
LIE = P1 + back * 0.25
Y(16, P1.lerp(LIE, 0.7) , LIE_RZ + 15, lean=15, nod=25, arms={'L': (130, 120, 20), 'R': (140, 110, 20)}, legs={'L': (60, 10, 10), 'R': (45, 10, 20)},
  expr='wide', rx=-55, z=0.3)
starfish = lambda d=0: dict(arms={'L': (0, 95 + d, 10), 'R': (0, 100 - d, 10)}, legs={'L': (0, 22, 0), 'R': (0, 25, 0)})
Y(18, LIE, LIE_RZ, nod=5, expr='wide', rx=-90, z=0.21, **starfish())   # flat on your back, arms and legs out
Y(19, LIE, LIE_RZ, lean=4, nod=12, expr='wide', rx=-90, z=0.27, **starfish(10))
Y(20, LIE, LIE_RZ, nod=4, expr='wide', rx=-90, z=0.21, **starfish())
for f in (23, 25, FRAMES):           # frozen stiff, tiny shiver
    sh = 2 if f % 2 else -2
    Y(f, LIE, LIE_RZ, nod=-(-4 + sh), tilt=sh, expr='wide', rx=-90, z=0.21, **starfish(sh))

# ---- water on the floor, then it all freezes around you
FLOOR_T = O + Vector((0.8, 0.8, 0.0))
pud = K.flat_blob('Puddle', FLOOR_T + Vector((0.3, -0.2, 0)), 1.0, LP.mat('PuddleWater', '#7fb8ee', floor=0.6, spec=0.8, rough=0.05), z=0.02, seed=4)
for f, sc in ((BURST, 0.001), (BURST + 1, 0.15), (10, 0.5), (15, 0.9), (20, 1.2), (FRAMES, 1.25)):
    pud.scale = (sc, sc, 1); pud.keyframe_insert('scale', frame=f)
ice = K.flat_blob('IceSheet', LIE + back * 0.6, 1.4, K.ice_mat(), z=0.035, seed=7, thick=0.02)
for f, sc in ((18, 0.001), (19, 0.12), (21, 0.45), (24, 0.85), (FRAMES, 1.05)):
    ice.scale = (sc, sc, 1); ice.keyframe_insert('scale', frame=f)
duck = LP.duck('BathDuck', 0.18, None, O + Vector((0.3, 1.3, 0)), 30)
for f, loc, rz in ((BURST, O + Vector((0.3, 1.3, 0)), 30), (BURST + 4, O + Vector((0.45, 1.05, 0)), 170), (16, O + Vector((0.8, 0.0, 0)), 300),
                   (20, O + Vector((1.45, -0.15, 0)), 340), (FRAMES, O + Vector((1.47, -0.16, 0)), 345)):
    duck.location = loc; duck.rotation_euler = (0, 0, rad(rz)); duck.keyframe_insert('location', frame=f); duck.keyframe_insert('rotation_euler', frame=f)

# ---- light: cold moonlight from the window, dim blue fill, a little warm spill from the hall
LP.area('MoonWin', O + Vector((-1.9, 1.6, 2.3)), O + Vector((0.8, 0.5, 0.0)), energy=45, rgb=(0.55, 0.65, 1.0), size=1.2)
LP.area('Fill', O + Vector((-2.0, -2.5, 2.2)), O + Vector((0.8, 1.0, 0.6)), energy=18, rgb=(0.6, 0.68, 1.0), size=3)
LP.point('HallSpill', O + Vector((2.8, -2.2, 1.6)), 35, (1.0, 0.75, 0.45), 0.5)

# ---- camera: wide on the sink from the left, slow push, sharp shake at the burst
C0 = O + Vector((-0.9, -2.1, 2.3)); C1 = O + Vector((-0.7, -1.85, 2.15))
LA = O + Vector((0.4, 1.1, 0.95)); LB = O + Vector((0.55, 0.45, 0.3))     # look: sink + clock, then tilt down after your fall
cam = LP.camera(C0, LA, 20)
for f in range(1, FRAMES + 1):
    u = (f - 1) / (FRAMES - 1); c = C0.lerp(C1, u); l = LA.lerp(LB, T.ease((f - 13) / 7))
    if BURST <= f <= BURST + 5:
        a = 0.09 * (1 - (f - BURST) / 6) * (1 if f % 2 else -1)
        c = c + Vector((0, a, a * 0.7)); l = l + Vector((0, -a * 0.5, -a))
    if f in (1, FRAMES) or BURST - 1 <= f <= BURST + 6 or f % 3 == 0:
        LP.cam_key(cam, f, c, l, lens=20)

LP.finish()

# ---- the jet (keyed after finish so it can aim at your head every frame; linear motion)
jet = K.Spray('Jet', SRC, n=42, cycle=4.0)
FREEZE = 22
for f in range(1, FREEZE):
    s.frame_set(f)
    if f < BURST:
        jet.key(f, FLOOR_T, 0.25, on=0.0)
    elif f <= 10:
        jet.key(f, FLOOR_T + Vector((0.12 * math.sin(f * 1.7), 0.1 * math.cos(f * 2.3), 0)), 0.25)
    elif f <= 15:
        h = you.head.matrix_world @ Vector((0, -0.12, 0.2))           # the face
        jet.key(f, h.lerp(FLOOR_T, 0.0 if f >= 12 else 0.5), 0.03)
    else:
        h = you.head.matrix_world @ Vector((0, -0.12, 0.2))
        jet.key(f, h + Vector((0.04 * math.sin(f), 0, 0)), 0.15)
ice_arc = jet.freeze(FREEZE)
K.set_interp(jet.objects(), 'LINEAR')

if mode == 'proj':
    K.report(cam, dict(cabL=O + Vector((-1.0, 1.65, 0.9)), riser=O + Vector((-0.55, 2.3, 0.45)), cabR=O + Vector((1.0, 1.65, 0.0)), split=SRC,
                       clock=O + Vector((1.9, 2.4, 2.35)), head=lambda: you.head.matrix_world @ Vector((0, 0, 0.2)),
                       feet=lambda: you.root.matrix_world.translation, duck=lambda: duck.matrix_world.translation), [1, 5, 8, 11, 13, 16, 20, FRAMES])
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
