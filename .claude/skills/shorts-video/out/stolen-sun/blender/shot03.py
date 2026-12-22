"""SHOT 03 (F42): Everybody@4 else@9 looked@12 for@14 a@16 flashlight.@17 I@30 looked@31 for@33 a@35 ladder.@36
The frozen avenue at night: a crowd in warm coats searches the dark street, torches click on one after another (@11-18) and sweep about. @27 I march in from the left with a ladder that never ends, turn to the lens, its tail swings over the crowd and everybody ducks. My face stays flat.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 42; KEYF = dict(a=8, b=19, c=40); rad = math.radians; YC = -40.0; rr = random.Random(11)
s = W.setup('city', spp, pct); T.anim_setup(F); lerp = Q.lerp
# ---- me and the endless ladder (built first: the arm is solved while the scene is small)
me = W.me(); U = me.U; ld = Q.ladder(15.0); SH = Vector((1.5 * U, 0, 4.0 * U + .085)); TILT = 10.5; FRONT = 1.25
ld.parent = me.root; ld.rotation_mode = 'XYZ'
def lad(f, dz=0.0, tilt=TILT, yaw=0.0): ld.rotation_euler = (rad(tilt), 0, rad(yaw)); ld.location = SH + Vector((0, 0, dz)) - ld.rotation_euler.to_matrix() @ Vector((0, FRONT, 0)); ld.keyframe_insert('location', frame=f); ld.keyframe_insert('rotation_euler', frame=f)
lad(1); bpy.context.view_layer.update(); miss, fw, ou, be = A.reach_grid(me, 'L', ld.matrix_world @ Vector((0, FRONT - .20, -.05)), range(10, 91, 10), range(-20, 31, 10), (90, 105, 120, 135, 150)); print('ladder hand miss', round(miss, 3), fw, ou, be); ARM = dict(la=(fw, ou), le=be)
# path: in from the left, then a turn towards the lens
def mp(f):
    t = max(0, min(1, (f - 20) / 22)); e = t; p = Vector((lerp(-5.6, .02, 1 - (1 - e) ** 1.45), YC + lerp(7.9, 3.75, e ** 1.7), 0)); return p
def mh(f): return lerp(66, -9, T.ease((f - 30.5) / 10))
for i, f in enumerate(range(18, 45, 2)):
    k = i % 4; sg = (1, 0, -1, 0)[k]; st = dict(ll=(sg * 25, 0), rl=(-sg * 25, 0), lk=(8 if sg > 0 else (42 if sg < 0 else (8 if k == 1 else 34))), rk=(8 if sg < 0 else (42 if sg > 0 else (34 if k == 1 else 8)))); hd = lerp(-24, 9, T.ease((f - 30.5) / 9))
    A.plant(me, f, mp(f), mh(f), 'stand', 'flat' if i == 0 else None, ground=0.004, ra=(-sg * 26, 8), re=22, body=(4, sg * 3, 0), head=(-2, hd, 0), **ARM, **st); lad(f, me.pelvis.location.z - 2.0 * U, TILT + .7 * sg, 0)
# ---- the frozen city
W.city(F, i=(-3, 2), j=(-1, 7), seed=5, water=False); W.state(None, 1, 1, 1); W.aurora(F)
for o in [o for o in bpy.data.objects if o.name.startswith('P_car') and abs(o.location.x) < 9 and YC - 5 < o.location.y < YC + 34]: bpy.data.objects.remove(o)
ice = W.ice_mat('IceClear', '#c4ecff', '#f2fcff')
def taxi(x, d, rz, k=0):
    o = W.car(x, YC + d, rz, k); c, n = math.cos(rad(rz)), math.sin(rad(rz)); P = lambda u, v, z: (x + c * u - n * v, YC + d + n * u + c * v, z)
    W.icicles([(*P(sx * .93, -1.9 + .29 * q, .42), .12 + .22 * rr.random(), .035) for sx in (-1, 1) for q in range(14) if rr.random() < .8] + [(*P(-.7 + .2 * q, sy * 2.14, .55), .14 + .2 * rr.random(), .035) for sy in (-1, 1) for q in range(8)], m=ice); Q.snow_pile(P(0, .25, 1.72), .72, k); Q.snow_pile(P(1.0, -1.2, .02), .62, k + 1); Q.snow_pile(P(-1.05, 1.3, .02), .7, k + 2)
taxi(3.55, 10.6, 172, 0); taxi(-4.6, 15.5, 16, 1); taxi(3.2, 21.5, -8, 0); taxi(-3.4, 28, 4, 5)
for k in range(16): sx = rr.choice((-1, 1)); Q.snow_pile((sx * rr.uniform(8.6, 10.6), YC + rr.uniform(4, 60), .02), rr.uniform(.7, 1.5), k)
for d, z in ((13.5, 7.4), (24, 8.4), (36, 9.6)): W.V.garland((-13, YC + d, z), (13, YC + d + 1.5, z + .5), 21, 1.6, s=1.5)
# ---- the crowd: 10 acted near people with torches
CO = ['#ff4f6d', '#5fe0ff', '#ffb92e', '#8fff9a', '#ff7ac8']
def actor(i, x, d, h=None, t_on=14, spot=0, L=3.6, side='R'):
    c = W.folk(i, f'near{i}', warm=True, h=h); t = Q.torch(c, side, L, .58, CO[i % 5], spot); Q.flick(t, t_on); c.t = t
    def K_(f, rz, ex=None, dx=0.0, dy=0.0, **k): A.plant(c, f, (x + dx, YC + d + dy, 0), rz, 'stand', ex, ground=.004, **k)
    return c, K_
ST = lambda g: dict(ll=(24 * g, 0), rl=(-24 * g, 0), lk=6 if g > 0 else 30, rk=30 if g > 0 else 6)
DUCK = dict(ra=(130, 6), re=95, la=(130, 6), le=95, ll=(62, 6), rl=(56, 6), lk=96, rk=92, body=(34, 0, 0), head=(8, 0, 0))
# 1: near right, his torch is dead: shakes it, looks into it, it clicks on in his face
c, k = actor(1, 1.24, 4.9, 1.74, 17, 20, .9)
k(1, -12, 'frown', ra=(44, 4), re=70, la=(20, 6), le=30, head=(12, 0, 0)); k(4, -12, None, ra=(62, 4), re=88, la=(20, 6), le=30, head=(12, 0, 4)); k(6, -12, None, ra=(42, 4), re=66, la=(20, 6), le=30, head=(14, 0, -4)); k(8, -12, None, ra=(62, 4), re=92, la=(20, 6), le=30, head=(12, 0, 4)); k(10, -12, None, ra=(44, 4), re=70, la=(20, 6), le=30, head=(14, 0, 0)); k(14, -14, 'meh', ra=(20, -14), re=124, la=(16, 6), le=24, head=(22, -8, 0), body=(5, 0, 0)); k(16.6, -14, None, ra=(20, -14), re=126, la=(16, 6), le=24, head=(24, -8, 0), body=(6, 0, 0)); k(18.5, -14, 'shock', ra=(24, -20), re=122, la=(50, 40), le=40, head=(-24, -6, 0), body=(-12, 0, 0)); k(23, -14, 'shock', ra=(30, -16), re=110, la=(40, 34), le=40, head=(-18, -6, 0), body=(-8, 0, 0)); k(27, -10, 'smile', ra=(62, 8), re=16, la=(14, 8), le=20, head=(0, -10, 0))
k(32, -34, 'open', ra=(56, 8), re=20, la=(14, 8), le=20, head=(0, -26, 0)); k(35, -40, 'shock', dx=.10, ra=(50, 14), re=40, la=(30, 24), le=50, head=(-8, -24, 0), body=(-8, 0, 0)); k(37.5, -20, None, dx=.16, **DUCK); k(43, -20, 'scream', dx=.18, **DUCK)
# 2: near left, bent low, searches the snow at his feet
c, k = actor(2, -1.32, 4.5, 1.30, 12, 24, 1.6, 'L')
for j, f in enumerate((1, 5, 9, 13, 17, 21, 25)): w = 1 if j % 2 else -1; k(f, 20 + 16 * w, 'open' if j == 0 else ('flat' if j == 3 else None), dx=.03 * j, dy=-.04 * j, la=(52, 10 - 12 * w), le=10, ra=(20, 14), re=30, body=(30, 10 * w, 0), head=(4, 12 * w, 0), **ST(.6 * w))
k(29, 60, 'shock', dx=-.20, dy=-.62, la=(40, 10), le=30, ra=(30, 20), re=40, body=(6, 0, 0), head=(-14, 40, 0)); k(43, 96, None, dx=-.30, dy=-.85, la=(40, 10), le=34, ra=(30, 20), re=44, body=(2, 0, 0), head=(-18, 40, 0))
# 3 + 4: walk backwards into each other, jump, light each other's face
c, k = actor(3, -.55, 8.2, 1.70, 11, 0, 3.0); c4, k4 = actor(4, .75, 8.4, 1.62, 13, 0, 3.0)
for j, f in enumerate((1, 4, 7, 10, 13, 16)): w = 1 if j % 2 else -1; t = j / 5; k(f, -62, 'flat' if j == 0 else None, dx=-.30 + .44 * t, ra=(66, 20 * w), re=8, la=(10, 8), le=16, head=(4, 14 * w, 0), **ST(.7 * w)); k4(f, 66, 'flat' if j == 0 else None, dx=.34 - .46 * t, ra=(62, 16 * -w), re=8, la=(10, 8), le=16, head=(6, -14 * w, 0), **ST(-.7 * w))
k(18.5, -40, 'shock', dx=.06, ra=(60, 30), re=30, la=(50, 40), le=40, head=(-14, 0, 0), body=(10, 0, 0)); k4(18.5, 44, 'shock', dx=-.04, ra=(60, 30), re=30, la=(50, 40), le=40, head=(-14, 0, 0), body=(10, 0, 0)); k(22, 70, None, dx=-.12, ra=(72, 0), re=10, la=(20, 20), le=30, head=(-4, 0, 0), body=(-6, 0, 0)); k4(22, -70, None, dx=.14, ra=(72, 0), re=10, la=(20, 20), le=30, head=(-4, 0, 0), body=(-6, 0, 0))
k(27, 60, 'smile', dx=-.14, ra=(50, 0), re=16, la=(10, 10), le=20); k4(27, -60, 'smile', dx=.18, ra=(50, 0), re=16, la=(10, 10), le=20); k(33, 4, 'shock', dx=-.1, dy=.5, ra=(40, 10), re=30, la=(20, 14), le=30, body=(-6, 0, 0)); k4(33, -40, 'shock', dx=.3, dy=.3, ra=(40, 10), re=30, la=(20, 14), le=30, body=(-6, 0, 0))
k(37, -14, None, dx=-.1, dy=.55, **DUCK); k(43, -14, 'scream', dx=-.1, dy=.55, **DUCK); k4(38.5, -30, None, dx=.3, dy=.3, **DUCK); k4(43, -30, 'scream', dx=.3, dy=.3, **DUCK)
# 5: high torch, looks at the sky | 6: looks under the taxi | 7, 8: walk to us, sweep | 9, 10: back row
c, k = actor(5, 2.35, 7.6, 1.84, 15, 0, 4.2)
for j, f in enumerate((1, 6, 11, 16, 21, 26, 31)): w = 1 if j % 2 else -1; k(f, 8 + 22 * w, 'open' if j == 0 else None, ra=(138, 10 + 12 * w), re=6, la=(6, 10), le=16, head=(-24, 10 * w, 0), body=(-4, 0, 0))
k(35, -30, 'shock', ra=(70, 10), re=30, la=(40, 20), le=40, head=(-10, -10, 0), body=(-6, 0, 0)); k(39, -20, None, dx=.1, **DUCK); k(43, -20, None, dx=.1, **DUCK)
c, k = actor(6, -2.75, 9.0, 1.68, 13, 0, 3.4)
for j, f in enumerate((1, 4, 7, 10, 13, 16, 19, 22)): w = 1 if j % 2 else -1; k(f, 30 + 24 * w, 'flat' if j == 0 else None, dx=-.08 * j, dy=-.02 * j, ra=(60, 14 * w), re=8, la=(8, 8), le=16, head=(6, 16 * w, 0), **ST(.7 * w))
k(26, 60, 'shock', dx=-.9, dy=.7, ra=(50, 10), re=30, la=(30, 20), le=40, body=(-8, 0, 0)); k(31, 60, None, dx=-1.0, dy=1.1, ra=(50, 10), re=30, la=(30, 20), le=40, body=(-8, 0, 0)); k(43, 50, None, dx=-1.0, dy=1.1, ra=(40, 10), re=30, la=(20, 20), le=30)
for i, x, d, h, v, on in ((7, 1.25, 11.8, 1.72, 2.0, 12), (8, -1.2, 12.4, 1.80, 1.7, 16), (9, 0.2, 15.0, 1.66, 1.6, 10), (10, 3.6, 15.5, 1.78, 1.4, 18)):
    c, k = actor(i, x, d, h, on, 0, 3.6)
    for j, f in enumerate(range(1, 33, 3)): g = (1, 0, -1, 0)[j % 4]; w = math.sin(j * .9 + i); k(f, 14 * w, 'open' if j == 0 else None, dy=-v * j / 11, ra=(62, 22 * w), re=8, la=(-14 * g, 8), le=16, head=(4, 18 * w, 0), ll=(22 * g, 0), rl=(-22 * g, 0), lk=6 if g > 0 else 26, rk=26 if g > 0 else 6)
    k(35, 0, 'shock', dy=-v, ra=(60, 10), re=20, la=(30, 14), le=30, head=(-14, 0, 0))
    if x < 2: k(38 + i % 2, 0, None, dy=-v, **DUCK); k(43, 0, None, dy=-v, **DUCK)
    else: k(43, 0, None, dy=-v, ra=(60, 10), re=20, la=(30, 14), le=30, head=(-16, 0, 0))
# far crowd: 4 walking people with torches, instanced
cols = []
for i in range(4):
    c = W.folk(i + 11, f'far{i}', warm=True); t = Q.torch(c, 'R', 3.4, .55, CO[i]); Q.flick(t, 9 + i * 2.2)
    for j, f in enumerate(range(-1, 47, 3)): g = (1, 0, -1, 0)[(j + i) % 4]; w = math.sin(j * .8 + i * 2); A.plant(c, f, (0, 0, 0), 12 * w, 'stand', 'open' if j == 0 else None, ground=.004, ra=(64, 24 * w), re=8, la=(-14 * g, 8), le=16, head=(2, 20 * w, 0), ll=(20 * g, 0), rl=(-20 * g, 0), lk=6 if g > 0 else 26, rk=26 if g > 0 else 6)
    col = bpy.data.collections.new(f'farC{i}'); cols.append(col)
    for o in [c.root] + list(c.root.children_recursive):
        for u in list(o.users_collection): u.objects.unlink(o)
        col.objects.link(o)
sp = []
while len(sp) < 34:
    x, d = rr.uniform(-9, 9), rr.uniform(17, 62)
    if any((x - p[0]) ** 2 + (d - p[1]) ** 2 < 1.7 for p in sp) or any(abs(x - tx) < 1.7 and abs(d - td) < 3 for tx, td in ((3.2, 21.5), (-3.4, 28), (-4.6, 15.5))): continue
    sp.append((x, d)); e = bpy.data.objects.new(f'crowd{len(sp)}', None); e.instance_type = 'COLLECTION'; e.instance_collection = cols[len(sp) % 4]; T.link(e); rz = rr.uniform(-40, 40); v = rr.uniform(1.0, 2.2)
    for f in (-1, 46): t = (f + 1) / 47; e.location = (x + math.sin(rad(rz)) * v * t, YC + d - math.cos(rad(rz)) * v * t, 0); e.rotation_euler = (0, 0, rad(rz)); e.keyframe_insert('location', frame=f)
Q.snow_air(F, box=(-6, 6, 2.6, 24, 0, 9), at=(0, YC, 0), r=(.006, .016)); Q.footprints([(x + rr.uniform(-.4, .4), YC + 1.2 + rr.uniform(0, 3), x + rr.uniform(-1.6, 1.6), YC + rr.uniform(9, 16)) for x in (-3.2, -1.7, -.5, .5, 1.5, 2.9)] + [(-3, YC + 3.6, 4, YC + 5.2), (3, YC + 2.7, -3, YC + 7)])
# ---- light: two warm street pools, soft warm light on the near faces
W.light('St1', (-5.5, YC + 9.5, 4.6), 620, '#ffb45a', .5); W.light('St2', (5.5, YC + 15, 5.0), 700, '#ffb45a', .5); fl = W.light('FaceL', (-.7, YC + 2.2, 2.7), 60, '#ffd2a0', .7)
for f, v in ((1, 55), (26, 60), (34, 95), (43, 95)): fl.data.energy = v; fl.data.keyframe_insert('energy', frame=f)
def path(f): t = T.ease((f - 1) / (F - 1)) * .5 + (f - 1) / (F - 1) * .5; return Vector((-.35, YC + .75, 1.45)).lerp(Vector((.2, YC - .35, 1.62)), t), Vector((0, YC + 20, 5.9 + .4 * t)), 25
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.threads(s); W.finish(noFrost=('Ladder',)); A.render_block(s, mode, KEYF, __file__)
