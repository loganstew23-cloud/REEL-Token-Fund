"""SHOT 5 (19.16-23.72 s, 55 frames): Meanwhile, he waves tourists toward her hill: "Come see the world's biggest bed!"
On the gravel road between the hotels, the blanketed glacier behind. The rival sweeps his arm towards her white hill like a
showman, beckons the tourists that way, then throws both arms wide ("biggest bed!") while he talks. The tourists turn to look,
point at the white blankets, then double over laughing; one slaps his knee. Camera behind the tourists' shoulders, drifting sideways.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q2 as K
import bpy
from mathutils import Vector, Matrix
T = W.T
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 55; KEYF = dict(a=1, b=28, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build()
T.anim_setup(FRAMES)

_c = {}
def gz(x, y):
    k = (round(x, 2), round(y, 2))
    if k not in _c: _c[k] = W.surf_z(x, y, names=('soapbox', 'road', 'Terrain'))
    return _c[k]

HILL = Vector((-30.0, 40.0, 26.0))       # her blanketed hill, up-left behind him
RV = Vector((0.3, -28.0, 0))
rv = W.rival(); T.neck_rig(rv)
# a showman's soapbox: a wooden crate on the road, so he presents over the tourists' heads
_bz = W.surf_z(RV.x, RV.y, names=('road',))
crate = T.box('soapbox', (1.0, 0.75, 0.46), (RV.x, RV.y, _bz + 0.23), T.pbr('crate_wood', 'wood_planks_grey', scale=0.8, rough=0.8, tint=(0.82, 0.6, 0.38)), bevel=0.02)
for k, zz in enumerate((0.08, 0.38)):
    T.box(f'crate_slat{k}', (1.02, 0.77, 0.06), (RV.x, RV.y, _bz + zz), T.pbr('crate_slat', 'wood_planks_grey', scale=0.8, rough=0.8, tint=(0.6, 0.42, 0.26)))
TP = [(-0.3, -31.8), (1.35, -32.05), (-0.8, -29.05), (1.5, -29.25), (2.05, -32.95)]
LAUGH_DIR = [(0.6, -0.8), (-0.55, -0.85), (0.35, -0.94), (-0.4, -0.92), (-0.85, -0.55)]
tour = [W.tourist(i) for i in range(len(TP))]
for t in tour: T.neck_rig(t)

def lerp_ang(a, b, w):
    d = (b - a + math.pi) % math.tau - math.pi; return a + d * w

def seg(f, f0, f1): return T.ease((f - f0) / float(f1 - f0))

def feet_world(t, p, rz, half=0.11):
    R = Matrix.Rotation(rz, 3, 'Z'); out = []
    for sx in (1, -1):
        q = Vector(p) + R @ Vector((sx * half * t.h / 1.7, 0, 0)); out.append(Vector((q.x, q.y, gz(q.x, q.y) + 0.012 * t.h)))
    return out

# ---------------------------------------------------------------- the rival: showman sweep, beckon, arms wide, talking
def rival_frame(f):
    t = rv; tt = t.torso_top
    rz0, rz_hill = 0.12, -0.42
    if f < 8: rz = rz0
    elif f < 22: rz = lerp_ang(rz0, rz_hill, seg(f, 8, 16))
    elif f < 32: rz = lerp_ang(rz_hill, 0.05, seg(f, 22, 30))
    elif f < 49: rz = 0.05
    else: rz = lerp_ang(0.05, rz_hill * 0.7, seg(f, 49, 54))
    p = Vector((RV.x, RV.y, gz(RV.x, RV.y)))
    t.place(p, rz); t.root.rotation_euler = (rad(-3 if 30 <= f < 50 else 0), 0, rz)
    bpy.context.view_layer.update()
    hill_l = K.to_loc(t, HILL) - T.shoulders(t)['R']; hill_l = Vector((-0.9, 0.12, 0.42)).normalized()
    chest = (T.shoulders(t)['R'] + Vector((0.12, -0.1, -0.12)), Vector((0.12, -0.28, tt - 0.12)))
    wind = (T.shoulders(t)['R'] + Vector((0.08, -0.2, 0.02)), Vector((0.22, -0.3, tt + 0.1)))
    point = T.point_arm(t, 'R', hill_l, 1.0)
    wideR = T.point_arm(t, 'R', (-0.85, -0.3, 0.45), 1.0); wideL = T.point_arm(t, 'L', (0.85, -0.3, 0.45), 1.0)
    hugeR = T.point_arm(t, 'R', (-0.75, -0.2, 0.68), 1.05); hugeL = T.point_arm(t, 'L', (0.75, -0.2, 0.68), 1.05)
    hip = T.hand_on_hip(t, 'L')
    def mix(a, b, w): return (Vector(a[0]).lerp(Vector(b[0]), w), Vector(a[1]).lerp(Vector(b[1]), w))
    # right arm
    if f < 4: aR = chest
    elif f < 8: aR = mix(chest, wind, seg(f, 4, 8))
    elif f < 14: aR = mix(wind, point, seg(f, 8, 14))
    elif f < 26:
        w = math.sin((f - 14) / 12 * math.tau) * 0.06; aR = (point[0], point[1] + Vector((0, 0, w)))   # flourish
    elif f < 32: aR = mix(point, wideR, seg(f, 26, 32))
    elif f < 40: aR = wideR
    elif f < 44: aR = mix(wideR, hugeR, seg(f, 40, 44))
    elif f < 50: aR = hugeR
    else: aR = mix(hugeR, point, seg(f, 50, 54))
    # left arm: hand on hip, then beckons the tourists towards the hill (two arcs), then wide
    bk_lo = (T.shoulders(t)['L'] + Vector((0.2, -0.2, -0.08)), T.shoulders(t)['L'] + Vector((0.34, -0.44, -0.02)))
    bk_hi = (T.shoulders(t)['L'] + Vector((0.24, -0.04, 0.12)), T.shoulders(t)['L'] + Vector((0.42, 0.08, 0.38)))
    if f < 14: aL = hip
    elif f < 17: aL = mix(hip, bk_lo, seg(f, 14, 17))
    elif f < 29:
        w = 0.5 - 0.5 * math.cos((f - 17) / 6 * math.tau); aL = mix(bk_lo, bk_hi, w)
    elif f < 32: aL = mix(bk_lo, wideL, seg(f, 29, 32))
    elif f < 40: aL = wideL
    elif f < 44: aL = mix(wideL, hugeL, seg(f, 40, 44))
    elif f < 50: aL = hugeL
    else: aL = mix(hugeL, hip, seg(f, 50, 54))
    legL, legR = K.planted_legs(t, feet_world(t, p, 0.0, 0.16), bend=0.01)
    T.pose_true(t, armL=aL, armR=aR, legL=legL, legR=legR)
    if 30 <= f <= 51: K.talk(t, f, 'laugh', 'grin')
    elif 8 <= f < 30: t.expr('proud')
    else: t.expr('grin')
    T.look(t, -0.08 if 10 <= f < 26 else 0.0, 0.06 if 10 <= f < 26 else 0.0)
    t.key(f)
    turn = -22 * seg(f, 9, 15) * (1 - seg(f, 24, 30)) if f < 32 else (-14 * seg(f, 50, 54))
    T.key_head(t, f, back=(5 if 40 <= f < 50 else 0) + (2 * math.sin(f * 1.6) if 30 <= f <= 51 else 0), turn=turn)

# ---------------------------------------------------------------- tourists: watch, turn, point, double over laughing
def tourist_frame(i, t, f):
    p0 = Vector((TP[i][0], TP[i][1], 0)); p = Vector((p0.x, p0.y, gz(p0.x, p0.y)))
    to_rv = T.rot_to((RV - p0).xy); to_hill = T.rot_to((HILL - p0).xy); to_laugh = T.rot_to(LAUGH_DIR[i])
    d = i % 3                                   # small stagger so they are not in lockstep
    if f < 14 + d: rz = to_rv
    elif f < 32 + d: rz = lerp_ang(to_rv, to_hill, seg(f, 14 + d, 21 + d))
    else: rz = lerp_ang(to_hill, to_laugh, seg(f, 32 + d, 37 + d))
    laugh = seg(f, 31 + d, 36 + d)
    bounce = math.sin((f + i) * math.pi / 2) if laugh > 0 else 0.0
    lean = laugh * (24 + (8 if i == 4 else 0) + 4 * bounce)
    t.place(p + Vector((0, 0, 0.02 * abs(bounce) * laugh)), rz); t.root.rotation_euler = (rad(lean), 0, rz)
    bpy.context.view_layer.update()
    legL, legR = K.planted_legs(t, feet_world(t, p, rz), bend=0.02 + 0.07 * laugh)
    hill_l = (K.to_loc(t, HILL) - T.shoulders(t)['R']).normalized()
    hang = (None, None)
    pt = seg(f, 21 + d, 25 + d) * (1 - seg(f, 30 + d, 33 + d))
    side = 'R' if i in (0, 2, 4) else 'L'
    pa = T.point_arm(t, side, K.to_local_dir(t, (-0.62, 0.45, 0.65)), 1.1)
    rest = {s_: (T.shoulders(t)[s_] + Vector((sx * 0.07 * t.h, 0, -0.14 * t.h)), T.shoulders(t)[s_] + Vector((sx * 0.1 * t.h, -0.02, -0.29 * t.h))) for s_, sx in (('L', 1), ('R', -1))}
    belly = {s_: (T.shoulders(t)[s_] + Vector((sx * 0.1 * t.h, -0.06, -0.12 * t.h)), Vector((sx * t.tw * 0.25, -t.td * 0.75, t.hip_z + 0.1 * t.h))) for s_, sx in (('L', 1), ('R', -1))}
    arms = {}
    for s_ in 'LR':
        a = rest[s_]
        if s_ == side and pt > 0: a = (a[0].lerp(pa[0], pt), a[1].lerp(pa[1], pt))
        if laugh > 0: a = (a[0].lerp(belly[s_][0], laugh), a[1].lerp(belly[s_][1], laugh))
        arms[s_] = a
    if i == 4 and laugh > 0:                    # knee slapper: right hand up, then smack on the knee, every 6 frames
        knee = Vector(legR[0]); up = T.shoulders(t)['R'] + Vector((-0.12 * t.h, -0.14 * t.h, 0.02 * t.h))
        w = 0.5 + 0.5 * math.cos((f - 34) / 6 * math.tau)
        hnd = (knee + Vector((-0.02, -0.06, 0.04))).lerp(up, w * laugh)
        arms['R'] = ((T.shoulders(t)['R'] + hnd) / 2 + Vector((-0.08 * t.h, -0.04, 0)), hnd)
    T.pose_true(t, armL=arms['L'], armR=arms['R'], legL=legL, legR=legR)
    if laugh > 0.3: K.laugh_face(t)
    elif f >= 15 + d: t.expr('smile')
    else: t.expr('neutral')
    T.look(t, 0.0, 0.12 * (1 - laugh) if f >= 15 + d else 0.0)
    t.key(f)
    T.key_head(t, f, back=(14 * seg(f, 15 + d, 20 + d)) * (1 - laugh) + laugh * (8 + 10 * bounce), turn=0, side=laugh * 6 * bounce)

for f in range(1, FRAMES + 1):
    rival_frame(f)
    for i, t in enumerate(tour): tourist_frame(i, t, f)

# camera: behind the tourists' shoulders, drifting sideways (right to left), the white hill rising behind him
G = Vector((1.0, -29.5, gz(1.0, -29.5)))
T.key_light(G + Vector((0, 0, 1.3)), (-0.35, -1.0, 0.65), dist=16, size=10, energy=1700)
cam, tgt, fo = T.cam_rig(Vector((3.6, -36.0, 1.8)), Vector((0.0, -26.0, 2.8)), lens=30, fstop=5.0)
for f, cx, cz, lx, lz, lens in [(1, 1.5, 1.95, 0.45, 2.05, 34), (28, 0.6, 2.0, 0.25, 2.15, 34), (FRAMES, -0.5, 2.1, 0.05, 2.3, 33)]:
    loc = Vector((cx, -34.5, gz(cx, -34.5) + cz))
    T.cam_key_rig(cam, tgt, f, loc, Vector((lx, RV.y, _bz + lz)), lens=lens, fo=fo, focus=Vector((RV.x, RV.y + 0.5, gz(RV.x, RV.y) + 1.6)))
T.smooth_keys()

D = os.path.dirname(HERE); NN = '05'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
