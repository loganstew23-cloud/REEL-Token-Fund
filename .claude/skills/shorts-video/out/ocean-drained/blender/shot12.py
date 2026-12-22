"""SHOT 12 (F39): Then it started to rain. And the rain was salty.
Ring street of the new town in the storm: a drop hits my face, rain pours, folk open umbrellas, I taste it and my face falls. One slow push in.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 39; KEYF = dict(a=1, b=20, c=39); rad = math.radians
s = D.setup('storm', spp, pct); K.prints(); D.ground(); D.walls(); K.town(); K.dress_ends((6, 7)); D.flora(160, y=(40, 300), seed=2)
at = lambda deg, r, z=.10: (math.cos(rad(deg)) * r, math.sin(rad(deg)) * r, z)
AX = 280.0; ME = at(AX, 27.9); G = .10
C0, C1 = Vector(at(AX - .6, 32.6, 1.42)), Vector(at(AX - .8, 30.35, 1.54))
def path(f):
    t = min(1, max(0, (f - 1) / (FRAMES - 1))); u = .5 * t + .5 * T.ease(t); loc = C0.lerp(C1, u); return loc, Vector((ME[0], ME[1], 1.72 - .14 * u)), 29 + 5 * u
T.anim_setup(FRAMES)
# ---- wet street, puddles, warm light on the faces
nt = bpy.data.materials['RoadD'].node_tree.nodes['Principled BSDF']; nt.inputs['Roughness'].default_value = .22
r = random.Random(5); PD = [(278.2, 29.5, .55), (283.2, 28.6, .75), (275.3, 27.0, .8), (281.0, 25.6, .7), (287, 26.4, 1.0), (271.5, 25.4, .9), (279.4, 30.9, .42), (284.6, 30.6, .5)]
for k, (d, q, w) in enumerate(PD): K.puddle(f'pd{k}', *at(d, q, .125), w, k)
for k in range(64): B.rbox(f'curb{k}', (.30, 1.0, .22), at(249 + k * .98 * 2 * .995, 30.12, .13), W.M('CurbR', '#ef3b35', .4) if k % 2 else W.M('LgWhite', '#fdfdfb', .5), None, .04, rot=(0, 0, rad(249 + k * 1.95)))
K.garden(16, lambda r: at(r.uniform(273, 287), r.uniform(30.5, 31.9))[:2], lambda x, y: .06, 9, (.08, .2), 0)
u = Vector(at(AX, 1, 0)); side = Vector((-u.y, u.x, 0)); K.lamp('key', Vector(ME) + u * 2.6 - side * 1.9 + Vector((0, 0, 2.6)), '#ffd9a0', 210, .5); K.lamp('rim', Vector(ME) - u * 2.2 + side * 1.6 + Vector((0, 0, 3.0)), '#7fb8ff', 260, .4); K.lamp('bk', at(281, 22, 3.2), '#ffc070', 420, .5)
for k in range(9):                                             # low storm clouds between the walls
    c = B.cloud(f'sc{k}', (r.uniform(-230, 230), 90 + k * 75, r.uniform(150, 250) + k * 26), r.uniform(70, 120), seed=k + 3)
cm = B._M['CloudSoft'].node_tree.nodes['Principled BSDF']; cm.inputs['Emission Color'].default_value = (*B.lin('#5a63b8'), 1); cm.inputs['Emission Strength'].default_value = .30 * T.gain()
vm = B._M['CloudSoft'].copy(); vp = vm.node_tree.nodes['Principled BSDF']; vp.inputs['Emission Color'].default_value = (*B.lin('#9a45c4'), 1); vp.inputs['Emission Strength'].default_value = .30 * T.gain()      # violet ones, as in shot 13
for q in list(vm.node_tree.nodes):
    if q.type == 'MIX' and q.data_type == 'RGBA': q.inputs[6].default_value = (*B.lin('#6a35a0'), 1); q.inputs[7].default_value = (*B.lin('#c07be0'), 1)
for k in (1, 2, 4, 6):
    for o in bpy.data.objects[f'sc{k}'].children: o.data.materials.clear(); o.data.materials.append(vm)
# ---- me
m = W.me(); yaw = A.face_to(ME, C1); P = lambda c, f, p, rz, pose='stand', e=None, **o: A.plant(c, f, p, rz, pose, e, **o)
R = lambda f, pose='stand', e=None, **o: P(m, f, ME, yaw, pose, e, **o)
R(1, 'idle', 'smile', head=(-2, 16, 3)); R(5, 'idle', None, head=(-3, 4, 0)); R(7, 'stand', 'strain', head=(12, 0, -5), la=(10, 26), ra=(10, 26), le=30, re=30, lift=-.01); R(9, 'stand', 'open', head=(-6, 0, 0), la=(6, 16), ra=(6, 16))
R(12, 'stand', None, head=(-26, 0, 4), la=(20, 24), ra=(20, 24), le=40, re=40); R(15, 'stand', 'grin', head=(-22, -6, 4), la=(60, 40), ra=(60, 40), le=40, re=40); R(18, 'stand', None, head=(-16, 6, -4), la=(68, 48), ra=(68, 48), le=34, re=34); R(21, 'stand', None, head=(-20, -4, 4), la=(62, 44), ra=(62, 44), le=40, re=40)
R(24, 'stand', 'happy', head=(-24, 0, 0), la=(40, 34), ra=(40, 34), le=50, re=50); R(26, 'stand', 'ah', head=(-24, 0, 0), la=(24, 26), ra=(24, 26), le=60, re=60); R(29, 'stand', None, head=(-22, 0, 3), la=(24, 26), ra=(24, 26), le=60, re=60)
R(31, 'stand', 'flat', head=(-4, 0, 0), la=(14, 18), ra=(14, 18), le=40, re=40); R(33, 'stand', 'frown', head=(6, 0, 5), la=(8, 12), ra=(8, 12), le=30, re=30); R(36, 'stand', None, head=(2, 0, 3), la=(6, 10), ra=(6, 10), le=24, re=24); R(39, 'stand', None, head=(-1, 0, 2), la=(6, 9), ra=(6, 9), le=22, re=22)
U = m.U; tg = B.rbox('tongue', (.24 * U, .34 * U, .08 * U), (0, -.80 * U, .36 * U), B.mat('Tongue', '#ff6f8f', .3), m.head, .035 * U, rot=(rad(14), 0, 0))
for f, q in ((1, .001), (25, .001), (26.5, 1.12), (28, 1), (29.6, 1), (30.6, .001)): A.key_obj(tg, f, None, None, q)
wm = B.mat('DropW', '#7cc8ff', .05, emit=.12)                   # the first drop + its splash on my forehead, then wet beads on face and hoodie
bpy.context.scene.frame_set(7); bpy.context.view_layer.update(); hit = m.head.matrix_world @ Vector((.05 * U, -.70 * U, .55 * U)); drop = T.sphere('drop1', .034, hit, wm, (1, 1, 1.7), seg=14, ring=10)
for f, z, q in ((1, 5.2, 1), (3, 3.4, 1), (6.6, 0, 1), (7.0, 0, .001)): A.key_obj(drop, f, hit + Vector((0, 0, z)), None, (q, q, 1.7 * q))
for k in range(9):
    an = k * .7; d = u * r.uniform(.05, .16) + side * math.sin(an) * .22 + Vector((0, 0, r.uniform(.02, .16))); o = T.sphere(f'dr{k}', .015, hit, wm, seg=8, ring=6)
    for f, q, w in ((1, 0, .001), (6.6, 0, .001), (7.0, .25, 1), (8.5, .9, 1), (10, 1.1, .001)): A.key_obj(o, f, hit + d * q + Vector((0, 0, -.18 * max(0, q - .6))), None, w)
wet = B.mat('WetO', '#c2500a', .35)
for k in range(22):                                            # dark wet spots spread on the hoodie; a few drops run down the cheeks
    f = 11 + k * .9; o = T.sphere(f'wet{k}', r.uniform(.013, .024), (r.uniform(-.85, .85) * U, -.502 * U, r.uniform(.95, 1.95) * U), wet, (1, .12, 1.25), seg=10, ring=6); o.parent = m.pelvis
    q = o.scale.copy(); [A.key_obj(o, ff, None, None, tuple(x * w for x in q)) for ff, w in ((1, .001), (f, .001), (f + 1.5, 1))]
for k, an in enumerate((-.80, .74, -.52, .95, .60, -1.05)):
    o = T.sphere(f'run{k}', .0105, (0, 0, 0), wm, (1, .7, 1.7), seg=8, ring=6); o.parent = m.head; f = 13 + k * 4.2; X = lambda z: (math.sin(an) * .668 * U, -math.cos(an) * .668 * U, z * U)
    for ff, z, w in ((1, .66, .001), (f, .66, .001), (f + 1, .63, 1), (f + 5, .40, 1), (f + 8, .12, 1), (f + 9, .06, .001)): A.key_obj(o, ff, X(z), None, tuple(w * q for q in (1, .7, 1.7)))
# ---- folk with umbrellas that pop open
def brolly(name, c, p, f, col):
    c_h = c.hand_world('R'); o = W.umbrella(name, (c_h.x, c_h.y, c_h.z - .30), col, '#ffffff', s=.60); can = bpy.data.objects[name + '_c']
    for ff, q in ((1, .13), (f, .13), (f + 2, 1.14), (f + 4, 1.0)): A.key_obj(can, ff, None, None, (q, q, 1.25 - .25 * min(1, q)))
FK = [(1, 284.7, 22.9, 14, '#ff4b6e', 11), (3, 274.6, 23.8, -22, '#19c8c0', 14), (0, 276.8, 20.4, -6, '#ffd23f', 13), (7, 288.0, 28.0, 34, '#ff8a3d', 15), (6, 271.6, 27.0, -40, '#b45cf0', 16)]
for i, (fi, d, q, dy, col, f) in enumerate(FK):
    c = W.beach_folk(fi); p = at(d, q); rz = A.face_to(p, C1) + dy; H = dict(ra=(58, 6), re=84)
    P(c, f + 3, p, rz, 'stand', 'open', head=(-8, 0, 0), **H); bpy.context.view_layer.update(); brolly(f'br{i}', c, p, f, col)
    P(c, 1, p, rz, 'stand', 'smile', head=(0, 14, 0), **H); P(c, f - 5, p, rz, 'stand', None, head=(-24, -10, 0), **H); P(c, f - 1, p, rz, 'stand', None, head=(-20, 0, 0), **H); P(c, 26, p, rz, 'stand', None, head=(-4, 18, 4), **H); P(c, 32, p, rz, 'stand', 'worried', head=(-10, -8, 0), **H); P(c, 39, p, rz, 'stand', None, head=(-18, 6, 0), **H)
kd = W.beach_folk(2); a0, a1 = at(290, 25.6), at(277.2, 24.9); A.walk(kd, 1, 14, at(291, 25.6), at(285.0, 24.6), 6, over=dict(head=(0, 0, 0)), expr='smile', sw=40)
for f, ps in ((16, 'cheer'), (19, 'panic_a'), (22, 'cheer'), (25, 'panic_b'), (28, 'cheer')): P(kd, f, at(285.0, 24.6), A.face_to(at(285.0, 24.6), C1), ps, 'grin')
P(kd, 32, at(285.0, 24.6), A.face_to(at(285.0, 24.6), C1), 'facepalm', 'frown'); P(kd, 39, at(285.0, 24.6), A.face_to(at(285.0, 24.6), C1), 'facepalm', None)
rn = K.rain(C0, ME, n=3900, f_start=6.5, F=FRAMES)
sp = []
while len(sp) < 120:
    d, q = r.uniform(268, 292), r.uniform(17.5, 31.6)
    if (Vector(at(d, q)) - Vector(at(AX, 27.9))).length < .45: continue
    sp.append((*at(d, q, .13), .05 + .006 * (33 - q)))
hd = [(0, 0)]; K.splashes(sp, 11, FRAMES)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 29)
for f in list(range(1, FRAMES + 1, 2)):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
B.finish(); K.rain_fix(rn); K.quiet(s)
A.render_block(s, mode, KEYF, __file__)
