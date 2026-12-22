"""SHOT 15 (53.71-57.55 s, F46): So what would you find at the bottom of the ocean? Us.
The town is under water, windows still lit. One calm glide down through the fish to me and the kid on a bench. Us@34: I pull the mask down, look at you, one bubble.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deep as D, world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q4 as K
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 46; KEYF = dict(a=2, b=20, c=43)
s = K.lean(D.setup('under', spp, pct)); rad = math.radians; gz = D.gz; W.T.HAZE[:] = [B.lin('#1d84cc'), 24, 420, .88]; K.sky_colors(s, '#66e6f7', '#2a9fdc', '#155cae')
D.H['sun'].data.energy = 9.0; D.H['sun'].data.angle = rad(.12)
D.ground(y=(-120, 420)); D.walls(y=(120, 700)); D.town(); ww = B._M['WinWarm'].node_tree.nodes['Principled BSDF']; ww.inputs['Emission Color'].default_value = (*B.lin('#ffc23f'), 1); ww.inputs['Emission Strength'].default_value = 1.25 * T.gain(); D.flora(120, x=(-120, 120), y=(-100, 150), s=(1.0, 3.0))
sf = D.surface(74); sf.visible_shadow = False; sf.visible_diffuse = False; K.gobo(cell=.46, lo=.26); K.key_value('Caus', [(1, 0), (FRAMES + 1, 5.0)])
r = random.Random(11); T.anim_setup(FRAMES)
BX, BY, BZ = 1.8, -10.6, .12
# ---- camera first (everything keeps out of its lane)
P0, P1 = Vector((5.2, -45, 15.5)), Vector((BX + .10, BY - 3.55, 1.66)); L0, L1 = Vector((0.5, 6, 6.5)), Vector((BX + .16, BY, 1.50))
def path(f):
    t = min(1, (f - 1) / 33.0); u = .35 * t + .65 * T.ease(t); u = u + .0 * f; loc = P0.lerp(P1, u); loc.z += 3.4 * math.sin(math.pi * u); loc.x += 1.5 * math.sin(math.pi * u); q = max(0, (f - 30) / 16.0); loc.y += .22 * T.ease(q); return loc, L0.lerp(L1, T.ease(min(1, u * 1.02))), 24 + 3 * u
LN = [path(1 + k * .5)[0] for k in range(92)]
def free(p, d=2.2): p = Vector(p); return all((p - q).length > d for q in LN)
# ---- bench + us
wd = W.two('BenchWd', '#e08a3c', '#c06a2a', 2.0, .6); ir = W.M('BenchIr', '#2b3a5a', .5)
for k in range(3): B.rbox(f'bn{k}', (2.5, .15, .07), (BX + .15, BY - .16 + k * .19, BZ + .36), wd, None, .02)
for k in range(2): B.rbox(f'bb{k}', (2.5, .06, .16), (BX + .15, BY + .36, BZ + .62 + k * .22), wd, None, .02)
for x in (-.95, 1.25): B.rbox(f'bl{x}', (.09, .55, .34), (BX + x, BY + .05, BZ + .17), ir, None, .02); B.rbox(f'bp{x}', (.09, .07, .62), (BX + x, BY + .36, BZ + .62), ir, None, .02)
m = W.me(); U = m.U; seat = (BX - .30, BY - .05, BZ + .395); mk = m.mask
glass = bpy.data.materials.new('LensClear'); glass.use_nodes = True; N, L = glass.node_tree.nodes, glass.node_tree.links; tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*B.lin('#c4f4ff'), 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .05; pr = N['Principled BSDF']; pr.inputs['Base Color'].default_value = (*B.lin('#9feaff'), 1); pr.inputs['Roughness'].default_value = .05; L.new(tr.outputs[0], mx.inputs[1]); L.new(pr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs['Surface'])
def clear_lens(c):
    for sx in (-1, 1):
        o = bpy.data.objects[f'{c.name}ml{sx}']; o.data.materials.clear(); o.data.materials.append(glass); o.scale = (1.28, 1, 1.5); f = bpy.data.objects[f'{c.name}mk{sx}']; bpy.data.objects.remove(f)       # frame becomes a ring so the eyes show
        U_ = c.U; T.tube(f'{c.name}mr{sx}', [(sx * .29 * U_ + .275 * U_ * math.copysign(abs(math.cos(q)) ** .6, math.cos(q)), -.79 * U_, .255 * U_ * math.copysign(abs(math.sin(q)) ** .6, math.sin(q))) for q in [k * math.tau / 24 for k in range(26)]], .055 * U_, W.M('MaskF', '#ffd23f', .35), c.mask); T.box(f'{c.name}ms{sx}', (.05 * U_, .22 * U_, .30 * U_), (sx * .56 * U_, -.68 * U_, 0), W.M('MaskF', '#ffd23f', .35)).parent = c.mask
def glint(c):
    for sx in (-1, 1): x = sx * .26 * c.U + .045 * c.U; T.sphere(f'{c.name}gl{sx}', .062 * c.U, (x, -math.sqrt(c.hr ** 2 - x * x) - .035 * c.U, .93 * c.U), W.B.glow('EyeGl', '#ffffff', 1.3), seg=10, ring=8).parent = c.head
clear_lens(m); glint(m)
arms = {}
for key, z, x in (('up', 3.10, 1.02), ('dn', 2.86, 1.0)):
    for sd, sx in (('L', 1), ('R', -1)): arms[key + sd] = K.arm(m, sd, (sx * x, -.72, z))
print('arm miss', {k: round(v[0], 3) for k, v in arms.items()})
def armk(k): l, q = arms[k + 'L'], arms[k + 'R']; return dict(la=(l[1], l[2]), le=l[3], ra=(q[1], q[2]), re=q[3])
rest = dict(la=(26, 6), ra=(26, 6), le=44, re=44)
def sit(c, f, st, rz, **o): c.sit_at(st, rz, 'sit', f, None, **o)
for f, o in [(1, dict(head=(-14, 26, 0))), (12, dict(head=(-16, 20, 2), ll=(84, 6), lk=70)), (20, dict(head=(-10, 24, 0), ll=(92, 6), lk=94)), (27, dict(head=(0, 6, 0))), (31, dict(head=(-2, 0, 0)))]: sit(m, f, seat, -2, **{**rest, **o})
sit(m, 34, seat, -2, **{**armk('up'), 'head': (0, 0, 0)}); sit(m, 35, seat, -2, **{**armk('up'), 'head': (-4, 0, 0)}); sit(m, 37, seat, -2, **{**armk('dn'), 'head': (2, 0, 0)}); sit(m, 38.5, seat, -2, **{**armk('dn'), 'head': (0, 0, 0)}); sit(m, 41, seat, -2, **{**rest, 'head': (0, 0, 4)}); sit(m, 47, seat, -2, **{**rest, 'head': (-1, 0, 6)})
for f, z, rx in [(1, 1.02, -24), (34.8, 1.02, -24), (35.4, 1.06, -20), (37, .74, 0), (37.8, .775, 0), (38.5, .76, 0)]: A.key_obj(mk, f, (0, 0, z * U), (rx, 0, 0))
for f, e in [(1, 'open'), (12, 'smile'), (24, 'smile'), (35, 'flat'), (38, 'smile')]: m.face(f, e)
kid = W.beach_folk(2, 'kid'); W.mask(kid, up=False); clear_lens(kid); glint(kid); ks = (BX + .62, BY - .05, BZ + .40)
for f, o in [(1, dict(ra=(20, 10), la=(20, 140), le=30, head=(-14, -22, 0))), (6, dict(la=(20, 118), le=60, head=(-14, -20, 0))), (11, dict(la=(20, 142), le=30, head=(-12, -16, 0))), (16, dict(la=(20, 118), le=60, head=(-10, -10, 0))), (22, dict(la=(26, 8), le=40, head=(-6, 0, 0), ll=(80, 5), lk=60)), (29, dict(la=(26, 8), le=40, head=(0, 6, 0), ll=(96, 5), lk=98)), (35, dict(la=(26, 8), le=40, head=(0, 34, 0))), (39, dict(la=(26, 8), le=40, head=(0, 10, 0))), (42, dict(la=(20, 142), le=30, head=(0, 0, -6))), (45, dict(la=(20, 120), le=58, head=(0, 0, -6))), (48, dict(la=(20, 142), le=30, head=(0, 0, -6)))]: sit(kid, f, ks, 4, **{**dict(ra=(24, 6), re=40, le=40), **o})
kid.face(1, 'grin')
# ---- neighbours: on the roofs, swimming over the street
def sw(c, p0, p1, f0=1, f1=47, ph=0):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; rz = math.degrees(math.atan2(d.x, -d.y)); f = f0; i = ph
    while f <= f1 + 4: q = 1 if i % 2 else -1; t = (f - f0) / (f1 - f0); c.root.location = p0.lerp(p1, t); c.root.rotation_euler = (0, 0, rad(rz)); c.pose(la=(150 if q > 0 else 95, 25 if q > 0 else 70), ra=(150 if q > 0 else 95, 25 if q > 0 else 70), le=15, re=15, ll=(-6 + 20 * q, 4), rl=(-6 - 20 * q, 4), lk=22, rk=22, body=(74, 0, 5 * q), head=(-46, 0, 0)); c.key(f); f += 4; i += 1
for i, (fi, p0, p1) in enumerate([(1, (-13, -24, 11.5), (-3, -31, 12.5)), (5, (13, -8, 12), (15, -22, 10)), (3, (-4.5, -4, 7.5), (-9, -12, 6.5))]): c = W.beach_folk(fi, f'sw{i}'); W.mask(c, up=False); sw(c, p0, p1, ph=i); c.face(1, 'smile'); K.bubbles(f'sb{i}', Vector(p0).lerp(Vector(p1), .5) + Vector((0, 0, .6)), 4, FRAMES, seed=i)
for i, (fi, x, y, z, rz) in enumerate([(4, -3.6, -19.6, None, 20), (6, 9.8, -17.4, None, -30), (7, -2.4, -7.6, .12, 10), (0, 5.4, -6.2, .12, -18)]):
    if z is None: h_ = D.H['homes'][6 if i == 0 else 7]; z = max((o.matrix_basis.translation.z for o in h_.children if 'g' in o.name[-2:]), default=0) + 2.75 + .05
    c = W.beach_folk(fi, f'nb{i}'); W.mask(c, up=False); c.face(1, 'grin')
    for j in range(0, 12): A.plant(c, 1 + j * 4, (x, y, z), rz, 'wave_a' if j % 2 else 'wave_b')
# ---- life: fish schools, a whale, kelp, bubbles, sun shafts
cols = [('#ff8a2f', '#ffffff'), ('#ffd23f', '#ffffff'), ('#ff5d8f', '#ffe08a'), ('#19c8c0', '#fff3c4'), ('#b45cf0', '#ffd23f')]; nf = 0
def school(n, a0, b0, ci, sz, sp, seed, f0=-4, f1=50):
    global nf; rr = random.Random(seed)
    for _ in range(n):
        o = Vector((rr.uniform(-1, 1) * sp, rr.uniform(-1, 1) * sp, rr.uniform(-.6, .6) * sp)); pa, pb = Vector(a0) + o, Vector(b0) + o; ok = all(free(pa.lerp(pb, t / 16), 2.0 + 2.2 * sz[1]) for t in range(17))
        if not ok: continue
        nm = f'fs{nf}'; nf += 1; K.swim(D.fish(nm, *cols[ci], rr.uniform(*sz)), nm, pa, pb, f0, f1, seed=rr.uniform(0, 6))
school(9, (-12, -34, 11.5), (10, -31, 13), 0, (.7, 1.0), 2.6, 1); school(8, (15, -26, 8), (-6, -24, 10), 1, (.6, .9), 2.2, 2); school(9, (12, -12, 7), (-10, -14, 9), 2, (.45, .7), 2.0, 3); school(8, (-16, 4, 15), (14, 2, 17), 3, (.9, 1.3), 3.4, 4); school(9, (18, 12, 24), (-20, 14, 22), 4, (1.2, 1.7), 4.5, 5); school(6, (-5.5, -7.2, 2.9), (5.5, -7.6, 3.3), 0, (.28, .4), .8, 6)
q = D.fish('pal', '#ff8a2f', '#ffffff', .30)
for f, p, rz in [(1, (BX + 3.4, BY + .4, 2.2), -90), (20, (BX + 2.2, BY + .2, 2.0), -90), (30, (BX + .2, BY - .35, 2.35), -80), (34, (BX - .95, BY - .5, 2.05), -30), (40, (BX - 1.0, BY - .55, 1.95), 20), (47, (BX - .98, BY - .5, 2.05), 26)]: A.key_obj(q, f, p, (0, 0, rz))
for i, f in enumerate(range(1, 49, 2)): D.H['pal_t'].rotation_euler = (0, 0, rad(26 * (1 if i % 2 else -1))); D.H['pal_t'].keyframe_insert('rotation_euler', frame=f)
w = K.whale('whale', 1.25)
for f, p, rz in [(1, (46, 74, 33), -58), (47, (21, 60, 34), -64)]: A.key_obj(w, f, p, (-4, 6, rz))
for i, f in enumerate(range(1, 58, 11)): D.H['whale_t'].rotation_euler = (rad(16 * (1 if i % 2 else -1)), 0, 0); D.H['whale_t'].keyframe_insert('rotation_euler', frame=f)
for k in range(60):
    an = r.uniform(0, 6.28); R = r.choice((r.uniform(17, 23), r.uniform(33, 50), r.uniform(44, 52))); x, y = math.cos(an) * R, math.sin(an) * R
    if free((x, y, 3), 3.4): K.weed(f'wd{k}', (x, y, .05), r.uniform(2.6, 6.5), k)
for x, y, h_, k in [(BX - 1.9, BY + .8, 2.5, 0), (BX + 2.3, BY + .9, 2.8, 3), (BX - 1.55, BY - 1.5, .8, 1), (BX + 1.75, BY - 1.6, .7, 2)]: K.weed(f'wn{k}', (x, y, BZ), h_, k)
for x, y, kd, ci, sc in [(BX - 1.45, BY - .7, 'anemone', 0, .5), (BX + 1.75, BY - .6, 'branch', 4, .55), (BX - .9, BY - 1.9, 'star', 3, .42), (BX + .75, BY - 2.1, 'clam', 5, .26), (BX + 1.3, BY - 2.3, 'star', 0, .34), (BX - 1.3, BY - 2.4, 'brain', 6, .22), (BX - .45, BY - 1.25, 'star', 1, .36), (BX + .42, BY - 1.45, 'clam', 0, .17), (BX + 1.0, BY - 1.15, 'anemone', 4, .30), (BX - .95, BY - 1.2, 'tubes', 5, .20), (BX + .05, BY - 1.75, 'star', 4, .22), (BX - 2.3, BY - .6, 'tubes', 3, .6), (BX + 2.5, BY - .9, 'brain', 2, .55)]: W.put(W.coral_mesh(kd, ci), (x, y, BZ - (.11 * sc if kd == 'clam' else 0)), (0, 0, r.uniform(0, 6)), sc)
for i, (x, y, z) in enumerate([(-10, -17, 6), (12, -30, 8.5), (-14, -34, 6), (7, 19, 8), (-3.2, -9.0, .4), (5.6, -9.4, .4), (22, -4, 6)]): K.bubbles(f'bb{i}', (x, y, z), 9, FRAMES, 3.0, (.06, .2) if i in (4, 5) else (.12, .4), .5, i + 9)
for i, (x, y, w0, w1) in enumerate([(-20, -12, 5, 11), (-6, 4, 4, 9), (12, -2, 6, 12), (26, 14, 6, 14), (-34, 24, 8, 16), (3, 26, 5, 12), (44, 40, 9, 18)]): o = K.shaft(f'sh{i}', (x + 22, y - 12, 72), (x, y, 1), w0, w1); A.key_obj(o, 1, (0, 0, 0)); A.key_obj(o, 47, (2.2 if i % 2 else -1.8, 0, 0))
# one bubble
bb = W.put(K.bubble_mesh(), (0, 0, 0), name='onebub'); bb.visible_shadow = False; mx_, my_, mz_ = seat[0], seat[1] - .30, seat[2] + 1.0
for f, p, sc in [(1, (0, 0, 0), .001), (39.0, (0, 0, 0), .001), (40, (-.04, -.06, .0), .035), (41.5, (-.13, -.12, .06), .052), (44, (-.25, -.14, .26), .062), (47, (-.31, -.14, .56), .066)]: A.key_obj(bb, f, (mx_ + p[0], my_ + p[1], mz_ + p[2]), None, sc)
W.T.key_light((BX, BY, 1.4), (-.7, -1, .7), 6, 3, 420, (1.0, .86, .66)); W.T.key_light((BX, BY, 1.6), (.8, .9, .9), 5, 2, 260, (.45, 1.0, 1.0))
cam = T.camera(P0, L0, 24)
for f in range(1, FRAMES + 2, 2): loc, tg, le = path(f); T.cam_key(cam, f, loc, tg, lens=le)
B.finish(); A.linear(D.H.get('bubq', []))
if os.environ.get('DBG'):
    for f in (2, 20, 43): s.frame_set(f); print(f, 'cam', path(f)[0], 'me', K.ndc(cam, m.head.matrix_world.translation), 'mouth', m.head.matrix_world @ Vector((0, -m.hr, .42 * U)), 'whale', K.ndc(cam, w.location))
import time; t0 = time.time(); A.render_block(s, mode, KEYF, __file__); print('RT wall', round(time.time() - t0, 1), 'cpu', round(time.process_time(), 1))
