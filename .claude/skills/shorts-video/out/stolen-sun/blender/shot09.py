"""SHOT 09 (F85): Inside,@4 it was full@19 of stolen@25 sky,@30 stars@42 in jars,@50 a rainbow@64 rolled@72 up like a rug,@80
THE wonder shot. The camera glides backwards down the hall of stolen sky, ahead of me, so new treasures keep coming in past the lens. I walk in small, turning and looking up;
@42-54 I put my hand on a giant jar and the stars swim to it; then I run to the rolled-up rainbow, touch it @73, its loose end uncurls and lights me with colours.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q3 as Q
W, T, B, BT, A, Vector = Q.W, Q.T, Q.B, Q.BT, Q.A, Q.Vector
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 85; KEYF = dict(a=20, b=50, c=82); rad = math.radians
s = Q.start(spp, pct, F, azim=150, elev=48, e=1.3); Q.hall(-5, 2, F, gaps={(-1, 1)}); Q.gate()
# ---- camera: one steady backward glide, me in front of it
CP = ((-1, .5, 7.0, 1.75), (20, .55, 10.8, 1.8), (42, .9, 15.4, 1.9), (55, 1.15, 18.3, 2.05), (70, 1.3, 22.2, 2.2), (85, 1.2, 25.3, 2.3), (90, 1.2, 26.2, 2.35))
def cr(f):
    k = max(0, min(len(CP) - 2, sum(f >= p[0] for p in CP) - 1)); q = [CP[max(0, min(len(CP) - 1, k + j))] for j in (-1, 0, 1, 2)]; h = q[2][0] - q[1][0]; t = (f - q[1][0]) / h; out = []
    for i in (1, 2, 3): m0 = (q[2][i] - q[0][i]) / max(1, q[2][0] - q[0][0]) * h; m1 = (q[3][i] - q[1][i]) / max(1, q[3][0] - q[1][0]) * h; out.append((2*t**3-3*t*t+1) * q[1][i] + (t**3-2*t*t+t) * m0 + (3*t*t-2*t**3) * q[2][i] + (t**3-t*t) * m1)
    return Vector(out)
def path(f): p = cr(f); y = rad(3 + 10 * W.sm(14, 46, f)); return p, p + Vector((-math.sin(y), -math.cos(y), .17 + .02 * W.sm(50, 85, f))) * 10, 20
# ---- treasures on the floor beside the carpet (they come in past the lens one after the other)
JR, JH = 1.7, 5.4; J = Vector((-1.75, 12.45, .05)); jr = Q.jar(J, JR, JH); HP = Vector((-.24, -1.0, 1.30)); Q.jar_stars(jr, JR, JH, 18, F, (.22, .36), 3, (HP, 42, 56, 9, .2))
Q.aurora_rail((5.3, -3.5, 0), F, 7.0, 5.6); Q.cloud_leash((-3.9, 2.6, 0), F, 1.0, 180); Q.jar_far((4.7, 7.6, 0), .82, 5, F); Q.jar_far((-5.2, -4.5, 0), 1.0, 2, F); Q.jar_far((5.6, 17.5, 0), .95, 4, F); Q.bolt_bottle((4.0, 13.2, 0), .62, F, 20); Q.moon((-5.6, 6.6, 0), 1.5, 1, 0, 200)
Q.planet((4.2, 21.6, 0), 1.25, 4, F); Q.planet((-4.6, -11, 0), 1.7, 0, F); Q.scrolls((6.2, 11.0, 0), 2); Q.block((-5.0, 9.2, 0), 1.7, 1, 25); Q.block((5.9, -10.5, 0), 2.3, 0, -20); Q.block((5.7, -10.2, 2.3), 1.7, 2, 15)
for x, y, z, c, sd in ((4.6, 12, 11.2, 0, 1), (-4.7, 0, 10.4, 1, -1), (4.9, -12, 10.8, 2, 1), (-4.8, -24, 10.6, 0, -1), (4.8, 24, 11.6, 1, 1), (-5.0, 24, 11.0, 2, -1)): Q.comet((x, y, z), F, c, .95, sd)
Q.zap(F); Q.dust(F, (-6, 6, -14, 25, .4, 14), 260, 3, lambda q: any((q - cr(f)).length < 2.6 for f in range(1, 86, 6)))
# ---- the rainbow, rolled up like a rug: loose end across the carpet
R = Q.Rainbow((-4.70, 17.3, 0), 216.87)
for f, u in ((1, 0), (73, 0), (75, .10), (78, .55), (81, .90), (83, .84), (86, .88)): R.uncurl(f, u)
for f, v in ((1, 1), (72, 1), (75, 1.45), (79, 1.25), (86, 1.35)): R.shine(f, v)
# ---- me
m = W.me(); U = m.U; Z = .05
hd = {1: (-6, 0, 0), 7: (-22, 34, 4), 13: (-26, 40, 5), 19: (-30, 6, 0), 25: (-26, -36, -5), 31: (-16, -40, -4), 37: (-8, -8, 0)}
def H_(f): ks = sorted(hd); k = max(0, sum(f >= q for q in ks) - 1); p, q = ks[k], ks[min(k + 1, len(ks) - 1)]; t = W.sm(0, 1, (f - p) / max(1, q - p)); return tuple(x + (y - x) * t for x, y in zip(hd[p], hd[q]))
A.walk(m, 1, 37, (.35, 1.4, Z), (-1.36, 10.05, Z), period=6, rot_z=171, over=lambda f: dict(head=H_(f), body=(1, 0, 0), la=(-34 * [1, 0, -1, 0][((f - 1)) % 4], 10 + 16 * W.sm(6, 12, f) * W.sm(34, 28, f))), sw=34, kn=48)
JS = (-1.36, 10.12, Z)
def P(f, ex=None, loc=JS, rz=178, **k): A.plant(m, f, loc, rz, 'stand', ex, Z, **k)
P(40, 'open', rz=174, la=(40, 6), le=40, ra=(4, 10), re=14, head=(-10, 6, 0)); P(43, 'open', la=(92, 2), le=2, ra=(6, 14), re=18, head=(-14, 6, 0), body=(5, 0, 0)); P(46, None, la=(93, 2), le=0, ra=(10, 16), re=24, head=(-10, 8, 2), body=(6, 0, 0)); P(50, 'grin', la=(94, 2), le=0, ra=(60, 16), re=60, head=(-8, 4, 4), body=(6, 0, 0)); P(53, None, la=(92, 2), le=0, ra=(92, 6), re=4, head=(-10, -2, -4), body=(6, 0, 0)); P(55, 'grin', la=(50, 10), le=30, ra=(50, 10), re=30, head=(-4, -30, 0), rz=192)
RS = (-.62, 18.15, Z)
B.run(m, 57, 63, (-.8, 10.7, Z), (1.15, 14.2, Z), period=4, rot_z=162, expr='grin'); B.run(m, 64, 69, (1.12, 14.8, Z), (-.35, 17.75, Z), period=4, rot_z=200, expr='open')
P(71, 'open', RS, 205, la=(30, 60), le=20, ra=(8, 20), re=20, head=(-14, 30, 0)); P(73, None, RS, 204, la=(14, 88), le=0, ra=(6, 16), re=20, head=(-20, 34, 0)); P(75, 'shock', RS, 200, la=(10, 90), le=0, ra=(30, 40), re=40, head=(-22, 20, 0), body=(-5, 0, 0)); P(78, None, RS, 192, la=(10, 90), le=0, ra=(50, 60), re=30, head=(-18, -26, 0), body=(-4, -6, 0)); P(82, 'grin', RS, 190, la=(10, 92), le=0, ra=(60, 84), re=16, head=(-16, -10, 5), body=(-4, 0, 3)); P(87, None, RS, 190, la=(10, 92), le=0, ra=(64, 90), re=12, head=(-19, -12, 6), body=(-4, 0, 3))
# ---- lights: a soft warm key in front of me, treasure colours round me
k = W.light('KeyMe', (0, 0, 0), 190, '#ffdcb0', .9)
for f in range(-1, F + 4, 6): p = cr(f); k.location = (p.x + 1.6, p.y - 1.2, p.z + 1.9); k.keyframe_insert('location', frame=f); k.data.energy = 190 + 170 * W.sm(56, 80, f); k.data.keyframe_insert('energy', frame=f)
W.light('JarL', tuple(J + Vector((0, 0, 2.6))), 260, '#ffd68a', .8); W.light('AurL', (3.4, -3.5, 3.2), 420, '#4dffc0', 1.5); W.light('ComL', (3.4, 11.5, 9.5), 300, '#7fc8ff', .8)
L = W.light('RainL', (.6, 16.2, 1.6), 1, '#ff9ad8', .8); L2 = W.light('RainL2', (-1.2, 20.4, 5.6), 1, '#9fe0ff', 1.0)
for q, v in ((L, 260), (L2, 420)):
    for f, x in ((1, .4), (72, .4), (75, 1.3), (79, 1.0), (86, 1.1)): q.data.energy = v * x; q.data.keyframe_insert('energy', frame=f)
cam = T.camera(*path(1)[:2], 20)
for f in range(-1, F + 4, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
