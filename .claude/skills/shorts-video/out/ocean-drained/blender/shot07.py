"""SHOT 07 (F59): We drove past the longest mountains on Earth. Almost nobody had ever seen them.
drove@5 longest@16 mountains@21 Earth@27 nobody@41 seen@52
Camera: one move. Beside / in front of our wagon looking back, then a slow rise until the endless glowing chain fills the frame and the convoy is a string of lights.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import world as W, deep as D, kit_q2 as K
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
from kit_q2 import E, M, rad, put, sm, n2, two
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
FRAMES = 59; KEYF = dict(a=1, b=27, c=59)
s = D.setup('deep', spp, pct); K.threads(s); K.set_sun(42, -146, 4.6, (1.0, .84, .70))
Y0, V, X0 = 740.0, .95, -1.4
def lead(f): return Vector((X0, Y0 + V * (f - 1), .81))
def path(f):
    t = (f - 1) / 58; u = .30 * t + .70 * T.ease(min(1, t / .98)); w = u ** 1.6; p = lead(f)
    loc = p + Vector((-3.0 - 21 * w, 6.5 + 25 * w, 2.7 + 16.5 * sm(0, 1, u) * (.35 + .65 * u))); d = Vector((.48, -.87, .0)).normalized().lerp(Vector((.56, -.83, .16)).normalized(), sm(0, 1, u) ** 1.2); return loc, loc + d * 60, 22 - 1.5 * u
before = set(bpy.data.objects); D.ridge(); rz = D.H['ridge_z']; pts = [path(1 + k)[0] for k in range(59)]
for o in [o for o in bpy.data.objects if o not in before and o.type == 'MESH' and o.data.users > 1]:         # clear lane for the lens
    r_ = 2.0 + 1.6 * o.scale.x
    if any((o.location.x - q.x) ** 2 + (o.location.y - q.y) ** 2 < r_ * r_ and q.z < o.location.z + 2.2 * o.scale.x + 1.5 for q in pts): bpy.data.objects.remove(o)
r = random.Random(11); CO = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b']
def norm(x, y, d=3.0): return Vector((-(rz(x + d, y) - rz(x - d, y)) / (2 * d), -(rz(x, y + d) - rz(x, y - d)) / (2 * d), 1)).normalized()
for k in range(620):                                                                                     # coral forest + glow all over the lower slopes
    x = 9 + 130 * r.random() ** 1.3; y = Y0 + 60 - 640 * r.random() ** 1.15; z = rz(x, y); nn = norm(x, y); sc = (.55 + .024 * x) * r.uniform(.7, 1.6)
    if k % 5 < 2: c = CO[r.randrange(4)]; T.sphere(f'rg{k}', .16 + .008 * x, (x, y, z + .3), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
    else: put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)) if k % 5 != 4 or x > 42 else W.rock_mesh(r.randrange(6)), (x, y, z), (nn + Vector((0, 0, 1))).normalized().to_track_quat('Z', 'Y').to_euler(), sc)
for k in range(150):                                                                                     # verge: small stuff between road and slopes
    x = r.choice((-1, 1)) * r.uniform(5.7, 8.5); y = Y0 - 60 + 130 * r.random(); put(W.coral_mesh(r.choice(['star', 'star', 'anemone', 'brain', 'clam', 'tubes', 'branch']), r.randrange(8)), (x, y, rz(max(x, 0), y) if x > 0 else .4), (0, 0, r.uniform(0, 6)), r.uniform(.2, .5))
for y in range(int(Y0 - 330), int(Y0 + 80), 10): T.cyl('gp', .13, .13, 1.3, (5.7, y, 1.2), M('PostR', '#ff8a3d', .5), seg=8); T.sphere('gpl', .16, (5.7, y, 1.95), B.glow('PostGl', '#ffd76b', 2.0), seg=8, ring=6)
for k in range(210):                                                                                     # the flat side of the road, kept off the camera's line
    x, y = -6.5 - 60 * r.random() ** 1.3, Y0 - 230 + 300 * r.random(); sc = (.4 + .03 * abs(x)) * r.uniform(.6, 1.5)
    if any((x - q.x) ** 2 + (y - q.y) ** 2 < (2 + 1.6 * sc) ** 2 and q.z < 2 + 2.4 * sc for q in pts): continue
    put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)) if k % 5 else W.rock_mesh(r.randrange(6)), (x, y, .4), (0, 0, r.uniform(0, 6)), sc)
PL = []
for k, (x, y, h) in enumerate([(17, Y0 - 22, 7), (23, Y0 - 52, 10), (15, Y0 + 12, 6), (34, Y0 - 78, 13), (24, Y0 + 34, 9), (46, Y0 - 30, 14), (30, Y0 - 130, 13), (52, Y0 - 170, 17)]):
    z = rz(x, y); T.cyl(f'ch{k}', 1.9, .85, h, (x, y, z + h / 2 - .3), K.big_rock(), seg=11, smooth=False); T.cyl(f'chl{k}', .98, 1.05, .5, (x, y, z + h - .4), K.big_rock(), seg=11, smooth=False); T.sphere(f'chg{k}', .82, (x, y, z + h - .25), B.glow('Vent', '#ff8a2f', 3.0), seg=12, ring=8); PL.append(K.plume(f'pl{k}', (x, y, z + h - .1), 13 + h * .7, .75, 2.4 + h * .12, k, (3.5, -5)))

# sand drifts, starfish and shells blown over the asphalt
SD = two('DriftSand', '#e9a98f', '#c98ad0', .5, .9)
for k in range(46):
    x = r.choice((-1, 1)) * r.uniform(4.3, 5.5); y = Y0 - 70 + 150 * r.random(); L_, w_ = r.uniform(1.4, 4.2), r.uniform(.35, .95); v = [(max(-5.2, min(5.2, x + math.cos(q * .2244) * w_ * (1 + .25 * math.sin(q * .4488 + k)))), y + math.sin(q * .2244) * L_ * (1 + .2 * math.cos(q * .6732 + k)), .806 + .0004 * k) for q in range(28)]; T.tri_obj('drift', v, [tuple(range(28))], SD)
for k in range(70): x, y = r.uniform(-5, 5), Y0 - 60 + 135 * r.random(); put(W.coral_mesh(r.choice(['star', 'star', 'clam']), r.randrange(8)), (x, y, .81), (0, 0, r.uniform(0, 6)), r.uniform(.22, .42) if abs(x + 1.4) > 1.4 else .16)

for k in range(64):                                                                                      # close to the lens: starfish, shells, little corals on the lanes beside our wheels
    x = r.uniform(-4.9, -3.05) if k % 2 else r.uniform(.5, 4.8); y = Y0 + 2 + 56 * r.random(); kd = r.choice(['star', 'star', 'star', 'clam', 'anemone', 'brain']); put(W.coral_mesh(kd, r.randrange(8)), (x, y, .81), (0, 0, r.uniform(0, 6)), r.uniform(.24, .44) * (.7 if kd in ('anemone', 'brain') else 1))
for k in range(34):                                                                                      # first frames: the strip of road right under the lens
    x = r.uniform(-4.9, -2.75) if k % 5 < 3 else r.uniform(.2, 2.6); y = Y0 - 4 + 10 * r.random(); put(W.coral_mesh(r.choice(['star', 'star', 'clam']), r.randrange(8)), (x, y, .81), (0, 0, r.uniform(0, 6)), r.uniform(.16, .30))
for y in range(int(Y0 - 200), int(Y0 + 80), 4):                                                         # glowing road studs
    for x in (-4.95, 4.95): T.sphere('stud', .085, (x, y, .83), B.glow('StudG', '#5ff5ff', 2.2), (1, 1.4, .7), seg=8, ring=6)
T.anim_setup(FRAMES)
for k, o in enumerate(PL):
    for f in range(1, FRAMES + 4, 4): q = 1 + .05 * math.sin(f * .5 + k); K.key(o, 'scale', f, (q, q, 1 + .03 * math.sin(f * .37 + k * 2))); K.key(o, 'rotation_euler', f, (.02 * math.sin(f * .3 + k), .03 * math.sin(f * .23 + k), .012 * f))
# ---- convoy, same line-up as shot 06
cv = E('convoy', (0, 0, 0), None, (0, 0, math.pi)); g = None
def on(root, dy): root.parent = cv; root.location = (0, dy, 0); return root
wag = on(K.wagon(), 0); K.luggage('wl', K.H['wagon_g'], 2.18, 1.7, .25, 1.85, 4, 2)
order = [('car', '#ff5a4a', 7), ('house', '#ff8a3d', 0), ('car', '#ffc53d', 9), ('guard', '#3f7fe0', 0), ('car', '#f28fb8', 6), ('wheel', '#ef476f', 0), ('palm', '#ffc53d', 1), ('car', '#46b85a', 5), ('hotel', '#8f5fd0', 0), ('car', '#ff8a3d', 3), ('boat', '#2fb5a8', 0), ('cabins', '#ff5a4a', 2), ('car', '#3f7fe0', 8), ('house', '#46b85a', 1), ('load', '#f28fb8', 5), ('car', '#ffc53d', 11), ('hotel', '#ff5a4a', 1), ('car', '#19c8c0', 13), ('house', '#ffc53d', 2), ('car', '#ff5a4a', 2)]
dy = 0; prev = 'car'; VV = [wag]
for k, (kd, c, sd) in enumerate(order):
    dy += (8.4 if kd == 'car' and prev == 'car' else 10.4 if 'car' in (kd, prev) else 12.6) + (1.5 if k > 8 else 0); prev = kd
    v = K.car(f'cv{k}', c, sd) if kd == 'car' else K.loaded_truck(f'cv{k}', kd, c, sd); VV.append(on(v, dy))
    if kd == 'car' and k < 9: K.rider(k, v, (0, -.55 if k else -.62, 1.88), r.uniform(-30, 30), f'rc{k}', expr=['open', 'open', 'grin', 'smile', 'open'][k % 5], la=(60, 30), ra=(150 if k % 4 == 0 else 60, 30), head=(-14, -40, 0))
for f in (1, FRAMES): K.key(cv, 'location', f, lead(f))
for i, v in enumerate(VV[:9]):
    for f in range(1, FRAMES + 1, 3): K.key(v, 'location', f, (0, v.location.y, .035 if (f // 3 + i) % 2 else 0))
for w in K.H['wagon_wh']: K.key(w, 'rotation_euler', 1, (0, 0, 0)); K.key(w, 'rotation_euler', FRAMES, (V * 58 / .42, 0, 0))
# ---- cast on the roof (their right = the mountains)
g = K.H['wagon_g']; me = K.me(); me.root.parent = g
def sit(c, seat, f, e=None, **ov): c.sit_at(seat, ov.pop('rz', 0), 'sit', f, e, **{**dict(la=(30, 38), ra=(30, 38), le=6, re=6, ll=(84, 4), rl=(84, 4), lk=72, rk=72), **ov})
S1, S2 = (.42, -.95, 2.0), (-.62, -.9, 2.0)
sit(me, S1, 1, 'smile', head=(-2, 6, 0)); sit(me, S1, 5, None, head=(4, 2, 3), body=(3, 0, 3)); sit(me, S1, 9, None, head=(-2, -4, -3), body=(-3, 0, -3)); sit(me, S1, 13, 'open', head=(-6, -30, 0)); sit(me, S1, 17, None, head=(-16, -44, 4), body=(-6, -10, 0), la=(28, 38)); sit(me, S1, 22, 'shock', head=(-24, -40, 5), body=(-10, -10, 0)); sit(me, S1, 30, 'open', head=(-22, -20, 5), body=(-8, 0, 0)); sit(me, S1, 40, 'grin', head=(-24, -34, 0), body=(-8, 0, 0)); sit(me, S1, 59, None, head=(-26, -44, 4), body=(-8, 0, 0))
kid = W.beach_folk(2, 'kidR'); kid.root.parent = g; q = dict(lk=60, rk=60)
sit(kid, S2, 1, 'smile', head=(0, 10, 0), **q); sit(kid, S2, 8, None, head=(0, -20, 0), **q); sit(kid, S2, 12, 'open', ra=(40, 95), re=8, head=(-8, -44, 0), body=(-4, -10, 0), **q); sit(kid, S2, 16, None, ra=(52, 118), re=0, head=(-14, -40, 0), body=(-6, -10, 0), **q)
for k, f in enumerate(range(20, 60, 5)): sit(kid, S2, f, 'grin' if k == 0 else None, ra=(52, 112 + 10 * (k % 2)), re=6 * (k % 2), head=(-16, -30 + 20 * (k % 2) * (k < 2), 0), body=(-6, -10, 0), **q)
gd = W.beach_folk(6, 'drv', 1.42); gd.root.parent = g; gd.sit_at((.42, -.35, .72), 0, 'sit', None, None, la=(62, -4), ra=(62, -4), le=30, re=30); gd.set_face(*gd.EXPR['smile'], key=False)
T.cyl('strw', .2, .2, .05, (.42, -.86, 1.28), M('Tyre', '#26262b', .8), seg=18, rot=(rad(66), 0, 0)).parent = g
# ---- jelly swarm drifts up between us and the peaks (nobody@41)
for k in range(26):
    c = ['#ff6bd6', '#5ff5ff', '#ffd76b', '#9dff7a'][k % 4]; sc = r.uniform(.8, 2.4); l, tg, _ = path(38); fw = (tg - l).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw); d = r.uniform(34, 100); sc = min(sc, d / 30); p0 = l + fw * d + rt * d * r.uniform(-.44, .30) + up * d * r.uniform(-.14, .44); j = K.jelly(f'jl{k}', c, sc); ph = r.uniform(0, 6)
    p0.z = max(p0.z, 7)
    f0 = 27 + 9 * r.random(); K.key(j, 'scale', 1, (.001,) * 3); K.key(j, 'scale', f0, (.001,) * 3)
    for f in [f0 + 5 + 5 * i for i in range(8)]: e = max(0, 1 - (f - f0) / 18); K.key(j, 'location', f, p0 + Vector((math.sin(f * .15 + ph) * .9, 0, .30 * (f - 50) - 16 * e * e))); q_ = sc * (1 + .10 * math.sin(f * .9 + ph)); K.key(j, 'scale', f, (q_, q_, sc * sc / q_)); K.key(j, 'rotation_euler', f, (.14 * math.sin(f * .1 + ph), .14 * math.cos(f * .1 + ph), ph))
cam = T.camera((0, 0, 0), (0, 1, 0), 22)
for f in range(1, FRAMES + 1, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
K.lean(); B.finish(); K.linear_all(cv); [K.linear_all(w) for w in K.H['wagon_wh']]
A.render_block(s, mode, KEYF, __file__)
