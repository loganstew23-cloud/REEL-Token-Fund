"""SHOT 15 (F51): The@3 other@5 one@7 fits@9 me@12 fine.@14 Now@25 she@27 needs@29 somewhere@32 to@35 put@37 the@39 town.@40
In the toy box: I stand snug in my slot, Biscuit in his next to me. I wriggle my sock foot, nod, thumbs up. The camera glides back out through the glass: behind the box she lifts our whole street like a toy, looks left, looks right: where to put it? The first lost things slide off and fall toward us (loops into shot 1).
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B, blocky_act as A, kit_q6 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=14, b=30, c=49); sm = W.sm
s = Q.setup(spp, pct); T.anim_setup(F); Q.lights()
Q.hilltop(ledge=13.5, keep=lambda x, y: abs(x) > 2.6 and y < 7.6); g = Q.girl(); bx = Q.box((0, 9, 0)); Q.halo((0, 400, 330), 260, .9)
for k, (x, y, z, sz) in enumerate(((-33, 40, 22, 13), (34, 42, 24, 13), (-70, 95, 34, 18), (68, 100, 30, 18), (-34, 130, 42, 17), (40, 140, 46, 18), (-120, 190, 58, 30), (125, 200, 60, 30))):
    e = Q.cloud((x, y, z), sz, k); d = (1 if x < 0 else -1) * .03 * sz
    for f in (-2, F + 6): e.location.x = x - d * f / 40; e.keyframe_insert('location', frame=f)
# the street on her hands: st(f) = where it is; hands follow it
SC = .34; street, loose = Q.street(SC); Q.thumbs(g)
swing = lambda f: -sm(25, 32, f) + 2 * sm(34, 41, f) - 1 * sm(44, 50, f)                 # looks left, right, back to us
def st(f):
    u = sm(14, 29, f); w = swing(f); return Matrix.Translation((1.6 * w, 22.5 - 1.5 * u, 11 + 9.2 * u + .25 * math.sin(f * .35))) @ Euler((math.radians(4 + 15 * u), math.radians(2.5 * w), math.radians(-5 * w))).to_matrix().to_4x4()
for f in range(-1, F + 5):
    m_ = st(f); street.location = m_.translation; street.rotation_euler = m_.to_euler('XYZ', street.rotation_euler); street.keyframe_insert('location', frame=f); street.keyframe_insert('rotation_euler', frame=f)
for f in [1] + list(range(5, F + 5, 2)):
    m_ = st(f); w = swing(f); L, R = (m_ @ Vector((q * 11.6, -4.2, -6.2)) for q in (1, -1))
    ms = Q.hands_to(g, f, L, R, 31.5, 2.5, 6, (10 + 5 * sm(38, 48, f), -20 * w, 9 * sm(42, 49, f)), bend=70)
    if max(ms) > .3: print('miss', f, ms)
g.face(1, 'smile'); g.face(25, 'open'); g.set_face('flat', 'eyes', 'brow_smirk', f=36); g.gaze(1, 0, -.5); g.gaze(24, 0, -.3); g.gaze(27, .55, .0); g.gaze(33, .55, .0); g.gaze(35.5, -.7, .0); g.gaze(42, -.7, .0); g.gaze(45, 0, -.8)
# the first lost things slide off the front edge and fall toward the lens
r = random.Random(11)
for k in range(58):
    kd = r.choice(['sock', 'sock', 'shoe', 'teddy', 'ball', 'umbrella', 'case', 'duck', 'cap', 'boot', 'book', 'guitar', 'bike', 'hat', 'glove']); q = W.item(kd, (0, 0, 0), (0, 0, 0), 1.6 * W.ENL.get(kd, 1), r.randrange(9)); q.rotation_mode = 'XYZ'
    f0 = 31 + 18.5 * (k / 58) + r.uniform(0, 2); lo = Vector((r.choice((-1, 1)) * r.uniform(2.8, 9.5), -10.5 * SC, .35)); sp = [r.uniform(-.5, .5) for _ in range(3)]; a0 = r.uniform(0, 6); v = Vector((r.uniform(-.12, .12), -r.uniform(.8, 1.3), r.uniform(-.05, .06)))
    for f in range(-1, F + 5):
        t = max(0, f - f0); p = st(min(f, f0)) @ (lo - Vector((0, -2.2 * (1 - sm(f0 - 5, f0, f)), 0))) + v * t + Vector((0, 0, -.15 * t * t))
        q.location = p; q.rotation_euler = (sp[0] * t, sp[1] * t, a0 + sp[2] * t); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
# me and Biscuit in our slots
m = W.me(); mx, mz = bx['me']; P = lambda f: (mx, 9 + .70, mz + .06 * (1 - sm(1, 3.5, f)))
legs = dict(ll=(0, 7), rl=(0, 7)); base = dict(la=(0, 24), ra=(0, 24), le=6, re=6, **legs); th = B.rbox('thumb', (.32 * m.U, .66 * m.U, .34 * m.U), (0, -.70 * m.U, -.90 * m.U), B.mat('skin#a86a44', '#a86a44'), m.el['R'], .10 * m.U)
for f, sc in ((1, .01), (9.5, .01), (11.5, 1), (F + 4, 1)): th.scale = (sc,) * 3; th.keyframe_insert('scale', frame=f)
for f, wig in ((1, 0), (3.5, 0), (5, 1), (6.5, -1), (8, 1), (9.5, 0)):
    A.plant(m, f, P(f), 0, 'stand', None, ground=P(f)[2], head=(8 * sm(3, 5, f) * sm(10, 8, f), 9 * sm(2, 5, f), 0), **dict(base)); m.kn['L'].rotation_euler = (0, math.radians(12 * wig), math.radians(16 * wig)); m.kn['L'].keyframe_insert('rotation_euler', frame=f)
for f, k, nod in ((12.5, 1.06, -4), (14, 1, 10), (16, 1, -3), (18, 1, 5), (22, 1, 0)): A.plant(m, f, P(f), 0, 'stand', None, ground=mz, head=(nod, 0, 0), la=(0, 24), le=6, ra=(16 * k, 8), re=122 * k, **legs)
for f, up in ((26, 0), (30, 1), (40, 1), (56, 1)): A.plant(m, f, P(f), 0, 'stand', None, ground=mz, head=(-16 * up, 6 * up, 0), la=(0, 24), le=6, ra=(16 - 16 * up, 8 + 16 * up), re=122 - 114 * up, **legs)
for f, sc in ((26, 1), (29, .01)): th.scale = (sc,) * 3; th.keyframe_insert('scale', frame=f)
m.face(1, 'smile'); m.face(12, 'grin'); m.face(27, 'smile'); m.gaze(1, .7, -.6); m.gaze(8, .7, -.4); m.gaze(11, 0, 0); m.gaze(25, 0, 0); m.gaze(28, .1, .9)
d = W.Dog('biscuit', (0, 0, 0), -90); dl = (bx['dog'][0], 9 + .85, bx['dog'][1])
for f, h, j in ((1, (0, 40, 0), 6), (5, (2, 62, 6), 14), (12, (0, 66, -8), 16), (18, (4, 62, 6), 14), (24, (0, 58, 0), 8), (29, (22, 50, 6), 14), (56, (24, 48, -4), 14)): d.sit(f, dl, -90, head=h, jaw=j)
d.wag(1, F + 4, 20)
W.face_light((.6, 7.0, 3.3), 60, '#ffe2c0', .8); W.face_light((.9, 8.0, 1.7), 16, '#ffe8d0', .4)
def path(f):
    t = .25 * f / F + .75 * sm(8, 40, f); loc = Vector((.40, 7.05, 1.95)).lerp(Vector((.55, -.5, 2.0)), t); el = -1 + 33 * sm(10, 42, f); return loc, loc + Vector((-.05 * t, 10 * math.cos(math.radians(el)), 10 * math.sin(math.radians(el)))), 19
cam = T.camera(*path(1)[:2], 19); [T.cam_key(cam, f, path(f)[0], path(f)[1], lens=19) for f in range(1, F + 3, 2)]
W.finish(); A.render_block(s, mode, KEYF, __file__)
