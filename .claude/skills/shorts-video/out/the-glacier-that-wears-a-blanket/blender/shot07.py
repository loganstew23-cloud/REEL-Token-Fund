"""SHOT 7 (28.53-33.09 s, 55 frames): But each morning, her cave's walls are still blue, sharp and bone dry.
Inside her ice cave, early morning. The camera walks backwards in front of her up the tunnel. She walks in holding a lantern,
runs a gloved finger along the glowing blue wall ("walls are still blue"), taps the sharp ice ridges ("sharp"), holds the
finger up: perfectly dry (a clean glint), looks down at the dry plank floor and gives a small secret smile ("bone dry").
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q3 as K
import bpy
from mathutils import Vector
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 55; KEYF = dict(a=1, b=28, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(forest=False, far=False, near_trees=False)
T.anim_setup(FRAMES)
CR = H['her_cave']; bpy.context.view_layer.update()
ZF = -0.92                                                   # plank floor top in cave-local space
def LW(x, y, z): return K.L2W(CR, (x, y, z))
def floor(x, y): return LW(x, y, ZF if abs(x) < 1.32 else ZF - 0.03) + Vector((0, 0, 0.004))   # planks, or the ice bench beside them

# the sharp ridges on the tunnel's +x wall (screen left), where she touches
K.cave_trough(CR, "her_trough")
K.entrance_shell(CR, "her_entry")
K.ice_fins(CR, 'her_fin', 3.9, 8.6, side=1, n=12, tip_x=2.42)
bpy.context.view_layer.update()

o = W.owner(); T.neck_rig(o)
lan = K.lantern('lantern'); lan.parent = o.limb['handL']; lan.location = (0, 0, -0.02)
fing = K.finger(o, 'R')

XA, XB = 0.55, 1.95                                          # she walks up the planks and steps over to the ridged wall (cave +x)
Y0, Y1 = 3.2, 5.75
WALK = 12                                                    # walk keys 1..12 (per frame), then snappy beats with holds
def her_x(f): u = min(1.0, (f - 1) / (WALK - 1)); return XA + (XB - XA) * T.ease(u)
def her_y(f):
    u = min(1.0, (f - 1) / (WALK - 1)); return Y0 + (Y1 - Y0) * (0.55 * u + 0.45 * T.ease(u))   # brisk, eases only into the stop
TIP = 2.44                                                    # crest x of the ridges at hand height
PI = math.pi
UP = Vector((-0.3, -0.26, 1.34))                             # finger held up beside her face (root space)

def place(f, rz):
    P = floor(her_x(f), her_y(f)); o.place(P, rot_z=rz); bpy.context.view_layer.update()

def lantern_arm(bob=0.0):
    return T.arm_to(o, 'L', Vector((0.2, -0.24, 0.84 + bob)), bend=(1, 0.2, -1))

def wall(x, y, z):                                           # a world point on the ridges -> root-space hand
    return T.to_local(o, LW(x, y, ZF + z))

# 1) walk in with the lantern (planted feet, per-frame keys)
for f in range(1, WALK + 1):
    place(f, PI + 0.05 + 0.07 * (f - 1) / (WALK - 1)); h = o.h
    PH = (her_y(f) - Y0) / 1.1
    legL, legR = T.walk_legs_stride(o, PH % 1.0, 0.1 * h); aL, aR = T.walk_arms(o, PH % 1.0)
    T.pose_true(o, armL=lantern_arm(0.015 * math.sin(PH * math.tau * 2)), armR=aR, legL=legL, legR=legR)
    o.expr('neutral'); T.look(o, 0.0, 0.0); o.key(f); T.key_head(o, f, back=-4 + 2 * math.sin(PH * math.tau))

# 2..6) beats: (frame, rot, right hand (root space; callable after placing), look, head, expr, knee dip)
B = [
    (13, PI + 0.16, lambda: Vector((-0.2, -0.06, 0.62)), (0.0, 0.0), dict(back=-2), 'neutral', 0.03),          # stop, settle
    (14, PI + 0.22, lambda: Vector((-0.16, -0.16, 0.86)), (-0.12, 0.0), dict(back=-3, turn=-12), 'neutral', 0.0),  # anticipate: hand in
    (16, PI + 0.27, lambda: wall(TIP + 0.03, 6.08, 1.18), (-0.18, -0.04), dict(back=-6, turn=-22), 'neutral', 0.0),  # on the wall (overshoot)
    (17, PI + 0.27, lambda: wall(TIP - 0.005, 6.1, 1.17), (-0.18, -0.04), dict(back=-6, turn=-20), 'neutral', 0.0),
    (20, PI + 0.28, lambda: wall(TIP - 0.005, 6.32, 1.14), (-0.18, -0.05), dict(back=-6, turn=-20), 'neutral', 0.0),  # finger runs along the walls
    (23, PI + 0.28, lambda: wall(TIP - 0.005, 6.56, 1.2), (-0.18, -0.03), dict(back=-5, turn=-21), 'neutral', 0.0),
    (25, PI + 0.28, lambda: wall(TIP - 0.18, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20), 'proud', 0.0),     # pull back: anticipate taps
    (26, PI + 0.28, lambda: wall(TIP - 0.01, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20, side=-4), 'proud', 0.0),  # tap
    (27, PI + 0.28, lambda: wall(TIP - 0.12, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20, side=-4), 'proud', 0.0),
    (28, PI + 0.28, lambda: wall(TIP - 0.01, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20, side=-4), 'proud', 0.0),  # tap
    (29, PI + 0.28, lambda: wall(TIP - 0.12, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20, side=-4), 'proud', 0.0),
    (30, PI + 0.28, lambda: wall(TIP - 0.01, 6.4, 1.3), (-0.18, 0.0), dict(back=-3, turn=-20, side=-4), 'proud', 0.0),  # tap
    (32, PI + 0.28, lambda: wall(TIP - 0.15, 6.38, 1.28), (-0.18, 0.0), dict(back=-3, turn=-20), 'proud', 0.0),     # hold
    (33, PI + 0.29, lambda: wall(TIP - 0.2, 6.35, 1.12), (-0.16, -0.02), dict(back=-4, turn=-18), 'proud', 0.02),  # anticipate: dip
    (36, PI + 0.3, lambda: UP + Vector((0, 0, 0.06)), (-0.18, 0.08), dict(back=4, turn=-13), 'proud', 0.0),        # finger up (overshoot)
    (37, PI + 0.3, lambda: UP, (-0.18, 0.06), dict(back=2, turn=-12), 'proud', 0.0),
    (41, PI + 0.3, lambda: UP + Vector((0, 0, 0.01)), (-0.18, 0.06), dict(back=2, turn=-12), 'proud', 0.0),       # hold: bone dry
    (42, PI + 0.31, lambda: UP + Vector((0, 0, 0.03)), (-0.12, 0.08), dict(back=4, turn=-8), 'proud', 0.0),       # anticipate: head up
    (44, PI + 0.33, lambda: Vector((-0.24, -0.12, 0.92)), (0.15, -0.22), dict(back=-18, turn=13), 'proud', 0.02),  # looks at the dry floor (overshoot)
    (45, PI + 0.33, lambda: Vector((-0.24, -0.12, 0.92)), (0.14, -0.2), dict(back=-15, turn=12), 'proud', 0.0),
    (47, PI + 0.33, lambda: Vector((-0.24, -0.12, 0.92)), (0.14, -0.2), dict(back=-15, turn=12), 'proud', 0.0),   # hold
    (48, PI + 0.34, lambda: Vector((-0.24, -0.12, 0.9)), (0.1, -0.22), dict(back=-17, turn=10), 'proud', 0.02),    # anticipate
    (50, PI + 0.37, lambda: Vector((-0.24, -0.1, 0.93)), (0.04, 0.03), dict(back=2, turn=11, side=9), 'smile', 0.0),  # up to us: secret smile (overshoot)
    (51, PI + 0.36, lambda: Vector((-0.24, -0.1, 0.93)), (0.03, 0.02), dict(back=1, turn=9, side=7), 'smile', 0.0),
    (FRAMES, PI + 0.36, lambda: Vector((-0.24, -0.1, 0.93)), (0.03, 0.02), dict(back=1, turn=9, side=7), 'smile', 0.0),
]
for f, rz, hand_fn, look, head, expr, dip in B:
    place(f, rz); hand = hand_fn()
    bend = (0, 0.3, -1) if hand.x < -0.4 else (-1, 0.35, -1)
    legL, legR = T.stand_legs_spread(o, 0.025, knee_bend=dip)
    T.pose_true(o, armL=lantern_arm(), armR=T.arm_to(o, 'R', hand, bend=bend), legL=legL, legR=legR)
    o.expr(expr); T.look(o, *look); o.key(f); T.key_head(o, f, **head)

# camera: walks backwards in front of her up the tunnel, then settles beside the ridges and eases in for the smile
cam, tgt, fo = T.cam_rig(LW(-0.3, 6.4, 0.45), LW(0.9, 3.2, 0.1), lens=24, fstop=2.8)
for f, cl, tl, lens in [(1, (0.0, Y0 + 3.3, 0.62), (0.6, Y0 - 0.6, 0.1), 24),
                        (14, (0.45, Y1 + 3.0, 0.6), (1.6, Y1 - 0.4, 0.12), 24),
                        (28, (0.55, Y1 + 2.6, 0.5), (1.95, Y1 + 0.3, 0.2), 26),
                        (42, (0.7, Y1 + 2.4, 0.45), (2.0, Y1 + 0.1, 0.3), 28),
                        (FRAMES, (0.8, Y1 + 2.3, 0.4), (2.12, Y1, 0.28), 30)]:
    T.cam_key_rig(cam, tgt, f, LW(*cl), LW(*tl), lens=lens, fo=fo, focus=floor(her_x(f), her_y(f)) + Vector((0, 0, 1.15)))

# a clean glint on the dry fingertip, and tiny ice glints where she taps
gl = K.sparkle('dry_glint', (0, 0, 0), cam, size=0.11); gl.parent = fing; gl.location = (0, 0, 0.07)
K.spark_key(gl, 1, 0.0); K.spark_key(gl, 37, 0.0); K.spark_key(gl, 39, 1.0); K.spark_key(gl, 41, 0.9); K.spark_key(gl, 43, 0.0)
tg = K.sparkle('tap_glint', LW(TIP - 0.03, 6.4, ZF + 1.33), cam, size=0.05)
K.spark_key(tg, 1, 0.0)
for fc in (27, 30, 33):
    K.spark_key(tg, fc - 1, 0.0); K.spark_key(tg, fc, 0.8); K.spark_key(tg, fc + 1, 0.0)

T.key_light(floor(XB, Y1) + Vector((0, 0, 1.1)), (-0.35, 1.0, 0.55), dist=3.2, size=1.6, energy=95)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '07'
if mode == 'probe':
    for f in (16, 20, 28):
        s.frame_set(f); print('HAND', f, tuple(round(v,2) for v in o.limb['handR'].matrix_world.translation), tuple(round(v,2) for v in o.limb['handL'].matrix_world.translation), 'cam', tuple(round(v,2) for v in cam.matrix_world.translation))
    for f in (1, 14, 20, 30, 40, 52):
        s.frame_set(f); o_ = bpy.data.objects['owner']; e = bpy.data.objects['owner_eyeL']
        print('PROBE', f, tuple(round(v, 2) for v in o_.rotation_euler), tuple(round(v, 2) for v in e.matrix_world.translation), tuple(round(v,2) for v in o_.location), tuple(round(v,2) for v in cam.matrix_world.translation))
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
