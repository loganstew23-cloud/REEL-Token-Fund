"""SHOT 04 (10.97-15.32 s, F52): miss@10 shadow@15 kid@28 points@31 feet@38 screams@43
Sunny crossing: everybody throws a crisp shadow on the white stripes, I throw none. A kid stops, points at my slippers; I look down and lift a foot; the kid screams, the ice cream drops, heads turn one by one, I give a tiny wave.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 52; KEYF = dict(a=14, b=33, c=50); rad = math.radians
s = W.setup('day', spp, pct); T.anim_setup(F); W.street(F, -7, 91, 2, 0, cross=16, strings=False, lights=False); Q.big_zebra(w=.72)
W.H['sun'].rotation_euler = (rad(90 - 33), 0, rad(-171)); W.H['sun'].data.angle = rad(.7)        # sun behind us: long crisp shadows toward the lens, a bit to the right
for o in bpy.data.objects: o.visible_shadow = o.type != 'MESH' or max(o.dimensions) < 2.6          # the house rows do not shade the crossing
fl_ = T.sun(38, 24, 1.15, (1.0, .92, .84), 5); fl_.data.use_shadow = False                      # soft fill on faces and house fronts
for k in range(3): W.lanterns((-6.4, 27 + k * 12, 8.8), (6.4, 28 + k * 12, 8.4), 8, .9)
def path(f): t = .35 * (f - 1) / (F - 1) + .65 * W.sm(1, F - 2, f); return Vector((.30, 5.7, 2.75)).lerp(Vector((.36, 7.45, 1.95)), t), Vector((.05, 12.0, .75)).lerp(Vector((.33, 11.0, .80)), t), 26
# ---- me: no shadow at all
MX, MY = -.22, 10.75; m = W.me(); W.no_shadow(m); B.walk(m, -2, 21, (MX, 14.0, 0), (MX, MY, 0), rot_z=0, period=10, expr='smile')
A.plant(m, 23, (MX, MY, 0), 0, 'stand', None, head=(0, 6, 0)); m.gaze(21, 0, 0); m.gaze(25, .9, -.2); A.plant(m, 28, (MX, MY, 0), 6, 'stand', None, head=(8, 24, 3)); A.plant(m, 32, (MX, MY, 0), 6, 'stand', 'flat', head=(10, 26, 6)); m.gaze(33, .8, -.4)
A.plant(m, 35, (MX, MY, 0), 4, 'stand', None, head=(14, 14, 0)); m.gaze(36, 0, -1)
def lift(f, k, hd, **kw): m.root.location = (MX, MY, 0); m.root.rotation_euler = (0, 0, rad(4)); m.P('stand', ll=(34 * k, 2), lk=52 * k, rl=(0, 0), head=hd, la=(8, 14 + 10 * k), ra=(8, 14 + 10 * k), le=24, re=24, body=(0, 0, -2.5 * k), **kw); m.key(f)
lift(38, .2, (27, 6, 0)); m.face(37.5, 'shock'); lift(40, 1, (26, 8, 0)); lift(42.5, 1.05, (24, 10, 0)); A.plant(m, 44.5, (MX, MY, 0), 4, 'stand', 'worried', head=(-4, 16, 0), la=(16, 34), ra=(16, 34), le=50, re=50); m.gaze(44, .9, 0); m.gaze(47, 0, .1); m.set_face('smile', 'eyes', 'brow_worried', f=47)
for k, f in enumerate((47, 48.5, 50, 51.5, 53, 55)): A.plant(m, f, (MX, MY, 0), 4, 'stand', None, head=(6, 2, -7), la=(4, 4), le=10, ra=(38, 10 + (8 if k % 2 else -8), 0), re=112, body=(2, 0, 0))
# ---- the kid with the ice cream
KP = Vector((.98, 11.22, 0)); KR = A.face_to(KP, (MX, MY)); k_ = B.person(3, 'kid', 1.10, shirt='#ff4f5e', sleeves='#ffd23f', pants='#2f6fd8', shoes='#ffffff', skin='#c98d5e', hair='#2a1a14', hair_style='bun', outfit='stripe', accent='#ffffff')
A.walk(k_, -2, 24, (3.6, 12.2, 0), KP, period=8, expr='smile', over=dict(ra=(52, 34), re=78)); L0 = dict(ra=(52, 34), re=78); U = k_.U
A.plant(k_, 26.5, KP, KR, 'stand', None, head=(6, 0, 0), **L0); A.plant(k_, 28.5, KP, KR, 'stand', 'flat', head=(22, 0, 0), **L0); k_.gaze(26, 0, 0); k_.gaze(28, 0, -.9)
def kpoint(f, z, head, expr=None, **kw):
    k_.root.location = KP; k_.root.rotation_euler = (0, 0, rad(KR)); k_.P('stand', head=head, **{**L0, **kw}); k_.key(f); k_.root.location = KP; d = Vector((MX + .06, MY - .05, z)); Q.ik(k_, 'L', Q.pelvis_pt(k_, d), (1, .2, .2)); k_.key(f); expr and k_.face(f, expr)
A.plant(k_, 29.5, KP, KR, 'stand', None, head=(20, 0, 0), la=(-14, 12), le=50, **L0); kpoint(31, .10, (20, 0, 0), 'open', body=(6, 0, 0)); kpoint(32.5, .20, (18, 0, 0), body=(4, 0, 0)); kpoint(35, .14, (18, 0, 4), body=(5, 0, 0)); kpoint(37, .22, (16, 0, -3), body=(4, 0, 0)); kpoint(41, .16, (12, 0, 0), body=(2, 0, 0)); k_.face(38, 'shock')
for i, f in enumerate((43, 44.5, 46, 47.5, 49, 50.5, 52, 54)): q = 1 if i % 2 else -1; A.plant(k_, f, KP + Vector((.05, .02, 0)) * min(1, i / 2), KR + 8, 'scream', None, la=(30, 138 + 7 * q), ra=(30, 138 - 7 * q), le=28, re=28, head=(-20 + 2 * q, 3 * q, 0), body=(-8, 0, 0))
k_.face(42.6, 'scream'); k_.gaze(43, 0, 0)
ic = Q.icecream(); sc = next(o for o in ic.children if o.name.startswith('scoop'))
def hand(f): s.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return k_.el['R'].matrix_world @ Vector((0, 0, -.88 * U)) + Vector((-.03, -.05, .10))
f = -2
while f <= 42: h = hand(f); A.key_obj(ic, f, h, (0, 0, 0)); f += 1
h = hand(42); g_ = Vector((.58, 10.62, .075))
for f, u, r in ((43, .02, 15), (44, .16, 60), (45, .42, 105), (46, .72, 145), (47, 1.0, 172), (48, .94, 166), (49, 1, 168), (56, 1, 168)): p = h.lerp(g_, W.sm(0, 1, u) if u < 1 else 1); p.z = h.z + (g_.z - h.z) * u; A.key_obj(ic, f, p, (r, 12 * u, 0))
for f, v in ((46.8, (1, 1, 1)), (47.6, (1.5, 1.5, .45)), (56, (1.55, 1.55, .42))): A.key_obj(sc, f, scale=v)
pu = T.cyl('puddle', 1, 1, .012, (g_.x, g_.y, .020), B.mat('IcePink', '#ff7ab0', .4), seg=30)
for f, v in ((46.9, .001), (48, .13), (52, .165), (56, .17)): A.key_obj(pu, f, scale=(v, v * .8, 1 if v > .01 else .001))
# ---- the crowd: (x, y) at the stop, walking direction (deg, 0 = toward the lens), stop frame
ST = [(-1.55, 12.2, 0, 41), (1.95, 12.5, 0, 42), (.55, 14.0, 0, 40), (-2.9, 14.4, 180, 43), (2.9, 14.4, 0, 44), (-1.0, 14.6, 0, 43), (1.9, 15.6, 180, 44), (-1.75, 15.6, 0, 45), (.25, 16.2, 0, 45), (2.9, 16.4, 180, 46), (-3.0, 16.6, 90, 46), (1.9, 18.0, 0, 47), (-1.0, 18.4, 0, 47), (3.3, 10.9, -90, 43), (-3.1, 18.9, 180, 47)]
for i, (x, y, d, fs) in enumerate(ST):
    c = B.person(i + 2, f'p{i}'); v = .115 + .012 * (i % 4); D = Vector((math.sin(rad(d)), -math.cos(rad(d)), 0)); E_ = Vector((x, y, 0)); fs += 1 if i > 5 else 0; B.walk(c, -2, fs, E_ - D * v * (fs + 2), E_, rot_z=d, period=10 + i % 3, expr=('smile', 'flat', 'grin')[i % 3])
    r = A.unwrap(A.face_to(E_, (MX, MY)), d); dr = max(-150, min(150, r - d)); fl = 43.5 + .55 * i
    A.plant(c, max(fs + .5, fl), E_, d, 'stand'); A.plant(c, max(fs + .5, fl) + 2.5, E_, d + dr * .82, 'stand', ('shock', 'open', 'worried')[i % 3], head=(13, dr * .18, 0), body=(4, 0, 0), la=(10, 16), ra=(10, 16), le=30, re=30); A.plant(c, 60, E_, d + dr * .82, 'stand', None, head=(15, dr * .18, 0), body=(4, 0, 0), la=(12, 16), ra=(12, 16), le=34, re=34); c.gaze(1, 0, 0); c.gaze(fl, 0, 0); c.gaze(fl + 2, 0, -.8)
Q.cone(-1.0, 9.45, 12); W.face_light((-.2, 7.6, 2.3), 160, '#ffe6c4', .7)
cam = T.camera(*path(1)[:2], 26)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
