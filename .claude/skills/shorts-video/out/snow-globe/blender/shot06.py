"""SHOT 06 (23.61-28.72 s, F61): On day two, the whole town slid sideways. Houses rolled like dice.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
THE GLOBE TILTS ~70 deg about X (south side drops), f8-40 eased with an overshoot + wobble, rumbling all shot. The camera rides
WITH the town (its position is fixed in town space) but stays LEVEL WITH THE WORLD, looking along the tilt axis: the whole town
rolls over in frame like a horizon. People slide downhill: me and a townie catch lampposts and hang there, stretched, screaming;
another townie slides right past and away. Houses slide on their ropes (ropes stretch), the Christmas tree rocks, gifts slide off.
"Houses rolled" f41-61: two houses' ropes SNAP and they tumble end over end like dice down to the glass edge; the camera cranes
up + around to follow house1 down the slope."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 61; KEYF = dict(a=1, b=30, c=52)
rad = math.radians
F_SNAP, F_ROLL = 41, 48

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']; O = bpy.data.objects

# ---------------------------------------------------------------- the tilt (south side drops), rumble on top
TILT = [(1, 0.0), (8, 1.5), (18, 22.0), (28, 58.0), (35, 75.0), (41, 66.5), (47, 71.5), (54, 69.3), (61, 70.0)]
def gstate(f):
    th = K.interp(TILT, f); r = 0.35 + 0.25 * min(1, f / 10.0)
    jx = r * math.sin(f * 2.1) * 0.8; jy = r * math.sin(f * 1.7 + 1.0) * 0.6
    return ((0.12 * math.sin(f * 2.6), 0.1 * math.cos(f * 2.2), W.CZ + 0.08 * math.sin(f * 3.1)), (th + jx, jy, 0.25 * math.sin(f * 1.3)))
G = K.Globe(gstate)
def theta(f): return K.interp(TILT, f)

# ---------------------------------------------------------------- houses: stakes stay in the ground, houses slide + lean, two tumble
for ho, inf in W.H['houses']: K.free_stakes(ho)
for o in list(O):                                   # pines off the two tumble paths (radial at -54 and -126 deg)
    if o.name.startswith('pine') and o.parent == t:
        a = math.degrees(math.atan2(o.location.y, o.location.x)); r = math.hypot(o.location.x, o.location.y)
        for c0 in (-54, -126):
            if r > 24 and abs(a - c0) < 13:
                a2 = rad(c0 + (13 if a >= c0 else -13)); o.location.x, o.location.y = r * math.cos(a2), r * math.sin(a2); print('moved', o.name)
TUMBLERS = {1: None, 9: None}
rr = random.Random(4)
for i, (ho, inf) in enumerate(W.H['houses']):
    if i in TUMBLERS: continue
    p0 = ho.location.copy(); rz = ho.rotation_euler.z; k = 0.35 + 0.65 * rr.random()
    A.key_obj(ho, 1, loc=tuple(p0)); A.key_obj(ho, 14, loc=tuple(p0))
    for f, sl in ((26, 0.7), (34, 1.25), (40, 1.05), (50, 1.2), (61, 1.15)):
        ho.location = p0 + Vector((0, -sl * k, 0.15 * k * (f < 40))); ho.rotation_euler = (rad(-3 * k * sl), 0, rz)
        ho.keyframe_insert('location', frame=f); ho.keyframe_insert('rotation_euler', frame=f)
paths = {}
for i, ph in ((1, [(1, 0.0), (F_SNAP, 0.0), (F_SNAP + 2, 0.12), (F_ROLL, 1.0), (F_ROLL + 1, 1.0), (55, 1.62), (58, 1.5), (61, 1.55)]),
                     (9, [(1, 0.0), (F_SNAP + 1, 0.0), (F_SNAP + 3, 0.15), (F_ROLL + 2, 1.0), (F_ROLL + 3, 1.02), (57, 1.6), (61, 1.52)])):
    ho, inf = W.H['houses'][i]
    p0 = ho.location.copy(); rz = inf['a'] - 90
    Me = B.mat('Earth', '#4a3426', rough=0.95)               # torn-up ground under the house (shows when it rolls)
    B.rbox(f'house{i}_earth', (inf['w'] + 0.3, inf['d'] + 0.3, 0.5), (0, inf['d'] / 2, -0.24), Me, ho, 0.12)
    rq = random.Random(i)
    for j in range(7):
        B.rbox(f'house{i}_clod{j}', (rq.uniform(0.5, 1.2),) * 2 + (0.35,), (rq.uniform(-4, 4), rq.uniform(0.5, 7.5), -0.52),
               W.snow_white() if j % 2 else Me, ho, 0.12)
    paths[i] = K.tumble(ho, 1, FRAMES, p0, rz, inf['d'], 5.0, 2, hop=0.6, phi_keys=ph)
    for rp in K.ropes(ho):                      # ropes SNAP: hidden on the snap frame
        B.show(rp, 1, True); B.show(rp, F_SNAP + (0 if i == 1 else 1), False)
    for k in range(4):                          # rope stubs flick out of the stakes
        st = O[f'house{i}_rs{k}']
        stub = T.cyl(f'house{i}_stub{k}', 0.05, 0.05, 1.2, (0, 0, 0.6), O[f'house{i}_rope{k}'].data.materials[0], seg=6); stub.parent = st
        stub.rotation_euler = (rad(70), 0, rad(90 * k + 30)); B.show(stub, 1, False); B.show(stub, F_SNAP, True)
        A.key_obj(stub, F_SNAP, rot=(70, 0, 90 * k + 30)); A.key_obj(stub, F_SNAP + 2, rot=(-20, 0, 90 * k + 30)); A.key_obj(stub, F_SNAP + 5, rot=(15, 0, 90 * k + 30))
        A.key_obj(stub, F_SNAP + 9, rot=(5, 0, 90 * k + 30))
# Christmas tree rocks, gifts slide off downhill and tumble
xt = W.H['xtree']
for f, a in ((1, 0), (12, 0), (20, 6), (26, 11), (31, 4), (36, 13), (42, 8), (50, 11), (61, 9.5)):
    xt.rotation_euler = (rad(a), rad(2 * math.sin(f)), 0); xt.keyframe_insert('rotation_euler', frame=f)
for k in range(7):
    g = O[f'XTree_gift{k}']; p0 = g.location.copy(); r = random.Random(60 + k); d = r.uniform(3, 9); f0 = r.randint(16, 26)
    A.key_obj(g, 1, loc=tuple(p0)); A.key_obj(g, f0, loc=tuple(p0), rot=(0, 0, math.degrees(g.rotation_euler.z)))
    A.key_obj(g, f0 + 12, loc=(p0.x + r.uniform(-1, 1), p0.y - d, p0.z + 0.2), rot=(r.uniform(-200, 200), r.uniform(-90, 90), 0))
    A.key_obj(g, FRAMES, loc=(p0.x + r.uniform(-1.5, 1.5), p0.y - d * 1.6, p0.z), rot=(r.uniform(-360, 360), r.uniform(-180, 180), 0))

# ---------------------------------------------------------------- people: slide downhill, catch lampposts, hang on
LAMP_A = Vector((13.6 * math.cos(rad(-15)), 13.6 * math.sin(rad(-15)), 0))     # nearest the camera (me)
LAMP_B = Vector((13.6 * math.cos(rad(15)), 13.6 * math.sin(rad(15)), 0))       # townie A
FWD = Vector((1, 0, 0))                                                         # faces toward the camera (east)
def up_dir(psi): return Vector((0, math.sin(rad(psi)), math.cos(rad(psi))))
HANG = dict(la=(174, 6), ra=(174, 6), le=8, re=8, ll=(6, 6), rl=(-6, 6), lk=8, rk=14, head=(-18, 0, 0))
def hang_seq(c, lamp, f_grip, zg, exprs, swing=1.0, ph=0.0):
    pinv = Matrix.Identity(4)
    grip = lamp + Vector((0, 0, zg))
    for f in list(range(f_grip, FRAMES + 1, 2)) + ([FRAMES] if (FRAMES - f_grip) % 2 else []):
        th = theta(f); psi = max(th, 0.0); sw = swing * math.sin(f * 0.9 + ph)
        pose = dict(HANG, ll=(8 + 14 * sw, 8), rl=(-6 - 14 * sw, 8), lk=10 + 8 * abs(sw), rk=14, head=(-18, 12 * sw, 0), body=(0, 0, 6 * sw))
        for _ in range(30):
            K.hang_key(c, f, grip, up_dir(psi), FWD, pose)
            if K.lowest(c, pinv) >= 0.06 or psi >= 88: break
            psi += 3
        if f in exprs: c.face(f, exprs[f])

me = W.me(); me.root.parent = t
ta = W.townie(5, 'tA'); ta.root.parent = t
tb = W.townie(3, 'tB'); tb.root.parent = t
s.frame_set(1)
# me: stands by the lamp, wobbles, slips at f13, slides past the post, catches it at f22
P_me = Vector((12.4, 1.6, 0))
A.plant(me, 1, tuple(P_me), 95, 'stand', 'worried', head=(-6, 10, 0))
A.plant(me, 6, tuple(P_me), 95, 'stand', None, la=(30, 40), ra=(30, 40), le=30, re=30, ll=(-8, 10), rl=(8, 10), head=(-8, -14, 0), body=(0, 0, 5))
A.plant(me, 10, tuple(P_me + Vector((0, -0.3, 0))), 95, 'panic_a', 'shock', body=(-10, 0, -8))
for f, y, psi, pose, ex in ((13, 0.6, 18, 'panic_b', 'scream'), (16, -0.8, 30, 'panic_a', None), (19, -2.6, 42, 'scream', None)):
    K.slide_key(me, f, (LAMP_A.x - 0.6 + 0.1 * (f - 13), y), up_dir(psi), FWD + Vector((0, 0.3, 0)), dict(B.POSES[pose]), ex)
hang_seq(me, LAMP_A, 22, 1.25, {22: 'scream', 30: 'open', 40: 'scream', 50: 'open', 56: 'scream'}, 1.0, 0.0)
# townie A: same, on the other lamp, a bit later
P_a = Vector((11.6, 6.6, 0))
A.plant(ta, 1, tuple(P_a), 70, 'idle', 'flat', head=(0, 20, 0))
A.plant(ta, 8, tuple(P_a), 70, 'stand', 'worried', la=(40, 30), ra=(40, 30), le=40, re=40, head=(-10, -10, 0))
for f, y, psi, pose, ex in ((14, 5.8, 15, 'panic_b', 'scream'), (18, 4.9, 26, 'panic_a', None), (22, 4.1, 40, 'scream', None)):
    K.slide_key(ta, f, (LAMP_B.x - 0.8, y), up_dir(psi), FWD, dict(B.POSES[pose]), ex)
hang_seq(ta, LAMP_B, 25, 1.1, {25: 'scream', 36: 'open', 47: 'scream'}, 1.2, 1.5)
# townie B: nothing to grab, slides past screaming, out of frame downhill
P_b = Vector((8.0, 3.0, 0))
A.plant(tb, 1, tuple(P_b), 110, 'stand', 'smile', head=(0, -10, 0))
A.plant(tb, 9, tuple(P_b), 110, 'stand', 'worried', la=(30, 30), ra=(30, 30), le=30, re=30, head=(-14, 10, 0))
for k, f in enumerate(range(13, FRAMES + 1, 3)):
    tt = (f - 13) / 30.0; y = 3.0 - 34.0 * min(1.0, tt) ** 1.6; psi = min(80, 20 + 60 * min(1, tt * 1.5))
    K.slide_key(tb, f, (8.0 + 1.5 * math.sin(k * 0.8), y), up_dir(psi) * -1 if False else up_dir(-psi * 0.6),
                Vector((0.6, 0.8, 0)), dict(B.POSES['panic_a' if k % 2 else 'panic_b'], body=(-30, 0, 0)), 'scream' if k % 2 == 0 else 'open')

T.anim_setup(FRAMES)
G.key(1, FRAMES)
W.snow(n=16000, size=(0.05, 0.11))
W.snow('SnowNear', n=700, size=(0.025, 0.055), half=7.0, centre=(13.0, -1.0, 14 + 3.0), seed=9)
W.snow_fall(1, FRAMES, speed=lambda f: 1.2 + 2.0 * min(1, f / 30.0), swirl=lambda f: 2.5 + 3.0 * min(1, f / 25.0))

# ---------------------------------------------------------------- camera: rides with the town, level with the world, looks along the
# tilt axis (the town rolls over in frame); then cranes up + round to follow house1 tumbling to the glass
def house_c(f):
    pos, R = paths[1][f]; return pos + R.to_3x3() @ Vector((0, 4.0, 2.5))
PL = [(1, (22.4, -0.8, 5.0)), (22, (20.2, -0.9, 4.8)), (29, (20.0, -1.4, 5.4)), (50, (15.0, -13.0, 15.0)), (FRAMES, (16.0, -20.0, 16.5))]
LL = [(1, (0.0, 2.6, 3.4)), (22, (6.0, -0.6, 2.4)), (34, (8.0, -2.2, 2.0))]
cam = B.cam((25, -0.6, 6), (0, -1, 4), lens=18, focus=12, fstop=5.6)
for f in list(range(1, FRAMES + 1, 2)) + [FRAMES]:
    pl = Vector(K.interp(PL, f))
    if f <= 32: ll = Vector(K.interp(LL, f))
    else:
        u = K.smooth((f - 32) / 16.0); ll = Vector(LL[-1][1]).lerp(house_c(max(f, F_SNAP)), u)
    lens = K.interp([(1, 20), (38, 21), (50, 22), (FRAMES, 23)], f)
    pw, lw = G.w(f, pl), G.w(f, ll)
    foc = (G.w(f, LAMP_A + Vector((0, -1, 1))) - pw).length if f < 44 else (lw - pw).length
    K.cam_key_up(cam, f, pw, lw, (0, 0, 1), 0.0, lens=lens, focus=foc, fstop=5.6)
W.face_light((22.0, -31.0, 2.0), (16.0, -18.0, 16.0), 1600, 8.0, (1.0, 0.85, 0.7), 'TumbleKey').parent = t
W.face_light((13.0, -4.0, 1.0), (19.0, -1.0, 4.0), 260, 3.0, (1.0, 0.85, 0.7), 'HangKey').parent = t
B.finish()
B.shake(cam, 6, FRAMES, amp=0.006, freq=5, seed=4)
B.shake(cam, F_ROLL - 1, F_ROLL + 3, amp=0.014, freq=8, seed=5)
B.shake(cam, 54, 58, amp=0.012, freq=8, seed=6)
for f in (1, 30, 52):
    s.frame_set(f); print('frame', f)
    K.visible(s, cam, [('me', me.pelvis.matrix_world.translation), ('tA', ta.pelvis.matrix_world.translation), ('tB', tb.pelvis.matrix_world.translation),
                       ('house1', G.w(f, house_c(max(f, 1)))), ('tower top', G.w(f, (0, 0, 31)))])
roots = [h for h, _ in W.H['houses']] + [o for o in O if o.name.startswith('pine') and o.parent == t and '_' not in o.name]
roots += [o for o in O if o.name.startswith('lamp') and o.parent == t and '_' not in o.name]
K.hide_unseen(s, cam, roots, range(1, FRAMES + 1, 2))
K.haze_not_lights()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
