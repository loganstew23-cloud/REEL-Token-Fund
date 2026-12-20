"""SHOT 12 (44.28-49.25 s): So you sleep in Mervin's bouncy castle, between 7 elephants and 3 raccoons.
Mervin's living room at dawn (warm lamp, grey-blue-pink dawn through the window). Close on you asleep sitting up on the
couch, snoring, eye bags, a raccoon curled on your nightcap and two on your lap; the camera pulls back and up to reveal the
7 numbered circus elephants asleep all around you, filling the room piled two-high like sleeping puppies, a tipped circus stool and peanuts on the floor), the goose asleep on top of the tallest one, and Mervin red-eyed and grinning, rocking in the armchair.
The whole room sways gently.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame>|proj [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q4 as K
import kit_q3 as K3        # fix_elephant: saddle cloth + numbers on it (matches shot 9)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 60; KEYF = dict(a=1, b=30, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
K.dawn()
LR = W.living_room()
O = LR['origin']
K.lr_setup(LR, couch_x=401.6, couch_len=3.0, chair=(402.75, -1.75, -30), lamp=(401.25, 0.45), widen=(1.5, 3.0))
K.lr_dressing(LR)
K.lr_front_ext(LR, 3.0)
T.anim_setup(FRAMES)
CX = 401.6; CY = 2.0; SEAT = O.z + LR['couch']['seat_z']
BREATH = 14

# ---- you: asleep sitting up in the middle of the couch, head lolled back and to the side, snoring
you = W.you()
YOU = Vector((CX, CY - 0.28, 0.06))
def Y(f, snore):
    you.place(YOU, 0)
    you.pose(lean=6 + 3 * snore, nod=14 + 8 * snore, tilt=-16, turn=8,
             arms={'L': (8, 14, 30), 'R': (8, 14, 30)}, legs={'L': (84, 8, 86), 'R': (84, 8, 86)})
    you.expr('open' if snore > 0.5 else 'sleep', eyes='shut'); you.key(f)
for f in range(1, FRAMES + 1, 2):
    Y(f, 0.5 - 0.5 * math.cos(2 * math.pi * (f - 1) / BREATH))

# ---- 3 raccoons curled up asleep: one on your nightcap, two on your lap
bpy.context.view_layer.update()
rac = []
rh = W.raccoon('Racc0', (0, 0, 0), 0, 0.62); K.raccoon_curl(rh, 0.62)
rh['root'].parent = you.head; rh['root'].location = (0.0, 0.03, you.head_r * 2.0); rh['root'].rotation_euler = (0, 0, rad(-70))
rac.append(rh)
for i, (dx, rz) in enumerate(((-0.13, -20), (0.14, 200))):
    r = W.raccoon(f'Racc{i + 1}', (0, 0, 0), 0, 0.62); K.raccoon_curl(r, 0.62)
    r['root'].parent = you.hips; r['root'].location = (dx, -0.22, 0.07); r['root'].rotation_euler = (0, 0, rad(rz)); rac.append(r)

# ---- Mervin rocking in the armchair, red-eyed and grinning (he is parented to the chair, which rocks)
mv = W.mervin()
ch = LR['chair']['root']
mv.root.parent = ch
def M(f, k):
    mv.place(Vector((0, 0.1, 0.0)), 0, drop=0.37)
    mv.pose(lean=-8 + 4 * k, nod=-4 + 6 * k, turn=-10, tilt=4 * k,
            arms={'L': (30, 22, 40), 'R': (30, 22, 40)}, legs={'L': (82, 6, 82), 'R': (82, 6, 82)})
    mv.expr('smile'); K.half_eyes(mv, 0.6); mv.look_at(0.3, 0.1); mv.key(f)
ROCK = 20
for f in range(1, FRAMES + 1, 2):
    k = math.sin(2 * math.pi * (f - 1) / ROCK)
    ch.rotation_euler = (rad(4.5 * k), 0, rad(-30)); ch.location.z = O.z + 0.04 * max(0, k); ch.keyframe_insert('rotation_euler', frame=f)
    ch.keyframe_insert('location', frame=f)
    M(f, 0.5 + 0.5 * k)
for i, f in enumerate(range(1, FRAMES + 1, 4)):
    W.duck_wobble(mv, f, amp=0.5 if i % 2 else -0.5, phase=i * 0.8)

# ---- 7 elephants asleep, filling the room (all face +-X so their numbered blankets face the camera)
LIE = dict(legs=(80, -80, 80, -80), bob=-0.55)
ELE = {}
def ele(num, s, x, y, rz, lying, on=None):
    e = W.Elephant(f'Ele{num}', num, s, (x, y, O.z), rz); K.elephant_sleep(e); K3.fix_elephant(e); e.lying = lying; e.on = on; ELE[num] = e
    return e
ele(1, 0.66, 399.0, CY - 0.05, 0, True)           # back left on the floor, head on the left couch arm
ele(2, 0.58, 398.95, CY - 0.05, 0, True, on=1)    # asleep ON TOP of number 1 (elephant puppy pile)
ele(7, 0.84, 404.55, CY + 0.1, 180, False)        # the tallest: standing right of the couch, head over the right arm
ele(3, 0.62, 399.55, 0.3, 0, True)                # middle left, nose to nose with 4 in front of your feet
ele(4, 0.62, 404.3, 0.3, 0, True)              # middle right
ele(6, 0.54, 404.35, 0.3, 0, True, on=4)         # asleep on top of number 4
ele(5, 0.56, 400.35, -1.55, 0, True)              # front left
def E_key(e, f, ph):
    b = math.sin(2 * math.pi * (f - 1) / BREATH + ph)
    if e.on:
        lo = ELE[e.on]                                    # lying on the lower one's back (blanket top ~2.25 s above its feet)
        e.root.location.z = O.z + 2.2 * lo.s - 0.08 + 0.19 * e.s + 0.03 * lo.s * math.sin(2 * math.pi * (f - 1) / BREATH + lo.num_ph)
        e.pose(legs=(-60, -70, 60, 70), bob=-1.0 + 0.03 * b, tilt=3, head=22 + 2 * b, trunk=(60 + 6 * b, 40, 30), ears=(10 + 6 * b, 10 + 6 * b), tail=-110)
    elif e.lying:
        e.pose(legs=(-80, -80, 80, 80), bob=-1.0 + 0.03 * b, tilt=4, head=10 + 2 * b, trunk=(40 + 6 * b, 30, 25), ears=(12 + 6 * b, 12 + 6 * b), tail=-120)
    else:
        e.pose(legs=(0, 0, 0, 0), bob=0.02 * b, tilt=0, head=14 + 2 * b, trunk=(28 + 6 * b, 30, 30), ears=(15 + 8 * b, 15 + 8 * b), tail=-150)
    e.key(f)
for n, e in ELE.items(): e.num_ph = n * 0.9
for n, e in ELE.items():
    for f in range(1, FRAMES + 1, 3):
        E_key(e, f, n * 0.9)

# ---- the goose asleep on top of the tallest elephant
g = W.goose()
bpy.context.view_layer.update()
top = ELE[7].body.matrix_world @ Vector((0, 0, 1.25 * 0.95 * ELE[7].s * 0.96))
K.K4.goose_asleep(g, top, 160, FRAMES, breath=BREATH)
g.root.parent = ELE[7].body; g.root.matrix_parent_inverse = ELE[7].body.matrix_world.inverted()

# ---- circus clutter on the floor: a tipped-over elephant stool and peanuts
stool = K.circus_stool('Stool', (401.35, -2.55, O.z), tipped=90, rot_z=25)
K.peanuts('Peanut', (401.8, -2.2, O.z), 16, 0.8)
K.peanuts('PeanutB', (400.6, -0.6, O.z), 8, 0.4, seed=5)

# ---- the whole room sways gently as one piece
sway = K.sway_rig(LR, extra=[you.root, ch, stool] + [e.root for e in ELE.values()] + [o for o in bpy.data.objects if o.name.startswith('Peanut')])
for f in range(1, FRAMES + 1, 3):
    a = math.sin(2 * math.pi * (f - 1) / 30)
    sway.rotation_euler = (rad(0.4 * math.cos(2 * math.pi * f / 30)), rad(1.2 * a), 0)
    sway.location = Vector((O.x, O.y + 2.0, O.z)) + Vector((0.04 * a, 0, 0))
    sway.keyframe_insert('rotation_euler', frame=f); sway.keyframe_insert('location', frame=f)
    lamp = LR['lamp']; lamp.rotation_euler = (rad(2 * math.cos(2 * math.pi * f / 30)), rad(-6 * math.sin(2 * math.pi * (f - 5) / 30)), 0)
    lamp.keyframe_insert('rotation_euler', frame=f)

# ---- light: warm lamp + fill (room), dawn spill through the window, soft key on your face
LP.area('DawnWin', Vector((401.8, 4.4, 2.6)), Vector((401.6, 1.2, 0.6)), energy=120, rgb=(0.75, 0.8, 1.0), size=2.0)
LP.area('KeyFace', Vector((401.0, -1.5, 2.8)), Vector((401.6, 1.8, 1.0)), energy=160, rgb=(1.0, 0.82, 0.62), size=2.5)

# ---- camera: close on your sleeping face, pulling back and up to the whole crowded room
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
P0, L0 = Vector((CX + 0.05, 0.62, 1.22)), Vector((CX + 0.05, CY - 0.2, 1.05))
P1, L1 = Vector((CX + 0.15, -4.2, 3.35)), Vector((CX + 0.15, 0.7, 0.1))
for f in range(1, FRAMES + 1, 2):
    u = T.ease((f - 6) / (FRAMES - 12)); uz = T.ease((f - 4) / (FRAMES - 22))      # rise first, then pull back
    p = P0.lerp(P1, u); p.z = P0.z + (P1.z - P0.z) * uz
    LP.cam_key(cam, f, p, L0.lerp(L1, u), lens=24 - 8 * u)

LP.finish()

if mode == 'proj':
    K.report(cam, dict(you=lambda: you.head.matrix_world.translation, mervin=lambda: mv.head.matrix_world.translation,
                       goose=lambda: g.body.matrix_world.translation,
                       **{f'e{n}': (lambda e=e: e.body.matrix_world @ Vector((0, -1.27 * e.s, 0.05 * e.s))) for n, e in ELE.items()}),
             [1, 15, 30, 45, FRAMES])
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
