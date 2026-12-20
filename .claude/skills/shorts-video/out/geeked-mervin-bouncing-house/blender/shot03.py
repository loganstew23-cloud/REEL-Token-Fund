"""SHOT 03 (7.94-12.37 s): "Mervin, that's not a house, that's a bouncy castle for raccoons," you yell.
Day. Low camera behind you: you stomp across the sidewalk up to Mervin's house on its 40 red balls, pointing up and
shaking a fist, yelling, nightcap flopping. On "bouncy castle" the whole house boings on its balls like a bouncy castle
(balls squash, house hops). On "raccoons" 3 raccoons in party hats pop their masked heads out of the gaps between the
balls and stare at you; you whip round, point down at them; they tilt their heads in unison and blink.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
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
FRAMES = 53; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street()
K1.fix_gables()
car = st['car']; car.location.x -= 0.55; car.location.y += 1.5      # same parking fix as shot 2 (clear of the fence)
pile = bpy.data.objects['LeafPile2']; pile.scale = (1.27, 1.27, 0.45)  # Mervin exploded this pile in shot 2
T.anim_setup(FRAMES)

def ground_z(p):
    """Top of what you stand on: sidewalk 0.08, road 0.025, lawn 0."""
    return 0.08 if -6.4 < p.y < -5.0 else (0.025 if -11.0 < p.y < -7.0 else 0.0)

# ================================================================ YOU: stomp in, point up, fist shake, yell
you = W.you()
PA = Vector((5.35, -7.55, 0)); PB = Vector((6.55, -4.85, 0))
def YP(f, p, rz=180, lean=0, nod=0, turn=0, tilt=0, arms=None, legs=None, ex='yell', eyes='wide', bob=0.0, twist=0):
    p = Vector(p); you.place((p.x, p.y, ground_z(p)), rz); you.bob(bob)
    you.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, twist=twist, arms=arms, legs=legs)   # lean>0 = forward, nod>0 = chin down
    you.expr(ex, eyes=eyes)
    K.ground_to(you, ground_z(p))
    you.key(f)

POINT_UP = (177, -24, 3)               # (solved with prev_k1.reach: straight up, a little out)                     # right arm stabbing up at the house
FIST = lambda k: (102 + 12 * k, -40, 100 + 28 * k)   # left fist shaking (k = -1 / +1)
talk = lambda f: 'yell' if (f // 2) % 2 == 0 else 'open'
# stomps: a step every 3 frames; contact (both feet down, wide) -> knee up -> slam
steps = [1, 4, 7, 10, 13]
for i, f in enumerate(steps):
    u = i / (len(steps) - 1); p = PA.lerp(PB, u * 0.82); side = 1 if i % 2 else -1
    armR = (60, 18, 40) if f < 3 else POINT_UP
    armL = (-20, 18, 30) if f < 3 else FIST(side)
    YP(f, p, lean=10, nod=-14, arms={'L': armL, 'R': armR}, ex=talk(f) if f > 1 else 'neutral', eyes='open' if f == 1 else 'wide',
       legs={'L': (24 * side, 6, 8), 'R': (-24 * side, 6, 8)}, bob=-0.05, tilt=4 * side)
    if f + 1 <= 13:
        q = PA.lerp(PB, (u + 0.33 / (len(steps) - 1)) * 0.82)
        kl = {'L': (62, 8, 88), 'R': (-6, 6, 6)} if side < 0 else {'L': (-6, 6, 6), 'R': (62, 8, 88)}
        YP(f + 1, q, lean=14, nod=-16, arms={'L': FIST(-side), 'R': POINT_UP if f > 1 else (100, 14, 30)}, ex=talk(f + 1), legs=kl, bob=0.06,
           tilt=-3 * side)
P_STOP = PA.lerp(PB, 0.82)
# "that's not a house": plant, lean in, jab up x2 + fist shake
for f, k, jab in ((15, 1, 0), (17, -1, 14), (19, 1, 0), (20, -1, 14)):
    YP(f, P_STOP, lean=16 + jab * 0.4, nod=-22, arms={'L': FIST(k), 'R': (POINT_UP[0] - jab, POINT_UP[1], 0)}, ex=talk(f),
       legs={'L': (14, 8, 6), 'R': (-14, 8, 6)}, bob=-0.03 + 0.03 * (jab > 0))
# "bouncy castle": the house boings -> you flinch back, arms up, then step in
YP(22, P_STOP, lean=8, nod=-26, arms={'L': FIST(1), 'R': POINT_UP}, ex='open', legs={'L': (14, 8, 6), 'R': (-14, 8, 6)})
YP(24, P_STOP + Vector((0, -0.25, 0)), lean=-16, nod=-30, arms={'L': (150, 50, 30), 'R': (150, 50, 30)}, ex='open', eyes='wide',
   legs={'L': (-10, 10, 20), 'R': (30, 10, 10)}, bob=0.05)
YP(26, P_STOP + Vector((0, -0.3, 0)), lean=-10, nod=-28, arms={'L': (120, 40, 50), 'R': (130, 40, 40)}, ex='yell', legs={'L': (-6, 10, 10), 'R': (16, 10, 6)})
YP(29, P_STOP + Vector((0, -0.12, 0)), lean=14, nod=-20, arms={'L': FIST(-1), 'R': POINT_UP}, ex='yell', legs={'L': (20, 8, 10), 'R': (-14, 8, 6)})
YP(31, P_STOP, lean=18, nod=-20, arms={'L': FIST(1), 'R': (POINT_UP[0] - 14, POINT_UP[1], 0)}, ex='open', legs={'L': (14, 8, 6), 'R': (-14, 8, 6)})
# "for raccoons": whip round to the right, point DOWN at them, fist shake; then freeze, slowly lower the arm
P_R = P_STOP + Vector((0.12, 0.05, 0)); RZ = 132
YP(33, P_STOP, rz=170, lean=10, nod=-6, arms={'L': FIST(-1), 'R': (100, 20, 10)}, ex='yell', legs={'L': (14, 8, 6), 'R': (-14, 8, 6)})
YP(35, P_R, rz=RZ - 6, lean=26, nod=18, turn=10, arms={'L': FIST(1), 'R': (69, 38, 1)}, ex='yell', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)}, bob=-0.03)
YP(36, P_R, rz=RZ, lean=24, nod=16, turn=8, arms={'L': FIST(-1), 'R': (66, 38, 1)}, ex='open', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)})
for f, k in ((38, 1), (40, -1), (42, 1), (44, -1)):
    YP(f, P_R, rz=RZ, lean=26 + 2 * k, nod=18, turn=8, arms={'L': FIST(k), 'R': (66 + 6 * k, 38, 1)}, ex=talk(f), legs={'L': (18, 10, 12), 'R': (-16, 10, 6)},
       bob=-0.02 * k)
YP(46, P_R, rz=RZ, lean=20, nod=14, turn=8, arms={'L': (40, 20, 60), 'R': (55, 30, 8)}, ex='yell', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)})
YP(48, P_R, rz=RZ, lean=16, nod=12, turn=8, tilt=-10, arms={'L': (20, 16, 30), 'R': (34, 8, 20)}, ex='open', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)})
YP(51, P_R, rz=RZ, lean=14, nod=12, turn=8, tilt=-14, arms={'L': (12, 14, 24), 'R': (20, 10, 30)}, ex='neutral', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)})
YP(FRAMES, P_R, rz=RZ, lean=14, nod=12, turn=8, tilt=-14, arms={'L': (12, 14, 24), 'R': (18, 10, 30)}, ex='neutral', legs={'L': (18, 10, 12), 'R': (-16, 10, 6)})
# nightcap flops with every stomp and the flinch
for f, a in ((1, (-20, 70, 0)), (2, (-50, 55, 0)), (4, (5, 85, 0)), (5, (-50, 55, 0)), (7, (5, 85, 0)), (8, (-50, 55, 0)), (10, (5, 85, 0)),
             (11, (-50, 55, 0)), (13, (5, 85, 0)), (15, (-35, 62, 0)), (18, (-10, 80, 0)), (22, (-20, 70, 0)), (24, (40, 100, 0)), (26, (-40, 60, 0)),
             (29, (-5, 82, 0)), (33, (-30, 64, 0)), (35, (30, 95, 0)), (37, (-25, 66, 0)), (41, (-12, 76, 0)), (46, (-28, 66, 0)), (FRAMES, (-20, 70, 0))):
    you.cap_tip.rotation_euler = tuple(rad(x) for x in a); you.cap_tip.keyframe_insert('rotation_euler', frame=f)

# ================================================================ HOUSE: boings like a bouncy castle on "bouncy castle"
balls = st['mervin']['balls']; fl_e = st['mervin']['float']
rigs = [K.squash_rig(b) for b in balls]
TOPB = W.BALL_R * 0.92 * 2
BOING = [(1, 1.0, 0.0, 0, 0), (21, 1.0, 0.0, 0, 0), (23, 0.8, None, 1.0, -0.6), (25, 1.07, 0.42, -1.6, 0.9), (27, 0.86, None, 1.2, -0.5),
         (29, 1.03, 0.14, -0.5, 0.3), (31, 0.95, None, 0.3, -0.1), (33, 1.0, 0.0, 0, 0), (FRAMES, 1.0, 0.0, 0, 0)]
hk = []
for f, sq, air, ax, ay in BOING:
    for r in rigs: K.squash_key(r, f, sq)
    dz = (TOPB * (sq - 1)) if air is None else air      # squashed: the house sinks with the ball tops; airborne: hops clear
    hk.append((f, ax, ay, dz))
K.wobble_house(fl_e, hk)

# ================================================================ RACCOONS: party hats, pop out of the low gaps, stare, tilt, blink
GAPS = [(6.69, -3.04, 0.25, 1.6, ('#f2c21a', '#d8336a')), (7.73, -3.12, 0.24, 1.55, ('#3fb8d8', '#f4efe2')),
        (8.62, -3.3, 0.25, 1.55, ('#7ad84a', '#8a3fd0'))]
POP = [34, 36, 38]
racs = []
for i, (gx, gy, gz, sc, hat) in enumerate(GAPS):
    rc = W.raccoon(f'Racc{i}', (0, 0, 0), -90, sc)
    K.party_hat(f'Racc{i}_hat', rc['head'], (-0.01 * sc, 0, 0.12 * sc), hat, size=sc * 0.9, rot=(rad(12 * (1 if i % 2 else -1)), rad(24), 0))   # tipped forward, clear of the ball above
    head_off = Vector((0, -0.28 * sc, 0.32 * sc))
    out = Vector((gx, gy, gz)) - head_off; hid = out + Vector((0, 0.5, -1.0))      # tucked below the lawn behind the balls (party hat too)
    def RK(f, loc, rz=-90, tilt=0, nod=0):
        rc['root'].location = loc; rc['root'].rotation_euler = (0, 0, rad(rz)); rc['root'].keyframe_insert('location', frame=f)
        rc['root'].keyframe_insert('rotation_euler', frame=f)
        rc['head'].rotation_euler = (rad(tilt), rad(nod), 0); rc['head'].keyframe_insert('rotation_euler', frame=f)
    fp = POP[i]; look = math.degrees(math.atan2(P_R.y + 0.3 - gy, P_R.x - gx))      # face turned to you (raccoon faces +X)
    RK(1, hid); RK(fp - 1, hid)
    RK(fp, out + Vector((0, -0.08, 0.03)), rz=-90, nod=-10)                  # pop (overshoot)
    RK(fp + 1, out + Vector((0, 0.02, 0)), rz=-90, nod=4)
    RK(fp + 2, out, rz=look, nod=0)                                          # snap to stare at you
    RK(45, out, rz=look, nod=0)
    RK(47, out, rz=look, tilt=-22, nod=-4)                                   # all three tilt their heads at once
    RK(49, out, rz=look, tilt=-20, nod=-4)
    RK(FRAMES, out, rz=look, tilt=-24, nod=-6)
    # tail flick + blink (middle one blinks twice, out of sync)
    tl = rc['tail']
    for f, a in ((1, -120), (fp + 2, -120), (fp + 4, -95), (fp + 6, -125), (FRAMES, -110)):
        tl.rotation_euler = (0, rad(a), 0); tl.keyframe_insert('rotation_euler', frame=f)
    for sy in (1, -1):
        e = bpy.data.objects[f'Racc{i}_eye{sy}']
        blinks = [50] if i != 1 else [44, 51]
        e.scale = (1, 1, 1); e.keyframe_insert('scale', frame=1)
        for b in blinks:
            for f, z in ((b - 1, 1.0), (b, 0.1), (b + 1, 1.0)):
                e.scale = (1, 1, z); e.keyframe_insert('scale', frame=f)
        LP.STEP.add(e.name)
    racs.append(rc)

# ================================================================ camera: low behind you, tracking in, swings round to the right
CAMS = [(1, (4.85, -9.35, 0.3), (6.3, -2.6, 5.0), 17), (13, (5.75, -7.3, 0.3), (6.5, -2.6, 4.9), 17),
        (21, (5.9, -7.45, 0.32), (6.5, -2.6, 4.6), 17), (31, (6.35, -7.75, 0.36), (6.6, -2.8, 3.9), 17),
        (38, (7.75, -7.45, 0.36), (6.95, -3.55, 2.2), 19), (FRAMES, (8.35, -7.15, 0.38), (6.95, -3.6, 1.95), 20)]
cam = LP.camera(Vector(CAMS[0][1]), Vector(CAMS[0][2]), CAMS[0][3])
for f, c, l, lens in CAMS:
    LP.cam_key(cam, f, Vector(c), Vector(l), lens=lens)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)
K.falling_leaves('Drift', Vector((6.4, -6.2, 2.4)), (6, 4, 4.6), 12, FRAMES, avoid=[Vector(c) for _, c, _, _ in CAMS], avoid_r=1.0)

LP.finish()
if os.environ.get('DRY'): raise SystemExit(0)      # build + key only (debug probes)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
