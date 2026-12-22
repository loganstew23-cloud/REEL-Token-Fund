"""SHOT 01 (0-3.41 s, F41): If someone@4 stole@10 the sun,@16 how@26 would you steal@31 it back?@36
HOOK: sunny seaside noon. A hand as big as a hill reaches out of the clouds, takes the Sun like a light bulb (grip @10, two twists, pop @17) and lifts it away; the light drains out of the town, windows come on, northern lights appear, I turn to the lens.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 41; KEYF = dict(a=6, b=17, c=39); rad = math.radians; gz = W.gz
s = W.setup('town', spp, pct); T.anim_setup(F); W.town(F, umbrellas=30); W.no_umbrella(-36, 9.4, 9.5); W.no_umbrella(-29, 8, 5)
# ---- camera: one slow push along the beach, a little rise
CAM0, CAM1 = Vector((-44.6, 9.2, 3.55)), Vector((-42.9, 9.35, 3.75))
def path(f): t = T.ease((f - 1) / (F - 1)) * .6 + (f - 1) / (F - 1) * .4; return CAM0.lerp(CAM1, t), Vector((60, 5.0 + 1.0 * t, 35 + 3 * t)), 25
# ---- Sun + hand
su = W.sun(cam_loc=CAM0); h = W.hand('Thief', W.SUN_R); S0 = W.SUN; RZ = -62
for f, dz, dx, g, rz in ((1, 190, 26, 0, -8), (5, 92, 10, 0, -4), (8.5, 8, 0, .45, 0), (10.5, 0, 0, 1, 0), (12.5, 0, 0, 1.02, 24), (13.2, 0, 0, 1.0, 24), (15.5, 0, 0, 1.02, -12), (17, 12, 0, 1, 8), (20, 66, 4, 1, 10), (26, 270, 14, 1, 6), (33, 640, 30, 1, 2), (42, 900, 40, 1, 0)):
    p = S0 + Vector((0, -dx, dz)); h.at(f, p, RZ + rz); h.grip(f, g)
    if f >= 10: su.location = p; su.keyframe_insert('location', frame=f); su.rotation_euler = (0, 0, rad(rz)); W.H['sunball'].rotation_euler = (0, 0, rad(rz)); W.H['sunball'].keyframe_insert('rotation_euler', frame=f); su.rotation_euler = (0, 0, 0)
    else: su.location = S0; su.keyframe_insert('location', frame=f)
for f, v in ((1, 1), (15.8, 1), (16.4, .45), (17, 1.05), (17.8, .55), (18.6, .95), (34, .9)): W.key_power(f, v)
# ---- the light goes: flicker at the pop, then it drains
for f, n in ((1, 0), (15.8, 0), (16.4, .30), (17, .04), (17.8, .34), (18.6, .16), (21, .34), (26, .74), (31, .96), (34, 1), (43, 1)): W.state(f, night=n)
for f, l in ((1, 0), (21, 0), (36, 1), (43, 1)): W.state(f, lit=l)
for f, l in ((1, 0), (27, 0), (43, .55)): W.state(f, frost=l)
W.aurora(F)
# clouds the arm comes out of + a few round the sky
for k, (x, y, z, sz) in enumerate(((600, -60, 610, 150), (560, 60, 640, 130), (700, -190, 640, 150), (520, -130, 690, 120), (900, 230, 420, 120), (980, -420, 330, 130), (760, 380, 300, 90), (1200, 60, 300, 110))): B.cloud(f'cl{k}', (x, y, z), sz, 40 + k, 14)
# ---- me with an ice cream, then the crowd
m = W.me(scarf_=False, lamp=False); MX, MY = -38.6, 9.5; g0 = gz(MX, MY)
cone = B.empty('cone'); T.cyl('cn', .012, .055, .17, (0, 0, -.02), B.mat('Cone', '#e0a050', .8), seg=14).parent = cone; ice = [T.sphere(f'ic{k}', .068 - .008 * k, (0, 0, .10 + .085 * k), B.mat(f'IceCr{k}', c, .5), seg=16, ring=10) for k, c in enumerate(('#ff8fc0', '#8ff0d0'))]; [setattr(o, 'parent', cone) for o in ice]; BT.hold(m, cone, 'R', (0, -.10, -1.0 * m.U - .02), (rad(-95), 0, 0))
def P(f, rz, ex=None, **k): A.plant(m, f, (MX, MY, g0), rz, 'stand', ex, None, **k)
P(1, 84, 'smile', ra=(78, 10), re=52, la=(4, 10), le=10, head=(-14, 0, 0)); P(9, 84, 'open', ra=(74, 10), re=48, la=(6, 12), le=14, head=(-24, 0, 0), body=(-3, 0, 0)); P(17, 82, 'shock', ra=(58, 14), re=40, la=(30, 24), le=40, head=(-28, 0, 0), body=(-7, 0, 0))
P(24, 82, None, ra=(50, 16), re=36, la=(38, 26), le=46, head=(-34, 0, 0), body=(-8, 0, 0)); P(29, 60, 'open', ra=(56, 14), re=46, la=(18, 16), le=20, head=(-14, -20, 0)); P(34, 2, None, ra=(62, 12), re=56, la=(6, 12), le=16, head=(-2, -48, 0)); P(37, -14, 'flat', ra=(62, 12), re=56, la=(30, 38), le=62, head=(0, -44, 6)); P(42, -14, None, ra=(62, 12), re=56, la=(34, 42), le=72, head=(-2, -46, 6))
r = random.Random(5); sp = []
while len(sp) < 62:
    x, y = r.uniform(-34, 26), r.uniform(-3, 23)
    if math.hypot(x - MX, y - MY) < 3.2 or abs(y - (9.6 - (x + 45) * .03)) < 2.0 and x < -24 or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 2.4 for q in sp) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 1.7 for q in W.K.H['umb']) or abs(x + 15) < 3 and y < 13: continue
    sp.append((x, y, gz(x, y), 90 + r.uniform(-35, 35)))
sp += [(r.uniform(-34, 90), r.uniform(27.2, 28.0), 4.05, 90 + r.uniform(-50, 30)) for _ in range(24)]; W.K.crowd(sp, 3)
for k, (x, y, i, po) in enumerate(((-35.2, 11.6, 2, 'point'), (-34.0, 6.9, 1, 'scream'), (-31.0, 12.4, 5, 'facepalm'), (-31.0, 7.4, 7, 'point'))):
    c = W.folk(i, f'hf{k}'); q = gz(x, y); rz = 90 + (-14, 12, -20, 10)[k]; c.at(1, (x, y, q), rz, 'idle', 'smile'); c.at(8 + k, (x, y, q), rz, 'idle', 'open'); c.at(12 + k, (x, y, q), rz, po, 'shock'); c.at(26, (x, y, q), rz, po, None, head=(-16, 10, 0)); c.at(33 + k, (x, y, q), rz + 14, ('scream', 'panic_a', 'shrug', 'scream')[k], 'scream'); c.at(42, (x, y, q), rz + 14, ('scream', 'panic_b', 'shrug', 'scream')[k], None)
W.warm_lights([(-33, 14.5, 5.2), (-24, 3, 5), (-12, 15, 5.5), (6, 8, 6)], 25, 44, 700); W.light('FaceL', (-41.6, 8.0, 4.0), 1, '#ffd9a8', .5); L = bpy.data.objects['FaceL'].data
for f, v in ((1, 6), (24, 6), (34, 38), (43, 38)): L.energy = v; L.keyframe_insert('energy', frame=f)
W.K.H['wheel'].rotation_euler = (0, 0, 0)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
