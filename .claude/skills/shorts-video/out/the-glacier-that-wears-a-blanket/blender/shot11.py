"""SHOT 11 (45.40-50.59 s, 62 frames): So next summer, the rival kneels on the ice, sewing a giant bed for his own cave.
Next summer, morning. The rival kneels on the ice above his rebuilt cave (new timber frame, a mud patch below it), sweating and
frowning, and pulls a big needle and thread through the seam of a new white strip; a stack of rolled blankets lies beside him.
His half is now part-laid with fleece. Below, tourists stream along her boardwalk into her cave; the hotel owner stands at her
cave mouth with her arms folded, smiling up at him. Camera starts close on him, then rises and pulls back to show both halves white.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame>|proj [pct] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q4 as K
import bpy
from mathutils import Vector, Matrix
T = W.T
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 62; KEYF = dict(a=1, b=31, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build()
SEW_X = W.SEAM_X + 4 * 4.5                                  # 16.5: the seam he is sewing (on the strip grid)
W.fleece(x0=W.SEAM_X, x1=SEW_X, y1=62.0, name='RivalFleece', lump=0.36)          # his half, part-laid
K.cut_caves_safe(W.fleece(x0=SEW_X, x1=SEW_X + 4.5, y1=36.0, name='RivalStrip', lump=0.3, cut_caves=False))   # the new strip over his cave
K.new_frame(W.HIS_CAVE_X)
import kit_q3 as K3                                         # q3's cave fixes (grass in the tunnel, grey entrance walls)
for nm in ('her', 'his'): K3.cave_trough(H[nm + '_cave'], nm + '_trough')   # (no entrance_shell: seen from outside it pokes out of the draped front)
K.mud_patch(W.HIS_CAVE_X, W.SNOUT_Y - 7.2, rx=5.8, ry=3.4)
T.anim_setup(FRAMES)
bpy.context.view_layer.update()

_c = {}
def top(x, y, names):
    k = (round(x, 3), round(y, 3), names)
    if k not in _c: _c[k] = W.surf_z(x, y, names=names)
    return _c[k]
RN = ('RivalFleece', 'RivalStrip')
def rtop(x, y): return top(x, y, RN)

# ---------------------------------------------------------------- the rival: kneeling, sewing the seam x = SEW_X
r = W.rival(); T.neck_rig(r)
FW = Vector((0.55, -0.85, 0.0)).normalized(); RT = Vector((FW.y, -FW.x, 0.0)); LT = -RT   # he faces down the seam, towards the front/camera
RX, RY = SEW_X - 0.5, 7.6                                 # kneeling on his laid fleece, the seam just in front of him
RZ = rtop(RX, RY); ROT = T.rot_to((FW.x, FW.y)); LEAN = rad(22); DROP = 0.31
PR0 = Vector((RX, RY, 0.0))
def rplace(f, bob=0.0):
    r.root.location = (RX, RY, RZ - DROP + bob); r.root.rotation_euler = (LEAN, 0, ROT); bpy.context.view_layer.update()
def W2L(p): return T.to_local(r, p)
# stitch points along the seam (world), uphill = his right
STEP = 0.1; Y0S = RY - 0.38                               # new stitches advance down the seam, towards his cave
STITCH = [Vector((SEW_X, Y0S - STEP * k, rtop(SEW_X, Y0S - STEP * k) + 0.01)) for k in range(8)]
# old stitches: the seam already sewn from the front edge up to where he kneels
import bmesh
bm = bmesh.new(); y = Y0S + STEP                          # the seam already sewn from the top of the strip down to him
while y < 35.0:
    z = rtop(SEW_X, y) + 0.012
    g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.13, 0.028, 0.02), verts=g['verts']); bmesh.ops.translate(bm, vec=(SEW_X, y, z), verts=g['verts'])
    y += STEP
T.mesh_obj('old_stitches', bm, T.toon('thread', (0.05, 0.05, 0.06)))
newst = []
for k in range(len(STITCH)):
    o = T.box(f'stitch{k}', (0.13, 0.028, 0.02), STITCH[k] + Vector((0, 0, 0.002)), T.toon('thread', (0.05, 0.05, 0.06))); newst.append(o)
ndl = K.needle('needle', L=0.4)
thread = T.tube('thread_line', [(0, 0, 0)] * 3, 0.006, T.toon('thread', (0.05, 0.05, 0.06)))
# Acting beats (12 fps keys, rendered x2): sew a stitch (f2-10) -> wipe the sweat off his brow (f11-21, while the camera
# is still close) -> sew 4 more (f22-57) -> yank the thread taut and hold (f58-62). Each stitch = 9 keys: push in (3), pull up with an
# overshoot (3), come back down to the next stitch (3).
CYC = 9
SEW = [(2, 0), (22, 1), (31, 2), (40, 3), (49, 4)]          # (start frame, stitch index)
WIPE0, TUG0 = 11, 58
def backout(x, c=1.6): x = max(0.0, min(1.0, x)); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def down(P): return P - FW * 0.26 + Vector((0, 0, 0.34))          # hand just above the seam, needle pointing down into it
def up(A): return A - FW * 0.3 + RT * 0.42 + Vector((0, 0, 0.92))           # arm up and out to his right, thread pulled taut
def beat(f):
    """-> (kind, stitch k, phase u). kind: sew | wipe | tug | idle"""
    for f0, k in SEW:
        if f0 <= f < f0 + CYC: return 'sew', k, (f - f0) / CYC
    if WIPE0 <= f < WIPE0 + 11: return 'wipe', 1, (f - WIPE0) / 11
    if f >= TUG0: return 'tug', 5, min(1.0, (f - TUG0) / 3)
    return 'idle', (1 if f >= WIPE0 else 0), 0.0
def hand_target(f):
    kind, k, u = beat(f); k = min(k, len(STITCH) - 2); A = STITCH[k]; B = STITCH[k + 1]
    if kind == 'sew':
        if u < 0.3:    v = u / 0.3; h = down(A) + Vector((0, 0, -0.08 * math.sin(math.pi * v))); nd = (A - h)       # push in
        elif u < 0.65: v = backout((u - 0.3) / 0.35); h = down(A).lerp(up(A), v); nd = (h - A)                      # pull up + out
        else:          v = T.ease((u - 0.65) / 0.35); h = up(A).lerp(down(B), v); nd = (h - A) if v < 0.5 else (B - h)
        return kind, k, u, h, nd.normalized(), (A if u >= 0.3 else (STITCH[k - 1] if k > 0 else A + Vector((0, STEP, 0))))
    if kind == 'tug':                                       # the last stitch done: one hard yank up, then hold
        A = STITCH[5]; v = backout(u, 2.2); h = down(A).lerp(up(A) + RT * 0.1 + Vector((0, 0, 0.12)), v)
        return kind, 5, u, h, (h - A).normalized(), A
    A = STITCH[k]                                           # idle / wipe: needle held down at the seam
    h = down(A) + Vector((0.04, 0, 0.02)); return kind, k, u, h, Vector((0, 0, -1)), (STITCH[k - 1] if k > 0 else A)
def wipe_hand(f):
    """Left hand during the brow wipe, in root space: anticipation dip, swing up to the temple, wipe across, flick out."""
    rr, hz = r.r, r.head_z
    temple = Vector((0.36, -0.22, hz + 0.18 * rr)); brow = Vector((0.12, -0.36, hz + 0.42 * rr)); flick = Vector((0.55, -0.2, hz + 0.1))
    rest = W2L(STITCH[1] - FW * 0.24 + LT * 0.22 + Vector((0, 0, 0.16)))
    g = f - WIPE0
    if g <= 1:   return rest + Vector((0, 0, -0.05 * g))                       # anticipation
    if g <= 4:   return rest.lerp(temple, backout((g - 1) / 3))               # swing up (overshoot)
    if g <= 7:   return temple.lerp(brow, T.ease((g - 4) / 3))                # wipe across the brow
    if g <= 9:   return brow.lerp(flick, backout((g - 7) / 2))                 # flick the sweat away
    return flick.lerp(rest, T.ease((g - 9) / 2))

for f in range(1, FRAMES + 1):
    kind, k, u, hw, nd, anchor = hand_target(f)
    rplace(f, bob=0.012 * math.sin(f * 0.7) + (0.03 if kind == 'tug' and u > 0.3 else 0.0))
    legs = {}
    for side, sy in (('L', 1), ('R', -1)):                  # kneeling: knees on the fleece, shins flat behind
        kn = PR0 - FW * 0.18 + LT * (0.16 * sy); kn.z = rtop(kn.x, kn.y) + 0.06
        ft = PR0 - FW * 0.58 + LT * (0.18 * sy); ft.z = rtop(ft.x, ft.y) + 0.03
        legs[side] = (W2L(kn), W2L(ft))
    hR = W2L(hw); eR = T.arm_to(r, 'R', hR, bend=(-0.6, 0.3, 0.4))[0]
    if kind == 'wipe':
        hL = wipe_hand(f); eL = T.arm_to(r, 'L', hL, bend=(0.7, 0.2, -0.4))[0]
    else:
        kk = k
        hL = W2L(STITCH[kk] - FW * 0.24 + LT * 0.22 + Vector((0, 0, 0.16 + 0.015 * math.sin(f * 0.5)))); eL = T.arm_to(r, 'L', hL, bend=(0.6, 0.3, 0.3))[0]
    T.pose_true(r, armR=(eR, hR), armL=(eL, hL), legL=legs['L'], legR=legs['R'])
    pulling = kind == 'sew' and 0.3 <= u < 0.75 or kind == 'tug'
    if kind == 'wipe':
        r.expr('worried'); T.look(r, 0.06, 0.1); back = -2
    else:
        r.expr('angry'); T.look(r, 0.0, 0.04 if pulling else -0.08); back = -14 + (9 if pulling else 0)
    r.key(f)
    T.key_head(r, f, back=back, turn=24, side=3 * math.sin(f * 0.4))
    ndl.location = hw; ndl.rotation_euler = nd.to_track_quat('-Y', 'Z').to_euler()
    ndl.keyframe_insert('location', frame=f); ndl.keyframe_insert('rotation_euler', frame=f)
    mid = (anchor + hw) / 2 + Vector((0, 0, -0.03 if pulling else -0.1))
    K.key_wavy(thread, f, [anchor, mid, hw])
    done = sum(1 for f0, j in SEW if f >= f0 + 3)            # a stitch shows once the needle has gone through it
    for j, o in enumerate(newst): K.key_scale(o, f, 1.0 if j < done or (kind == 'tug' and j <= 5) else 0.001)

# sweat flying off his head (a steady trickle) + the big drop he flicks off his brow during the wipe
drops = K.sweat_drops('sweat', 3)
for j, d in enumerate(drops):
    for f in range(1, FRAMES + 1):
        age = (f - 1 + j * 5) % 15
        rplace(f); hc = T.hand_world(r, (0, 0, r.head_z))
        side = 1 if j % 2 == 0 else -1
        start = hc + LT * (side * r.r * 0.95) + Vector((0, 0, r.r * 0.55))
        vel = LT * (side * 0.035) - FW * 0.02 + Vector((0, 0, 0.05)); t = age
        p = start + vel * t + Vector((0, 0, -0.5 * 0.012 * t * t))
        sc = 0.001 if age > 9 else (1.0 if age > 1 else 0.6)
        d.location = p; d.keyframe_insert('location', frame=f); K.key_scale(d, f, sc)
        d.rotation_euler = (rad(-side * 40), 0, 0); d.keyframe_insert('rotation_euler', frame=f)
fling = K.drop('sweat_fling', r=0.05)
for f in range(1, FRAMES + 1):
    rplace(f); g = f - (WIPE0 + 8)
    p0 = T.hand_world(r, wipe_hand(WIPE0 + 8))
    if g < 0 or g > 7: fling.location = p0; K.key_scale(fling, f, 0.001)
    else: fling.location = p0 + (LT * 0.16 + FW * 0.05 + Vector((0, 0, 0.08))) * g + Vector((0, 0, -0.5 * 0.03 * g * g)); K.key_scale(fling, f, 1.2)
    fling.keyframe_insert('location', frame=f)
STEP_OBJS = [d for d in drops] + [fling] + newst

# a whole stack of rolled blankets beside him (on the bare ice past the strip), lying downhill
def gtop(x, y): return top(x, y, ('Glacier',))
rolls = []
RR = 0.34; YA, YB = 4.0, 8.5
for j, (x, lev) in enumerate([(SEW_X + 5.3, 0), (SEW_X + 6.0, 0), (SEW_X + 6.7, 0), (SEW_X + 5.65, 1), (SEW_X + 6.35, 1), (SEW_X + 6.0, 2)]):
    za, zb = gtop(x, YA), gtop(x, YB)
    base = lambda zz: zz + RR + lev * RR * 1.72 - 0.03
    rolls.append(K.roll(f'roll{j}', (x, YA, base(za)), (x, YB, base(zb)), r=RR))

# ---------------------------------------------------------------- the owner at her cave mouth, arms folded, smiling up at him
o = W.owner(); T.neck_rig(o)
OX, OY = W.HER_CAVE_X + 2.6, W.SNOUT_Y - 4.3
OZ = top(OX, OY, ('Terrain',))
OROT = T.rot_to((-0.12, -1.0))
aL, aR = T.folded_arms(o)
for f in range(1, FRAMES + 1):
    o.place((OX, OY, OZ), rot_z=OROT)
    tap = max(0.0, math.sin(f * math.tau / 8)) if f > 24 else 0.0
    legL, legR = T.stand_legs_spread(o, 0.035)
    legR = (legR[0] + Vector((0, -0.02, 0.02 * tap)), legR[1] + Vector((0, -0.05, 0.05 * tap)))   # toe tapping
    breathe = 0.008 * math.sin(f * 0.35)
    T.pose_true(o, armL=(Vector(aL[0]) + Vector((0, 0, breathe)), Vector(aL[1]) + Vector((0, 0, breathe))),
                armR=(Vector(aR[0]) + Vector((0, 0, breathe)), Vector(aR[1]) + Vector((0, 0, breathe))), legL=legL, legR=legR)
    o.expr('proud' if f < 40 else 'smile'); T.look(o, 0.14, 0.12)
    nod = {41: 3, 42: -9, 43: -12, 44: -4, 45: 1, 46: 0}.get(f, 0)
    o.key(f); T.key_head(o, f, back=14 + nod, turn=22, side=-5 + 4 * math.sin(f * 0.25))

# ---------------------------------------------------------------- tourists streaming along her boardwalk into her cave
WALK_A = Vector((W.HER_HOTEL[0] + 4, W.HER_HOTEL[1] + 6)); WALK_B = Vector((W.HER_CAVE_X, W.SNOUT_Y - 4.5))
PATH = [WALK_A.lerp(WALK_B, 0.62), WALK_B, Vector((W.HER_CAVE_X, W.SNOUT_Y - 1.0)), Vector((W.HER_CAVE_X, W.SNOUT_Y + 7.0))]
PLEN = T.path_len(PATH)
TN = ('her_walk', 'her_cave_floor', 'her_trough', 'Terrain')
SPEED = 0.115
tourists = []
for i in range(7):
    t = W.tourist(i); tourists.append(t)
    s0 = PLEN - 4.2 - 2.05 * i - 0.4 * (i % 2)
    side = 0.32 * (1 if i % 2 else -1)
    for f in range(1, FRAMES + 1):
        sd = s0 + SPEED * (f - 1)
        u = max(0.0, min(1.0, sd / PLEN)); p, d = T.path_at(PATH, u)
        p = p + Vector((-d.y, d.x, 0)) * side
        z = top(p.x, p.y, TN)
        t.place((p.x, p.y, z), rot_z=T.rot_to(d))
        ph = (sd / (4 * 0.11 * t.h)) % 1.0             # 4 half-strides per cycle: planted feet, no sliding
        legL, legR = T.walk_legs_stride(t, ph, 0.11 * t.h)
        armL, armR = T.walk_arms(t, ph)
        T.pose_true(t, armL=armL, armR=armR, legL=legL, legR=legR)
        t.expr('smile' if i % 3 else 'grin'); t.key(f)
        if sd >= PLEN - 0.05: K.key_scale(t.root, f, 0.001)    # gone deep into the cave
        else: K.key_scale(t.root, f, 1.0)

# ---------------------------------------------------------------- light + camera: close on him -> rise and pull back over both white halves
PR = Vector((RX, RY, RZ))
T.key_light(PR + Vector((0, 0, 0.8)), (-0.8, -0.7, 0.6), dist=12, size=8, energy=1300)
T.key_light(Vector((OX, OY, OZ + 1.0)), (0.3, -1.0, 0.6), dist=14, size=9, energy=1500)
cam, tgt, fo = T.cam_rig(PR + Vector((-2.6, -1.7, 1.1)), PR + Vector((-0.35, 0.05, 0.55)), lens=30, fstop=3.2)
KEYS = [
    (1,  PR + FW * 2.6 + LT * 1.1 + Vector((0, 0, 0.75)), PR + FW * 0.4 + Vector((0, 0, 0.62)), 32, PR + FW * 0.3 + Vector((0, 0, 0.6))),
    (14, PR + FW * 4.8 + LT * 2.6 + Vector((0, 0, 1.9)), PR + FW * 0.5 + Vector((0, 0, 0.5)), 30, PR + Vector((0, 0, 0.6))),
    (31, Vector((21.0, -9.0, 25.0)), Vector((17.0, 5.0, 11.0)), 26, PR + Vector((0, 0, 0.6))),
    (FRAMES, Vector((26.0, -30.0, 8.0)), Vector((3.5, 2.0, 8.5)), 20, PR + Vector((0, 0, 0.6))),
]
for f, loc, look, lens, foc in KEYS: T.cam_key_rig(cam, tgt, f, loc, look, lens=lens, fo=fo, focus=foc)
cam.data.dof.aperture_fstop = 3.2; cam.data.dof.keyframe_insert('aperture_fstop', frame=1)
cam.data.dof.aperture_fstop = 7.0; cam.data.dof.keyframe_insert('aperture_fstop', frame=31)
cam.data.dof.aperture_fstop = 6.0; cam.data.dof.keyframe_insert('aperture_fstop', frame=FRAMES)
T.smooth_keys()
# 24 fps renders interpolate between keys: drops that respawn must jump, not fly back up; stitches pop on
K.step_jumps(STEP_OBJS + [t.root for t in tourists])

D = os.path.dirname(HERE); NN = '11'
if mode == 'proj':
    from bpy_extras.object_utils import world_to_camera_view as w2c
    print('RZ', RZ, 'ice', W.ice_z(RX, RY), 'bed', W.bed(RX, RY), 'OZ', OZ, 'glac', W.surf_z(RX, RY, names=('Glacier',)))
    for f in (1, 14, 24, 31, 48, FRAMES):
        s.frame_set(f)
        pts = dict(rival_head=T.hand_world(r, (0, 0, r.head_z)), owner_head=T.hand_world(o, (0, 0, o.head_z)), owner_feet=Vector((OX, OY, OZ)),
                   her_cave=Vector((W.HER_CAVE_X, W.SNOUT_Y - 1.5, OZ + 1.5)), his_cave=Vector((W.HIS_CAVE_X, W.SNOUT_Y - 1.5, W.bed(18, -1.5) + 1.5)),
                   tourist0=tourists[0].root.matrix_world.translation.copy(), tourist6=tourists[6].root.matrix_world.translation.copy())
        print(f, {k: tuple(round(c, 2) for c in w2c(s, cam, v)) for k, v in pts.items()})
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
