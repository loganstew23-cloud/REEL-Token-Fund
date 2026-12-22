"""SHOT 14 (49.36-53.17 s, F46): And behind us, the stars were going out, one by one.
Back porch at the garden edge. We turn round slowly. From the middle of the sky an edgeless black hole eats the stars and the nebula; the last three big stars flare and die on @35 @37 @41.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame>[,<frame>...] [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, space as S, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 46; KEYF = dict(a=5, b=26, c=38); rad = math.radians
s = W.setup('above', spp, pct); T.anim_setup(F); CE = Vector((.02, 1, .36)).normalized()
Q.sky_extra(CE, [(1, -14), (17, -14), (24, 4), (31, 20), (36, 27), (42, 30), (F + 2, 31)], .95)
def die(t, r): return None if t > 43 else 18.5 + 15.5 * min(1, (t / 40) ** .62 * r.uniform(.86, 1.06) + r.uniform(-.03, .03))
Q.star_field(4300, 9000, (5, 15), -2, CE, die, 70, 2, (CE, 48))
for d, sz, f in (((-.15, 1, .50), 58, 35), ((.17, 1, .61), 62, 37), ((.015, 1, .40), 74, 41)): Q.last_star(d, sz, f, ('#cfe4ff', '#ffd9c0', '#fff4d0')[(f - 35) // 2 % 3], F=F)
W.ash_deck(-62, F, 260, (-520, 520), (10, 1300), (30, 72), drift=(-16, 0))
D = Q.back_deck()
G = W.garland((-3.2, 1.02, 1.62), (3.2, 1.02, 1.62), 9, .26, D, 'gr', .55)
PM = Q.paper_mat(); [Q.skin(g, PM) for g in G]
for k, g in enumerate(G): [A.key_obj(g, f, rot=(5 * math.sin(f * .21 + k), 7 * math.sin(f * .26 + k * .8), 0)) for f in range(1, F + 3, 5)]
for sx in (-1, 1):
    l = W.lantern(f'hang{sx}', (sx * 1.92, 1.1, 2.98), D, '#ffc45a', 1.35, 0, .42); Q.skin(l, PM); [A.key_obj(l, f, rot=(0, sx * 5 * math.sin(f * .19 + sx), 0)) for f in range(1, F + 3, 5)]
    Q.warm_lamps(None, F, W.light(f'hl{sx}', (sx * 2.4, .7, 2.75), 95, '#ffb45a', .3, D), 95)
fill = W.light('Face', (.2, -2.3, 2.9), 42, '#ffc890', .7)
# ---- the city: warm windows only at the frame edges
r = random.Random(3)
for k, (x, y, z, i, q) in enumerate(((-13.5, 33, -6, 1, 1.0), (15.5, 40, -9, 6, 1.0), (-17, 74, 4, 4, 1.0), (24, 92, 6, 3, 1.05), (-31, 140, -14, 8, 1.1), (39, 165, -16, 5, 1.2), (-52, 230, 10, 2, 1.2), (66, 260, 16, 7, 1.2), (-12, 250, -40, 9, 1.2), (20, 330, -44, 0, 1.3))): W.bob(W.float_house(i, (x, y, z), q, r.uniform(-30, 30)), F, k * 1.7)
for (p, q, n) in (((-10, 32, 1.8), (-13, 72, 8), 9), ((13, 40, 0), (21, 90, 9), 9)): W.garland(p, q, n, 3.5, None, f'cg{n}{p[0]}', 2.4)
# ---- me: turns head, then body; the kid grabs my sleeve
m = W.me(); MX, MY, Z = .44, .10, .5
for f, p, rz, ov in [(1, 'idle', 14, dict(head=(-4, -8, 0))), (4, 'idle', 14, dict(head=(-6, 6, 4))), (6, 'idle', 22, dict(head=(-4, 44, 0), body=(0, 8, 0))), (8, 'stand', 78, dict(head=(-4, 40, 0), rl=(16, 4), rk=26, la=(12, 12), ra=(-8, 10))), (10, 'stand', 138, dict(head=(-6, 24, 0), ll=(14, 4), lk=22, la=(-8, 12), ra=(10, 10))), (12, 'stand', 172, dict(head=(-10, 4, 0), la=(6, 9), ra=(6, 9))), (18, 'stand', 175, dict(head=(-16, 0, 0), la=(8, 9), ra=(8, 9))),
                     (23, 'stand', 175, dict(head=(-22, 3, 2), la=(8, 9), ra=(14, 14), re=24)), (27, 'stand', 177, dict(head=(-18, 0, 0), la=(8, 9), ra=(20, 16), re=34, body=(-4, 0, 0))), (30, 'stand', 214, dict(head=(8, 84, 0), la=(8, 9), ra=(14, 12), re=24)), (33, 'stand', 214, dict(head=(10, 84, 0), la=(8, 9), ra=(12, 12), re=20)), (36, 'stand', 178, dict(head=(-18, 0, 0), la=(8, 9), ra=(12, 12), re=20)), (40, 'stand', 178, dict(head=(-20, 0, 0), la=(8, 9), ra=(12, 12), re=20)), (42, 'stand', 178, dict(head=(-10, 0, 3), body=(-7, 0, 0), la=(8, 9), ra=(24, 22), re=44)), (46, 'stand', 178, dict(head=(-12, 0, 2), body=(-5, 0, 0), la=(8, 9), ra=(20, 18), re=36))]: A.plant(m, f, (MX, MY, Z), rz, p, None, Z, **ov)
for f, e in ((1, 'smile'), (4, 'flat'), (6, 'worried'), (11, 'shock')): m.face(f, e)
Q.fix_looks(m); Q.flutter(m, F, 7, 12)
k = W.kid(); Q.fix_looks(k); KX = -.56

def grab(f, rz, hd):
    s.frame_set(f); bpy.context.view_layer.update(); p = m.el['L'].matrix_world @ Vector((0, 0, -.30 * m.U)); p += Vector((-.15, -.13, 0)); k.place((KX, MY + .02, Z), rz); q = A.reach_grid(k, 'R', p, range(-40, 91, 10), range(10, 91, 8), (0, 15, 30, 45), head=hd); print('DBG reach', f, [round(x, 2) for x in q]); return dict(ra=(q[1], q[2]), re=q[3])
GR = grab(20, 176, (-8, 0, 0)); G2 = grab(32, 146, (-22, -80, 0)); GA = (GR['ra'][0] * .6, GR['ra'][1] * .6)
for f, x, rz, ov in [(1, KX, 32, dict(la=(6, 8), ra=(6, 8), head=(-16, 20, 0))), (6, KX, 32, dict(la=(6, 8), ra=(6, 8), head=(-16, 24, 0))), (9, KX, 90, dict(la=(10, 10), ra=(-6, 10), ll=(16, 3), lk=24, head=(-10, 14, 0))), (12, KX, 160, dict(la=(-6, 10), ra=(20, 20), rl=(14, 3), rk=22, head=(-10, 0, 0))), (15, KX, 176, dict(la=(6, 8), ra=GA, re=30, head=(-16, 0, 0))), (17, KX, 176, dict(la=(6, 8), head=(-20, 0, 0), **GR)), (27, KX, 176, dict(la=(10, 10), le=20, head=(-22, 0, 4), **GR)), (30, KX, 146, dict(la=(10, 10), le=20, head=(-22, -80, 0), **G2)), (33, KX, 146, dict(la=(10, 10), le=20, head=(-22, -80, 0), **G2)),
                 (37, KX, 176, dict(la=(10, 10), le=20, head=(-20, 0, 0), **GR)), (41, KX, 176, dict(la=(10, 10), le=20, head=(-20, 0, 0), **GR)), (43, KX, 176, dict(la=(44, -16), le=70, head=(4, -10, 0), body=(6, 0, 0), **GR)), (46, KX, 176, dict(la=(44, -16), le=70, head=(0, -10, 0), body=(5, 0, 0), **GR))]: A.plant(k, f, (x, MY + .02, Z), rz, 'stand', None, Z, **ov)
for f, e in ((1, 'smile'), (7, 'open'), (14, 'worried')): k.face(f, e)
cam = T.camera((0, -5, 2), (0, 0, 3), 27)
def path(f):
    t = T.ease(f / (F + 2)) * .75 + .25 * f / (F + 2); loc = Vector((-.02, Q.lerp(-4.75, -3.45, t), Q.lerp(1.72, 1.92, t))); el = rad(Q.lerp(11.5, 14.5, t)); return loc, loc + Vector((.02, math.cos(el), math.sin(el))) * 10, 27
for f in range(1, F + 3, 2): loc, tg, le = path(f); T.cam_key(cam, f, loc, tg, lens=le)
W.finish()
for q in mode.split(','): A.render_block(s, q, KEYF, __file__)
