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
RX, RY = SEW_X + 0.8, 7.6                                 # kneeling on the new strip, facing the seam (-X)
RZ = rtop(RX, RY); ROT = T.rot_to((-1, 0)); LEAN = rad(22); DROP = 0.31
def rplace(f, bob=0.0):
    r.root.location = (RX, RY, RZ - DROP + bob); r.root.rotation_euler = (LEAN, 0, ROT); bpy.context.view_layer.update()
def W2L(p): return T.to_local(r, p)
# stitch points along the seam (world), uphill = his right
STEP = 0.13; Y0S = RY - 0.32
STITCH = [Vector((SEW_X, Y0S + STEP * k, rtop(SEW_X, Y0S + STEP * k) + 0.01)) for k in range(8)]
# old stitches: the seam already sewn from the front edge up to where he kneels
import bmesh
bm = bmesh.new(); y = W.SNOUT_Y - 1.0
while y < Y0S - 0.05:
    z = rtop(SEW_X, y) + 0.012
    g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.13, 0.028, 0.02), verts=g['verts']); bmesh.ops.translate(bm, vec=(SEW_X, y, z), verts=g['verts'])
    y += STEP
T.mesh_obj('old_stitches', bm, T.toon('thread', (0.05, 0.05, 0.06)))
newst = []
for k in range(len(STITCH)):
    o = T.box(f'stitch{k}', (0.13, 0.028, 0.02), STITCH[k] + Vector((0, 0, 0.002)), T.toon('thread', (0.05, 0.05, 0.06))); newst.append(o)
ndl = K.needle('needle', L=0.4)
thread = T.tube('thread_line', [(0, 0, 0)] * 3, 0.006, T.toon('thread', (0.05, 0.05, 0.06)))
CYC = 9; F0 = 3                                            # one stitch every 9 frames: push in, pull up and out, come back
def sew_state(f):
    """(stitch index k, phase u 0..1) — u<0.3 push in at k, 0.3..0.65 pull up/out, 0.65..1 come back to k+1."""
    g = max(0, f - F0); k = min(len(STITCH) - 2, g // CYC); u = (g % CYC) / CYC
    if f - F0 >= CYC * (len(STITCH) - 1): k, u = len(STITCH) - 2, 0.99
    return k, u
OUT = Vector((0.0, 0.0, 0.0))
def hand_target(f):
    k, u = sew_state(f); A = STITCH[k]; B = STITCH[k + 1]
    down = lambda P: P + Vector((0.26, 0.0, 0.34))           # hand just above the seam, needle pointing down into it
    up = A + Vector((0.36, 0.42, 0.92))                     # arm up and out to his right, thread pulled taut
    if u < 0.3:   v = u / 0.3; h = down(A) + Vector((0, 0, -0.07 * math.sin(math.pi * v))); nd = (A - h)
    elif u < 0.65: v = T.ease((u - 0.3) / 0.35); h = down(A).lerp(up, v); nd = (h - A)
    else:         v = T.ease((u - 0.65) / 0.35); h = up.lerp(down(B), v); nd = (A - h).lerp(B - h, v) if v > 0.5 else (h - A)
    return k, u, h, nd.normalized()

for f in range(1, FRAMES + 1):
    k, u, hw, nd = hand_target(f)
    rplace(f, bob=0.012 * math.sin(f * 0.7))
    # kneeling legs, expressed in the leaning root's space: knees on the fleece, shins flat behind
    G = RZ
    legs = {}
    for side, sy in (('L', -1), ('R', 1)):                  # his left = world -Y (downhill)
        kn = Vector((RX + 0.18, RY + sy * 0.16, rtop(RX + 0.18, RY + sy * 0.16) + 0.06))
        ft = Vector((RX + 0.58, RY + sy * 0.18, rtop(RX + 0.58, RY + sy * 0.18) + 0.03))
        legs[side] = (W2L(kn), W2L(ft))
    # right hand: needle; left hand: holds the two strip edges flat at the seam
    sh = T.shoulders(r)
    hR = W2L(hw); eR = T.arm_to(r, 'R', hR, bend=(-0.6, 0.3, 0.4))[0]
    lw = STITCH[k] + Vector((0.24, -0.22, 0.16 + 0.015 * math.sin(f * 0.5)))
    hL = W2L(lw); eL = T.arm_to(r, 'L', hL, bend=(0.6, 0.3, 0.3))[0]
    T.pose_true(r, armR=(eR, hR), armL=(eL, hL), legL=legs['L'], legR=legs['R'])
    r.expr('angry'); T.look(r, 0.0, -0.08 if u < 0.3 or u > 0.8 else 0.04)
    r.key(f)
    T.key_head(r, f, back=-14 + (10 if 0.35 < u < 0.7 else 0) * math.sin(math.pi * min(1, max(0, (u - 0.35) / 0.35))), turn=12, side=3 * math.sin(f * 0.4))
    # needle in the hand, thread from the last stitch to the needle's eye
    ndl.location = hw; ndl.rotation_euler = nd.to_track_quat('-Y', 'Z').to_euler()
    ndl.keyframe_insert('location', frame=f); ndl.keyframe_insert('rotation_euler', frame=f)
    anchor = STITCH[k] if u >= 0.3 else (STITCH[k - 1] if k > 0 else STITCH[0] + Vector((0, -0.12, 0)))
    mid = (anchor + hw) / 2 + Vector((0, 0, -0.04 if u >= 0.3 and u < 0.65 else -0.1))
    K.key_wavy(thread, f, [anchor, mid, hw])
    for j, o in enumerate(newst):                         # a stitch shows once the needle has gone through it
        on = (j < k) or (j == k and u >= 0.32)
        K.key_scale(o, f, 1.0 if on else 0.001)

# sweat flying off his head
drops = K.sweat_drops('sweat', 4)
for j, d in enumerate(drops):
    for f in range(1, FRAMES + 1):
        age = (f - 1 + j * 4) % 14
        rplace(f); hc = T.hand_world(r, (0, 0, r.head_z))
        side = 1 if j % 2 == 0 else -1
        start = hc + Vector((0.0, side * r.r * 0.95, r.r * 0.55))
        vel = Vector((0.03, side * 0.05, 0.07)); t = age
        p = start + vel * t + Vector((0, 0, -0.5 * 0.012 * t * t))
        sc = 0.001 if age > 9 else (1.0 if age > 1 else 0.6)
        d.location = p; d.keyframe_insert('location', frame=f); K.key_scale(d, f, sc)
        d.rotation_euler = (rad(-side * 40), 0, 0); d.keyframe_insert('rotation_euler', frame=f)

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
    o.key(f); T.key_head(o, f, back=14, turn=22, side=-5 + 4 * math.sin(f * 0.25))

# ---------------------------------------------------------------- tourists streaming along her boardwalk into her cave
WALK_A = Vector((W.HER_HOTEL[0] + 4, W.HER_HOTEL[1] + 6)); WALK_B = Vector((W.HER_CAVE_X, W.SNOUT_Y - 4.5))
PATH = [WALK_A.lerp(WALK_B, 0.62), WALK_B, Vector((W.HER_CAVE_X, W.SNOUT_Y - 1.0)), Vector((W.HER_CAVE_X, W.SNOUT_Y + 7.0))]
PLEN = T.path_len(PATH)
TN = ('her_walk', 'her_cave_floor', 'Terrain')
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
    (1,  PR + Vector((-2.4, -3.0, 0.75)), PR + Vector((-0.35, 0.05, 0.62)), 32, PR + Vector((-0.3, 0, 0.6))),
    (14, PR + Vector((-5.2, -4.6, 1.9)), PR + Vector((-0.5, 0.0, 0.6)), 30, PR + Vector((-0.3, 0, 0.6))),
    (36, Vector((-2.0, -24.0, 21.5)), Vector((2.0, 4.0, 7.0)), 24, Vector((0.0, 0.0, 7.0))),
    (FRAMES, Vector((-14.0, -34.0, 22.0)), Vector((-1.0, 3.0, 5.5)), 24, Vector((-6.0, -2.0, 5.0))),
]
for f, loc, look, lens, foc in KEYS: T.cam_key_rig(cam, tgt, f, loc, look, lens=lens, fo=fo, focus=foc)
cam.data.dof.aperture_fstop = 3.2; cam.data.dof.keyframe_insert('aperture_fstop', frame=1)
cam.data.dof.aperture_fstop = 7.0; cam.data.dof.keyframe_insert('aperture_fstop', frame=36)
cam.data.dof.aperture_fstop = 6.0; cam.data.dof.keyframe_insert('aperture_fstop', frame=FRAMES)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '11'
if mode == 'proj':
    from bpy_extras.object_utils import world_to_camera_view as w2c
    print('RZ', RZ, 'ice', W.ice_z(RX, RY), 'bed', W.bed(RX, RY), 'OZ', OZ, 'glac', W.surf_z(RX, RY, names=('Glacier',)))
    for f in (1, 14, 24, 36, 48, FRAMES):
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
