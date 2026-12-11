"""SHOT 9 (31.85-36.42 s, 55 frames @ 12 fps): Then the darkest day arrives, and the rival brings a crowd to watch the mirror fail.
The village square on the darkest day of winter, light snow falling, deep blue shadow. Wide high-angle camera slowly descending.
The rival marches a column of townspeople (sunglasses pushed up on their heads) over the little stone footbridge and into the
frozen square from the right, grinning and pointing up at the mountain; they stop, turn to the mountain, fold their arms and
smirk in a line. The mayor stands alone by the stone fountain, calmly looking up at the mountain.
usage: /opt/bpy/bin/python shot09.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q1 as Q1, kit_q2 as Q2, kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 55; KEYF = dict(a=4, b=26, c=50)
rad = math.radians

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; K.threads1(s)
W = K.world()

# ---- frozen brook along the east edge of the square, a humped stone footbridge where the townspeople come in
BROOK = [(28.0, -46.0), (27.2, -36.0), (26.6, -26.0), (26.2, -16.0), (25.5, -8.0), (24.0, -1.0)]
K.brook(BROOK)
BX, BY = 26.6, -24.5
bridge, deck_z = K.footbridge((BX, BY, K.ground(BX, BY, top=3.0)), rot=0.0, span=6.0, width=2.2, rise=0.6)
snowm = L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
for k, (x, y) in enumerate([BROOK[0], BROOK[-1]]):        # the brook runs out under snowdrifts at both ends
    L.sphere(f'brook_end{k}', 2.4, (x, y, K.ground(x, y, top=3.0) - 1.0), snowm, scale=(1.4, 1.2, 0.5))

# ---- cast
M = L.mayor(); Q2.neck_rig(M)
hat = Q2.hat('mayor_hat', size=M.r / 0.26); Q2.parent_keep(hat, M.neck_off, Q2.hat_on_head(M))   # same hat as shots 5-6 and 11-12
R = L.rival(); Q2.neck_rig(R)
crowd = [Q2.townsperson(k) for k in range(5)]
for t in crowd + [R]:
    Q2.neck_rig(t); K.shades_on(K.shades(t.name + '_shades', t), t, 'head')

# column path: off the bridge (north end) and diagonally into the square; everyone walks the same distance, then turns
PATH = [(38.0, -25.2), (30.0, -24.6), (BX, BY), (23.0, -24.0), (16.0, -21.0), (6.0, -17.5)]
PL = K.path_len(PATH)
GAP = 2.15; WALK = 9.0; F_STOP = 36
order = [R] + crowd                                       # the rival leads
s_end = {t.name: PL - 1.5 - k * GAP for k, t in enumerate(order)}
SOUTH = K.rot_to((0.0, -1.0))
UPSOUTH = Vector((0.0, -0.55, 0.83))                     # up at the mountain (it rises south, behind the camera)

def smirk(t):
    t.expr('grin'); r = t.r
    L.set_tube(t.face['mouth'], [t.surf(-0.2, -0.32, 0.004), t.surf(0.04, -0.4, 0.004), t.surf(0.3, -0.18, 0.004)])
    for side, u in (('L', 0.3), ('R', -0.3)):
        sx = 1 if side == 'L' else -1; inner, outer = u - sx * 0.12, u + sx * 0.12
        L.set_tube(t.face['brow' + side], [t.surf(inner, 0.3, 0.004), t.surf(outer, 0.36 + (0.06 if side == 'L' else 0.0), 0.004)])
    for side in 'LR': t.face['eye' + side].scale = (1.15, 0.45, 0.7)     # half-lidded, smug

for k, t in enumerate(order):
    lead = t is R; Lh = 0.2 * t.h; ph0 = 0.37 * k
    s1 = s_end[t.name]; s0 = s1 - WALK
    for f in range(1, F_STOP + 1):
        u = (f - 1) / (F_STOP - 1); e = u if u < 0.85 else 0.85 + (u - 0.85) * (1 - (u - 0.85) / 0.3)   # slows into the stop
        sd = s0 + WALK * min(e / 0.925, 1.0)
        p, d = K.path_at(PATH, sd / PL)
        rot = K.rot_to(d.xy)
        if f > F_STOP - 4:                                # turn to face the mountain on the last steps
            w = Q2.ease((f - (F_STOP - 4)) / 4); rot = rot + ((SOUTH - rot + math.pi) % math.tau - math.pi) * w
        t.place((p.x, p.y, K.ground(p.x, p.y, top=3.0)), rot); t.root.rotation_euler.x = rad(-4 if lead else -2)
        ph = ph0 + (sd - s0) / (4 * Lh)
        legs = Q1.walk_legs(t, ph, Lh * (1 - 0.7 * max(0, u - 0.88) / 0.12), lift=0.07 * t.h)
        aL, aR = K.walk_arms(t, ph, 0.1)
        point = (lead and 4 <= f <= 30) or (k == 2 and 10 <= f <= 24) or (k == 4 and 16 <= f <= 28)
        if point:   # stab a finger up at the mountain, bobbing with the stride
            ld = K.to_local_dir(t, rot, UPSOUTH + Vector((0.0, 0.0, 0.08 * math.sin(ph * math.tau))))
            aR = K.point_arm(t, 'R', ld)
            if lead: aL = K.hand_on_hip(t, 'L')
        t.pose(armL=aL, armR=aR, legL=legs[0], legR=legs[1])
        t.expr('laugh' if (point and f % 6 < 3) else 'grin')
        Q1.look(t, 0.0, 0.12 if point else 0.0)
        t.key(f)
        Q2.key_head(t, f, back=14 if point else 4, turn=6 * math.sin(ph * math.tau * 0.5), side=3 * math.sin(ph * math.tau))
    # standing in the line: arms fold, smug smirks, a little settle
    p = t.root.location.copy()
    for f, fold, sm in ((F_STOP + 3 + k % 2, 0.6, False), (F_STOP + 7 + k % 2, 1.0, True), (FRAMES - 4 + k % 3, 1.0, True), (FRAMES, 1.0, True)):
        f = min(f, FRAMES)
        t.place(p, SOUTH + rad((-1) ** k * 6)); t.root.rotation_euler.x = rad(-3)
        aL, aR = K.folded_arms(t)
        if fold < 1.0:
            rL = (Q1.shoulders(t)['L'] + Vector((0.06 * t.h, -0.05, -0.12 * t.h)), Q1.shoulders(t)['L'] + Vector((0.02 * t.h, -0.14, -0.2 * t.h)))
            rR = (Q1.shoulders(t)['R'] + Vector((-0.06 * t.h, -0.05, -0.12 * t.h)), Q1.shoulders(t)['R'] + Vector((-0.02 * t.h, -0.14, -0.2 * t.h)))
            aL = tuple(Vector(a).lerp(Vector(b), fold) for a, b in zip(rL, aL)); aR = tuple(Vector(a).lerp(Vector(b), fold) for a, b in zip(rR, aR))
        lg = Q1.stand_legs(t, 0.045)
        t.pose(armL=aL, armR=aR, legL=lg[0], legR=lg[1])
        if sm: smirk(t)
        else: t.expr('grin')
        Q1.look(t, 0.0, 0.08)
        t.key(f); Q2.key_head(t, f, back=10 if sm else 6, side=(-1) ** k * (5 if sm else 2))

# the mayor alone by the fountain: hands behind his back, calmly looking up at the mountain, a slow breath
FC = Vector((0.0, -30.0, 0.0)); MP = FC + Vector((1.2, -2.95, 0)); MP.z = K.ground(MP.x, MP.y, top=2.0)
BEHIND = (((0.22, 0.12, 0.66), (0.06, 0.2, 0.56)), ((-0.22, 0.12, 0.66), (-0.06, 0.2, 0.56)))
for f, br, back in ((1, 0.0, 22), (14, 0.012, 24), (28, 0.0, 22), (42, 0.012, 25), (FRAMES, 0.0, 24)):
    M.place(MP + Vector((0, 0, br)), SOUTH + rad(-12)); M.root.rotation_euler.x = rad(-3)
    lg = Q1.stand_legs(M, 0.04)
    M.pose(armL=BEHIND[0], armR=BEHIND[1], legL=lg[0], legR=lg[1]); M.expr('neutral'); Q1.look(M, 0.0, 0.2)
    M.key(f); Q2.key_head(M, f, back=back, turn=-4)

# ---- snow falling over the square
snow = K.snowfall(Vector((2.0, -32.0, -2.0)), size=(64, 56, 30), n=6000, fall=7.0, r=(0.02, 0.045))
K.key_snow(snow, 1, FRAMES, fall=7.0, drift=(1.2, 0.4))

# a dim cold fill on the square (the darkest day: no warm key light)
L.key_light(Vector((6.0, -18.0, 1.0)), (0.0, -0.6, 0.8), dist=30, size=24, energy=5000, color=(0.72, 0.82, 1.0))

# ---- camera: wide and high over the square, slowly descending and easing in
cam = L.camera((0, 0, 0), (0, 1, 0), lens=50)
for f in range(1, FRAMES + 1):
    u = Q2.ease((f - 1) / (FRAMES - 1)) * 0.8 + 0.2 * (f - 1) / (FRAMES - 1)
    loc = Vector((-24.0, -50.0, 18.0)).lerp(Vector((-11.5, -40.5, 4.4)), u)
    look = Vector((12.0, -20.0, 0.0)).lerp(Vector((10.0, -20.0, 3.0)), u)
    Q2.cam_key(cam, f, loc, look, lens=40, focus=Vector((5.0, -24.0, 1.0)), fstop=9.0)
L.smooth_keys()
L.anim_setup(FRAMES)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if mode == 'anim':
    L.render_anim(os.path.join(D, 'renders', 'tmp', 'shot09'), 'f')
else:
    f = KEYF[mode] if mode in KEYF else int(mode)
    s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot09-{mode}.jpg') if mode in KEYF else os.path.join(D, 'renders', 'tmp', f'shot09-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
