"""SHOT 2 (5.04-9.83 s, 57 frames): She and the rival owner next door each dig an ice cave, fighting for the same tourists.
The foot of the glacier, mid-morning. Camera glides sideways left to right along the ice front, from her cave to his.
Left: the owner swings a pickaxe into the side of her round cave mouth, ice chips flying out of it. Right: the rival swings his
own pickaxe at his cave mouth just as hard, glaring across at her. Between them tourists on the gravel road turn their heads
from one cave to the other after every hit (the strikes alternate like a duel).
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q1 as K
import bpy
from mathutils import Vector, Matrix, Euler
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 57; KEYF = dict(a=1, b=29, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(forest=False, near_trees=False)
import kit_q3 as K3                      # q3's shared cave work-arounds (same tunnel look in every shot)
for cn in ('her_cave', 'his_cave'):
    K3.cave_trough(H[cn], cn + '_trough')     # (no entrance_shell: seen from outside it pokes out above the arch as a dark band)
K.smooth_cut_normals(); K.tame_ice_glint()
W.gravel_road([(0, -22.5), (0, -12), (0, -3.9)], width=4.2, name='road_q1')     # the road runs on up to the ice front between the caves
T.anim_setup(FRAMES)
bpy.context.view_layer.update()

IMP_H = [4, 12, 21, 30, 39, 48]          # her hits
IMP_R = [8, 17, 26, 34, 47, 56]          # his hits, each answering hers (a duel)

# ---------------------------------------------------------------- the two diggers, placed so the pick lands on the cave wall
def rot_mat(rot_z, lean_deg): return Euler((math.radians(lean_deg), 0, rot_z)).to_matrix()

def place_digger(t, cx, F, far, y_c=5.1):
    """Inside the tunnel, 3 m in past the timber frame, at the side wall the pick bites into (ray cast on the shell)."""
    rz = T.rot_to(F); tip = K.tip_local(t, far, 1.0); R = rot_mat(rz, 8.0)
    z0 = K.floor_z(cx + 1.6 * F.x, y_c - 0.6)
    hit = K.ray_hit((cx, y_c, z0 + (R @ tip).z), (F.x, F.y, 0), ('her_cave_shell', 'his_cave_shell'))
    xy = Vector((hit.x, hit.y, 0)) - Vector(((R @ tip).x, (R @ tip).y, 0)) + Vector((F.x, F.y, 0)) * 0.06
    z = K.floor_z(xy.x, xy.y)
    return Vector((xy.x, xy.y, z)), rz, hit

o = W.owner(); T.neck_rig(o)
rv = W.rival(); T.neck_rig(rv)
# The timber jambs hide whoever stands behind them, so each digger works the wall on the side the camera sees past the
# jamb: she hacks at the LEFT wall of her tunnel (camera arrives from the right), he at the RIGHT wall of his (camera
# arrives from the left) and glares back over his shoulder at her. Bodies near side-on to the camera (the swing reads
# in profile), heads turned to camera on the wind-up.
FH = Vector((-1.0, -math.tan(math.radians(15)), 0)).normalized()
FR = Vector((1.0, -math.tan(math.radians(15)), 0)).normalized()
FAR_H, FAR_R = -1, +1                 # the shoulder away from the camera (wind-up side): her right, his left
PH, RZH, HITH = place_digger(o, W.HER_CAVE_X, FH, FAR_H)
PR, RZR, HITR = place_digger(rv, W.HIS_CAVE_X, FR, FAR_R)
print('her', PH, 'hit', HITH, ' his', PR, 'hit', HITR)
pk_h = K.pickaxe('pick_her'); pk_h.parent = o.root
pk_r = K.pickaxe('pick_his'); pk_r.parent = rv.root

PREV = {}
def act_digger(t, pk, P, rz, far, imps, f, turn_sign):
    sv = K.swing_s(f, imps); lean = -3.0 + 11.0 * sv
    t.root.location = P; t.root.rotation_euler = (math.radians(lean), 0, rz)
    M = K.pose_dig(t, sv, far, lean)
    prev = PREV.get(pk.name); pk.location = M.translation
    pk.rotation_euler = M.to_euler('XYZ', prev) if prev is not None else M.to_euler('XYZ'); PREV[pk.name] = pk.rotation_euler.copy()
    pk.keyframe_insert('location', frame=f); pk.keyframe_insert('rotation_euler', frame=f)
    t.expr('squint' if f in imps else 'angry')
    w = max(0.0, 1.0 - sv)                                   # wound up: head turns to camera, glaring sideways at the other
    T.look(t, 0.1 * turn_sign * w, -0.04 * sv)
    t.key(f); T.key_head(t, f, back=-12 * sv + 3 * w, turn=turn_sign * (16 + 20 * w), side=-turn_sign * 4 * w)
    return sv

def chips_for(t, P, rz, far, imps, name, F):
    tip = K.tip_local(t, far, 1.0); R = rot_mat(rz, 8.0); tw = P + R @ tip
    out = (-F + Vector((0, -0.9, 0))).normalized()
    for k, fi in enumerate(imps):
        K.chip_burst(f'{name}{k}', fi, tw - F * 0.05, out, n=11, seed=fi * 7 + k, life=10, ground=K.floor_z)
        K.dust_puff(f'{name}{k}', fi, tw - F * 0.08, out, n=5, seed=fi)

chips_for(o, PH, RZH, FAR_H, IMP_H, 'chipH', FH)
chips_for(rv, PR, RZR, FAR_R, IMP_R, 'chipR', FR)

# ---------------------------------------------------------------- tourists on the road between the caves
TOUR = [(0, (-1.3, -4.75), -8), (1, (-0.42, -4.45), 4), (2, (0.5, -4.85), -3), (3, (1.38, -4.5), 9)]
tours = []
for i, (x, y), rdeg in TOUR:
    tt = K.fix_hat(W.tourist(i)); T.neck_rig(tt); tours.append((tt, Vector((x, y, K.floor_z(x, y))), math.radians(rdeg)))
MOODS = ['worried', 'smile', 'neutral', 'worried']

def watch_target(f, delay):
    """+1 = look at his cave (their left, +X), -1 = at hers; switches right after each hit, eased over 2 frames."""
    ev = sorted([(fi, -1) for fi in IMP_H] + [(fi, +1) for fi in IMP_R])
    cur, t0 = -1, -99
    for fi, d in ev:
        if fi + delay <= f: cur, t0 = d, fi + delay
    prev = -cur
    u = min(1.0, (f - t0) / 2.0) if t0 > -99 else 1.0
    return prev + (cur - prev) * T.ease(u)

# ---------------------------------------------------------------- keys
for f in range(1, FRAMES + 1):
    act_digger(o, pk_h, PH, RZH, FAR_H, IMP_H, f, +1)
    act_digger(rv, pk_r, PR, RZR, FAR_R, IMP_R, f, -1)
    for k, (tt, P, rz) in enumerate(tours):
        w = watch_target(f, k % 2)
        tt.place(P, rz + w * math.radians(6)); tt.root.rotation_euler = (0, w * math.radians(2), rz + w * math.radians(6))
        legL, legR = T.stand_legs_spread(tt, 0.03 + 0.01 * k)
        armL = armR = None
        if k == 3: armL, armR = T.hand_on_hip(tt, 'L'), T.hand_on_hip(tt, 'R')
        T.pose_true(tt, armL=armL, armR=armR, legL=legL, legR=legR)
        tt.expr(MOODS[k]); T.look(tt, 0.16 * w, 0.02)
        tt.key(f); T.key_head(tt, f, back=2, turn=w * (30 + 3 * k), side=-w * 3)

# ---------------------------------------------------------------- light + camera (sideways glide, her cave -> tourists -> his cave)
keys = [T.key_light(P + Vector((0, 0, 1.0)), (0.2, -1.0, 0.55), dist=16, size=10, energy=1800) for P in (PH, PR)]
keys.append(T.key_light(Vector((0, -4.6, 1.2)), (0.25, -1.0, 0.6), dist=16, size=10, energy=1500))
for kl in keys: kl.visible_glossy = False          # no white key-light blob mirrored in the glossy bare ice
def mid_look(P, hit, up):     # frame the digger AND the spot the pick bites (chips fly from there)
    m = P.lerp(Vector((hit.x, hit.y, P.z)), 0.42); return m + Vector((0, 0, up))
CH = mid_look(PH, HITH, 1.0); CR = mid_look(PR, HITR, 1.15)
CT = Vector((0.05, -4.7, K.floor_z(0.05, -4.7) + 1.55))
X0 = 15.7
def smoother(u): u = max(0.0, min(1.0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def blend(f, a, b): return smoother((f - a) / float(b - a))
cam, tgt, fo = T.cam_rig(Vector((-X0, -5.0, 2.5)), CH, lens=36, fstop=3.2)
for f in range(1, FRAMES + 1):
    l = (f - 1) / (FRAMES - 1)
    x = -X0 + 2 * X0 * (0.1 * l + 0.9 * smoother(l))
    # quick pans between the three beats (her hit -> tourists -> his hit); the camera backs off and widens while it looks
    # at the tourists, so a pan never stares into the white fleece from close up
    wh = 1 - blend(f, 10, 17); wr = blend(f, 40, 47); wt = 1 - wh - wr
    tr = min(1.0, 4 * wh * wt + 4 * wt * wr)          # 1 in the middle of a pan
    y = -6.6 - 4.4 * max(wt, tr)
    loc = Vector((x, y, K.floor_z(x, y) + 1.8 - 0.45 * wt + 0.5 * tr))
    look = CH * wh + CT * wt + CR * wr
    look.z -= 0.6 * tr
    # mid-pan the frame glides along the blanketed ice front: go wide and focus on whatever the lens actually sees
    hit = K.ray_hit(loc, look - loc, ('Fleece', 'Glacier', 'Terrain', 'her_cave', 'his_cave', 'road', 'sb'))
    foc = look if (hit is None or tr < 0.05) else look.lerp(hit, tr)
    T.cam_key_rig(cam, tgt, f, loc, look, lens=(62 - 28 * wt) * (1 - 0.5 * tr), fo=fo, focus=foc)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '02'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
