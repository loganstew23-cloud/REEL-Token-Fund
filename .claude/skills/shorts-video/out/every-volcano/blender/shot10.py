"""SHOT 10 (37.15-40.40 s, F39): So we threw out everything heavy, and went up through the ash.
Garden edge of our flying house: me + neighbour heave the red sofa over @7, the fridge tips over @11 (door flaps, food falls), kid + me push the piano off @17 (keys pop), armchair @19, pans. Every drop makes the house hop; @26 it shoots up with the whole city through the ash.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time()
import world as W, kit_q3 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=9, b=19, c=35); rad = math.radians; M = W.M
s = W.setup('ash', spp, pct); hz_ = list(T.HAZE); T.HAZE[:] = [B.lin('#a03a68'), 300, 1700, .93]; W.lava_sea(-260, F); T.HAZE[:] = hz_
h = W.my_house(fly=True)
W.garland((-4.7, -3.16, 3.12), (0, -3.16, 3.12), 6, .22, h, 'gA', .75); W.garland((0, -3.16, 3.12), (4.7, -3.16, 3.12), 6, .22, h, 'gB', .75)
o = W.H['porch_fill']; o.location = (-1.0, -9.5, 3.4); o.data.energy = 620; W.light('warm', (0, -2.2, 2.7), 240, '#ffb45a', .4, h); W.light('up', (0, -7.8, -3.0), 110, '#ff6a2a', 1.2, h); W.light('cool', (-9, -8, 7), 900, '#7f8cff', 2.0, h)
# ---- leaning volcanoes from shot 09 on the horizon
for i, (x, y) in enumerate(((-250, 620), (235, 640), (-90, 900), (110, 1000), (330, 900), (-380, 950))):
    v = W.volcano(f'V{i}', (x, y, -261), 250, 155, i + 3, 1 + i % 2, cap=False, ns=80, nr=28); W.erupt(v, -40, plume=0, F=F, reach=.92); Q.fix_rest(v); Q.column(v, F, .8, 9, .8, 34, i); W.lean(v, 1, .74); bpy.data.objects.remove(v['light'])
T.anim_setup(F)
# ---- the house: small hop at every drop, then it shoots up
HOP = [(7, .30, 2.0), (11, .30, -2.2), (17, .36, 2.0), (20, .22, -1.4)]
def hz(f):
    z = .10 * math.sin(f * .5)
    for f0, u, _ in HOP: t = f - f0; z += 0 if t < 0 else u * (1 - math.exp(-t / 1.6) * math.cos(t * 1.1))
    p = max(0, f - 23.5) / 15.5; return z + 33 * p ** 1.65 - (.35 * math.sin(math.pi * max(0, min(1, (f - 21) / 4))))
def tl(f): return sum(0 if f < f0 else k * math.exp(-(f - f0) / 3.2) * math.sin((f - f0) * .95) for f0, _, k in HOP) + 1.5 * math.sin(f * .3) * (f > 24)
for f in range(1, F + 3): A.key_obj(h, f, (0, 0, hz(f)), (-.4 * tl(f), tl(f), 0))
def lo(f, p): return Q.MX((0, 0, hz(f)), (rad(-.4 * tl(f)), rad(tl(f)), 0)) @ Vector(p)   # house-local -> world
rr = random.Random(3); RM = W.two('RootQ', '#8a5a34', '#5e3a22', 6, .9)                      # roots and turf tufts hanging from the torn edge
Q.merge('Roots', [T.tube('r', [(x, y, z), (x + .1, y - .06, z - .35 * L), (x + rr.uniform(-.2, .2), y - .02, z - .7 * L), (x + rr.uniform(-.35, .35), y + .1, z - L)], rr.uniform(.025, .06), RM) for x, y, z, L in [(rr.uniform(-6.2, 6.2), rr.uniform(-6.0, -5.6) + (.1 * k % .4), rr.uniform(-1.9, -.8), rr.uniform(.6, 1.7)) for k in range(34)]], parent=h)
[W.put(W.K.rock_mesh(k), (rr.uniform(-5.5, 5.5), -5.25 + .5 * (k % 2), -1.5 - .28 * (k % 5)), (k, k * 2, 0), rr.uniform(.16, .42), h) for k in range(14)]
# ---- neighbours' houses go up too, dropping things
for i, (k, x, y, z, rz, f0) in enumerate(((4, -15.5, 17, -5, 14, 26), (1, 15, 20, -3, -16, 27), (6, -24, 48, 6, 8, 28), (3, 22, 54, 3, -10, 26), (2, -6, 78, -8, 5, 29), (9, 40, 92, 9, -20, 27), (5, -46, 88, 4, 18, 28), (7, 8, 120, 12, 0, 27))):
    e = W.float_house(k, (x, y, z), 1.0, rz)
    for f in range(1, F + 3): p = max(0, f - f0 + 2) / 15.5; A.key_obj(e, f, (x, y, z + .35 * math.sin(f * .2 + i) + 33 * p ** 1.6), (0, 2.2 * math.sin(f * .33 + i * 2), rz))
    for j in range(3 if i < 4 else 0):
        o = Q.tub(f'nb{i}{j}') if (i + j) % 2 == 0 else Q.armchair((0, 0, 0), 0, ['#18b8b0', '#ffb02e', '#ff7f3f', '#3f8fe8'][i]); Q.fly(o, 1 + j * 6 + i, (x + (-2.5, 0, 2.8)[j], y - 3.2, z + 1.2), ((-.05, .02, .06)[j], -.22, .12), (9, 14 * (-1) ** j, 6), F)
        if 1 + j * 6 + i > 1: o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=j * 6 + i)
# ---- ash: a thick layer with a lane for the house and the lens; it rushes down past us
r = random.Random(7); m = W.puff_mat('AshDeck', '#2f2258', '#8a5aa8', None, .10); m2 = W.puff_mat('AshNear', '#4a3480', '#a878c0', None, .16)
for k in range(150):
    x, y, z = r.uniform(-75, 75), r.uniform(13, 120), r.uniform(30, 130)
    if z < 46 and y < 30: z += 20
    sz = r.uniform(9, 17) * (1 + y / 130); W.put(W.puff_mesh(k, m), (x, y, z), (k, k * 2, k * 3), (sz, sz, sz * .72))
for k in range(34):                                                                    # side walls of the lane, close: strong speed feeling
    sd = (-1) ** k; W.put(W.puff_mesh(k, m2), (sd * r.uniform(11.5, 17), r.uniform(-9, 9), 24 + k * 1.5 + r.uniform(-2, 2)), (k, k * 2, k * 3), r.uniform(3.4, 6.2))
for k in range(16): W.put(W.puff_mesh(k, m2), (r.uniform(-12, 12), r.uniform(-3, 8), 62 + r.uniform(0, 14)), (k, k * 2, k), r.uniform(4, 7))
for k in range(44): W.put(W.puff_mesh(k, m2), ((-1) ** k * r.uniform(3.3, 5.8), r.uniform(-11.0, -7.0), 11 + k * .75), (k, k * 2, k * 3), r.uniform(.4, 1.25))
W.black_snow(F, (-8, 8, -11, 6), (-8, 44), 1500, (.03, .07), .16)
# ---- the throwers (house-local; parented so they ride along)
me, kid, dad, ann, zoe, pa = W.me(), W.kid(), W.folk(0, 'dad'), W.folk(1, 'ann'), W.folk(5, 'bo'), W.folk(6, 'pa')
for c in (me, kid, dad, ann, zoe, pa): c.root.parent = h
def held(ob, f, p, rot=(0, 0, 0)): A.key_obj(ob, f, lo(f, p), (rot[0] - .4 * tl(f), rot[1] + tl(f), rot[2]))
sofa = Q.sofa(); SX = -.12; REL = 7
SOF = [(1, (SX, -5.10, .36), (0, 0, 0)), (2, (SX, -5.02, .42), (0, 0, 0)), (3, (SX, -4.85, .55), (-5, 0, 0)), (4, (SX, -4.80, .60), (-8, 0, 0)), (5, (SX, -5.10, .66), (0, 0, 0)), (6, (SX, -5.65, .86), (14, 0, 0)), (7, (SX, -6.15, 1.12), (30, 0, 0))]
def grip(p, rot, x, y): return Q.MX(p, tuple(rad(q) for q in rot)) @ Vector((x, y, .50))
for f, p, rot in SOF: held(sofa, f, p, rot)
Q.fly(sofa, REL, lo(REL, SOF[-1][1]), (-.05, -.40, .13), (24, 5, 3), F, rot0=(30, 0, 0))
for f, p, rot in SOF[:6]:                                                             # one at each end, turned to the lens: swing back, swing out
    bl, kn, tw = {1: (18, 40, 0), 2: (12, 28, 6), 3: (2, 14, 14), 4: (-2, 10, 18), 5: (6, 10, 0), 6: (14, 16, -14)}[f]; y = p[1] - .02
    Q.act(me, f, (SX - 1.0 - .50, y, 0), 68, 'stand', None, L=grip(p, rot, -1.06, .24), R=grip(p, rot, -1.06, -.24), body=(bl, 0, 0), ll=(kn * .5, 4), rl=(kn * .5, 4), lk=kn, rk=kn, head=(-bl - 4, -tw - 26, 0))
    Q.act(dad, f, (SX + 1.0 + .56, y, 0), -68, 'stand', None, L=grip(p, rot, 1.06, -.24), R=grip(p, rot, 1.06, .24), body=(bl, 0, 0), ll=(kn * .5, 4), rl=(kn * .5, 4), lk=kn, rk=kn, head=(-bl - 4, tw + 26, 0))
Q.act(me, 8, (SX - 1.45, -5.45, 0), 20, 'stand', None, la=(112, 8), ra=(112, 8), le=6, re=6, body=(22, 0, 0), ll=(24, 0), rl=(-20, 0), lk=24, head=(-6, 0, 0)); Q.act(dad, 8, (SX + 1.5, -5.45, 0), -20, 'stand', None, la=(112, 8), ra=(112, 8), le=6, re=6, body=(22, 0, 0), ll=(-20, 0), rl=(24, 0), rk=24, head=(-6, 0, 0))
for f, e in ((1, 'strain'), (6, 'yell'), (10, 'grin')): me.face(f, e); dad.face(f, e)
# fridge: two neighbours push, it tips over the edge
fr, door, food = Q.fridge(); FX = 2.72; TIP = [(1, -5.05, 0), (4, -5.25, 0), (6, -5.45, 4), (8, -5.72, 9), (10, -5.95, 24), (11, -6.10, 40)]
for f, y, r_ in TIP: held(fr, f, (FX, y, .02), (r_, 0, 0))
Q.fly(fr, 11, lo(11, (FX, -6.10, .02)), (-.075, -.26, .03), (13, 3, -4), F, rot0=(40, 0, 0))
for f, q in ((1, 0), (7, 4), (9, 18), (11, 70), (13, 118), (16, 60), (19, 125), (23, 80), (27, 130), (33, 90)): A.key_obj(door, f, rot=(0, 0, q))
for k, fd in enumerate(food):                                                        # food rides inside, then spills out of the open door
    fd.parent = None; f1 = 11 + k * .7; f1 = int(f1); p0 = Vector(fd['p0'])
    def inside(f):
        if f <= 11:
            for (fa, ya, ra), (fb, yb, rb_) in zip(TIP, TIP[1:]):
                if f <= fb: u = (f - fa) / (fb - fa); y, q = ya + (yb - ya) * u, ra + (rb_ - ra) * u; break
            return lo(f, Q.MX((FX, y, .02), (rad(q), 0, 0)) @ p0), q
        t = f - 11; return Q.MX(lo(11, (FX, -6.10, .02)) + Vector((-.075, -.26, .03)) * t - Vector((0, 0, .034 * t * t)), (rad(40 + 13 * t), rad(3 * t), rad(-4 * t))) @ p0, 40 + 13 * t
    for f in range(1, f1 + 1): p, q = inside(f); A.key_obj(fd, f, p, (q, 0, 0))
    Q.fly(fd, f1, p, (.10 * math.sin(k * 2.3) - .06, -.30 - .03 * (k % 3), .16 + .03 * (k % 4)), (20 + 5 * k, 14, 9 * k), F, rot0=(q, 0, 0))
for f, y, r_ in [t for t in TIP if t[0] < 11]:
    for c, dx, s_ in ((ann, -.52, 1), (zoe, .50, -1)):
        q = Q.MX((FX, y, .02), (rad(r_), 0, 0)); bl = {1: 16, 4: 22, 6: 20, 8: 24, 10: 26}[f]; st = 24 if f in (1, 6, 10) else -24
        Q.act(c, f, (FX + dx, y + (.98 if f < 10 else .74), 0), 0, 'stand', None, L=q @ Vector((dx + .28, .46, 1.05)), R=q @ Vector((dx - .28, .46, 1.05)), body=(bl, 0, 0), ll=(st, 0), rl=(-st, 0), lk=max(0, st), rk=max(0, -st), head=(-bl * .7, -10 * s_, 0))
for c, dx, w in ((ann, -.52, 1), (zoe, .50, -1)):
    Q.act(c, 12, (FX + dx, -4.95, 0), 0, 'stand', None, la=(100, 6), ra=(100, 6), body=(18, 0, 0), ll=(18, 0), rl=(-16, 0), lk=18, head=(0, 0, 0)); Q.act(c, 16, (FX + dx, -4.7, 0), 0, 'stand', None, la=(40, 50), ra=(40, 50), le=30, re=30, body=(-6, 0, 0), head=(16, 0, 0))
    for f, u in ((20, 0), (23, .12), (25, 0)): Q.act(c, f, (FX + dx, -4.6, 0), 8 * w, 'cheer', None, up=u, la=(160, 8), ra=(165, 8))
    Q.act(c, 28, (FX + dx, -4.6, 0), 4 * w, 'stand', None, la=(40, 22), ra=(40, 22), le=40, re=40, ll=(10, 8), rl=(10, 8), lk=26, rk=26, body=(8, 0, 6 * w), head=(-14, 0, 0)); Q.act(c, 33, (FX + dx, -4.6, 0), 6 * w, 'stand', None, la=(150, 6), ra=(135, 6), le=30, re=30, head=(-20, 8 * w, 0)); Q.act(c, 39, (FX + dx, -4.6, 0), 6 * w, 'stand', None, la=(160, 8), ra=(166, 8), le=12, re=12, head=(-22, 8 * w, 0))
    for f, e in ((1, 'strain'), (10, 'yell'), (13, 'open'), (18, 'grin'), (26, 'shock'), (32, 'grin')): c.face(f, e)
# piano: kid pushes, too heavy; me runs over and helps; off it goes at 17
pi, keys = Q.piano(); PS = .84; pi.scale = (PS,) * 3; PX = -2.45; PT = [(1, -4.75, 0), (4, -4.82, 0), (8, -4.95, 0), (11, -5.05, 0), (14, -5.35, 0), (16, -5.80, 14), (17, -6.02, 34)]
for f, y, r_ in PT: held(pi, f, (PX, y, .02), (r_, 0, 0))
Q.fly(pi, 17, lo(17, (PX, -6.02, .02)), (.075, -.27, .06), (12, -3, 4), F, rot0=(34, 0, 0), s=PS)
def pgrip(f, x):
    for (fa, ya, ra), (fb, yb, rb_) in zip(PT, PT[1:]):
        if f <= fb: u = (f - fa) / (fb - fa); y, q = ya + (yb - ya) * u, ra + (rb_ - ra) * u; break
    return Q.MX((PX, y, .02), (rad(q), 0, 0)) @ Vector((x, .36, .72)), y
for i, f in enumerate((1, 4, 6, 8, 11, 14, 16)):
    st = 26 if i % 2 else -26; g, y = pgrip(f, -.20); g2, _ = pgrip(f, -.56); Q.act(kid, f, (PX - .40, y + (.86 if f < 16 else .62), 0), 0, 'stand', None, L=g, R=g2, body=(20, 0, 0), ll=(st, 0), rl=(-st, 0), lk=max(0, st), rk=max(0, -st), head=(-16, 0, 6 * (-1) ** i))
for f, e in ((1, 'strain'), (6, 'angry'), (9, 'strain'), (16, 'yell'), (19, 'happy'), (26, 'shock'), (31, 'grin')): kid.face(f, e)
for k, ke in enumerate(keys):                                                         # keys pop off as it tips
    f1 = 17 + (k % 4); p0 = Vector(ke.location) * PS; ke.parent = None
    for f in range(1, f1 + 1):
        if f <= 17: g, y = pgrip(f, 0); q = [ra + (rb_ - ra) * (f - fa) / (fb - fa) for (fa, _, ra), (fb, _, rb_) in zip(PT, PT[1:]) if fa <= f <= fb][0]; p = lo(f, Q.MX((PX, y, .02), (rad(q), 0, 0)) @ p0)
        else: t = f - 17; q = 34 + 12 * t; p = Q.MX(lo(17, (PX, -6.02, .02)) + Vector((.075, -.27, .06)) * t - Vector((0, 0, .034 * t * t)), (rad(q), rad(-3 * t), rad(4 * t))) @ p0
        A.key_obj(ke, f, p, (q, 0, 0), PS)
    r2 = random.Random(k); Q.fly(ke, f1, p, (r2.uniform(-.16, .16), -.30 + r2.uniform(-.08, .1), r2.uniform(.18, .42)), (r2.uniform(-40, 40), r2.uniform(-40, 40), 20), F, rot0=(q, 0, 0), s=1.25)
# me: runs to the piano (10-13), pushes with the kid, then holds on
Q.act(me, 10, (-1.62, -4.95, 0), -100, 'stand', None, la=(30, 6), ra=(-30, 6), le=60, re=60, ll=(-30, 0), rl=(30, 0), lk=40, rk=20, body=(8, 0, 0))
Q.act(me, 12, (-1.95, -4.35, 0), -50, 'stand', None, la=(-30, 6), ra=(30, 6), le=60, re=60, ll=(30, 0), rl=(-30, 0), lk=20, rk=40, body=(8, 0, 0))
for f in (14, 16): g, y = pgrip(f, .05); g2, _ = pgrip(f, .62); Q.act(me, f, (PX + .44, y + (1.02 if f < 16 else .82), 0), 0, 'stand', None, L=g2, R=g, body=(26, 0, 0), ll=(26, 0), rl=(-26, 0), lk=26, head=(-18, 0, 0))
for f, e in ((13, 'strain'), (16, 'yell'), (19, 'grin'), (26, 'shock'), (31, 'grin')): me.face(f, e)
for c, x, y, w in ((me, PX + .5, -4.62, 1), (kid, PX - .42, -4.75, -1)):
    Q.act(c, 18, (x, y - .15, 0), 0, 'stand', None, la=(104, 8), ra=(104, 8), body=(20, 0, 0), ll=(20, 0), rl=(-18, 0), lk=20, head=(4, 0, 0)); Q.act(c, 21, (x, y, 0), 0, 'cheer', None, up=.10); Q.act(c, 23, (x, y, 0), 0, 'cheer', None)
    Q.act(c, 26, (x, y, 0), 0, 'stand', None, la=(26, 60), ra=(26, 60), le=30, re=30, ll=(16, 8), rl=(16, 8), lk=36, rk=36, body=(10, 0, 5 * w), head=(-6, 0, 0))
    Q.act(c, 30, (x, y, 0), 6 * w, 'stand', None, la=(18, 40 if w > 0 else 110), ra=(18, 110 if w < 0 else 40), le=20, re=20, head=(-26, 0, 0)); Q.act(c, 34, (x, y, 0), 8 * w, 'cheer', None, head=(-28, 6 * w, 0)); Q.act(c, 39, (x, y, 0), 8 * w, 'cheer', None, la=(14, 148), ra=(14, 148), head=(-30, 0, 4 * w))
Q.flutter(me, F, 1.3, 1.1)
# armchair: dad grabs it, over the head, out at 19
ch = Q.armchair((0, 0, 0), 0, '#ffb02e'); CX = 1.05; CH = [(1, (1.45, -4.05, 0), 0), (12, (1.45, -4.05, 0), 0), (14, (1.2, -4.45, .75), 0), (16, (CX, -4.40, 1.75), -10), (17, (CX, -4.30, 1.80), -16), (19, (CX, -5.35, 1.75), 26)]
for f, p, q in CH: held(ch, f, p, (q, 0, 0))
Q.fly(ch, 19, lo(19, (CX, -5.35, 1.75)), (.02, -.34, .10), (17, 4, -5), F, rot0=(26, 0, 0))
cg = lambda p, q, x: Q.MX(p, (rad(q), 0, 0)) @ Vector((x, .1, .12))
Q.act(dad, 10, (1.15, -4.95, 0), 60, 'stand', None, la=(30, 12), ra=(30, 12), le=30, re=30)
Q.act(dad, 12, (1.35, -4.95, 0), 170, 'stand', 'strain', la=(62, 4), ra=(62, 4), body=(24, 0, 0), lk=26, rk=26, ll=(13, 0), rl=(13, 0))
Q.act(dad, 14, (1.2, -5.0, 0), 100, 'stand', None, la=(92, 4), ra=(92, 4), le=20, re=20, body=(-4, 0, 0))
for f, p, q in CH[3:]: Q.act(dad, f, (CX, -4.45 if f < 19 else -4.75, 0), 0, 'stand', None, L=cg(p, q, .40), R=cg(p, q, -.40), body=(-8 if f < 19 else 18, 0, 0), head=(0, 0, 0), ll=(0 if f < 19 else 20, 0), rl=(0 if f < 19 else -16, 0))
for f, e in ((17, 'yell'), (21, 'grin'), (26, 'shock'), (31, 'grin')): dad.face(f, e)
Q.act(dad, 21, (CX, -4.7, 0), 0, 'stand', None, la=(70, 10), ra=(70, 10), body=(8, 0, 0)); Q.act(dad, 26, (CX - .35, -4.6, 0), 0, 'stand', None, la=(30, 30), ra=(30, 64), le=30, re=30, ll=(16, 8), rl=(16, 8), lk=34, rk=34, body=(8, 0, -5), head=(-10, 0, 0)); Q.act(dad, 32, (CX - .35, -4.6, 0), -6, 'cheer', None, la=(160, 14), ra=(30, 140), head=(-20, 0, 0)); Q.act(dad, 39, (CX - .35, -4.6, 0), -6, 'cheer', None, la=(166, 10), ra=(20, 150), head=(-24, 0, 0))
# grandpa on the porch lobs pans over the rail
Q.act(pa, 1, (-3.1, -2.45, .5), 0, 'stand', 'determined', ra=(150, 10), re=60)
for k, f0 in enumerate((4, 10, 16, 22)):
    p = Q.pan(k); hp = (-3.42, -2.55, 2.15); [held(p, f, hp if f > f0 - 3 else (-3.4, -2.3, .75), (0, 0, 0)) for f in range(1, f0 + 1)]; Q.fly(p, f0, lo(f0, hp), (-.03 + .05 * k, -.44, .20), (21, 8, 14), F)
    Q.act(pa, f0 - 1, (-3.1, -2.45, .5), 0, 'stand', None, ra=(168, 6), re=40, body=(-10, 0, 0), head=(4, 0, 0)); Q.act(pa, f0 + 1, (-3.1, -2.45, .5), 0, 'stand', 'yell' if k % 2 else 'grin', ra=(80, 0), re=0, body=(12, 0, 0)); Q.act(pa, f0 + 3, (-3.1, -2.45, .5), 0, 'stand', None, ra=(-10, 8), re=20, body=(10, 0, 0), head=(10, 0, 0))
Q.act(pa, 29, (-3.1, -2.6, .5), 0, 'stand', 'shock', la=(50, 20), ra=(50, 20), le=20, re=20, head=(-14, 0, 0)); Q.act(pa, 39, (-3.1, -2.6, .5), 0, 'cheer', 'grin')
# ---- camera: beside the garden, then up with the house from slightly below
cam = T.camera((0, -2, 3), (0, 40, 0), 24)
def hs(f): return 1.18 * T.ease(max(0, min(1, (f - 5) / 18))) + 33 * (max(0, f - 23.5) / 15.5) ** 1.65   # the rise without the hops
def path(f): u = T.ease(min(1, (f - 1) / 38.0)); q = T.ease(max(0, min(1, (f - 21) / 16))); return Vector((-1.1 + 3.2 * u, -13.0 - 3.2 * u, 2.6 + .95 * hs(f - 1) - 1.25 * q)), Vector((.05, -3.5, 1.15 + hs(f) + 2.4 * q)), 24
for f in range(1, F + 3): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); print('built', round(time.time() - t0), 's'); A.render_block(s, mode, KEYF, __file__)
