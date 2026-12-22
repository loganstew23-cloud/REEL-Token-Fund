"""SHOT 04 (14.62-19.06 s, F53): The first floor was all kitchens. Nobody was there, but the soup was still hot.
A huge cave hall of ovens and laid tables, nobody. A spoon stirs a bowl by itself, a chair rocks to a stop. I lift my lantern, call, then lift the lid of a big pot: glowing steam rolls out and I jump.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 53; KEYF = dict(a=8, b=29, c=51); rad = math.radians
s = W.setup('gold', spp, pct); PT = Vector((-1.06, 7.80, 0)); CH = Vector((2.0, 8.7, 0))
print('tables', Q.kitchen_hall(clear=[(PT.x, PT.y, 1.1), (.4, 9.8, 1.6), (.2, 8.4, 1.4), (CH.x, CH.y, .95)])); T.anim_setup(F)
# ---- the long table in front of us, chairs pushed back as if everyone just stood up
W.put(Q.table_mesh(1, 3.6, clear=(-1.0, .62)), (0, 1.75, 0)); W.put(Q.table_mesh(2, 3.6), (0, 5.36, 0)); r = random.Random(9)
for sx in (-1, 1):
    for k in range(6): x = sx * (1.0 + r.uniform(0, .30)); W.put(Q.chair_mesh(k + (sx > 0)), (x, .5 + k * 1.16 + r.uniform(-.12, .12), 0), (0, 0, rad(90 * sx) + r.uniform(-.45, .45)))
# ---- big bowl by the lens: a spoon still going round
BL = Vector((.30, .75, .79)); W.put(W.join(Q.bowl('#1f8ea8', '#ff9a2e', .23), 'BigBowl'), BL); sp = B.empty('Spoon', BL + Vector((0, 0, .09))); o = W.put(W.join([T.cyl('h', .014, .019, .46, (0, 0, .23), B.mat('SpnR', '#c8323c', .4), seg=10), T.sphere('tp', .03, (0, 0, .47), W.Br(), seg=12, ring=8), T.sphere('b', .05, (0, 0, 0), W.Br(), (.8, .4, 1.2), 12, 8)], 'SpoonM'), (.10, 0, 0), (0, rad(27), 0), parent=sp)
for f in range(1, F + 3, 2): A.key_obj(sp, f, rot=(0, 0, 900 * (1 - math.exp(-f / 22))))
A.linear([sp])
for k in range(2): rg = T.tube(f'rip{k}', [(math.cos(j * math.tau / 24), math.sin(j * math.tau / 24), 0) for j in range(25)], .035, B.mat('SoupR', '#ffc46a', .2, emit=.35)); rg.location = BL + Vector((0, 0, .118)); [A.key_obj(rg, 1 + i * 5 + k * 2.5, None, None, .03 + .15 * (i % 2)) for i in range(11)]
Q.steam(BL + Vector((-.08, .10, .14)), F, 4, .10, .7, 24, seed=3, alpha=.14)
for k, (x, y) in enumerate(((-.37, 4.1), (.37, 5.6), (-3.4, 6.3), (3.1, 10.8), (-2.9, 11.2))): Q.steam((x, y, .90), F, 4, .075, .5, 26, seed=10 + k, alpha=.17)
# ---- a chair at the back rocks to a stop
p0 = B.empty('Rock', CH + Vector((.0, 0, 0)), rot=(0, 0, rad(115))); p1 = B.empty('Rock1', (0, -.20, 0), p0); W.put(Q.chair_mesh(0), (0, .20, 0), parent=p1)
for k in range(13): A.key_obj(p1, 1 + k * 3.0, rot=(27 * (.80 ** k) * (1 if k % 2 == 0 else 0), 0, 0))
# ---- the pot on its hearth
S = W.stone('KStone'); h = [B.rbox('hb', (.40, .30, .34), (math.cos(k * .785) * .50, math.sin(k * .785) * .50, .17), S, None, .04, rot=(0, 0, k * .785 + math.pi / 2)) for k in range(8)] + [T.cyl('em', .44, .44, .10, (0, 0, .10), Q.fire_mat('FireH', 0, .8), seg=20), T.cyl('hp', .60, .60, .05, (0, 0, .355), W.Ir(), seg=26)]; W.put(W.join(h, 'Hearth'), PT)
R = .43; ZP = .38; pm = W.put(W.join(Q.pot(R, False), 'BigPot'), PT + Vector((0, 0, ZP))); sg = B.glow('SoupHot', '#ff8a1e', 1.5); T.cyl('Soup', R * .95, R * .95, .02, PT + Vector((0, 0, ZP + R * 1.08)), sg, seg=28)
kz = R * 1.78; lid = W.put(W.join([Q.at(q, q.location - Vector((0, 0, kz))) for q in Q.pot_lid(R, R * 1.33)], 'Lid'), PT + Vector((0, 0, ZP + kz))); KN = lid.location.copy()
# ---- me
m = W.me(); e = W.lantern(None, power=170)
low = dict(la=(50, 24), le=50)
A.walk(m, 1, 21, (.62, 11.3, 0), (.42, 8.62, 0), 8, 0, lambda f: dict(low, ra=(6 + 8 * math.sin(f * .8), 9), re=22, head=(-4, 26 * math.sin(f * .33), 0)))
def P(f, x, y, rz, ex=None, **k): b = k.get('body', (0,))[0]; k.setdefault('ll', (b, 0)); k.setdefault('rl', (b, 0)); A.plant(m, f, (x, y, 0), rz, 'stand', ex, None, **k)
P(23, .40, 8.56, 0, 'worried', body=(2, 0, 0), head=(-2, 8, 0), ra=(10, 10), re=26, **low)
P(26, .40, 8.54, 0, 'open', body=(-4, 6, 0), head=(-12, 16, 0), la=(112, 36), le=26, ra=(66, -16), re=112)
P(29, .40, 8.54, 0, body=(-5, 14, 0), head=(-14, 34, 0), la=(118, 36), le=22, ra=(68, -14), re=112)
P(32, .40, 8.54, 0, 'worried', body=(-3, -14, 0), head=(-8, -36, 0), la=(112, 34), le=26, ra=(30, 14), re=50)
P(35, .20, 8.52, -14, 'flat', body=(2, -8, 0), head=(10, -30, 0), la=(84, 34), le=40, ra=(16, 12), re=34, lk=10, rl=(14, 0), rk=24)
RZ = -24; LN = dict(la=(66, 44), le=44)
def grab(f, up=0.0, ex=None, arm=(60, 34), re=18, **k):
    b = k.get('body', (0,))[0]; m.root.location = (-.3, 8.4, 0); m.root.rotation_euler = (0, 0, rad(RZ)); q = dict(LN, ll=(b, 0), rl=(b, 0), re=re); q.update(k); m.P('stand', **q); g = A.reach(m, 'R', KN + Vector((0, 0, .06 + up)), None, (20, 120), ra=arm, **q); x, y = m.root.location.xy; print('grab', round(g), round(x, 2), round(y, 2)); P(f, x, y, RZ, ex, ra=(g, arm[1]), **q); return x, y
grab(38.5, .10, body=(6, -4, 0), head=(14, -4, 0)); X, Y = grab(41, 0, body=(9, -6, 0), head=(18, -4, 0))
P(43, X, Y, RZ, 'open', body=(5, -4, 0), head=(8, 6, 0), ra=(74, 62), re=14, **LN)
P(46, X, Y, RZ, None, body=(13, -8, 0), head=(12, 0, 0), ra=(84, 74), re=16, **LN)
P(48, X, Y, RZ, 'shock', body=(9, -6, 0), head=(2, 14, 0), ra=(80, 72), re=16, lk=8, rk=8, **LN)
m.root.location = (X + .24, Y + .16, .20); m.root.rotation_euler = (0, 0, rad(RZ + 14)); m.P('stand', body=(-14, 0, 0), head=(-10, 6, 0), ra=(96, 78), re=20, la=(120, 56), le=30, ll=(20, 6), rl=(-4, 8), lk=46, rk=52); m.key(50); m.face(49, 'scream')
P(52, X + .46, Y + .32, RZ + 26, None, body=(-7, 0, 0), head=(-4, 4, 0), ra=(80, 70), re=30, la=(104, 50), le=36, ll=(-2, 8), rl=(-2, 8), lk=12, rk=12)
P(55, X + .48, Y + .34, RZ + 26, None, body=(-4, 0, 0), head=(-2, 2, 0), ra=(74, 66), re=34, la=(96, 44), le=42)
Q.carry(e, m, 'L', 1, F + 2); Q.carry(lid, m, 'R', 41, F + 2, rest=KN, off=(0, 0, -.05), swing=.45, L=.7, blend=1.5, yaw=0)
# ---- steam rolls out and glows
pl = W.light('PotL', PT + Vector((.05, -.05, ZP + R * 1.25)), 150, '#ff8a2a', .25); Q.key_light(pl, [(1, .0), (41, .0), (42.5, .8), (46, .75), (48.5, .8), (49.5, 1.7), (52, 1.0), (55, .9)])
r = random.Random(4); c0 = PT + Vector((0, 0, ZP + R * 1.2))
for k in range(34):
    b = k >= 20; t0 = 41.4 + k * .28 if not b else 48.3 + (k - 20) * .16; an = r.uniform(0, 6.28); q = W.put(Q.soft_puff(k), c0, (r.uniform(0, 6),) * 3, .001, None, f'pst{k}'); q.visible_shadow = False; q.color = (*B.lin(['#ffd9a0', '#ffb060', '#ff9a4a'][k % 3]), .62); d = Vector((math.cos(an), math.sin(an), 0)); w = r.uniform(.16, .27) * (1.25 if b else 1); z = r.uniform(.7, 1.3) * (1.2 if b else 1)
    for t, u, v, sc in ((-.4, 0, 0, .001), (.6, .30, .10, .45), (2, .52, .26, .85), (4.5, .62, .62, 1.1), (8, .72, 1.0, 1.15), (12, .85, 1.35, .001)): A.key_obj(q, t0 + t * (.8 if b else 1), c0 + d * R * u * 1.35 + Vector((-.34 * v, .05 * v, z * v * 1.1)), None, max(.001, w * sc))
# ---- light: warm ovens, cool night from the vents above, a little light on the face
W.light('WarmL', (-6.5, 12, 4.5), 700, '#ff9a4a', 1.2); W.light('WarmR', (6, 22, 6), 1100, '#ff8a3a', 1.5); W.light('TblL', (-.5, 2.2, 2.7), 90, '#ffc98a', .6); W.light('CoolT', (2.5, 13, 13.5), 5200, '#5a78ff', 1.6); W.light('FaceK', (1.1, 5.7, 2.2), 210, '#ffcf9a', .5)
fl = Q.fire_mat('FireO').node_tree.nodes['Flow'].inputs['Location']
for f, z in ((1, 0), (F + 2, -3.2)): fl.default_value = (0, 0, z); fl.keyframe_insert('default_value', frame=f)
Q.cam_path([(1, (.02, -1.15, 1.62), (.08, 5.0, 1.28), 22), (20, (.16, .75, 1.62), (.08, 7.0, 1.30), 22.5), (38, (.50, 3.35, 1.62), (-.16, 8.3, 1.20), 24), (55, (.74, 5.45, 1.62), (-.40, 8.4, 1.16), 26)], F)
W.finish(); A.render_block(s, mode, KEYF, __file__)
