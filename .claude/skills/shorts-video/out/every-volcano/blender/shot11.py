"""SHOT 11 (40.40-43.24 s, F34): The stars were still there. But they were moving.
The house breaks up through the ash deck, the city pops out behind like corks. Me + kid step to the garden rail, heads tip back, star light on the faces. @22 all the stars slide sideways together; our heads follow.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time()
import world as W, space as S, kit_q3 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 34; KEYF = dict(a=4, b=18, c=33); rad = math.radians; M = W.M
s = W.setup('above', spp, pct); W.ash_deck(-62, F, 260, (-300, 700), (-60, 1300), (30, 62)); st = S.stars(3800, 9000, (7, 19), up=-6, big=80); Q.nebula(st)
h = W.my_house(fly=True); W.garland((-4.7, -3.16, 3.12), (0, -3.16, 3.12), 6, .22, h, 'gA', .75); W.garland((0, -3.16, 3.12), (4.7, -3.16, 3.12), 6, .22, h, 'gB', .75)
RAIL = [(1.9, -6.02, 0), (3.6, -5.95, 0), (5.2, -5.45, 0), (6.4, -4.35, 0)]; Q.edge_rail(RAIL, .74, h); la = Q.paper_lantern('RailL', (6.4, -4.35, 1.28), 1.0); la.parent = h
W.H['porch_fill'].data.energy = 120; W.light('porch', (0, -2.4, 2.7), 260, '#ffb45a', .4, h); W.light('side', (6.1, -3.7, 1.7), 60, '#ffb45a', .2, h); W.light('star', (1.6, -10.8, 4.2), 700, '#a9c4ff', 1.6, h)
T.anim_setup(F)
# ---- house bursts up out of the ash, overshoots a little, settles
HZ = [(1, -15.5), (2, -12.2), (3, -8.6), (4, -5.0), (5, -2.0), (6, .1), (7, 1.2), (8, 1.6), (10, 1.2), (12, .5), (15, 0), (19, .12), (24, 0), (29, .12), (36, 0)]
for f, z in HZ: A.key_obj(h, f, (0, 0, z), (0, 1.6 * math.sin(f * .7) * math.exp(-f / 10), 0))
def hz(f):
    for (p, u), (q, v) in zip(HZ, HZ[1:]):
        if f <= q: return u + (v - u) * T.ease((f - p) / (q - p))
    return 0
# ---- near ash: soft floor; puffs above the house get shoved aside and roll off
r = random.Random(12); m = W.puff_mat('AshTop', '#3a2a78', '#9a72cc', None, .12)
for k in range(150):
    x, y = r.uniform(-46, 95), r.uniform(-40, 110); d = math.hypot(x, y - 1)
    if d < 11 or (y < -9 and abs(x) < 6 + (-y - 9) * .2 and y > -30 and False): continue
    sz = r.uniform(5, 10); W.put(W.puff_mesh(k, m), (x, y, -14.5 + r.uniform(-1.5, 1.5) - (2.5 if y < -8 else 0)), (k, k * 2, k * 3), (sz, sz, sz * .7))
for k in range(34):
    a_ = k * 2.4; d0 = r.uniform(1, 9.5); d1 = 10.5 + r.uniform(0, 5); sz = r.uniform(2.2, 4.6) * (.62 if math.sin(a_) < -.2 else 1); o = W.put(W.puff_mesh(k, m), (0, 0, 0), (k, k, k), sz); f0 = 1 + 2.2 * r.random(); z0 = (-11.0 if math.sin(a_) < -.2 else -9.5) + r.uniform(-1, 1.5); up = r.uniform(3, 7)
    for f, u in ((1, 0), (f0, 0), (f0 + 2, .45), (f0 + 5, .85), (f0 + 9, 1.0), (F + 2, 1.12)): dd = d0 + (d1 - d0) * u; A.key_obj(o, f, (math.cos(a_) * dd, 1 + math.sin(a_) * dd, z0 + up * math.sin(math.pi * min(1, u)) - 2.5 * u), (57 * k + 120 * u, 57 * k, 57 * k), sz)
for k in range(22):                                                                    # wisps clinging to roof + garden edge, sliding off
    x, y, z = ((-1) ** k * r.uniform(5.0, 6.8), r.uniform(-5.4, 5), r.uniform(-1.2, .3)) if k % 2 else (r.uniform(-5, 5), r.uniform(0, 8), 8.6); sz = r.uniform(.45, 1.1); o = W.put(W.puff_mesh(k, m), (x, y, z), (k, k, k), sz); f0 = 4 + r.uniform(0, 5); dx = math.copysign(1, x)
    for f in range(1, 24):
        t = max(0, f - f0); A.key_obj(o, f, (x + dx * .28 * t, y - .04 * t, z + hz(min(f, f0)) + (.12 * t if t else 0) - .05 * t * t), (57 * k + 14 * t, 40 * k, 9 * t), max(.001, sz * (1 - t / 13)))
# ---- the city pops out like corks
for i, (k, x, y, z, rz, f0) in enumerate(((4, 34, 30, -4, -24, 4), (1, 47, 52, 3, 12, 7), (6, 33, 70, -3, 8, 5), (3, 74, 66, 2, -14, 10), (2, 62, 104, 6, 16, 8), (9, 100, 120, -2, -20, 12), (5, 50, 150, 4, 18, 11), (7, 122, 160, 9, 0, 14), (0, 84, 190, 2, 10, 13), (8, 150, 230, 6, 10, 9), (4, 40, 230, 8, 0, 15), (1, 118, 280, 4, 0, 12), (6, -14, 40, 2, 10, 6), (3, -30, 70, 5, 10, 9))):
    e = W.float_house(k, (x, y, -50), 1.0, rz)
    for f in range(1, F + 3): t = f - f0; w = -46 * max(0, 1 - max(0, t) / 5) ** 1.5 if t < 5 else 2.2 * math.exp(-(t - 5) / 4) * math.cos((t - 5) * .55 - 1.57); A.key_obj(e, f, (x, y, z + w + .3 * math.sin(f * .18 + i)), (0, 2 * math.sin(f * .3 + i) * math.exp(-max(0, t) / 14), rz))
    for j in range(4): a_ = j * 1.6 + i; sz = 4.5 + y / 60; o = W.put(W.puff_mesh(i + j, m), (x + 5 * math.cos(a_), y + 5 * math.sin(a_), -12), (j, i, 0), sz); [A.key_obj(o, f, (x + q * math.cos(a_), y + q * math.sin(a_), zz), (0, 57 * j + 60 * q / 12, 0), sz) for f, q, zz in ((1, 4, -14), (f0 + 1, 4, -13), (f0 + 3, 7, -6.5), (f0 + 8, 11, -11), (F + 2, 12.5, -13))]
# ---- all the stars slide together, slow start, clear by 28
for f, d in ((1, 0), (19, 0), (22, -.6), (25, -3.4), (28, -7.6), (31, -12.0), (34, -16.4), (36, -19.4)): A.key_obj(st, f, rot=(0, 0, d))
# ---- me + kid
me, kid = W.me(), W.kid()
for c in (me, kid): c.root.parent = h
RT = lambda x: (x, -5.98 + (.0 if x < 3.6 else (x - 3.6) * .3125), .86)
Q.act(me, 1, (3.5, -4.0, 0), 20, 'stand', 'strain', la=(30, 50), ra=(30, 50), le=30, re=30, ll=(22, 6), rl=(22, 6), lk=48, rk=48, body=(14, 0, 0), head=(8, 0, 0)); Q.act(me, 5, (3.5, -4.0, 0), 20, 'stand', None, la=(26, 64), ra=(26, 64), le=30, re=30, ll=(26, 6), rl=(26, 6), lk=54, rk=54, body=(16, 0, 0), head=(6, 0, 0))
Q.act(me, 7, (3.5, -4.0, 0), 16, 'stand', 'open', la=(16, 40), ra=(16, 40), le=20, re=20, head=(-8, 0, 0))
for f, y, q in ((8, -4.15, 1), (10, -4.6, -1), (12, -5.05, 1)): Q.act(me, f, (3.5 + (-4.0 - y) * .35, y, 0), 14, 'stand', None, la=(-24 * q, 8), ra=(24 * q, 8), le=24, re=24, ll=(24 * q, 0), rl=(-24 * q, 0), lk=10 if q > 0 else 34, rk=10 if q < 0 else 34, head=(-16, 0, 0), body=(3, 0, 0))
P = (3.95, -5.36, 0); G = dict(L=(4.34, -5.70, .90), R=(3.52, -5.93, .88))
Q.act(me, 14, P, 4, 'stand', 'open', **G, head=(-20, -34, 0), body=(-2, 0, 0)); Q.act(me, 18, P, 2, 'stand', None, **G, head=(-26, -40, -3), body=(-5, 0, 0)); Q.act(me, 22, P, 2, 'stand', None, **G, head=(-25, -38, -3), body=(-5, 0, 0))
Q.act(me, 25, P, 4, 'stand', 'shock', **G, head=(-22, -26, 3), body=(-4, 0, 0)); Q.act(me, 28, P, 7, 'stand', None, L=G['L'], ra=(34, 14), re=40, head=(-20, -10, 6), body=(-5, 0, 0)); Q.act(me, 34, P, 10, 'stand', None, L=G['L'], ra=(30, 12), re=50, head=(-19, 12, 9), body=(-5, 0, 0)); Q.act(me, 36, P, 10, 'stand', None, L=G['L'], ra=(30, 12), re=50, head=(-19, 15, 9), body=(-5, 0, 0))
Q.flutter(me, F, 1.2, .9)
Q.act(kid, 1, (2.7, -4.1, 0), 20, 'stand', 'strain', la=(150, 0), ra=(150, 0), le=100, re=100, ll=(22, 6), rl=(22, 6), lk=50, rk=50, body=(16, 0, 0), head=(12, 0, 0)); Q.act(kid, 5, (2.7, -4.1, 0), 20, 'stand', None, la=(150, 0), ra=(150, 0), le=100, re=100, ll=(26, 6), rl=(26, 6), lk=56, rk=56, body=(18, 0, 0), head=(10, 0, 0))
Q.act(kid, 7, (2.7, -4.1, 0), 14, 'stand', 'open', la=(20, 50), ra=(20, 50), head=(-10, 0, 0))
for f, y, q in ((9, -4.45, 1), (11, -4.95, -1), (13, -5.35, 1)): Q.act(kid, f, (2.75, y, 0), 6, 'stand', None, la=(-34 * q, 8), ra=(34 * q, 8), le=40, re=40, ll=(32 * q, 0), rl=(-32 * q, 0), lk=10 if q > 0 else 44, rk=10 if q < 0 else 44, head=(-18, 0, 0), body=(5, 0, 0))
KP = (2.8, -5.60, 0); KG = dict(L=(3.10, -5.94, .90))
Q.act(kid, 15, KP, 2, 'stand', 'open', **KG, ra=(150, 12), re=0, head=(-22, -24, 0)); Q.act(kid, 18, KP, 0, 'stand', 'grin', **KG, ra=(158, 6), re=0, head=(-26, -34, 0)); Q.act(kid, 22, KP, 0, 'stand', None, **KG, ra=(150, 10), re=0, head=(-25, -32, 0))
Q.act(kid, 25, KP, 3, 'stand', 'shock', **KG, ra=(90, 14), re=30, head=(-22, -20, 4)); Q.act(kid, 28, KP, 6, 'stand', None, **KG, ra=(44, 14), re=70, head=(-20, -6, 7)); Q.act(kid, 34, KP, 9, 'stand', None, **KG, ra=(44, 12), re=76, head=(-19, 14, 9)); Q.act(kid, 36, KP, 9, 'stand', None, **KG, ra=(44, 12), re=76, head=(-19, 17, 9))
# ---- camera: slow glide in, rising and tilting up to the sky
cam = T.camera((0, -2, 3), (0, 40, 0), 28)
def path(f):
    t = (f - 1) / (F - 1.0); u = T.ease(min(1, max(0, (f - 1) / 25.0))) * .84 + .16 * min(1.1, t); v = T.ease(max(0, min(1, (f - 2) / 26))) * .93 + .07 * min(1.1, t)
    p = Vector((-3.2, -21.5, .7)).lerp(Vector((.9, -12.0, 1.15)), u); az = 12 + 17 * v; el = 3 + 19 * v; return p, p + Vector((math.sin(rad(az)) * math.cos(rad(el)), math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * 20, 26 + 3 * u
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); print('built', round(time.time() - t0), 's'); A.render_block(s, mode, KEYF, __file__)
