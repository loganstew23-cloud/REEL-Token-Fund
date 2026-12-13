"""SHOT 03 (8.95-12.47 s): So you pound on his door, and Mervin hands you a spoonful of snow.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Euler, Matrix
import toolkit as T, lowpoly as LP
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 42; KEYF = dict(a=1, b=17, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
M = W.MERVIN_HOUSE
K.holed_walls('MervinHouse', M['w'], M['d'], M['h'], (-0.55, 0.55, 0.2, 2.4), skew=M['skew'])
K.fix_gables()
K.mervin_hall()
door = st['mervin']['door']
T.anim_setup(FRAMES)

you = W.you(); mv = W.mervin(); g = W.goose()
DOOR_Y = -3.11                                      # front face of the green door
HANDOFF = 30                                        # spoon lands in your open hand ("ting")

# LP.pose signs are reversed vs its docstring (lean>0 bends BACK, nod>0 tilts the head BACK): wrappers use
# lean>0 = bend forward, nod>0 = chin down.
def YP(f, loc, rz=180, lean=0, nod=0, turn=0, tilt=0, arms=None, legs=None, ex='neutral', eyes=None, bob=0.0):
    you.place(loc, rz); you.bob(bob)
    you.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, arms=arms, legs=legs); you.expr(ex, eyes=eyes)
    if f: you.key(f)

def MP(f, loc, lean=0, nod=0, turn=0, tilt=0, arms=None, legs=None, ex='neutral', look=(0, 0), bob=0.0, key=True):
    mv.place(loc, 0); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, arms=arms, legs=legs); mv.expr(ex); mv.look_at(*look)
    if key: mv.key(f)

# ---------------------------------------------------------------- solve contact spots BEFORE any keys
HIT = dict(lean=12, arms={'L': (90, 3, 4), 'R': (90, 3, 4)})
YP(0, Vector((5.5, 0, 0.06)), **HIT)
tip = max(K.mitten_pos(you, 'L').y, K.mitten_pos(you, 'R').y) + 0.085
YY = DOOR_Y - 0.004 - tip                           # root y where both fists just touch the door
P_DOOR = Vector((5.5, YY, 0.06)); P_BACK = P_DOOR + Vector((0, -0.62, 0)); P_HAND = P_DOOR + Vector((0, -0.3, 0)); P_END = P_HAND + Vector((0.2, -0.45, 0))   # step back out of the door's swing
HAND_OUT = {'L': (10, 10, 20), 'R': (62, -4, 38)}
YP(0, P_HAND, lean=4, nod=-8, arms=HAND_OUT)
BOWL = K.mitten_pos(you, 'R') + Vector((0, 0.0, 0.085))    # spoon bowl rests on top of your right mitten
GRIP = BOWL + Vector((0, 0.41, 0.06))                       # Mervin holds the handle end
M_IN = Vector((5.5, -2.2, 0.28)); M_BEND = Vector((5.5, -2.62, 0.28))
BEND = dict(lean=50, nod=-16, ex='smile', look=(0.0, -0.6))
def mbody(armL): MP(0, M_BEND, arms={'L': armL, 'R': (0, 8, 12)}, key=False, **BEND)
ARM_GIVE, ik_err = K.reach(mv, 'L', GRIP, mbody, start=(40, 0, 40))
print('reach error', round(ik_err, 3), ARM_GIVE)

# ---------------------------------------------------------------- YOU: march in from the left, pound x3, hop back, hand out
you.walk(1, 8, Vector((3.9, YY, 0.0)), Vector((5.4, YY, 0.06)), step=2, arms_swing=42, leg_swing=34)
up = {'L': (165, 14, 70), 'R': (165, 14, 70)}
rec = {'L': (74, 8, 30), 'R': (74, 8, 30)}
YP(9, P_DOOR + Vector((0.05, -0.02, 0)), rz=160, lean=-4, arms={'L': (120, 12, 50), 'R': (120, 12, 50)}, ex='yell')   # turn to the door
hits = [11, 14, 17]
for h in hits:
    YP(h - 1, P_DOOR, lean=-10, nod=-6, arms=up, ex='yell', bob=0.02)                  # wind up
    YP(h, P_DOOR, ex='yell', bob=-0.02, **HIT)                                           # BANG (fists on the door)
    YP(h + 1, P_DOOR, lean=6, arms=rec, ex='yell')                                       # recoil
YP(19, P_DOOR, lean=2, nod=-4, arms={'L': (10, 10, 20), 'R': (10, 10, 20)}, ex='neutral')
YP(21, P_DOOR, lean=0, nod=-2, arms={'L': (8, 10, 16), 'R': (8, 10, 16)}, ex='neutral')
YP(22, P_BACK + Vector((0, 0.15, 0.12)), lean=-14, nod=-10, arms={'L': (-25, 70, 80), 'R': (-25, 70, 80)}, ex='open', eyes='wide')   # door bursts out: hop back, arms fly up
YP(23, P_BACK, lean=-8, nod=-12, arms={'L': (30, 30, 40), 'R': (30, 30, 40)}, ex='neutral', eyes='wide', bob=-0.04)
YP(25, P_BACK, lean=-4, nod=-16, arms={'L': (10, 12, 20), 'R': (10, 12, 20)}, ex='neutral', eyes='wide')
YP(27, P_HAND + Vector((0, -0.05, 0)), lean=2, nod=-14, arms={'L': (10, 10, 20), 'R': (50, -2, 30)}, ex='neutral', eyes='wide')
YP(28, P_HAND, lean=4, nod=-10, arms=HAND_OUT, ex='neutral', eyes='wide')
YP(HANDOFF, P_HAND, lean=4, nod=-8, arms=HAND_OUT, ex='neutral', eyes='wide')
YP(HANDOFF + 1, P_HAND, lean=5, nod=-4, arms={'L': (10, 10, 20), 'R': (56, -4, 36)}, ex='neutral', eyes='wide', bob=-0.02)   # weight lands
YP(HANDOFF + 3, P_HAND, lean=4, nod=-6, arms=HAND_OUT, ex='neutral')
YP(35, P_END, rz=150, lean=3, nod=4, arms={'L': (10, 10, 20), 'R': (55, -8, 60)}, ex='neutral')      # pull the spoon in to look at it
YP(37, P_END, rz=150, lean=3, nod=8, arms={'L': (10, 10, 20), 'R': (55, -8, 60)}, ex='neutral')        # door slams: look at the spoon
YP(39, P_END, rz=150, lean=3, nod=14, arms={'L': (10, 10, 20), 'R': (55, -8, 62)}, ex='neutral', eyes='shut')
YP(40, P_END, rz=150, lean=3, nod=14, arms={'L': (10, 10, 20), 'R': (55, -8, 62)}, ex='neutral')
YP(FRAMES, P_END, rz=150, lean=3, nod=16, tilt=6, arms={'L': (10, 10, 20), 'R': (55, -8, 62)}, ex='neutral')
for f, a in ((1, (-20, 70, 0)), (8, (-10, 80, 0)), (11, (-40, 60, 0)), (14, (-5, 85, 0)), (17, (-40, 60, 0)), (20, (-20, 70, 0)),
             (22, (10, 100, 0)), (25, (-20, 70, 0)), (FRAMES, (-22, 68, 0))):
    you.cap_tip.rotation_euler = tuple(rad(x) for x in a); you.cap_tip.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- DOOR: shakes on each hit, bursts open outward, slams shut
def DK(f, deg):
    door.rotation_euler = (0, 0, rad(deg)); door.keyframe_insert('rotation_euler', frame=f)
DK(1, 0)
for h in hits: DK(h - 1, 0); DK(h, 2.5); DK(h + 1, -0.8)
DK(20, 0); DK(21, 0); DK(22, -8); DK(23, -112); DK(24, -100); DK(25, -104); DK(37, -104); DK(39, 4); DK(40, -2); DK(41, 0)

# ---------------------------------------------------------------- MERVIN: inside, too tall for his door -> bends down, hands the spoon, nods, shuts
hold = {'L': (8, 20, 78), 'R': (0, 8, 12)}
MP(1, M_IN, arms=hold, ex='neutral')
MP(21, M_IN, arms=hold, ex='neutral')
MP(23, M_IN, lean=4, nod=6, arms=hold, ex='neutral', look=(0, -0.5))                       # door open: only his body shows
MP(24, M_BEND + Vector((0, 0.05, 0)), lean=56, nod=-6, arms={'L': (60, 10, 60), 'R': (0, 8, 12)}, ex='smile', look=(0, -0.8))   # neck bends down under the frame
MP(26, M_BEND, arms={'L': (55, 10, 60), 'R': (0, 8, 12)}, **BEND)
MP(28, M_BEND, arms={'L': (ARM_GIVE[0] + 10, ARM_GIVE[1], ARM_GIVE[2] + 10), 'R': (0, 8, 12)}, **BEND)
MP(HANDOFF, M_BEND, arms={'L': ARM_GIVE, 'R': (0, 8, 12)}, **BEND)
MP(HANDOFF + 2, M_BEND, lean=50, nod=-16, arms={'L': (30, 10, 40), 'R': (0, 8, 12)}, ex='smile', look=(0, -0.7))
MP(33, M_BEND, lean=52, nod=14, arms={'L': (12, 10, 20), 'R': (0, 8, 12)}, ex='smile', look=(0, -0.7))    # nods once
MP(35, M_BEND, lean=46, nod=-14, arms={'L': (10, 10, 20), 'R': (0, 8, 12)}, ex='smile', look=(0, -0.5))
MP(37, M_IN, lean=6, nod=4, arms={'L': (10, 10, 20), 'R': (40, -10, 40)}, ex='smile')                    # straightens, pulls the door
MP(39, M_IN, lean=2, nod=0, arms={'L': (10, 10, 20), 'R': (25, 0, 30)}, ex='smile')
MP(FRAMES, M_IN, lean=2, nod=0, arms={'L': (10, 10, 20), 'R': (10, 8, 20)}, ex='neutral')
for i, f in enumerate([1, 21, 23, 25, 27, 30, 33, 35, 37, 39, FRAMES]):
    W.duck_wobble(mv, f, amp=(1.6 if f in (25, 33, 37) else 0.8) * (1 if i % 2 else -1), phase=i * 0.9)

# goose peeking from the hall behind him, honks at the handoff
g.place(Vector((6.15, -1.75, 0.28)), -25)
for f, kw in [(1, dict(neck=-5)), (22, dict(neck=-5)), (24, dict(neck=12, head=-6, turn=10)), (HANDOFF, dict(neck=18, head=-10, beak=35, wings=40)),
              (HANDOFF + 3, dict(neck=10, beak=0, wings=0)), (FRAMES, dict(neck=8, turn=-10))]:
    g.pose(**kw); g.key(f)

# ---------------------------------------------------------------- the spoon of snow: in Mervin's hand, then in yours
spM = K.spoon('SpoonM'); spY = K.spoon('SpoonY')
for sp in (spM, spY): sp.location = BOWL; sp.rotation_euler = (rad(-6), 0, 0)
K.attach(spM, bpy.data.objects['Mervin_handL'], HANDOFF)
K.attach(spY, bpy.data.objects['You_handR'], HANDOFF)
fr = list(range(1, FRAMES + 1))
K.show_keys(K.tree(spM), [(22, HANDOFF - 1)], [1, 21, 22, HANDOFF - 1, HANDOFF])
K.show_keys(K.tree(spY), [(HANDOFF, FRAMES)], [1, HANDOFF - 1, HANDOFF])

# ---------------------------------------------------------------- camera: over your right shoulder, slow push + tilt down to the spoon
C0 = Vector((5.7, -6.9, 1.75)); C1 = Vector((7.25, -6.0, 1.62)); C2 = Vector((7.1, -5.75, 1.66)); C3 = Vector((7.0, -5.6, 1.75)); C4 = Vector((7.35, -6.05, 1.72))
cam = LP.camera(C0, Vector((5.0, -3.4, 1.15)), 24)
LP.cam_key(cam, 1, C0, Vector((5.0, -3.4, 1.15)), lens=24)
LP.cam_key(cam, 11, C1, Vector((5.3, -3.0, 1.3)), lens=26)
LP.cam_key(cam, 18, C2, Vector((5.35, -3.0, 1.35)), lens=26)
LP.cam_key(cam, 29, C3, Vector((5.45, -3.2, 1.45)), lens=26)
LP.cam_key(cam, FRAMES, C4, Vector((5.6, -3.75, 1.1)), lens=26)

LP.area('DoorFill', Vector((7.5, -6.5, 2.5)), Vector((5.5, -3.2, 1.3)), energy=160, rgb=(0.6, 0.7, 1.0), size=3)
LP.snowfall('snow', Vector((5.6, -3.8, 2.2)), (8, 1.8, 5), 260, FRAMES, avoid=[C0, C1, C2, C3, C4], avoid_r=1.3)

LP.finish()
if os.environ.get('DRY'): raise SystemExit(0)      # build + key only (debug probes)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
