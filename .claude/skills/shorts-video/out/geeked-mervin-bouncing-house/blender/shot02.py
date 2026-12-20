"""SHOT 02 (4.34-7.94 s): You want a quiet Sunday, but Mervin is too geeked to rest.
Day. You doze in a deck chair beside your porch with the paper and a steaming mug; behind you Mervin cartwheels across his
lawn (through a leaf pile), springs onto the front corner ball of his house and bounces on it like a trampoline (front
flip, star jump, splits), duck tower whipping, the house jiggling a little on each landing. You open one eye, slowly
lower the paper and stare dead into the camera.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Euler, Matrix
import toolkit as T, lowpoly as LP
import prev_k1 as K1
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 43; KEYF = dict(a=1, b=21, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street()
K1.fix_gables()
car = st['car']; car.location.x -= 0.55; car.location.y += 1.5   # world.py parks the car through the fence posts (x -1.3); also
#   pulled up the driveway so it does not hide Mervin's front corner ball from your lawn
T.anim_setup(FRAMES)

# ================================================================ YOU: deck chair beside the porch, paper + mug
CH = Vector((-3.65, -4.85, 0.0)); CROT = -46
chair = K.deck_chair('Chair', CH, CROT)
stool = K.stool('Stool', CH + Vector((0.5, -0.38, 0)))
mug = K.mug('Mug', Vector((-0.04, 0.0, 0.42)), stool, FRAMES)

you = W.you()
SEAT_HIP = 0.42
def YP(f, lean=-24, nod=0, turn=0, tilt=0, arms=None, ex='neutral', eyes=None, wink=None, bob=0.0):
    you.place(CH + Matrix.Rotation(rad(CROT), 3, 'Z') @ Vector((0, 0.06, 0)), CROT); you.bob(SEAT_HIP - you.hip + bob)
    you.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, arms=arms,          # LP.pose signs reversed: lean>0 here = forward
             legs={'L': (82, 10, 84), 'R': (82, 6, 84)})
    you.expr(ex, eyes=eyes, wink=wink)
    if f: you.key(f)

READ = lambda d=0: {'L': (22 + d, 20, 58 + d), 'R': (22 + d, 20, 58 + d)}
LAP = {'L': (6, 18, 34), 'R': (6, 18, 34)}
keys_you = [
    (1, dict(lean=-26, nod=-10, tilt=4, arms=READ(), ex='smile', eyes='shut')),
    (6, dict(lean=-24, nod=-12, tilt=6, arms=READ(2), ex='smile', eyes='shut', bob=0.01)),       # deep content breath
    (11, dict(lean=-26, nod=-10, tilt=4, arms=READ(), ex='smile', eyes='shut')),
    (16, dict(lean=-24, nod=-12, tilt=6, arms=READ(2), ex='smile', eyes='shut', bob=0.01)),
    (19, dict(lean=-26, nod=-10, tilt=3, arms=READ(), ex='neutral', eyes='shut')),                # the boinging starts to get through
    (21, dict(lean=-25, nod=-8, tilt=0, arms=READ(), ex='neutral', wink='R')),                     # one eye cracks open
    (24, dict(lean=-25, nod=-6, tilt=-2, arms=READ(), ex='neutral', wink='R')),
    (26, dict(lean=-24, nod=-4, tilt=0, arms=READ(-4), ex='neutral')),                             # both eyes: slowly lower the paper
    (30, dict(lean=-22, nod=-2, tilt=0, arms=READ(-18), ex='neutral')),
    (34, dict(lean=-21, nod=0, tilt=0, arms=LAP, ex='neutral')),
    (37, dict(lean=-20, nod=2, tilt=0, arms=LAP, ex='neutral')),                                  # dead stare at the camera
    (39, dict(lean=-20, nod=2, tilt=0, arms=LAP, ex='neutral', eyes='shut')),                     # slow blink
    (40, dict(lean=-20, nod=2, tilt=0, arms=LAP, ex='neutral')),
    (FRAMES, dict(lean=-20, nod=3, tilt=-3, arms=LAP, ex='neutral')),
]
# paper follows the midpoint of the two mittens at every key (pages open towards you)
YP(0, **keys_you[0][1]); _hw = (K.hand_world(you, 'L') - K.hand_world(you, 'R')).length
paper = K.newspaper('Paper', w=(_hw - 0.06) / 2 / math.cos(rad(15)), h=0.36)      # outer page edges sit in the mittens
face = Matrix.Rotation(rad(CROT), 3, 'Z') @ Vector((0, -1, 0))
prev = None
for f, kw in keys_you:
    YP(f, **kw)
    L, R = K.hand_world(you, 'L'), K.hand_world(you, 'R')
    X = (L - R).normalized(); Y = -face - X * X.dot(-face); Y.normalize(); Z = X.cross(Y)
    lean_back = Matrix.Rotation(rad(-6), 3, X)
    M3 = Matrix((X, Y, Z)).transposed()
    paper.location = (L + R) / 2 - Y * 0.06 + Z * 0.02
    e = M3.to_euler()
    if prev is not None: e.make_compatible(prev)
    paper.rotation_euler = e; prev = e.copy()
    paper.keyframe_insert('location', frame=f); paper.keyframe_insert('rotation_euler', frame=f)
for f, a in ((1, (-20, 70, 0)), (21, (-20, 70, 0)), (23, (-34, 62, 0)), (26, (-14, 76, 0)), (34, (-24, 68, 0)), (FRAMES, (-20, 70, 0))):
    you.cap_tip.rotation_euler = tuple(rad(x) for x in a); you.cap_tip.keyframe_insert('rotation_euler', frame=f)

# ================================================================ camera: porch-height, beside you, slow push + drift
C0 = Vector((-5.75, -6.4, 0.95)); C1 = Vector((-5.5, -6.25, 1.0))
L0 = Vector((1.65, -3.35, 2.4)); L1 = Vector((1.55, -3.45, 2.3))
cam = LP.camera(C0, L0, 21)
LP.cam_key(cam, 1, C0, L0, lens=21)
LP.cam_key(cam, FRAMES, C1, L1, lens=22)
# ================================================================ MERVIN: 2 cartwheels -> leaf pile -> onto the corner ball -> bounce x4
mv = W.mervin()
balls = st['mervin']['balls']; B = balls[36]                       # front-left corner ball (2.35, -3.3)
bpy.context.view_layer.update(); BC = B.matrix_world.translation.copy()
sq = K.squash_rig(B)
TOP = W.BALL_R * 0.92 * 2                                          # ball top at rest (1.104)
P0 = Vector((1.8, -5.85, 0)); P1 = Vector((1.25, -4.35, 0))       # cartwheel path (perpendicular to the camera)
MROT = -64.5                                                       # faces the camera; cartwheels towards his right
CW = dict(arms={'L': (0, 165, 0), 'R': (0, 165, 0)}, legs={'L': (0, 34, 0), 'R': (0, 34, 0)})
ST = {'L': (0, 6, 0), 'R': (0, 6, 0)}

def MPose(lean=0, nod=0, turn=0, tilt=0, arms=None, legs=None, ex='smile', look=(0, 0), wink=None, side=0, eyes=None, bob=0.0):
    mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs or ST)
    mv.expr(ex, wink=wink, eyes=eyes); mv.look_at(*look)

prev_r = None
def MK(f, rot_extra=(0, 0, 0), pivot=None, feet=None, ground=None):
    """rot_extra in degrees (x flip, y cartwheel) applied in his local frame; either pivot (hip point) or feet (root)."""
    global prev_r
    Rz = Matrix.Rotation(rad(MROT), 4, 'Z'); Rl = Euler(tuple(rad(a) for a in rot_extra), 'XYZ').to_matrix().to_4x4()
    Rw = (Rz @ Rl).to_euler('XYZ')
    if prev_r is not None: Rw.make_compatible(prev_r)
    prev_r = Rw.copy()
    if feet is not None:
        mv.root.rotation_euler = Rw; mv.root.location = feet
        if ground is None: ground = feet.z                          # soles exactly on what he stands on
    else:
        K.set_xform(mv, pivot, Rw)
    if ground is not None: K.ground_to(mv, ground)
    mv.key(f)

# cartwheels: f1..13, 6 frames each, angle about his forward axis (head goes to his right = -Y local rot)
CWF = list(range(1, 14))
for f in CWF:
    u = (f - 1) / 12.0
    ang = -30 - 690 * u                                            # already mid-wheel on the cut
    MPose(arms=CW['arms'], legs=CW['legs'], ex='laugh' if (f // 3) % 2 else 'smile', look=(0.4, 0.3))
    MK(f, (0, ang, 0), pivot=P0.lerp(P1, u) + Vector((0, 0, 1.0)), ground=0.0)
    dmesh = [o for o in bpy.data.objects if o.name.startswith('Mervin_ducks_d') and o.type == 'MESH']
    best = None                                                    # duck tower curls so it never digs into the lawn
    for c in sorted(range(-45, 50, 5), key=abs):
        for i, d in enumerate(mv.ducks): d.rotation_euler = (0, rad(c + 4 * math.sin(f + i)), 0)
        z = K._minz(dmesh)
        if best is None or z > best[1] + 1e-3: best = (c, z)
        if z > 0.25: best = (c, z); break
    for i, d in enumerate(mv.ducks):
        d.rotation_euler = (0, rad(best[0] + 4 * math.sin(f + i)), 0); d.keyframe_insert('rotation_euler', frame=f)
# land upright in the leaf pile, crouch, spring onto the ball
MPose(lean=10, arms={'L': (20, 120, 10), 'R': (20, 120, 10)}, ex='smile', bob=-0.05); MK(14, (0, -720, 0), feet=P1)
MPose(lean=24, nod=-6, arms={'L': (-30, 20, 10), 'R': (-30, 20, 10)}, ex='smile', bob=-0.22, legs={'L': (30, 6, 55), 'R': (30, 6, 55)})
MK(15, (0, -720, 0), feet=P1)
BALL_TOP = Vector((BC.x - 0.05, BC.y - 0.05, 0))
mid = P1.lerp(BALL_TOP, 0.55)
MPose(lean=-6, arms={'L': (170, 20, 0), 'R': (170, 20, 0)}, ex='laugh', legs={'L': (20, 6, 50), 'R': (-10, 6, 40)})
MK(16, (0, -720, 0), feet=mid + Vector((0, 0, 1.9)))
# bounces: landing frames on the ball (squash), apex between
LANDS = [18, 24, 30, 36, 42]
SQ = 0.66
def land_pose(): MPose(lean=22, nod=-4, arms={'L': (40, 40, 30), 'R': (40, 40, 30)}, ex='laugh', bob=-0.2, legs={'L': (35, 8, 65), 'R': (35, 8, 65)})
def launch_pose(): MPose(lean=-4, nod=-14, arms={'L': (175, 20, 0), 'R': (175, 20, 0)}, ex='laugh', legs={'L': (-4, 4, 4), 'R': (-4, 4, 4)})
flip = 0.0
for k, fl in enumerate(LANDS):
    land_pose(); MK(fl, (flip, -720, 0), feet=BALL_TOP + Vector((0, 0, TOP * SQ)))
    if fl + 1 > FRAMES: break
    launch_pose(); MK(fl + 1, (flip, -720, 0), feet=BALL_TOP + Vector((0, 0, TOP * 1.06 + 0.25)))
    apex = BALL_TOP + Vector((0, 0, TOP + (2.0 if k != 1 else 2.6)))
    if k == 0:      # star jump
        MPose(nod=-16, arms={'L': (10, 150, 0), 'R': (10, 150, 0)}, ex='laugh', legs={'L': (0, 40, 0), 'R': (0, 40, 0)})
        MK(fl + 3, (flip, -720, 0), feet=apex)
    elif k == 1:    # front flip (pivot at the belly)
        MPose(lean=30, nod=-10, arms={'L': (90, 20, 80), 'R': (90, 20, 80)}, ex='laugh', legs={'L': (80, 6, 120), 'R': (80, 6, 120)})
        MK(fl + 2, (flip - 120, -720, 0), pivot=apex + Vector((0, 0, 0.2)))
        MK(fl + 3, (flip - 240, -720, 0), pivot=apex + Vector((0, 0, 0.6)))
        MK(fl + 4, (flip - 330, -720, 0), pivot=apex + Vector((0, 0, 0.2)))
        flip -= 360
    elif k == 2:    # splits
        MPose(nod=-10, arms={'L': (10, 100, 0), 'R': (10, 100, 0)}, ex='laugh', wink='L', legs={'L': (85, 4, 0), 'R': (-70, 4, 0)})
        MK(fl + 3, (flip, -720, 0), feet=apex)
    else:           # floaty geeked hover: arms flapping like a bird
        MPose(nod=-20, arms={'L': (0, 120, 20), 'R': (0, 120, 20)}, ex='laugh', legs={'L': (20, 10, 40), 'R': (10, 10, 30)})
        MK(fl + 3, (flip, -720, 0), feet=apex)
        if fl + 4 <= FRAMES:
            MPose(nod=-14, arms={'L': (0, 60, 20), 'R': (0, 60, 20)}, ex='laugh', legs={'L': (10, 6, 20), 'R': (10, 6, 20)})
            MK(fl + 4, (flip, -720, 0), feet=apex + Vector((0, 0, -0.1)))
    if fl + 5 <= FRAMES and k < len(LANDS) - 1:
        MPose(lean=6, nod=-6, arms={'L': (60, 70, 10), 'R': (60, 70, 10)}, ex='smile', legs={'L': (10, 6, 20), 'R': (10, 6, 20)})
        MK(fl + 5, (flip, -720, 0), feet=BALL_TOP + Vector((0, 0, TOP + 0.35)))
# ball squash/stretch
K.squash_key(sq, 1, 1.0); K.squash_key(sq, 17, 1.0)
for fl in LANDS:
    K.squash_key(sq, fl, SQ)
    if fl + 1 <= FRAMES: K.squash_key(sq, fl + 1, 1.12)
    if fl + 2 <= FRAMES: K.squash_key(sq, fl + 2, 0.95)
    if fl + 3 <= FRAMES: K.squash_key(sq, fl + 3, 1.0)
# duck tower whips every frame
for f in range(15, FRAMES + 1, 2):
    W.duck_wobble(mv, f, amp=1.8 * (1 if (f // 2) % 2 else -1), phase=f * 0.8)
# house jiggles a bit on every landing (foreshadows the jelly)
fl_e = st['mervin']['float']
hk = [(1, 0, 0, 0)]
for fl in LANDS:
    hk += [(fl, 0, 0, 0), (fl + 1, -1.6, 1.2, -0.05), (fl + 3, 0.9, -0.7, 0.02), (fl + 5, 0, 0, 0)]
K.wobble_house(fl_e, [h for h in hk if h[0] <= FRAMES])
# leaves explode out of the pile when he lands in it
K.leaf_burst('Burst', Vector((1.5, -4.5, 0.25)), 12, n=16, spread=1.3, up=1.8, life=14, frames=FRAMES)
pile = bpy.data.objects['LeafPile2']                               # the pile he lands in flattens as it explodes
for f, sc in ((1, 1.0), (11, 1.0), (12, 1.25), (14, 0.45)):
    pile.scale = (sc ** -0.3, sc ** -0.3, sc); pile.keyframe_insert('scale', frame=f)
K.falling_leaves('Drift', Vector((-1.5, -4.6, 2.2)), (7, 4, 4.4), 14, FRAMES, avoid=[C0, C1], avoid_r=1.2)

# ================================================================ GOOSE cheering on Mervin's lawn
g = W.goose(); g.place(Vector((3.9, -4.75, 0)), -30)
for f, kw in [(1, dict(neck=10, head=-6)), (12, dict(neck=12, head=-10, turn=-20)), (18, dict(neck=20, head=-16, beak=35, wings=70, turn=-30)),
              (20, dict(neck=6, wings=0, beak=0, turn=-20)), (24, dict(neck=20, head=-16, beak=35, wings=70, turn=-25)), (26, dict(neck=8, wings=10)),
              (30, dict(neck=22, head=-18, beak=40, wings=80, turn=-30)), (32, dict(neck=8, wings=0)), (36, dict(neck=20, head=-14, beak=35, wings=70)),
              (FRAMES, dict(neck=10, wings=20))]:
    g.pose(**kw); g.key(f)

K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

LP.finish()
if os.environ.get('DRY'): raise SystemExit(0)      # build + key only (debug probes)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
