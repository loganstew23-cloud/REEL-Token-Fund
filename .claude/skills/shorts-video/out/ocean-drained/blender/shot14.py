"""SHOT 14 (51.32-53.71 s, F29): And now, it was giving it back.
Low steady pull-back in front of us running out of the town: now@6 the giant heaves and opens its mouth, the ocean gushes out, giving@17 it hits the canyon floor,
back@23 a wall of water rolls over the far side of town toward us. Folk run for their doors.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deep as D, world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q4 as K
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 29; KEYF = dict(a=3, b=14, c=28)
s = K.lean(D.setup('storm', spp, pct)); rad = math.radians; K.sky_colors(s); gz = D.gz
D.ground(y=(-160, 760)); D.walls(y=(-60, 1500)); D.town(); D.flora(150, x=(-190, 190), y=(-116, 240), clear=[(0, -90, 20), (0, -66, 14)])
r = random.Random(7)
for i in range(84):          # coral garden along our lane (never in it)
    sx = r.choice((-1, 1)); x, y = sx * r.uniform(3.0, 17), r.uniform(-101, -56); x += sx * (6 if y > -73 else 0); W.put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)) if i % 5 else W.rock_mesh(i % 6), (x, y, gz(x, y) - .10), (0, 0, r.uniform(0, 6)), r.uniform(.45, 1.1))
for i in range(26): x, y = r.uniform(-2.6, 2.6), r.uniform(-98, -70); q = W.put(W.coral_mesh(['star', 'clam', 'star', 'brain'][i % 4], r.randrange(8)), (x, y, gz(x, y)), (0, 0, r.uniform(0, 6)), r.uniform(.12, .28)); q.location.z -= .12 * q.scale.x if i % 4 == 1 else .01
T.anim_setup(FRAMES)
# ---- the giant: winds up, then lets go
G = K.giant(690, (0, 600, -6), 1.42, veil=False); E = K.E; U = G.U
def gp(f, **o): G.pose(**{**dict(la=(41, 10), ra=(41, 10), le=26, re=26, body=(18, 0, 0), ll=(18, 5), rl=(18, 5), head=(25, 0, 5)), **o}); G.key(f)
gp(1); gp(4, body=(9, 0, 0), ll=(9, 5), rl=(9, 5), head=(8, 0, 0), la=(28, 14), ra=(28, 14)); gp(7, body=(21, 0, 0), ll=(21, 5), rl=(21, 5), head=(14, 0, 0), la=(30, 34), ra=(30, 34), le=50, re=50)
gp(12, body=(19, 0, 0), ll=(19, 5), rl=(19, 5), head=(13, 0, 0), la=(32, 32), ra=(32, 32), le=48, re=48); gp(20, body=(20, 0, 0), ll=(20, 5), rl=(20, 5), head=(14, 0, 2), la=(30, 34), ra=(30, 34), le=50, re=50); gp(30, body=(19, 0, 0), ll=(19, 5), rl=(19, 5), head=(13, 0, -2), la=(32, 32), ra=(32, 32), le=48, re=48)
G.face(1, 'flat')
for o in G.faces['flat'].children: o.hide_render = True
CK = D.H['cheeks']; K.key_scale(CK[:2], [(1, 1.30), (4, 1.46), (6, 1.0), (8, .86), (30, .84)]); K.key_scale(CK[2:], [(1, 1.30), (4, 1.42), (5.5, .55), (30, .5)]); K.key_scale([E['lips']], [(1, 1), (4.8, 1), (5.2, .001), (30, .001)]); K.key_scale([E['gape']], [(1, .001), (4.8, .001), (5.0, (.7, 1, .25)), (6.5, (1.08, 1, 1.15)), (8, 1), (30, 1)])
K.key_scale(E['eye'], [(1, 1), (4, (1, 1, .55)), (6, (1.1, 1, 1.16)), (30, (1.06, 1, 1.1))])
s.frame_set(12); bpy.context.view_layer.update(); mw = G.head.matrix_world; M0 = mw @ Vector((0, -G.hr * .74, .27 * U)); MF = mw @ Vector((0, -G.hr * 1.5, .33 * U)); print('mouth', M0, MF)
# ---- the ocean
L0 = Vector((0, 235, -4)); st, grow, path = K.pour(M0, L0, (.35 * U * 1.42, .22 * U * 1.42), (105, 78)); GK = [(1, 0), (5.2, 0), (6, .24), (7, .46), (8, .62), (10, .84), (12, 1.0), (30, 1.0)]; grow(GK); B.show(st, 1, False); B.show(st, 5, True)
K.key_value('Flow', [(1, 0), (30, -29 * .34)])
def g_at(f): return next(a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0]) for a, b in zip(GK, GK[1:]) if a[0] <= f <= b[0])
for k in range(64):          # foam on the falling head of the stream, then boiling at its foot
    an = r.uniform(0, 6.28); q = r.random() ** .5; ks = [(1, M0, 0), (5, M0, 0)]
    for f in (6, 7, 8, 9, 10, 11, 12): u = g_at(f); ks.append((f, path(u) + Vector((math.cos(an) * 66 * q, math.sin(an) * 40 * q, r.uniform(-14, 10))), r.uniform(9, 21) * min(1, (f - 4) / 3)))
    for f in range(14, 31, 2): d = 105 * r.uniform(.92, 1.12); ks.append((f, L0 + Vector((math.cos(an) * d, math.sin(an) * d * .8, r.uniform(0, 40))), r.uniform(9, 24)))
    K.foam_ball(f'hf{k}', ks)
R0, R1 = 70, 196; wv, wkey = K.wave(L0, R0, R1); WK = [(1, 0), (12, 0), (16, .22), (29, 1.0), (30, 1.06)]; wkey([(f, min(1, t)) for f, t in WK]); wv.scale = (1, 1, 1)
for f, z in ((1, .001), (11.5, .001), (14, 1.12), (17, .95), (30, 1.0)): wv.scale = (1, 1, z); wv.keyframe_insert('scale', frame=f)
def w_at(f): return next(a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0]) for a, b in zip(WK, WK[1:]) if a[0] <= f <= b[0])
for k in range(250):         # white water: on the lip and at the toe of the wave
    an = rad(r.uniform(-85, 85)); top = k % 3; ks = [(1, L0, 0), (12, L0 + Vector((math.sin(an) * R0, -math.cos(an) * R0, 0)), 0)]
    for f in range(14, 31, 2):
        R = R0 + (R1 - R0) * w_at(f); p = E['lip'](an, R) + Vector((r.uniform(-2, 2), r.uniform(-4, 5), r.uniform(-3, 2))) if top else L0 + Vector((math.sin(an) * (R + r.uniform(4, 16)), -math.cos(an) * (R + r.uniform(4, 16)), r.uniform(0, 9))); ks.append((f, p, r.uniform(2.6, 6.5)))
    K.foam_ball(f'wf{k}', ks)
for k in range(46):          # spray thrown off the mouth and the impact
    up = k < 16; an = r.uniform(0, 6.28); f0 = 5.5 + r.uniform(0, 14) if up else 12 + r.uniform(0, 12); p0 = MF if up else L0 + Vector((math.cos(an) * 100, math.sin(an) * 70, 20)); v = Vector((math.cos(an) * r.uniform(8, 16), -r.uniform(4, 14), r.uniform(4, 14))) if up else Vector((math.cos(an) * r.uniform(6, 13), math.sin(an) * 8 - 5, r.uniform(16, 30))); R = r.uniform(3, 7.5)
    K.foam_ball(f'sp{k}', [(1, p0, 0), (f0 - .1, p0, 0)] + [(f0 + j * 1.5, p0 + v * j * 1.5 - Vector((0, 0, 1.4)) * (j * 1.5) ** 2, R * (1 - .13 * j)) for j in range(7)] + [(f0 + 10, p0 + v * 10 - Vector((0, 0, 140)), 0)])
for k, (c, c2, f0, vx, vz, sc) in enumerate([('#ff8a2f', '#ffffff', 6.5, 11, 13, 34), ('#ff5d8f', '#ffe08a', 9.5, -12, 14, 30), ('#ffd23f', '#ffffff', 13, 10.5, 16, 28), ('#b45cf0', '#ffffff', 16.5, -11, 14, 32)]):     # it gives back the fish too
    q = D.fish(f'ff{k}', c, c2, sc)
    for j in range(8): t = j * 2.0; A.key_obj(q, f0 + t, MF + Vector((vx * t + (30 if vx > 0 else -30), -6 * t, vz * t - 1.75 * t * t)), (30 - 26 * j, 24 * j, (-70 if vx > 0 else 70) + 12 * j)); D.H[f'ff{k}_t'].rotation_euler = (0, 0, rad(30 * (1 if j % 2 else -1))); D.H[f'ff{k}_t'].keyframe_insert('rotation_euler', frame=f0 + t)
    B.show(q, 1, False); B.show(q, f0, True)
q = W.sailboat('sbF', '#ff5d8f', 7.0)
for j in range(9): t = j * 2.0; A.key_obj(q, 11.5 + t, MF + Vector((-9.5 * t - 26, -7 * t, 15 * t - 1.6 * t * t)), (22 * j, 30 * j, 40 + 10 * j))
B.show(q, 1, False); B.show(q, 11.5, True)
# ---- storm light (same as the end of shot 13) + one flash on the heave
K.key_value('Flash', [(1, .20), (5, .2), (5.5, .7), (6.5, .3), (7, .6), (9, .2), (30, .2)]); K.key_sky(s, [(1, 1.0), (5, 1.0), (5.5, 1.45), (6.5, 1.0), (7, 1.35), (9, 1.0), (30, 1.0)])
K.sun_dir('gkey', (.45, 1, -.35), 4.8, (.72, 1.0, .95), 8, E['parts']); K.sun_dir('grim', (-.55, -1, -.55), 8.0, (.80, .62, 1.0), 6, E['parts']); K.sun_dir('gup', (0, 1, .9), .9, (1.0, .62, .34), 20, E['parts']); K.sun_dir('fl', (.2, 1, -.7), 1.0, (.80, .84, 1.0), 6)
pk = K.storm_mat('StormP', '#5a2a86', '#e08ae0', .21)
for i, (x, y, z, sz, p) in enumerate([(-370, 330, 330, 120, 0), (365, 320, 350, 125, 0), (-440, 430, 640, 125, 0), (330, 360, 190, 110, 1), (-320, 370, 170, 95, 1), (-350, 700, 560, 130, 0), (350, 700, 550, 130, 0), (-250, 720, 720, 150, 1), (270, 720, 740, 150, 1), (-300, 800, 1130, 170, 0), (310, 800, 1180, 170, 0), (30, 900, 1420, 190, 0)]):
    e = K.storm_cloud(f'd{i}', (x, y, z), sz, 20 + i, 11, pk if p else None); A.key_obj(e, 1, loc=(x, y, z)); A.key_obj(e, 30, loc=(x * 1.03, y, z))
b1 = K.bolt('b1', (-250, 640, 1080), (-235, 520, 60), 4.2, 7); K.flicker(b1, [(5.5, 6.5), (7, 8.5)])
# ---- us + the town running
def run(c, x0, y0, x1, y1, f0, f1, face, ph=0, turn=None, over=None, h=1.0):
    d = Vector((x1 - x0, y1 - y0)); rz = math.degrees(math.atan2(d.x, -d.y)); sw, k = 52, 0; f = f0
    while f <= f1 + 1:
        t = (f - f0) / (f1 - f0); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; q = [1, 0, -1, 0][(k + ph) % 4]
        o = dict(la=(-q * 60, 10), ra=(q * 60, 10), le=85, re=85, ll=(q * sw, 0), rl=(-q * sw, 0), lk=20 if q > 0 else (85 if q < 0 else 55), rk=20 if q < 0 else (85 if q > 0 else 55), body=(12, q * 7, 0), head=(-6, 0, q * 3))
        if over: o.update(over(f))
        A.plant(c, f, (x, y, gz(x, y)), rz, 'stand', None, gz(x, y) + (.10 * h if q == 0 else 0), **o); f += 1.5; k += 1
m, kid = W.me(), W.beach_folk(2, 'kid')
A.plant(m, 1, (-.75, -80, gz(-.75, -80)), 172, 'point', 'shock', ra=(130, 6), head=(-30, 0, 0)); A.plant(m, 5, (-.75, -80, gz(-.75, -80)), 172, 'scream', None, head=(-26, 0, 0), body=(-10, 0, 0)); A.plant(m, 7, (-.8, -80.4, gz(-.8, -80.4)), 90, 'scream', 'scream', la=(80, 50), ra=(80, 50))
run(m, -.85, -81, -.95, -96.4, 8.5, 30, 'scream', over=lambda f: dict(ra=(150, -8), re=95) if f > 19 else {})
A.plant(kid, 1, (.75, -79.4, gz(.75, -79.4)), 186, 'scream', 'scream', head=(-24, 0, 0)); A.plant(kid, 4, (.75, -79.4, gz(.75, -79.4)), 190, 'scream', None, head=(-24, 0, 0)); A.plant(kid, 6, (.8, -79.8, gz(.8, -79.8)), 270, 'panic_a', 'scream')
run(kid, .85, -80.4, .75, -95.2, 7.5, 30, 'scream', 2, over=lambda f: dict(la=(150, 25), ra=(150, 25), le=30, re=30, head=(-10, 0, 0)), h=.7)
for i, (fi, x0, y0, x1, y1) in enumerate([(1, -5, -66, -11.5, -50), (3, 6, -70, 12, -50), (6, 3.2, -62, -1.5, -47), (4, -9, -74, -13, -56)]):
    c = W.beach_folk(fi, f'run{i}'); run(c, x0, y0, x1, y1, 1, 29, 'scream', i, over=lambda f: dict(la=(150, 25), ra=(150, 25), le=30, re=30)); c.face(1, 'scream')
RN = B.empty('rainp')
[K.puddle(f'pd{k}', x, y, 0, R, k, gz) for k, (x, y, R) in enumerate([(-2.2, -77, .9), (2.0, -84, .8), (-1.6, -90, .7), (1.7, -72, 1.0), (3.6, -93, .9)])]
K.rain((0, 2.8, -1), (22, 54), 26, 460, f1=FRAMES, r0=.007, parent=RN)
key = W.T.key_light((0, -89, 1), (-.5, -1, .8), 11, 7, 1700, (1.0, .82, .62))
# ---- camera: one steady pull-back, low
cam = T.camera((0, -86, 2), (0, 0, 15), 22)
def path_c(f):
    t = (f - 1) / 28.0; u = .75 * t + .25 * T.ease(t); loc = Vector((.1, -86.2 - 20.0 * u, 2.0 + .5 * u)); p = rad(22.0 - 1.0 * u); return loc, loc + Vector((0, math.cos(p), math.sin(p))) * 50
for f in range(1, FRAMES + 2, 2): T.cam_key(cam, f, *path_c(f)); A.key_obj(RN, f, (0, path_c(f)[0].y, 0))
B.finish(); K.rain_linear()
for o in bpy.data.objects:
    if o.name.startswith(('hf', 'wf')): A.linear([o])
import time; t0 = time.time(); A.render_block(s, mode, KEYF, __file__); print('RT wall', round(time.time() - t0, 1), 'cpu', round(time.process_time(), 1))
