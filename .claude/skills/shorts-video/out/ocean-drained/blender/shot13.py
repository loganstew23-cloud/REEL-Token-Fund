"""SHOT 13 (48.15-51.32 s, F38): The ocean never drained. Something drank it.
Over our shoulders on a lookout rock: one slow tilt up from the lit town to the storm. drained@14 lightning: a huge dark shape. Something@26 two yellow eyes open.
drank@31 the clouds part: the sea giant leans over the canyon, cheeks full of the ocean.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deep as D, world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q4 as K
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 38; KEYF = dict(a=2, b=27, c=37)
s = K.lean(D.setup('storm', spp, pct)); rad = math.radians; K.sky_colors(s)
D.ground(y=(-160, 760)); D.walls(y=(-60, 1500)); D.town(); D.flora(170, x=(-190, 190), y=(-116, 240), clear=[(0, -124, 9)])
# ---- lookout rock we stand on
RX, RY, RZ = 0.0, -127.0, 14.0
K.pillar('look', RX, RY, RZ, 7.2, seed=3, corals=0, base=-3, flare=.5)
r = random.Random(5)
for x, y, kd, ci, sc in [(-3.5, -121.4, 'branch', 0, .9), (-4.0, -123.0, 'tubes', 3, .9), (3.6, -121.4, 'fan', 1, .85), (3.9, -123.0, 'anemone', 4, 1.0), (2.7, -120.8, 'brain', 2, .5), (-2.4, -120.7, 'table', 6, .45), (.75, -120.9, 'star', 3, .6), (-.75, -123.6, 'star', 1, .34), (1.9, -122.9, 'clam', 5, .24), (.35, -124.4, 'star', 3, .30), (-1.75, -124.2, 'anemone', 0, .36), (2.05, -124.3, 'branch', 4, .34), (-2.35, -123.6, 'fan', 3, .5), (2.5, -123.5, 'tubes', 0, .42), (1.05, -124.9, 'brain', 6, .16), (-.95, -125.0, 'tubes', 7, .17), (.25, -125.3, 'clam', 1, .11), (-.35, -125.45, 'star', 0, .13), (.85, -125.7, 'star', 4, .14), (-.75, -125.9, 'brain', 3, .07), (.15, -126.1, 'star', 6, .10), (.55, -125.0, 'branch', 1, .13)]: W.put(W.coral_mesh(kd, ci), (x, y, RZ - .02 - (.11 * sc if kd == 'clam' else 0)), (0, 0, r.uniform(0, 6)), sc)
for x, y, sc, k in [(-2.6, -124.9, .5, 1), (2.45, -125.0, .45, 4), (-3.0, -122.4, .6, 2), (3.0, -122.5, .5, 0)]: W.put(W.rock_mesh(k), (x, y, RZ), (0, 0, k), sc)
for k, (x, y, R) in enumerate([(-.45, -124.55, .42), (1.25, -123.4, .40), (-2.1, -122.6, .42), (.45, -121.6, .3)]): K.puddle(f'pud{k}', x, y, 0, R, k, lambda q, w: RZ - .02 * W.sm(3.4, 6.8, math.hypot(q - RX, w - RY)), .012)
# ---- cast on the rock
P = {}
def act(c, x, y, keys, faces):
    for f, p, rz, ov in keys: A.plant(c, f, (x, y, RZ), rz, p, None, **ov)
    for f, e in faces: c.face(f, e)
T.anim_setup(FRAMES)
m = W.me(); act(m, -1.12, -121.9, [(1, 'stand', 150, dict(head=(0, -16, 0))), (9, 'stand', 158, dict(head=(-14, 0, 0))), (13, 'stand', 160, dict(head=(-16, 6, 0))), (15, 'scream', 166, dict(body=(-10, 0, 0), le=60, re=60, la=(70, 40), ra=(70, 40), head=(-18, 0, 0))), (20, 'stand', 170, dict(la=(12, 26), ra=(12, 26), le=30, re=30, head=(-26, 0, 0))), (26, 'stand', 172, dict(la=(12, 26), ra=(12, 26), le=30, re=30, head=(-30, 0, 0))), (29, 'point', 176, dict(ra=(128, 4), head=(-32, 0, 0), body=(-6, 0, 0))), (32, 'point', 176, dict(ra=(138, 4), head=(-36, 0, 0), body=(-9, 0, 0))), (35, 'point', 172, dict(ra=(136, 6), head=(-34, 0, 4), body=(-9, 0, 0), la=(30, 30), le=60)), (38, 'point', 172, dict(ra=(138, 5), head=(-36, 0, 4), body=(-10, 0, 0), la=(30, 30), le=60))], [(1, 'worried'), (15, 'scream')])
k = W.beach_folk(2, 'kid'); act(k, -.28, -122.2, [(1, 'stand', 200, dict(head=(-4, 20, 0))), (12, 'stand', 196, dict(head=(-16, 0, 0))), (15, 'duck', 190, dict(la=(120, 20), ra=(120, 20), le=110, re=110, head=(-10, 0, 0))), (21, 'stand', 188, dict(head=(-24, 0, 0), la=(20, 10), ra=(20, 10), le=60, re=60)), (30, 'stand', 176, dict(head=(-30, 0, 0))), (32, 'scream', 170, dict(head=(-26, 0, 0))), (38, 'scream', 168, dict(head=(-30, 0, 6)))], [(1, 'open'), (15, 'scream')])
g = W.beach_folk(1, 'lady'); act(g, 1.62, -121.7, [(1, 'stand', 176, dict(ra=(40, 10), re=95, head=(-6, -10, 0))), (13, 'stand', 178, dict(ra=(40, 10), re=95, head=(-14, 0, 0))), (15, 'stand', 184, dict(ra=(34, 16), re=100, la=(60, 30), le=70, head=(-10, 0, 0), body=(-7, 0, 0))), (28, 'stand', 184, dict(ra=(38, 12), re=95, la=(20, 20), le=40, head=(-26, 0, 0))), (32, 'stand', 186, dict(ra=(38, 12), re=95, la=(150, 10), le=120, head=(-28, 0, 0), body=(-8, 0, 0))), (38, 'stand', 186, dict(ra=(38, 12), re=95, la=(150, 10), le=120, head=(-30, 0, 0), body=(-9, 0, 0)))], [(1, 'worried')])
u = W.umbrella('umb', (0, 0, 0), '#ff4b6e', s=.62); u.parent = g.root; u.location = (-.62, -.42, .82)
# ---- the giant
G = K.giant(690, (0, 600, -6), 1.42); E = K.E
A.key_obj(E['lure'], 1, scale=1)
def gp(f, **o): G.pose(**{**dict(la=(34, 12), ra=(34, 12), le=26, re=26, body=(13, 0, 0), ll=(13, 5), rl=(13, 5), head=(20, 0, 0)), **o}); G.key(f)
gp(1); gp(26, head=(16, 0, 0)); gp(33, body=(17, 0, 0), ll=(17, 5), rl=(17, 5), head=(24, 0, 0), la=(40, 10), ra=(40, 10)); gp(38, body=(18, 0, 0), ll=(18, 5), rl=(18, 5), head=(25, 0, 5), la=(41, 10), ra=(41, 10)); G.face(1, 'flat')
for o in G.faces['flat'].children: o.hide_render = True
K.key_scale(E['eye'], [(1, (1, 1, .001)), (25, (1, 1, .001)), (27, (1.08, 1, 1.18)), (29, 1), (38, 1)])
K.key_scale(D.H['cheeks'], [(1, 1.18), (28, 1.18), (32, 1.32), (35, 1.24), (38, 1.30)])
# ---- storm light: dark -> flash with a dark shape -> eyes -> full reveal
K.key_value('Flash', [(1, 0), (13.0, 0), (13.5, .75), (14.5, .25), (15.0, .85), (17.5, .05), (19, 0), (29.5, 0), (30, .7), (31, .2), (31.5, .75), (34, .22), (38, .20)])
K.key_sky(s, [(1, .62), (13.0, .62), (13.5, 1.7), (14.5, 1.0), (15.0, 1.75), (17.5, .75), (19, .62), (29.5, .62), (30, 1.6), (31, .9), (31.5, 1.6), (34, 1.0), (38, 1.0)])
K.key_value('Veil', [(1, .985), (29.5, .95), (30, .35), (31, .55), (31.5, .15), (33, 0), (38, 0)]); K.key_value('VeilEye', [(1, .97), (25, .9), (25.5, 0), (38, 0)])
K.sun_dir('gkey', (.45, 1, -.35), 4.8, (.72, 1.0, .95), 8, E['parts']); K.sun_dir('grim', (-.55, -1, -.55), 8.0, (.80, .62, 1.0), 6, E['parts']); K.sun_dir('gup', (0, 1, .9), .9, (1.0, .62, .34), 20, E['parts'])
fl = K.sun_dir('fl', (.2, 1, -.7), 0, (.80, .84, 1.0), 6); K.key_energy(fl, [(1, 0), (13.0, 0), (13.5, 2.2), (14.5, .6), (15.0, 2.4), (18, 0), (29.5, 0), (30, 2.0), (31, .6), (31.5, 2.0), (34, .7), (38, .7)])
# ---- clouds: a bank in front that parts, collars round the shoulders, a ceiling
pk = K.storm_mat('StormP', '#5a2a86', '#e08ae0', .21)
def cl(n, loc, size, seed, to=None, f0=28, f1=35, k=11):
    e = K.storm_cloud(n, loc, size, seed, k, pk if n in ('c4', 'c5', 'd2', 'd3', 'd7', 'd8', 'd9') else None); d = Vector((8 if loc[0] >= 0 else -8, 0, 0)); A.key_obj(e, 1, loc=loc)
    if to: A.key_obj(e, f0, loc=Vector(loc) + d * .6); A.key_obj(e, f1, loc=to)
    A.key_obj(e, FRAMES + 1, loc=Vector(to or loc) + d); return e
cl('c1', (-95, 300, 330), 120, 1, (-330, 330, 330)); cl('c2', (95, 290, 350), 125, 2, (330, 320, 350)); cl('c3', (0, 330, 405), 125, 3, (-440, 430, 640)); cl('c4', (40, 320, 200), 110, 4, (290, 330, 190)); cl('c5', (-150, 330, 190), 95, 5, (-280, 340, 170))
for i, (x, y, z, sz) in enumerate([(-350, 700, 560, 130), (350, 700, 550, 130), (-250, 720, 720, 150), (270, 720, 740, 150), (0, 860, 860, 210), (-300, 800, 1130, 170), (310, 800, 1180, 170), (30, 900, 1420, 190), (-200, 470, 60, 60), (190, 470, 60, 60), (0, 440, 45, 50)]): cl(f'd{i}', (x, y, z), sz, 20 + i)
b1 = K.bolt('b1', (-150, 400, 520), (-105, 380, 10), 3.0, 1); K.flicker(b1, [(13.5, 14.5), (15, 17)]); b2 = K.bolt('b2', (215, 430, 620), (150, 400, 10), 3.2, 4); K.flicker(b2, [(15, 16.5), (30, 31), (31.5, 33)]); b3 = K.bolt('b3', (-270, 640, 1060), (-215, 500, 60), 4.2, 7); K.flicker(b3, [(31.5, 33.5)])
K.rain((0, -126.0, RZ - 3), (24, 46), 24, 520, f1=FRAMES, near=2.6, r0=.007)
W.T.key_light((0, -121, RZ + 1), (-.5, -1, .8), 9, 5, 900, (1.0, .80, .58))
# ---- camera: one slow tilt up with a slight drift forward
cam = T.camera((0, -127, 15), (0, 0, 15), 22)
def path(f):
    t = T.ease(min(1, max(0, (f - 2) / 23.0))); p = rad(8.0 + 14.5 * t + 1.0 * (f / 38)); loc = Vector((.15, -128.0 + .5 * f / 38, RZ + 1.42)); return loc, loc + Vector((0, math.cos(p), math.sin(p))) * 50
for f in range(1, FRAMES + 2, 2): T.cam_key(cam, f, *path(f))
B.finish(); K.rain_linear()
if os.environ.get('DBG'):
    s.frame_set(37); bpy.context.view_layer.update(); print('SHIP', E['ship'].matrix_world.translation, K.ndc(cam, E['ship'].matrix_world.translation), [K.ndc(cam, o.matrix_world.translation) for o in (G.sh['L'], G.sh['R'], G.el['R'], G.head)], [K.ndc(cam, E['ship'].matrix_world @ Vector((0, y, 8))) for y in (-75, 75)]); sys.exit()
import time; t0 = time.time(); A.render_block(s, mode, KEYF, __file__); print('RT wall', round(time.time() - t0, 1), 'cpu', round(time.process_time(), 1))
