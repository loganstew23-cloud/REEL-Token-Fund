"""SHOT 07 (F54): On floor 50, all the houses were on the ceiling, and then so was I.
A whole street hangs upside down over a bare round plaza. I look up with the lantern; my hood strings, my rope and small stones start to float; my feet leave the
ground, I tumble once and land on the ceiling street. The camera rises with me in one slow move and rolls half a turn, so the street ends the right way up.
Creepy: every window lights up the moment I land.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame>|s:1,8,.. [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector, Euler, Quaternion, Matrix
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
F = 54; KEYF = dict(a=16, b=42, c=53); rad = math.radians; r = random.Random(7); put = W.put; Z = 15.0; LAND = 48.5; OFF = 36.5
s = W.setup('flip', spp, pct); sm = W.sm
# ---------------------------------------------------------------- the two worlds
Q.ambient(1.75); Q.lit_glass(); TW = Q.ceiling_town(Z); Q.plaza(); s2 = T.sun(elev=-42, azim=32, energy=4.6, color=(1.0, .80, .76), angle=6)   # soft light from below for the hanging town
wall = Q.cave_wall(66, (0, 14), 46, W.stone(), (-180, 180), z0=-14); W.tint_glow()
for i in range(26):
    an = rad(-150 + i * 12); o = put(W.facade(r.randrange(12)), (math.sin(an) * 52, 14 + math.cos(an) * 52, -9 + 11.6 * (i % 2)), (0, 0, -an), .95, name=f'fc{i}'); o.color = (*[x * r.choice((1, .8, .4)) for x in B.lin(W.LEVEL_C[r.randrange(12)])], 1)
fl = T.cyl('Deep', 70, 70, .4, (0, 14, -10), W.M('DeepP', '#2a1650', .9), seg=48); fl.visible_shadow = wall.visible_shadow = False
for o in bpy.data.objects:
    if o.name.startswith('fc'): o.visible_shadow = False   # the far city never blocks the light that comes up from below
pm = W.V.puff_mat('DustP', '#5a3f92', '#ffb9cc', None, .20)
T.anim_setup(F); PF = []
for i in range(22):   # drifting dust between the worlds, clear of the middle lane
    x = r.choice((-1, 1)) * r.uniform(7.5, 24); y = r.uniform(4, 40); o = put(W.V.puff_mesh(i, pm), (x, y, r.uniform(4.5, 7.6)), (r.uniform(0, 6), r.uniform(0, 6), 0), (r.uniform(1.1, 2.4),) * 3, name=f'pf{i}'); o.scale.z *= .55; o.rotation_euler = (0, 0, r.uniform(0, 6)); o.visible_shadow = False; o.visible_glossy = False; p = o.location.copy(); A.key_obj(o, 1, p); A.key_obj(o, F + 3, p + Vector((r.uniform(.6, 1.6), .3, .25))); PF.append(o)
A.linear(PF)
# long ropes hanging from the street down to the plaza: they sway, then their ends curl up
RM = W.M('Rope', '#e8c890', .9)
for i, (x, y) in enumerate(((-3.0, 5.2), (3.1, 8.6), (-2.2, 14.5), (2.6, 19))):
    L = Q.chain(f'lr{i}', (x, y, Z - .1), None, 14, .98, .045, RM)
    for f in range(1, F + 4, 4):
        k = sm(20 + i, 46 + i, f)
        for j, e in enumerate(L): e.rotation_euler = (rad((1.2 + 13 * k) * math.sin(f * .16 + i + j * .62)), rad((1.4 + 15 * k) * math.sin(f * .13 + i * 2 + j * .55)), 0); e.keyframe_insert('rotation_euler', frame=f)
# small stones and dust lift off and fall up
SM = [W.two(f'PlzP{c}', '#a884b0', '#80649a', 1.3, .8) for c in range(4)]
for i in range(70):
    big = i < 46; q = r.uniform(.05, .17) if big else r.uniform(.012, .028); an, d = r.uniform(0, 6.28), 1.0 + 6.5 * r.random() ** .8; x, y = math.cos(an) * d, .8 + math.sin(an) * d
    if (abs(x - .5) < 1.3 and y < -2.0): x += 2.6 * (1 if x > .5 else -1)
    if big: o = put(W.K.rock_mesh(i % 6), (x, y, q * .5), (0, 0, i), q, name=f'stn{i}')
    else: o = T.sphere(f'dst{i}', q, (x, y, .05), B.glow('Spore', '#ffe0c0', 1.6), seg=6, ring=4)
    f0 = 20 + d * .9 + r.uniform(-2, 5); dur = r.uniform(19, 25); w = [r.uniform(-1, 1) * 260 for _ in range(3)]; A.key_obj(o, 1, (x, y, q * .5), (0, 0, i * 40)); f = int(f0)
    while f <= min(F + 3, f0 + dur + 2): u = max(0, min(1, (f - f0) / dur)); z = q * .5 + (Z - q * 1.0 - q * .5) * (.10 * sm(0, .35, u) + .90 * u ** 3.0); A.key_obj(o, f, (x + .3 * u * math.sin(i), y + .3 * u * math.cos(i), z), (w[0] * u, w[1] * u, i * 40 + w[2] * u)); f += 2
# ---------------------------------------------------------------- me
m = W.me(); U = m.U; e = W.lantern(m, 'L', 380); [setattr(bpy.data.objects[f'medr{k}'], 'hide_render', True) for k in (-1, 1)]
HS = [Q.chain(f'hs{k}', (k * .24 * U, -.56 * U, 1.92 * U), m.pelvis, 4, .17 * U, .035 * U, W.Wh()) for k in (-1, 1)]; TR = Q.chain('tr', (-.52 * U, 1.18 * U, 1.35 * U), m.pelvis, 9, .34 * U, .055 * U, RM)
base = dict(la=(112, 14), le=22, ra=(4, 10), re=16)
A.walk(m, 1, 9, (.0, 1.5, 0), (.0, .35, 0), 8, 0, lambda f: dict(la=(60 + 4 * f, 12), le=30, head=(-8 - 2.2 * f, 0, 0)), sw=20, kn=34)
for f, rz, p in ((11, 6, dict(base, head=(-34, 0, 0), body=(-5, 0, 0), ll=(6, 0), lk=6)), (18, 10, dict(base, la=(122, 16), le=14, head=(-38, 8, 3), body=(-8, 0, 0))), (25, 8, dict(base, la=(120, 18), le=16, head=(-36, -10, -3), body=(-7, 0, 0), ra=(10, 18), re=26))): A.plant(m, f, (0, .35 - .35 * sm(9, 12, f), 0), rz, 'stand', None, 0, **p)
A.plant(m, 30, (0, 0, 0), 4, 'stand', None, 0, **dict(base, la=(104, 26), le=22, ra=(24, 40), re=34, head=(8, 0, 0), body=(6, 0, 0), ll=(4, 6), rl=(4, 6), lk=8, rk=8))   # looks down: his heels go light
A.plant(m, 34, (0, 0, 0), 2, 'stand', None, 0, **dict(la=(90, 48), le=24, ra=(66, 56), re=36, head=(16, 6, 4), body=(9, 4, 0), ll=(14, 8), rl=(-6, 8), lk=22, rk=12))
FL = {37: dict(la=(120, 60), le=26, ra=(150, 50), re=30, ll=(34, 8), rl=(-14, 10), lk=46, rk=20, body=(10, 0, 0), head=(12, 10, 0)), 40: dict(la=(70, 80), le=20, ra=(168, 34), re=20, ll=(-12, 14), rl=(52, 10), lk=20, rk=62, body=(-6, 0, 6), head=(-14, -14, 0)), 43: dict(la=(150, 50), le=30, ra=(80, 80), re=24, ll=(58, 12), rl=(-8, 16), lk=70, rk=16, body=(14, 0, -6), head=(8, 16, 6)), 46: dict(la=(80, 84), le=14, ra=(100, 78), re=18, ll=(16, 12), rl=(34, 12), lk=24, rk=52, body=(6, 0, 4), head=(12, -8, 0)), 48: dict(la=(60, 78), le=12, ra=(60, 80), re=12, ll=(8, 10), rl=(12, 10), lk=12, rk=18, body=(4, 0, 0), head=(14, 0, 0))}
CZ = .80   # tumble round the middle of the body, not the feet
def pose_at(f):
    u = max(0, min(1, (f - OFF) / (LAND - OFF))); z = CZ + (Z - 2 * CZ) * (.55 * sm(0, 1, u) + .45 * u ** 1.5) + .10 * sm(33.5, 36.5, f) * (1 - u); k = sm(.04, .97, u); return Vector((.10 * math.sin(u * math.pi), 0, z)), Euler((math.pi * k, .16 * math.sin(k * math.tau), math.pi * k), 'XYZ')
for f, p in FL.items(): m.P('stand', **p); m.key(f, root=False)
f = 35
while f <= LAND:   # root path on every half frame of the flight
    c, R = pose_at(f); m.root.rotation_euler = R; m.root.location = c - R.to_matrix() @ Vector((0, 0, CZ)); m.root.keyframe_insert('location', frame=f); m.root.keyframe_insert('rotation_euler', frame=f); f += .5
def stand_up(f, **p):   # soles on the ceiling street: solved in his own upside-down space
    m.root.location = (0, 0, 0); m.root.rotation_euler = (0, 0, 0); m.P('stand', **p); d = -A.sole_z(m); m.pelvis.location.z += d; m.root.rotation_euler = (math.pi, 0, math.pi); m.root.location = (0, 0, Z); m.key(f)
stand_up(LAND, la=(50, 60), le=10, ra=(50, 62), re=10, ll=(16, 10), rl=(16, 10), lk=20, rk=20, body=(8, 0, 0), head=(14, 0, 0))
stand_up(50, la=(30, 74), le=16, ra=(34, 78), re=16, ll=(44, 14), rl=(44, 14), lk=66, rk=66, body=(24, 0, 0), head=(4, 0, 0))
stand_up(52, la=(16, 80), le=14, ra=(16, 78), re=16, ll=(8, 12), rl=(8, 12), lk=12, rk=12, body=(-3, 0, 5), head=(-6, 6, 8))
stand_up(54, la=(14, 74), le=16, ra=(14, 84), re=14, ll=(5, 12), rl=(5, 12), lk=8, rk=8, body=(1, 0, -5), head=(-4, -6, -8)); stand_up(57, la=(14, 70), le=16, ra=(14, 76), re=14, ll=(5, 12), rl=(5, 12), lk=8, rk=8, body=(0, 0, 2), head=(-4, 0, 2))
for f, x in ((1, 'worried'), (11, 'open'), (28, 'worried'), (34, 'shock'), (38, 'scream'), (50, 'strain'), (51.5, 'shock')): m.face(f, x)
# lantern, strings and rope: hang down -> float -> trail -> hang towards the ceiling
W.upright(e, [1 + .5 * k for k in range(0, 2 * F + 5)], lambda f: (180 * sm(36, 47, f) + 7 * math.sin(f * .6) * (1 + sm(24, 34, f)), 6 * math.sin(f * .45 + 1) + 16 * sm(26, 35, f) * (1 - sm(40, 48, f)), 0))
for i, f in enumerate(range(1, F + 4, 2)):
    k = sm(17, 33, f) * (1 - sm(44, 49, f)); b = .35 * math.exp(-max(0, f - 49) * .5) * math.sin((f - 49) * 1.5) if f > 49 else 0
    for j, L in enumerate(HS): Q.bend(L, f, -(12 + 150 * k + 60 * b), 5 + 12 * k, f * .5 + j * 2, base=-14 - 52 * k)
    Q.bend(TR, f, 14 + 135 * k + 70 * b, 5 + 9 * k, f * .42, base=8 + 46 * k)
# ---------------------------------------------------------------- lights: face, near street lamps, windows on when I land
ff = W.light('FaceF', (1.3, -2.2, 1.0), 115, '#ffd2c0', .4)
for f in range(1, F + 4, 2): c, _ = pose_at(f); k = sm(OFF, LAND, f); A.key_obj(ff, f, (1.3 - .5 * k, -2.3, c.z + .75 - .9 * k))
for i, (x, y) in enumerate(((-2.63, -.6), (2.63, 6.0))): W.light(f'SLp{i}', (x, y, Z - 3.1), 170, '#ffc060', .15)
gl = B._M['WinGlass2']
for f, v in ((1, -12), (47.8, -12), (49.5, 6), (51.5, 26), (54, 80), (58, 90)): W.V.key_val(gl, 'LitY', f, v)
for f, v in ((1, 2.7), (44, 2.7), (51, 1.6), (57, 1.6)): s2.data.energy = v; s2.data.keyframe_insert('energy', frame=f)   # dusk drops as the windows wake up
wl = W.light('WinL', (0, 4, Z - 2.4), 0, '#ffc25a', 1.2)
for f, v in ((1, 0), (48, 0), (50, 520), (57, 640)): wl.data.energy = v; wl.data.keyframe_insert('energy', frame=f)
# ---------------------------------------------------------------- camera: rises with me and turns over once, slowly
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 21); cam.rotation_mode = 'QUATERNION'; pq = None
def cpath(f):
    k = sm(28, 53.8, f); c, _ = pose_at(f); pre = sm(1, 26, f); mid = math.sin(math.pi * k)
    loc = Vector((1.05 - .25 * pre - .60 * k, -6.75 + .028 * min(f, 30) + 1.25 * k + .55 * mid, 1.0 + .15 * pre + (Z - 1.15 - 1.85) * k ** 1.7)); up = Vector((-.05, 3.4, 5.7 + .3 * pre)); end = Vector((0, 2.6, Z - 1.85)); w1 = sm(23, 34, f) * (1 - sm(44, 52.5, f))
    return loc, up.lerp(end, sm(38, 51, f)).lerp(Vector((0, 0, c.z + 1.0 * (1 - k) - .5 * k)), .90 * w1), math.pi * sm(24, 54.5, f)
for h in range(0, 2 * F + 5):
    f = 1 + h * .5; loc, tgt, ro = cpath(f); q = (tgt - loc).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), ro)
    if pq is not None and pq.dot(q) < 0: q.negate()
    pq = q.copy(); cam.location = loc; cam.rotation_quaternion = q; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
W.finish(); Q.run(s, mode, KEYF, __file__)
