"""SHOT 06 (F37): Floor 30 had its own ocean, so I borrowed a boat.
A glowing underground sea. I step off the jetty into a little rowboat (lantern on its bow pole), sit, take the oars and row; the camera rises steadily and shows
what is under me: a huge dark swimmer with soft glowing spots. At the end its eye opens.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame>|s:1,8,.. [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
F = 37; KEYF = dict(a=3, b=22, c=37); rad = math.radians; r = random.Random(6); put = W.put
s = W.setup('sea', spp, pct)
# ---------------------------------------------------------------- cave, columns, cliffs with tiny houses
Q.sea(glow_at=(0, 14)); RK = Q.sea_rock(); RF = Q.sea_rock('SeaRoof', 9, .34, (20, 40), .16, .24, .8); dome, stal = W.roof(44, 135, 80, 7, Vector((0, 40, 0)))
for o in (dome, stal): o.data.materials.clear(); o.data.materials.append(RF)
CO = [(-17, 23, 3.6), (19, 34, 4.4), (-27, 52, 5.5), (12, 66, 4.6), (36, 62, 6.5), (-9, 92, 6.0), (-48, 84, 8), (28, 104, 7), (52, 100, 8)]; cl = [Q.column(x, y, q, 48, i) for i, (x, y, q) in enumerate(CO)]; put(W.join(cl, 'Cols'), (0, 0, 0))
W.tint_glow(); CR = []
for j in range(5):
    for i in range(26):
        an = rad(-64 + i * 5.1 + j * 2.2); d = 118 - j * -1.5; x, y = math.sin(an) * d, 12 + math.cos(an) * d
        if r.random() < .22: continue
        o = put(W.facade(r.randrange(12)), (x, y, .4 + j * 5.6 + r.uniform(-.5, .5)), (0, 0, -an), .47, name=f'cf{j}{i}'); k = r.choice((1, 1, .9, .5, .1)); o.color = (*[q * k for q in B.lin(r.choice(['#ffc04a', '#ffb84a', '#ff9a3c', '#ffd25a', '#ff6fa8', '#8fe8ff']))], 1)
for i in range(60): an = rad(r.uniform(-75, 75)); d = r.uniform(112, 124); CR.append(T.sphere('rk', r.uniform(4, 9), (math.sin(an) * d, 12 + math.cos(an) * d, r.uniform(-1, 38)), RK, (1.2, .7, .8), 12, 8))
put(W.join(CR, 'Cliff'), (0, 0, 0)); Q.cave_wall(m=RK, h=58); Q.glow_worms(300, (-70, 70, 10, 110), lambda x, y: 41 - .0035 * x * x - .003 * (y - 40) ** 2, seed=5, s=(.09, .22), thread=(1, 5))
for i, (x, y, q) in enumerate(((-6.5, 9, 1.5), (-9, 14, 2.4), (8.5, 17, 1.8), (11, 13, 1.2), (-11, 6.5, 1.3), (12.5, 25, 2.6))):   # stalagmite islets with crystals
    o = put(W.K.rock_mesh(i), (x, y, -.1), (0, 0, i), (q, q, q * .75), name=f'isl{i}'); o.data.materials.clear(); o.data.materials.append(RK); c = put(W.crystal(i), (x + .2, y, q * .30), (0, 0, i * 2), q * 1.5, name=f'icr{i}'); c.color = (*B.lin(['#ff5fb0', '#8a6cff', '#3fd8ff'][i % 3]), 1)
lp = Q.jetty(-.3, -15, -1.72); W.light('JetL', (lp[0], lp[1] - .1, lp[2] - .3), 330, '#ffbe62', .12)
BR = [W.K.rock_mesh(i).copy() for i in range(6)]; [(q.materials.clear(), q.materials.append(W.two('BedRock', '#0b5a68', '#063844', 1.2, .9))) for q in BR]
for i in range(90):   # dark rocks and shining weed on the bed
    x, y = r.uniform(-34, 34), r.uniform(-9, 60); q = r.uniform(.5, 2.2); o = put(BR[i % 6], (x, y, -8.9), (0, 0, i), (q, q, q * .7), name=f'bed{i}'); o.visible_shadow = False
    if i % 3 == 0: c = put(W.crystal(i), (x + q * .8, y + .4, -8.9), (0, 0, i), r.uniform(1.0, 2.4), name=f'bcr{i}'); c.color = (*B.lin(['#ff5fb0', '#8a6cff', '#ffc45a'][(i // 3) % 3]), 1)
# ---------------------------------------------------------------- boat, whale
bt, OA = Q.rowboat(); lan = W.lantern(None, 'L', 520); lan.parent = bt; lan.location = (0, 2.32, 1.98); fl = W.light('FaceF', (.5, -1.9, 2.5), 150, '#ffd9a8', .25, bt)
po = Q.pool('PoolB', (0, 2.5, .012), 2.6, a=.75); Q.pool('PoolJ', (lp[0], lp[1] + .5, .010), 2.8, a=.7)
wh = Q.whale(); T.anim_setup(F)
def by(f):   # boat y: surges with every stroke
    t = max(0.0, f - 17); return .65 + .215 * t - .16 * math.sin(max(0, f - 19) * math.tau / 8) * W.sm(18, 21, f) * .5 + .0 * t
for f in range(1, F + 4):
    ro = 5.0 * math.exp(-max(0, f - 5) * .16) * math.sin((f - 5) * .95) * (f > 5); A.key_obj(bt, f, (-.15 + .35 * W.sm(16, 38, f), by(f), -.16 + .025 * math.sin(f * .5)), (1.2 * math.sin(f * .45) + ro * .6 + (1.5 * math.sin((f - 19) * math.tau / 8) if f > 19 else 0), ro, -3 * W.sm(18, 38, f))); A.key_obj(po, f, (-.15 + .35 * W.sm(16, 38, f), by(f) + 2.3, .012)); A.key_obj(lan, f, rot=(7 * math.sin(f * .7) + ro, 5 * math.sin(f * .55 + 1) - ro, 0))
for f in range(1, F + 4, 2): t = (f - 1) / (F + 2); A.key_obj(wh, f, (1.5 - 1.2 * t, 12.5 - 17.3 * t, -3.2 + 2.0 * W.sm(.2, .85, t)), (0, 0, 5 - 4 * t))
A.linear([wh]) if 0 else None
for f in range(1, F + 4, 3): A.key_obj(W.H['wtail'], f, rot=(9 * math.sin(f * .24), 0, 0))
for mm in ('WhaleSkin', 'WhaleSpot'):
    for f, v in ((1, 0), (9 if mm == 'WhaleSkin' else 13, 0), (25 if mm == 'WhaleSkin' else 27, 1), (40, 1)): W.V.key_val(B._M[mm], 'Show', f, v)
for f, v in ((1, 0), (26, 0), (29.5, .22), (31, .20), (35, .95), (40, 1)): Q.lids(f, v)
for f in (1, F + 3): W.V.key_val(B._M['WhaleSpot'], 'Pulse', f, f * .22)
[Q.tick(B._M[k], F, v, *n) for k, v, *n in (('SeaBed', .09, 'CauT2'), ('SeaBed', .06), ('SeaSkin', .11), ('SeaRock', .06), ('SeaRoof', .06))]
for o in W.H['weye_parts']: B.show(o, 1, False); B.show(o, 27, True)   # the eye stays hidden until the lids are solid
# ---------------------------------------------------------------- me (keys live in boat space: the boat carries me)
m = W.me(); m.root.parent = bt; Sy = .62; SZ = .465 + .49 * m.U - 2.0 * m.U; sit = dict(ll=(80, 7), rl=(80, 7), lk=80, rk=80)
STEP = [(1, (0, -2.46, .79), 180, dict(la=(-18, 14), ra=(30, 14), le=20, re=26, ll=(42, 0), rl=(-6, 0), lk=52, rk=6, body=(6, 0, 0), head=(12, 0, 0))), (3, (0, -1.98, .74), 180, dict(la=(10, 30), ra=(24, 30), le=20, re=24, ll=(46, 0), rl=(-24, 0), lk=22, rk=8, body=(10, 0, 0), head=(14, 0, 0))),
        (5, (0, -1.32, .50), 180, dict(la=(30, 52), ra=(10, 48), le=20, re=22, ll=(16, 0), rl=(-10, 0), lk=26, rk=48, body=(12, 0, 0), head=(12, 0, 0))), (7, (0, -.80, .40), 180, dict(la=(16, 62), ra=(26, 58), le=16, re=20, ll=(-14, 0), rl=(40, 0), lk=30, rk=34, body=(4, 0, 4), head=(8, 0, 0))),
        (9, (0, -.20, .24), 180, dict(la=(10, 66), ra=(14, 62), le=14, re=16, ll=(8, 6), rl=(14, 6), lk=18, rk=24, lift=-.02, body=(9, 0, -6), head=(6, 0, 0))), (11.5, (0, .16, .235), 96, dict(la=(12, 40), ra=(12, 40), le=20, re=20, ll=(6, 6), rl=(-6, 6), lk=10, rk=10, body=(5, 0, 3), head=(4, 30, 0))),
        (14, (0, .42, .235), 0, dict(la=(26, 16), ra=(26, 16), le=24, re=24, ll=(26, 6), rl=(22, 6), lk=40, rk=36, lift=-.05, body=(16, 0, 0), head=(-6, 0, 0)))]
for f, p, rz, d in STEP: Q.act(m, f, p, rz, 'stand', **d)
def hands(f):   # rowing: blades go in at the catch, swing to the stern, lift out, come back
    p = (f - 19) / 8 * math.tau; return .18 - .18 * math.cos(p), .895 + .085 * math.sin(p), p
rest = dict(L=Vector((.66, .92, .84)), R=Vector((-.66, .92, .84)))
for f in range(16, F + 4):
    hy, hz, p = hands(f) if f >= 19 else (.0, .88, 0.0); k = W.sm(16.5, 19, f); H = {sd: rest[sd].lerp(Vector((x * .37, hy, hz)), k) for sd, x in (('L', 1), ('R', -1))}; g = -math.cos(p) if f >= 19 else -W.sm(16, 19, f); hd = 8 * W.sm(29, 33, f)
    Q.act(m, f, (0, Sy, SZ), 0, 'sit', R=H['R'], L=H['L'], **sit, body=(3 - 13 * g, 0, 0), head=(-20 + 8 * g + 2.4 * hd, 40 * W.sm(30, 34, f), 0))
    for sd in 'LR':
        q = Q.oar(OA, sd, H[sd], f)
for f in range(1, 16): [Q.oar(OA, sd, rest[sd], f) for sd in 'LR']
for f, x in ((1, 'worried'), (15, 'flat'), (20, 'determined'), (31, 'worried'), (34, 'shock')): m.face(f, x)
for i, f in enumerate((19, 23, 27, 31, 35)):   # rings where the blades touch the water
    hy, hz, _ = hands(f)
    for sd, x in (('L', 1), ('R', -1)): s.frame_set(f); bpy.context.view_layer.update(); q = OA[sd][0].matrix_world @ Vector((0, 0, -2.6)); Q.ripple(q, f, 2.3 if i % 2 == 0 else 1.6, 12, name=f'rp{i}{sd}')
for i, f in enumerate((5, 7.5, 10)): Q.ripple((-.15, .65), f, 4.2, 13, a=.5, name=f'rb{i}')
for i, f in enumerate(range(18, 38, 3)): Q.ripple((-.05, by(f) - 1.9), f, 2.6, 13, a=.55, name=f'rw{i}')
# ---------------------------------------------------------------- camera: one steady rise
P = Q.path([(1, (1.15, -7.4, 2.75), (-.10, 6.0, 1.55), 23), (9, (1.10, -7.6, 4.1), (-.05, 6.2, .9), 22.5), (18, (1.0, -8.0, 7.6), (.2, 6.8, -.2), 21.5), (28, (.9, -8.4, 11.6), (.7, 7.0, -.8), 21), (39, (.8, -8.6, 15.2), (1.0, 6.6, -.9), 20.5)])
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
for f in range(1, F + 3): loc, tgt, le, _ = P(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); Q.run(s, mode, KEYF, __file__)
