"""SHOT 07 (F70): It@4 was@5 packed.@9 The@20 mailman@22 had@28 gone@30 for@33 a@35 sandwich,@37 and@45 one@49 lady@51 for@54 a@56 half-price@57 couch.@64
Inside the giant wooden bucket, full of people. The camera floats in past me, slides past the mailman (he bites his sandwich@37, crumbs) and ends on the lady on her pink couch, tag "50%", she pats the seat@64.
usage: python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q, bpy, random
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 70; KEYF = dict(a=6, b=37, c=68)
s = W.setup('bucket', spp, pct); T.anim_setup(F); rad = math.radians; W.bucket(F); W.camp(); FL = Q.FL
# ---- me, looking round
m = W.me(); Q.bill_in_fist(m); ME = (.3, -5, FL)
for f, h, rz in ((-3, (-14, 30, 0), 176), (6, (-16, 26, 0), 176), (14, (-8, -16, 0), 180), (24, (-6, -34, 0), 184), (F + 3, (-4, -34, 0), 184)): A.plant(m, f, ME, rz, 'stand', 'open' if f < 0 else None, head=h, la=(16, 14), le=30, ra=(4, 8))
# ---- mailman + sandwich
p = W.mailman(); P = (-3, -1, FL); U = p.U; sd = Q.sandwich(s=1.2); sd.parent = p.pelvis
def eat(f, loc, tilt, h, e=None, body=(0, 0, 0)):
    """The sandwich sits at loc (pelvis space, units of U), a hand on each end."""
    sd.location = Vector(loc) * U; sd.rotation_euler = (rad(tilt), 0, 0)
    def post(c):
        up(); mw = sd.matrix_world; [Q.ik(c, d, mw @ Vector((sx * .235, .02, -.02)), (sx * .55, .25, -1)) for d, sx in (('L', 1), ('R', -1))]
    A.plant(p, f, P, RZP, 'stand', e, post=post, head=h, body=body); sd.keyframe_insert('location', frame=f); sd.keyframe_insert('rotation_euler', frame=f)
RZP = 8; up = lambda: bpy.context.view_layer.update(); chest, low, lips = (0, -1.42, 1.32), (0, -1.36, 1.16), (0, -1.24, 2.13)
for f, l_, t_, h, e in ((-3, low, 28, (6, 16, 0), 'smile'), (12, low, 28, (4, 8, 0), None), (19, low, 28, (2, -8, 0), None), (24, chest, 24, (12, -4, 0), None), (31, chest, 24, (10, -4, 0), 'open'), (35, lips, 8, (4, 0, 0), None), (36.5, lips, 8, (10, 0, 0), None), (38, lips, 10, (12, 0, 0), 'flat'), (41, chest, 24, (0, 4, 0), None), (44, chest, 24, (6, 10, 0), None), (47, chest, 24, (0, 16, 0), None), (50, low, 28, (5, 20, 0), 'smile'), (F + 3, low, 28, (2, 26, 0), None)): eat(f, l_, t_, h, e)
s.frame_set(36); up(); mouth = p.neck.matrix_world @ Vector((0, -.80 * U, .36 * U))
r = random.Random(3); Cb = B.mat('Bread', '#ffe2a8', .85)
for k in range(16):                                                                                            # crumbs
    q = B.rbox(f'crumb{k}', (.024, .024, .02), mouth, Cb, None, .005); t0 = 37 + r.random() * 5; v = Vector((r.uniform(-.03, .03), r.uniform(-.045, -.015), r.uniform(.01, .04))); W.fkey(q, t0 - .5, scale=(.001,) * 3); W.fkey(q, t0, scale=(r.uniform(.8, 1.7),) * 3)
    for j in range(10): W.fkey(q, t0 + j, location=mouth + Vector((0, -.05, -.02)) + v * j + Vector((0, 0, max(.10 - mouth.z, -.034 * j * j))))
# ---- lady on the couch
co = W.couch(); co.location = (4, 0, FL); tag = bpy.data.objects['Couchtag']; l = W.lady(); seat = (3.66, -.15, .50 + FL)
for f in range(-3, F + 5, 3): W.fkey(tag, f, rotation_euler=(rad(3 * math.sin(f * .5)), rad(10 + (4 + 12 * math.exp(-max(0, f - 64) / 7) * (f >= 63)) * math.sin(f * .75)), 0))
for f, h, la, le, e in ((-3, (0, -20, 0), (22, 6), 34, 'smile'), (40, (0, -26, 0), (22, 6), 34, None), (50, (-2, -10, 0), (22, 6), 34, None), (57, (0, 0, 0), (26, 12), 34, None), (60, (2, 10, 0), (50, 40), 30, None), (63, (6, 14, 0), (14, 47), 6, None), (65, (4, 12, 0), (34, 45), 12, 'grin'), (67, (4, 6, 0), (14, 47), 6, None), (F + 3, (0, 0, 0), (14, 47), 6, None)): l.sit_at(seat, -4, 'sit', f, e, head=h, la=la, le=le, ra=(24, 6), re=40, ll=(84, 5), rl=(84, 5), lk=84, rk=84)
# ---- everybody else: near ones move, far ones shift
Q.townsfolk(((0, -1.1, 2.2, -30, 'talk'), (1, .2, 2.0, 40, 'arms'), (2, -4.9, 1.0, 20, 'idle'), (3, 1.6, .6, -20, 'wave'), (4, 2.3, 2.6, 10, 'idle'), (5, 6.0, 1.7, -28, 'talk'), (6, 4.6, 2.6, 24, 'arms'), (7, -5.4, -2.7, 60, 'talk'), (8, -3.4, 2.9, -10, 'wave'), (9, 6.5, -1.5, -60, 'idle'), (10, 1.9, -6.6, 150, 'idle'), (12, 3.0, 1.9, 14, 'talk'), (15, -2.1, 1.3, -8, 'idle'), (18, .9, 4.4, 4, 'wave'), (17, -4.2, 3.6, 16, 'idle'), (13, -1.9, 5.2, 12, 'talk')), F, seed=4); Q.far_crowd()
for k, o in enumerate((Q.duck((1.15, -1.25, .02), -35, .40), Q.ring_buoy((2.2, -1.3, .11), .30), Q.duck((-1.75, -1.75, .02), 40, .34), W.pad((-3.85, -1.9, .11), .42, 2, '#ff7ab8'), W.pad((-.15, -1.55, .11), .42, 3, '#ff7ab8'), W.pad((4.7, -1.6, .11), .36, 4, '#ffb03a'), W.pad((-1.5, -5.7, .11), .40, 1, '#fff4e0'), Q.duck((-.75, -4.3, .02), 60, .36), Q.duck((3.45, -1.45, .02), -40, .34))): Q.bob(o, F, .02, k * 1.3)
W.face_light((-2.0, -4.2, 2.7), 60); W.face_light((.9, -2.6, 2.9), 80, name='FaceM'); W.face_light((4.0, -3.4, 2.6), 60, name='FaceR')
# ---- camera: one floating slide, from the wide room past the mailman to the couch
KP = ((1, (-1.75, -9.7, 2.15), (15, 6)), (14, (-2.15, -7.6, 1.85), (6, 5)), (27, (-2.45, -4.75, 1.55), (-6, 4)), (37, (-2.0, -4.15, 1.50), (-13, 4)), (47, (.2, -3.95, 1.46), (2, 2)), (56, (2.55, -3.75, 1.42), (14, -1)), (63, (3.75, -3.75, 1.38), (7, -3)), (F + 2, (4.14, -3.6, 1.34), (1.5, -4)))
def path(f):
    f = max(KP[0][0], min(KP[-1][0], f)); i = max(j for j in range(len(KP) - 1) if KP[j][0] <= f); P_ = lambda j: Vector((*KP[j][1], *KP[j][2])) if 0 else [*KP[j][1], *KP[j][2]]
    t0, t1 = KP[i][0], KP[i + 1][0]; h = t1 - t0; u = (f - t0) / h; p0, p1 = P_(i), P_(i + 1)
    tg = lambda j: [0.0] * 5 if j == len(KP) - 1 else [(b - a_) / (KP[j + 1][0] - KP[max(0, j - 1)][0]) for a_, b in zip(P_(max(0, j - 1)), P_(j + 1))]
    m0, m1 = tg(i), tg(i + 1); v = [(2 * u ** 3 - 3 * u * u + 1) * p0[k] + (u ** 3 - 2 * u * u + u) * h * m0[k] + (3 * u * u - 2 * u ** 3) * p1[k] + (u ** 3 - u * u) * h * m1[k] for k in range(5)]
    l_ = Vector(v[:3]); y, e = rad(v[3]), rad(v[4]); return l_, l_ + Vector((math.sin(y) * math.cos(e), math.cos(y) * math.cos(e), math.sin(e))) * 5, 24 + 3 * W.sm(8, 30, f) - 2.2 * W.sm(46, 64, f)
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l_, t, le = path(f); T.cam_key(cam, f, l_, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
