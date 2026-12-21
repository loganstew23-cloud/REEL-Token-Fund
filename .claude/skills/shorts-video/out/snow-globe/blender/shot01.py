"""SHOT 01 (0.00-5.52 s, F66): In this town, once a year, the whole world shakes. And then it snows.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
HOOK. f1 is already chaos: the globe jitters, every house hops on its ropes, the tree rocks, gifts + townies fly, the snow
blasts UP. Me bounces once (f6) and is flung up past the camera (f10-22), tumbling a full flip, hanging in the 'liquid'.
Camera: low at the plaza edge, orbits me 200 deg while rising, dives, and barrel-rolls 384 deg (f1-40) -> f40 = the approved
look (camera (1.5,-22.9,6.4) -> (-2,4,11), 16 mm, roll -24). f50 'and then' SLAM: houses land with a squash, me lands on my
back in a snow bank south of the tree, a gift lands on my chest (f52), the shake stops dead. f54-66 the snow drifts down
gently; I sit up, unbothered ('flat'); the camera cranes up + back over the plaza: tree lights, tower, the curved glass sky."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 66; KEYF = dict(a=1, b=40, c=62)
rad = math.radians
F_FLING, F_LOOK, F_SLAM, F_GIFT, F_SIT = 8, 40, 50, 52, 56

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']

# ---------------------------------------------------------------- the shake: globe jitter, houses hop on taut ropes, tree rocks
def env(f):                       # calmer around the look frame so f40 reads, then one last big burst before the slam
    if f <= 32: return 1.0
    if f <= 37: return 1.0 - 0.17 * (f - 32)
    if f <= 42: return 0.1
    return min(1.0, 0.1 + 0.2 * (f - 42))
K.globe_shake(1, 48, amp=0.55, rot=1.7, step=2, env=env, slam=F_SLAM)
for k, (ho, inf) in enumerate(W.H['houses']):
    K.free_stakes(ho)
    K.hop_house(ho, k, 1, F_SLAM + (k % 3) * 0.5, 1.0, 3.0, seed=4)
K.rock_tree(1, 47, F_SLAM)
# gifts under the tree fly (f40 = the look's offsets), then rain back down scattered
for k in range(7):
    g = bpy.data.objects[f'XTree_gift{k}']; L0 = g.location.copy(); R0 = g.rotation_euler.copy(); rr = __import__('random').Random(k)
    look = L0 + Vector(((k % 3 - 1) * 2.5, 2.0, 2.5 + k * 1.1))
    for f, P, rot in ((1, L0 + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.5, 2.5))), (k, 0.5, k * 0.3)),
                      (12, L0 + Vector((rr.uniform(-2, 2), rr.uniform(-1, 2), rr.uniform(3, 6))), (k + 2, 1.5, k)),
                      (26, L0 + Vector((rr.uniform(-2, 2), rr.uniform(0, 2), rr.uniform(4, 8))), (k + 4, 2.4, k + 1)),
                      (F_LOOK, look, (k * 0.7 + 6.28, k * 0.4 + 3.14, k)),
                      (F_SLAM - 1 + k % 3, Vector((L0.x + rr.uniform(-1.5, 1.5), L0.y + rr.uniform(-1.5, 1.5), L0.z)), (12.56, 6.28, R0.z + rr.uniform(-1, 1)))):
        g.location = P; g.rotation_euler = rot; g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
    K.CONTACT.append((g, F_SLAM - 1 + k % 3))

# ---------------------------------------------------------------- ME: bounce, flung up past the camera, tumble, hang, slam, sit up
c = W.me(); c.root.parent = t; U = c.U
ME = Vector((0.6, -19.6, 0.04)); LIFT = 5.4; LOOKP = ME + Vector((0, 0, 2 * U + LIFT))
LAND = Vector((-2.0, -17.5, 0.0)); RZL = 8.0                       # lands on his back, head toward the tree (+Y)
LIE = Vector((LAND.x, LAND.y, 0.5 * U + 0.02)); SITP = K.ground_P(c, LAND.x, LAND.y, 0.0)
FLAIL_A = dict(la=(150, 40), ra=(120, 70), le=30, re=50, ll=(40, 20), rl=(-25, 15), lk=70, rk=20)
FLAIL_B = dict(la=(110, 80), ra=(160, 30), le=50, re=20, ll=(-20, 15), rl=(45, 20), lk=20, rk=75)
K.fly(c, 1, (1.6, -15.6, 2.2), (18, 12, 215), 'stand', 'scream', la=(100, 115), ra=(115, 100), le=35, re=25, ll=(40, 20), rl=(-25, 15), lk=70, rk=20, head=(12, 8, 0))
K.fly(c, 3, (1.45, -16.0, 2.7), (6, 8, 212), 'stand', None, **FLAIL_B, head=(0, -10, 0))
A.plant(c, 6, (1.25, -16.6, 0.0), 205, 'stand', 'open', ll=(30, 10), rl=(-10, 10), lk=70, rk=60, body=(18, 0, 0),
        la=(60, 60), ra=(60, 60), le=30, re=30, head=(-10, 0, 0))                      # lands from the bounce, knees bent
A.plant(c, 7, (1.25, -16.6, 0.0), 205, 'stand', None, ll=(45, 10), rl=(5, 10), lk=95, rk=85, body=(28, 0, 0),
        la=(30, 70), ra=(30, 70), le=40, re=40, head=(-5, 0, 0))                       # squash
K.fly(c, 9, (1.15, -17.0, 2.6), (8, -6, 200), 'stand', 'scream', la=(170, 25), ra=(165, 30), le=10, re=10, ll=(10, 8), rl=(-10, 8), lk=10, rk=15, head=(-30, 0, 0))
K.fly(c, 12, (1.05, -17.5, 5.0), (-40, -10, 170), 'stand', None, **FLAIL_A, head=(-25, 0, 0))
K.fly(c, 15, (1.0, -17.9, 7.2), (-110, -14, 140), 'stand', None, **FLAIL_B, head=(-10, 20, 0))
K.fly(c, 18, (0.9, -18.3, 8.8), (-185, -6, 110), 'stand', 'open', **FLAIL_A, head=(-10, 0, 10))
K.fly(c, 22, (0.85, -18.7, 9.9), (-250, 4, 85), 'stand', None, **FLAIL_B, head=(0, -15, 0))
K.fly(c, 26, (0.8, -19.0, 9.6), (-300, 8, 60), 'stand', 'scream', **FLAIL_A, head=(-15, 10, 0))
K.fly(c, 30, (0.75, -19.2, 8.6), (-335, 10, 40), 'stand', None, **FLAIL_B, head=(-10, 0, 0))
K.fly(c, 35, (0.66, -19.45, 7.0), (-352, 4, 25), 'stand', 'open', la=(50, 115), ra=(70, 130), le=30, re=25, ll=(30, 20), rl=(-15, 10), lk=55, rk=30, head=(-6, -4, 8), body=(-12, 4, -10))
LOOKPOSE = dict(la=(40, 120, 0), ra=(70, 135, 0), le=35, re=20, ll=(35, 20), rl=(-20, 10), lk=60, rk=25, head=(-4, -6, 10), body=(-16, 6, -14))
K.fly(c, F_LOOK, LOOKP, (-360, 0, 18), 'stand', 'open', **LOOKPOSE)                       # == the approved look
K.fly(c, 44, (0.0, -18.8, 4.6), (-372, 8, 16), 'stand', 'scream', la=(150, 60), ra=(140, 70), le=40, re=40, ll=(40, 20), rl=(10, 20), lk=50, rk=40, head=(-25, 0, 0), body=(-20, 0, 0))
K.fly(c, 47, (-1.2, -18.0, 2.4), (-410, 6, 12), 'stand', None, la=(160, 50), ra=(160, 50), le=20, re=20, ll=(30, 15), rl=(20, 15), lk=30, rk=30, head=(-30, 0, 0))
LIEPOSE = dict(la=(20, 75), ra=(20, 75), le=20, re=20, ll=(12, 18), rl=(8, 18), lk=10, rk=10)
K.fly(c, F_SLAM, LIE, (-450, 0, RZL), 'stand', 'shock', **LIEPOSE, head=(8, 0, 0))
K.fly(c, F_SLAM + 1, LIE + Vector((0, 0, 0.06)), (-450, 0, RZL), 'stand', None, **dict(LIEPOSE, la=(30, 60), ra=(30, 60), lk=30, rk=25, ll=(30, 18), rl=(24, 18)), head=(-6, 0, 0))
K.fly(c, F_GIFT, LIE, (-450, 0, RZL), 'stand', 'scream', **dict(LIEPOSE, la=(45, 30), ra=(45, 30), le=60, re=60, ll=(40, 10), rl=(35, 10), lk=60, rk=55), head=(22, 0, 0))   # oof (gift)
K.fly(c, F_GIFT + 2, LIE, (-450, 0, RZL), 'stand', 'flat', **dict(LIEPOSE, la=(50, 25), ra=(50, 25), le=70, re=70), head=(12, 0, 0))
K.fly(c, F_SIT - 1, LIE + Vector((0, 0, 0.0)), (-430, 0, RZL), 'stand', None, **K.sit_ground(ll=(20, 8), rl=(20, 8), la=(30, 20), ra=(30, 20), le=60, re=60), head=(10, 0, 0))
K.fly(c, F_SIT + 1, SITP, (-366, 0, RZL), 'stand', 'flat', **K.sit_ground(ll=(84, 8), rl=(84, 8), la=(40, 12), ra=(40, 12), le=55, re=55), head=(-4, 0, 0))
K.fly(c, F_SIT + 3, SITP, (-360, 0, RZL), 'stand', None, **K.sit_ground(la=(42, 12), ra=(42, 12), le=60, re=60), head=(-2, 4, 0))
K.fly(c, 61, SITP, (-360, 0, RZL), 'stand', 'meh', **K.sit_ground(la=(42, 12), ra=(42, 12), le=60, re=60), head=(-14, -10, 6))   # glances up at the snow
K.fly(c, FRAMES, SITP, (-360, 0, RZL), 'stand', 'flat', **K.sit_ground(la=(40, 12), ra=(40, 12), le=60, re=60), head=(-6, 6, -3))
c.face(14, 'scream'); c.face(30, 'scream'); c.face(36, 'open')

# the snow bank under his head + the gift that lands on his chest, then slides into his lap
bank = K.snow_bank('SnowBank', (LAND.x - 0.2, LAND.y + 1.45, 0.0), 1.25, 1.0, 0.55)
K.snow_bank('SnowBank2', (LAND.x - 1.25, LAND.y + 0.6, 0.0), 0.8, 0.7, 0.35)
gb = K.gift('ChestGift', 0.42, '#2fa35a', '#e8e8f0', t)
s.frame_set(F_GIFT); bpy.context.view_layer.update()
up = (c.pelvis.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
CH = c.torso.matrix_world.translation + up * (0.5 * U + 0.16)
s.frame_set(F_SIT + 3); bpy.context.view_layer.update()
LAP = c.pelvis.matrix_world.translation + Vector((0, -0.42, 0.42 * U + 0.17))
for f, P, rot in ((1, Vector((-2.5, -9.0, 3.0)), (0.3, 0.2, 0)), (14, Vector((-1.8, -11.0, 8.0)), (2.0, 1.0, 1)),
                  (F_LOOK, Vector((-1.2, -12.0, 9.0)), (4.0, 2.4, 2)), (46, CH + Vector((0.2, 0.3, 4.5)), (6.0, 3.6, 2.6)),
                  (F_GIFT, CH, (6.28, 6.28, 0.15)), (F_GIFT + 1.5, CH + Vector((0, 0, 0.14)), (6.4, 6.28, 0.2)),
                  (F_GIFT + 3, CH, (6.28, 6.28, 0.15)), (F_SIT + 1, CH + Vector((0, -0.25, 0.15)), (6.0, 6.28, 0.1)),
                  (F_SIT + 3, LAP, (6.28, 6.28, 0.12)), (FRAMES, LAP, (6.28, 6.28, 0.12))):
    gb.location = P; gb.rotation_euler = rot; gb.keyframe_insert('location', frame=f); gb.keyframe_insert('rotation_euler', frame=f)
K.CONTACT.append((gb, F_GIFT))

# ---------------------------------------------------------------- townies flung (look positions at f40), land on their backsides
def townie_fly(i, name, loc, rz, look_lift, look_pose, look_expr, look_body, seed):
    x = W.townie(i, name); x.root.parent = t; r = __import__('random').Random(seed)
    for f in (1, 6, 12, 18, 24, 30, 35):
        x.at(f, (loc[0] + r.uniform(-0.6, 0.6), loc[1] + r.uniform(-0.6, 0.6), 0.04), rz + r.uniform(-40, 40) + f * 3,
             r.choice(['panic_a', 'panic_b', 'scream']), r.choice(['scream', 'open']), lift=r.uniform(1.0, look_lift + 2.0),
             body=(r.uniform(-60, 60), r.uniform(-40, 40), r.uniform(-40, 40)))
    x.at(F_LOOK, loc, rz + 120, look_pose, look_expr, lift=look_lift, body=look_body)
    x.at(46, (loc[0], loc[1], 0.04), rz + 140, 'panic_b', 'scream', lift=look_lift * 0.4, body=(20, 0, 30))
    xs = (loc[0], loc[1], 0.04)
    x.sit_at(xs, rz + 150, 'sit', F_SLAM + 1, 'shock', ll=(90, 15), rl=(90, 15), lk=0, rk=0, la=(40, 60), ra=(40, 60), body=(-20, 0, 0), lift=-0.02)
    x.sit_at(xs, rz + 150, 'sit', F_SLAM + 4, None, ll=(80, 15), rl=(90, 15), lk=10, rk=0, la=(10, 30), ra=(10, 30), body=(-6, 0, 0), head=(0, 20, 0))
    x.sit_at(xs, rz + 150, 'sit', FRAMES, 'worried', ll=(80, 15), rl=(90, 15), lk=10, rk=0, la=(10, 30), ra=(10, 30), body=(-4, 0, 0), head=(-10, -15, 0))
    return x
townie_fly(1, 'tA', (3.5, -12.0, 0.04), 30, 7.5, 'panic_b', 'scream', (40, 0, 25), 1)
townie_fly(3, 'tB', (-9.0, -9.0, 0.04), 110, 2.4, 'scream', 'scream', (-15, 0, 10), 2)
townie_fly(6, 'tC', (-9.5, -2.0, 0.04), 80, 8.5, 'panic_a', 'open', (-30, 0, 40), 3)

# a couple more in the background (seen in the crane)
xD = townie_fly(4, 'tD', (6.5, -9.5, 0.04), 200, 4.0, 'panic_a', 'scream', (10, 20, -30), 4)

# ---------------------------------------------------------------- snow: blasts UP during the shake, then drifts down gently
W.snow(n=18000, size=(0.05, 0.11))
W.snow('SnowNear', n=1300, size=(0.025, 0.05), half=8.0, centre=(1.0, -18.0, 14 + 5.5), seed=9)
T.anim_setup(FRAMES)
def spd(f):
    if f <= 46: return -6.5
    if f <= 53: return -6.5 + (f - 46) / 7 * 7.3
    return 0.8
def swl(f):
    if f <= 46: return 7.0
    if f <= 54: return 7.0 - (f - 46) / 8 * 5.5
    return 1.5
W.snow_fall(1, FRAMES, spd, swl)

# ---------------------------------------------------------------- camera: low orbit + rising barrel roll -> look -> follow the fall -> crane
CAM_L, LOOK_L = Vector((1.5, -22.9, 6.4)), Vector((-2.0, 4.0, 11.0))
rig = K.Rig((-0.5, -12.6, 1.1), (1.5, -15.8, 2.0), lens=16, fstop=4.0)
def mp(f):
    s.frame_set(f); bpy.context.view_layer.update(); return c.pelvis.matrix_world.translation.copy()
def orbit(f, th, R, z, roll, lens, look_dz=0.3):
    p = mp(f); loc = Vector((p.x + R * math.cos(rad(th)), p.y + R * math.sin(rad(th)), z))
    rig.key(f, loc, p + Vector((0, 0, look_dz)), roll, lens, focus=(p - loc).length)
orbit(1, 128, 3.1, 1.5, -18, 16, 0.5)
orbit(4, 115, 4.0, 1.4, -30, 16, 0.6)
orbit(8, 94, 4.6, 2.4, -52, 16)
orbit(11, 70, 3.6, 4.2, -75, 17)
orbit(14, 50, 3.1, 6.2, -112, 18)
orbit(17, 32, 3.0, 7.9, -150, 18)
orbit(20, 15, 3.4, 9.0, -190, 18)
orbit(23, -2, 5.2, 10.4, -228, 16, -0.6)
orbit(26, -20, 5.6, 11.6, -268, 16, -0.8)
orbit(29, -36, 5.4, 11.2, -302, 16, -0.6)
orbit(32, -50, 5.0, 10.0, -332, 16, -0.2)
orbit(36, -64, 4.2, 7.9, -365, 16)
rig.key(F_LOOK, CAM_L, LOOK_L, -384, 16, focus=(LOOKP + Vector((0, 0, 1)) - CAM_L).length)
p = mp(44); rig.key(44, Vector((1.3, -22.2, 5.3)), p + Vector((-0.3, 1.0, 0.4)), -376, 17, focus=p)
p = mp(47); rig.key(47, Vector((0.9, -21.3, 3.6)), p + Vector((0, 0.5, 0)), -365, 18, focus=p)
rig.key(F_SLAM, Vector((0.6, -20.6, 2.7)), LIE + Vector((0, 0.4, 0.2)), -360, 19, focus=LIE)
rig.key(F_SIT, Vector((0.9, -21.0, 3.3)), LIE + Vector((0, 0.6, 0.6)), -360, 20, focus=LIE)
rig.key(61, Vector((0.8, -24.6, 5.4)), Vector((-1.6, -12.0, 2.2)), -360, 20, focus=8.0)
rig.key(FRAMES, Vector((2.4, -27.8, 9.4)), Vector((-0.8, -9.0, 3.8)), -360, 19, focus=11.0)
W.face_light(LOOKP + Vector((0, 0, 1.4)), CAM_L + Vector((-1.0, 0.5, 1.0)), 120, 2.0)
fl2 = W.face_light(SITP + Vector((0, 0, 0.9)), SITP + Vector((0.6, -1.6, 1.6)), 18, 0.8, name='FaceKey2')

B.finish()
K.sharpen_contacts()
B.shake(rig.cam, 1, 48, amp=0.012, freq=5.0, seed=2)
B.shake(rig.cam, F_SLAM - 1, F_SLAM + 4, amp=0.035, freq=7.0, seed=5)
if os.environ.get('CHECK'):
    K.check_cam(rig, 1, FRAMES, [o for o in bpy.data.objects if o.name.startswith(('pine', 'lamp')) and o.parent == t], 2.0)
    for f in (1, 18, 40, 50, 66): print('me', f, tuple(round(v, 2) for v in mp(f)), 'cam', tuple(round(v, 2) for v in K.cam_world(rig, f)))
    if os.environ.get('DRY'): sys.exit()
K.lean(s)
A.render_block(s, mode, KEYF, __file__)
