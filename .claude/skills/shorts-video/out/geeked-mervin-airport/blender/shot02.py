"""SHOT 02 (4.84-9.32 s, 58 key frames): Your Hawaii flight leaves gate 17 in 40 minutes, but Mervin is too geeked to hurry.
Hall, day, under the huge departure board (camera low, looking up past you). The board flickers on: 17 and a red 40 that
pulses. You stare up, point and yell, grab your head, then grab Mervin's arm and pull hard towards the gates (screen left);
Mervin leans the other way in slow motion, stretched arm, staring up at a flickering ceiling tube with a dopey grin. The goose
waddles in circles round the suitcase tower; a traveller in the back gapes.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 58; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
h = W.hall()
T.anim_setup(FRAMES)

# ---- departure board: flickers on (17 + red 40), then the 40 pulses on 'in 40 minutes'
flaps = [o for o in bpy.data.objects if o.name.startswith('Hall_flap')]
c40 = h['count'][40]
for f in range(1, FRAMES + 1, 1):
    on = f >= 8 or f in (2, 4, 5, 7)
    for o in [h['n17'], c40] + flaps[::2]:
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
    if f > 9: break
for o in [h['n17'], c40] + flaps[::2]:
    o.hide_render = False; o.keyframe_insert('hide_render', frame=FRAMES)
for f, sc in ((1, 1.0), (21, 1.0), (23, 1.45), (25, 1.1), (27, 1.4), (29, 1.0), (FRAMES, 1.0)):
    c40.scale = (sc, sc, sc); c40.keyframe_insert('scale', frame=f)
W.flicker(h['tubes'][11], [3, 4, 9, 15, 16, 22, 30, 31, 38, 44, 45, 52])

# ---- suitcase tower (wobbling) + goose waddling circles round it
TWC = Vector((7.4, 8.9, 0))
tw = W.luggage_tower('Lug', TWC, 18)
for f in range(1, FRAMES + 1, 3):
    K.tower_pose(tw, f, 1.5 * math.sin(f * 0.7), 3.0, f * 0.8)
g = W.goose(); R_ = 1.0
for f in range(1, FRAMES + 1, 2):
    a = rad(200) + f * 2 * math.pi / 22.0
    p = TWC + Vector((math.cos(a) * R_, math.sin(a) * R_ * 0.85, 0))
    v = Vector((-math.sin(a), math.cos(a) * 0.85, 0))
    g.place(p, math.degrees(math.atan2(v.x, -v.y)))
    st = 1 if (f // 2) % 2 else -1
    g.pose(neck=-5 + 8 * st, head=5, step=28 * st, wings=12 if st > 0 else 0, beak=25 if f in (13, 15, 41, 43) else 0, lean=6 * st)
    g.key(f)

# ---- Mervin: planted, gazing up at the flickering tube with a dopey grin; leans away in slow motion when pulled
mv = W.mervin(); MP = Vector((5.55, 4.75, 0)); MR = 8
def MK(f, side=0.0, arm=None, slide=0.0, **kw):
    kw.setdefault('expr', 'smile'); kw.setdefault('nod', -26); kw.setdefault('turn', 28); kw.setdefault('look', (0.5, 0.8))
    arms = {'L': (8, 18, 20), 'R': arm or (6, 14, 22)}
    K.pose(mv, f, loc=MP + Vector((slide, 0, 0)), rot=MR, side=side, arms=arms,
           legs={'L': (0, 4 + side * 0.4, 0), 'R': (0, -side * 0.5, 0)}, **kw)
MK(1, tilt=6); MK(8, tilt=-4, side=2); MK(14, tilt=7, side=-1, eyes='shut'); MK(16, tilt=7, side=-1)
MK(22, tilt=-5, side=2); MK(28, tilt=6, side=0, expr='laugh')
MK(30, tilt=6, side=0, arm=(10, 30, 15))
GRAB = [(32, 6, (15, 62, 8), 0.0), (38, 10, (16, 72, 4), 0.0), (44, 15, (18, 78, 2), -0.03), (50, 20, (18, 82, 0), -0.06),
        (54, 23, (18, 84, 0), -0.08), (FRAMES, 25, (18, 85, 0), -0.1)]
for i, (f, sd, arm, sl) in enumerate(GRAB):
    MK(f, side=sd, arm=arm, slide=sl, tilt=8 + sd * 0.5, expr='laugh' if f in (44,) else 'smile', eyes='shut' if f == 50 else None,
       look=(0.6, 0.9))
for i, f in enumerate(range(1, FRAMES + 1, 4)):
    W.duck_wobble(mv, f, amp=(1 if i % 2 else -1) * (0.5 + f / 60), phase=i * 0.8)

# ---- You: stare up, point + yell, grab head, then grab Mervin's hand and haul towards the gates (screen left)
yu = W.you(); K.neck_pillow(yu)
YP = Vector((4.45, 3.9, 0))
def Y(f, loc=None, rot=130, **kw):
    if f < 29: kw.setdefault('turn', 28)
    K.pose(yu, f, loc=loc or YP, rot=rot, **kw)
Y(1, nod=-30, expr='wide', arms={'L': (0, 10, 10), 'R': (0, 10, 10)})
Y(5, nod=-34, expr='wide', arms={'L': (0, 12, 10), 'R': (0, 12, 10)}, bob=-0.03)
Y(8, nod=-30, expr='yell', rot=100, arms={'L': (20, 30, 40), 'R': (135, 20, 0)}, bob=0.08, lean=-6)
Y(10, nod=-26, expr='open', rot=100, arms={'L': (30, 40, 50), 'R': (150, 25, 0)}, bob=0.0)
Y(12, nod=-30, expr='yell', rot=100, arms={'L': (20, 30, 40), 'R': (135, 20, 0)}, bob=0.08, lean=-6)
Y(14, nod=-26, expr='open', rot=100, arms={'L': (30, 40, 50), 'R': (150, 25, 0)}, bob=0.0)
Y(17, nod=-30, expr='yell', rot=100, arms={'L': (20, 30, 40), 'R': (135, 20, 0)}, bob=0.08, lean=-6)
Y(20, nod=-28, expr='open', rot=100, arms={'L': (30, 40, 50), 'R': (150, 25, 0)})
# hands on head in panic at the 40
def head_grab(f, nod, tilt):
    def body(side, a, other):
        arms = {side: a, ('R' if side == 'L' else 'L'): other}
        Y(f, nod=nod, tilt=tilt, expr='yell', arms=arms, rot=105, key=False)
    prev = {'L': (120, 40, 90), 'R': (120, 40, 90)}
    for side, sx in (('L', 1), ('R', -1)):
        body(side, prev[side], prev['R' if side == 'L' else 'L']); bpy.context.view_layer.update()
        tgt = yu.head.matrix_world @ (yu.hc + Vector((sx * yu.head_r * 1.0, 0, yu.head_r * 0.15)))
        sol, e = K.reach(yu, side, tgt, lambda a, s_=side: body(s_, a, prev['R' if s_ == 'L' else 'L']), start=prev[side]); prev[side] = sol
    Y(f, nod=nod, tilt=tilt, expr='yell', arms=dict(prev), rot=105)
head_grab(23, -20, 10); head_grab(25, -18, -12); head_grab(27, -22, 10)
# turn and grab Mervin's right mitten, then haul: lean back hard, legs braced, jerking every few frames
LP.finish()     # (finish is called again at the end; needed so frame_set below evaluates Mervin's eased keys)
def mitt(f):
    s.frame_set(f); bpy.context.view_layer.update(); return bpy.data.objects['Mervin_mitR'].matrix_world.translation.copy()
prevY = {'L': (90, 10, 20), 'R': (90, 10, 20)}
def haul(f, lean, back, expr='yell', nod=-8, step=0):
    tgt = mitt(f); loc = Vector((tgt.x - 0.78 - back, tgt.y - 0.05, 0))
    legs = {'L': (35 + step, 0, 8), 'R': (-30 - step, 0, 30)}
    def body(side, a):
        arms = dict(prevY); arms[side] = a
        Y(f, loc=loc, rot=90 - 18, lean=lean, nod=nod, expr=expr, arms=arms, legs=legs, bob=-0.06, key=False)
    for side, dy in (('L', 0.06), ('R', -0.04)):
        sol, e = K.reach(yu, side, tgt + Vector((-0.04, dy, 0)), lambda a, s_=side: body(s_, a), start=prevY[side]); prevY[side] = sol
    Y(f, loc=loc, rot=90 - 18, lean=lean, nod=nod, expr=expr, arms=dict(prevY), legs=legs, bob=-0.06)
Y(29, rot=120, nod=-6, expr='yell', arms={'L': (70, 10, 20), 'R': (70, 10, 20)}, lean=8)
for f, ln, bk, ex, st in ((32, -14, 0.0, 'yell', 0), (35, -26, 0.05, 'yell', 8), (37, -18, 0.03, 'open', 0), (40, -30, 0.08, 'yell', 10),
                          (42, -22, 0.06, 'open', 0), (45, -34, 0.1, 'yell', 12), (47, -26, 0.08, 'open', 2), (50, -36, 0.12, 'yell', 12),
                          (52, -28, 0.1, 'open', 2), (55, -38, 0.14, 'yell', 14), (FRAMES, -32, 0.13, 'yell', 6)):
    haul(f, ln, bk, ex, step=st)

# ---- a traveller in the back gapes at the tower (one more dumb detail: giant neck pillow too)
nb = W.neighbour(1); nb.place((2.4, 10.2, 0), 160); pl = K.neck_pillow(nb, '#8fe31f'); pl.scale = (1.4, 1.4, 1.4)
for f, ex, nd in ((1, 'wide', -10), (20, 'open', -12), (34, 'wide', -8), (FRAMES, 'open', -10)):
    K.pose(nb, f, nod=nd, turn=-20, expr=ex, arms={'L': (10, 10, 30), 'R': (60, 10, 100)})

# ---- light: warm key on the faces, red board glow
LP.area('FaceKey2', Vector((5.0, 0.5, 3.4)), Vector((5.0, 4.6, 1.6)), energy=420, rgb=(1.0, 0.88, 0.7), size=3)
LP.point('BoardGlow', Vector((6.8, 6.4, 3.4)), 90, (1.0, 0.3, 0.2), 0.5)

# ---- camera: low behind you looking up at the board, slow push + drift right
cam = LP.camera((0, 0, 0), (0, 0, 0), 18)
LP.cam_key(cam, 1, Vector((4.0, 1.2, 0.7)), Vector((5.3, 6.5, 3.5)), lens=16)
LP.cam_key(cam, 26, Vector((3.9, 1.4, 0.75)), Vector((5.1, 6.5, 3.2)), lens=16)
LP.cam_key(cam, FRAMES, Vector((3.6, 1.6, 0.85)), Vector((4.9, 6.5, 2.8)), lens=16)

LP.finish()
if os.environ.get('CHECK'):
    K.screen({'mervHead': lambda: mv.head.matrix_world.translation, 'you': lambda: yu.head.matrix_world.translation,
              'board17': lambda: h['n17'].matrix_world.translation, 'c40': lambda: c40.matrix_world.translation,
              'goose': lambda: g.root.matrix_world.translation, 'tube': lambda: h['tubes'][11].matrix_world.translation,
              'tower': lambda: tw['cases'][9].matrix_world.translation, 'nb': lambda: nb.head.matrix_world.translation}, [1, 26, 44, FRAMES])
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'none': sys.exit(0)
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
