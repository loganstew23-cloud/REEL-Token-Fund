"""SHOT 04 (12.37-14.99 s): Mervin giggles, too geeked to explain.
Day. Close-up on Mervin leaning out of his raised front door (house on its red balls). Camera at face height, three-quarter
from his left (the open door is on his right, so it never covers him until it shuts), slow push in.
Mervin's red droopy eyes drift apart, a slow delayed blink, a slow grin -> a snort -> he giggles, shoulders bouncing, mitten
over his mouth, duck tower wobbling; the goose pops up behind his shoulder and giggles along. Then he slowly reaches for the
door, pulls it, slides back inside with a little wave and the door glides shut in your face; the house jiggles on its balls.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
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
FRAMES = 31; KEYF = dict(a=1, b=14, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street(); K1.fix_gables()
H = st['mervin']; root = bpy.data.objects['MervinHouse']; fl = H['float']; door = H['door']
K.holes_walls([K.DOOR_HOLE])
FZ = K.hall(root)                                     # hall floor (house space)
T.anim_setup(FRAMES)
mv = W.mervin(); K.local(mv, root)
g = W.goose(); g.root.parent = root
LP.box('MHall_table', (0.45, 0.45, 1.15), (0.3, -2.4, FZ + 0.575), LP.mat('BedWood', '#7a4e2e', LP.pix_planks('bdw', 16, 2), 2.0), root)
G_LOC = Vector((0.3, -2.4, FZ + 1.15))                # the goose stands on the hall table behind Mervin's left shoulder

# LP.pose signs are reversed vs its docstring: here lean>0 = bend forward (out of the door), nod>0 = chin down.
OUT = Vector((0, -2.95, FZ)); IN = Vector((0.22, -2.1, FZ)); PEEK = Vector((0.2, -2.0, FZ))
def MP(f, loc=OUT, lean=50, nod=-28, turn=16, tilt=0, side=0, arms=None, ex='smile', eyes=None, pl=(0, 0), pr=(0, 0), bob=0.0, key=True):
    mv.place(loc, 0); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs={'L': (0, 5, 0), 'R': (0, 5, 0)})
    mv.expr(ex, eyes=eyes); K.pupils(mv, pl, pr)
    if key: mv.key(f)

def door_pt(deg, u=0.6, z=1.35):
    """World point on the door's inner face (towards Mervin) at angle deg, u m from the hinge, z up from the door bottom."""
    door.rotation_euler = (0, 0, rad(deg)); bpy.context.view_layer.update()
    p = door.matrix_world @ Vector((u, 0.04 + 0.055, z)); door.rotation_euler = (0, 0, 0); return p

# ---------------------------------------------------------------- the acting, as a list of poses (solved first, keyed after)
# door angles: held at -70 (its edge frames the left of the shot, never over his face), rattles with the giggle,
# pulled shut from f21, released at f25, glides shut f29, bounces.
DOOR = {1: -70, 8: -70, 20: -70, 21: -70, 22: -66, 23: -60, 24: -53, 25: -47}
HOLD_L = (40, 15, 80)
POSES = []
def Q(f, door_hand=True, **kw): POSES.append((f, door_hand, kw))
# 1-7: geeked stare; eyes drift apart, slow late blink, slow grin
Q(1, ex='neutral', pl=(0.15, 0.1), pr=(-0.1, 0.0), side=2)
Q(3, ex='neutral', pl=(0.45, 0.35), pr=(-0.3, -0.2), side=-1, tilt=-3)
Q(5, ex='neutral', pl=(0.7, 0.55), pr=(-0.55, -0.45), side=-3, tilt=-6, eyes='shut')          # slow blink...
Q(6, ex='smile', pl=(0.75, 0.6), pr=(-0.65, -0.55), side=-3, tilt=-7)                           # ...eyes even further apart
Q(7, ex='smile', pl=(0.8, 0.65), pr=(-0.7, -0.6), side=-2, tilt=-8, nod=-30)
# 8: snort (anticipation): shoulders up, eyes squeeze, mitten comes up
Q(8, ex='neutral', eyes='shut', armL=(60, 12, 100), bob=0.04, lean=46, nod=-34, tilt=4)
# 9-19: the giggle: shoulders bounce every 2 keys, mitten over the mouth, head wobbles
for i, f in enumerate(range(9, 20, 2)):
    up = i % 2 == 0
    Q(f, door_hand='follow', ex='laugh' if up else 'smile', eyes='shut' if up else None, armL='mouth', bob=0.035 if up else -0.03, lean=47 if up else 53,
      nod=-30 if up else -22, tilt=9 if up else -7, side=5 if up else -4, turn=18 if up else 12,
      pl=(0.5, 0.4) if not up else (0, 0), pr=(-0.5, -0.4) if not up else (0, 0))
# 20: giggle runs out: blank geeked stare, pupils float apart again (too geeked to explain)
Q(20, ex='smile', lean=52, nod=-26, turn=10, pl=(0.6, -0.3), pr=(-0.6, 0.5))
# 21-25: pulls the door while sliding back inside, chin up so the duck tower clears the lintel
Q(21, loc=OUT, lean=50, nod=-28, turn=8, ex='smile', pl=(0.5, -0.2), pr=(-0.4, 0.4))
Q(22, loc=OUT.lerp(IN, 0.2), lean=44, nod=-30, turn=8, ex='smile', pl=(0.5, -0.2), pr=(-0.4, 0.4))
Q(23, loc=OUT.lerp(IN, 0.45), lean=36, nod=-34, turn=8, armL=(70, 30, 40), ex='smile', pl=(0.4, 0.0), pr=(-0.4, 0.2))
Q(24, loc=OUT.lerp(IN, 0.7), lean=28, nod=-36, turn=10, armL=(110, 30, 40), ex='smile', pl=(0.3, 0.2), pr=(-0.3, -0.2))
Q(25, door_hand=False, armR=(70, 40, 10), loc=OUT.lerp(IN, 0.85), lean=22, nod=-34, turn=12, armL=(140, 30, 30), ex='smile', pl=(0.3, 0.3), pr=(-0.3, -0.3))
# 26-31: little floppy wave with the left mitten while the door glides shut on him
Q(26, door_hand=False, loc=PEEK, lean=48, nod=-50, turn=-22, tilt=-14, side=10, armR=(20, -10, 30), armL=(150, 40, 60), ex='smile', pl=(0.6, 0.4), pr=(0.2, -0.5))
Q(27, door_hand=False, loc=PEEK, lean=50, nod=-52, turn=-26, tilt=-18, side=13, armR=(20, -10, 30), armL=(150, 30, 90), ex='laugh', eyes='shut')   # last giggle through the gap
Q(29, door_hand=False, loc=IN, lean=14, nod=-30, turn=10, tilt=-6, armR=(15, -10, 30), armL=(150, 40, 30), ex='smile')
Q(FRAMES, door_hand=False, loc=IN, lean=12, nod=-28, turn=10, tilt=6, armR=(10, -10, 30), armL=(150, 30, 60), ex='smile')

def door_at(f):
    ks = sorted(DOOR); 
    if f <= ks[0]: return DOOR[ks[0]]
    for a_, b_ in zip(ks, ks[1:]):
        if a_ <= f <= b_: return DOOR[a_] + (DOOR[b_] - DOOR[a_]) * (f - a_) / (b_ - a_)
    return DOOR[ks[-1]]

SOLVED = []; prevR = None; prevL = None
JAMB_L = root.matrix_world @ Vector((0.6, -3.18, 1.6))      # front face of the right door jamb
if os.environ.get('DBG'): MP(0, key=False); bpy.context.view_layer.update(); exec(open(os.environ['DBG']).read())
for f, dh, kw in POSES:
    kw = dict(kw); armL = kw.pop('armL', 'jamb'); armR = kw.pop('armR', (20, -10, 30))
    if armL == 'jamb':                                   # left mitten leans on the right door jamb (inner reveal)
        MP(0, arms={'R': prevR or (20, -10, 30), 'L': HOLD_L}, key=False, **kw)
        armL, e = K.reach2(mv, 'L', JAMB_L, lambda a, kw=kw: MP(0, arms={'R': prevR or (20, -10, 30), 'L': a}, key=False, **kw), start=prevL,
                           lim=((-90, 180), (-20, 120), (0, 150))); prevL = armL
        print('jamb f', f, [round(x) for x in armL], round(e, 3))
    if armL == 'mouth':
        MP(0, arms={'R': armR, 'L': HOLD_L}, key=False, **kw); bpy.context.view_layer.update()
        mouth = mv.head.matrix_world @ (mv.surf(0, mv.mouth_v - 4, 0.0)[0] + Vector((0, -0.17, -0.06)))
        armL, e = K.reach2(mv, 'L', mouth, lambda a, kw=kw, armR=armR: MP(0, arms={'R': armR, 'L': a}, key=False, **kw), start=prevL); prevL = armL
        print('mouth f', f, round(e, 3))
    if dh == 'follow':                                   # giggle: the arm stays, the door rattles with his shaking hand
        armR = prevR
        MP(0, arms={'R': armR, 'L': armL}, key=False, **kw); bpy.context.view_layer.update()
        m = bpy.data.objects['Mervin_mitR'].matrix_world.translation.copy()
        DOOR[f] = min((x * 0.5 for x in range(-180, -100)), key=lambda a: min((door_pt(a, u, 1.3) - m).length for u in (0.5, 0.6, 0.7)) +
                      0.0 * a)
        print('door follow f', f, DOOR[f])
    elif dh:
        tgt = door_pt(door_at(f), 0.6 if f < 22 else 0.55, 1.3)
        armR, e = K.reach2(mv, 'R', tgt, lambda a, kw=kw, armL=armL: MP(0, arms={'R': a, 'L': armL}, key=False, **kw), start=prevR); prevR = armR
        print('door hand f', f, [round(x) for x in armR], 'err', round(e, 3))
    SOLVED.append((f, kw, {'R': armR, 'L': armL}))
for f, kw, arms in SOLVED:
    MP(f, arms=arms, **kw)
for i, f in enumerate([1, 4, 7, 9, 11, 13, 15, 17, 19, 21, 24, 27, FRAMES]):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * (1.7 if 9 <= f <= 19 else 0.7), phase=i * 0.9)

# ---------------------------------------------------------------- DOOR keys + the jiggle of the house when it shuts
for f, a in list(DOOR.items()) + [(26, -43), (27, -36), (28, -17), (29, 0), (30, 1.5), (FRAMES, 0)]:
    K.door_key(door, f, a)
for f, sq in ((1, 0.0), (28, 0.0), (29, 0.03), (30, -0.02), (FRAMES, 0.008)):
    fl.scale = (1 + sq * 0.5, 1 + sq * 0.25, 1 - sq); fl.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- GOOSE: pops up behind his left shoulder, giggles in counter time, ducks away
g.place(G_LOC + Vector((0, 0, -0.55)), -8)
g.pose(neck=-30, head=10); g.key(1); g.key(6)
g.place(G_LOC, -8); g.pose(neck=20, head=-10, turn=12, beak=10); g.key(8)
for i, f in enumerate(range(10, 21, 2)):
    up = i % 2 == 0
    g.pose(neck=25 if up else 12, head=-25 if up else -5, turn=14, beak=40 if up else 5, wings=35 if up else 5, lean=-8 if up else 6); g.key(f)
g.pose(neck=10, head=-5, turn=-10, beak=0); g.key(23)
g.place(G_LOC + Vector((0, 0, -0.6)), -8); g.pose(neck=-30, head=10); g.key(26); g.key(FRAMES)

# ---------------------------------------------------------------- light: warm hall glow from behind, soft day key on the face
head0 = Vector((5.5, -3.65, 2.95))
LP.area('FaceKey', head0 + Vector((2.2, -2.6, 1.4)), head0, energy=140, rgb=(1.0, 0.9, 0.75), size=2.5)
LP.area('FaceFill', head0 + Vector((-1.5, -2.5, -0.6)), head0, energy=50, rgb=(0.75, 0.8, 1.0), size=2.5)

# ---------------------------------------------------------------- camera: face height, three-quarter from his left, slow push, a drift as the door shuts
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
LP.cam_key(cam, 1, head0 + Vector((0.95, -1.75, -0.05)), head0 + Vector((-0.05, 0, 0.32)), lens=24)
LP.cam_key(cam, 20, head0 + Vector((0.78, -1.5, -0.02)), head0 + Vector((-0.05, 0, 0.3)), lens=25)
LP.cam_key(cam, FRAMES, head0 + Vector((0.55, -1.6, -0.12)), Vector((5.55, -3.1, 2.85)), lens=25)
K1.smoke_loop('smoke', H['smoke_base'], FRAMES)

LP.finish()
if os.environ.get('DRY'):
    K.screen(cam, [('head', lambda: mv.head.matrix_world.translation), ('top', lambda: bpy.data.objects['Mervin_ducks_d6'].matrix_world.translation),
                   ('goose', lambda: g.head.matrix_world.translation), ('mitL', lambda: bpy.data.objects['Mervin_mitL'].matrix_world.translation),
                   ('edge', lambda: door.matrix_world @ Vector((1.1, -0.04, 1.6))), ('headW', lambda: mv.head.matrix_world.translation)],
             [1, 8, 14, 20, 24, 26, 27, 28, FRAMES], s)
    for f in (26, 27):
        s.frame_set(f); print(f, 'headW', mv.head.matrix_world @ mv.hc)
    raise SystemExit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
