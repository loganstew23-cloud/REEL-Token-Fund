"""SHOT 09 (F45): But one hole went deeper. You could drop Mount Everest in it.
Camera glides from behind me up over my head and tilts down into the trench; Everest falls in and its peak stays far under the rim.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, deep as D, kit_q3 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 45; KEYF = dict(a=1, b=24, c=45); rad = math.radians
def H_SUN():
    """Side light for this shot: from the left and a little behind the camera (which looks south), so Everest gets one bright and one shaded face."""
    o = W.H['sun']; d = Vector((-.66, -.36, -.62)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.data.energy = 4.8; o.data.angle = rad(2)
    for q in bpy.data.objects:
        if q.name.startswith(('Wall', 'TrE')): q.visible_shadow = False
D.WX, K.TW = 640.0, 1300.0                                    # a wider hole for this shot only: Everest stands far from the lens and still fits
s = D.setup('deep', spp, pct); K.prints(); D.ground(); D.walls((-2600, -150)); K.trench(); K.spur(); H_SUN()
tip = K.spine(.955); sz = K.spz
ME = (tip.x - .35, tip.y + .55)
K.garden(120, lambda r: (lambda t: (K.spine(t).x + r.choice((-1, 1)) * K.sp_w(t) * r.uniform(.55, .9), K.spine(t).y))(r.uniform(.1, .93)), sz, 3, (.16, .55), .3)
T.anim_setup(FRAMES)
# ---- cast
m = W.me(); P = lambda c, f, x, y, rz, pose='stand', e=None, **o: A.plant(c, f, (x, y, sz(x, y)), rz, pose, e, **o)
x, y = ME
P(m, 1, x, y, 0, 'stand', 'open', head=(10, 0, 0)); P(m, 8, x, y, 0, 'stand', None, head=(30, 0, 0), la=(-12, 26), ra=(-12, 26), body=(9, 0, 0), ll=(-9, 0), rl=(-9, 0))
P(m, 15, x, y, 0, 'stand', None, head=(34, 14, 0), la=(-20, 40), ra=(-20, 40), body=(12, 0, 0), ll=(-12, 0), rl=(-12, 0)); P(m, 21, x, y, 0, 'stand', 'shock', head=(26, -16, 0), la=(-12, 34), ra=(-12, 34), body=(8, 0, 0), ll=(-8, 0), rl=(-8, 0))
P(m, 26, x, y, 0, 'stand', None, head=(-36, 0, 0), la=(20, 40), ra=(20, 40), le=40, re=40); P(m, 31, x, y, 0, 'stand', None, head=(-8, 0, 0), la=(60, 60), ra=(60, 60), le=60, re=60)
P(m, 35, x, y, 0, 'stand', None, head=(32, 0, 0), la=(30, 70), ra=(30, 70), le=30, re=30); P(m, 40, x, y, 0, 'cheer', None, head=(28, 0, 0)); P(m, 45, x, y, 0, 'cheer', None, head=(30, 0, 6), la=(20, 140), ra=(20, 140))
k = W.beach_folk(2); kx, ky = x + 1.45, y + 1.5
P(k, 1, kx, ky, -20, 'stand', 'open', head=(14, 0, 0), ra=(60, 40)); P(k, 10, kx, ky, -20, 'point', None, ra=(55, 5), head=(28, 0, 0)); P(k, 22, kx, ky, -20, 'point', None, ra=(48, -5), head=(32, 0, 0)); P(k, 27, kx, ky, -14, 'stand', None, head=(-34, 0, 0), la=(30, 30), ra=(30, 30))
P(k, 35, kx, ky, -14, 'panic_a', 'scream'); P(k, 40, kx, ky, -14, 'panic_b', None); P(k, 45, kx, ky, -14, 'panic_a', None)
g = W.beach_folk(5); gx, gy = x - 1.5, y + 3.4
P(g, 1, gx, gy, 12, 'idle', 'worried'); P(g, 14, gx, gy, 12, 'idle', None, head=(18, -20, 0)); P(g, 27, gx, gy, 8, 'stand', None, head=(-32, 0, 0), la=(140, 20), le=100); P(g, 36, gx, gy, 8, 'facepalm', None); P(g, 45, gx, gy, 8, 'facepalm', None, head=(24, 0, 0))
K.lantern('lan', g, 'R', 25)
# ---- wide hole: far wall corners, floor, far ground, more dots
us = [330 + 6 * k for k in range(62)]; hs = [0, 1, 2.5, 5] + [9 + 5.5 * k for k in range(110)] + [620 + 18 * k for k in range(61)]
W._wall('TrSa', K.south, us[::-1], hs, K.rock()); W._wall('TrSb', K.south, [-u for u in us], hs, K.rock())
T.box('TrFloor9', (2000, 1900, 2), (0, D.TR_Y - 700, -K.TD + 1), K.rock()); T.box('FarFloor9', (1900, 900, 2), (0, D.TR_Y - K.TW - 505, 4.4), D.mud_mat()); r = random.Random(12)
for k in range(110):
    c = K.BIO[k % 4]; q = K.south(r.choice((-1, 1)) * r.uniform(250, 620), 70 + 1000 * r.random()); T.sphere(f'dt{k}', r.uniform(1.6, 3.6), (q[0], q[1] + 1.5, q[2]), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
# ---- Everest: classic low-poly mountain (sharp main peak, two side peaks, wide foot), crisp zigzag snow cap over clean blue-grey rock
EV = Vector((125, D.TR_Y - 860)); VH, SK = 570.0, 60.0         # visible height, extra skirt that sinks into the fog
import bmesh
def flat_mat(name, c, em): m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*B.lin(c), 1); p.inputs['Roughness'].default_value = .85; p.inputs['Specular IOR Level'].default_value = .1; p.inputs['Emission Color'].default_value = (*B.lin(c), 1); p.inputs['Emission Strength'].default_value = em * T.gain(); T.add_haze(m.node_tree.nodes, m.node_tree.links, p); return K._fog(m, -860, -1290, .9, '#141a6e', .55)
EVM = [flat_mat('EvSnow9', '#ffffff', .26), flat_mat('EvRock9', '#8fa6d2', .10), flat_mat('EvSnowS9', '#a9bdf0', .05), flat_mat('EvRockS9', '#46598f', .02)]; ev = B.empty('Everest', (*EV, 1500))
def peak(name, cx, cy, top, rx, ry, n, snow, seed, tilt=0.):
    """One faceted cone: n ridges with valleys between, snow above a zigzag ring. top = height over the visible foot."""
    rr = random.Random(seed); jit = [rr.uniform(-.07, .07) for _ in range(2 * n)]; N2 = 2 * n; bm = bmesh.new(); tot = top + SK; tp = bm.verts.new((cx, cy, top)); rows = []
    for t0, dz in ((.10, 0), (snow, 1), (.60, 0), (.80, 0), (1, 0), (1.06, 0)):
        row = []; tw = {.60: .42, .80: -.12}.get(t0, 0) * math.tau / N2
        for k in range(N2):
            a = (k + .5) * math.tau / N2 + tilt + tw * (1 + 4 * jit[k]); t1 = t0 + dz * (.055 if k % 2 else -.075) * (1 + 3 * jit[k]) + (0 if t0 in (.10, 1.06) else .25 * jit[(k * 3 + int(t0 * 10)) % N2] * t0); f = t1 ** 1.18 * (1.10 if k % 2 == 0 else .84) * (1 + jit[k])
            row.append(bm.verts.new((cx + math.cos(a) * rx * f, cy + math.sin(a) * ry * f, max(-SK, top * (1 - t1)) if t0 < 1.06 else -SK)))
        rows.append(row)
    for k in range(N2): bm.faces.new((tp, rows[0][k], rows[0][(k + 1) % N2]))
    for i in range(5):
        for k in range(N2):
            q = (rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % N2], rows[i][(k + 1) % N2])
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): bm.faces.new(tri).material_index = 0 if i < 1 else 1
    bm.faces.new(rows[-1][::-1]).material_index = 1; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); 
    for q in bm.faces:                                         # one clean bright side (left), one clean shaded side
        if q.normal.dot(Vector((.86, .30, .28))) < .12: q.material_index += 2
    o = T.mesh_obj(name, bm, EVM[0]); [o.data.materials.append(m) for m in EVM[1:]]; o.parent = ev; return o
peak('Ev0', 0, 0, VH, 400, 285, 6, .43, 4, .12); peak('Ev1', 262, -26, VH * .60, 235, 190, 5, .38, 9, .5); peak('Ev2', -238, 34, VH * .52, 225, 190, 5, .38, 15, .2)
T.cyl('evp', 4.6, 3.6, 120, (0, 0, VH + 50), W.M('PoleW', '#ffffff'), seg=8).parent = ev; bm = bmesh.new(); g = [[bm.verts.new((4 + 12.5 * i, 4 * math.sin(i * 1.1), VH + 108 - 30 * j)) for j in (0, 1, 2)] for i in range(8)]
for i in range(7):
    for j in range(2): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
T.mesh_obj('evf', bm, W.M('EvFlag', '#ff3030', .6, emit=.35)).parent = ev
L0 = -1070.0
for f, z in ((1, 1500), (23, 1500), (25, 900), (26, 560), (27, 260), (28, 0), (29, -230), (30, -440), (31, -640), (32, -830), (33.4, L0)): A.key_obj(ev, f, (*EV, z))

for f, q in ((1, .55), (27, .55), (28, .58), (30, .70), (32, .88), (33.4, 1)): ev.scale = (q,) * 3; ev.keyframe_insert('scale', frame=f)   # smaller while it passes the lens, so it never fills the frame
A.key_obj(ev, 34.8, (*EV, L0 + 12)); A.key_obj(ev, 36, (*EV, L0)); pm = flat_mat('Puff9', '#dfeaff', .10)
for k in range(46):                                            # loose snow that lags behind, and a low roll of snow dust at the foot
    a = r.uniform(0, 6.28); d = r.uniform(60, 330); o = T.sphere(f'sn{k}', r.uniform(3, 8), (0, 0, 0), pm, seg=8, ring=6); z = r.uniform(.4, 1.3) * VH; lag = r.uniform(1, 4)
    for f, zz in ((1, 2700), (24 + lag, 1100 + z), (33.4 + lag, L0 + z), (42 + lag, L0 - 200)): A.key_obj(o, f, (EV.x + math.cos(a) * d, EV.y + math.sin(a) * d * .7, zz))
    A.linear([o])
for k in range(300):                                           # thick bank of snow dust that hides the foot
    a = r.uniform(0, 6.28); q = r.uniform(20, 48) * (.85 + .25 * math.sin(3 * a + 1)); d0 = r.uniform(.80, 1.22); o = T.sphere(f'sb{k}', 1, (0, 0, 0), pm, seg=12, ring=8)
    for f, w, dd, z in ((1, .001, .85, -60), (33.4, .001, .85, -60), (35, .8, .97, 0), (38, 1.1, 1.03, 10), (45, 1.2, 1.09, 16)): A.key_obj(o, f, (EV.x + math.cos(a) * 415 * dd * d0, EV.y + math.sin(a) * 320 * dd * d0, L0 - 10 + z), None, q * w)
cam = T.camera((0, -6, 2), (0, 3, 1.5), 24)
def path(f):
    t = min(1, (f - 1) / 43.0); u = .35 * t + .65 * T.ease(t); v = T.ease(min(1, t * 1.25))
    loc = Vector((tip.x + 1.0 + 5.2 * u, tip.y + 7.0 + 5.6 * u, tip.z + 2.1 + 11.5 * u)); el = rad(-7 - 30.5 * v); az = rad(2 - 7 * u); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    return loc, loc + d * 50, 24 - 4 * v
for f in range(1, FRAMES + 1, 2):
    loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
B.finish(); A.linear([ev]); K.quiet(s)
A.render_block(s, mode, KEYF, __file__)
