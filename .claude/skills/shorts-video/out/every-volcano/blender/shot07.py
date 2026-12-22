"""SHOT 07 (F58): Then the ash covered the sun, and it started to snow. The snow was black.
Golden evening on the look-out deck; a wall of ash rolls over the sun and the light dies. Flakes fall. I turn round and hold out my hand: they are black.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 58; KEYF = dict(a=9, b=30, c=54); rad = math.radians
s = W.setup('ash', spp, pct); W.lava_sea(F=F); W.underlight(power=1.5); T.anim_setup(F)
Z = -262
for k, (x, y, h, R, lk) in enumerate(((60, 230, 90, 90, 1), (-20, 330, 110, 112, 2), (110, 400, 130, 130, 2))): Q.burn_volcano(f'S{k}', (x, y, Z), h, R, k + 1, lk, F, .30, .95, 10, hi=k < 1, top_z=1.0)
PM = (W.puff_mat('PlumeHot', '#7a3350', '#ffbd9c', '#ff6420'), W.puff_mat('AshWall', '#2c1f52', '#a56a9c', None, .12))
Q.burn_volcano('B0', (-190, 560, Z), 330, 270, 8, 1, F, .3, .9, 12, hi=True, top_z=1.2, mats=PM); Q.burn_volcano('B1', (250, 590, Z), 350, 290, 9, 2, F, .3, .9, 12, hi=True, top_z=1.2, mats=PM)
Q.sun_disc((230, 2500, 1080), 215)
Q.ash_wall(F, 640, ((1, -215), (9, -60), (13, 40), (18, 200), (26, 420), (60, 560)), 150)
dk = Q.ash_wall(F, 300, ((1, -520), (10, -330), (20, 60), (28, 330), (60, 420)), 46, 9, (150, 235), W.puff_mat('AshDeck', '#2f2258', '#8a5aa8', None, .10), (36, 62), 330, 700)
Q.houses([(23, 30, -9, 1, -16), (-8, 34, 3, 3, 16), (12, 56, -14, 5, 8), (31, 62, 6, 7, -18), (-16, 74, -8, 2, 18), (3, 88, 14, 6, 2), (48, 96, -6, 0, -22), (22, 104, 20, 9, -6), (-34, 118, 16, 1, 18), (8, 136, 0, 8, 4), (56, 142, 24, 2, -14), (-14, 160, 26, 4, 10), (34, 172, 6, 3, -8), (74, 186, 6, 5, -20), (-48, 190, 0, 7, 16), (14, 210, 34, 1, 0)], F)
for j, (p, q, sg) in enumerate((((19, 36, -9), (14, 53, -14), .8), ((17, 60, -14), (28, 62, 6), 1.2), ((-5, 42, 3), (7, 56, -14), 1.2), ((-10, 46, 3), (-14, 71, -8), 1.4))): pos = W.bridge(f'br{j}', p, q, sg); W.garland(Vector(p) + Vector((0, 0, 2.6)), Vector(q) + Vector((0, 0, 2.6)), 8, 1.0, None, f'g{j}', 1.5); Q.wavers([(*pos(t), 0) for t in (.3, .6)], 90 + j)
W.city(F, 70, 5, False, False, False)
h = W.my_house(fly=True); W.porch_set(h); Q.side_deck(h)
T.cyl('pole', .06, .05, 3.0, (10.45, -.10, 1.9), W.M('TrimW', '#fffdf6', .5), seg=10).parent = h; W.garland((5.05, -.12, 3.15), (10.45, -.12, 3.3), 7, .32, h, 'gp', .95); W.garland((10.45, -.12, 3.3), (10.5, -3.1, 2.9), 3, .15, h, 'gq', .9) if False else None
# ---- me and my sister: watch the sun go, then the first flakes make us turn round
m = W.me(); k = W.kid(); RL = dict(la=(52, 10), ra=(52, 10), le=22, re=22); X0, X1 = 8.45, 8.86; HT = Vector((8.94, -2.16, 1.44))
HP = dict(la=(6, 10), le=14, ra=(52, -20), re=40)
for f, x, y, rz, p, ov in ((1, X0, -.62, 180, 'stand', dict(RL, head=(-6, -10, 0))), (10, X0, -.62, 180, 'stand', dict(RL, head=(-9, 4, 0))), (16, X0, -.64, 180, 'stand', dict(RL, head=(-14, 0, 0), body=(-4, 0, 0))), (23, X0, -.70, 180, 'stand', dict(la=(20, 10), ra=(20, 10), le=30, re=30, head=(-22, 0, 0))), (29, X0, -.80, 196, 'stand', dict(la=(10, 12), ra=(14, 10), head=(-30, 18, 0), ll=(8, 4), rl=(-8, 4), lk=10)), (33, X0 + .12, -1.05, 270, 'stand', dict(la=(10, 12), ra=(20, 10), head=(-26, 20, 0), ll=(-14, 4), rl=(16, 4), rk=20)), (37, X1, -1.35, 345, 'stand', dict(la=(8, 12), ra=(30, 0), re=40, head=(-24, 0, 0), ll=(10, 4), rl=(-6, 4))), (40, X1, -1.45, 385, 'stand', dict(la=(6, 10), le=14, ra=(40, 6), re=70, head=(-12, -14, 0), ll=(6, 4), rl=(-4, 4)))):
    m.root.location = (x, y, .5); A.plant(m, f, (x, y, .505), rz, p, None, **ov)
for f, hd in ((42, (0, -16, 0)), (45, (8, -20, 0)), (49, (13, -20, 0)), (53, (13, -18, 0)), (58, (2, -32, 4))): Q.act(m, f, (X1, -1.45, .505), 392, 'stand', HT + Vector((0, 0, -.03 if f == 42 else 0)), None, None, la=(6, 10), le=14, head=hd, body=(3, 0, 0))
for f, e in ((1, 'smile'), (13, 'open'), (18, 'worried'), (30, 'open'), (37, 'smile'), (46, 'open'), (50, 'worried'), (54, 'shock')): m.face(f, e)
Q.tailflap(m, F)
KR = dict(la=(70, 6), ra=(70, 6), le=18, re=18); KX = 9.74
for f, x, y, rz, p, ov in ((1, KX, -.55, 180, 'point', dict(la=(70, 6), le=18, ra=(96, 6), head=(-8, 8, 0))), (10, KX, -.55, 180, 'point', dict(la=(70, 6), le=18, ra=(100, 0), head=(-10, 0, 0))), (17, KX, -.55, 180, 'stand', dict(KR, head=(-12, 0, 0))), (24, KX, -.62, 180, 'stand', dict(la=(20, 20), ra=(20, 20), le=60, re=60, head=(-26, 0, 0))), (30, KX, -.85, 120, 'stand', dict(la=(30, 30), ra=(30, 30), head=(-30, 0, 0), ll=(12, 0), rl=(-12, 0))), (35, KX + .02, -1.15, 20, 'stand', dict(la=(40, 46), ra=(40, 46), le=20, re=20, head=(-36, 0, 0), ll=(-12, 0), rl=(12, 0))), (39, KX, -1.30, -4, 'stand', dict(la=(30, 60), ra=(30, 60), le=20, re=20, head=(-40, 6, 6))), (44, KX, -1.30, -8, 'stand', dict(la=(30, 60), ra=(30, 60), le=20, re=20, head=(-40, -6, -6))), (47, KX, -1.30, -8, 'stand', dict(la=(20, 20), ra=(55, -6), le=20, re=88, head=(4, 0, 0))), (52, KX, -1.30, -10, 'stand', dict(la=(20, 20), ra=(55, -10), le=30, re=96, head=(12, -10, 0))), (58, KX, -1.30, -12, 'stand', dict(la=(30, 10), ra=(55, -10), le=60, re=92, head=(-6, -24, 4)))):
    A.plant(k, f, (x, y, .505), rz, p, None, **ov)
for f, e in ((1, 'grin'), (13, 'open'), (18, 'worried'), (32, 'open'), (47, 'open'), (50, 'worried')): k.face(f, e)
u = k.U; tg = B.rbox('tongue', (.24 * u, .42 * u, .07 * u), (0, -.80 * u, .30 * u), W.M('Tongue', '#ff6f8f', .4), k.head, .03 * u); tg.rotation_euler = (rad(14), 0, 0)
for f, z in ((1, .001), (36, .001), (38, 1), (49, 1), (51, .001)): A.key_obj(tg, f, scale=z)
fl = Q.put(Q.flake_mesh(1), (0, -.86 * u, .37 * u), (0, 0, 1), .001, k.head); [A.key_obj(fl, f, scale=z) for f, z in ((1, .001), (44, .001), (45, .035), (49, .035), (51, .001))]
# ---- black snow: the first flakes reach the deck at f29; hero flakes land on my hand from f43
for q, (ar, zz, n_, sz, fa) in enumerate((((3, 17, -2.6, 3), (11.6, 14), 520, (.020, .042), .25), ((-6, 28, 3, 14), (35, 39), 900, (.035, .075), .60), ((-22, 46, 14, 34), (58, 62), 1100, (.07, .14), 1.05))): W.black_snow(F, ar, zz, n_, sz, fa, q + 1, '#120c1a', (.03, 0))
bpy.context.scene.frame_set(48); bpy.context.view_layer.update(); hm = m.el['R'].matrix_world.copy(); r = random.Random(3); hv = m.U
for j, (f, dx, dz) in enumerate(((43, .05, .02), (45, -.24, -.08), (47, .26, .10), (49, -.08, .14), (50, .20, -.12), (52, -.28, .12), (53, .02, -.14), (55, .32, .0), (57, -.16, .0))): Q.hero_flake(j, hm @ Vector((dx * hv, -(.462 + .006 * j) * hv, (-.86 + dz) * hv)), f, 14, r.uniform(.026, .042), None, hm.to_3x3() @ Vector((0, -1, 0)))
import bmesh
for g in range(8):                                                                                                 # ash that stays on rail and planks, more and more
    bm = bmesh.new(); q_ = random.Random(g)
    for _ in range(180):
        p = Vector(((q_.uniform(5.3, 10.5), q_.uniform(-3.0, -.2), .512) if _ % 3 else (q_.uniform(5.3, 10.5), -.06 + q_.uniform(-.04, .04), 1.372))); sz = q_.uniform(.007, .019); bm.faces.new([bm.verts.new(p + Vector((math.cos(j) * sz * q_.uniform(.6, 1.2), math.sin(j) * sz, .001 * g))) for j in range(6)])
    o = T.mesh_obj(f'lay{g}', bm, W.M('BlackFlake', '#120c1a', .85, haze=False)); B.show(o, 1, False); B.show(o, 34 + g * 3, True)
Q.dust(32, 58, .8)
# ---- light: gold that dies, then lanterns
L1 = W.light('faceW', (9.7, -3.3, 3.3), 0, '#ffc48a', .7); L2 = W.light('lanW', (8.2, -.7, 2.9), 0, '#ffa850', .5); L3 = W.light('rimV', (6.4, -3.4, 2.2), 0, '#8f8cff', .8); L4 = W.light('sunBack', (12.5, 5.5, 6.5), 0, '#ffb45a', 1.0)
for l, V in ((L1, ((1, 60), (12, 55), (22, 26), (34, 50), (58, 88))), (L2, ((1, 0), (14, 0), (24, 60), (58, 70))), (L3, ((1, 0), (12, 0), (24, 60), (58, 60))), (L4, ((1, 900), (12, 900), (19, 0), (58, 0)))):
    for f, e in V: l.data.energy = e; l.data.keyframe_insert('energy', frame=f)
cam = T.camera((0, -12, 2), (0, 0, 3), 26); ez = T.ease
def path(f):
    t = max(0, min(1, (f - 1) / 50.0)); g = .35 * t + .65 * ez(max(0, min(1, (f - 8) / 40.0))); loc = Vector((10.5, -8.0, 3.5)).lerp(Vector((9.02, -3.62, 2.50)), g); tgt = Vector((9.9, 30, 5.6)).lerp(Vector((9.18, 1.2, .98)), ez(max(0, min(1, (f - 20) / 24.0)))); d = (tgt - loc).normalized(); return loc, loc + d * 10, 25 + 1.5 * g
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
Q.lantern_look(((1, .75), (12, .75), (22, 1.45))); Q.nightfall(10, 21)
W.finish(); A.render_block(s, mode, KEYF, __file__)
