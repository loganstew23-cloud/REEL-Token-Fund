"""SHOT 02 (F45): It@4 happened@5 at lunch.@11 By dinner,@23 the ocean@31 was@35 frozen.@38
The city harbour from an old stone mole: a half-eaten lunch on a checked cloth, a real curling wave rises with the red and white ferry on its back; at @27 it freezes from the foot to the tip, icicles snap out of the lip, spray hangs as ice beads, the horn smoke turns to ice, a gull sits stuck in a bead and blinks.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 45; KEYF = dict(a=8, b=22, c=44); rad = math.radians; QY = -166.0; rr = random.Random(7)
s = W.setup('city', spp, pct); T.anim_setup(F); W.city(F, i=(-3, 2), j=(-1, 5), eye=(0, -174, 2), room=30, seed=5, water=False); W.aurora(F)
for f, n in ((1, .72), (24, 1), (47, 1)): W.state(f, night=n)
W.state(None, lit=1)
for f, l in ((1, 0), (24, 0), (38, 1), (47, 1)): W.state(f, frost=l)
# ---- the wave: rises, curls, travels to the right; stops dead when the frost has climbed it
m = Q.sea_wave_mat(); Q.sea_plane(m); wv = Q.Wave(); LIN = []
WK = [(f, h * .86, c, d) for f, h, c, d in ((-1, 4.5, 0, -15), (4, 7.0, .05, -12), (8, 9.8, .18, -9), (12, 12.6, .38, -6.4), (16, 14.8, .60, -4.0), (20, 16.4, .80, -2.1), (24, 17.4, .93, -.9), (28, 17.8, 1.0, -.2), (33, 17.9, 1.05, 0))]
wv.build(m, WK)
def wat(f):
    for p, q in zip(WK[:-1], WK[1:]):
        if f <= q[0]: t = max(0, (f - p[0]) / (q[0] - p[0])); return p[1:], q[1:], t
    return WK[-1][1:], WK[-1][1:], 1.0
def wp(f, S, k): p, q, t = wat(f); return wv.point(S, k, *p).lerp(wv.point(S, k, *q), t)
Q.keyval(m, 'SeaT', ((-1, 0), (24, 4), (30, 4.4), (47, 4.4))); Q.keyval(m, 'FlowT', ((-1, 0), (26, 9), (33, 10), (47, 10))); Q.keyval(m, 'FreezeZ', ((-1, -9), (22, -8), (27, -4), (38, 14.5), (41, 20), (47, 20))); Q.keyval(m, 'IceGlow', ((-1, 1), (38, 1.7), (42, 1), (47, 1)))
# ---- ferry on the back of the wave, bow to the right, people holding on
fe, crew, horn = Q.ferry(); fe.rotation_mode = 'XYZ'; FS = 1.2
for f, pit, rol, hd in ((-1, 3, -2, 84), (4, 10, -8, 86), (8, -4, 5, 88), (12, -13, -3, 90), (16, -13, 8, 92), (20, -23, 3, 94), (24, -18, 9, 96), (28, -21, 7, 98), (33, -21, 7, 98), (47, -21, 7, 98)):
    q = wp(f, FS, 5.5); fe.location = q + Vector((0, 0, -1.3 - .9 * W.sm(8, 24, f))); fe.rotation_euler = (rad(pit), rad(rol), rad(hd)); fe.keyframe_insert('location', frame=f); fe.keyframe_insert('rotation_euler', frame=f)
for k, c in enumerate(crew):
    x, y, z, rz = c.home; L = lambda f, ex=None, dz=0, **kw: c.at(f, (x, y, z + dz), rz, 'hold', ex, **kw); d = k % 3
    L(1, 'open', la=(70, 10), ra=(70, 10), le=20, re=20, head=(-6, 10, 0)); L(8 + d, 'scream', .10, la=(80, 16), ra=(160, 20), le=20, re=20, body=(10, 0, 6), head=(-10, 0, 0)); L(14 + d, None, la=(70, 10), ra=(70, 10), le=40, re=40, body=(24, 0, -6), lk=25, rk=25, ll=(20, 0), rl=(20, 0))
    L(20 + d, None, .06, la=(165, 20), ra=(75, 10), le=20, re=30, body=(4, 0, 6), head=(-12, 0, 0)); L(28 + d, 'shock', la=(80, 10), ra=(80, 10), le=30, re=30, body=(12, 0, 0)); L(35 + d, None, la=(48, -14), ra=(48, -14), le=95, re=95, body=(8, 0, 0), head=(4, 0, 0))
    for f in range(38 + d, 48, 2): L(f, None, la=(48, -14), ra=(48, -14), le=95, re=95, body=(8, 0, 3 if (f - d) % 4 else -3), head=(4, 0, 0))
# horn smoke: warm puffs that stop in the air and turn to lumps of ice
hm = W.mk('HornCloud_'); fz = hm.val('Frz', 0.0); up = hm.xyz(hm.g.outputs['Normal'])['Z']; hm.L.new(hm.mix(fz, hm.mix(hm.rng(up, -.6, .7), '#b88ad0', '#ffe9d8'), hm.mix(hm.rng(up, -.6, .7), '#9ccffc', '#ffffff')), hm.p.inputs['Base Color']); hm.L.new(hm.rng(fz, 0, 1, .95, .15), hm.p.inputs['Roughness']); hm.p.inputs['Emission Color'].default_value = Q.lin('#a8c8ff'); hm.p.inputs['Emission Strength'].default_value = .16 * T.gain(); T.add_haze(hm.N, hm.L, hm.p); Q.keyval(hm.m, 'Frz', ((-1, 0), (31, 0), (37, 1), (47, 1)))
FZ = 32
def fworld(f, v): s.frame_set(int(f)); bpy.context.view_layer.update(); return fe.matrix_world @ v
for k, f0 in enumerate((-2, 1, 4, 7, 10, 13, 16, 19, 22, 25, 28)):
    o = W.put(W.puff(k, hm.m), (0, 0, 0), (rr.uniform(0, 6),) * 3); p0 = fworld(max(1, f0), horn); g = lambda t: p0 + Vector((-.12 * t - .003 * t * t, .05 * t, .34 * t - .0016 * t * t)); sc = lambda t: .50 + .115 * t ** .85
    if f0 > 1: o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=f0 - 1)
    for f in [q for q in range(max(-1, f0), FZ + 1, 3)] + [FZ]: t = f - f0; o.location = g(t); o.scale = (sc(t),) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
# ---- spray off the lip: flies, then hangs in the air as ice beads
sp = W.join([T.sphere('d', 1.0, (0, 0, 0), Q.spray_mat(), seg=12, ring=8)], 'P_drop'); sp.shade_smooth(); FL = wv.P; UP = Vector((0, 0, 1))
for k in range(120):
    f0 = rr.uniform(9, 27); S = rr.gauss(1.5, 7.5); c = wp(f0, S, 9.4 if k % 3 else 7.0); r = rr.choice((.10, .14, .18, .24, .34)); v = FL * rr.uniform(.15, .75) + UP * rr.uniform(.05, .62) + wv.C * rr.uniform(-.18, .18); f1 = min(33.0, f0 + rr.uniform(5, 13)); o = W.put(sp, c); zf = -3.2
    pos = lambda t: c + v * t + UP * (-.020 * t * t)
    o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=f0 - .5); o.scale = (r, r, r * 1.5); o.keyframe_insert('scale', frame=f0 + 1); o.scale = (r, r, r * 1.5); o.keyframe_insert('scale', frame=f1 - 1); o.scale = (r * 1.25,) * 3; o.keyframe_insert('scale', frame=f1 + 1)
    n = 4
    for i in range(n + 1): t = (f1 - f0) * i / n; o.location = pos(t); o.keyframe_insert('location', frame=f0 + t)
# ---- icicles snap out of the lip, left to right
im = [W.join([T.cyl('i', .5, .01, 1.0, (0, 0, -.5), W.ice_mat('IceClear', '#c4ecff', '#f2fcff'), seg=10, rot=(math.pi, 0, 0)), T.sphere('i2', .5, (0, 0, 0), W.ice_mat(), (1, 1, .35), 10, 6)], 'P_icic')]
for k in range(42):
    S = -14 + 31 * k / 41 + rr.uniform(-.25, .25); q = wp(40, S, 10.0); ln = rr.uniform(1.0, 4.0) * math.exp(-((S - 1.5) / 13) ** 2); wd = .22 + ln * .13; o = W.put(im[0], q + Vector((0, 0, .15))); f0 = 32.5 + 4.5 * k / 41 + rr.uniform(-.5, .5)
    for f, z in ((1, 0), (f0, 0), (f0 + 1.6, 1.18), (f0 + 3, 1)): o.scale = (max(.001, wd * min(1, z)), max(.001, wd * min(1, z)), max(.001, ln * z)); o.keyframe_insert('scale', frame=f)
# ---- ice grows round the hull and holds the ferry
fe_z = fe.location.copy(); s.frame_set(40); bpy.context.view_layer.update(); mw = fe.matrix_world.copy()
for k in range(30):
    y = -6.5 + 15.0 * (k % 15) / 14; sd = -1 if k < 15 else 1; wd = 2.7 * (1 - max(0, -(y + 3) / 6) ** 2); q = mw @ Vector((sd * wd, y, .2 + rr.uniform(-.3, .35))); S = (q - wv.O).dot(wv.C); base = max((wp(40, S, kk) for kk in (3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7)), key=lambda v: -((v - q).to_2d().length)); r = rr.uniform(.8, 1.35)
    o = W.put(W.puff(k, Q.lump_mat()), Vector((q.x, q.y, min(q.z, base.z + .5))), (rr.uniform(0, 6),) * 3); f0 = 31.5 + rr.uniform(0, 3.5)
    for f, v in ((1, 0), (f0, 0), (f0 + 2, 1.12), (f0 + 3.5, 1)): o.scale = Vector((r, r, r * .8)) * max(.001, v); o.keyframe_insert('scale', frame=f)
# ---- old harbour mole, lunch table near the lens
Q.quay(QY, bollards=(-.25, 3.4)); tb = Q.cafe_table((1.06, -169.95, 0), -25); Q.steam(tb, (.20, .06, .895), 27, F); Q.bistro_chair((.30, -169.2, 0), 150); Q.coil((-1.15, -172.0, 0)); Q.lantern((-2.55, QY - .36, .27), 1.5)
# ---- me: bite, step back, freeze, look at the lens
me = W.me(scarf_=False, lamp=False); U = me.U; sw = B.empty('sandw'); Q.own([B.rbox('sb1', (.24, .16, .04), (0, 0, .04), B.mat('CafeBread', '#ffdf9e', .9), None, .018), B.rbox('sb2', (.24, .16, .04), (0, 0, -.04), B.mat('CafeBread', '#ffdf9e', .9), None, .018), B.rbox('sl', (.27, .19, .02), (0, 0, .008), B.mat('CafeSalad', '#5fd04a', .7), None, .008)], sw); BT.hold(me, sw, 'R', (0, -.10, -1.04 * U), (rad(-90), 0, 0))
P0, P1 = (-1.28, QY - 1.5, 0), (-1.02, QY - 3.0, 0); at = lambda t: tuple(Q.lerp(p, q, t) for p, q in zip(P0, P1)); G = lambda f, t, rz, ex=None, **k: A.plant(me, f, at(t), rz, 'stand', ex, **k)
G(1, 0, 150, 'smile', ra=(62, -16), re=104, head=(2, 14, 0)); G(5, 0, 152, None, ra=(56, -14), re=92, head=(4, 20, 3)); G(8, 0, 160, 'open', ra=(48, 0), re=70, head=(-8, 0, 0)); G(11, 0, 176, 'shock', ra=(40, 10), re=60, la=(20, 20), le=40, head=(-20, 0, 0), body=(-6, 0, 0))
G(14, .22, 178, None, ra=(50, 14), re=60, la=(60, 24), le=50, head=(-24, 0, 0), body=(-10, 0, 0), ll=(-22, 0), lk=10, rl=(16, 0), rk=14); G(17, .5, 180, 'scream', ra=(62, 18), re=60, la=(110, 26), le=50, head=(-26, 0, 0), body=(-12, 0, 0), rl=(-22, 0), rk=10, ll=(16, 0), lk=14); G(20, .78, 182, None, ra=(66, 18), re=60, la=(140, 26), le=60, head=(-28, 0, 0), body=(-12, 0, 0), ll=(-22, 0), lk=10, rl=(16, 0), rk=14)
G(23, 1, 184, None, ra=(66, 18), re=60, la=(150, 22), le=70, head=(-28, 0, 0), body=(-8, 0, 0)); G(28, 1, 186, None, ra=(66, 18), re=64, la=(150, 22), le=70, head=(-28, 0, 0), body=(-9, 0, 0)); G(32, 1, 216, 'worried', ra=(50, 0), re=80, la=(60, 0), le=80, head=(-10, 10, 0)); G(35, 1, 306, 'worried', ra=(24, 4, -44), re=88, la=(30, 4, -44), le=94, head=(0, 22, 0), body=(5, 0, 0)); G(37, 1, 366, None, ra=(20, 4, -58), re=88, la=(26, 4, -58), le=96, head=(3, 12, 0), body=(6, 0, 0))
for f in range(38, 49): G(f, 1, 372, 'flat' if f == 40 else None, ra=(20, 4, -58), re=88, la=(26, 4, -58), le=96, head=(3, 12, 2 if f % 2 else -2), body=(6, 0, 1.8 if f % 2 else -1.8))
# the sandwich flies out of my hand and lands on the stones
s2 = sw.copy(); T.link(s2); s2.parent = None; s2.rotation_mode = 'XYZ'; ch = []
for o in list(sw.children): q = o.copy(); T.link(q); q.parent = s2; ch.append(q)
s.frame_set(15); bpy.context.view_layer.update(); mw = sw.matrix_world.copy(); p0 = mw.translation; e0 = mw.to_euler()
for f, d, r in ((1, (0, 0, 0), 0), (15, (0, 0, 0), 0), (17, (.10, -.25, .32), 2.2), (19, (.20, -.50, .28), 4.6), (21, (.28, -.75, -.10), 6.8), (22.5, (.34, -.95, None), 8.6), (24, (.37, -1.05, .10), 9.0), (25, (.38, -1.1, None), 9.42), (47, (.38, -1.1, None), 9.42)):
    s2.location = p0 + Vector((d[0], d[1], 0)); s2.location.z = .062 if d[2] is None else (.16 if f == 24 else p0.z + d[2]); s2.rotation_euler = (e0.x + (r / 9.42) * (math.pi * 3 - e0.x), 0, e0.z + .1 * r) if f > 15 else e0; s2.keyframe_insert('location', frame=f); s2.keyframe_insert('rotation_euler', frame=f)
for o in list(sw.children):
    for f, h in ((1, False), (15, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
for o in ch:
    for f, h in ((1, True), (15, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
# ---- gull: flaps in, a splash of spray catches it, it hangs in a bead and blinks
gu, wings, lids = Q.gull('Gull', .66); GP = Vector((2.0, -167.2, 5.75))
for f, x, y, z, rz in ((-1, 3.6, 3.5, 1.4, 60), (6, 2.3, 2.2, .7, 50), (12, 1.0, 1.0, .1, 35), (18, .4, .4, .25, 20), (24, .1, .1, -.05, 12), (29, 0, 0, 0, 8), (47, 0, 0, 0, 8)): gu.location = GP + Vector((x, y, z)); gu.rotation_euler = (rad(4 + 24 * W.sm(12, 29, f)), 0, rad(rz - 30)); gu.keyframe_insert('location', frame=f); gu.keyframe_insert('rotation_euler', frame=f)
for w, w2, sd in wings:
    for i, f in enumerate(list(range(-1, 29, 2)) + [30, 47]): u = (1 if i % 2 else -1) if f < 29 else 1.25; w.rotation_euler = (0, rad(-sd * (10 + 34 * u)), 0); w2.rotation_euler = (0, rad(-sd * ((-8 + 22 * u) if f < 29 else 46)), 0); w.keyframe_insert('rotation_euler', frame=f); w2.keyframe_insert('rotation_euler', frame=f)
for l in lids:
    b = l.scale.copy()
    for f, v in ((1, 0), (34.5, 0), (35, 1), (36, 1), (36.5, 0), (39.5, 0), (40, 1), (40.8, 1), (41.3, 0)): l.scale = b * max(.001, v); l.keyframe_insert('scale', frame=f)
bd = T.sphere('GullBead', .78, (0, 0, 0), Q.bead_mat(), (1, 1.05, 1), 40, 26); bd.location = GP; bd.visible_shadow = False
for f, v in ((1, 0), (28.5, 0), (30, 1.14), (31.5, .97), (33, 1), (47, 1)): bd.scale = Vector((1.12, 1.18, 1.0)) * max(.001, v); bd.keyframe_insert('scale', frame=f)
ic = [W.put(im[0], GP + Vector((dx, dy, -.80 + abs(dx) * .3))) for dx, dy in ((-.28, -.1), (0, -.12), (.26, -.05), (.12, .2))]
for k, o in enumerate(ic):
    for f, v in ((1, 0), (31 + k, 0), (33 + k, 1.15), (34 + k, 1)): o.scale = (max(.001, .10 * v), max(.001, .10 * v), max(.001, (.45, .7, .38, .5)[k] * v)); o.keyframe_insert('scale', frame=f)
# ---- light: warm lamp on the quay, warm ferry, cyan glow inside the hollow when it freezes
W.light('QuayWarm', (-1.4, -170.6, 3.6), 95, '#ffc07a', .5); W.light('TableWarm', (2.5, -171.4, 2.3), 34, '#ffb45a', .3); fl = W.light('FerryWarm', (-4.6, -1.0, 5.6), 900, '#ffb45a', 1.0, fe); hl = W.light('Hollow', wp(40, 3, 14) + wv.P * 7 + UP * 1.0, 1, '#59e6ff', 2.0)
for f, v in ((1, 0), (26, 0), (36, 11000), (40, 8000), (47, 8000)): hl.data.energy = v; hl.data.keyframe_insert('energy', frame=f)
def path(f): t = T.ease((f - 1) / (F - 1)) * .5 + (f - 1) / (F - 1) * .5; return Vector((-.45, -176.6, 1.75)).lerp(Vector((.12, -174.6, 2.35)), t), Vector((0, -131, 9.0 + 2.6 * t)), 25
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.threads(s); W.finish(); A.render_block(s, mode, KEYF, __file__)
