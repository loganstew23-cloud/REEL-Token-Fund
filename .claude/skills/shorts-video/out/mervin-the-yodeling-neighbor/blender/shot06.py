"""SHOT 06 (20.57-23.84 s): Then Mervin knits a giant sweater, and pulls it over his house.
Grey snowy afternoon, Mervin's front lawn. Beat 1 (~1.2 s, camera low and wide): Mervin knits furiously in a rocking chair
with two huge needles, red knit piling up. He scoops up the knit and (cartoon) springs up onto the roof ridge as the camera
rises and pulls back. Beat 2 (payoff): Mervin and the goose tug the giant sweater down over the house from the ridge
(W.sweater_on, scale Z 0 -> 1) until the chimney pops out of the neck hole and the sleeves flop down. One continuous shot.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, lowpoly as LP
import kit_q2 as K
import kit_q1 as K1                 # shared fixes from q1: looping chimney smoke, closed gable ends

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 39; KEYF = dict(a=1, b=21, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street(); K1.fix_gables()
M = W.MERVIN_HOUSE
T.anim_setup(FRAMES)
RX, RY, RZ = st['mervin']['ridge']; TOP = M['h'] + M['roof_h'] + 0.12

# ---------------------------------------------------------------------------------------------- set: chair, pile, sweater
CH = Vector((3.0, -4.25, 0.0)); CH_RZ = -18
chair, rock, seat = K.rocking_chair('Rocker', CH, CH_RZ)
pile = K.knit_pile('KnitPile', CH + Vector((-0.75, -0.25, 0.0)), n=9, r=0.6)
sw = W.sweater_on(st['mervin'], 0.001)
sleeves = K.sweater_rig(sw)
chim = st['mervin']['chimney']

# ---------------------------------------------------------------------------------------------- Mervin
mv = W.mervin()
nL = K.needle('NeedleL', mv.arm['L'][2], 0.95, (rad(-15), rad(45), 0))
nR = K.needle('NeedleR', mv.arm['R'][2], 0.95, (rad(-15), rad(-45), 0))
swatch = K.knit_swatch('Swatch', mv.spine, (0, -0.36, 0.2))
bund = K.bundle('Bundle', mv.spine, (0, -0.34, 0.3))

def rock_key(f, a):
    rock.rotation_euler = (rad(a), 0, 0); rock.keyframe_insert('rotation_euler', frame=f)

def seated(f, a, lean=0, nod=0, turn=0, tilt=0, arms=None, expr='open', look=(0, 0), legs=None, bob=0.0):
    """Mervin sitting in the chair at rock angle a (keys chair + Mervin together)."""
    rock_key(f, a); bpy.context.view_layer.update()
    mw = seat.matrix_world
    mv.root.location = mw @ Vector((0, 0.05, 0.09 - mv.hip)); mv.root.rotation_euler = (rad(a), 0, rad(CH_RZ))
    mv.bob(bob)
    mv.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs or {'L': (80, 6, 82), 'R': (80, 6, 82)})
    mv.expr(expr); mv.look_at(*look); mv.key(f)

def free(f, loc, rz=0, lean=0, nod=0, turn=0, tilt=0, arms=None, legs=None, expr='open', bob=0.0, look=(0, 0)):
    mv.place(loc, rz); mv.bob(bob); mv.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs)
    mv.expr(expr); mv.look_at(*look); mv.key(f)

KA = {'L': (26, -18, 58, 0), 'R': (18, -12, 70, 0)}          # needles crossed in front of the chest
KB = {'L': (18, -12, 70, 0), 'R': (26, -18, 58, 0)}
# beat 1: knitting furiously (needles swap every frame), rocking, the knit grows and piles up
for f in range(1, 12):
    a = 7 * math.sin((f - 1) / 5.5 * math.pi)
    seated(f, a, lean=-12 - (3 if f % 2 else 0), nod=-14, turn=(-6 if f % 2 else 6), tilt=(4 if f % 2 else -4),
           arms=KA if f % 2 else KB, expr='open' if f % 3 else 'smile', look=(0, -0.6))
for f, sc in ((1, 0.45), (6, 0.75), (11, 1.0)):
    pile.scale = (sc, sc, sc); pile.keyframe_insert('scale', frame=f)
    swatch.scale = (1, 1, 0.4 + 0.6 * sc); swatch.keyframe_insert('scale', frame=f)
# 12: scoops the pile up (arms down to it), 13: bundle in arms, crouch (anticipation)
seated(12, 3, lean=-40, nod=-20, turn=20, arms={'L': (35, 30, 20), 'R': (55, 10, 30)}, expr='wide', look=(0.6, -0.5))
seated(13, 0, lean=-24, nod=4, arms={'L': (60, -10, 70), 'R': (60, -10, 70)}, expr='smile', bob=-0.1)
for f, sc in ((11, 1.0), (12, 1.0), (13, 0.001)):
    pile.scale = (sc, sc, sc); pile.keyframe_insert('scale', frame=f)
for f, sc in ((1, 0.001), (12, 0.001), (13, 1.0), (20, 1.0), (21, 0.001)):
    bund.scale = (sc, sc, sc); bund.keyframe_insert('scale', frame=f)
for o, f, sc in ((swatch, 12, 1.0), (swatch, 13, 0.001), (nL, 12, 1.0), (nL, 13, 0.001), (nR, 12, 1.0), (nR, 13, 0.001)):
    o.scale = (sc,) * 3; o.keyframe_insert('scale', frame=f)
# beat 2: cartoon spring up to the ridge (stretch, arc, squash on landing)
MF = Vector((RX, -1.25, 0.0))
def mz(sv): return K.sweater_top(sv) + 0.04
bpy.context.view_layer.update()
p0 = mv.root.location.copy()
LEAP = [(14, p0 + Vector((0.1, 0.05, 0.4)), 0, -20, {'L': (150, 20, 10), 'R': (150, 20, 10)}, {'L': (0, 4, 0), 'R': (0, 4, 0)}),
        (15, p0.lerp(MF, 0.3) + Vector((0, 0, 5.0)), -10, -10, {'L': (165, 30, 10), 'R': (165, 30, 10)}, {'L': (-10, 4, 20), 'R': (10, 4, 20)}),
        (16, p0.lerp(MF, 0.65) + Vector((0, 0, 10.6)), -20, 0, {'L': (60, -10, 70), 'R': (60, -10, 70)}, {'L': (70, 8, 110), 'R': (70, 8, 110)}),
        (17, p0.lerp(MF, 0.92) + Vector((0, 0, 12.4)), -10, 10, {'L': (60, -10, 70), 'R': (60, -10, 70)}, {'L': (40, 8, 60), 'R': (40, 8, 60)})]
for f, loc, rz, ln, ar, lg in LEAP:
    free(f, loc, rz, lean=-ln, nod=10, arms=ar, legs=lg, expr='wide')
free(18, Vector((MF.x, MF.y, mz(0.001))), 0, lean=-20, nod=-10, arms={'L': (60, -10, 70), 'R': (60, -10, 70)},
     legs={'L': (40, 10, 70), 'R': (40, 10, 70)}, bob=-0.3, expr='smile')                                      # squash landing
free(19, Vector((MF.x, MF.y, mz(0.001))), 0, lean=6, nod=6, arms={'L': (70, -10, 60), 'R': (70, -10, 60)}, bob=0.03, expr='smile')
free(20, Vector((MF.x, MF.y, mz(0.001))), 0, lean=-10, nod=-10, arms={'L': (60, -10, 70), 'R': (60, -10, 70)}, expr='smile')
# 21: flings the bundle open -> the sweater appears at the ridge
free(21, Vector((MF.x, MF.y, mz(0.2))), 0, lean=10, nod=14, arms={'L': (150, 40, 10), 'R': (150, 40, 10)}, expr='open')

# tug, tug, TUG: grab low (lean in), yank back -> sweater scale steps down the house
SW = [(1, 0.001), (20, 0.001), (21, 0.2)]
TUGS = [(23, 25, 0.38), (27, 29, 0.72), (31, 33, 1.0)]
grab = {'L': (70, 4, 10), 'R': (70, 4, 10)}; yank = {'L': (110, 18, 60), 'R': (110, 18, 60)}
prev = 0.2
for fg, fy, sv in TUGS:
    free(fg, Vector((MF.x, MF.y, mz(prev))), 0, lean=-42, nod=-20, arms=grab, legs={'L': (20, 8, 30), 'R': (20, 8, 30)}, bob=-0.12, expr='neutral')
    SW += [(fg, prev), (fy, sv)]
    free(fy, Vector((MF.x, MF.y, mz(sv))), 0, lean=14, nod=8, arms=yank, legs={'L': (-8, 8, 6), 'R': (14, 8, 10)}, bob=0.02, expr='yell')
    prev = sv
free(35, Vector((MF.x, MF.y, mz(1.0))), 0, lean=4, nod=10, arms={'L': (160, 40, 10), 'R': (160, 40, 10)}, expr='smile', bob=0.04)   # ta-da
free(FRAMES, Vector((MF.x, MF.y, mz(1.0))), 0, lean=2, nod=8, arms={'L': (150, 45, 15), 'R': (150, 45, 15)}, expr='smile')
SW += [(35, 1.0), (FRAMES, 1.0)]
for f, sv in SW:
    # not there at all before it is flung open (a squashed shell would show as a flat red plate at the ridge)
    sw.scale = (0.001,) * 3 if sv < 0.01 else (1, 1, sv)
    sw.location.z = TOP + K.sweater_lift(sv)
    sw.keyframe_insert('scale', frame=f); sw.keyframe_insert('location', frame=f)
# the chair keeps rocking, empty
for f, a in ((14, -9), (17, 8), (20, -6), (24, 4), (28, -2), (33, 1), (FRAMES, 0)):
    rock_key(f, a)
for i, f in enumerate((1, 4, 7, 10, 13, 15, 17, 18, 20, 23, 25, 27, 29, 31, 33, 35, FRAMES)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * (1.6 if f in (15, 16, 17, 18, 25, 29, 33) else 0.7), phase=i * 0.9)

# sleeves: flung out while the knit comes down, flop down (overshoot) once the hem lands
for sx, pv in sleeves.items():
    for f, a in ((1, 85), (32, 85), (33, 55), (34, -14), (36, 8), (37, -3), (FRAMES, 0)):
        pv.rotation_euler = (0, rad(sx * 8 - sx * a), 0); pv.keyframe_insert('rotation_euler', frame=f)
    for f, sc in ((1, 0.001), (31, 0.001), (32, 1.0)):                # sleeves pop out flung wide as the hem lands
        pv.scale = (sc,) * 3; pv.keyframe_insert('scale', frame=f)
# chimney pops out of the neck hole
for f, sc in ((1, 1.0), (32, 1.0), (33, 0.85), (34, 1.22), (36, 0.95), (37, 1.0)):
    chim.scale = (1, 1, sc); chim.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------------------------------------- goose on the ridge, tugging
g = W.goose()
GF = Vector((RX, -2.45, 0.0))
def gk(f, sv, **kw):
    g.place(Vector((GF.x, GF.y, K.sweater_top(sv) + 0.02)), -15); g.pose(**kw); g.key(f)
gk(1, 0.001, neck=10, head=-10)
gk(12, 0.001, neck=15, head=-15, beak=30)
gk(18, 0.001, neck=0, head=0, wings=60, lean=-10)                     # flaps as Mervin lands
gk(20, 0.001, neck=10, head=-5, wings=0)
prev = 0.2
for fg, fy, sv in TUGS:
    gk(fg, prev, neck=-30, head=40, beak=8, lean=30, wings=20)        # bites the knit
    gk(fy, sv, neck=15, head=-20, beak=8, lean=-15, wings=55)         # yanks back, flapping
    prev = sv
gk(35, 1.0, neck=20, head=-25, beak=40, wings=70, lean=-10)           # honk
gk(FRAMES, 1.0, neck=15, head=-15, beak=10, wings=10)

# ---------------------------------------------------------------------------------------------- camera: low + wide -> rise + pull back
C0 = Vector((2.05, -6.6, 0.45)); L0 = CH + Vector((0.0, 0.1, 1.05))
cam = LP.camera(C0, L0, 21)
LP.cam_key(cam, 1, C0, L0, lens=21)
LP.cam_key(cam, 11, C0 + Vector((0.15, 0.3, 0.05)), L0 + Vector((0.05, 0, 0.05)), lens=22)
LP.cam_key(cam, 17, Vector((3.6, -11.0, 4.0)), Vector((5.2, -1.6, 8.6)), lens=22)
LP.cam_key(cam, 24, Vector((1.2, -15.4, 5.8)), Vector((5.9, -1.0, 7.1)), lens=26)
LP.cam_key(cam, FRAMES, Vector((-0.6, -15.6, 6.3)), Vector((5.9, -0.8, 6.8)), lens=27)

CAMS = [C0, C0 + Vector((0.15, 0.3, 0.05)), Vector((3.6, -11.0, 4.0)), Vector((1.2, -15.4, 5.8)), Vector((-0.6, -15.6, 6.3)),
        Vector((2.4, -13.2, 4.9)), Vector((0.3, -15.5, 6.0)), Vector((2.8, -9.3, 2.2))]
LP.snowfall('snow', Vector((5.0, -9.0, 4.0)), (22, 18, 12), 700, FRAMES, flake=(0.03, 0.05), avoid=CAMS, avoid_r=2.6)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

# attic window glows through the pulled-down knit as a yellow crescent: hide it once the sweater covers the gable
for nm in ('MervinAttic', 'MervinAtticF'):
    o = bpy.data.objects.get(nm)
    if o:
        for f, h in ((1, False), (24, False), (25, True)):
            o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
