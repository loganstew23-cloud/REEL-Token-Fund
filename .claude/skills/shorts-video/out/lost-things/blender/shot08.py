"""SHOT 08 (F54): He@3 ran@5 off@8 when@10 I@12 was@13 eight.@16 I@23 sat@25 on@27 the@28 porch,@30 waiting@38 for@41 him@42 to@44 turn@46 up.@49
Memory, golden light. Biscuit gallops off up the lane with one of my red shoes; I run two steps after him to the rail, then sit down on the porch bench and wait
while autumn, winter and spring go by. usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 54; KEYF = dict(a=3, b=39, c=52); sm = W.sm
s = W.setup('seasons', spp, pct); T.anim_setup(F)
W.lane(-8, 100, skip={(1, 0), (1, -1), (1, -2)}, lights=False)
def path(f): t = sm(2, 53, f) * .8 + .2 * (f - 1) / (F - 1); return Vector((-2.9, -4.5, 2.1)).lerp(Vector((-1.0, -5.5, 2.95)), t), Vector((-5.15, .9, 1.65)).lerp(Vector((-5.55, 1.85, 3.0)), t), 23
# --- the year goes by
Q.season(1, 0, 0); Q.season(26.5, 0, 0); Q.season(30.5, 1, 0); Q.season(34, 1, 0); Q.season(39.5, .6, 1); Q.season(42, 0, 1); Q.season(46.5, 0, 0)
R = random.Random(8); TR = (-4.95, 5.2, .12); tips = Q.tree(TR, 1.15)
Q.air('leaf', 90, 29, 38, None, .30, (.04, -.13), 16, 1, tips, .16, 1.15)
gz = lambda x: .135 if x < -4.05 else .015
sp = [(x := R.uniform(-5.6, .5), R.uniform(-3.2, 7.5), gz(x)) for _ in range(150)]
Q.lay('leaf', sp, 30, 36, 36.5, 39.5)
Q.air('snow', 900, 34.5, 42.5, ((-6.0, 1.2), (-5, 10), (2, 8.5)), .36, (-.03, -.05), 18, 5, None, .1, 1, [path(q)[0] for q in (34, 38, 42, 46)])
Q.air('petal', 60, 46, 54, None, .17, (.05, -.10), 12, 7, tips, .15, 1.2)
Q.lay('petal', [(x := R.uniform(-5.6, -1), R.uniform(-1, 7.5), gz(x)) for _ in range(70)], 47, 52, None, None, 5)
Q.drift('SnRail', (.17, 4.05, .13), (-6.05, 1.35, 1.69)); Q.drift('SnRoof', (.36, 7.4, .24), (-5.72, 0, 3.60)); [Q.drift(f'SnSt{j}', (.40, 2.24, .10), (-5.70 + .36 * j, -2.05, .74 - .2 * j), f0=35.5 + j * .5) for j in range(3)]
for i, (y, r) in enumerate(((-.35, .5), (.5, .8), (1.6, .62), (2.7, .9), (3.5, .5))): Q.mound(f'SnM{i}', (.42, r, .34 + .16 * (i % 2)), (-5.72, y, .10), 36, 41, 42.5, 46)
Q.mound('SnTr', (.75, .75, .30), (TR[0], TR[1], .10), 36, 41, 42.5, 45.5); [Q.mound(f'SnK{i}', (.45, r, .20), (-3.75, y, .02), 36.5, 41, 42.5, 45.5) for i, (y, r) in enumerate(((-2.6, 1.0), (.2, 1.3), (3.0, 1.1), (6.2, 1.5)))]
Q.hopscotch(-2.55, -2.3, 0, .46); W.item('bike', (-4.72, 3.3, .13), (0, 0, -42), .8, 0); Q.bush((-6.1, 4.0, .1), 1.1, 0); Q.bush((-6.0, -3.85, .1), 1.0, 1)
Q.flowers([(-5.78 + R.uniform(-.08, .12), -.5 + i * .19, .12) for i in range(21)], 0, 0, 3, ('#ffd23f', '#fffaf0', '#ffb02e'), .34, (29, 32), True)
Q.flowers([(-5.72 + R.uniform(-.12, .30), -.55 + i * .10, .12) for i in range(41)], 44, 48, 4)
Q.flowers([(TR[0] + .5 * math.cos(q), TR[1] + .5 * math.sin(q), .12) for q in [i * .52 for i in range(12)]], 44, 48, 6, h=.36)
Q.pumpkin((-5.70, -3.0, .84), 1.05, 28, 35.5); Q.pumpkin((-5.34, -2.85, .64), .8, 29, 36); Q.pumpkin((-7.0, -.75, .82), .9, 28.5, 36)
# --- Biscuit runs off with my shoe
d = W.Dog(); Z = lambda x, y: W.lz(y) + (.12 if x < -4 else 0)
Q.Q5.gallop(d, 1, 6, (-4.5, -2.25, 0), (-3.3, -.3, 0), 5.0, z=Z, jaw=20); Q.Q5.gallop(d, 6, 26, (-3.3, -.3, 0), (-3.0, 19.3, 0), 5.0, z=Z, jaw=20); Q.Q5.gallop(d, 26, 34, (-3.0, 19.3, 0), (-13, 19.6, 0), 5.0, z=Z, jaw=20); d.wag(1, 33, 30)
W.red_shoe((0, -.13, -.004), (0, 0, 90), .85, d.jaw)
# --- me, eight
k = W.kid(shoe=False); DK = .82; y1 = 1.62
B.run(k, 1, 7, (-6.55, -.75, DK), (-6.52, .34, DK), period=6, expr='scream')
reach = dict(ra=(50, 10), re=30, la=(92, 34), le=6, body=(13, 6, 0), head=(-6, 22, 0))
A.plant(k, 8.5, (-6.50, .36, DK), 118, 'stand', 'worried', **reach); A.plant(k, 12, (-6.50, .36, DK), 120, 'stand', None, **dict(reach, la=(86, 38), body=(16, 6, 0)))
A.plant(k, 15, (-6.52, .36, DK), 135, 'stand', 'frown', la=(8, 5), ra=(10, 5), le=10, re=10, body=(7, 0, 0), head=(16, 0, 0))
A.walk(k, 16, 21, (-6.52, .36, DK), (-6.52, y1, DK), 8, 180, over=dict(head=(18, 0, 0), la=(2, 4), ra=(2, 4), le=8, re=8))
A.plant(k, 22.5, (-6.50, y1, DK), 118, 'stand', None, head=(18, 0, 0), body=(6, 0, 0), la=(-14, 10), ra=(-14, 10), le=20, re=20)
A.plant(k, 23.6, (-6.56, y1, DK + .10), 92, 'stand', None, head=(8, 0, 0), body=(12, 0, 0), ll=(35, 5), rl=(35, 5), lk=40, rk=40, la=(-24, 12), ra=(-24, 12), le=30, re=30)
SEAT = (-6.98, y1, 1.375); sit = dict(ll=(90, 7), rl=(90, 7), lk=88, rk=88)
k.sit_at(SEAT, 90, 'sit', 25.2, None, la=(-10, 14), ra=(-10, 14), le=20, re=20, body=(4, 0, 0), head=(14, 0, 0), lk=60, rk=70)
k.sit_at(SEAT, 76, 'sit', 27, None, la=(20, 10), ra=(20, 10), le=60, re=60, body=(12, 0, 0), head=(8, 0, 0), ll=(102, 7), rl=(102, 7), lk=100, rk=92)
k.root.location.z = 1.375 + .49 * k.U - 2 * k.U; ch = lambda *h: Q.chin(k, head=(h[0] - 24, h[1], h[2]))
for f, h in ((29.5, (6, 0, 0)), (34, (8, 0, 2)), (40, (9, 0, -2)), (44.5, (8, 0, 0)), (47.5, (-4, -10, 0)), (50, (-4, -10, 0)), (54, (2, -4, 0))): k.sit_at(SEAT, 68, 'sit', f, None, **ch(*h))
for f, i in ((31, 0), (35, 1), (39, 0), (43, 1), (47, 0), (51, 1), (55, 0)):                                # feet dangle a little
    for sd, v in (('L', 86 + 12 * i), ('R', 98 - 12 * i)): k.kn[sd].rotation_euler.x = math.radians(v); k.kn[sd].keyframe_insert('rotation_euler', frame=f)
k.face(24, 'frown'); k.face(29, 'flat'); k.gaze(28, 0, -.3); k.gaze(44, 0, -.3); k.gaze(46, -.5, .3); k.set_face('smirk', 'eyes', 'brow_worried', f=47); k.gaze(54, -.5, .2)
Q.drift('SnHead', (.27, .27, .10), (0, 0, k.hh + .11 * k.U), f0=36, f1=41, g0=43.2, g1=45.8, parent=k.neck, soft=.45)
[Q.drift(f'SnSho{x}', (.19, .17, .05), (x * 1.42 * k.U, .02, 1.98 * k.U), f0=36.5, f1=41, g0=43, g1=45.5, parent=k.pelvis, soft=.45) for x in (-1, 1)]
bw = Q.bowl((-6.22, -1.5, .82), 1.35, 35)
# --- camera
W.face_light((-5.35, .5, 2.5), 60, '#ffd8a0')
cam = T.camera(*path(1)[:2], 23)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.season_mats(('kid', 'biscuit', 'P_redshoe'))
W.finish(); Q.render(s, mode, KEYF, __file__)
