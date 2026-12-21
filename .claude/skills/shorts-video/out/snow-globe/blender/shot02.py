"""SHOT 02 (5.52-9.58 s, F49): So everyone ties their house down. Even the dog wears a seatbelt.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
Dusk, calm snow. ONE continuous move clockwise along the ring road, panning past the stake pairs between the houses:
f1-6 a townie kneels and ties a knot at a stake (house3/house2); f7-20 DAD hammers house1's stake with a mallet (3 hits,
f10 f14 f18: stake sinks, snow puffs); f15-24 a townie leans back and pulls a rope taut (house1/house0, 'determined', taut on
"down" f20). f26-29 WHIP-PAN lands low on MY HOUSE's porch: the tan dog sits in its red harness, a grey seatbelt from its back
to mom's hand; it wags, looks at the camera (f33), tilts its head (f37); on "seatbelt" (f41) mom clicks the belt into the buckle
on the porch post, then pats the dog (f44-49). Camera ends at dog eye level, slow push."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 49; KEYF = dict(a=1, b=14, c=42)
rad = math.radians
HITS = (10, 14, 18); F_TAUT, F_WHIP0, F_WHIP1, F_DOG, F_TILT, F_CLICK = 20, 26, 29, 33, 37, 41

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']
HO = {k: W.H['houses'][k][0] for k in range(10)}
def hw(k, lx, ly, z=0.0):
    """House-local point -> town/world (at rest)."""
    ho = HO[k]; m = ho.matrix_world if False else None
    a = ho.rotation_euler.z; c_, s_ = math.cos(a), math.sin(a)
    return Vector((ho.location.x + lx * c_ - ly * s_, ho.location.y + lx * s_ + ly * c_, z))
bpy.context.view_layer.update()
def stake(k, i): return bpy.data.objects[f'house{k}_rs{i}']
def stake_top(k, i): return stake(k, i).matrix_world.translation + Vector((0, 0, 0.25))

# ---------------------------------------------------------------- f1-6: townie ties a knot (house2 stake 0, next to house3's)
P1 = stake_top(2, 0)
ta = W.townie(5, 'knotter'); ta.root.parent = t
rA = A.face_to(P1, (0, 0))                               # kneels on the far side, facing the plaza (and the camera)
fwd = Vector((math.sin(rad(rA)), -math.cos(rad(rA)), 0))  # her facing direction
locA = Vector((P1.x, P1.y, 0)) - fwd * 0.62
KNEEL = dict(body=(30, 0, 0), ll=(118, 10), rl=(118, 10), lk=140, rk=140, head=(22, 0, 0))
for f, la, ra, le, re in ((1, (60, -10), (75, -14), 70, 40), (3, (78, -18), (58, -6), 40, 75), (5, (62, -6), (80, -16), 75, 35),
                          (7, (80, -16), (60, -8), 35, 70), (10, (55, 0), (55, 0), 60, 60), (FRAMES, (55, 0), (55, 0), 60, 60)):
    A.plant(ta, f, tuple(locA), rA, 'stand', 'determined' if f == 1 else None, la=la, ra=ra, le=le, re=re, **KNEEL)
ta.face(10, 'smile')
knot = T.sphere('knot', 0.07, P1 + Vector((0, 0, 0.0)), B.mat('Rope', '#b8915a', rough=0.9), (1.2, 1.2, 0.8), seg=10, ring=6); knot.parent = t

# ---------------------------------------------------------------- f7-20: dad hammers house1's stake 0 (3 hits)
SK = stake(1, 0); P2 = stake_top(1, 0)
dad = W.dad(); dad.root.parent = t
r1 = A.face_to(P2, (0, 0)); radial = Vector((P2.x, P2.y, 0)).normalized(); tang = Vector((-radial.y, radial.x, 0))
locD = Vector((P2.x, P2.y, 0)) - tang * 0.8 + radial * 0.15
rD = A.face_to(locD, P2)
mal = K.mallet('mallet'); BT.hold(dad, mal, 'R', (0, 0, -0.86), (rad(-90), 0, 0)); mal.location = (0, -0.2, -0.86 * dad.U)
BENT = dict(body=(42, 0, 0), ll=(54, 10), rl=(30, 10), lk=22, rk=12, la=(70, 20), le=60, head=(18, 0, 0))
def mal_head():
    bpy.context.view_layer.update(); return mal.matrix_world @ Vector((0, 0, -0.26))
# solve the hit arm angle so the mallet head comes down on the stake top, then slide dad so it lands on it in x/y
best = None
for fw in range(-40, 120, 2):
    A.plant(dad, 1, tuple(locD), rD, 'stand', None, ra=(fw, 4), re=8, **BENT); h = mal_head()
    if best is None or abs(h.z - (P2.z + 0.09)) < best[0]: best = (abs(h.z - (P2.z + 0.09)), fw)
HIT_FW = best[1]; A.plant(dad, 1, tuple(locD), rD, 'stand', None, ra=(HIT_FW, 4), re=8, **BENT); h = mal_head()
locD = locD + Vector((P2.x - h.x, P2.y - h.y, 0)); print('dad hit fw', HIT_FW, 'miss z', round(best[0], 3))
UPSW = dict(ra=(165, 8), re=75)
dad.face(1, 'determined')
A.plant(dad, 1, tuple(locD), rD, 'stand', None, **dict(BENT, ra=(120, 8), re=60))
for f in HITS:
    A.plant(dad, f - 2, tuple(locD), rD, 'stand', None, **dict(BENT, body=(30, 0, 0), ll=(42, 10), rl=(18, 10), head=(8, 0, 0), **UPSW))
    A.plant(dad, f, tuple(locD), rD, 'stand', None, **dict(BENT, ra=(HIT_FW, 4), re=8))
    A.plant(dad, f + 1, tuple(locD), rD, 'stand', None, **dict(BENT, ra=(HIT_FW + 8, 4), re=14, body=(44, 0, 0)))
A.plant(dad, 22, tuple(locD), rD, 'stand', 'smile', **dict(BENT, ra=(40, 8), re=30, body=(20, 0, 0), ll=(32, 10), rl=(8, 10), head=(-6, 20, 0)))
A.plant(dad, FRAMES, tuple(locD), rD, 'stand', None, **dict(BENT, ra=(30, 8), re=30, body=(10, 0, 0), ll=(22, 10), rl=(-2, 10), head=(-6, 30, 0)))
z0 = SK.location.z
for k, f in enumerate(HITS):        # the stake sinks a little with every hit; a puff of snow kicks up
    SK.location.z = z0 - 0.07 * k; SK.keyframe_insert('location', frame=f - 0.5 if f > 1 else 1)
    SK.location.z = z0 - 0.07 * (k + 1); SK.keyframe_insert('location', frame=f)
    B.puff(f'hitpuff{k}', P2 + Vector((0, 0, -0.35)), Vector((0, 0, 1)), f, reach=0.5, size=0.09, n=10, life=6, seed=k, spread=1.2)
SK.location.z = z0; SK.keyframe_insert('location', frame=1)

# ---------------------------------------------------------------- f15-24: a townie pulls a rope taut (house1 stake 1)
S3 = stake(1, 1); P3 = stake_top(1, 1)
tb = W.townie(7, 'puller'); tb.root.parent = t
away = (Vector((P3.x, P3.y, 0)) - Vector((HO[1].location.x, HO[1].location.y, 0))).normalized()
locB = Vector((P3.x, P3.y, 0)) + Vector((-0.55, 0.83, 0)) * 1.9
rB = A.face_to(locB, P3)
hand = B.empty('pull_hand', (0, 0, -0.86 * tb.U), tb.el['R'])
W.rope_between('pullrope', S3, hand, 0.035)
for f, pose, over, ex in ((1, 'pull_a', dict(body=(25, 0, 0)), 'flat'), (12, 'pull_a', dict(body=(30, 0, 0)), None),
                          (15, 'pull_a', dict(body=(18, 0, 0)), 'determined'), (17, 'pull_b', dict(body=(-12, 0, 0)), None),
                          (F_TAUT, 'pull_b', dict(body=(-32, 0, 0), head=(-20, 0, 0)), 'strain'), (23, 'pull_b', dict(body=(-26, 0, 0)), None),
                          (26, 'pull_b', dict(body=(-30, 0, 0)), 'smile'), (FRAMES, 'pull_b', dict(body=(-28, 0, 0)), None)):
    lean = over['body'][0]; over = dict(over, ll=(lean + (25 if 'a' in pose else -10), 0), rl=(lean - 15, 0))
    A.plant(tb, f, tuple(locB), rB, pose, ex, **over)

# ---------------------------------------------------------------- the porch: dog in its harness, mom with the belt
MH = W.H['my_house']; post = W.H['porch_post']
dog = W.dog('dog', 1.0); DOG = hw(0, -2.75, -1.55, 0.22); dog['root'].parent = t
dog['root'].location = DOG; dog['root'].rotation_euler = (0, 0, rad(180))          # faces +Y (the plaza, the camera)
recv = B.rbox('BeltBuckle', (0.06, 0.09, 0.14), (-0.13, 0, -0.3), B.mat('Buckle', '#bdc3c7', rough=0.25, metal=0.9), post, 0.02)
B.rbox('BeltBuckleRed', (0.05, 0.02, 0.04), (0, -0.035, 0.02), B.mat('BuckleRed', '#d6303a', rough=0.4), recv, 0.01)
bpy.context.view_layer.update(); RECV = recv.matrix_world.translation.copy()
beltend = B.empty('belt_end', RECV, t)
B.rbox('belt_tongue', (0.05, 0.03, 0.12), (0, 0, 0.0), B.mat('Buckle', '#bdc3c7'), beltend, 0.01)
belt = W.seatbelt('seatbelt', W.H['dog_belt'], beltend)
wag = 0
for f in range(F_WHIP0 - 2, FRAMES + 1, 2):
    hd = (0, 0, 0)
    if f >= F_DOG - 1: hd = (-6, 6, 0)
    if f >= F_TILT - 1: hd = (-8, 8, 22)
    if f >= F_CLICK - 1: hd = (-14, -38, 6)                 # looks up at mom
    if f >= 44: hd = (6 + (6 if (f // 2) % 2 else 0), -20, 4)   # pats: head dips
    K.dog_sit(dog, f, hd, tail=38 if wag % 2 else -38); wag += 1

mom = W.mom(); mom.root.parent = t
locM = hw(0, -3.5, -1.15, 0.22); rM = -90
mh = lambda: mom.hand_world('R')
def mom_key(f, expr=None, **over):
    A.plant(mom, f, tuple(locM), rM, 'stand', expr, **over)
STAND = dict(ra=(45, -12), re=55, la=(10, 8), le=20, head=(18, -20, 0))
mom_key(F_WHIP0 - 2, 'smile', **STAND)
mom_key(F_DOG, None, **dict(STAND, head=(20, -26, 0)))
# bend at the hips (legs straight + vertical: feet stay on the deck) and solve where she stands so the hand meets the buckle
BENDC = dict(body=(15, 0, 0), ll=(15, 4), rl=(15, 4), lk=0, rk=0, head=(16, -14, 0), la=(10, 8), le=20)
mom.root.location = locM; mom.root.rotation_euler = (0, 0, rad(rM)); LOC_C = locM.copy()
# solved once with K.lean_reach(mom, 'R', RECV + (0, 0.03, 0.04)) -> miss 0.06 (hard-coded: the solve takes ~1 min per build)
mc, CLICK = 0.061, dict(head=(-4, -14, 0), la=(10, 8), le=20, body=(30, 0, 0), ll=(30, 4), rl=(30, 4), lk=0, rk=0, ra=(42, -40), re=0)
fw = CLICK['ra'][0]; print('mom click miss', round(mc, 3), 'CLICK', CLICK)
locM = LOC_C
mom_key(F_TILT, 'smile', **dict(CLICK, body=(14, 0, 0), ll=(14, 4), rl=(14, 4), ra=(70, -10), re=40, head=(16, -20, 0)))
mom_key(F_CLICK - 1, None, **dict(CLICK, ra=(fw + 8, CLICK['ra'][1]), re=CLICK['re'] + 10))
mom_key(F_CLICK, 'grin', **CLICK)
mom_key(F_CLICK + 1, None, **dict(CLICK, ra=(fw - 4, CLICK['ra'][1]), re=CLICK['re'] + 4))
s.frame_set(F_CLICK); dog_top = dog['body'].matrix_world @ Vector((0.05, 0.25 * 0.45, 0.36 * 0.45))   # pats its back
mom.root.location = LOC_C; mom.root.rotation_euler = (0, 0, rad(rM))
mc2, BENDP = 0.26, dict(head=(-6, 10, 0), la=(10, 8), le=20, body=(46, -18, 0), ll=(46, 4), rl=(46, 4), lk=0, rk=0, ra=(70, -34), re=6)
fw2, ou2 = BENDP['ra']; be2 = BENDP['re']
print('mom pat miss', round(mc2, 3), 'BENDP', BENDP); locM = LOC_C
for f, up in ((43, 1), (44, 0), (45.5, 1), (47, 0), (48.5, 1), (FRAMES, 0)):        # right hand pats its back
    mom_key(f, 'happy' if f == 44 else None, **dict(BENDP, ra=(fw2 + 12 * up, ou2), re=be2 + 14 * up))
# the belt end rides in mom's right hand until the click
for f in range(F_WHIP0 - 2, F_CLICK):
    s.frame_set(f); p = mh() + Vector((0, 0, -0.02)); beltend.location = p; beltend.keyframe_insert('location', frame=f)
beltend.location = RECV + Vector((0, 0, 0.11)); beltend.keyframe_insert('location', frame=F_CLICK)
beltend.location = RECV + Vector((0, 0, 0.07)); beltend.keyframe_insert('location', frame=F_CLICK + 1)
beltend.location = RECV + Vector((0, 0, 0.07)); beltend.keyframe_insert('location', frame=FRAMES)
W.light('PorchLamp', hw(0, -1.5, -0.6, 2.25), 45, (1.0, 0.75, 0.45), 0.3, None).parent = t

# ---------------------------------------------------------------- calm snow
W.snow(n=20000, size=(0.045, 0.1))
W.snow('SnowNear', n=700, size=(0.02, 0.04), half=4.0, centre=(DOG.x, DOG.y + 2.5, 14 + 1.2), seed=11)
T.anim_setup(FRAMES)
W.snow_fall(1, FRAMES, 0.9, 1.8)

# ---------------------------------------------------------------- camera: tracking pan clockwise along the ring road, whip to the porch
rig = K.Rig((0, 0, 1), (1, 0, 1), lens=24, fstop=3.5)
def ring(th, r, z): return Vector((r * math.cos(rad(th)), r * math.sin(rad(th)), z))
mid = lambda a, b, w=0.5: a.lerp(b, w)
FA = Vector((P1.x, P1.y, 0.55)); FD = Vector((P2.x, P2.y, 0.85)); FB = Vector((P3.x, P3.y, 0.75)) + Vector((-0.55, 0.83, 0)) * 1.0
rig.key(1, ring(2.0, 21.2, 1.15), FA, 0, 24, focus=FA)
rig.key(4, ring(-6.0, 20.6, 1.3), FA + Vector((0, -0.5, 0)), 2, 24, focus=FA)
rig.key(7, ring(-17.0, 20.2, 1.45), mid(FA, FD, 0.7), 3, 24, focus=FD)
rig.key(10, ring(-27.0, 20.4, 1.4), FD, 2, 26, focus=FD)
rig.key(14, ring(-33.0, 20.9, 1.3), FD, 0, 28, focus=FD)
rig.key(18, ring(-40.0, 20.8, 1.3), FD + Vector((-0.5, -1.0, 0)), -1, 28, focus=FD)
rig.key(22, ring(-55.0, 20.3, 1.25), FB, -2, 28, focus=FB)
rig.key(F_WHIP0, ring(-63.0, 20.0, 1.0), FB, -2, 28, focus=FB)
CAM_P0 = Vector((DOG.x - 1.1, DOG.y + 3.4, 0.98)); LOOK_P = Vector((DOG.x + 0.35, DOG.y - 0.2, 0.95))
rig.key(27.5, mid(ring(-63.0, 20.0, 1.0), CAM_P0, 0.6), mid(FB, LOOK_P, 0.7), 4, 30)
rig.key(F_WHIP1, CAM_P0, LOOK_P, 0, 26, focus=(LOOK_P - CAM_P0).length)
rig.key(F_CLICK, Vector((DOG.x - 0.95, DOG.y + 3.0, 0.94)), Vector((DOG.x + 0.35, DOG.y - 0.2, 0.95)), 0, 26, focus=3.0)
rig.key(FRAMES, Vector((DOG.x - 0.8, DOG.y + 2.6, 0.9)), Vector((DOG.x + 0.3, DOG.y - 0.2, 0.92)), 0, 27, focus=2.6)
W.face_light(locD + Vector((0, 0, 1.6)), ring(-30.0, 21.5, 2.6), 60, 1.5, name='FaceDad')
W.face_light(Vector((DOG.x + 0.6, DOG.y, 0.9)), Vector((DOG.x + 0.3, DOG.y + 2.2, 1.6)), 25, 1.2, name='FacePorch')

K.hide_near(rig, 1, FRAMES, ('pine', 'lamp'), 2.4)
B.finish()
for o in [beltend]:          # hand-following belt end: linear (per-frame keys)
    A.linear([o])
B.shake(rig.cam, 1, FRAMES, amp=0.004, freq=3.0, seed=3)
if os.environ.get('CHECK'):
    K.check_cam(rig, 1, FRAMES, [o for o in bpy.data.objects if o.name.startswith(('pine', 'lamp')) and o.parent == t], 1.5)
    for f in (1, 14, 26, 29, 41, 49): print('cam', f, tuple(round(v, 2) for v in K.cam_world(rig, f)))
    if os.environ.get('DRY'): sys.exit()
K.lean(s)
A.render_block(s, mode, KEYF, __file__)
