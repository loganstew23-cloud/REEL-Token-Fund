"""SHOT 6 (23.72-28.53 s, 58 frames): All summer his bare cave stays packed, while hers hides under lumpy white sheets.
The ice front with both cave mouths, afternoon. A queue of tourists files along his boardwalk into his bare-ice cave (already
crowded inside) while the rival counts them in with a big grin, pointing at each one and nodding. The camera glides left to her
cave under lumpy, slightly grubby white blankets: no queue; the owner sits alone on a bench at the entrance, swinging her feet.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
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
FRAMES = 58; KEYF = dict(a=1, b=29, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(fleece_on=False)
fl = W.fleece(name='Fleece', grime=0.25, lump=0.7, lift=0.85)            # lumpy, a little grubby, still white (CONTRACT shot 6)
sb = W.sandbags([(W.SEAM_X - 0.5, y) for y in (2, 9, 16, 24, 33, 44, 56, 70, 86)] + [(x, W.SNOUT_Y - 3.1) for x in (-45, -38, -31, -11, -5)], 'sb')
bpy.context.view_layer.update()
for o in sb:                                                    # sit the bags ON the lumpy fleece (analytic height buries them)
    o.location.z = W.surf_z(o.location.x, o.location.y, names=('Fleece', 'Terrain')) + 0.1
K.walk_end_posts('her_walk'); K.walk_end_posts('his_walk')
import kit_q3 as K3                                             # q3's cave workarounds (world.py: grass at the tunnel bottom,
for _n in ('her', 'his'):                                       # grey first 2.5 m of the bored hole) -- both mouths are in view
    K3.cave_trough(H[_n + '_cave'], _n + '_trough')
    K3.entrance_shell(H[_n + '_cave'], _n + '_entry', y0=(-1.5 if _n == 'her' else -2.6))   # hers starts behind the lifted fleece: no blue hood over the sheets
T.anim_setup(FRAMES)

_c = {}
def gz(x, y, names=('his_walk', 'his_cave_floor', 'her_cave_floor', 'Terrain')):
    k = (round(x, 2), round(y, 2), names)
    if k not in _c: _c[k] = W.surf_z(x, y, names=names)
    return _c[k]

def lerp_ang(a, b, w):
    d = (b - a + math.pi) % math.tau - math.pi; return a + d * w

# ---------------------------------------------------------------- his queue + packed cave
HX = W.HIS_CAVE_X
PATH = [(33.5, -24.6), (HX, -4.6), (HX, -1.2), (HX + 0.2, 13.0)]
L_ALL = T.path_len([(p[0], p[1], 0) for p in PATH])
S_MOUTH = T.path_len([(p[0], p[1], 0) for p in PATH[:3]])
S_COUNT = T.path_len([(p[0], p[1], 0) for p in PATH[:2]]) - 0.4           # where he counts each one in
V = 1.25 / 12.0; GAP = 1.2; NQ = 9
S_STOP = S_MOUTH + 7.5
queue = [W.tourist(i) for i in range(NQ)]
inside_spots = [(HX - 0.7, 4.0, 0.3), (HX + 0.75, 5.2, -0.4), (HX - 0.95, 7.0, 2.6), (HX + 0.55, 8.8, 3.0), (HX - 0.6, 10.4, 0.2), (HX + 0.95, 2.4, 2.9)]
crowd = [W.tourist(NQ + k) for k in range(len(inside_spots))]
for t in queue + crowd: T.neck_rig(t)

def walker_frame(i, t, f):
    s_raw = S_MOUTH - 0.4 - i * GAP + V * (f - 1) + 0.2 * (i % 2)
    s_ = min(s_raw, S_STOP - 0.9 * i)
    pt, hd = T.path_at(PATH, s_ / L_ALL)
    side = 0.25 * math.sin(i * 1.7)
    nrm = Vector((-hd.y, hd.x, 0)); p = pt + nrm * side
    z = gz(p.x, p.y); rz = T.rot_to(hd.xy)
    moving = s_raw < S_STOP - 0.9 * i
    t.place((p.x, p.y, z), rz)
    if moving:
        ph = (s_ / 1.05 + i * 0.37) % 1.0
        legL, legR = T.walk_legs_stride(t, ph, 0.12 * t.h); armL, armR = T.walk_arms(t, ph)
        T.pose_true(t, armL=armL, armR=armR, legL=legL, legR=legR)
        t.root.location.z += 0.012 * t.h * abs(math.sin(ph * math.tau))
    else:
        T.pose_true(t, legL=T.stand_legs_spread(t)[0], legR=T.stand_legs_spread(t)[1])
    t.expr('smile' if i % 3 else 'grin'); T.look(t, 0.0, 0.05)
    t.key(f); T.key_head(t, f, turn=8 * math.sin((f + 5 * i) / 9.0), back=4)

def crowd_frame(k, t, f):
    """Packed inside: quick 'wow' beats (snap to a new pointing direction / arm pose every 8-10 key frames, then hold)."""
    x, y, rz = inside_spots[k]; z = gz(x, y)
    beats = [(3 + 3 * k + 9 * n, 4) for n in range(6)]
    turn = K.chain(f, 0.0, [(b0, d_, (14.0 if n % 2 == 0 else -10.0)) for n, (b0, d_) in enumerate(beats)])
    t.place((x, y, z), rz + rad(turn) * 0.4)
    legL, legR = T.stand_legs_spread(t)
    if k % 2 == 0:                                              # pointing up at the glowing walls, snapping to a new spot
        dirs = [Vector((0.5, -0.2, 0.85)), Vector((-0.45, -0.25, 0.85))]
        armL = K.chain(f, T.point_arm(t, 'L', dirs[1], 1.0), [(b0, d_, T.point_arm(t, 'L', dirs[n % 2], 1.0)) for n, (b0, d_) in enumerate(beats)])
        armR = None
    else:                                                       # hands up in delight, then down, on the beats
        up_, dn_ = T.arm_up(t, 1, 0.8), T.arm_up(t, 1, 0.25)
        armL = K.chain(f, dn_, [(b0, d_, up_ if n % 2 == 0 else dn_) for n, (b0, d_) in enumerate(beats)]); armR = T.arm_up(t, -1, 0.2)
    T.pose_true(t, armL=armL, armR=armR, legL=legL, legR=legR)
    if k % 3 == 0: T.happy_laugh(t, 'laugh')
    else: t.expr('smile')
    T.look(t, 0.0, 0.18)
    t.key(f); T.key_head(t, f, back=16, turn=turn)

# ---------------------------------------------------------------- the rival counts them in
rv = W.rival(); T.neck_rig(rv)
RVP = Vector((HX - 2.25, -5.3, 0))
count_frames = []
for i in range(NQ):
    f_ = 1 + (S_COUNT - (S_MOUTH - 0.4 - i * GAP + 0.2 * (i % 2))) / V
    if 1 <= f_ <= FRAMES: count_frames.append((f_, i))

def rival_frame(f):
    t = rv; p = Vector((RVP.x, RVP.y, gz(RVP.x, RVP.y)))
    # next one to count: face/point at the tourist nearest the count spot
    nxt = min(range(NQ), key=lambda i: abs((S_MOUTH - 0.4 - i * GAP + V * (f - 1) + 0.2 * (i % 2)) - S_COUNT))
    tp = queue[nxt].root.location
    rz = T.rot_to((Vector((25.0, -18.0, 0)) - p).xy) * 0.6 + T.rot_to((tp - p).xy) * 0.4
    t.place(p, rz); bpy.context.view_layer.update()
    # tap: every count the pointing hand jabs down and the head nods
    tap = 0.0
    for fc, _ in count_frames:
        dt = f - fc
        prof = {-1: -0.45, 0: 1.15, 1: 1.0, 2: 0.9, 3: 0.35}          # lift (anticipation), jab with overshoot, hold, release
        r_ = int(round(dt))
        if r_ in prof and abs(prof[r_]) > abs(tap): tap = prof[r_]
    aim = (Vector((tp.x, tp.y, tp.z + 1.3)) - (p + Vector((0, 0, t.torso_top)))).normalized()
    ad = K.to_local_dir(t, aim + Vector((0, 0, 0.35 - 0.55 * tap)))
    armL = T.point_arm(t, 'L', ad, 1.0)
    armR = T.hand_on_hip(t, 'R')
    legL, legR = T.stand_legs_spread(t, 0.05)
    T.pose_true(t, armL=armL, armR=armR, legL=legL, legR=legR)
    if tap > 0.5: T.happy_laugh(t, 'laugh')   # 'and one more!'
    else: t.expr('grin')
    T.look(t, 0.12, -0.02)
    t.key(f); T.key_head(t, f, back=-10 * tap + 3, turn=10)

# ---------------------------------------------------------------- her cave: alone on a bench, swinging her feet
SX = W.HER_CAVE_X + 3.1; SY = -5.4
bz = gz(SX, SY, names=('Terrain',))
bench = K.bench('bench', (SX, SY, bz), rot_z=0.0, seat_h=0.62)
ow = W.owner(); T.neck_rig(ow)
def owner_frame(f):
    t = ow; seat = bz + 0.62
    t.place((SX + 0.1, SY - 0.02, seat - (t.hip_z + 0.03) + 0.005), 0.0)
    legL, legR = K.swing_legs(t, t.hip_z + 0.03, f / 8.0, amp=0.9)
    hL = (Vector((t.tw * 0.62, -0.02, t.hip_z + 0.16)), Vector((t.tw * 0.95, -0.08, t.hip_z + 0.03)))
    hR = (Vector((-t.tw * 0.62, -0.02, t.hip_z + 0.16)), Vector((-t.tw * 0.95, -0.08, t.hip_z + 0.03)))
    T.pose_true(t, armL=hL, armR=hR, legL=legL, legR=legR)
    # beats: swinging her feet -> glances over at his crowded cave (f30) -> back, a small content smile (f44)
    w = K.chain(f, 0.0, [(30, 4, 1.0), (44, 4, 0.0)])
    t.expr('smile' if f >= 45 else 'neutral')
    T.look(t, 0.14 * w, 0.0)
    t.key(f); T.key_head(t, f, turn=28 * w, side=4 * K.chain(f, 0.0, [(45, 4, 1.0)]) + 2 * math.sin(f / 4.0), back=0)

for f in range(1, FRAMES + 1):
    for i, t in enumerate(queue): walker_frame(i, t, f)
    bpy.context.view_layer.update()
    rival_frame(f)
    for k, t in enumerate(crowd): crowd_frame(k, t, f)
    owner_frame(f)

# ---------------------------------------------------------------- camera: on his crowded cave, then a smooth glide left to hers
HC = Vector((HX, -3.5, gz(HX, -3.5))); MC = Vector((SX - 1.2, SY, bz))
T.key_light(HC + Vector((0, 0, 1.4)), (0.45, -1.0, 0.6), dist=18, size=10, energy=2200)
T.key_light(MC + Vector((0, 0, 1.0)), (-0.2, -1.0, 0.55), dist=14, size=8, energy=1300)
cam, tgt, fo = T.cam_rig(HC + Vector((6.5, -13.5, 2.0)), HC + Vector((-1.0, 1.0, 1.4)), lens=30, fstop=4.0)
# slow drone glide: hold on his cave (f1-8), drift up and left over the whole ice front (f27), settle on her bench (f46-58)
for f, loc, look, lens, foc in [
        (1, HC + Vector((5.2, -10.8, 1.5)), HC + Vector((-0.9, 0.2, 1.5)), 31, HC + Vector((-0.6, -1.6, 1.2))),
        (8, HC + Vector((4.4, -11.2, 1.6)), HC + Vector((-1.3, 0.2, 1.55)), 31, HC + Vector((-1.0, -1.6, 1.2))),
        (27, Vector((2.0, -19.5, 2.8)), Vector((-1.0, 0.0, 8.0)), 22, Vector((0.0, -3.0, 3.0))),   # past the road's end
        (46, MC + Vector((3.4, -7.6, 1.4)), MC + Vector((0.2, 1.2, 1.35)), 32, MC + Vector((1.2, 0, 0.9))),
        (FRAMES, MC + Vector((2.6, -6.4, 1.15)), MC + Vector((0.1, 1.2, 1.3)), 32, MC + Vector((1.2, 0, 0.9)))]:
    T.cam_key_rig(cam, tgt, f, loc, look, lens=lens, fo=fo, focus=foc)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '06'
if mode == 'dbg':
    for o in sb[-5:]: print('DBG sb', o.name, tuple(round(v, 2) for v in o.location), round(W.surf_z(o.location.x, o.location.y, names=('Fleece',)), 2))
    print('DBG counts', [(round(a, 1), b) for a, b in count_frames]); sys.exit(0)
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
