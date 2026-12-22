"""SHOT 06 (F41): So our whole city packed up, and moved down after it.   whole@9 city@13 packed@17 moved@28 down@31
Convoy rolls DOWN the wall road. Camera: one move, from me on the wagon's roof out over the drop until the whole line hangs on the wall.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q2 as K
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
from kit_q2 import E, M, rad, put, sm, n2
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
FRAMES = 41; KEYF = dict(a=1, b=19, c=41)
s = D.setup('deep', spp, pct); K.threads(s); K.set_sun(48, -52, 5.2, (1.0, .84, .62))
G = .32; PIT = math.atan(G); Y0 = -330.0; V = .80                          # lead start y, metres per key frame
T.HAZE[:] = [B.lin('#7f8fe6'), 260, 2600, .62]
D.slope(G); rz = D.road_z
def lead(f): return Vector((-1.2, Y0 - V * (f - 1), rz(Y0 - V * (f - 1)) + .17))
# ---- the abyss: far canyon wall, rock towers, glowing dots, fog sheets
hz = list(T.HAZE); T.HAZE[1:3] = [500, 5200]; m = D.rock_mat('FarWall', -900, 420); T.HAZE[:] = hz; ms = D.rock_mat('SpireRock', -620, 160)
def fw(u, h): return (-470 + .6 * W._terr(h + 8 * n2(u, 3, 90., 2.), 120, 26) + 70 * abs(n2(u, h * .2, 120., 3.)) + 18 * n2(u, h, 34., 5.), u, 520 + 60 * n2(u, 0, 160., 7.) - h)
W._wall('FarW', fw, [-700 + 15 * k for k in range(270)], [0, 3] + [12 + 11 * k for k in range(118)], m)
for k, (x, y, top, R) in enumerate([(-112, 10, -140, 19), (-190, 170, -40, 24), (-270, 60, -150, 30), (-150, 420, 60, 30), (-300, 520, 30, 40), (-330, -160, -170, 32), (-95, -210, -262, 15)]): W.spire(f'Sp{k}', x, y, top, R, k).data.materials[0] = ms
for k, (z, al) in enumerate(((-350, .14), (-440, .22), (-540, .32), (-650, .45), (-780, .6))): K.fog_layer(z, 6000, ('#3a49b8', '#2f3fae', '#2433a0', '#1b2a8f', '#152078')[k], al, (0, 0), k)
r = random.Random(3)
for k in range(240):
    c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; T.sphere(f'dt{k}', r.uniform(.8, 3.2), (-60 - 620 * r.random(), r.uniform(-420, 420), -200 - 480 * r.random()), B.glow(f'Bio{c}', c, 2.4), seg=20, ring=12)

from mathutils.bvhtree import BVHTree
def on_wall(ob, n, y, z, sz, seed, glow=.35):
    """Big corals + glowing buds rooted on the rock face (mesh BVH, no scene refresh)."""
    me = __import__('bpy').data.objects[ob].data; bv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons]); rr = random.Random(seed); k = t = 0
    while k < n and t < n * 20:
        t += 1; yy = rr.uniform(*y); zz = rz(yy) + rr.uniform(*z); loc, nn, _, _ = bv.ray_cast(Vector((-420, yy, zz)), Vector((1, 0, 0)))
        if loc is None or abs(loc.x) < 9: continue
        if nn.x > 0: nn = -nn
        k += 1; up = (nn + Vector((0, 0, .9))).normalized(); q = up.to_track_quat('Z', 'Y').to_euler(); c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]
        if rr.random() < glow: T.sphere(f'wb{ob}{k}', rr.uniform(.5, 1.3), loc + nn * .5, B.glow(f'Bio{c}', c, 2.4), seg=16, ring=10)
        else: put(W.coral_mesh(rr.choice(['branch', 'brain', 'tubes', 'table', 'fan', 'branch']), rr.randrange(8)), loc, q, rr.uniform(*sz))
on_wall('SlDn', 150, (-460, -60), (-190, -8), (2.5, 6.5), 1); on_wall('SlUp', 110, (-420, 60), (8, 150), (2.0, 5.5), 2, .1)

T.anim_setup(FRAMES)
# ---- convoy (one moving parent, linear)
cv = E('convoy'); L = K.LUG
def on(root, dy, x=0.0): root.parent = cv; root.location = (x, dy, G * dy); root.rotation_euler = (PIT, 0, 0); return root
wag = on(K.wagon(), 0); ltop = K.luggage('wl', K.H['wagon_g'], 2.18, 1.7, .25, 1.85, 4, 2, False)
order = [('car', '#ff5a4a', 7), ('house', '#ff8a3d', 0), ('car', '#ffc53d', 9), ('guard', '#3f7fe0', 0), ('car', '#f28fb8', 6), ('wheel', '#ef476f', 0), ('palm', '#ffc53d', 1), ('car', '#46b85a', 5), ('hotel', '#8f5fd0', 0), ('car', '#ff8a3d', 3), ('boat', '#2fb5a8', 0), ('cabins', '#ff5a4a', 2), ('car', '#3f7fe0', 8), ('house', '#46b85a', 1), ('load', '#f28fb8', 5), ('car', '#ffc53d', 11), ('hotel', '#ff5a4a', 1), ('car', '#19c8c0', 13), ('palm', '#3f7fe0', 2), ('house', '#ffc53d', 2), ('car', '#ff5a4a', 2), ('load', '#8f5fd0', 9), ('car', '#46b85a', 4), ('car', '#ff8a3d', 15)]
dy = 0; prev = 'car'; VV = [wag]
for k, (kd, c, sd) in enumerate(order):
    dy += (8.4 if kd == 'car' and prev == 'car' else 10.4 if 'car' in (kd, prev) else 12.6) + (1.5 if k > 8 else 0); prev = kd
    v = K.car(f'cv{k}', c, sd) if kd == 'car' else K.loaded_truck(f'cv{k}', kd, c, sd); VV.append(on(v, dy))
    if kd == 'car' and k < 9: K.rider(k, v, (0, -.55 if k else -.62, 1.88), r.uniform(-30, 30), f'rc{k}', expr=['smile', 'open', 'grin', 'smile', 'open'][k % 5], la=(60, 30), ra=(150 if k % 4 == 0 else 60, 30))
for f, y in ((1, 0), (FRAMES, FRAMES - 1)): p = lead(f); K.key(cv, 'location', f, p)
for i, v in enumerate(VV):                                                       # soft suspension bob
    if i > 10: break
    z = v.location.z
    for f in range(1, FRAMES + 1, 3): K.key(v, 'location', f, (v.location.x, v.location.y, z + (.035 if (f // 3 + i) % 2 else 0)))
for w in K.H['wagon_wh']: K.key(w, 'rotation_euler', 1, (0, 0, 0)); K.key(w, 'rotation_euler', FRAMES, (V * 40 / .42, 0, 0))
# ---- the big beach ball slips off our luggage, bounces over the edge and falls for ever
W.floatie('wfl', (0, 1.05, ltop + .16), '#ff5d8f', (rad(8), rad(6), 0), .50, .17, K.H['wagon_g']); bl = W.ball('bball', (0, 0, 0), .40); r6 = math.cos(PIT)
def rel(f, x, y, h): p = lead(f); return p + Vector((x, y, G * y + h))
P = [(1, rel(1, 0, 1.05, ltop + .42)), (11, rel(11, 0, 1.05, ltop + .42)), (13, rel(13, -.8, 1.2, ltop + 1.0))]
Yb = lead(13).y + 2.5; P += [(17, Vector((-3.4, Yb - 1.5, rz(Yb - 1.5) + .6))), (20, Vector((-5.4, Yb - 3.5, rz(Yb - 3.5) + 2.6))), (23, Vector((-7.6, Yb - 5.5, rz(Yb - 5.5) + .5))), (26, Vector((-11.5, Yb - 7, rz(Yb) + 1.4)))] + [(26 + 3 * k, Vector((-11.5 - 2.2 * k, Yb - 7 - 1.2 * k, rz(Yb) + 1.4 - 1.5 * (3 * k) ** 1.5))) for k in range(1, 6)]
for k, (f, q) in enumerate(P): K.key(bl, 'location', f, q); K.key(bl, 'rotation_euler', f, (k * 1.3 if k > 1 else 0, k * .7 if k > 1 else 0, 0))
# ---- edge of the road: rope with little flags between the posts, shells and corals on the shoulder
fl = [M(f'Flag{c}', c, .6) for c in ('#ff5a4a', '#ffd23f', '#5fc8ff', '#5fe08a')]; rf = random.Random(8); y = -460.0
while y < -40:
    b = y + 5; T.tube('rope', [(-6.0, y, rz(y) + 1.15), (-6.0, y + 2.5, rz(y + 2.5) + .85), (-6.0, b, rz(b) + 1.15)], .035, M('Rope', '#fff0c9', .8))
    for j in range(3): q = y + 1.0 + j * 1.5; hz = rz(q) + 1.02 - .16 * (1 - abs(j - 1)); T.tri_obj('fg', [(-6.02, q - .22, hz), (-6.02, q + .22, hz + .07), (-6.02, q, hz - .42)], [(0, 1, 2)], fl[(int(y / 5) + j) % 4])
    for _ in range(4):
        q = y + rf.uniform(0, 5); x = rf.uniform(-8.4, -6.5) if rf.random() < .7 else rf.uniform(5.6, 7.5); kd = rf.choice(['star', 'star', 'clam', 'brain', 'rock', 'anemone', 'branch', 'tubes']); sc = rf.uniform(.22, .55)
        put(W.rock_mesh(rf.randrange(6)) if kd == 'rock' else W.coral_mesh(kd, rf.randrange(8)), (x, q, rz(q) + .03), (PIT, 0, rf.uniform(0, 6)), sc)
    y += 5
# ---- sand blown over the asphalt, starfish and shells on the lane
SD = K.two('DriftSand', '#f0b98a', '#d98f86', .5, .9)
for k in range(44):
    x = rf.choice((-1, -1, 1)) * rf.uniform(4.2, 5.6); y = rf.uniform(-385, -240); L_, w_ = rf.uniform(1.4, 4.2), rf.uniform(.3, .9); v = []
    for q in range(28): an = q * math.tau / 28; yy = y + math.sin(an) * L_ * (1 + .2 * math.cos(3 * an + k)); v.append((x + math.cos(an) * w_ * (1 + .25 * math.sin(2 * an + k)), yy, rz(yy) + .172 + .0004 * k))
    T.tri_obj('drift', v, [tuple(range(28))], SD)
for k in range(60): x, y = rf.uniform(-4.9, -2.4) if k % 4 else rf.uniform(1.2, 4.6), rf.uniform(-385, -250); put(W.coral_mesh(rf.choice(['star', 'star', 'clam']), rf.randrange(8)), (x, y, rz(y) + .175), (PIT, 0, rf.uniform(0, 6)), rf.uniform(.2, .42))
# ---- cast: me on the roof, legs over the windscreen, holding the rack; kid behind waving; grandpa driving
g = K.H['wagon_g']; me = K.me(); me.root.parent = g
def sit(f, e=None, **ov): me.sit_at((-.35, -.95, 2.0), ov.pop('rz', 0), 'sit', f, e, **{**dict(la=(30, 38), ra=(30, 38), le=6, re=6, ll=(84, 4), rl=(84, 4), lk=72, rk=72), **ov})
sit(1, 'open', head=(4, -14, 0)); sit(6, None, head=(16, -44, -6), body=(6, 0, 5)); sit(12, 'shock', head=(26, -52, -8), body=(12, -8, 9)); sit(17, None, head=(24, -50, -8), body=(10, -8, 8)); sit(21, 'open', head=(-4, -20, 0), body=(0, 0, 0)); sit(26, 'grin', head=(-6, -34, 4)); sit(41, None, head=(6, -40, 0), body=(4, 0, 4))
kid = W.beach_folk(2, 'kidR'); kid.root.parent = g; kid.sit_at((.52, -.9, 2.0), 0, 'sit', 1, 'smile', ra=(20, 30), la=(20, 20), lk=60, rk=60)
for k, f in enumerate(range(5, 42, 4)): kid.sit_at((.52, -.9, 2.0), 0, 'sit', f, 'grin' if k == 1 else None, ra=(20, 30), la=(20, 150 if k % 2 else 118, 0), le=20 if k % 2 else 50, lk=60, rk=60, head=(-4, -20, 6 if k % 2 else -6))
gd = W.beach_folk(6, 'drv', 1.42); gd.root.parent = g; gd.sit_at((.42, -.35, .72), 0, 'sit', None, None, la=(62, -4), ra=(62, -4), le=30, re=30); gd.set_face(*gd.EXPR['smile'], key=False)
T.cyl('strw', .2, .2, .05, (.42, -.86, 1.28), M('Tyre', '#26262b', .8), seg=18, rot=(rad(66), 0, 0)).parent = g
# ---- camera: rel. to the lead car, one eased slide outward
def path(f):
    t = (f - 1) / 40; u = .40 * t + .60 * T.ease(min(1, t / .97)); w = u ** 1.55; p = lead(f)
    loc = p + Vector((-2.3 - 30 * w, -5.9 - 49 * w, 3.1 + 20 * w)); q = sm(0, 1, u); d = Vector((2.35, 6.4, -.45)).normalized().lerp(Vector((.16, .97, -.20)), q); return loc, loc + d * 60, 25 - 2.5 * u
NEAR = [(17, 9, -.27, -.30), (19, 11, -.33, .02), (23, 12, -.30, -.42), (26, 14, -.16, -.55)]                            # (frame, metres ahead, right, up) on the lens' left side
# ---- glowing jellies drift up out of the deep, close to the lens
for k, (x, y, z, sc) in enumerate([(-24, -2, -9, 1.5), (-30, 14, -3, 1.1), (-19, 6, -20, 1.0), (-38, 30, -16, 2.0), (-27, -14, -22, 1.3), (-46, 55, 2, 2.2), (-34, 2, -34, 1.7), (-60, 70, -30, 2.6)] + [(0, 0, 0, q) for q in (.42, .34, .62, .5)]):
    j = K.jelly(f'jl{k}', ['#ff6bd6', '#5ff5ff', '#ffd76b', '#9dff7a'][k % 4], sc); p0 = lead(30) + Vector((x, y, z))
    if k > 7: fr, d, sx, sz = NEAR[k - 8]; l, tg, le = path(fr); fw = (tg - l).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); p0 = l + fw * d + rt * sx * d + rt.cross(fw) * sz * d
    for f in range(1, FRAMES + 5, 6): K.key(j, 'location', f, p0 + Vector((.8 * math.sin(f * .16 + k), 0, .16 * (f - 24)))); q = 1 + .09 * math.sin(f * .9 + k); K.key(j, 'scale', f, (sc * q, sc * q, sc / q)); K.key(j, 'rotation_euler', f, (.14 * math.sin(f * .1 + k), .14 * math.cos(f * .1 + k), k))
cam = T.camera((0, 0, 0), (0, 1, 0), 26)
for f in range(1, FRAMES + 1, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
K.lean(); B.finish(); K.linear_all(cv); [K.linear_all(w) for w in K.H['wagon_wh']]
A.render_block(s, mode, KEYF, __file__)
