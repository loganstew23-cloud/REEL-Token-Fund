"""SHOT 05 (F52): Then the air got thin. It was sinking into the hole the ocean left.
air@9 thin@15 sinking@28 hole@37 ocean@42 left@47
Treasure hunters near the rim gasp for air; pale ribbons of air stream past them with hats, leaves, floaties, umbrellas, and pour over the shelf edge like a waterfall.
Camera: one glide back along the stream, from our faces out over the rim, town small behind.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import world as W, deep as D, kit_q2 as K
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
from kit_q2 import E, M, rad, put, sm, n2
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
FRAMES = 52; KEYF = dict(a=1, b=26, c=52)
s = W.setup('day', spp, pct); K.threads(s); gz, ey = W.gz, W.edge_y; r = random.Random(5)
G0 = Vector((2.0, -142.0)); Z0 = gz(*G0)
P0, P1 = Vector((1.5, -147.0, Z0 + 1.45)), Vector((50, -298, Z0 + 62))
def path(f):
    t = (f - 1) / 51; u = .12 * t + .88 * T.ease(max(0, min(1, (f - 5) / 45))); w = (24 ** u - 1) / 23; q = sm(.25, 1, u)            # equal apparent speed: slow by the faces, longer strides as it gets far
    loc = P0.lerp(P1, w); loc.z += 5.5 * math.sin(math.pi * min(1, w * 1.25) ** .72) * (w < .8); d0 = Vector((.12, 1, -.075)).normalized(); d1 = Vector((-.40, .80, -.60)).normalized(); d = d0.lerp(d1, q); return loc, loc + d * 40, 26 - 7 * u
W.terrain(fy=(-182, -98), fine=.9); W.beach(); W.boats(); W.cliff(ledge_coral=330); W.spires((0, 1, 2, 3, 4, 5))
for o in list(bpy.data.objects):                                                         # buoys/chain that would stand in the group's way
    if o.name.startswith(('by3',)) and o.parent is None: o.location.x += 14
for x, y, rz, ln, sc, ci in ((-19, -121, 35, 16, 1.0, 0), (25, -118, -50, -14, 1.05, 1), (52, -138, 20, 18, .95, 2), (-46, -146, -30, -16, .9, 3)): D.galleon((x, y, gz(x, y) - .3), rz, ln, sc, ci)
D.chest('ch', (5.0, -138.6, gz(5.0, -138.6)), -18, 1.0); W.lean(W.rowboat('rb9', '#ffd23f'), -6.5, -147, 50, 12, .05)
def shovel(name, loc, rot):
    e = E(name, loc, None, rot); T.cyl(name + 'h', .03, .03, 1.1, (0, 0, .75), M('Oar', '#f3d8a5', .7), seg=8).parent = e; T.box(name + 'g', (.22, .05, .05), (0, 0, 1.3), M('LgRed', '#ef3b35', .5)).parent = e; B.rbox(name + 'b', (.24, .05, .36), (0, 0, .12), M('Chrome', '#dfe6ee', .25, .3), e, .02); return e
for k, (x, y, q) in enumerate([(-1.6, -144.2, .2), (6.6, -140, -.3), (-3.8, -139, .25), (9, -144, .15)]): shovel(f'sv{k}', (x, y, gz(x, y) - .12), (rad(8 * (-1) ** k), q, k))
HOLES = [(6.4, -138), (-4.4, -138.2), (9.5, -145.5)]
for k, (x, y) in enumerate(HOLES):
    for j in range(7): o = put(W.rock_mesh(j % 6), (x + math.cos(j) * .8, y + math.sin(j) * .8, gz(x, y) + .02), (0, 0, j), r.uniform(.16, .32))
for k, (x, y, kd, ci, sc, rz) in enumerate([(2.55, -145.0, 'star', 1, .42, .4), (1.05, -144.5, 'star', 3, .36, 1.2), (.75, -145.3, 'clam', 4, .24, .3), (2.9, -144.2, 'anemone', 2, .34, 0), (.35, -143.9, 'tubes', 5, .30, 0), (3.6, -144.4, 'branch', 1, .40, 1), (1.7, -144.2, 'star', 0, .26, 2), (2.0, -145.6, 'clam', 0, .16, 2.4), (-.4, -143.2, 'brain', 3, .42, 0), (4.3, -143.6, 'fan', 4, .5, .3), (1.35, -145.8, 'star', 4, .16, 0), (2.35, -146.0, 'star', 5, .13, .8)]): put(W.coral_mesh(kd, ci), (x, y, gz(x, y) + .01), (0, 0, rz), sc)
put(W.kelp_mesh(1), (3.0, -145.2, gz(3.0, -145.2)), (0, 0, 1.0), .30); put(W.kelp_mesh(2), (.1, -144.9, gz(.1, -144.9)), (0, 0, 3.6), .26); GO = M('Gold', '#ffbf1f', .3, emit=.28)
for k in range(30): x, y = 1.9 + r.gauss(0, .8), -144.9 + r.gauss(0, .55); T.cyl(f'coin{k}', .07, .07, .022, (x, y, gz(x, y) - .004), GO, seg=14, rot=(r.uniform(-.2, .2), r.uniform(-.2, .2), 0))
LANE = [(p.x, p.y, 4.0) for p in (path(1 + k * .5)[0] for k in range(70)) if p.z - gz(p.x, max(p.y, ey(p.x) + 1)) < 5]
CL = LANE[::2] + [(2.2, -141, 4.2), (5, -138.6, 1.6), (-6.5, -147, 2.6), (-19, -121, 9), (25, -118, 9), (52, -138, 9), (-46, -146, 9), (10, -66, 14)] + [(-52 + j * 5.6, -100 - j * 15, 15) for j in range(-5, 6)]
W.reef(560, (-75, 75), (-172, -96), 3, CL, (.6, 1.5), big=.08); W.reef(150, (-12, 16), (-160, -128), 8, [(2.2, -141, 3.3), (1.2, -147.6, 1.6), (5, -138.6, 1.3), (-6.5, -147, 2.2)], (.16, .42), 1.0, 0); W.reef(260, (-90, 90), (-96, -14), 4, CL, (.9, 1.9), big=.12)
B.clouds((0, 500, 0), 10, (300, 1100), (150, 300), (50, 100), 6)

T.anim_setup(FRAMES)
# ---- the air: ribbons run over the sand, bend over the rim and fall
m1, m2 = K.air_mat('AirW', '#f4fdff', .62), K.air_mat('AirB', '#a9e8ff', .55, (.022, 1.6))
def stream(x0, y0, x1, h0, seed):
    """Points: from (x0, y0) over the ground to the rim at x1, then a free-falling arc 620 m down."""
    e = ey(x1); P = []
    for i in range(9): t = i / 8; x = x0 + (x1 - x0) * T.ease(t) + 1.6 * math.sin(t * 5 + seed); y = y0 + (e + 3 - y0) * t; P.append((x, y, gz(x, y) + h0 + .5 * math.sin(t * 7 + seed)))
    z = gz(x1, e) ; P.append((x1, e - 7, z + h0 + 1.2)); P.append((x1, e - 17, z - 5))
    for h in (18, 40, 75, 120, 180, 260, 360, 480, 620): P.append((x1 + 5 * math.sin(h / 90 + seed), e - (.13 * h + 5.0 * math.sqrt(h) + 2), z - h))
    return K.smooth_path(P, 110)
S = [(-30, -92, -21, 2.2, 1.0, 3.0), (-15, -98, -12, 3.4, 2.1, 2.6), (-9, -116, -7.5, 1.0, 3.3, 1.5), (5.5, -114, 6.6, 1.1, 4.4, 1.5), (14, -100, 16, 1.6, 5.2, 2.6), (33, -96, 27, 2.6, 6.6, 3.2), (-48, -104, -34, 2.8, 7.7, 3.4), (50, -104, 41, 2.4, 8.1, 3.4), (-3.5, -128, -14, .5, 10.4, 1.0), (7, -130, 12, .6, 11.7, 1.0)]
for k, (x0, y0, x1, h0, sd, w) in enumerate(S): K.ribbon(f'air{k}', stream(x0, y0, x1, h0, sd), lambda t, w=w: w * (1 + 4.6 * sm(.30, .75, t)), (m1, m2)[k % 2], (1, .25, 0), .22)
for m in (m1, m2):
    K.key_val(m, 'OFF', 1, 0); K.key_val(m, 'OFF', FRAMES, 3.1 * 51)
    for f, v in ((1, 46), (16, 66), (26, 100), (32, 190), (38, 360), (44, 560), (52, 800)): K.key_val(m, 'FRONT', f, v)
# ---- what it carries: lifted off the sand, dragged to the rim, over and down
FL = [('hat', 1), ('leaf', 0), ('floatie', 0), ('kite', 5), ('leaf', 1), ('ball', 0), ('towel', 2), ('umb', 7), ('leaf', 2), ('floatie', 3), ('hat', 4), ('kite', 0), ('umb', 1), ('leaf', 3), ('towel', 0), ('umb', 3), ('floatie', 6), ('ball', 1), ('leaf', 4), ('umb', 5), ('kite', 3), ('floatie', 2), ('leaf', 5), ('umb', 0), ('hat', 6), ('floatie', 7), ('hat', 2), ('floatie', 5), ('leaf', 0), ('towel', 1), ('umb', 4), ('hat', 0), ('ball', 2), ('kite', 6), ('leaf', 1), ('floatie', 1), ('umb', 2), ('hat', 5), ('leaf', 3), ('kite', 2)]
for k, (kd, c) in enumerate(FL):
    x0, y0, x1, h0, sd, _ = S[k % 9]; P = stream(x0 * .9 + r.uniform(-3, 3), y0, x1 + r.uniform(-4, 4), h0 + r.uniform(-.6, 1.6), sd + k); o = K.flyer(kd, f'fy{k}', c); sc = {'umb': 1.7, 'kite': 2.0, 'floatie': 2.0, 'ball': 2.0, 'towel': 1.6, 'hat': 1.8, 'leaf': 2.0}[kd]; o.scale = (sc,) * 3; q0 = r.uniform(.30, .46) if k % 3 == 0 and k < 26 else r.uniform(.0, .30 if k < 26 else .16); sp = r.uniform(.0072, .0100)
    for f in range(1, FRAMES + 3, 2):
        t = min(.995, q0 + sp * (f - 1) * (1 + .35 * sm(20, 44, f))); i = min(int(t * 110), 109); p = P[i].lerp(P[i + 1], t * 110 - i); j = .35 * math.sin(f * .4 + k)
        q = p + Vector((j, 0, .25 * math.sin(f * .55 + k) + 3.0 * (1 - sm(12, 30, f)) * (1 - sm(.30, .45, t)))); cl = path(min(f, FRAMES))[0]; dv = q - cl; q = cl + dv.normalized() * max(dv.length, 8.0 + 3 * sc) if f > 3 else q; K.key(o, 'location', f, q); K.key(o, 'scale', f, (sc * (1 + 1.3 * sm(.30, .62, t)),) * 3); K.key(o, 'rotation_euler', f, (.07 * f * (1 + k % 3) * .6 + k, .5 * math.sin(f * .21 + k), .05 * f + k * 2))
# ---- cast
C = lambda c, x, y, rz, keys: K.act(c, x, y, rz, keys)
me = K.me(); hv = lambda n: dict(body=(44 + 7 * (n % 2), 0, 0), head=(-34 + 6 * (n % 2), 0, 0))
C(me, 2.0, -141.8, -4, [(1, 'stand', 'open', dict(head=(-8, 10, 0), body=(-4, 0, 0), la=(10, 20), ra=(10, 20))), (5, 'stand', 'shock', dict(head=(-18, 0, 0), body=(-9, 0, 0), la=(16, 26), ra=(16, 26), le=30, re=30)), (9, 'choke', 'shock'), (12, 'choke2', None), (15, 'knees', 'tired'), (18, 'knees', None, hv(1)), (21, 'knees', None, hv(0)), (24, 'knees', 'worried', hv(1)), (28, 'reach', 'worried', dict(rz=30)), (34, 'reach', None, dict(rz=16, la=(90, 20), ra=(110, 14))), (42, 'choke', 'shock', dict(rz=0)), (52, 'choke2', None, dict(rz=0))])
lady = W.beach_folk(1, 'ladyA'); C(lady, 3.75, -140.7, -14, [(1, 'choke2', 'worried'), (6, 'choke', 'shock'), (12, 'choke2', None), (17, 'fan', 'tired'), (20, 'fan', None, dict(re=100)), (23, 'fan', None), (26, 'fan', 'open', dict(re=100)), (30, 'knees', 'tired'), (52, 'knees2', None)])
gr = W.beach_folk(6, 'grA'); C(gr, 1.0, -139.2, 8, [(1, 'stand', 'flat', dict(ra=(30, 10), re=40, head=(6, 0, 0))), (7, 'fan', 'open'), (10, 'fan', None, dict(re=105)), (13, 'fan', 'tired'), (16, 'knees2', 'tired'), (22, 'knees', None), (28, 'knees2', None), (52, 'knees', None)])
kid = W.beach_folk(2, 'kidA'); C(kid, 3.35, -142.9, -18, [(1, 'stand', 'worried', dict(head=(-12, 20, 0))), (8, 'choke', 'open'), (15, 'choke2', 'tired'), (20, 'knees', 'tired'), (27, 'reach', 'shock', dict(ra=(150, 10))), (34, 'reach', None, dict(ra=(130, 20))), (52, 'knees', 'tired')])
man = W.beach_folk(5, 'manA'); C(man, -.6, -141.4, 24, [(1, 'knees', 'open'), (7, 'knees2', 'tired'), (13, 'knees', None), (19, 'choke', 'shock'), (26, 'choke2', None), (32, 'knees', 'tired'), (52, 'knees2', None)])
sp = []
while len(sp) < 60:
    x, y = r.uniform(-46, 50), r.uniform(-158, -100)
    if abs(x - 2) < 5.2 and y < -136 or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 3 for q in sp) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 49 for q in ((-19, -121), (25, -118), (52, -138), (-46, -146))): continue
    if len(sp) < 12: x, y = x * .22 + 1, -136 + (len(sp) % 4) * 3.2 + r.uniform(0, 2)
    sp.append((x, y, gz(x, y), r.uniform(-40, 40)))
K.tired_crowd(sp, 3)
cam = T.camera((0, 0, 0), (0, 1, 0), 27)
for f in range(1, FRAMES + 1, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
l, t, le = path(FRAMES); T.cam_key(cam, FRAMES, l, t, lens=le)
K.lean(); B.finish()
A.render_block(s, mode, KEYF, __file__)
