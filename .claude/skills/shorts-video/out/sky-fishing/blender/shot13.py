"""SHOT 13 (F38): Halfway@4 home,@10 the@18 mailman@20 handed@26 me@29 a@31 quarter.@32
Close on the line, high over the sunset land. Me on top, the mailman under me, the lady on her couch, folk below. He holds up a big shiny quarter; I look at it, at him, take it, a tiny smile.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 38; KEYF = dict(a=10, b=26, c=36); Z = 430.0; rad = math.radians; O = Vector((0, 0, Z))
s = W.setup('sunset', spp, pct); T.anim_setup(F); W.farland(F)
# ---- the line, floats to stand on, couch in its sling
W.line(O + Vector((0, 0, -1.55)), O + Vector((0, 0, 60)), .024); MZ, LZ = -.92, -3.80; Q.step(O, 1, '#ff3f4a'); Q.step(O + Vector((0, 0, MZ)), -1, '#ffb52e')
co = W.couch(); CO = O + Vector((.12, .15, LZ)); co.location = CO; co.rotation_euler = (0, 0, rad(-8)); knot = O + Vector((0, 0, -1.5)); Rp = B.mat('RopeW', '#fff2d8', .9); T.sphere('Knot', .075, knot, Rp, seg=14, ring=10)
[W.sweep('Sling', [knot, CO + Vector((x, y, z))], .020, Rp, 7) for x, y, z in ((-1.05, .52, .95), (1.05, .54, .95), (-1.08, -.30, .70), (-.12, -.44, .42))]; W.line(CO + Vector((-.12, -.15, .1)), O + Vector((0, 0, -30)), .024, name='L2')
# ---- me (right of the line) and the mailman (left, lower)
m, p = W.me(), W.mailman(); GRIP = O + Vector((0, 0, 1.52)); GP = O + Vector((0, 0, MZ + 1.62)); Y = -.50
def me(f, lh, expr=None, pole=(.6, 0, -1), **kw):
    d = dict(head=(0, 20, 0), body=(6, 0, 0), ll=(6, 0), rl=(-2, 0), lk=8, rk=4); d.update(kw); m.root.location = O + Vector((.41, .02, 0)); m.root.rotation_euler = (0, 0, rad(-56)); m.pose(**d); Q.arm(m, 'R', GRIP, (.3, .6, -1)); Q.arm(m, 'L', O + Vector(lh), pole); m.key(f)
    if expr: m.face(f, expr)
def ma(f, rh, expr=None, **kw):
    d = dict(head=(-14, -14, 0), body=(2, 0, 0), ll=(-2, 0), rl=(6, 0), lk=4, rk=8); d.update(kw); p.root.location = O + Vector((-.43, .02, MZ)); p.root.rotation_euler = (0, 0, rad(56)); p.pose(**d); Q.arm(p, 'L', GP, (-.3, .6, -1)); Q.arm(p, 'R', O + Vector(rh), (-.5, 0, -1)); p.key(f)
    if expr: p.face(f, expr)
REST, MR = (.62, -.50, .74), (-.80, .16, MZ + .80); MEET = Vector((0, Y - .06, .66))
me(-2, REST, 'smile', head=(12, 34, 0)); me(8, REST, None, head=(16, 26, 0)); me(17, REST, None, head=(6, 22, 0)); me(22, REST, 'flat', head=(24, 8, 0)); me(27, (.44, Y, .82), None, head=(24, 8, 0), body=(12, 0, 0)); me(30, tuple(MEET + Vector((.25, 0, .09))), None, head=(22, 4, 0), body=(16, 0, 0)); me(32, tuple(MEET + Vector((.25, 0, .09))), 'smile', head=(22, 2, 0), body=(16, 0, 0)); END = (.43, -.70, .90); [m.face(f, 'flat') for f in (24, 26, 28)]; me(36, END, 'smile', head=(18, 22, 0), body=(6, 0, 0)); me(F + 4, END, None, head=(17, 24, 0), body=(5, 0, 0))
ma(-2, MR, 'smile', head=(-6, -34, 0)); ma(10, MR, None, head=(-10, -26, 0)); ma(15, MR, None); ma(18, (-.84, -.36, MZ + .86), None); ma(21, (-.42, Y, .28), None); HP = tuple(MEET + Vector((-.24, 0, -.09))); ma(26, HP, None, head=(-16, -16, 0)); ma(32, HP, None, head=(-16, -16, 0)); ma(36, (-.46, Y, .16), None, head=(-15, -20, 0)); ma(F + 4, (-.50, Y, .10), None, head=(-14, -22, 0))
# ---- the quarter: his pocket hand -> between us -> my hand
q = Q.quarter(.18); sc = bpy.context.scene
def tip(c, sd, k): bpy.context.view_layer.update(); e = c.el[sd].matrix_world; return e @ Vector((0, 0, (-.88 - k) * c.U))
prev = None
for f2 in range(-2, 2 * F + 8):
    f = f2 / 2; sc.frame_set(int(math.floor(f)), subframe=f % 1); A_ = tip(p, 'R', .72); B_ = tip(m, 'L', .78); t = W.sm(30.5, 32, f); u = W.sm(32, 35.5, f); B_ = B_.lerp(tip(m, 'L', 0) + Vector((-.10, -.09, .24)), u); loc = A_.lerp(B_, t); W.fkey(q, f, location=loc, rotation_euler=(rad(-14), 0, rad(8 + 10 * math.sin(f / 7) - 34 * W.sm(33, 37, f))))
# ---- the lady, folk below
l = W.lady(); LS = CO + Vector((.45, -.10, .505))
for f, h_, ex in ((-2, (4, -10, 0), 'smile'), (14, (-8, -4, 0), None), (24, (-22, 6, 0), None), (F + 4, (-24, 8, 0), None)): l.sit_at(LS, -8, 'sit', f, ex, head=h_, la=(24, 16), ra=(26, 10), lk=78 + 8 * math.sin(f / 5), rk=78 - 8 * math.sin(f / 5))
for k, (z, sx) in enumerate(((-6.1, 1), (-7.4, -1), (-8.7, 1), (-10.0, -1))):
    Q.step(O + Vector((0, 0, z)), sx, ('#3f8fe8', '#ff3f4a')[k % 2]); c = W.folk((3, 11, 6, 20)[k])
    for f in (-2, 12, 26, F + 4): c.root.location = O + Vector((sx * .42, 0, z)); c.root.rotation_euler = (0, 0, rad(-50 * sx)); c.pose(head=(-20 + 4 * math.sin(f + k), sx * 14, 0), la=(10, 10), ra=(10, 10), le=20, re=20); Q.arm(c, 'R' if sx > 0 else 'L', O + Vector((0, 0, z + 1.5)), (0, .6, -1)); c.key(f)
# ---- clouds float up past us: we go down
for k, (x, y, z, r) in enumerate(((-34, 46, -30, 11), (46, 78, -44, 17), (-70, 130, -50, 26), (18, 160, -96, 22), (95, 210, -60, 34), (-22, 26, -44, 7))):
    c = W.cloud((0, 0, 0), r, 30 + k); [W.fkey(c, f, location=O + Vector((x, y, z + f * .22))) for f in (-2, F + 6)]; Q.fcurve_linear(c)
for k, (x, y, z, r_, sp) in enumerate(((-6, 18, -3, 5, 7), (8, 26, -8, 6, 9))): Q.gull(f'Gu{k}', F, lambda f, x=x, y=y, z=z, r_=r_, sp=sp, k=k: (x + r_ * math.cos(f / sp / 2 + k * 2), y + r_ * .8 * math.sin(f / sp / 2 + k * 2), Z + z + .6 * math.sin(f / 9 + k)), 1.0, 7 + k, k * .3)
W.face_light(O + Vector((.5, -2.6, 1.7)), 55).visible_glossy = False; W.face_light(O + Vector((1.2, -2.6, -1.4)), 60).visible_glossy = False
def path(f): t = W.sm(-8, F + 8, f); return O + Vector((.75, -4.1, 1.95)).lerp(Vector((.35, -3.2, 1.85)), t), O + Vector((.0, 0, -.35)).lerp(Vector((.02, 0, .04)), t), 24 + 2 * t
cam = T.camera(*path(1)[:2], 24); sc.frame_set(36); Q.gleam('G1', q.location + Vector((-.13, -.07, .13)), .075, cam, 36, 5)
for f in range(1, F + 4, 2): l_, t, le = path(f); T.cam_key(cam, f, l_, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
