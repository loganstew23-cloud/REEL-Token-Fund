"""SHOT 14 (F51): When@4 I@6 looked@7 up@10 to@12 wave,@14 another@24 hook@30 was@33 hanging@35 behind@39 the@42 giant.@44
Over my shoulder, looking up along the line at sunset: the giant leans over the side of his boat on the edge of the cloud lake and waves back. A second, much bigger hook on a much thicker line comes down behind him; he does not notice.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, world as W, kit_q4 as Q
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=14, b=31, c=48); rad = math.radians
s = W.setup('lake', spp, pct); T.anim_setup(F); W.state(None, night=.86); W.sun(None, 20, -24)
# z = 0 is my float; the lake edge is far above and in front: the boat keel at BZ
BY, BZ = 185, 128
# ---- the lake edge seen from below: a ceiling of puffy cloud, the boat's side sticks out over it
r = random.Random(7); pf = []
for k in range(46): x = -230 + k * 10.2; pf.append(((x, BY + 22 + 10 * math.sin(k * 1.7), BZ - 12 + 6 * math.sin(k * 2.3)), r.uniform(17, 27)))
for k in range(60): pf.append(((r.uniform(-260, 260), BY + r.uniform(50, 190), BZ - 20 + r.uniform(-10, 8)), r.uniform(34, 58)))
W.puffs(pf)
for k, (x, y, z, q) in enumerate(((-150, 330, 150, 80), (190, 360, 150, 95), (-260, 420, 140, 110))): W.cloud((x, y, z), q, 50 + k, tall=1.2, n=11)
for k, (x, y, z, q) in enumerate(((-52, 120, 26, 17), (66, 150, 34, 24), (-120, 260, 30, 40), (120, 300, 20, 52), (0, 360, 10, 60), (-30, 220, 8, 26))): c = W.cloud((x, y, z), q, 60 + k); [W.fkey(c, f, location=(x + f * .07 * (1 + k % 2), y, z)) for f in (-2, F + 6)]; Q.fcurve_linear(c)
# ---- giant + boat, broadside, he leans over the side toward us
fi = W.fisher((6, BY, BZ), 0, rod_=False); fi.boat.rotation_euler = (rad(6), 0, rad(80)); g = fi.g; g.root.parent = None; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('OldBoatoar', 'OldBoatblade'))]
def gi(f, expr=None, **kw): d = dict(body=(34, 0, 0), head=(6, 0, 0), la=(40, 26), le=40, ra=(20, 30), re=40, ll=(70, 8), rl=(70, 8), lk=70, rk=70); d.update(kw); g.sit_at((6, BY - 11, BZ + 21), 0, 'sit', f, expr, **d)
gi(-2, 'smile', head=(2, -6, 0)); gi(8, None, head=(6, 2, 0)); gi(14, None, head=(6, 2, 0), ra=(60, 50), re=40)
for k, f in enumerate((18, 22, 26, 30, 34, 38, 42)): gi(f, None, head=(6, 3, (-1) ** k * 3), ra=(10, 150 if k % 2 else 126), re=20)
gi(46, None, head=(6, 2, 0), ra=(10, 138), re=22); gi(F + 4, None, head=(6, 2, 2), ra=(10, 136), re=24); W.hand(g, None, 'R', .05); W.hand(g, None, 'L', .5)
# ---- his rod and my line
rt = Vector((-66, BY - 58, BZ + 72)); W.sweep('RodQ', [Vector((-42, BY - 14, BZ + 12)).lerp(rt, t) + Vector((0, 0, 14 * math.sin(t * math.pi))) for t in [k / 14 for k in range(15)]], [W.lerp(1.5, .4, k / 14) for k in range(15)], W.two('RodW', '#b5442e', '#8f3324', .4, .4), 12)
MX = Vector((-.42, 1.05, 0)); W.line(MX - Vector((0, 0, 9)), MX + Vector((0, 0, 1.62)), .022); W.sweep('LineUp', [MX + Vector((0, 0, 1.62)), rt], [.022, .5], B.mat('FishLine', '#ffffff', .35, emit=.35, haze=False), 8)
# ---- me, on my float, back to the camera
m = W.me(); Q.step(MX, 1, '#ff3f4a')
def me(f, expr=None, left=None, **kw):
    d = dict(head=(-20, 0, 0), body=(-4, 0, 0), ra=(20, 6), re=20); d.update(kw); m.root.location = (MX.x + .42, MX.y - .04, 0); m.root.rotation_euler = (0, 0, rad(168)); m.pose(**d)
    Q.arm(m, 'L', MX + Vector((0, 0, 1.62)), (-.4, 0, -1)); m.key(f)
    if expr: m.face(f, expr)
me(-2, 'smile', head=(-4, 24, 0)); me(4, None, head=(-4, 24, 0)); me(9, None, head=(-26, 14, 0)); me(11.5, None, head=(-26, 12, 0), ra=(30, 60), re=60)
for k, f in enumerate((14, 17.5, 21, 24.5)): me(f, None, head=(-27, 12, 0), ra=(20, 128 if k % 2 else 156), re=24)
me(29, None, head=(-27, 12, 0), ra=(20, 120), re=40); me(36, None, head=(-30, 10, 0), ra=(16, 40), re=30); me(F + 4, 'open', head=(-31, 9, 0), ra=(10, 14), re=16)
# ---- the other hook: comes down far behind him
h = W.hook(205, 1800, False, lr=4.6); HY = BY + 95; hz = lambda f: 1120 - 530 * W.sm(20, 38, f)
for f in range(-2, F + 6, 2): w = .035 * math.sin((f - 24) * math.tau / 30) * W.sm(26, 36, f); W.fkey(h.root, f, location=(14, HY, hz(f)), rotation_euler=(0, w, 0))
c = W.cloud((0, 0, 0), 46, 21, n=9); c.parent = h.root; c.location = h.tip + Vector((8, -12, -12))
for k, (x, y, z, r_, sp) in enumerate(((-20, 90, 74, 26, 8), (30, 110, 66, 22, 10))): Q.gull(f'Gu{k}', F, lambda f, x=x, y=y, z=z, r_=r_, sp=sp, k=k: (x + r_ * math.cos(f / sp / 2 + k * 2), y + r_ * .8 * math.sin(f / sp / 2 + k * 2), z + 3 * math.sin(f / 9 + k)), 3.4, 7 + k, k * .3)
W.face_light((0, BY - 62, BZ + 6), 260000, r=10).visible_glossy = False; W.face_light((1.6, -1.0, 2.6), 60)
# ---- camera: behind my shoulder, slow push up and in
def path(f): t = W.sm(-6, F + 6, f); return Vector((.42, -3.3, .85)).lerp(Vector((.40, -2.75, .95)), t), Vector((-2, 60, 45)).lerp(Vector((-1, 60, 50)), t), 24 + 3 * t
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 4, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
