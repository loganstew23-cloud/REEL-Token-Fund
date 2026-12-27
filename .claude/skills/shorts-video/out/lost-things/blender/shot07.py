"""SHOT 07 (F38): One@4 thing@6 wasn't@10 going@13 on@17 any@19 pile@22 Biscuit@31
Same day. I sit on my porch step, the mountain of lost things behind me, both arms round Biscuit. A man with a wheelbarrow full of lost things holds out a hand for the dog; @11-22 I shake my head and turn Biscuit away from him;
he shrugs and wheels his barrow off up the lane. @31 Biscuit looks up, ears up, tail going, and licks my cheek. Camera: slow push in to the two faces.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 38; KEYF = dict(a=5, b=17, c=35); sm = W.sm; rad = math.radians
s = W.setup('day', spp, pct); T.anim_setup(F)
W.lane(-6, 62, far=False, trees=False, lights=False); Q.mountain()
W.scatter(70, (-3.4, 3.8, 1.5, 34), 21, keep=lambda x, y: abs(x + 1.9) > 1.5 or y > 24)
for q, (x, y, R, h) in enumerate(((2.9, 4.0, 1.5, 1.5), (3.0, 11.0, 1.7, 1.8), (-3.4, 15.5, 1.1, 1.2), (3.0, 19, 1.9, 2.0), (-3.2, 27, 1.6, 1.7), (3.0, 31, 2.0, 2.2))): Q.heap((x, y), R, h, 70, 1.15, q + 31)
for kd, x, y, z, rz, k, sc in (('ball', -4.75, -3.55, .12, 0, 1, 1.3), ('duck', -4.35, -3.0, .12, 50, 0, 1.6), ('boot', -3.3, -2.2, 0, 60, 4, 1.5), ('skate', -2.6, -1.4, 0, 60, 6, 1.1), ('sock', -4.3, -2.2, .12, 30, 5, 1.9), ('book', -3.5, -3.1, 0, 20, 6, 1.6)): W.item(kd, (x, y, z), (0, 0, rz), sc, k)
def path(f): t = .22 * (f - 1) / 37 + .78 * sm(10, 39, f); return Vector((-4.25, -6.7, 1.78)).lerp(Vector((-4.86, -4.62, 1.62)), t), Vector((-4.85, -2.0, 2.45)).lerp(Vector((-5.70, -.6, 2.00)), t), 24 + 2.5 * t

T.box('porchcap', (.46, .05, .36), (-5.86, -3.79, 3.56), W.M('RowTrim', '#fffaf0', .5))
# ------------------------------------------------------------------ me and Biscuit on the top step
m = W.me(); U = m.U; SEAT = (-5.70, -1.62, .74); RZ = 62; ROOT = Vector((SEAT[0], SEAT[1], SEAT[2] + .49 * U - 2 * U))
d = W.Dog('biscuit', (0, 0, 0), 40); DP = Vector((-6.06, -2.00, .82))
def cur(ks, f):
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f <= f1: u = sm(f0, f1, f); return tuple(p + (q - p) * u for p, q in zip(v0, v1))
    return ks[-1][1]
TWM = [(1, (-50, 6)), (9, (-50, 6)), (14, (-64, 9)), (24, (-64, 9)), (30, (-58, 9)), (41, (-58, 9))]          # body twist, side lean: turning the dog away from him
DRZ = [(1, (30,)), (9, (32,)), (14, (2,)), (25, (2,)), (31, (10,)), (41, (10,))]
shake = lambda f: 20 * math.sin((f - 11) * math.tau / 5.0) * sm(10.5, 12, f) * (1 - sm(19.5, 22, f))
HD = [(1, (6, 58, 0)), (6, (0, 84, 0)), (10, (0, 84, 0)), (23, (0, 82, 0)), (27, (8, 40, 0)), (30, (12, 6, -8)), (33, (8, 12, -16)), (41, (8, 12, -16))]   # nod, where the face points (0 = -Y, 90 = +X), tilt
DH = [(1, (4, 10, 0)), (6, (6, 30, 0)), (12, (2, 24, 4)), (22, (4, 26, 4)), (27, (8, 10, 0)), (30, (22, 26, 0)), (41, (24, 28, 0))]     # nod up, turn to its left (towards my face), tilt
Q.stretch(m, 'L', 1.36)                                                   # the hugging arm is a touch longer
f = -1.0
while f <= F + 3:
    tw, sd = cur(TWM, f); hd = cur(HD, f); br = .6 * math.sin(f * .42); lick = sm(30.5, 32, f) * max(0, math.sin((f - 31) * math.tau / 3.2)); dh = cur(DH, f); drz = cur(DRZ, f)[0]; q = 0
    dp = DP + Vector((.02, -.03, 0)) * (1 - sm(0, 1, (drz - 2) / 30)); up = sm(28, 31, f); fd = Vector((math.sin(rad(drz)), -math.cos(rad(drz)), 0)); ld = Vector((-fd.y, fd.x, 0))
    d.sit(f, dp, drz, neck=(-18 + 26 * up, 4 * up, 0), head=(dh[0] - 6 + 9 * lick, dh[1], dh[2] + 3 * math.sin(f * .3)), ears=(8 + 34 * up + 5 * lick, 8 + 34 * up + 5 * lick), jaw=5 + 9 * up + 8 * lick)
    d.tongue.location.y = -.10 - .075 * lick * up; d.tongue.location.z = .012 + .03 * lick * up; d.tongue.keyframe_insert('location', frame=f)
    er = Q.keyp(m, f, ROOT, RZ, 'sit', None, sit=True, body=(9 + br, tw, sd), ll=(86, 5), rl=(86, 5), lk=84, rk=84, head=(hd[0], hd[1] + shake(f) - RZ - tw, hd[2]), lift=0,
           R=dp + fd * .02 + ld * -.17 + Vector((0, 0, .42)), L=dp + fd * .25 + ld * .10 + Vector((0, 0, .36)), prefR=(30, 40, 0, 50), prefL=(70, -40, 0, 25))
    if os.environ.get('DBG') and f % 4 == 0: print('CLIP', f, round(er, 3), [round((Q.elbow_w(m, q_) @ Vector((0, 0, -.95 * U)) - dp).length, 2) for q_ in 'LR'])
    f += .5
d.wag(-1, 9, 20, 3.4); d.wag(9.5, 25, 7, 4.0); d.wag(26, F + 4, 44, 2.0, 14); d.blink(8, 20, 33.5)
for f_, e in ((1, 'flat'), (11, 'determined'), (24, 'flat'), (29.5, 'smile'), (32.5, 'happy')): m.face(f_, e)
for f_, x, z in ((1, .3, 0), (4, .9, .2), (22, .9, .2), (25, .3, -.1), (28, -.8, -.4), (40, -.8, -.4)): m.gaze(f_, x, z)

# ------------------------------------------------------------------ the man with the wheelbarrow
g = B.Blocky('barrowman', 1.80, shirt='#3f8fe8', sleeves='#3f8fe8', accent='#ffd23f', pants='#6a4a34', skin='#f2c9a0', shoes='#ffd23f', hair='#a8481f', hair_style='short', hat=('cap', '#e8505a'), outfit='vest', eyes='#4f9a52'); GU = g.U
bar = Q.barrow(); GP = Vector((-3.62, -.10, 0)); GRZ = -58
def hold_out(f, reach, ex=None, **kw): Q.keyp(g, f, GP, GRZ, kw.pop('pose', 'stand'), ex, **kw)
REST = dict(la=(6, 10), le=14)
for f_, r_, ex, hd, bd in ((-1, (-1.10, -1.25, 1.42), 'smile', (4, 0, 0), (5, 0, 0)), (3, (-1.10, -1.30, 1.46), None, (4, 0, 0), (7, 4, 0)), (6, (-1.05, -1.24, 1.38), None, (4, 0, 4), (6, 4, 0)), (8.5, (-1.10, -1.32, 1.48), None, (2, 0, 4), (8, 4, 0)), (12, (-1.10, -1.30, 1.44), 'open', (0, 0, 0), (6, 4, 0)), (15, (-1.3, -1.0, 1.0), None, (-2, 0, 0), (1, 2, 0))): Q.keyp(g, f_, GP, GRZ, 'stand', ex, R=r_, prefR=(75, 5, 0, 25), head=hd, body=bd, **REST)
Q.keyp(g, 18, GP, GRZ, 'shrug', 'frown', la=(26, 34), ra=(26, 34), le=84, re=84, head=(-2, 0, 14)); Q.keyp(g, 19.5, GP + Vector((0, 0, 0)), GRZ, 'shrug', None, la=(34, 42), ra=(34, 42), le=88, re=88, head=(-4, 0, 16)); Q.keyp(g, 21.5, GP, GRZ, 'stand', 'meh', head=(4, 10, 4))
BP = Vector((-2.65, .20, 0)); BRZ = 180.0; HND = 1.02                       # the barrow stands beside him, nose up the lane
GB = Vector((-2.65, .02, 0))
for f_, u in ((23, .35), (24.5, .75), (26, 1)):
    rz = GRZ + (-172 - GRZ) * u; lift = .16 * math.sin(math.pi * u); p = GP.lerp(GB, u); Q.keyp(g, f_, p, rz, 'stand', None, la=(14 + 20 * u, 10), ra=(14 + 20 * u, 10), le=24, re=24, ll=(18 * math.sin(math.pi * u), 0), rl=(-14 * math.sin(math.pi * u), 0), lk=26 * math.sin(math.pi * u), rk=10)
V = 2.05 / 12 * 1.0                                                          # metres per key: a calm walk
def bpos(f): return BP + Vector((0, max(0, f - 27.0) * V, 0))
g._gait = None; A.walk(g, 27, F + 3, GB, GB + Vector((0, (F + 3 - 27) * V, 0)), 11, rot_z=-180, over=lambda f: dict(body=(5, 0, 0)))
f = 26.0
while f <= F + 3:                                                            # both fists on the handles, whatever the walk does
    W.bpy.context.scene.frame_set(int(f), subframe=f % 1); up = sm(26, 28, f); bp = bpos(f)
    for q_, sd in ((-1, 'L'), (1, 'R')):
        Q.arm(g, sd, bp + Vector((q_ * .34, .30, .66 + .14 * up)), (30, 6, 0, 25)); g.sh[sd].keyframe_insert('rotation_euler', frame=f); g.el[sd].keyframe_insert('rotation_euler', frame=f)
    f += .5
f = -1.0
while f <= F + 3: up = sm(26, 28, f) * (1 + .12 * math.sin(f * 2.1)); Q.barrow_key(bar, f, bpos(f), up, max(0, f - 27) * V); f += .5
W.bpy.context.scene.frame_set(1)
W.light('Warm', (-3.9, -4.7, 2.7), 210, '#ffdcae', .8)
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.render(s, mode, KEYF, __file__)
