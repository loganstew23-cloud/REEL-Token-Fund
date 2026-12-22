"""SHOT 15 (53.17-56.98 s, F46): So where would we live? Anywhere it can't find us.
The flying city puts its lights out, far to near. The lens glides in to the porch steps: me and the kid around the last lantern. Shh @23, lean in @33, blow @36: dark. A smoke wisp, two pairs of eyes.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame>[,<frame>...] [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, space as S, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 46; KEYF = dict(a=6, b=28, c=41); rad = math.radians; OUT = 36.5
s = W.setup('above', spp, pct); T.anim_setup(F)
Q.sky_extra((0, 1, .55), [(1, 24), (F, 30)], .55, '#090a26', (-12, 14)); Q.star_field(46, 9000, (7, 13), 6, (0, 1, .4), lambda t, r: None if r.random() < .22 else r.uniform(4, 34), 0, 5, ((0, 1, .5), 42))
W.ash_deck(-58, F, 210, (-420, 420), (-60, 900), (28, 70), drift=(-10, 0))
h = W.my_house(fly=True); P = W.porch_set(h); P['chair1.0'].location = (3.75, -1.2, .5); P['chair1.0'].rotation_euler = (0, 0, rad(-60)); W.city(F, 46, wheel=True, sch=True)
# ---- two neighbours close to the glide path, and lights in groups: far ones first
near = [W.float_house(5, (-9.8, -17.5, -2.2), 1, 30, name='nbL'), W.float_house(3, (15.0, -9.0, -2.5), 1, -26, name='nbR')]
OFFN = {'nbL': 11, 'nbR': 16}
homes = [o for o in bpy.data.objects if o.type == 'MESH' and any(q.material and q.material.name.startswith('WinWarm') for q in o.material_slots)]
def rank(o): bpy.context.view_layer.update(); return o.matrix_world.translation.y
bpy.context.view_layer.update(); far = sorted([o for o in homes if o.name not in OFFN and o.matrix_world.translation.y > 12], key=lambda o: -o.matrix_world.translation.y); rj = random.Random(4)
for i, o in enumerate(far): f = 3 + 17.5 * (i / len(far)) ** 1.15 + rj.uniform(-1, 1); f = max(2.5, round(f * 1.5) / 1.5); Q.own_windows(o, f'{f:.2f}', f, F=F)
for o in homes:
    if o in far: continue
    f = OFFN.get(o.name, 24); Q.own_windows(o, f'h{f}', f, F=F)
# ---- lantern strings over the city and on our porch, one lantern after another
def string(p, q, n, sag, f0, f1, sc, nm, par=None):
    for j, g in enumerate(W.garland(p, q, n, sag, par, nm, sc)): f = round((f0 + (f1 - f0) * j / max(1, n - 1)) * 2) / 2; Q.skin(g, Q.paper_mat(f'Pp{f}', f_off=f, F=F)); [A.key_obj(g, t, rot=(5 * math.sin(t * .2 + j), 6 * math.sin(t * .25 + j * .8), 0)) for t in (1, 12, 24, 36, 48)]
string((-26, 21, 0), (-6, 8, 9), 8, 3, 9, 15, 2.2, 'c1'); string((27, 25, 2), (6, 8, 9), 8, 3, 10, 17, 2.2, 'c2'); string((-46, 48, -4), (8, 57, 14), 10, 5, 4, 9, 3.0, 'c3'); string((8, 57, 14), (52, 59, 11), 9, 5, 5, 10, 3.0, 'c4')
string((-4.7, -3.2, 3.12), (4.7, -3.2, 3.12), 9, .42, 19, 26, 1.0, 'pg', h)
Q.key_light(W.H['porch_fill'], [(1, 210), (18, 200), (25, 34), (35, 22), (OUT + .5, 0), (F + 2, 0)])
# neighbours blow their garden lamps out
FK = []
for (o, i, x, y, rz, f) in ((near[0], 1, 2.0, -1.6, 20, 11), (near[1], 5, -2.0, -1.6, -10, 16)):
    c = W.folk(i, f'nf{i}'); q = o.matrix_world @ Vector((x, y, 0)); w = o.matrix_world @ Vector((x + (.75 if x < 0 else .75), y - .55, 0)); T.cyl(f'np{i}', .05, .05, 1.15, (w.x, w.y, w.z + .55), W.M('Bark2x', '#7a5236', .9), seg=8); l = W.lantern(f'nl{i}', (w.x, w.y, w.z + 1.36), None, '#ffc45a', 1.1, 60, 0); Q.skin(l, Q.paper_mat(f'Pn{f}', f_off=f, F=F)); Q.key_light(bpy.data.objects[f'nl{i}_l'], [(1, 60), (f - 1, 60), (f + .5, 0), (F + 2, 0)])
    rz = A.face_to((q.x, q.y), (w.x, w.y))
    for t, p, ov in ((1, 'idle', {}), (f - 5, 'idle', dict(head=(-6, 0, 0))), (f - 2, 'ah', {}), (f, 'bow', dict(la=(10, 8), ra=(10, 8), re=10, body=(26, 0, 0), head=(4, 0, 0))), (f + 4, 'idle', dict(head=(8, 0, 0))), (F, 'idle', dict(head=(-8, 0, 0)))): A.plant(c, t, (q.x, q.y, q.z), rz, p, None, q.z, **ov)
    c.face(1, 'worried'); c.face(f, 'open'); c.face(f + 3, 'flat'); FK.append(c)
# ---- the last lantern, on our steps
LP = Vector((.10, -3.93, .295 + .29)); LN = W.lantern('last', LP, h, '#ffc45a', 1.2, 30, 0); Q.skin(LN, Q.paper_mat('PLast', '#fff0b0', '#ff9a34', 1.25, OUT, F, 1.35)); LL = bpy.data.objects['last_l']
T.tube('hdl', [(.13 * math.cos(x), 0, .24 + .15 * math.sin(x)) for x in [math.pi * j / 10 for j in range(11)]], .012, W.M('LanC', '#8a2f3f', .6), LN)
LL.data.shadow_soft_size = .16; Q.key_light(LL, [(1, 26), (16, 28)] + [(t, 30 * (1 + .09 * math.sin(t * 2.2) + .05 * math.sin(t * 3.7))) for t in range(18, 35, 2)] + [(35.5, 34), (36, 24), (36.6, 0), (F + 2, 0)]); LL.visible_shadow = True; bpy.data.objects['last_g'].visible_shadow = False
front = W.light('FrontWarm', (.1, -5.6, 1.5), 0, '#ffb060', .5); Q.key_light(front, [(1, 0), (14, 0), (24, 15), (35.5, 15), (36.6, 0), (F + 2, 0)])
rim = W.light('BlueRim', (-1.6, -6.6, 3.0), 0, '#6f8cff', .8); Q.key_light(rim, [(1, 0), (OUT - .5, 5), (OUT + 1, 34), (F + 2, 28)]); rim2 = W.light('BlueRim2', (2.6, -4.6, 2.2), 0, '#7a7cff', .5); Q.key_light(rim2, [(1, 0), (OUT - .5, 0), (OUT + 1, 18), (F + 2, 16)])
su = W.H['sun'].data
for f, e in ((1, 2.4), (20, 1.7), (OUT - 1, 1.25), (OUT + .6, .8), (F + 2, .7)): su.energy = e; su.keyframe_insert('energy', frame=f)
# ---- me + kid on the steps
m = W.me(); Q.fix_looks(m); Q.flutter(m, F, 4, 10); FG = Q.finger(m, 'L'); [A.key_obj(FG, f, scale=q) for f, q in ((1, .001), (20.5, .001), (22, 1), (30, 1), (31.5, .001))]; k = W.kid(); Q.fix_looks(k)
MS, KS = (-.60, -3.42, .455), (.74, -3.50, .435); KN = dict(la=(48, -14), ra=(48, -14), le=48, re=48)
SHD = (3, 30, 4); SH = Q.solve_shh(m, 'L', SHD)
ML = [(1, 24, dict(head=(-12, 26, 0), **KN)), (8, 24, dict(head=(-14, -18, 0), **KN)), (14, 18, dict(head=(-6, 10, 0), **KN)), (19, 14, dict(head=(2, 22, 0), **KN)), (22.5, 14, dict(head=SHD, body=(4, 0, 0), ra=(48, -14), re=48, **SH)), (24.5, 14, dict(head=(5, 32, 4), body=(5, 0, 0), ra=(48, -14), re=48, **SH)), (29, 14, dict(head=SHD, body=(4, 0, 0), ra=(48, -14), re=48, **SH)), (32, 20, dict(head=(2, 14, 0), body=(8, 6, 0), **KN)), (34.5, 26, dict(head=(-6, 14, 0), body=(14, 8, 0), **KN)), (36, 28, dict(head=(8, 14, 0), body=(27, 10, 0), **KN)), (37.5, 28, dict(head=(6, 12, 0), body=(24, 10, 0), **KN)), (40, 18, dict(head=(-2, 2, 0), body=(8, 2, 0), **KN)), (43, 14, dict(head=(-8, 0, 0), body=(4, 0, 0), **KN)), (47, 14, dict(head=(-10, 0, 0), body=(4, 0, 0), **KN))]
for f, rz, ov in ML: m.sit_at(MS, rz, 'sit', f, None, **ov)
for f, e in ((1, 'worried'), (19, 'flat'), (23, 'flat'), (33, 'flat'), (35.5, 'open'), (38, 'flat'), (43, 'worried')): m.face(f, e)
KH = dict(la=(62, -18), ra=(62, -18), le=62, re=62)
for f, rz, ov in [(1, -20, dict(head=(-14, -20, 0), **KH)), (9, -20, dict(head=(-14, 16, 0), **KH)), (16, -24, dict(head=(-8, -20, 0), **KH)), (22, -24, dict(head=(-10, -30, 0), **KH)), (25, -24, dict(head=(-8, -34, 0), **KH)), (27, -22, dict(head=(12, -28, 0), **KH)), (29, -22, dict(head=(-8, -28, 0), **KH)), (32, -26, dict(head=(2, -14, 0), body=(8, 0, 0), **KH)), (34.5, -30, dict(head=(-6, -10, 0), body=(12, 0, 0), **KH)), (36, -32, dict(head=(6, -10, 0), body=(26, 0, 0), **KH)), (37.5, -32, dict(head=(4, -10, 0), body=(23, 0, 0), **KH)), (40, -24, dict(head=(-2, -4, 0), body=(8, 0, 0), **KH)), (44, -20, dict(head=(-8, 0, 0), body=(6, 0, 0), **KH)), (47, -20, dict(head=(-8, 0, 0), body=(6, 0, 0), **KH))]: k.sit_at(KS, rz, 'sit', f, None, **ov)
for f, e in ((1, 'worried'), (23, 'open'), (26, 'flat'), (35.5, 'open'), (38, 'flat'), (43, 'worried')): k.face(f, e)
for c, bl in ((m, 42), (k, 43.5)): Q.night_eyes(c, OUT + .4, bl, F); q = B.mouth_world(c, 36); Q.breath(q, (LP - q) * .8, 35.6)
Q.wisp(LP + Vector((0, 0, .24)), OUT + .3, F, .95)
W.flowers([(sx * x, y) for sx in (-1, 1) for x, y in ((.98, -5.0), (1.25, -4.6), (1.5, -5.3), (.85, -5.75), (1.12, -5.55), (1.75, -4.8), (.70, -6.15), (2.0, -5.2))], 0, h); W.tufts(150, (-2.3, 2.3), (-6.3, -4.35), 9, 0, h, .52, (.8, 1.5))
Wk = B.mat('StepSt', '#d9b9c9', .8); [T.cyl(f'ss{j}', .30, .33, .07, (.05 * (-1) ** j, -4.78 - .62 * j, .02), Wk, seg=9, rot=(0, 0, j)).__setattr__('parent', h) for j in range(3)]
cam = T.camera((3, -30, 6), (0, 0, 6), 27)
def path(f):
    v = Q.track([(1, 0), (8, .15), (16, .45), (24, .77), (32, .93), (40, .98), (48, 1.0)], f); d = 43.0 * (3.6 / 43.0) ** v; w = (43.0 - d) / (43.0 - 3.6); dr = Vector((.27, -.92, .27)).lerp(Vector((.03, -.99, .115)), T.ease(w)).normalized(); tg = Vector((1.5, 3, 8.6)).lerp(Vector((.05, -3.55, 1.36)), T.ease(w) ** .8); return Vector((.05, -3.5, 1.0)) + dr * d, tg, Q.lerp(26, 28, w)
for f in range(1, F + 3, 2): loc, tg, le = path(f); T.cam_key(cam, f, loc, tg, lens=le)
W.finish()
for q in mode.split(','): A.render_block(s, q, KEYF, __file__)
