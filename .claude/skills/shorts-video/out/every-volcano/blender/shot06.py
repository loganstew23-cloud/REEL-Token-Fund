"""SHOT 06 (F54): Kids walked to school on rope bridges. We cooked dinner over a volcano.
One long glide to the left: beside four kids running over a rope bridge to the flying school, past a balloon, to my winch: the soup pot goes down into a crater.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 54; KEYF = dict(a=14, b=38, c=50); rad = math.radians
s = W.setup('sky', spp, pct); Q.bluer_sky(); W.lava_sea(F=F); W.underlight(); T.anim_setup(F)
Z = -262
for k, (x, y, h, R, lk) in enumerate(((60, 210, 80, 84, 2), (-10, 330, 110, 112, 1), (120, 430, 150, 150, 2), (-60, 520, 150, 150, 2))): Q.burn_volcano(f'S{k}', (x, y, Z), h, R, k + 1, lk, F, .34, .95, 12, hi=k < 2, top_z=1.0)
Q.scorched([(20, 130, 28), (80, 130, 26), (110, 260, 34), (10, 230, 30), (-40, 240, 34)], -260)
for k, (x, y, h, R, lk) in enumerate(((330, 1150, 500, 450, 1), (-120, 1300, 520, 470, 2), (-560, 1500, 560, 520, 1), (700, 1900, 640, 600, 2), (80, 2300, 640, 600, 1))): Q.burn_volcano(f'B{k}', (x, y, Z), h, R, k + 7, lk, F, .36, .9, 16, hi=k < 2, drift=(.22, 0), top_z=1.7)
# ---- kids on the rope bridge (it sways), garden stop, second bridge, school
sw = B.empty('Sway', (0, 0, 0)); pos = W.bridge('brA', (43, 5.4, 1.7), (24.6, 6.4, 1.05), .8, 1.7, sw)
for f in range(1, F + 6, 3): A.key_obj(sw, f, (0, 0, .03 * math.sin(f * .7)), (.5 * math.sin(f * .42), 0, 0))
KID = [(2, '#3f8fe8', '#ffe066', 1.26), (3, '#ff5d8f', '#fff4dc', 1.18), (7, '#ff8a3d', '#ffe066', 1.32), (4, '#5fcf62', '#ff4f6d', 1.14)]
def lane(x0, side, v=.315):
    def p(f): x = x0 - v * (f - 1); t = max(0, min(1, (43 - x) / 18.4)); q = pos(t); q.x = x; return Vector((x, q.y + side, q.z + .035))
    return p
for j, (i, c1, c2, hh) in enumerate(KID):
    c = W.folk(i, f'sk{j}', hh); c.root.parent = sw; Q.backpack(c, c1, c2); x0 = (34.2, 35.4, 36.5, 37.7)[j]; sd = (-.30, .32, -.28, .30)[j]
    if j == 0:                                                                                                  # the first one runs backwards and waves the others on
        Q.run_on(c, 1, 41, lane(x0, sd), 62, 34, 55, 40, .05, -4, 8, lambda f: dict(ra=(20 + 8 * math.sin(f), 128 + 26 * math.sin(f * 1.5)), re=28, head=(-4, -20, 0)), -1); c.face(1, 'grin')
    else: Q.run_on(c, 1, 41, lane(x0, sd), -78, over=lambda f, j=j: dict(head=(-6, 34 + 10 * math.sin(f * .3 + j * 2), 0), **(dict(ra=(150, 22), re=14) if j == 2 and f > 9 else {}))); c.face(1, ['', 'smile', 'open', 'grin'][j])
g = Q.isle('Stop', (20, 8.6, 1.0), 10, 9, [(-2.5, 2.5, 13, 3.4), (3.4, 2.6, 14.5, 3.8)], 2); W.put(W.tree_mesh(1), (3.0, 1.8, 0), (0, 0, 1), .8, g); W.put(W.tree_mesh(0), (-3.4, 1.4, 0), (0, 0, 1), .7, g); W.flowers([(-4 + .55 * k, -3.6 + .35 * (k % 3)) for k in range(15)], 0, g); W.tufts(70, (-4, 4), (-3.8, 2), 2, 0, g, 0)
pB = W.bridge('brB', (20.5, 12.6, 1.0), (19.5, 31.6, 2.5), 1.0); Q.wavers([(*pB(t), 175) for t in (.25, .5, .8)], 31, .78)
sc = Q.isle('SchI', (19, 44, 2.5), 32, 26, [(-13, 8, 24, 7.0), (13, 9, 27, 7.6)], 0); W.school(sc, (0, 3, 0), 6); Q.swing(W.H['bell'], F, 30); W.bob(sc, F, 1, .15, .3)
Q.wavers([(x, y_, 0, q) for x, y_, q in ((-9, -8, 10), (-6.5, -9.5, -20), (-3.5, -8, 30), (3, -9, -15), (5.5, -10, 25), (8, -8, -30), (11, -5, 0))], 71, .85, sc)
for j, (px, py) in enumerate(((-13, -4), (13.5, 2), (-12, 3))): W.put(W.tree_mesh(j), (px, py, 0), (0, 0, j), .9, sc)
r = random.Random(4)
for j, (x, y, z, i, rz) in enumerate(((44, 34, 7, 1, -20), (54, 62, -10, 5, -10), (34, 74, 16, 6, 10), (60, 90, 24, 8, -14), (0, 72, 12, 7, 12), (-9, 46, -9, 3, 18), (-24, 74, 2, 2, 20), (-16, 104, 26, 9, 8), (22, 110, 32, 0, 0), (44, 128, 4, 4, -8), (-40, 118, 14, 1, 16), (78, 130, 10, 2, -20), (6, 150, 14, 8, 4), (-50, 160, 34, 5, 12))):
    o = W.float_house(i, (x, y, z), 1.0, rz, name=f'c{j}'); W.bob(o, F, j * 1.7, .3, .9); Q.wavers([(-3.2 + 2.6 * q + r.uniform(-.5, .5), -1.5, 0, r.uniform(-25, 25)) for q in range(3)], j * 5, 1.1, o)
for j, (p, q) in enumerate((((44, 32, 14), (32, 38, 13)), ((8, 40, 12), (-9, 45, 1)))): Q.bunting(p, q, 1.6, 24, .8 if j < 2 else .42, None, f'bt{j}', j)
Q.basket(6, (17.7, 2.9, -1.4), .74, F, (.4, 0, .8)); Q.basket(7, (36, 22, -7), 1.0, F, (-2, 0, 2)); Q.basket(8, (2, 30, 7), 1.0, F, (3, 0, 1))
W.city(F, 100, 5, False, False, False)
# ---- our house: winch on the look-out deck, crater right below
h = W.my_house(fly=True); P = W.porch_set(h); Q.side_deck(h); w = Q.winch(h); WX = 9.2
v = W.volcano('Cook', (12.0, -1.6, -65.5), 60, 82, 3, 1, cap=False, ns=150, nr=48); W.key_val(v['mat'], 'Reach', 1, .015)
pl = W.lava_mat('Pool', .55, .30, 1.1); W.flow(pl, F, (1.2, .5)); T.cyl('PoolD', 8.8, 8.8, .1, (12.0, -1.6, -8.4), pl, seg=48); Q.bubbles((11.2, -2.4, -8.35), 7.0, F); W.light('PoolL', (11.6, -4.2, -5.6), 1500, '#ff7a2a', 1.6)
Q.steam((13.0, 2.5, -8), -30, F, 5, 1.0, .26, 4.5, 'crs', Q.soft_mat('SteamH', '#ffc9a0', .34, .3), None, 26)
sg = B.empty('RopeTop', w['tip'], h); rp = T.cyl('PotRope', .024, .024, 1, (0, 0, 0), W.M('Rope', '#e8c890', .9), seg=6)
for q in rp.data.vertices: q.co.z -= .5
rp.parent = sg; pt, pm = Q.pot(); pt.parent = sg
def drop(f): return .75 + 3.45 * T.ease(max(0, min(1, (f - 24) / 19.0)))
for f in range(1, F + 3, 2):
    d = drop(f); A.key_obj(pt, f, (0, 0, -d), (0, 0, 12 * math.sin(f * .2))); A.key_obj(rp, f, scale=(1, 1, d)); k_ = 3.2 * math.sin(f * .42); A.key_obj(sg, f, rot=(k_ * .4, k_, 0)); A.key_obj(w['crank'], f, rot=(-(d - .75) * 330, 0, 0))
for f, x in ((1, 0), (38, .05), (44, .9), (54, 1.0)): W.key_val(pm, 'Hot', f, x)
Q.steam(Vector((0, 0, -.62)), 40, F, 11, .30, .15, .30, 'pst', Q.soft_mat('SteamS', '#ffe9da', .55, .16), pt, 13)
m = W.me(); k = W.kid(); m.root.parent = h; k.root.parent = h; U = m.U
th = B.rbox('thumb', (.30 * U, .56 * U, .30 * U), (0, -.62 * U, -.80 * U), W.M('skin#e8b98a', '#e8b98a'), m.el['R'], .08 * U)
for f, z_ in ((1, .001), (45, .001), (47, 1)): A.key_obj(th, f, scale=z_)
C = Vector((WX, -2.55, 1.42))
def grip(f): t = rad(-(drop(f) - .75) * 330); return C + Vector((-.62, -math.sin(t) * .24, math.cos(t) * .24 + .10))
for f in range(1, 43, 2): Q.act(m, f, (WX - .22, -1.93, .5), 4, 'stand', grip(f), (WX + .38, -2.42, 1.62), None, body=(9 + 4 * math.sin(rad((drop(f)) * 330)), 0, 0), head=(4, 12, 0), rl=(-14, 4), ll=(12, 4), lk=10, rk=6)
Q.act(m, 44, (WX - .22, -1.93, .5), 8, 'stand', grip(44), (WX + .38, -2.42, 1.62), None, body=(16, 0, 0), head=(16, 0, 0), rl=(-14, 4), ll=(12, 4), lk=10, rk=6)
for f, ov in ((47, dict(ra=(58, 34), re=40, head=(-10, 22, 5), body=(-2, 6, 0))), (50, dict(ra=(68, 34), re=34, head=(-4, 24, -4), body=(0, 6, 0))), (54, dict(ra=(62, 34), re=38, head=(-8, 24, 5), body=(-2, 6, 0)))): Q.act(m, f, (WX - .22, -1.93, .5), 14, 'stand', None, (WX + .38, -2.42, 1.62), None, **ov)
for f, e in ((1, 'determined'), (30, 'smile'), (43, 'happy'), (47, 'grin')): m.face(f, e)
Q.tailflap(m, F)
B.rbox('crate', (.75, .62, .34), (10.05, -2.45, .67), W.two('CrateW', '#d9a05a', '#b5793c', 3, .8), h, .03); Q.bowl(k, 'L', 90, '#7a5cf0'); Q.bowl(k, 'R', 90, '#ff4f6d')
for q, f in enumerate(range(1, 58, 4)): up = .10 if q % 2 and f > 30 else 0; k.at(f, (10.05, -2.45, .84 + up), 14, 'stand', None, la=(58, 16), le=32, ra=(58, 16), re=32, head=(6 if f < 44 else -8, -14 if 30 < f < 44 else 16, 6 if q % 2 else -6), lk=0 if up else 12, rk=0 if up else 12, ll=(0 if up else 6, 0), rl=(0 if up else 6, 0))
for f, e in ((1, 'open'), (44, 'grin')): k.face(f, e)
W.light('cookF', (11.6, -5.6, 2.6), 170, '#ffd2a0', .9, h); W.light('kidsF', (31, 0, 3.4), 160, '#ffe0c0', 1.2)
cam = T.camera((0, -12, 2), (0, 0, 3), 26); ez = T.ease
def path(f):
    t = max(0, min(1, (f - 14) / 28.0)); g = .3 * t + .7 * t * t * (3 - 2 * t)   # slow long glide (was a 1 s whip)
    A1 = Vector((36.3 - .315 * (f - 1), .1, 2.75)); A2 = Vector((13.1 - .02 * (f - 40), -8.2 + .03 * (f - 40), 3.0)); loc = A1.lerp(A2, g); y = max(0, min(1, (f - 12) / 27.0)); yaw = 7 + 27.5 * (.3 * y + .7 * y * y * (3 - 2 * y)); pitch = -6 - 17 * g
    d = Vector((-math.sin(rad(yaw)) * math.cos(rad(pitch)), math.cos(rad(yaw)) * math.cos(rad(pitch)), math.sin(rad(pitch)))); return loc, loc + d * 50, 26 - .8 * g
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
