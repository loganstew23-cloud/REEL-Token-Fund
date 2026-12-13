"""SHOT 05 (17.49-20.96 s): "Sir, this is an airport, not a castle," a guard jokes.
Security, day. Camera at the head of the rope line, looking past the tall guard down the queue. The tall thin guard swings the
4-foot sword (tag 4) up into a knight's salute, puffs his chest, cracks the joke (talking, smirking, pointing the sword at
Mervin), then knights Mervin's bin helmet with a CLONK and strikes a hero pose with a wink. Mervin stands there with a grey
security bin on his head like a helmet (duck tower on top), salutes, wobbles at the clonk, grins. Behind the rope the
travellers (neck pillow, sun hat, inflatable flamingo, snorkel) and the short guard crack up: bend, hold bellies, slap knees.
You facepalm behind Mervin; the goose honks along.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|dry|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K, gk2, gk3

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 42; KEYF = dict(a=1, b=21, c=FRAMES)
rad = math.radians
O = W.SEC
SALUTE = 5           # sword up in front of the face
POINT = 12           # "...not a castle": sword points at Mervin
BONK = 22            # knights the bin helmet: CLONK
HERO = 30            # hero pose + wink
LAUGH0 = 14          # the line cracks up

s = W.setup_inside(spp, pct)
sec = W.security(); K.fix_arch(sec)
T.anim_setup(FRAMES)
W.luggage_tower('Lug', (O.x - 0.8, O.y + 6.8, 0), 10)          # same spot as shots 4 and 7
for k in range(3): W.alarm_on(sec, 1, False)

# ---------------------------------------------------------------- layout in camera terms: C + F*depth + R*lateral
C = O + Vector((-0.6, -0.2, 0))
F = Vector((-1.0, -0.35, 0)).normalized(); R = Vector((F.y, -F.x, 0))
def at(depth, lat): return C + F * depth + R * lat
facing = lambda d: math.degrees(math.atan2(d.x, -d.y))
GP = at(2.55, -0.22)                # tall guard
MPOS = at(2.95, 0.72)                # Mervin
camdir = -F
print('GP', GP, 'MPOS', MPOS)

# ---------------------------------------------------------------- MERVIN: bin helmet, salutes, clonk wobble, giggle
mv = W.mervin(); bn = K.bin_helmet(mv)
MRZ = facing((GP - MPOS).normalized() * 0.6 + camdir * 0.4)
def MP(f, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, ex='smile', eyes=None, look=(0, 0), bob=0.0, key=True):
    mv.place(MPOS, MRZ); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs={'L': (3, 5, 5), 'R': (-3, 5, 5)})
    mv.expr(ex, eyes=eyes); mv.look_at(*look)
    if key: mv.key(f)
REST = {'L': (8, 10, 20), 'R': (8, 10, 20)}
MP(1, nod=-4, turn=-10, arms=REST, look=(-0.4, 0.2))
MP(4, nod=-2, turn=-14, arms=REST, look=(-0.6, 0.4), ex='open')
# salute: right mitten up to the bin brim
MP(0, key=False, arms=REST); bpy.context.view_layer.update()
brim = bn.matrix_world @ Vector((-0.12, -0.24, 0.05))
SAL, e = gk2.reach2(mv, 'R', brim, lambda a: MP(0, nod=-6, turn=-12, arms={'L': (8, 10, 20), 'R': a}, key=False))
print('salute err', round(e, 3))
for f in (8, 11, 14, 17):
    MP(f, lean=-6 if f % 2 else -3, nod=-8, turn=-12, tilt=4 if f % 2 else -2, arms={'L': (5, 6, 10), 'R': SAL}, ex='smile', look=(-0.5, 0.3), bob=0.01 * (f % 2))
MP(BONK - 1, lean=-4, nod=-4, turn=-14, arms={'L': (5, 6, 10), 'R': SAL}, ex='smile', look=(-0.4, 0.9))
MP(BONK + 1, lean=4, nod=6, turn=-6, tilt=-10, side=6, arms={'L': (40, 50, 30), 'R': (40, 50, 30)}, ex='wide', eyes='wide', look=(0.3, 0.8), bob=-0.05)
MP(BONK + 3, lean=-2, nod=-2, turn=-12, tilt=8, side=-5, arms={'L': (35, 45, 40), 'R': (35, 45, 40)}, ex='open', look=(-0.6, 0.9), bob=-0.02)
for i, f in enumerate(range(BONK + 5, FRAMES + 1, 2)):
    up = i % 2 == 0
    MP(f, lean=-8 if up else -3, nod=-8 if up else -2, turn=-16, tilt=10 if up else -4, bob=-0.02 if up else 0.01,
       arms={'L': (40, 30, 95 if up else 80), 'R': (40, 30, 95 if up else 80)}, ex='laugh' if up else 'smile', eyes='shut')
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    amp = 2.0 if BONK <= f <= BONK + 6 else 0.7
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * amp, phase=i * 0.9)
# bin rings like a bell at the clonk
for f, (x, y) in ((1, (-6, 8)), (BONK, (-6, 8)), (BONK + 1, (-16, -6)), (BONK + 2, (4, 18)), (BONK + 3, (-12, 0)), (BONK + 5, (-3, 12)), (BONK + 8, (-7, 6)), (FRAMES, (-6, 8))):
    bn.rotation_euler = (rad(x), rad(y), 0); bn.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- TALL GUARD: knight salute, joke, point, clonk, hero pose
tg = W.guard(0)
TRZ = facing((camdir * 0.65 + (MPOS - GP).normalized() * 0.35))
def TG(f, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, ex='neutral', eyes=None, wink=None, bob=0.0, legs=None, rz=None, key=True):
    tg.place(GP, TRZ if rz is None else rz); tg.bob(bob)
    tg.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs or {'L': (6, 8, 8), 'R': (-6, 8, 8)})
    tg.expr(ex, wink=wink, eyes=eyes)
    if key: tg.key(f)
HIP = {'L': (12, 62, 35)}                  # left arm flung out like a showman
def arms(r): return {'L': HIP['L'], 'R': r}
TG(1, lean=-4, arms=arms((35, 15, 70)), ex='smile')
TG(SALUTE - 2, lean=8, nod=10, arms=arms((40, 20, 30)), ex='smile', bob=-0.03)            # wind up
TG(SALUTE, lean=-10, nod=-6, arms=arms((70, 5, 95)), ex='smile', bob=0.04)                 # salute, chest out
TG(SALUTE + 2, lean=-12, nod=-8, arms=arms((72, 5, 92)), ex='open')
talk = [(SALUTE + 4, 'smile'), (SALUTE + 6, 'open'), (SALUTE + 8, 'smile'), (POINT, 'open'), (POINT + 2, 'smile'), (POINT + 4, 'open'), (POINT + 6, 'smile')]
for i, (f, ex) in enumerate(talk):
    pt = f >= POINT
    TG(f, lean=-10 if i % 2 else -6, nod=-6 if i % 2 else 2, turn=(28 if pt else 10) + (4 if i % 2 else -4), tilt=6 if i % 2 else -6,
       arms=arms((88, 35, 5) if pt else (72, 5, 92)), ex=ex, bob=0.02 * (i % 2))
# the clonk: R mitten solved so the sword tip lands on the bin top
s.frame_set(BONK); bpy.context.view_layer.update()
BTOP = bn.matrix_world @ Vector((0.0, 0.0, 0.26))
TG(0, key=False, arms=arms((90, 40, 10)), lean=-4, turn=30)
bpy.context.view_layer.update()
sh = tg.arm['R'][0].matrix_world.translation
VB = (BTOP - sh).normalized(); VB.z += 0.35; VB.normalize()
ROOTB = BTOP - VB * 1.24
CL, e = gk2.reach2(tg, 'R', ROOTB, lambda a: TG(0, key=False, arms=arms(a), lean=-4, nod=-4, turn=30, ex='yell'))
print('clonk err', round(e, 3))
TG(BONK - 2, lean=-16, nod=-10, turn=26, arms=arms((150, 30, 10)), ex='open', bob=0.04)     # raise
TG(BONK, lean=-4, nod=-4, turn=30, arms=arms(CL), ex='yell')                                # CLONK
TG(BONK + 2, lean=-6, nod=-2, turn=30, arms=arms((CL[0] + 12, CL[1], CL[2])), ex='smile')
TG(HERO - 2, lean=6, nod=6, turn=6, arms=arms((40, 20, 30)), ex='smile', bob=-0.03)
TG(HERO, lean=-14, nod=-10, turn=-4, tilt=8, arms=arms((165, 12, 5)), ex='smile', wink='L', bob=0.05,
   legs={'L': (25, 10, 30), 'R': (-6, 8, 8)})
TG(HERO + 6, lean=-16, nod=-12, turn=-6, tilt=10, arms=arms((168, 12, 5)), ex='smile', wink='L', bob=0.05, legs={'L': (25, 10, 30), 'R': (-6, 8, 8)})
TG(FRAMES, lean=-15, nod=-10, turn=-8, tilt=6, arms=arms((166, 12, 5)), ex='open', bob=0.04, legs={'L': (25, 10, 30), 'R': (-6, 8, 8)})

# ---------------------------------------------------------------- SWORD in the right mitten (direction keyed per frame)
sw = K.sword_rig('Sword'); sw['emerge'](1, 2.0)
UPV = Vector((0, 0, 1))
def tg_fwd():
    return (tg.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
def sword_v(f):
    to_m = (MPOS + Vector((0, 0, 2.0)) - K.arm_point(tg, 'R')).normalized()
    if f < SALUTE - 2: return (UPV * 0.8 - tg_fwd() * 0.55 + R * 0.25).normalized()   # resting on his shoulder
    if f < SALUTE: return (tg_fwd() + UPV * 0.3).normalized()
    if f < POINT: return (UPV + tg_fwd() * 0.12).normalized()                        # salute: blade up in front of the face
    if f < BONK - 2: return (to_m + UPV * 0.15).normalized()                          # pointing at Mervin
    if f < BONK: return (UPV * 0.8 - tg_fwd() * 0.3).normalized()                    # raised to strike
    if f <= BONK + 2: return (BTOP - K.arm_point(tg, 'R')).normalized()               # on the bin
    if f < HERO: return (to_m + UPV * 0.6).normalized()
    return (UPV * 0.75 + R * 0.75 + camdir * 0.15).normalized()                               # hero: up and out over Mervin
for f in range(1, FRAMES + 1):
    s.frame_set(f); bpy.context.view_layer.update()
    K.sword_key(sw, f, K.arm_point(tg, 'R'), sword_v(f), camdir)

# ---------------------------------------------------------------- SHORT GUARD beside him: snorts, then laughs
sg = W.guard(1); SGP = at(1.7, -0.42)
def SGk(f, **kw):
    sg.place(SGP, facing(camdir * 0.6 + (MPOS - SGP).normalized() * 0.4)); sg.bob(kw.pop('bob', 0.0))
    ex = kw.pop('ex', 'neutral'); eyes = kw.pop('eyes', None)
    sg.pose(**kw); sg.expr(ex, eyes=eyes); sg.key(f)
SGk(1, arms={'L': (10, 10, 20), 'R': (10, 10, 20)}, ex='neutral')
SGk(POINT, arms={'L': (60, 10, 100), 'R': (10, 10, 20)}, ex='smile', nod=-8)        # snort behind a mitten
K.laugh_keys(sg, SGP, facing(camdir * 0.6 + (MPOS - SGP).normalized() * 0.4), POINT + 4, FRAMES, period=4, seed=3, slap='L')

# ---------------------------------------------------------------- TRAVELLERS behind the rope: crack up one after another
TRAV = [(0, 'pillow', 1.0, 3.7, -0.95, 0), (1, 'sunhat', 1.15, 4.5, -1.25, 2), (2, 'flamingo', 0.92, 5.3, -0.95, 1),
        (3, 'snorkel', 1.08, 6.1, -1.3, 3), (5, None, 1.22, 6.9, -1.0, 4)]
for idx, (i, extra, hs, dep, lat, delay) in enumerate(TRAV):
    c = K.traveller(i, hs, extra); p = at(dep, lat); p.z = 0
    rz = facing((GP - p).normalized() * 0.5 + camdir * 0.5)
    c.place(p, rz); c.pose(arms={'L': (8, 8, 15), 'R': (8, 8, 15)}); c.expr('neutral'); c.key(1)
    c.pose(lean=6, arms={'L': (8, 8, 15), 'R': (8, 8, 15)}); c.expr('open', eyes='wide'); c.key(POINT + 1)
    K.laugh_keys(c, p, rz, LAUGH0 + delay, FRAMES, period=4 + (idx % 2) * 2, seed=idx + 7, slap='R' if idx % 2 else 'L', strength=0.8 + 0.1 * idx)
    print('trav', idx, [round(v, 2) for v in p])

# ---------------------------------------------------------------- YOU behind Mervin: hands on your nightcap, shaking your head
y = W.you(); YP_ = at(4.6, 0.35); YP_.z = 0; YRZ = facing(camdir)
for i, f in enumerate(range(1, FRAMES + 1, 3)):
    y.place(YP_, YRZ); y.pose(nod=12, turn=18 if i % 2 else -18, arms={'L': (150, 30, 70), 'R': (150, 30, 70)}, legs={'L': (3, 6, 5), 'R': (-3, 6, 5)})
    y.expr('neutral', eyes='shut'); y.key(f)

# ---------------------------------------------------------------- GOOSE at Mervin's feet: honk-laughs
g = W.goose(); GOP = MPOS + R * 0.55 - F * 0.35; GOP.z = 0
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    up = f >= LAUGH0 and i % 2 == 0
    g.place(GOP, facing(camdir) - 30); g.pose(neck=22 if up else 4, head=-28 if up else -4, beak=45 if up else 4, wings=60 if up else 8, lean=-10 if up else 4, turn=-20); g.key(f)

LP.area('Q2_key5', GP + camdir * 2.5 + Vector((0, 0, 2.6)), GP + Vector((0, 0, 1.4)), energy=300, rgb=(1.0, 0.88, 0.72), size=3)

# ---------------------------------------------------------------- camera: head of the line, slow push-in with a small orbit, punch at the clonk
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LOOK = at(3.2, 0.02)
LP.cam_key(cam, 1, C - R * 0.15 + Vector((0, 0, 1.55)), LOOK + Vector((0, 0, 1.45)), lens=19)
LP.cam_key(cam, BONK - 2, C + F * 0.15 + Vector((0, 0, 1.5)), LOOK + Vector((0, 0, 1.5)), lens=20)
LP.cam_key(cam, BONK + 1, C + F * 0.3 + Vector((0, 0, 1.55)), LOOK + R * 0.08 + Vector((0, 0, 1.6)), lens=21)
LP.cam_key(cam, FRAMES, C + F * 0.2 - R * 0.1 + Vector((0, 0, 1.5)), LOOK + Vector((0, 0, 1.65)), lens=20)
gk3.shake(cam, FRAMES, lambda f: (0.015, 0.8) if BONK <= f <= BONK + 3 else (0.0, 0.0), seed=9)

LP.finish()
gk2.screen(cam, [('mvHead', lambda: mv.head.matrix_world.translation), ('bin', lambda: bn.matrix_world.translation), ('tg', lambda: tg.head.matrix_world.translation),
                 ('tip', lambda: sw['tip'].matrix_world.translation), ('sg', lambda: sg.head.matrix_world.translation), ('you', lambda: y.head.matrix_world.translation),
                 ('trav0', lambda: bpy.data.objects['nb0_head'].matrix_world.translation), ('trav4', lambda: bpy.data.objects['nb5_head'].matrix_world.translation)],
           [1, SALUTE, POINT, BONK, HERO, FRAMES], s)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'dry':
    pass
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
