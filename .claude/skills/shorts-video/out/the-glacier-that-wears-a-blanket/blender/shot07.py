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
K.ice_fins(CR, 'her_fin', 3.9, 8.6, side=1, n=12, tip_x=2.42)
bpy.context.view_layer.update()

o = W.owner(); T.neck_rig(o)
lan = K.lantern('lantern'); lan.parent = o.limb['handL']; lan.location = (0, 0, -0.02)
fing = K.finger(o, 'R')

XA, XB = 0.55, 1.78                                          # she walks up the planks and steps over to the ridged wall (cave +x)
Y0, Y1 = 3.2, 5.55
def her_x(f): u = min(1.0, (f - 1) / 13.0); return XA + (XB - XA) * T.ease(u)
def her_y(f):
    u = min(1.0, (f - 1) / 13.0); return Y0 + (Y1 - Y0) * (0.25 * u + 0.75 * T.ease(u))
def her_rot(f):
    # pi = facing up the tunnel (+Y); the camera walks on her -x side, so she turns a little past pi to keep her face to it
    pts = [(1, math.pi + 0.05), (13, math.pi + 0.12), (17, math.pi + 0.26), (34, math.pi + 0.3), (39, math.pi + 0.3), (55, math.pi + 0.36)]
    for (fa, ra), (fb, rb) in zip(pts[:-1], pts[1:]):
        if fa <= f <= fb: return ra + (rb - ra) * T.ease((f - fa) / (fb - fa))
    return pts[-1][1]

TIP = 2.44                                                    # crest x of the ridges at hand height
for f in range(1, FRAMES + 1):
    y = her_y(f); rz = her_rot(f)
    P = floor(her_x(f), y); o.place(P, rot_z=rz); bpy.context.view_layer.update()
    sh = T.shoulders(o); h = o.h
    dist = y - Y0; PH = dist / 1.1
    walking = f <= 14
    if walking:
        legL, legR = T.walk_legs_stride(o, PH % 1.0, 0.1 * h)
        aL, aR = T.walk_arms(o, PH % 1.0)
    else:
        legL, legR = T.stand_legs_spread(o, 0.025)
        aR = None
    bob = 0.015 * math.sin(PH * math.tau * 2) if walking else 0.0
    # lantern hand: held out in front, a little to her left
    hL = Vector((0.2, -0.24, 0.84 + bob)); armL = T.arm_to(o, 'L', hL, bend=(1, 0.2, -1))
    # right hand: wall work
    if walking:
        armR = aR
        look = (0.0, 0.0); head = dict(back=-4 + 2 * math.sin(PH * math.tau))
        expr = 'neutral'
    elif f <= 26:                                            # run the finger along the ridge crests (walls)
        u = T.ease((f - 14) / 12.0)
        wp = LW(TIP - 0.01, 5.05 + 1.25 * u, ZF + 1.16 + 0.04 * math.sin(u * 9))
        hand = T.to_local(o, wp); armR = T.arm_to(o, 'R', hand, bend=(0, 0.3, -1))
        look = (-0.18, -0.04); head = dict(back=-6, turn=-20)
        expr = 'neutral'
    elif f <= 35:                                            # tap the sharp ridges: three taps
        tap = (f - 26) % 3; out = 0.0 if tap == 1 else (0.14 if tap == 0 else 0.08)
        wp = LW(TIP - 0.02 - out, 6.25, ZF + 1.3)
        hand = T.to_local(o, wp); armR = T.arm_to(o, 'R', hand, bend=(0, 0.3, -1))
        look = (-0.18, 0.0); head = dict(back=-3, turn=-20, side=-4)
        expr = 'proud'
    elif f <= 42:                                            # holds the finger up beside her face: bone dry
        u = T.ease((f - 35) / 4.0)
        up = Vector((-0.3, -0.26, 1.34)); hand = T.to_local(o, LW(TIP - 0.15, 6.2, ZF + 1.3)).lerp(up, u)
        armR = T.arm_to(o, 'R', hand, bend=(-1, 0.4, -1))
        look = (-0.18 + 0.0 * u, 0.06 * u); head = dict(back=2 * u, turn=-20 + 8 * u)
        expr = 'proud'
    else:                                                    # looks at the dry plank floor, then the secret smile
        u = T.ease((f - 42) / 3.0); v = T.ease((f - 49) / 3.0)
        up = Vector((-0.3, -0.26, 1.34)); down = Vector((-0.24, -0.12, 0.92))
        hand = up.lerp(down, u); armR = T.arm_to(o, 'R', hand, bend=(-1, 0.3, -1))
        look = (0.14 * u * (1 - v) + 0.03 * v, -0.2 * (1 - v) * u + 0.02 * v); head = dict(back=-16 * u * (1 - v) + 1 * v, turn=-12 + 24 * u * (1 - v) + 10 * v, side=7 * v)
        expr = 'smile' if f >= 49 else 'proud'
    T.pose_true(o, armL=armL, armR=armR, legL=legL, legR=legR)
    o.expr(expr); T.look(o, *look)
    o.key(f); T.key_head(o, f, **head)

# camera: walks backwards in front of her up the tunnel, then settles beside the ridges and eases in for the smile
cam, tgt, fo = T.cam_rig(LW(-0.3, 6.4, 0.45), LW(0.9, 3.2, 0.1), lens=24, fstop=2.8)
for f, cl, tl, lens in [(1, (0.0, Y0 + 3.3, 0.62), (0.6, Y0 - 0.6, 0.1), 24),
                        (14, (0.45, Y1 + 3.0, 0.6), (1.6, Y1 - 0.4, 0.12), 24),
                        (28, (0.55, Y1 + 2.6, 0.5), (1.95, Y1 + 0.3, 0.2), 26),
                        (42, (0.7, Y1 + 2.3, 0.45), (1.85, Y1 + 0.1, 0.3), 29),
                        (FRAMES, (0.85, Y1 + 2.0, 0.4), (1.8, Y1, 0.3), 32)]:
    T.cam_key_rig(cam, tgt, f, LW(*cl), LW(*tl), lens=lens, fo=fo, focus=floor(her_x(f), her_y(f)) + Vector((0, 0, 1.15)))

# a clean glint on the dry fingertip, and tiny ice glints where she taps
gl = K.sparkle('dry_glint', (0, 0, 0), cam, size=0.11); gl.parent = fing; gl.location = (0, 0, 0.07)
K.spark_key(gl, 1, 0.0); K.spark_key(gl, 37, 0.0); K.spark_key(gl, 39, 1.0); K.spark_key(gl, 41, 0.9); K.spark_key(gl, 43, 0.0)
tg = K.sparkle('tap_glint', LW(TIP - 0.03, 6.25, ZF + 1.33), cam, size=0.05)
K.spark_key(tg, 1, 0.0)
for fc in (27, 30, 33):
    K.spark_key(tg, fc - 1, 0.0); K.spark_key(tg, fc, 0.8); K.spark_key(tg, fc + 1, 0.0)

T.key_light(floor(XB, Y1) + Vector((0, 0, 1.1)), (-0.35, 1.0, 0.55), dist=3.2, size=1.6, energy=95)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '07'
if mode == 'probe':
    for f in (1, 14, 20, 30, 40, 52):
        s.frame_set(f); o_ = bpy.data.objects['owner']; e = bpy.data.objects['owner_eyeL']
        print('PROBE', f, tuple(round(v, 2) for v in o_.rotation_euler), tuple(round(v, 2) for v in e.matrix_world.translation), tuple(round(v,2) for v in o_.location), tuple(round(v,2) for v in cam.matrix_world.translation))
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
