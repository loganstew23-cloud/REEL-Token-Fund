"""SHOT 02 (F66): About 1,350 of them can still blow. One morning, they all did.
Our bright kitchen: breakfast. One far volcano pops, we freeze; a second one, the table dances; we run to the window; ALL of them pop, left to right.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import kit_q1 as Q
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 66; KEYF = dict(a=13, b=44, c=64); rad = math.radians
s = W.setup('day', spp, pct); Q.threads(s); W.town(my=False); kt, P = Q.kitchen(); O = Q.KO; FL = O.z
# ---- volcanoes: middle one @9, the left one @38, then all the rest left to right @56-62
F0 = {3: 9, 1: 38}; rest = [9, 4, 12, 7, 11, 6, 10, 13, 5, 8, 2, 0]
for k, i in enumerate(rest): F0[i] = 56 + 6 * k / 11
Q.clear_trees(-14, 14, 10, 90); V = Q.far_field(F0, F)
for i, v in V.items(): W.boom(v, F0[i], 24 if i in (0, 1, 3) else 10, .05 if i in (0, 1, 3) else .06, i)
W.boom(V[3], 9, 12, .10, 8); W.boom(V[1], 38, 12, .09, 9)
for o in [o for o in bpy.data.objects if o.name.endswith('_fl')]:                                          # bigger cartoon bursts, readable from the kitchen
    o.parent_type = 'OBJECT'; e = B.empty(o.name + 'S', o.location, o.parent); e.scale = (2.1,) * 3; o.parent = e; o.location = (0, 0, 0)
T.anim_setup(F)
SH = lambda f: (.35 if 9 <= f < 14 else 0) + (min(1.0, .45 + (f - 38) * .04) if f >= 38 else 0)          # how hard the house shakes
# ================================================================ ACTING (local kitchen frame)
m, k = W.me(), W.kid(); m.root.parent = kt; k.root.parent = kt
def aim_to(c, o, side, sx, d):
    """Prop in the hand points at the mouth in the EAT pose (fwd 50, out -65, elbow 40): -Z = toward the mouth, -Y = up."""
    b = Vector((.48 * sx, 1.13, -1.03)).normalized(); u = Vector((-.5 * sx, .85, -.15)); y = -(u - b * u.dot(b)).normalized(); z = -b; x = y.cross(z); o.parent = c.el[side]; o.location = (Vector((0, 0, -.9)) + b * d) * c.U; o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
sp = W.join([T.cyl('h', .010, .012, .24, (0, 0, .09), B.mat('Steel', '#dfe6f2', .2, .6), seg=8), T.sphere('b', .034, (0, 0, -.045), B.mat('Steel', '#dfe6f2', .2, .6), (1, .45, 1.35), seg=14, ring=8), W.put(Q.loop_mesh('#ff4f6d'), (.0, -.02, -.045), (rad(70), 0, 0), .9)], 'Spoon')
spo = W.put(sp, (0, 0, 0)); aim_to(m, spo, 'R', 1, 1.0)
tst = W.join([Q.rb((.13, .03, .13), (0, 0, 0), B.mat('Toast', '#e0a050', .8), .012), Q.rb((.10, .012, .10), (0, -.016, 0), B.mat('Jam', '#ff4f6d', .3), .005)], 'ToastK'); tso = W.put(tst, (0, 0, 0)); aim_to(k, tso, 'L', -1, .74)
SA, SB = (-.90, -3.02, .40), (.90, -3.02, .56)
def sitm(f, rz, ex=None, dz=0, **o): m.sit_at((SA[0], SA[1], SA[2] + dz), rz, 'sit', f, ex, **{**dict(ll=(84, 8), rl=(84, 8), lk=66, rk=66, la=(52, 4), le=42), **o})
def sitk(f, rz, ex=None, dz=0, **o): k.sit_at((SB[0], SB[1], SB[2] + dz), rz, 'sit', f, ex, **{**dict(ll=(84, 8), rl=(84, 8), lk=60, rk=60, ra=(52, 4), re=42), **o})
HALF = dict(ra=(64, -62), re=50); DIP = dict(ra=(30, -42), re=34)
sitm(1, 58, 'smile', head=(4, 0, 0), **DIP); sitm(5, 58, None, head=(-4, 0, 0), **HALF); sitm(8, 58, None, head=(-7, 0, 0), **HALF)
sitm(10, 58, 'shock', .06, head=(-8, 6, 0), body=(-5, 0, 0), **HALF); sitm(12, 58, None, head=(-6, 8, 0), body=(-4, 0, 0), **HALF); sitm(15, 62, None, head=(-4, 58, 0), **HALF); sitm(26, 62, None, head=(-4, 60, 0), **HALF)
sitm(30, 60, 'worried', head=(0, 4, 0), **HALF); sitm(37, 60, None, head=(2, 0, 0), **HALF); sitm(39, 60, 'scream', .10, head=(-12, 20, 0), body=(-8, 0, 0), ra=(74, 14), re=70, la=(80, 20), le=60)
sitm(41, 60, None, head=(6, 0, 0), ra=(70, 10), re=60, la=(58, 6), le=20); sitm(44, 60, None, .03, head=(8, -14, 0), ra=(72, 12), re=64, la=(58, 6), le=20); sitm(47, 64, 'shock', head=(0, 40, 0), body=(10, 0, 0), ra=(70, 10), re=70, la=(50, 6), le=20)
sitk(1, -58, 'grin', head=(10, 0, 0), la=(38, -50), le=34); sitk(4, -58, None, head=(0, 0, 4), la=(66, -64), le=52); sitk(8, -58, None, head=(4, 0, -4), la=(58, -62), le=44)
sitk(10, -58, 'shock', .08, head=(-10, -6, 0), la=(66, 6), le=80, ra=(80, 20), re=60); sitk(12, -58, None, head=(-6, -10, 0), la=(42, -54), le=34); sitk(16, -62, None, head=(-6, -58, 0), la=(42, -54), le=34); sitk(27, -62, None, head=(-6, -60, 0), la=(42, -54), le=34)
sitk(31, -60, 'open', head=(-6, 0, 0), la=(40, -50), le=32); sitk(37, -60, None, head=(-4, 0, 0), la=(40, -50), le=32); sitk(39, -60, 'scream', .12, head=(-14, 0, 0), la=(150, 26), le=60, ra=(150, 26), re=60)
sitk(41, -60, None, head=(-4, 0, 6), la=(140, 26), le=80, ra=(140, 26), re=80); sitk(44, -60, None, .04, head=(-6, 0, -6), la=(150, 26), le=70, ra=(150, 26), re=70); sitk(47, -66, 'shock', head=(-6, -40, 0), la=(70, 8), le=60)
def run(c, f, x, y, rz, ph, z=0, **o):
    q = [dict(ll=(46, 0), rl=(-34, 0), lk=16, rk=62), dict(ll=(6, 0), rl=(10, 0), lk=8, rk=64), dict(ll=(-34, 0), rl=(46, 0), lk=62, rk=16), dict(ll=(10, 0), rl=(6, 0), lk=64, rk=8)][ph % 4]; w = [1, 0, -1, 0][ph % 4]
    A.plant(c, f, (x, y, z), rz, 'stand', None, FL + z + (.05 if ph % 2 else 0), **{**dict(la=(-42 * w, 10), ra=(42 * w, 10), le=70, re=70, body=(11, 5 * w, 0), head=(-8, 0, 0)), **q, **o})
A.key_obj(tso, 1, scale=1); A.key_obj(tso, 47, scale=1); A.key_obj(tso, 47.6, scale=.001); t2 = W.put(tst, (0, 0, 0), parent=kt)          # she drops the toast on the table
for f, p_, r_, q_ in ((1, (.62, -3.0, .95), (0, 0, 0), .001), (47, (.62, -3.0, .95), (60, 0, 0), .001), (47.6, (.60, -2.98, .93), (40, 20, 0), 1), (49, (.52, -2.86, .81), (-80, 0, 30), 1), (50, (.50, -2.84, .86), (-60, 20, 40), 1), (51, (.49, -2.83, .80), (-90, 0, 40), 1)): A.key_obj(t2, f, p_, r_, q_)
# me: up @49, five steps round the table to the sill
A.plant(m, 49, (-1.02, -2.72, 0), 120, 'stand', None, FL, la=(30, 14), ra=(50, 6), re=60, body=(12, 0, 0), head=(-6, 40, 0))
for j, (f, x, y, rz) in enumerate(((50.5, -.98, -2.34, 168), (51.7, -.94, -1.96, 178), (52.9, -.86, -1.56, 176), (54.1, -.74, -1.16, 174), (55.3, -.62, -.84, 172))): run(m, f, x, y, rz, j)
LEAN = dict(la=(64, 10), le=14, ra=(66, 20), re=26); MX, MY = -.62, -.60
A.plant(m, 56.6, (MX, MY, 0), 168, 'stand', None, FL, body=(12, 0, 0), head=(-6, 0, 0), **LEAN)
A.plant(m, 58, (MX, MY, 0), 166, 'stand', 'scream', FL, body=(4, 0, 0), head=(-16, 4, 0), **LEAN); A.plant(m, 60, (MX, MY, 0), 160, 'stand', None, FL, body=(9, 0, 0), head=(-14, -14, 0), **LEAN)
A.plant(m, 62.5, (MX, MY, 0), 142, 'stand', 'scream', FL, body=(6, 0, 0), head=(-10, -66, 0), **LEAN); A.plant(m, 66, (MX, MY, 0), 138, 'stand', None, FL, body=(7, 0, 0), head=(-8, -72, 3), **LEAN)
A.plant(k, 49, (1.02, -2.72, 0), -120, 'stand', None, FL, la=(40, 14), ra=(40, 14), body=(10, 0, 0), head=(-6, -40, 0))
for j, (f, x, y, rz) in enumerate(((50.3, .98, -2.36, -168), (51.3, .92, -2.0, -176), (52.3, .84, -1.64, -176), (53.3, .74, -1.28, -174), (54.3, .66, -.96, -176))): run(k, f, x, y, rz, j)
KX, KY, KZ = .62, -.62, .40; KL = dict(la=(74, 16), le=20, ra=(74, 16), re=20)
A.plant(k, 55.2, (KX, -.80, .30), -178, 'cheer', None, FL + .36, ll=(50, 0), rl=(40, 0), lk=80, rk=80); A.plant(k, 56.6, (KX, KY, KZ), -174, 'stand', None, FL + KZ, body=(10, 0, 0), head=(-8, 0, 0), **KL)
A.plant(k, 58.2, (KX, KY, KZ), -172, 'stand', 'scream', FL + KZ + .06, body=(0, 0, 0), head=(-18, 0, 0), **KL); A.plant(k, 60, (KX, KY, KZ), -166, 'stand', None, FL + KZ, body=(6, 0, 0), head=(-14, 14, 0), **KL)
A.plant(k, 62.5, (KX, KY, KZ), -146, 'stand', 'shock', FL + KZ, body=(4, 0, 0), head=(-10, 66, 0), **{**KL, 'ra': (140, 40), 're': 60}); A.plant(k, 66, (KX, KY, KZ), -142, 'stand', None, FL + KZ, body=(4, 0, 0), head=(-10, 72, 0), **{**KL, 'ra': (150, 40), 're': 70})
for f in range(1, F + 3, 3): A.key_obj(m.tail, f, rot=(-20 - (10 + 22 * (49 < f < 57)) * abs(math.sin(f * .7)), 0, 10 * math.sin(f * .5)))
# ================================================================ THE ROOM SHAKES
r = random.Random(4)
for n, o in P.items():
    if n == 'pans':
        for j, e in enumerate(o):
            for f in range(1, F + 3): h = SH(f); A.key_obj(e, f, rot=((4 + 26 * h) * math.sin(f * .95 + j * 1.3), 5 * h * math.sin(f * 1.4 + j), 0))
    elif n == 'curt':
        for j, e in enumerate(o):
            for f in range(1, F + 3, 2): h = SH(f); A.key_obj(e, f, rot=((2 + 9 * h) * math.sin(f * .5 + j) - 4 * h, 0, 3 * h * math.sin(f * .8 + j)))
    elif n in ('box', 'milk', 'juice', 'toast', 'bowlA', 'bowlB', 'plant0', 'plant1'):
        p0 = Vector(o.location); a_ = dict(box=.05, milk=.09, juice=.04, toast=.05).get(n, .03); q = r.uniform(0, 6)
        for f in range(1, F + 3): h = SH(f); j = abs(math.sin(f * 1.35 + q)); A.key_obj(o, f, p0 + Vector((0, 0, a_ * h * j)), (5 * h * math.sin(f * 1.35 + q), 6 * h * math.cos(f * 1.35 + q), 0))
    elif n == 'loops':
        for e in o:
            p0, r0, q, am, pr = Vector(e.location), tuple(math.degrees(x) for x in e.rotation_euler), r.uniform(0, 6), r.uniform(.10, .30), r.uniform(.42, .60)
            d = Vector((r.uniform(-.10, .10), r.uniform(-.10, .10), 0))
            for f in range(1, F + 3): h = SH(f); w = f * pr + q; j = abs(math.sin(w)); u = max(0, min(1, (f - 38) / 24)); A.key_obj(e, f, p0 + d * u + Vector((0, 0, am * h * j - (.05 * u if e.name in ('loop3', 'loop4') else 0))), (r0[0] + 60 * h * math.sin(w * 2), r0[1] + 50 * h * math.sin(w * 2 + 1), 0))
    elif n == 'table':
        for f in range(1, F + 3): h = SH(f); A.key_obj(o, f, (0, -2.95, .012 * h * abs(math.sin(f * 1.7))), (1.1 * h * math.sin(f * 1.9), 1.1 * h * math.cos(f * 1.6), 0))
for e, dx, rz0 in ((P['chairA'], -.24, 60), (P['chairB'], .20, -60)):                                   # chairs get kicked back and tip over
    p0 = Vector(e.location); s_ = 1 if dx > 0 else -1
    for f, u, t in ((1, 0, 0), (47, 0, 0), (49, .8, -14), (51.5, 1.2, -4), (53, 1.2, 0)): A.key_obj(e, f, p0 + Vector((dx * u, -.30 * u, .0)), (t, 0, rz0 + s_ * 8 * u))
Mk = B.mat('Milk', '#ffffff', .2)                                                                          # milk drops leap out of the bowls and the jug
for j in range(16):
    bx = (-.40, .40, -.20)[j % 3]; by = (-3.01, -3.01, -2.62)[j % 3]; e = T.sphere(f'mdrop{j}', .016 + .008 * (j % 3), (bx, by, .8), Mk, (1, 1, 1.3), seg=10, ring=8); e.parent = kt; vx, vy = r.uniform(-.045, .045), r.uniform(-.045, .045); vz = r.uniform(.09, .15); f0 = 38 + (j * 1.9) % 16
    A.key_obj(e, 1, scale=.001); A.key_obj(e, f0 - .1, scale=.001)
    for t in range(0, 9): A.key_obj(e, f0 + t, (bx + vx * t, by + vy * t, max(.80, .88 + vz * t - .02 * t * t)), scale=(1, 1, 1.3) if t < 8 else .001)
# ================================================================ LIGHT: warm room lamp + orange flashes through the window
W.light('Room', (O.x, O.y - 3.6, FL + 3.5), 240, '#ffe2b8', .7); W.light('Fill', (O.x - .3, O.y - 5.6, FL + 2.0), 110, '#fff0dc', .8)
fl = W.light('Flash', (O.x, O.y + .75, FL + 2.5), 0, '#ff7a22', .6); wm = W.light('FaceL', (O.x + .02, O.y - 1.55, FL + 2.35), 0, '#ff9a4a', .35)
def pulse(l, seq):
    for f, e in seq: l.data.energy = e; l.data.keyframe_insert('energy', frame=f)
pulse(fl, [(1, 0), (8.5, 0), (10, 150), (13, 60), (37.5, 50), (39, 330), (42, 130), (55.5, 110)] + [(56 + j * .9, 430 if j % 2 else 250) for j in range(8)] + [(65, 360), (68, 380)])
pulse(wm, [(1, 0), (54, 0), (57, 14), (60, 34), (62, 42), (68, 40)])
# ================================================================ CAMERA: one slow push over the table to the window
cam = T.camera((0, 0, 4), (0, 10, 4), 27)
def path(f):
    t = max(0, min(1, (f - 1) / 65.0)); g = T.ease((f - 38) / 27.0); u = .25 * t + .75 * g
    return O + Vector((0, -6.55 + .95 * t + 2.72 * g, 2.12 + .06 * u)), O + Vector((0, 0, 1.62 + .92 * u)), 25.5 + 2.7 * u
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
if os.environ.get('CAMX'):
    v = eval(os.environ['CAMX']); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.location = v[0]; T.aim(cam, v[1]); cam.data.lens = v[2]
W.finish(); A.render_block(s, mode, KEYF, __file__)
