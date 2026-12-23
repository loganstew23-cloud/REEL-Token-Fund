"""SHOT 15 (F54): My@4 shadow@6 doesn't@10 mind.@14 It's@22 my@24 reflection@26 that@34 started@37 packing.@41
THE TWIST: same bathroom and start frame as shot 2. I brush, my shadow copies me on the tiles and gives a thumbs-up. Then my reflection stops copying, lifts a small suitcase onto its side of the basin,
packs the pyjama top and the duck, shuts it, puts on a hat and nods politely. I stare past the lens with huge eyes.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 54; KEYF = dict(a=15, b=39, c=54)
s = W.setup('morning', spp, pct); T.anim_setup(F); W.bathroom(); Y = W.MIRROR_Y
for o in list(bpy.data.objects):                                          # clear the mirror twin's basin rim for the case (never seen from here)
    if o.type == 'MESH' and o.name.split('.')[0] in ('soap', 'btl', 'duck', 'duckh') and o.location.y > Y: bpy.data.objects.remove(o)
# ---- camera: one slow push from the shot 2 frame to the mirror, past my shoulder
C0, L0, LE = W.BATH_CAM; C1 = Vector((-.47, -.72, 1.63)); L1 = Vector((.62, 1.5, 1.36))
def path(f): t = .93 * W.sm(15, 40, f) + .07 * (f - 1) / (F - 1); return C0.lerp(C1, t), L0.lerp(L1, t), LE + 6.0 * t
# ---- me + reflection (mirror rig: same keys, x flipped)
RZ = 232; G = .03
me = W.me(coat=False); rf = W.me('refl', coat=False); rf.root.scale.x = -1; X0, Y0 = .72, .62
HB = (-.80, -1.22, 2.30)                                                  # brush fist, body space
def both(f, who, dz=0.0, dx=0.0, **k):
    for c, y, rz in ((me, Y0, RZ), (rf, 2 * Y - Y0, 180 - RZ)):
        if c in who: Q.kp(c, f, (X0, y, G), rz, 'stand', R=(HB[0] + dx, HB[1], HB[2] + dz), pr=(-1.2, .1, -.35), ground=G, **k)
HT = 34
def pose_b(f, amp=1.0, stop=False):                                       # the brushing acting: strokes + a happy little hum-sway
    i = int(round(f / 1.5)); st = 0 if stop else (1 if i % 2 else -1) * amp; sw = math.sin(f * .42)
    return dict(dx=.13 * st, dz=.05 * st, head=(-2 + 3.0 * math.sin(f * .84), HT + 1.5 * st, 5 * sw), body=(1, 1.5 * st, 2.2 * sw), la=(6 + 4 * sw, 9), le=16, L=None)
both(1, (me, rf), **pose_b(1)); [Q.brush(c, col='#ff5a3c') for c in (me, rf)]; fo = [Q.foam(c) for c in (me, rf)]
f = 1.0
while f <= 43.5: both(f, (me, rf) if f <= 22 else (me,), **pose_b(f)); f += 1.5
for c in (me, rf):
    c.face(1, 'happy'); c.set_face('smile', 'eyes', None, f=5)
me.set_face('grin', 'eyes_shut', None, f=22); me.set_face('smile', 'eyes', None, f=33)
# I notice: the brush stops, eyes slide to the glass, then huge
both(44, (me,), **pose_b(43, 0, True)); P = pose_b(43, 0, True)
s.frame_set(44); mb = Q.brush(me, side='R', back=-.30, col='#ff5a3c'); mb.name = 'MouthBrush'; bpy.context.view_layer.update(); mw = mb.matrix_world.copy(); mb.parent = me.head; mb.matrix_parent_inverse = me.head.matrix_world.inverted() @ mw   # it stays between my teeth when the fist lets go
both(45.5, (me,), **P)
for ff, hd, bd, la, le, rp in ((47.2, (-8, HT - 6, 0), (-5, 0, 0), (4, 10), 26, (-1.45, -1.15, 1.35)), (49, (-5, HT + 8, 0), (-4, 0, 0), (2, 9), 20, (-1.75, -.75, .75)), (51.5, (-4, HT + 12, -2), (-3, 0, 0), (3, 9), 22, (-1.75, -.70, .72)), (55, (-4, HT + 13, -3), (-3, 0, 0), (2, 9), 20, (-1.75, -.72, .74))):
    Q.kp(me, ff, (X0, Y0, G), RZ, 'stand', R=rp, pr=(-1.2, .3, -.5), ground=G, head=hd, body=bd, la=la, le=le)
Q.ks(mb, 1, .001); Q.ks(mb, 45, .001); Q.ks(mb, 45.5, 1); m0 = bpy.data.objects['meBrush']; Q.ks(m0, 1, 1); Q.ks(m0, 45, 1); Q.ks(m0, 45.5, .001)
me.gaze(42, 0, 0); me.gaze(43.5, -1, 0); me.gaze(48, -1, 0); me.gaze(55, -1, 0); me.set_face('flat', 'eyes', None, f=43.5); me.set_face('open', 'eyes_wide', 'brow_high', f=45)
# ---- the reflection's own life (its keyed L arm = screen left, R arm = screen right)
RX, RY = .74, 2.30; CX_, CY_, CZ = .36, 1.77, .925
case, lid = Q.suitcase(); lid.rotation_euler.y = Q.rad(122); sh, shl = Q.shirt(); dk = Q.duck(1.15); ht = Q.hat('RHat', rf.hr * 1.13, '#e0483a', '#ffd23f')
w = lambda f, rz=0, **k: Q.kp(rf, f, (RX, RY, G), rz, 'stand', space='w', ground=G, pl=(1, .5, -.6), pr=(-1, .5, -.6), **k)
P = pose_b(22.5, 0, True)
both(23, (rf,), **P); P.update(head=(0, HT, 0)); both(24.5, (rf,), **P)
rf.set_face('flat', 'eyes', None, f=22.5); rf.gaze(23, 0, 0); rf.gaze(24, .9, 0); rf.gaze(28, .9, 0); rf.gaze(30, .5, -.8); rf.gaze(45, .5, -.8); rf.gaze(50, 0, 0); rf.gaze(52, -.2, .1); rf.gaze(53.5, -.2, .8)
w(27, -14, R=(1.04, 2.02, 1.52), head=(-2, 14, 0)); w(29.5, 0, R=(1.13, 1.86, 1.24), L=(.40, 2.06, 1.0), head=(8, -8, 0))      # brush into its cup, other hand already goes down
cs = {31: (.42, 2.02, .62), 32.5: (.38, 1.93, 1.10), 34: (CX_, CY_ + .02, CZ + .10), 35: (CX_, CY_, CZ)}
for f_, p in cs.items(): w(f_, 6, L=(p[0] - .20, p[1] + .10, p[2] + .06), R=(p[0] + .24, p[1] + .12, p[2] + .04), head=(12, 12, 0), body=(6, 0, 0))
SH = {36.5: (.42, 2.02, .95), 38: (.46, 1.98, 1.52), 40: (.46, 1.98, 1.54), 41.5: (.41, 1.85, 1.30), 42.7: (CX_, 1.80, 1.10)}
for f_, p in SH.items(): w(f_, 6, L=(p[0] - .23, p[1] + .08, p[2]), R=(p[0] + .25, p[1] + .08, p[2]), head=(6 if f_ < 41 else 14, 10, 0), body=(3 if f_ < 41 else 8, 0, 0))
DK = {44: (1.02, 1.98, 1.18), 45.3: (.72, 1.94, 1.42), 46.5: (.42, 1.84, 1.20)}
for f_, p in DK.items(): w(f_, 4, R=(p[0] + .02, p[1] + .10, p[2] + .04), L=(.10, 1.98, 1.08), head=(10, 0 if f_ > 44 else -12, 0), body=(5, 0, 0))
w(47.5, 4, R=(.70, 1.92, 1.36), L=(.12, 1.98, 1.06), head=(10, 8, 0), body=(5, 0, 0)); w(48.7, 4, R=(.40, 1.93, 1.18), L=(.14, 1.98, 1.06), head=(8, 6, 0), body=(6, 0, 0))   # shuts the lid: click
TOPH = lambda dx=0, dz=0: (RX + .30 + dx, RY - .10, 1.70 + dz)
w(49.7, 0, R=(1.16, 2.10, 1.45), L=(.20, 1.97, 1.17), head=(0, 0, 0)); w(51, 0, R=TOPH(), L=(.20, 1.97, 1.17), head=(-2, 0, 0)); w(52, 0, R=TOPH(0, -.01), L=(.20, 1.97, 1.17), head=(-4, 0, 0))
w(53.6, 0, R=TOPH(.0, -.05), L=(.20, 1.97, 1.17), head=(15, 0, 0), body=(8, 0, 0)); w(56, 0, R=TOPH(0, -.05), L=(.20, 1.97, 1.17), head=(16, 0, 0), body=(8, 0, 0))
rf.set_face('smirk', 'eyes', 'brow_neutral', f=34); rf.set_face('smile', 'eyes', None, f=49)
# ---- props follow the hands
kl, ks = Q.kl, Q.ks; HIDE = .001
rb = bpy.data.objects['reflBrush']; ks(rb, 1, 1); ks(rb, 29.5, 1); ks(rb, 30, HIDE); ks(fo[1], 1, 1); ks(fo[1], 25.5, 1); ks(fo[1], 28, (1, 1.0, HIDE)); ks(fo[1], 28.5, HIDE)
kl(case, 1, (.42, 2.02, .40)); [kl(case, f_, p) for f_, p in cs.items()]; ks(case, 1, HIDE); ks(case, 29, HIDE); ks(case, 29.5, 1)
for f_, r in ((1, 122), (46.6, 122), (47.5, 80), (48.5, -3), (49, 0)): lid.rotation_euler = (0, Q.rad(r), 0); lid.keyframe_insert('rotation_euler', frame=f_)
kl(sh, 1, (.42, 2.02, .60), (0, 0, 0)); [kl(sh, f_, (p[0], p[1] - .09, p[2] + .02), (0 if f_ < 41 else -30 if f_ < 42 else -84, 0, 0)) for f_, p in SH.items()]; kl(sh, 43.4, (CX_, 1.70, 1.03), (-88, 0, 0)); kl(sh, 45, (CX_, 1.69, .99), (-90, 0, 0)); ks(sh, 1, HIDE); ks(sh, 35, HIDE); ks(sh, 35.5, 1); ks(sh, 41, 1); ks(sh, 43.2, .60); ks(sh, 47.5, .60); ks(sh, 48.3, HIDE)
for f_, r in ((1, 0), (39.6, 0), (41.4, 170), (54, 170)): shl.rotation_euler.x = Q.rad(r); shl.keyframe_insert('rotation_euler', frame=f_)
kl(dk, 1, (1.02, 1.90, .90), (0, 0, 0)); [kl(dk, f_, (p[0] - .02, p[1] - .10, p[2] + .02), (0, 0, 0)) for f_, p in DK.items()]; kl(dk, 47.2, (CX_ - .02, 1.72, 1.00), (0, 10, 0)); ks(dk, 1, HIDE); ks(dk, 42.5, HIDE); ks(dk, 43, 1); ks(dk, 47.8, 1); ks(dk, 48.4, HIDE)
# hat: comes up in the right hand, lands on the head @51
ks(ht, 1, HIDE); ks(ht, 48.2, HIDE); ks(ht, 48.7, 1); kl(ht, 48.5, (1.18, 2.05, .95), (0, 0, 0))
def onhead(f_): q = rf.neck.matrix_world @ Vector((0, 0, (1.2 + .10) * rf.U)); return q, [math.degrees(x) for x in (rf.pelvis.rotation_euler.x + rf.neck.rotation_euler.x, 0, 0)]
def hatpos(f_):
    q, r = onhead(f_)
    if f_ >= 51: return q, r
    t = W.sm(49.4, 51, f_); h = Q.hand(rf, 'R') + Vector((-.22, -.02, .06)); return h.lerp(q + Vector((0, 0, .10 * (1 - t))), t), [0, 14 * (1 - t), 0]
Q.follow(ht, 49.5, 56, hatpos)
# ---- foam drips from my chin
for k, t0 in enumerate((45, 47.5, 50, 52)):
    o = T.sphere('drip', .016 + .003 * (k % 2), (0, 0, 0), Q.M('Foam', '#ffffff'), (1, 1, 1.5), 10, 7); s.frame_set(int(t0)); bpy.context.view_layer.update(); q = me.neck.matrix_world @ Vector((.05 * me.U, -.70 * me.U, .12 * me.U))
    ks(o, 1, HIDE); ks(o, t0 - .5, HIDE); kl(o, t0, q); ks(o, t0 + 1.2, (1, 1, 1.4)); kl(o, t0 + 1.2, q - Vector((0, 0, .03))); kl(o, t0 + 3, q - Vector((0, 0, .55))); kl(o, t0 + 4, q - Vector((0, 0, 1.25)))
# ---- my shadow on the tiles: the same keys, flat; hat on its hook
SZ, SX = -42, -.82; c = W.shade(hat=None, hair='#101011'); W.rim(c, 1, 0)
def sh_key(f_, thumb=0.0, **k):
    L = None if not thumb else (Q.Matrix.Rotation(Q.rad(-SZ), 3, 'Z') @ Vector((2.12 * thumb + 1.7 * (1 - thumb), -.35, 1.62 * thumb + .55 * (1 - thumb))))
    k = dict(k); k['L'] = tuple(L) if L else None
    k.update(ll=(-10, 10), rl=(10, 10), head=(k['head'][0], 10, k['head'][2]), la=(-4, 30 - 24 * W.sm(21, 31, f_)), le=10)
    d = k.pop('dx'), k.pop('dz'); Q.kp(c, f_, (0, 0, 0), SZ, 'stand', R=(HB[0] + d[0], HB[1], HB[2] + d[1]), pr=(-1.2, .1, -.35), pl=(1, .3, -1), **k)
sh_key(1, **pose_b(1)); Q.brush(c, ink=True, back=1.0); f = 1.0
while f <= 55: q = 1 if 13 <= f <= 17.5 else 0; sh_key(f, q, **pose_b(f)); f += 1.5
th = T.box('thumb', (.38 * c.U, .5 * c.U, .74 * c.U), (0, 0, 0), W._ink()); th.parent = c.el['L']; bpy.context.view_layer.update()
s.frame_set(15); bpy.context.view_layer.update(); up = (c.pelvis.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))).normalized(); R_ = (c.pelvis.matrix_world.inverted() @ c.el['L'].matrix_world).to_3x3().normalized(); ul = R_.inverted() @ up
th.rotation_euler = ul.to_track_quat('Z', 'Y').to_euler(); th.location = Vector((0, 0, -.92 * c.U)) + ul * .62 * c.U
for f_, v in ((1, HIDE), (11.5, HIDE), (13, 1), (17.5, 1), (19, HIDE)): ks(th, f_, v)
[W.wall_shadow(c, f_, x) for f_, x in ((1, SX), (21, SX), (33, SX - .16), (56, SX - .16))]      # glides out of the last frames
jb = T.box('hipfill', (.7 * c.U, .7 * c.U, .7 * c.U), (0, 0, -.05 * c.U), W._ink()); jb.parent = c.pelvis
HX, HZ, G_ = -.30, 1.79, B._M['MirFrame']                                 # the hat's little shelf, same place as in shot 2
B.rbox('hshelf', (.36, .20, .03), (HX, Y - .10, HZ - .035), W.wood(), None, .01); [T.tube('hbr', [(HX + q * .12, Y - .01, HZ - .17), (HX + q * .12, Y - .06, HZ - .10), (HX + q * .12, Y - .16, HZ - .05)], .011, G_) for q in (-1, 1)]; h2 = Q.hat('ShelfHat', c.hr); h2.location = (HX, Y - .15, HZ); h2.scale.y = .5
W.face_light((-.75, .55, 1.75), 5, '#ffe2c0', .3); W.face_light((.50, 1.62, 1.30), 13, '#fff0d8', .2, 'FaceR')
for n in ('me_shirt', 'me_sleeve'):                                       # my white top burns out close to the lens
    q = B._M[n].node_tree.nodes['Principled BSDF'].inputs['Base Color']; q.default_value = (*[v * k for v, k in zip(q.default_value[:3], (.66, .70, .78))], 1)
cam = T.camera(*path(1)[:2], LE)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
