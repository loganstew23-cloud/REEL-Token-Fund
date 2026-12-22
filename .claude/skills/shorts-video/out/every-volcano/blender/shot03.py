"""SHOT 03 (F36): By lunch, there was lava running down our street.
On the porch roof: me climbs the last bit, pulls the kid up by the hand while the lava front rolls down the street and past our house; a car, a bench, the gnome and the mailbox float by.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 36; KEYF = dict(a=11, b=20, c=33); rad = math.radians
s = W.setup('red', spp, pct); Q.threads(s); W.town(far=False); h = W.my_house()
Q.clear_trees(4.5, 16, -10, 2); Q.clear_trees(-10, -4, -9, 1); [bpy.data.objects.remove(o) for n in ('lp0', 'lp-1') for o in [bpy.data.objects[n]] + list(bpy.data.objects[n].children)]
VX = [(-520, -20, 250, 250, 0), (-420, 250, 200, 215, 2), (-760, -330, 330, 330, 1), (-900, 330, 400, 400, 2)]
for i, (x, y, hh, R, lk) in enumerate(VX): W.erupt(W.volcano(f'Vs{i}', (x, y, W.gz(x, y)), hh, R, i + 3, lk, ns=132 if i < 2 else 84, nr=44 if i < 2 else 30, ground=W.gz), -40, F=F, n=30 if i < 2 else 18)
r = random.Random(6)
for k in range(60): x, y = r.uniform(-420, -195), r.uniform(-120, 140); W.put(W.tree_mesh(k), (x, y, W.gz(x, y)), (0, 0, k), r.uniform(1.3, 2.4))
T.anim_setup(F)
XF = lambda f: 3.6 + .74 * (f - 17); LV = Q.lava_flood(F, XF, top=1.42); lz = LV['z']
# ================================================================ FLOATING THINGS: they ride up when the front reaches them, bob and tilt
def ride(o, p0, f_in, vx, vy=0.0, rz=0.0, sink=.25, tilt=(9, 7), spin=0.0, ph=0.0, yaw_end=None):
    for f in range(1, F + 3):
        if f < f_in: A.key_obj(o, f, p0, (0, 0, rz)); continue
        t = f - f_in; k = min(1, t / 3.0); x, y = p0[0] + vx * t, p0[1] + vy * t; z = max(p0[2], lz(f, x, y) - sink + .10 * math.sin(t * .55 + ph)) * k + p0[2] * (1 - k); A.key_obj(o, f, (x, y, z), (k * tilt[0] * math.sin(t * .42 + ph) + k * tilt[0] * .6, k * tilt[1] * math.cos(t * .36 + ph), rz + spin * t))
ride(bpy.data.objects['mbox'], (2.0, -8.4, 0), 13.5, .125, .085, 0, .30, (16, 14), 1.6)
for n in ('car0', 'car2', 'car4'): [bpy.data.objects.remove(o) for o in [bpy.data.objects[n]] + list(bpy.data.objects[n].children)] if n in bpy.data.objects else None
car = BT.car('carF', (-15, -9.4, 0), 90, '#ffe066'); ride(car, (-15.0, -9.4, .05), -6, .34, .0, 100, .45, (13, 9), .9, 1.0); car2 = BT.car('carG', (-32, -15, 0), 90, '#3f8fe8'); ride(car2, (-35.0, -13.4, .05), -20, .30, 0, 70, .55, (-14, 10), -.6, 2.0)
g1 = W.folk(0); g1.root.parent = car
for f in range(1, F + 3, 3): g1.at(f, (0, .2, 1.82), -40, 'wave_a' if f % 2 else 'wave_b', None, la=(30, 60), head=(-6, 0, 0))
g1.face(1, 'scream')
for c, col in ((car, 1), (car2, 1)):
    for y in (-2.12,): [setattr(T.sphere(f'{c.name}hl{x}', .16, (x, y, .8), B.glow('HeadL', '#fff3c4', 1.8), (1, .4, 1), seg=12, ring=8), 'parent', c) for x in (-.6, .6)]
gn = W.put(Q.gnome(), (4.3, -6.3, 0), name='gnome', s=1.25); gn.rotation_euler.z = rad(70); ride(gn, (4.3, -6.3, 0), 17, .055, -.01, 62, .12, (9, 9), .8, .6)
gp = W.put(Q.plate_mesh(2), (0, 0, .0), (0, 0, 1), .55, gn); [A.key_obj(gp, f, scale=q) for f, q in ((1, .001), (17, .001), (19, .55))]
bn = W.put(Q.bench(), (0, 0, 0), name='bench'); ride(bn, (-1.6, -7.6, 0), 9, .10, -.035, 35, .28, (14, 10), 1.8, 2.2)
bl = W.K.ball('bball', (-4.4, -6.0, .28), .28); ride(bl, (-4.4, -6.0, .28), 6, .26, .0, 0, -.05, (40, 40), 9, 0)
# ================================================================ me + kid on the porch roof
m, k = W.me(), W.kid(); PZ = Q.porch_z; EX = 3.55
la = W.put(Q.ladder(), (EX, -4.95, 0), name='ladder'); LA = -math.degrees(math.atan2(1.42, 3.45))
for f, p, t, y_ in ((1, (EX, -4.95, 0), LA, 0), (15.5, (EX, -4.95, 0), LA, 0), (18, (EX + .25, -5.0, .35), LA + 10, 6), (22, (EX + .9, -5.3, .75), 26, 22), (27, (EX + 1.7, -5.8, 1.15), 80, 40), (36, (EX + 2.6, -6.0, 1.2), 88, 52)): A.key_obj(la, f, p, (t, 0, y_))
ly = lambda z: -4.95 + 1.42 * z / 3.45 - .20
def M_(f, x, y, z, rz, ex=None, **o): m.at(f, (x, y, z), rz, 'stand', ex, **o)
M_(1, EX, ly(2.05) - .10, 2.05, 180, 'worried', la=(96, 12), le=10, ra=(96, 12), re=10, ll=(48, 0), lk=80, rl=(4, 0), rk=10, body=(8, 0, 0), head=(-6, -26, 0))
M_(3, EX, -3.72, 2.62, 178, None, la=(70, 14), le=14, ra=(70, 14), re=14, ll=(6, 0), lk=8, rl=(64, 0), rk=80, body=(18, 0, 0), head=(-10, -30, 0))
M_(5, EX - .05, -3.22, 3.02, 172, None, la=(38, 18), le=30, ra=(46, 14), re=30, ll=(70, 0), lk=86, rl=(-4, 0), rk=12, body=(20, 0, 0), head=(-14, -20, 0))
MX, MY = EX - .66, -3.12
A.plant(m, 7, (MX, MY, PZ(MY)), 96, 'stand', None, PZ(MY - .1), la=(20, 14), ra=(26, 16), ll=(16, 0), lk=20, body=(6, 0, 0), head=(0, -20, 0))
A.plant(m, 8.5, (MX, MY - .05, PZ(MY)), 14, 'stand', 'determined', PZ(MY - .1), la=(46, -8), le=4, ra=(34, 8), re=20, ll=(22, 6), lk=40, rl=(-10, 6), rk=26, body=(30, 0, 0), head=(-6, 0, 0))
PULL = [(10, 12, dict(la=(28, -10), le=0, ra=(20, 14), re=20, ll=(30, 8), lk=54, rl=(-6, 8), rk=40, body=(42, 0, 0), head=(-14, 0, 0))), (12, 14, dict(la=(50, -6), le=8, ra=(24, 16), re=40, ll=(26, 8), lk=44, rl=(-8, 8), rk=30, body=(22, 0, 0), head=(-6, 0, 0))), (14, 36, dict(la=(74, 22), le=6, ra=(10, 24), re=40, ll=(24, 8), lk=36, rl=(-16, 8), rk=20, body=(-8, 0, 0), head=(4, 6, 0))), (15.5, 40, dict(la=(56, 58), le=4, ra=(6, 26), re=30, ll=(16, 8), lk=24, rl=(-12, 8), rk=14, body=(-12, 0, 0), head=(6, 8, 0)))]
# kid climbs, reaches up; while pulled her hand stays IN my hand (root solved from my hand)
for f, z, q in ((1, .62, 0), (3, .98, 1), (5, 1.34, 0), (7, 1.62, 1), (8.5, 1.78, 0)): up = f >= 7; k.at(f, (EX, ly(z) - .06, z), 180, 'stand', 'worried' if f == 1 else None, ra=(120 if q else 92, 8), re=12, la=(160 if up else (92 if q else 120), 6), le=6 if up else 12, ll=(52 * q + 4, 0), lk=78 * q + 6, rl=(52 * (1 - q) + 4, 0), rk=78 * (1 - q) + 6, body=(4, 0, 0), head=(-22 if up else -8, 0, 0))
for f, rz, o in PULL:
    A.plant(m, f, (MX - .02 * (f - 10), MY - .02 + .02 * (f - 10), PZ(MY)), rz, 'stand', None, PZ(MY - .1), **o); hw = m.hand_world('L'); leg = {10: (6, 20), 12: (40, 70), 14: (58, 80), 15.5: (20, 30)}[f]; kr = {10: 180, 12: 178, 14: 170, 15.5: 150}[f]
    k.at(f, (EX + .3, -3.4, 2), kr, 'stand', 'shock' if f == 10 else None, la=({10: 168, 12: 160, 14: 128, 15.5: 96}[f], 4), le=0, ra=(60, 30), re=30, ll=(leg[0], 0), lk=leg[1], rl=(leg[0] * .3, 0), rk=leg[1] * .5, body=({10: 4, 12: 10, 14: 14, 15.5: 6}[f], 0, 0), head=(-20, 0, 0)); d = hw - k.hand_world('L'); loc = k.root.location + d; k.at(f, loc, kr, 'stand', None, la=({10: 168, 12: 160, 14: 128, 15.5: 96}[f], 4), le=0, ra=(60, 30), re=30, ll=(leg[0], 0), lk=leg[1], rl=(leg[0] * .3, 0), rk=leg[1] * .5, body=({10: 4, 12: 10, 14: 14, 15.5: 6}[f], 0, 0), head=(-20, 0, 0)); print('kid', f, [round(x, 2) for x in loc], 'roof', round(PZ(loc.y), 2)) if mode != 'anim' else None
A.plant(k, 17.2, (4.35, -2.86, PZ(-2.86)), 70, 'stand', None, PZ(-2.9), la=(40, 20), ra=(50, 20), ll=(20, 0), lk=30, rk=20, body=(10, 0, 0), head=(-4, -20, 0)); m.at(17, (MX, MY, m.root.location.z), 44, 'stand', 'shock', la=(30, 20), ra=(20, 24), le=20, re=20, body=(4, 0, 0), head=(4, -30, 0), lift=m.pelvis.location.z - 2 * m.U)
SM, SK = (3.05, -3.10, PZ(-3.10)), (4.28, -3.12, PZ(-3.12)); SO = dict(ll=(80, 7), rl=(80, 7), lk=74, rk=74)
def SI(c, seat, f, rz, ex=None, **o): c.sit_at(seat, rz, 'sit', f, ex, **{**SO, **o})
SI(m, SM, 20.5, 22, None, body=(8, 0, 0), la=(6, 24), ra=(6, 24), le=6, re=6, head=(4, -36, 0)); SI(m, SM, 23, 20, 'scream', body=(-8, 0, 0), la=(-8, 26), ra=(-8, 26), le=4, re=4, head=(-8, -30, 0)); SI(m, SM, 27, 22, None, body=(-4, 0, 0), la=(-4, 24), ra=(-4, 24), le=4, re=4, head=(4, -8, 0))
SI(m, SM, 31, 26, 'shock', body=(2, 0, 0), la=(0, 22), ra=(0, 22), le=6, re=6, head=(3, 14, 0), lk=60, rk=84); SI(m, SM, 36, 28, None, body=(2, 0, 0), la=(0, 22), ra=(0, 22), le=6, re=6, head=(3, 22, 0), lk=84, rk=60)
SI(k, SK, 20.5, 26, None, body=(8, 0, 0), la=(30, 20), ra=(30, 20), head=(4, -34, 0)); SI(k, SK, 23, 24, 'open', body=(-6, 0, 0), la=(40, 30), ra=(40, 30), head=(-6, -26, 0)); SI(k, SK, 26, 20, None, body=(8, 0, 0), ra=(84, 40), re=0, la=(-4, 22), le=6, head=(8, -10, 0)); SI(k, SK, 28, 20, 'scream', body=(10, 0, 0), ra=(74, 42), re=0, la=(-4, 22), le=6, head=(12, 0, 0))
SI(k, SK, 32, 22, None, body=(9, 0, 0), ra=(80, 40), re=0, la=(-4, 22), le=6, head=(12, 8, 0), lk=50, rk=86); SI(k, SK, 36, 24, None, body=(10, 0, 0), ra=(72, 36), re=0, la=(-4, 22), le=6, head=(14, 14, 0), lk=86, rk=50)
for f in range(1, F + 3, 3): A.key_obj(m.tail, f, rot=(-30 - 16 * math.sin(f * .8), 0, 14 * math.sin(f * .5)))
# ================================================================ FIRE, SPARKS, STEAM, LIGHT
for j, (x, y, z, sz, f0) in enumerate(((-9.6, -5.2, 1.0, 1.6, None), (-19.6, -2.0, 4.3, 2.8, None), (-20.8, -2.8, 3.4, 1.7, None), (-18.6, -3.2, 3.3, 1.6, None), (-30, .4, 3.6, 2.2, None), (-13, -21.5, 1.2, 1.8, None), (-24, -20.5, 1.3, 1.5, None), (-7.0, -8.0, .7, .8, 8), (-4.6, -8.0, .7, .7, 11), (-41, -22, 1.4, 2.4, None))): Q.flame((x, y, z), sz, F, j * 1.3, f0=f0)
Q.sparks(F, lambda f, r: ((lambda y: (LV['front'](f, y) - r.uniform(.2, 5), y, 1.3))(r.uniform(-15, -3))), 70, 2, (.10, .26), (.022, .06), (.03, 0)); Q.sparks(F, lambda f, r: (r.uniform(-14, 4), r.uniform(-16, -4.5), .9), 30, 5, (.12, .28), (.02, .05), (.01, 0), f0=20)
l1 = W.light('Lv1', (2.5, -7.5, 2.4), 0, '#ff7426', 1.2)
for f, e in ((1, 90), (10, 260), (18, 800), (24, 640), (30, 760), (36, 680)): l1.data.energy = e; l1.data.keyframe_insert('energy', frame=f)
W.light('Lv2', (-13, -8, 3.2), 1500, '#ff7426', 1.5); W.light('FaceF', (7.4, -5.6, 5.6), 210, '#ffd9b0', .8)
# ================================================================ CAMERA: slide sideways (toward the street) at roof height, a little up
cam = T.camera((0, 0, 4), (0, 10, 4), 23)
def path(f):
    t = max(0, min(1, (f - 1) / 35.0)); v = .5 * t + .5 * T.ease(t); return Vector((9.7 - .2 * v, -4.6 - 1.7 * v, 4.55 + 1.05 * v)), Vector((-1.0, -4.05 - .35 * v, 3.75 + .1 * v)), 22.5
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
if os.environ.get('CAMX'):
    v = eval(os.environ['CAMX']); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.location = v[0]; T.aim(cam, v[1]); cam.data.lens = v[2]
W.finish(); A.render_block(s, mode, KEYF, __file__)
