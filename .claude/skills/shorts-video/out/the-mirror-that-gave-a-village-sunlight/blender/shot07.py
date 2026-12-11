"""SHOT 7 (24.15-27.76 s, 43 frames @ 12 fps): The rival hands out sunglasses: "For when that disco ball works."
The rival's café terrace in golden sun (kit_q2.cafe(), as in shot 4), a big cardboard box of joke sunglasses on his table,
the shining mirror small on the shadowed mountain across the valley. Medium shot, the camera dollying left to right along
the line of townspeople. The rival pulls sunglasses out of the box one pair at a time and hands them to grinning
townspeople, who put them on; then he slips on a pair himself, strikes a disco pose with one finger pointing at the mirror
across the valley, and everyone laughs.
usage: /opt/bpy/bin/python shot07.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q1 as Q1, kit_q2 as Q2, kit_q3 as K, kit_q4 as Q4

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 43; KEYF = dict(a=7, b=24, c=39)
rad = math.radians

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; K.threads1(s)
Wd = K.world(cafe=True)
C = Wd['cafe']; W = C['world']; Z = C['z']

def hide(name):
    o = bpy.data.objects.get(name)
    if o:
        for ob in [o] + list(o.children_recursive): ob.hide_render = True; ob.hide_viewport = True
# clear the terrace for the line-up: the rival's table keeps only the box; tables 2 and 4 (in the dolly path) go
# (table 0 = the rival's: keeps only the box; tables 1, 2, 4 stand where the line and the dolly are)
for n in ['cup00', 'vase0', 'vflower0', 'table_lamp'] + [f'{p}{i}{k}' for p in ('cchair', 'cup') for i in (0, 1, 2, 4) for k in range(3)] + \
         [f'{p}{i}' for p in ('ctable', 'vase', 'vflower') for i in (1, 2, 4)]:
    hide(n)
for o in list(bpy.data.objects):                      # the string-light wires run right past the raised camera: drop them
    if o.name.startswith(('lwire', 'lbulb')): o.hide_render = True
Minv = C['root'].matrix_world.inverted()
TX0, TY0, _ = Minv @ C['table'][0]; TZ0 = 0.76
LY = TY0 - 1.05                                         # the line stands just behind the rival's table, backs to the balustrade

# ---- the box of sunglasses on the rival's table
box, pile = K.cardboard_box('shades_box', W((TX0, TY0 + 0.02, TZ0)), rot=rad(4))

# ---- cast (townspeople 0-4 = the café regulars of shot 4)
R = L.rival(); Q2.neck_rig(R)
bpy.data.objects['rival_hair'].rotation_euler.x = rad(-26)
T = [Q2.townsperson(k) for k in range(5)]
for t in T: Q2.neck_rig(t)
POS = {R.name: ((TX0, LY - 0.05), 0.0), T[0].name: ((TX0 + 2.55, LY - 0.25), 15.0), T[1].name: ((TX0 + 1.25, LY), 30.0),
       T[2].name: ((TX0 - 1.25, LY), -30.0), T[3].name: ((TX0 - 2.45, LY - 0.2), -15.0), T[4].name: ((TX0 - 3.7, LY - 0.15), -22.0)}
def base(t):
    (x, y), turn = POS[t.name]; return W((x, y, 0)), math.pi + rad(turn)

# glasses: worn from the start by 0, 3, 4; pairs A (-> T1), B (-> T2), C (the rival's own) travel box -> hand -> face
for k in (0, 3, 4): K.shades_on(K.shades(f'shades_t{k}', T[k]), T[k], 'face')
pairs = {}
for key, who in (('A', T[1]), ('B', T[2]), ('C', R)):
    hand_copy = K.shades(f'shades_{key}_hand', who); face_copy = K.shades_on(K.shades(f'shades_{key}_face', who), who, 'face')
    pairs[key] = (hand_copy, face_copy)

# ---- acting tracks (root space: front -Y, +X = the character's left)
def sh(t, side): return Q1.shoulders(t)[side]
def arm(t, side, hand, bend=(0, 0.3, -1)): return Q1.arm_to(t, side, hand, bend)
def rest(t, side):
    sx = 1 if side == 'L' else -1; h = t.h; s0 = sh(t, side)
    return (s0 + Vector((sx * 0.07 * h, 0.0, -0.14 * h)), s0 + Vector((sx * 0.09 * h, -0.03, -0.28 * h)))
def belly(t, side):
    sx = 1 if side == 'L' else -1; tt = t.torso_top; h = t.h
    return ((sx * t.tw * 0.75, -t.td * 0.45, tt - 0.13 * h), (sx * t.tw * 0.2, -t.td * 0.72, tt - 0.19 * h))
def local_of(t, world_pt):
    loc, rot = base(t); return K.root_mat(loc, rot).inverted() @ Vector(world_pt)

RZ = base(R)[0]; BOXL = local_of(R, W((TX0, TY0, TZ0)))           # box centre in the rival's root space
IN_R = BOXL + Vector((-0.08, 0.06, 0.3)); IN_L = BOXL + Vector((0.08, 0.06, 0.3))
HAND_A = W((TX0 + 0.62, LY + 0.15, 1.18)); HAND_B = W((TX0 - 0.62, LY + 0.15, 1.18))   # hand-off points between the rival and T1 / T2
tr = K.Track()
tr.add(1, armR=arm(R, 'R', IN_R), armL=arm(R, 'L', IN_L), expr='grin', back=6.0, turn=0.0, rot=0.0, lean=-2.0, hop=0.0, legs=0.0)
tr.add(3, armR=arm(R, 'R', IN_R + Vector((0.05, 0.03, 0.05))), armL=arm(R, 'L', IN_L + Vector((-0.04, 0.0, 0.07))))
tr.add(5, armR=arm(R, 'R', Vector((-0.3, -0.55, 1.6))), armL=arm(R, 'L', IN_L), back=10.0, turn=-18.0)
tr.add(8, armR=arm(R, 'R', local_of(R, HAND_A)), turn=-32.0, rot=-10.0, back=2.0)
tr.add(11, armR=arm(R, 'R', IN_R), armL=arm(R, 'L', IN_L + Vector((0.0, 0.0, 0.05))), turn=0.0, rot=0.0, back=6.0)
tr.add(14, armL=arm(R, 'L', Vector((0.3, -0.55, 1.6))), armR=arm(R, 'R', IN_R), back=10.0, turn=18.0)
tr.add(17, armL=arm(R, 'L', local_of(R, HAND_B)), turn=32.0, rot=10.0, back=2.0)
tr.add(20, armL=arm(R, 'L', IN_L), armR=arm(R, 'R', IN_R), turn=0.0, rot=0.0, back=5.0)
tr.add(23, armR=arm(R, 'R', Vector((-0.1, -0.48, 1.42))), armL=arm(R, 'L', Vector((0.1, -0.48, 1.42))), back=4.0)
GF = Q4.glasses_on_face(R)
tr.add(26, armR=arm(R, 'R', GF + Vector((-0.2, 0.04, -0.02))), armL=arm(R, 'L', GF + Vector((0.2, 0.04, -0.02))), back=0.0)
tr.add(28, armR=rest(R, 'R'), armL=K.hand_on_hip(R, 'L'), expr='grin')
# the disco pose: half turn, hip popped, right arm shot up and back at the mirror across the valley (south, behind him)
DROT = 28.0
mirror_dir = Vector((0.0, -0.75, 0.66))
pt_local = K.to_local_dir(R, math.pi + rad(DROT), mirror_dir)
tr.add(31, armR=K.point_arm(R, 'R', pt_local, 1.05), armL=K.hand_on_hip(R, 'L'), rot=DROT, lean=-5.0, back=-6.0, turn=-24.0, legs=1.0, expr='grin')
tr.add(33, armR=K.point_arm(R, 'R', pt_local + Vector((0.25, 0.0, -0.35)), 0.95), hop=0.03)
tr.add(35, armR=K.point_arm(R, 'R', pt_local, 1.05), hop=0.0)
tr.add(37, armR=belly(R, 'R'), armL=belly(R, 'L'), rot=12.0, lean=-9.0, back=26.0, turn=0.0, legs=0.0, expr='laugh')
for f in range(38, FRAMES + 1, 2): tr.add(f, hop=0.035 if f % 4 == 2 else 0.0, back=30.0 if f % 4 == 2 else 22.0, lean=-11.0 if f % 4 == 2 else -7.0)

def recv(t, side, f_hand, hand_pt):
    """Track for a townsperson who takes a pair at f_hand, puts it on 5 frames later, then grins and laughs."""
    k = K.Track(); h = t.h; other = 'R' if side == 'L' else 'L'
    gf = Q4.glasses_on_face(t); tt = t.torso_top
    reach = local_of(t, hand_pt)
    k.add(1, **{'arm' + side: rest(t, side), 'arm' + other: rest(t, other)}, expr='smile', back=4.0, turn=22.0 if side == 'L' else -22.0, lean=0.0, hop=0.0)
    k.add(f_hand - 3, **{'arm' + side: arm(t, side, (reach + Vector((0, 0.08, -0.1))))}, expr='grin')
    k.add(f_hand, **{'arm' + side: arm(t, side, reach)})
    k.add(f_hand + 1, **{'arm' + side: arm(t, side, reach)})
    k.add(f_hand + 4, **{'arm' + side: arm(t, side, gf + Vector((0.24 if side == 'L' else -0.24, 0.02, 0.0))),
                         'arm' + other: arm(t, other, gf + Vector((-0.24 if side == 'L' else 0.24, 0.02, 0.0)))}, turn=0.0, back=0.0)
    k.add(f_hand + 5, **{'arm' + side: arm(t, side, gf + Vector((0.26 if side == 'L' else -0.26, 0.04, 0.0))),
                         'arm' + other: arm(t, other, gf + Vector((-0.26 if side == 'L' else 0.26, 0.04, 0.0)))})
    k.add(f_hand + 9, **{'arm' + side: rest(t, side), 'arm' + other: rest(t, other)}, expr='grin', back=6.0, turn=10.0 if side == 'L' else -10.0)
    k.add(30, turn=24.0 if side == 'L' else -24.0, back=8.0)
    return k
tracks = {R.name: tr, T[1].name: recv(T[1], 'L', 8, HAND_A), T[2].name: recv(T[2], 'R', 17, HAND_B)}
for j in (0, 3, 4):        # already wearing theirs: grin at the show, T3 pushes his shades up the nose, T4 does a thumbs-up
    t = T[j]; k = K.Track(); tw = 1 if POS[t.name][1] > 0 else -1
    k.add(1, armL=rest(t, 'L'), armR=rest(t, 'R'), expr='grin', back=4.0, turn=18.0 * tw, lean=0.0, hop=0.0)
    if j == 3:
        gf = Q4.glasses_on_face(t)
        k.add(9, armR=arm(t, 'R', gf + Vector((-0.02, -0.04, -0.02)))); k.add(12, armR=arm(t, 'R', gf + Vector((-0.02, -0.04, 0.02)))); k.add(15, armR=rest(t, 'R'))
    if j == 4:
        k.add(18, armL=arm(t, 'L', Vector((0.22, -0.3, t.torso_top + 0.05)))); k.add(24, armL=arm(t, 'L', Vector((0.24, -0.3, t.torso_top + 0.08)))); k.add(28, armL=rest(t, 'L'))
    k.add(30, turn=26.0 * tw, back=8.0)
    tracks[t.name] = k
for t in T:                 # everyone laughs at the disco pose
    k = tracks[t.name]
    k.add(33, expr='grin'); k.add(35, armL=belly(t, 'L'), armR=belly(t, 'R'), expr='laugh', back=22.0, lean=-7.0, turn=0.0)
    for f in range(36 + T.index(t) % 2, FRAMES + 1, 2):
        k.add(f, back=28.0 if (f // 2) % 2 else 18.0, lean=-9.0 if (f // 2) % 2 else -5.0, hop=0.025 if (f // 2) % 2 else 0.0)

# ---- bake every frame
DISCO_LEGS = lambda t: (((t.tw * 0.3, -0.12 * t.h, t.hip_z * 0.5), (t.tw * 0.05, -0.1 * t.h, 0.012 * t.h)),
                        ((-t.tw * 0.35, 0.0, t.hip_z * 0.5), (-t.tw * 0.55, 0.03, 0.012 * t.h)))
hand_track = {'A': (T[1], 'L', 4, 8, 13), 'B': (T[2], 'R', 13, 17, 22), 'C': (R, 'R', 21, 99, 26)}
for key, (hand_copy, face_copy) in pairs.items():
    who, side, f_lift, f_give, f_face = hand_track[key]
    K.vis_key(hand_copy, 1, False); K.vis_key(hand_copy, f_lift, True); K.vis_key(hand_copy, f_face + 1, False)
    K.vis_key(face_copy, 1, False); K.vis_key(face_copy, f_face + 1, True)
for f in range(1, FRAMES + 1):
    mats = {}
    for t in [R] + T:
        v = tracks[t.name].get(f); loc, rot = base(t)
        rot += rad(v.get('rot', 0.0)); lean = rad(v.get('lean', 0.0))
        p = loc + Vector((0, 0, v.get('hop', 0.0)))
        t.place(p, rot); t.root.rotation_euler.x = lean
        if t is R and v.get('legs', 0.0) > 0.01:
            st = Q1.stand_legs(t, 0.04); dl = DISCO_LEGS(t); w = v['legs']
            lg = tuple(tuple(Vector(a).lerp(Vector(b), w) for a, b in zip(sa, da)) for sa, da in zip(st, dl))
        else:
            lg = Q1.stand_legs(t, 0.04)
        t.pose(armL=v.get('armL'), armR=v.get('armR'), legL=lg[0], legR=lg[1]); t.expr(v.get('expr', 'grin'))
        if v.get('expr') == 'laugh':
            for sd in 'LR': t.face['eye' + sd].scale = (1.3, 0.45, 0.35)     # laughing eyes squeezed shut
        t.key(f); Q2.key_head(t, f, back=v.get('back', 0.0), turn=v.get('turn', 0.0))
        mats[t.name] = (K.root_mat(p, rot, lean), v)
    # the travelling pairs ride in the giver's hand, then the taker's
    for key, (hand_copy, face_copy) in pairs.items():
        who, side, f_lift, f_give, f_face = hand_track[key]
        if f < f_lift - 1 or f > f_face + 1: continue
        holder, hs = (R, 'R' if key == 'A' else 'L') if f <= f_give else (who, side)
        if key == 'C': holder, hs = R, 'R'
        M, v = mats[holder.name]; hand = Vector(v['arm' + hs][1])
        hand_copy.location = M @ (hand + Vector((0, -0.03, 0.05)))
        hand_copy.rotation_euler = (rad(-10), 0, holder.root.rotation_euler.z)
        hand_copy.keyframe_insert('location', frame=f); hand_copy.keyframe_insert('rotation_euler', frame=f)

# ---- light: warm sun on the terrace from the camera side + a hot rim from the real sun behind them
L.key_light(W((TX0, LY, 1.2)), (0.25, 0.65, 0.7), dist=18, size=10, energy=9000)
L.key_light(W((TX0, LY, 1.2)), (-0.3, -0.9, 0.35), dist=14, size=6, energy=2500, color=(1.0, 0.75, 0.5))

# ---- camera: medium shot from above the terrace, dollying left -> right along the line (towards -x)
cam = L.camera((0, 0, 0), (0, 1, 0), lens=24)
for f in range(1, FRAMES + 1):
    u = Q2.ease((f - 1) / (FRAMES - 1)) * 0.7 + 0.3 * (f - 1) / (FRAMES - 1)
    loc = W((TX0 + 2.1, LY + 5.6, 2.9)).lerp(W((TX0 - 2.3, LY + 5.4, 2.75)), u)
    look = W((TX0 + 0.7, LY, 1.85)).lerp(W((TX0 - 0.5, LY - 0.1, 1.8)), u)
    Q2.cam_key(cam, f, loc, look, lens=26, focus=W((TX0, LY, 1.5)), fstop=4.0)
# the mirror catching the sun, small and bright on the shadowed ledge across the valley
mz = L.ledge_z() + L.PIVOT_H
Q4.flare('mirror_glint', 14.0, (L.LEDGE[0], L.MIRROR_Y - 0.8, mz), rgb=(1.0, 0.95, 0.85), strength=9.0, star=0.8, cam=cam)
L.smooth_keys()
L.anim_setup(FRAMES)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if mode == 'anim':
    L.render_anim(os.path.join(D, 'renders', 'tmp', 'shot07'), 'f')
else:
    f = KEYF[mode] if mode in KEYF else int(mode)
    s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot07-{mode}.jpg') if mode in KEYF else os.path.join(D, 'renders', 'tmp', f'shot07-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
