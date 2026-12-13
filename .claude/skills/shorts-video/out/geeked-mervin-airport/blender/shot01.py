"""SHOT 01 (0.06-4.48 s, 56 key frames): Your geeked neighbor Mervin shows up at the airport with 10 suitcases and no passport.
Hall, day. Hook: the sliding doors whoosh open and Mervin bursts in pushing a squeaky trolley with a 10-suitcase tower (the top
limbos under the door header, then boings up and wobbles like jelly, the goose riding on top honking). You shuffle in behind in
pyjamas and a neck pillow. Mervin stops, pats his lederhosen, pulls both pockets inside out: only a moth flutters out, loops
round his face while his red eyes follow it and blink slowly, and lands on his huge nose. You facepalm.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 56; KEYF = dict(a=1, b=30, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
h = W.hall()
T.anim_setup(FRAMES)

# ---- sliding doors: already whooshing open on frame 1 (hook), shut again behind everyone
for dr, sx in ((h['doorL'], -1), (h['doorR'], 1)):
    x0 = dr.location.x
    for f, op in ((1, 1.3), (2, 2.2), (3, 2.55), (4, 2.4), (42, 2.4), (45, -0.05), (46, 0.0)):
        dr.location.x = x0 + sx * op; dr.keyframe_insert('location', frame=f)

# ---- trolley + 10-suitcase tower, goose riding on top
tw = W.luggage_tower('Lug', (0, 12.45, 0), 0)
TY = [(1, 12.45), (2, 12.0), (3, 11.5), (4, 11.0), (5, 10.6), (6, 10.25), (7, 9.95), (8, 9.7), (10, 9.25), (12, 8.85), (14, 8.5),
      (16, 8.2), (18, 7.95), (20, 7.75), (22, 7.62), (23, 7.6)]
TX = lambda f: -0.45 * min(1.0, max(0.0, (f - 2) / 20.0))
def troll(f):
    ys = [y for ff, y in TY if ff <= f]
    return ys[-1] if ys else TY[0][1]
for f, y in TY:
    tw['root'].location = (TX(f), y, 0); tw['root'].rotation_euler = (0, 0, rad(-4 * min(1, f / 22))); tw['root'].keyframe_insert('location', frame=f)
    tw['root'].keyframe_insert('rotation_euler', frame=f)
for f in (24, FRAMES):
    tw['root'].keyframe_insert('location', frame=f); tw['root'].keyframe_insert('rotation_euler', frame=f)
for i, wh in enumerate(tw['wheels']):                     # squeaky wheels spin while rolling
    wh.rotation_mode = 'ZYX'
    for f, a in ((1, 0), (22, -2200 - i * 90), (FRAMES, -2200 - i * 90)):
        wh.rotation_euler = (0, rad(90), rad(a)); wh.keyframe_insert('rotation_euler', frame=f)

g = W.goose(); g.root.parent = tw['cases'][9]
GP = []
def gk(f, **kw):
    g.place(Vector((0, 0.02, 0.32)), 0); g.pose(**kw); g.key(f)
gk(1, neck=-70, head=40, lean=28, wings=0)                # flattened, hugging the top case under the header
gk(5, neck=-75, head=45, lean=30, wings=5)
gk(7, neck=35, head=-25, wings=85, beak=40, lean=-12)     # BOING: honk, wings out
gk(9, neck=20, head=-10, wings=40, beak=10)
gk(11, neck=30, head=-20, wings=80, beak=35, lean=-8)
gk(14, neck=0, head=0, wings=15, beak=0)
gk(23, neck=-20, head=10, wings=60, beak=30, lean=10)     # stop lurch: flaps for balance
gk(26, neck=10, head=-5, wings=10, beak=0)
gk(32, neck=15, head=-10, turn=40, wings=5, beak=25)      # honks at the camera at '10 suitcases'
gk(36, neck=10, head=-5, turn=30, wings=0, beak=0)
gk(46, neck=5, head=0, turn=-30, wings=0, beak=0)
gk(50, neck=12, head=-12, turn=-40, wings=20, beak=30)
gk(FRAMES, neck=8, head=-6, turn=-35, wings=5, beak=0)

# ---- Mervin: pushes from the trolley's right corner with long floaty strides, limbo-crouches under the header, stops
mv = W.mervin(); pk = K.pockets(mv); MX, MZ = 0.85, 0.92
def bar(f, side):
    x0, y0 = TX(f), troll(f)
    return Vector((x0 + (0.74 if side == 'L' else 0.4), y0 + 0.48, 1.45))
arms_prev = {'L': (60, 10, 30), 'R': (60, -10, 30)}
def push_key(f, ph, crouch=0.0, lean=14, nod=0, expr='smile', look=(0, 0)):
    loc = Vector((TX(f) + MX, troll(f) + MZ, 0)); legs = {'L': (30 * ph, 0, 26 if ph < 0 else 6), 'R': (-30 * ph, 0, 26 if ph > 0 else 6)}
    if crouch: legs = {'L': (30 * ph + 25, 0, 50), 'R': (-30 * ph + 25, 0, 50)}
    def body(L=None, R=None):
        a = dict(arms_prev); a.update({k: v for k, v in (('L', L), ('R', R)) if v is not None})
        K.pose(mv, f, loc=loc, rot=-10, lean=lean, nod=nod, arms=a, legs=legs, bob=-crouch - (0.03 if ph else 0), expr=expr, look=look, key=False)
    for side in 'LR':
        sol, err = K.reach(mv, side, bar(f, side), (lambda a, s_=side: body(**{s_: a})), start=arms_prev[side])
        arms_prev[side] = sol
    body(); mv.key(f)
push_key(1, 1, crouch=0.14, lean=26, nod=18, expr='open', look=(0, 0.6))
push_key(2, -1, crouch=0.18, lean=28, nod=22, expr='open', look=(0, 0.6))
push_key(3, 1, crouch=0.18, lean=28, nod=22, expr='open', look=(0, 0.6))
push_key(4, -1, crouch=0.14, lean=24, nod=16, expr='smile', look=(0, 0.6))
push_key(5, 1, crouch=0.05, lean=16, nod=4, expr='smile', look=(0, 0.4))
push_key(6, -1, crouch=0.0, lean=10, nod=-8, expr='laugh')
for i, f in enumerate((8, 10, 12, 14, 16, 18, 20)):
    push_key(f, 1 if i % 2 == 0 else -1, lean=12, nod=-4 if i % 2 else 2, expr='smile', look=(0.2, 0.2))
push_key(23, 0, lean=26, nod=12, expr='wide', look=(0, 0.4))           # bumps into the handlebar when it stops
push_key(25, 0, lean=4, nod=0, expr='smile', look=(0, 0.2))
for f, a in ((1, -9), (2, -10), (3, -10), (4, -8), (6, 7), (8, -5), (10, 3), (12, -1.5), (15, 0.8), (23, 4), (26, -3), (29, 1.5)):
    for i, p in enumerate(mv.ducks):                        # duck hat squashed back under the header, boings up after
        p.rotation_euler = (rad(a * (0.6 + i * 0.25)), rad(a * 0.3 * math.sin(i * 0.9 + f)), 0); p.keyframe_insert('rotation_euler', frame=f)

# lets go and floats a step forward-right, turning to the camera
TXe, TYe = TX(23), 7.6
P0 = Vector((TXe + MX, TYe + MZ, 0)); P2 = Vector((TXe + 1.05, TYe + 0.2, 0))
def floaty(c, f, i, ph):
    return dict(expr='smile', nod=-6, tilt=6 * ph, look=(0.3, 0.3), arms={'L': (-15 * ph, 14, 25), 'R': (15 * ph, 14, 25)})
K.walk(mv, 25, 33, P0, P2, rot=12, step=4, leg=24, lean=2, extra=floaty, key_ends=False)
ROT = 12
def M(f, **kw):
    kw.setdefault('loc', P2); kw.setdefault('rot', ROT); kw.setdefault('expr', 'smile'); K.pose(mv, f, **kw)
M(33, arms={'L': (0, 14, 20), 'R': (0, 14, 20)}, nod=-4, look=(0.2, 0.2))
# pat pat on the lederhosen (hands slap the hips/thighs twice)
up_ = {'L': (25, 30, 70), 'R': (25, 30, 70)}; dn_ = {'L': (2, 16, 18), 'R': (2, 16, 18)}
M(34, arms=up_, nod=14, look=(0, -0.6), lean=6)
M(35, arms=dn_, nod=18, look=(0, -0.7), lean=8, bob=-0.02)
M(36, arms=up_, nod=14, look=(0.3, -0.6), lean=6)
M(37, arms=dn_, nod=18, look=(-0.3, -0.7), lean=8, bob=-0.02)
M(38, arms=dn_, nod=12, look=(0, -0.5), lean=6)
# pockets pulled inside out (linings pop out), hands hold the tips out to the sides
K.pocket_key(pk, 1, 0); K.pocket_key(pk, 39, 0); K.pocket_key(pk, 41, 1.2); K.pocket_key(pk, 42, 1.0)
for p, sx in ((pk['L'], 1), (pk['R'], -1)):
    for f, a in ((1, 35), (39, 35), (41, 70), (43, 80), (FRAMES, 76)):
        p.rotation_euler = (rad(-10), rad(-sx * a), 0); p.keyframe_insert('rotation_euler', frame=f)
s.frame_set(43); bpy.context.view_layer.update()
def tip(side):
    o = bpy.data.objects[f'Mervin_pocketM{side}']; bpy.context.view_layer.update()
    return pk[side].matrix_world @ Vector((0, 0, -0.25))
def hold_key(f, **kw):
    prev = {'L': (10, 40, 20), 'R': (10, 40, 20)}
    for side in 'LR':
        pk['L'].scale = pk['R'].scale = (1, 1, 1); pk['L'].rotation_euler.y = rad(-80); pk['R'].rotation_euler.y = rad(80)
        def body(a, s_=side):
            arms = dict(prev); arms[s_] = a; M(f, arms=arms, key=False, **kw)
        sol, err = K.reach(mv, side, tip(side), body, start=prev[side]); prev[side] = sol; print("HOLD", side, sol, round(err, 3), tuple(round(v, 2) for v in tip(side)))
    M(f, arms=dict(prev), key=False, **kw); mv.key(f); return prev
HOLD = hold_key(42, nod=10, look=(0.0, -0.7), lean=4, expr='open')
# moth flutters out of the left pocket; eyes follow it, slow blink, it lands on the huge nose -> cross-eyed dopey grin
M(44, arms=HOLD, nod=6, look=(0.6, -0.6), lean=2, expr='open')
M(46, arms=HOLD, nod=0, pup=((0.5, -0.1), (0.5, -0.1)), lean=0, expr='open', tilt=4)
M(48, arms=HOLD, nod=-8, pup=((0.2, 0.5), (0.3, 0.5)), lean=-2, expr='smile', tilt=8)
M(49, arms=HOLD, nod=-8, lean=-2, expr='smile', eyes='shut', tilt=8)                   # sloooow blink
M(51, arms=HOLD, nod=-6, lean=-2, expr='smile', eyes='shut', tilt=6)
M(52, arms=HOLD, nod=-4, pup=((-0.2, 0.2), (0.2, 0.2)), lean=-2, expr='smile', tilt=4)
M(54, arms=HOLD, nod=6, pup=((-0.8, -0.6), (0.8, -0.6)), lean=0, expr='smile', tilt=-4)
M(FRAMES, arms=HOLD, nod=8, pup=((-0.85, -0.7), (0.85, -0.7)), lean=0, expr='smile', tilt=-8)
for i, f in enumerate((31, 34, 38, 42, 46, 50, 54, FRAMES)):
    W.duck_wobble(mv, f, amp=(1 if i % 2 else -1) * 0.5, phase=i)

# ---- moth path (after Mervin's keys so the nose tip is known)
mo = K.moth('Moth', 2.3)
def nose(f):
    s.frame_set(f); bpy.context.view_layer.update(); return bpy.data.objects['Mervin_nosetip'].matrix_world.translation.copy()
def headp(f):
    s.frame_set(f); bpy.context.view_layer.update(); return mv.head.matrix_world.translation.copy()
t44 = (s.frame_set(44), tip('L'))[1]
n54 = nose(54) + Vector((0, 0, 0.075)); nE = nose(FRAMES) + Vector((0, 0, 0.075)); h48 = headp(48); h50 = headp(50)
K.moth_fly(mo, [(1, t44, 0), (43, t44, 0), (44, t44 + Vector((0.05, -0.04, 0.05)), 20), (46, t44 + Vector((0.25, -0.35, 0.45)), 60),
                (48, h48 + Vector((0.5, -0.1, 0.42)), -40), (50, h50 + Vector((0.2, -0.4, 0.45)), -120),
                (52, h50 + Vector((0.05, -0.4, 0.12)), 40), (54, n54, 10), (FRAMES, nE, 10)], 44, FRAMES, land=54)
K.vis_keys(mo['root'], [(44, FRAMES)], FRAMES)
K.dust_puff('PocketDust', t44, 43, n=7, life=7)

# ---- You: shuffle in behind (tiny sleepy steps), neck pillow, facepalm at 'no passport'
yu = W.you(); K.neck_pillow(yu)
Y0 = Vector((1.9, 13.4, 0)); Y1 = Vector((1.3, 8.65, 0))
K.pose(yu, 1, loc=Y0, rot=5, expr='sleep', nod=10)
def shuffle(c, f, i, ph):
    return dict(expr='sleep' if (i // 2) % 2 else 'neutral', nod=12, arms={'L': (-6 * ph, 10, 12), 'R': (6 * ph, 10, 12)})
K.walk(yu, 6, 30, Y0, Y1, step=3, leg=12, kn=14, lean=12, bob=0.015, extra=shuffle)
YR = -10
K.pose(yu, 40, loc=Y1, rot=YR, nod=4, expr='neutral', arms={'L': (0, 10, 12), 'R': (0, 10, 12)})
s.frame_set(44); bpy.context.view_layer.update()
def palm(f, nod, turn):
    def body(a):
        K.pose(yu, f, loc=Y1, rot=YR, nod=nod, turn=turn, lean=10, expr='sleep', arms={'R': a, 'L': (5, 14, 20)}, key=False)
    body((0, 8, 10)); bpy.context.view_layer.update()
    tgt = yu.head.matrix_world @ (yu.hc + Vector((0, -yu.head_r * 0.95, yu.head_r * 0.1)))
    sol, err = K.reach(yu, 'R', tgt, body); yu.key(f); return sol
K.pose(yu, 42, loc=Y1, rot=YR, nod=-6, lean=-4, expr='wide', arms={'L': (0, 10, 12), 'R': (40, 10, 60)})
palm(45, 22, 0); palm(48, 26, 10); palm(51, 26, -10); palm(54, 26, 8); palm(FRAMES, 28, -4)

# ---- the tower: limbo under the header (fold searched per frame), BOING, jelly wobble, stop lurch
gmesh = [o for o in bpy.data.objects if o.name.startswith('goose_') and o.type == 'MESH']
SW = lambda f: 7.0 * max(0.35, 1.0 - f / 70.0)
for f in range(1, 7):
    tw['root'].location = (TX(f), dict(TY).get(f, troll(f)), 0); bpy.context.view_layer.update()
    fd = K.fold_needed(tw, gmesh, SW(f), f * 0.9)
    K.tower_pose(tw, f, min(110, fd + 5 if fd > 0 else 0), SW(f), f * 0.9)
for f, fo in ((7, -32), (8, -10), (9, 18), (10, 8), (11, -12), (13, 8), (15, -5), (17, 3), (20, -1), (22, 0),
              (23, -20), (24, -14), (25, 12), (27, -8), (29, 6), (31, -4), (34, 3), (38, -2), (43, 1.5), (48, -1), (FRAMES, 0.5)):
    K.tower_pose(tw, f, fo, SW(f), f * 0.9)

# ---- light: warm key on Mervin's face + the board's red glow (board shows 17 and 40)
LP.area('FaceKey', P2 + Vector((2.5, -3.0, 3.2)), P2 + Vector((0, 0, 1.9)), energy=420, rgb=(1.0, 0.88, 0.7), size=3)
W.flicker(h['tubes'][7], [12, 13, 27, 28, 29, 47])

# ---- camera: low on the carpet facing the doors, pulling back as the tower bursts in, then easing in on the pocket gag
cam = LP.camera((0, 0, 0), (0, 0, 0), 18)
LP.cam_key(cam, 1, Vector((1.7, 9.3, 0.45)), Vector((0.45, 12.5, 2.0)), lens=16)
LP.cam_key(cam, 4, Vector((2.2, 7.6, 0.5)), Vector((0.3, 11.2, 2.3)), lens=16)
LP.cam_key(cam, 8, Vector((3.0, 5.0, 1.2)), Vector((0.1, 9.6, 2.7)), lens=19)
LP.cam_key(cam, 22, Vector((3.0, 4.0, 1.7)), Vector((0.1, 8.0, 2.65)), lens=20)
LP.cam_key(cam, 32, Vector((2.4, 5.0, 1.75)), Vector((0.6, 8.0, 2.0)), lens=22)
LP.cam_key(cam, 44, Vector((2.3, 5.45, 1.75)), Vector((0.78, 8.2, 1.65)), lens=22)
LP.cam_key(cam, FRAMES, Vector((2.1, 5.8, 1.8)), Vector((0.76, 8.2, 1.72)), lens=23)

LP.finish()
if os.environ.get('CHECK'):
    LP.finish
    K.screen({'mervHead': lambda: mv.head.matrix_world.translation, 'towerTop': lambda: tw['cases'][9].matrix_world.translation,
              'you': lambda: yu.head.matrix_world.translation, 'moth': lambda: mo['root'].matrix_world.translation,
              'trolley': lambda: tw['root'].matrix_world.translation}, [1, 4, 8, 16, 24, 30, 38, 44, 50, FRAMES])
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'none': sys.exit(0)
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
