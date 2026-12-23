"""SHOT 09 (F43): But@4 he@5 won't@7 cast@10 without@14 bait,@19 and@26 the@27 mailman@29 ate@35 his.@37
The empty hook swings over the bucket, everybody looks up at it, me in front. @19 they look around, @26-29 all heads turn to the mailman; he looks at the last piece of his sandwich, @33-35 it goes into his mouth; he chews, swallows, crumbs on his chin, small smile.
Camera: one slow push, past me, from the hook down to the mailman.
usage: python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 43; KEYF = dict(a=8, b=29, c=42)
s = W.setup('bucket', spp, pct); T.anim_setup(F); c = Q.camp_cast(F, target=(0, 0, 3)); sp = Q.sunpool(); Q.pool(sp, None, (0, -1), 10.5)
# ---- the hook: comes down a little, swings, slowly calmer, no bait on it; goes up again when nobody has any
h = W.hook(bill_=False)
for f in range(1, F + 4): z = 6.3 - .55 * W.sm(-2, 9, f) + 1.6 * W.sm(30, F, f); w = .13 * math.exp(-f / 40) * math.sin(f * math.tau / 19); W.fkey(h.root, f, location=(.1, 0, z), rotation_euler=(.4 * w, w, .3 + .5 * w))
# ---- everybody looks up at the hook, then at the mailman
up = -20
for j, p in enumerate(c.near):
    y = p.hd[1]; t0 = 25.5 + (j * .61) % 2.4; p.hd = (up, y, 0)
    for f in (1, 7, 13): Q.hold(p, f, head=(up, y + 5 * math.sin(f * .33 + j * .4), 0))
    Q.hold(p, 18 + j % 3, head=(-3, y + (24, -26, 18)[j % 3], 0)); p.hd = (-3, y + (24, -26, 18)[j % 3], 0); Q.turn(p, t0, Q.MAIL, ('smile', 'flat', 'smile')[j % 3], dur=4)
Q.far_turn(c, 25.5, Q.MAIL); Q.head_look(c.lady, 26, Q.MAIL, 4, 'smile')
# ---- mailman: sandwich in the right hand
m = c.mail; RZ = 24; m.root.rotation_euler = (0, 0, math.radians(RZ)); sw = Q.sandwich(); U = m.U; P = Q.MAIL
def mail(f, tgt, head=(0, 0, 0), expr=None, near=(50, -10, 90), **kw):
    A.plant(m, f, P, RZ, 'stand', expr, head=head, **kw); (x, o), e = Q.ik(m, 'R', tgt, near); A.plant(m, f, P, RZ, 'stand', None, head=head, ra=(x, o), re=e, **kw); return x, o, e
R = Vector((math.cos(math.radians(RZ)), math.sin(math.radians(RZ)), 0)); FW = Vector((math.sin(math.radians(RZ)), -math.cos(math.radians(RZ)), 0)); C0 = P + Vector((0, 0, 3.05 * U)); H0 = C0 - R * .80 * U + FW * 1.22 * U; H1 = P - R * .66 * U + FW * 1.18 * U + Vector((0, 0, 3.62 * U))
NR = (50, -10, 100); KS = ((1, 0, (-18, -6, 0), 'smile'), (16, 0, (-16, -4, 0), None), (22, .05, (4, -12, 0), 'flat'), (27, .1, (8, -14, 0), 'flat'), (30, .15, (0, 6, 0), 'open'), (32, .5, (0, 0, 0), None), (34, 1, (6, 0, 0), 'open'), (35.5, 1, (8, 0, 0), 'flat'), (38, .25, (-2, 3, 3), 'flat'), (40, .0, (6, 2, 0), None), (42, 0, (-6, 0, 2), 'smile'), (F + 4, 0, (-3, 0, 3), None))
FR = sorted({1, 6, 11, 16, 19, 22, 24.5, 27, 28.5, *[30 + .75 * q for q in range(13)], 40, 42, F + 4})
for f in FR:
    g = max(0, max(q for q in range(len(KS)) if KS[q][0] <= f)); g = min(g, len(KS) - 2); u = W.sm(KS[g][0], KS[g + 1][0], f); t = KS[g][1] + (KS[g + 1][1] - KS[g][1]) * u; hd = [x + (y - x) * u for x, y in zip(KS[g][2], KS[g + 1][2])]
    NR = mail(f, H0.lerp(H1, t) + FW * .12 * U * math.sin(math.pi * t), hd, None, NR)
[m.face(f, e) for f, _, _, e in KS if e]
m.face(37, 'meh'); m.face(38.5, 'sleep'); m.face(40.3, 'smile'); m.gaze(20, 0, 0); m.gaze(22, -.5, -.6); m.gaze(28, -.5, -.6); m.gaze(30, .2, 0); m.gaze(F, 0, 0)
sw.parent = m.el['R']; HL = Vector((.10 * U, -.62 * U, -1.02 * U)); sc = s
for f, v, k in ((1, 0, 1), (31.5, 0, 1), (34, 1, 1), (35, 1.15, .75), (35.8, 1.35, .30), (36.2, 1.4, .001), (F + 4, 1.4, .001)):
    mo = B.mouth_world(m, f); sc.frame_set(int(f)); q = m.el['R'].matrix_world.inverted() @ (mo + FW * (.14 - .12 * max(0, v - 1) / .4) - Vector((0, 0, .02)))
    W.fkey(sw, f, location=HL.lerp(q, min(1, v)), scale=(k,) * 3, rotation_euler=(math.radians(90), 0, math.radians(8)))
Q.crumbs(m, 35.5, F)
# ---- me, in front, looking up, then over to him
me = W.me(); me.root.location = Q.ME; me.rz = 180; me.hd = (-22, 0, 0); me.kw = dict(la=(16, 8), le=40, ra=(4, 8), re=12); n = Q.note(.60, F=F, amp=.1); Q.fingers(me, 'L')
for f in (1, 8, 17): Q.hold(me, f, head=(-22, 6 * math.sin(f), 0))
me.face(1, 'smile'); Q.grip(me, 1, 1, wrist=(0, 0, -88)); Q.turn(me, 25, Q.MAIL, 'flat', dur=4, k=.4); n.root.parent = me.wr['L']; Q.nkey(n, 1, (.05 * me.U, -.10 * me.U, -.24 * me.U), (0, 90, 0), 1, .06)
W.face_light((-1.9, -3.4, 2.3), 55).visible_glossy = False
def path(f): t = W.sm(3, 37, f); return Vector((-1.05, -9.9, 2.25)).lerp(Vector((-2.25, -3.15, 1.66)), t), Vector((-.35, 0, 3.35)).lerp(Vector((-3.03, -1, 1.40)), W.sm(7, 35, f)), 25 + 6 * t
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
