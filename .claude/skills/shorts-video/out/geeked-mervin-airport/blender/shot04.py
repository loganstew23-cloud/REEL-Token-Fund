"""SHOT 04 (12.97-17.49 s): Then the metal detector screams, and guards pull a 4-foot sword from Mervin's pants.
Security, day. Camera side-on to the metal-detector arch, then swings round to Mervin. Mervin floats through the arch, giggling,
the goose waddling after him; the alarm SCREAMS (red ball + red light flashing, the arch hopping and rattling, the goose
honking and flapping). Both guards rush in: the short wide one grabs Mervin's left leg and hoists it out; a sword hilt boings
out of the lederhosen leg; the tall thin guard pulls it out hand over hand like a magician's endless scarf (5 pulls), it
pops free, he staggers back and holds it up (tag 4), the short guard falls on his butt. You slap your forehead in the back.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K, gk2, gk3

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 54; KEYF = dict(a=1, b=30, c=FRAMES)
rad = math.radians
O = W.SEC
ALARM = 6            # Mervin's body enters the arch: the detector screams
STOP = 15            # guards stop him
LIFT = 19            # short guard hoists the left leg
POKE = 21            # hilt boings out of the pants leg
PULLS = [(23, 'L'), (27, 'R'), (31, 'L'), (35, 'R'), (39, 'L')]   # (grab frame, hand); each stroke 3 frames then the other hand
POP = 42             # tip leaves the pants
RAISE = 47           # sword up

s = W.setup_inside(spp, pct)
sec = W.security(); K.fix_arch(sec)
T.anim_setup(FRAMES)
W.luggage_tower('Lug', (O.x - 0.8, O.y + 6.8, 0), 10)          # same spot as shot 7

# ---------------------------------------------------------------- alarm: flashing every 2 frames, extra red wash, arch hops
wash = LP.point('Q2_alarmWash', O + Vector((-2.0, 0.6, 3.0)), 0, (1.0, 0.08, 0.06), 1.0)
for f in range(1, FRAMES + 1):
    on = f >= ALARM and ((f - ALARM) // 2) % 2 == 0
    if f == 1 or f >= ALARM - 1:
        W.alarm_on(sec, f, on)
        wash.data.energy = 650 if on else 0; wash.data.keyframe_insert('energy', frame=f)
gk3.jitter(sec['arch'], FRAMES, lambda f: 0.025 if f >= ALARM else 0.0, seed=4, rot=3.0, hop=True, f_range=(ALARM, FRAMES))
LP.LINEAR.add('Q2_alarmWash')

# ---------------------------------------------------------------- MERVIN: floats through the arch, stopped, leg hoisted, giggles
mv = W.mervin()
MP = O + Vector((-1.5, 2.0, 0)); MRZ = -4
def MPose(f, lean=0, nod=0, turn=0, tilt=0, side=0, arms=None, legs=None, ex='smile', eyes=None, look=(0, 0), bob=0.0, loc=None, rz=None):
    mv.place(loc if loc is not None else MP, MRZ if rz is None else rz); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs or {'L': (3, 4, 5), 'R': (-3, 4, 5)})
    mv.expr(ex, eyes=eyes); mv.look_at(*look); mv.key(f)
# slow floaty walk (2 strides), head lolling, dopey smile; keeps floating after the alarm until stopped
def wex(c, f):
    c.expr('smile' if f < ALARM + 2 else ('laugh' if (f // 2) % 2 else 'smile'), eyes=None if f < ALARM + 2 else 'shut')
    c.head.rotation_euler = (rad(-6), rad(10 if (f // 3) % 2 else -6), rad(-15))
mv.walk(1, STOP - 2, O + Vector((-3.35, 2.0, 0)), MP + Vector((-0.12, 0, 0)), rot_z=90, step=6, arms_swing=18, leg_swing=22, extra=wex)
FRISK = {'L': (10, 80, 10), 'R': (10, 80, 10)}
LEGUP = {'L': (8, 84, 14), 'R': (-4, 4, 6)}
MPose(STOP, rz=40, lean=8, nod=-4, arms={'L': (30, 30, 30), 'R': (30, 30, 30)}, ex='wide', look=(0.6, 0.3))      # bumped into the stop hand
MPose(STOP + 2, lean=-4, nod=-6, turn=10, arms=FRISK, ex='smile', look=(0.5, 0.4))                               # arms out, geeked smile
MPose(LIFT - 1, lean=-6, nod=-8, turn=14, arms=FRISK, ex='open', look=(0.5, -0.5))
MPose(LIFT + 1, lean=-10, side=-8, nod=6, turn=26, arms={'L': (10, 95, 20), 'R': (10, 70, 0)}, legs=LEGUP, ex='wide', look=(0.7, -0.8))
MPose(POKE + 1, lean=-10, side=-8, nod=14, turn=30, arms={'L': (10, 95, 20), 'R': (10, 70, 0)}, legs=LEGUP, ex='open', look=(0.8, -1.0))
# ticklish giggle while the sword comes out: upper body only (hips + left leg stay put so the hem stays still)
for i, f in enumerate(range(PULLS[0][0], POP + 1, 2)):
    up = i % 2 == 0
    MPose(f, lean=-12 if up else -6, side=-8 + (5 if up else -3), nod=14 if up else 2, turn=34 if up else 22, tilt=10 if up else -6,
          arms={'L': (15 if up else 5, 95, 40 if up else 15), 'R': (25 if up else 10, 70, 60 if up else 10)}, legs=LEGUP,
          ex='laugh' if up else 'smile', eyes='shut', look=(0.6, -0.3))
MPose(POP + 2, lean=6, side=-4, nod=-10, turn=34, tilt=8, arms={'L': (20, 120, 30), 'R': (20, 110, 30)}, legs={'L': (14, 30, 20), 'R': (-4, 2, 6)},
      ex='wide', look=(0.9, 0.4), bob=0.03)
MPose(POP + 5, lean=-2, nod=-6, turn=28, arms={'L': (30, 45, 80), 'R': (30, 45, 80)}, ex='laugh', eyes='shut', look=(0.6, 0.3))
for i, f in enumerate(range(POP + 7, FRAMES + 1, 2)):
    up = i % 2 == 0
    MPose(f, lean=-6 if up else 0, nod=-4 if up else -10, turn=26 if up else 32, tilt=10 if up else -2, bob=-0.02 if up else 0.01,
          arms={'L': (35, 40, 95 if up else 80), 'R': (35, 40, 95 if up else 80)}, ex='laugh' if up else 'smile', eyes='shut', look=(0.6, 0.3))
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    amp = 0.6 if f < ALARM else (1.6 if f < POP else 1.1)
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * amp, phase=i * 0.9)

# ---------------------------------------------------------------- hem + pull direction (left leg hoisted, leg static LIFT+1..POP)
s.frame_set(PULLS[0][0]); bpy.context.view_layer.update()
H = K.hem(mv, 'L', 0.8)
U = Vector((0.72, -0.06, 0.69)).normalized()   # out of the leg, towards the tall guard, a bit up
Uh = Vector((U.x, U.y, 0)).normalized()
print('HEM', [round(v, 2) for v in H], 'U', [round(v, 2) for v in U])

# ---------------------------------------------------------------- GOOSE: waddles in after Mervin, honks + flaps at the alarm
g = W.goose()
def G(f, loc, rz, **kw):
    g.place(loc, rz); g.pose(**kw); g.key(f)
for i, f in enumerate(range(1, ALARM + 1, 2)):
    G(f, O + Vector((-4.1 + 0.18 * f, 2.05, 0)), 90, neck=-8, head=6, step=12 if i % 2 else -12)
GP = MP + Vector((-0.75, -0.55, 0))
for i, f in enumerate(range(ALARM + 1, FRAMES + 1, 2)):
    up = i % 2 == 0
    loc = O + Vector((-4.1 + 0.18 * ALARM, 2.05, 0)).lerp(GP, min(1, (f - ALARM) / 10)) if f < ALARM + 11 else GP
    G(f, loc + Vector((0, 0, 0.12 if (up and f < POP + 4) else 0)), 90 if f < ALARM + 8 else 20, neck=25 if up else 5, head=-30 if up else -8,
      beak=50 if up else 5, wings=80 if up else 20, lean=-10 if up else 6, turn=-20 if up else 10)

# ---------------------------------------------------------------- the GUARDS (orange vests), staged flat left -> right for the camera
# short wide guard: rushes in, hugs Mervin's kicked-out left boot (holds the leg up), lands on his butt at the pop.
# tall thin guard: STOP hand, then pulls the sword out of the pants leg hand over hand (5 pulls), staggers, raises it.
sg = W.guard(1); tg = W.guard(0)
def mk(c):
    def P(f, loc, rz, lean=0, nod=0, turn=0, tilt=0, arms=None, ex='neutral', eyes=None, bob=0.0, legs=None, side=0, key=True):
        c.place(loc, rz); c.bob(bob)
        c.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, arms=arms, legs=legs or {'L': (6, 6, 8), 'R': (-8, 6, 8)})
        c.expr(ex, eyes=eyes)
        if key: c.key(f)
    return P
SG, TG = mk(sg), mk(tg)
facing = lambda d: math.degrees(math.atan2(d.x, -d.y))         # rot_z that faces horizontal direction d
def ankle():
    return mv.leg['L'][2].matrix_world.translation.copy()
s.frame_set(POKE + 1); bpy.context.view_layer.update()
AN = ankle()
SGB = Vector((AN.x + 0.4, AN.y - 0.02, 0)); SGRZ = facing(Vector((-1, 0.1, 0)))
TGP = Vector((H.x + 0.72, H.y + 0.4, 0)); TGRZ = facing(Vector((-0.8, -0.6, 0)))
print('AN', AN, 'SGB', SGB, 'TGP', TGP)
SG0 = O + Vector((1.2, 3.4, 0)); TG0 = O + Vector((0.4, -0.4, 0))
def run(P, c0, c1, rz, f0, f1, lean=14):
    for i, f in enumerate(range(f0, f1 + 1, 2)):
        t = min(1.0, (f - f0 + 2) / (f1 - f0 + 2)); ph = 1 if i % 2 else -1
        P(f, c0.lerp(c1, t), rz, lean=lean, nod=-8, ex='yell', arms={'L': (-35 * ph, 12, 35), 'R': (35 * ph, 12, 35)},
          legs={'L': (35 * ph, 4, 25), 'R': (-35 * ph, 4, 25)}, bob=0.05 if ph > 0 else 0)
SG(1, SG0, 150, arms={'L': (5, 10, 20), 'R': (5, 10, 20)}); SG(ALARM, SG0, 150, ex='wide', eyes='wide', arms={'L': (5, 30, 20), 'R': (5, 30, 20)})
run(SG, SG0, SGB, facing(SGB - SG0), ALARM + 2, LIFT - 3)
TG(1, TG0, 60, arms={'L': (10, 10, 30), 'R': (10, 10, 30)}); TG(ALARM, TG0, 60, ex='wide', eyes='wide', arms={'L': (10, 30, 30), 'R': (10, 30, 30)})
STOPP = MP + Vector((0.65, -0.5, 0))
run(TG, TG0, STOPP, facing(STOPP - TG0), ALARM + 2, STOP - 1)
TG(STOP, STOPP, facing(MP - STOPP), lean=-8, nod=4, ex='yell', arms={'L': (95, 25, 0), 'R': (20, 10, 20)})        # STOP!
TG(STOP + 2, STOPP + Vector((0.1, 0.15, 0)), facing(MP - STOPP), lean=-4, ex='open', arms={'L': (80, 25, 10), 'R': (10, 10, 30)})
TG(POKE - 1, TGP, TGRZ, lean=10, nod=-10, ex='neutral', arms={'L': (40, 20, 30), 'R': (40, 20, 30)})
# short guard hugs the boot (mittens either side of it) and keeps the leg up until the pop
prevL = prevR = None
SG(LIFT - 1, SGB + Vector((0.05, 0, 0)), SGRZ, lean=40, nod=-20, ex='yell', arms={'L': (60, 10, 20), 'R': (60, 10, 20)}, bob=-0.12,
   legs={'L': (40, 8, 60), 'R': (40, 8, 60)})
for f, kw in ((LIFT + 1, dict(lean=-10, nod=10, ex='yell', bob=0.04)), (POKE + 1, dict(lean=4, nod=-4, ex='wide', eyes='wide')),
              (30, dict(lean=2, nod=4, ex='open', tilt=8)), (36, dict(lean=6, nod=6, ex='yell', tilt=-8)), (POP - 1, dict(lean=4, nod=0, ex='open', tilt=6))):
    s.frame_set(f); bpy.context.view_layer.update()
    a = ankle()
    tL = a + Vector((0.06, -0.1, 0.03)); tR = a + Vector((0.06, 0.1, 0.03))
    L, eL = gk2.reach2(sg, 'L', tL, lambda arm: SG(f, SGB, SGRZ, arms={'L': arm, 'R': prevR or (60, 10, 40)}, key=False, **kw), start=prevL)
    R, eR = gk2.reach2(sg, 'R', tR, lambda arm: SG(f, SGB, SGRZ, arms={'L': L, 'R': arm}, key=False, **kw), start=prevR)
    if max(eR, eL) > 0.05: print('SG reach', f, round(eL, 3), round(eR, 3))
    prevL, prevR = L, R; sg.key(f)
# the pop: the leg drops, he flies back onto his butt
FALL = SGB + Vector((0.02, 0.42, 0))
SG(POP + 1, SGB.lerp(FALL, 0.4), SGRZ, lean=-30, nod=24, ex='yell', bob=0.04, arms={'L': (110, 60, 10), 'R': (110, 60, 10)},
   legs={'L': (50, 10, 20), 'R': (30, 10, 10)})
SG(POP + 3, FALL, SGRZ, lean=-16, nod=8, ex='yell', bob=-0.43, arms={'L': (130, 70, 10), 'R': (130, 70, 10)},
   legs={'L': (82, 12, 12), 'R': (82, 16, 12)})
SG(POP + 6, FALL, SGRZ, lean=-8, nod=-6, ex='wide', eyes='wide', bob=-0.43, arms={'L': (20, 50, 20), 'R': (20, 50, 20)},
   legs={'L': (82, 12, 12), 'R': (82, 16, 12)})
SG(FRAMES, FALL, SGRZ + 25, lean=-12, nod=-14, turn=-25, ex='open', eyes='wide', bob=-0.43, arms={'L': (25, 50, 20), 'R': (60, 20, 10)},
   legs={'L': (82, 12, 12), 'R': (82, 16, 12)})

# pull schedule: the holding mitten pulls from a=A0 to a=A1 along U (3 frames), the free one goes back to A0 for the next grab
A0, A1 = 0.22, 0.44
hold = {}; targets = {}
d = 0.22
for k, (fg, hand) in enumerate(PULLS):
    other = 'L' if hand == 'R' else 'R'
    s_off = d - A0
    for j, ff in enumerate(range(fg, fg + 4)):
        hold[ff] = (hand, s_off)
        targets[ff] = {hand: A0 + (A1 - A0) * min(1.0, j / 3), other: A1 - (A1 - A0) * min(1.0, j / 3)}
    d = s_off + A1
print('final d', round(d, 2))
def side_off(hand):       # mittens slightly either side of the blade line so they don't sit inside each other
    return Vector((0, 0.03 if hand == 'R' else -0.03, 0))
prev = {'L': None, 'R': None}
for ff in [POKE + 1] + sorted(targets):
    s.frame_set(ff); bpy.context.view_layer.update()
    if ff == POKE + 1:
        tgt = {'L': 0.3, 'R': 0.5}; j = 0; loc = TGP
        kw = dict(lean=20, nod=-24, ex='wide', eyes='wide')
    else:
        k = [i for i, (fg, _) in enumerate(PULLS) if fg <= ff][-1]; j = ff - PULLS[k][0]
        loc = TGP + Vector((0.03 * k + 0.03 * min(1, j / 3), 0.01 * k, 0))
        kw = dict(lean=30 - 14 * min(1, j / 3), nod=-14, ex='yell' if j in (1, 2) else 'open', tilt=7 if k % 2 else -7, side=5 if k % 2 else -5,
                  legs={'L': (16, 6, 18), 'R': (-16, 6, 10)})
        tgt = targets[ff]
    for hand in ('R', 'L'):
        other = 'L' if hand == 'R' else 'R'
        P = H + U * tgt[hand] + side_off(hand)
        if ff in hold and hold[ff][0] != hand and 0 < j < 3: P = P + Vector((0.05, -0.1, 0.06))    # free mitten swings back past it
        ang, e = gk2.reach2(tg, hand, P, lambda arm, hand=hand, other=other: TG(ff, loc, TGRZ, arms={hand: arm, other: prev[other] or (50, 10, 40)}, key=False, **kw),
                            start=prev[hand])
        if e > 0.05: print('TG reach', ff, hand, round(e, 3))
        prev[hand] = ang
    TG(ff, loc, TGRZ, arms={'L': prev['L'], 'R': prev['R']}, **kw)
LASTH, LASTS = hold[POP]
SNATCH = POP + 4
STAG = TGP + Vector((0.45, 0.25, 0))
TG(POP + 2, TGP.lerp(STAG, 0.7), TGRZ - 10, lean=-24, nod=16, ex='wide', eyes='wide', arms={'L': (85, 20, 10), 'R': (40, 30, 40)}, bob=0.04,
   legs={'L': (-25, 6, 10), 'R': (25, 6, 20)})

# ---------------------------------------------------------------- SWORD: hidden, boings out at POKE, pulled hand over hand, pops, flipped, raised
sw = K.sword_rig('Sword')
CAMDIR = Vector((0, -1, 0.1))
HANG = Vector((-0.35, -0.2, -1)).normalized()       # dangling from the mitten by the blade, hilt swinging up
RAISEV = Vector((0.08, -0.15, 1)).normalized()
def sword_at(f):
    """(root, v, dd) of the sword at frame f from whoever holds it (scene evaluated at f)."""
    Hf = K.hem(mv, 'L', 0.8)
    if f < POKE: return Hf + U * 0.02, -U, 0.0
    if f < PULLS[0][0]:
        dd = {POKE: 0.34, POKE + 1: 0.18}.get(f, 0.22); return Hf + U * dd, -U, dd
    if f in hold:
        hand, so = hold[f]; P = K.arm_point(tg, hand) - side_off(hand)
        v = (Hf - P).normalized(); root = P - v * so; return root, v, (Hf - root).length
    if f < SNATCH:      # the pop flings it up: it spins once over his head and drops into his right mitten
        t = (f - POP) / (SNATCH - POP)
        ang = -133.8 + t * 498.0
        v = Vector((math.sin(rad(ang)), -0.05, math.cos(rad(ang)))).normalized()
        return REL.lerp(CATCH, t) + Vector((0, 0, 0.75 * math.sin(math.pi * t))), v, 2.0
    t = min(1.0, (f - SNATCH) / 2.0); v = CATCHV.lerp(RAISEV, t).normalized()
    return K.arm_point(tg, 'R'), v, 2.0
s.frame_set(POP); bpy.context.view_layer.update()
REL, _, _ = sword_at(POP)
TG(SNATCH, STAG, TGRZ - 20, lean=-12, nod=18, ex='yell', arms={'L': (95, 20, 15), 'R': (125, 12, 20)}, bob=0.04)
s.frame_set(SNATCH); bpy.context.view_layer.update()
CATCH = K.arm_point(tg, 'R')
CATCHV = Vector((math.sin(rad(4.6)), -0.05, math.cos(rad(4.6)))).normalized()
TG(SNATCH + 2, STAG, TGRZ - 30, lean=-14, nod=14, ex='wide', eyes='wide', arms={'L': (20, 50, 30), 'R': (150, 15, 15)}, bob=0.05)
TG(SNATCH + 4, STAG, TGRZ - 36, lean=-10, nod=10, ex='smile', arms={'L': (10, 55, 60), 'R': (165, 10, 5)}, bob=0.02)
TG(FRAMES - 2, STAG, TGRZ - 40, lean=-12, nod=12, turn=-15, ex='smile', arms={'L': (10, 55, 80), 'R': (168, 8, 5)}, bob=0.03)
TG(FRAMES, STAG, TGRZ - 42, lean=-10, nod=10, turn=-20, ex='smile', arms={'L': (10, 55, 85), 'R': (166, 8, 5)}, bob=0.02)
for f in range(1, FRAMES + 1):
    s.frame_set(f); bpy.context.view_layer.update()
    root, v, dd = sword_at(f)
    sw['emerge'](f, dd)
    K.sword_key(sw, f, root, v, CAMDIR)
    for o in [sw['root']] + list(sw['root'].children_recursive): o.hide_render = f < POKE; o.keyframe_insert('hide_render', frame=f)

# ---------------------------------------------------------------- YOU in the back: already through, slaps forehead twice
y = W.you(); YP_ = O + Vector((-0.6, 4.7, 0)); YRZ = -10
def YP(f, lean=0, nod=0, turn=0, tilt=0, arms=None, ex='neutral', eyes=None, bob=0.0):
    y.place(YP_, YRZ); y.bob(bob); y.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, arms=arms, legs={'L': (3, 6, 5), 'R': (-3, 6, 5)})
    y.expr(ex, eyes=eyes)
YP(1, arms={'L': (8, 10, 20), 'R': (8, 10, 20)}, ex='neutral'); y.key(1)
YP(ALARM + 2, arms={'L': (8, 10, 20), 'R': (8, 10, 20)}, ex='wide', eyes='wide', nod=-6); y.key(ALARM + 2)
y.place(YP_, YRZ); bpy.context.view_layer.update()
fh = y.head.matrix_world @ Vector((0.0, -y.head_r * 1.05, y.head_r * 1.15))
SLAP, e = gk2.reach2(y, 'R', fh, lambda a: YP(0, arms={'L': (8, 10, 20), 'R': a}, nod=10, tilt=8))
print('YOU slap err', round(e, 3))
for f0 in (STOP + 2, POP + 1):
    YP(f0 - 2, arms={'L': (8, 10, 20), 'R': (140, 30, 60)}, ex='open', nod=-8); y.key(f0 - 2)
    YP(f0, arms={'L': (8, 20, 20), 'R': SLAP}, ex='yell', eyes='shut', nod=10, tilt=8, bob=-0.03); y.key(f0)
    YP(f0 + 4, arms={'L': (8, 20, 20), 'R': SLAP}, ex='neutral', eyes='shut', nod=14, tilt=-6, bob=-0.02); y.key(f0 + 4)
YP(FRAMES, arms={'L': (8, 20, 20), 'R': SLAP}, ex='neutral', eyes='shut', nod=18, tilt=-10, bob=-0.03); y.key(FRAMES)

# ---------------------------------------------------------------- light: warm key on the faces
LP.area('Q2_key', MP + Vector((1.5, -3.0, 2.6)), MP + Vector((0.6, 0, 1.2)), energy=320, rgb=(1.0, 0.88, 0.72), size=3)

# ---------------------------------------------------------------- camera: side-on to the arch, follows Mervin, pushes in on the pull, tilts up
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
LP.cam_key(cam, 1, O + Vector((0.0, 0.45, 1.45)), O + Vector((-3.0, 2.05, 1.95)), lens=20)
LP.cam_key(cam, ALARM + 3, O + Vector((-0.35, 0.1, 1.45)), O + Vector((-2.4, 2.0, 1.85)), lens=20)
LP.cam_key(cam, STOP, O + Vector((-1.5, -1.6, 1.35)), O + Vector((-1.1, 2.0, 1.15)), lens=22)
LP.cam_key(cam, 26, O + Vector((-1.0, -1.35, 1.2)), O + Vector((-0.85, 2.0, 1.15)), lens=22)
LP.cam_key(cam, 40, O + Vector((-0.95, -1.15, 1.2)), O + Vector((-0.8, 2.0, 1.2)), lens=22)
LP.cam_key(cam, FRAMES, O + Vector((-1.05, -1.6, 1.35)), O + Vector((-0.8, 2.0, 1.55)), lens=20)
gk3.shake(cam, FRAMES, lambda f: (0.012, 0.5) if f >= ALARM else (0.0, 0.0), seed=7, every=1)

LP.finish()
gk2.screen(cam, [('mvHead', lambda: mv.head.matrix_world.translation), ('hem', lambda: K.hem(mv, 'L')), ('tg', lambda: tg.head.matrix_world.translation), ('grip', lambda: sw['root'].matrix_world.translation),
                 ('sg', lambda: sg.head.matrix_world.translation), ('you', lambda: y.head.matrix_world.translation),
                 ('swordTip', lambda: sw['tip'].matrix_world.translation), ('deskTL', O + Vector((-0.2, 0.0, 1.0))), ('deskBL', O + Vector((-0.2, 0.0, 0.0)))], [1, 5, 9, 12, STOP, 30, POP, FRAMES], s)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'dry':
    pass
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
