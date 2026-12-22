"""SHOT 13 (46.36-49.36 s, F36): Earth wasn't blowing up. It was running away.
Space chase: Earth roars in from the right on its volcano engines, past the big cratered Moon, over the ringed planet, engines boost @26, and it gets small in the upper left.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame>[,<frame>...] [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, space as S, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 36; KEYF = dict(a=6, b=17, c=30); rad = math.radians
s = S.setup('space', spp, pct); T.anim_setup(F); R = 100.0; S.stars(3400, 9000, (4, 13)); Q.better_cones(); e = S.earth(R, 62); Q.earth_detail()
# ---- flight path of the Earth: x, y, z keys, engines always point back along the path
EK = [(1, 400, 330, -120), (9, 205, 30, -50), (17, -10, -110, 5), (24, -205, 40, 66), (30, -400, 370, 175), (35, -560, 830, 315), (40, -740, 1420, 480)]
E = lambda f: Vector([Q.track([(k[0], k[i]) for k in EK], f) for i in (1, 2, 3)])
pr = None
for f in range(1, F + 3, 2):
    v = (E(f + .5) - E(f - .5) if f > 1 else E(2) - E(1)).normalized(); q = v.lerp(Vector((-1, 0, 0)), .35).normalized(); eu = (-q).to_track_quat('X', 'Z').to_euler('XYZ', pr) if pr else (-q).to_track_quat('X', 'Z').to_euler('XYZ'); pr = eu
    e['root'].location = E(f); e['root'].rotation_euler = eu; [e['root'].keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler')]; A.key_obj(e['spin'], f, rot=(18 + 1.5 * f, 0, 0))
Q.fire(e, -9, -6, F, .95, 1.6, 24); Q.fire_tail(e, F, 5.5, 24, lambda f: 1 + .55 * T.ease((f - 21) / 7))
W.light('TailGlow', (R * 2.4, 0, 0), 2.4e7, '#ff8a3d', 60, e['root'])
# ---- the Moon (near, slowly turning) and the ringed planet with rocks close to the lens
mo = S.moon((196, -330, -120), 52); [A.key_obj(mo, f, rot=(8, 0, r_)) for f, r_ in ((1, 0), (F + 2, 26))]
rg = S.ringed((-455, 470, -215), 118, (22, 20)); [A.key_obj(c, f, rot=(0, 0, z)) for c in rg.children if c.name.startswith('Gas') for f, z in ((1, 0), (F + 2, 14))]
[setattr(c, 'visible_shadow', False) for c in rg.children if c.name.startswith('rg')]
r = random.Random(6)
for k in range(46):
    x = r.uniform(-330, -70); o = W.put(W.K.rock_mesh(k % 6), (x, -330 + r.uniform(-90, 120), -92 + x * .06 + r.gauss(0, 9)), (k, k * 2, 0), r.uniform(1.2, 6.5) * (1 if k % 9 else 1.9), None, f'nr{k}'); p = Vector(o.location); [A.key_obj(o, f, p + Vector((u * 14, 0, 0)), (k * 50 + u * 70, k * 90 + u * 50, 0)) for f, u in ((1, 0), (F + 2, 1))]
Q.dust(70, (-900, 500), (-420, 300), (-260, 330), F, lambda f: 5 + 9 * T.ease((f - 18) / 8), (.5, 1.3), lambda f: 6 + 16 * T.ease((f - 18) / 8))
cam = T.camera((0, -620, 30), (0, 0, 0), 27)
def path(f):
    loc = Vector((Q.lerp(40, -70, T.ease(f / F)), -640, Q.lerp(24, 46, T.ease(f / F)))); p = E(f); d = (p - loc).length; rt = (p - loc).cross(Vector((0, 0, 1))).normalized(); sx, sy = Q.track([(1, .10), (17, -.22), (30, -.30), (38, -.34)], f), Q.track([(1, .02), (17, .06), (30, .28), (38, .40)], f); return loc, p - rt * sx * d * .375 - Vector((0, 0, 1)) * sy * d * .667, 27
for f in range(1, F + 3, 2): loc, tg, le = path(f); T.cam_key(cam, f, loc, tg, lens=le)
W.finish()
for q in mode.split(','): A.render_block(s, q, KEYF, __file__)
