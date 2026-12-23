"""SHOT 02 (2.97-7.75 s, F57): Mine@4 did@8 Tuesday@16 brushing@31 teeth@38 put@47 on@49 hat@52
Bathroom, morning. I brush my teeth half asleep; my shadow on the tiles copies me, stops, turns, takes a hat off its peg and puts it on. I freeze, the brush sticks out, my eyes slide over to it.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 57; KEYF = dict(a=20, b=48, c=56)
s = W.setup('morning', spp, pct); T.anim_setup(F); before = set(bpy.data.objects); W.bathroom()
Q.sway([o for o in bpy.data.objects if o not in before and o.name.split('.')[0] in ('lc', 'lb', 'lh')], (-.25, .35, 2.9), F)
# ---- camera: slow push toward the wall
c0, l0, le0 = W.BATH_CAM; c1, l1 = Vector((-.13, -2.36, 1.46)), Vector((-.015, 1.5, 1.22))
def path(f): t = .45 * (f - 1) / (F - 1) + .55 * W.sm(1, F, f); return c0.lerp(c1, t), l0.lerp(l1, t), le0
# ---- a little hat shelf on the tiles between shelf and mirror
HX, HZ = -.30, 1.79; Y = W.MIRROR_Y; Wd = W.wood(); G = B._M['MirFrame']
B.rbox('hshelf', (.36, .20, .03), (HX, Y - .10, HZ - .035), Wd, None, .01); [T.tube('hbr', [(HX + q * .12, Y - .01, HZ - .17), (HX + q * .12, Y - .06, HZ - .10), (HX + q * .12, Y - .16, HZ - .05)], .011, G) for q in (-1, 1)]
# ---- me at the basin, and my reflection (mirrored: y -> 3 - y, left and right swapped)
RZ = -42; m = W.me(coat=False); r = W.me('refl', coat=False); W.no_shadow(m); Q.brush(m); Q.brush(r, side=1); fo = Q.foam(m); fr = Q.foam(r)
def both(f, k, head=(0, 0, 0), body=(0, 0, 0), rz=RZ, **kw):
    Q.scrub(m, f, k, rz, (.74, .60, .03), head, body, **kw); Q.scrub(r, f, k, Q.mir_rz(rz), (.74, 2.40, .03), (head[0], -head[1], -head[2]), (body[0], -body[1], -body[2]), **kw)
f = -1; k = 1; keys = []
while f < 51: keys.append((f, k)); f += 1.5 if f < 40 else 2; k = -k
sleepy = lambda f: 5 + 5 * math.sin(f / 17 * math.tau * .5)
for f, k in keys: both(f, k, (sleepy(f), 12, 5 * math.sin(f / 19)), (3, 2 * k, 1.5 * math.sin(f / 13)))
for e in (fo, fr):
    for f, v in ((1, .55), (30, .9), (46, 1.05), (58, 1.05)): A.key_obj(e, f, scale=v)
for c in (m, r):
    sg = 1 if c is m else -1; c.face(1, 'meh'); c.face(27, 'tired'); c.face(31, 'meh'); c.face(50, 'flat'); c.gaze(1, 0, -.4); c.gaze(48, 0, -.2); c.gaze(51, -1.0 * sg, .15); c.face(52.5, 'open'); c.gaze(58, -1.0 * sg, .15)
both(52, .3, (0, 10, 0), (0, 0, 0)); both(53.5, .3, (-3, 8, 0), (-1, 0, 0))
for f, hy, hd in ((55.5, -8, 1), (57, -14, 2), (60, -15, 2)):                                   # freeze: the fist sinks off the handle, the brush stays in the mouth
    for c, sg, rz, y in ((m, 1, RZ, .60), (r, -1, Q.mir_rz(RZ), 2.40)): both; c.root.location = (.74, y, .03); c.root.rotation_euler = (0, 0, math.radians(rz)); c.P('stand', head=(-3, sg * hy, 0), body=(-2, 0, 0), la=(6, 12), ra=(6, 12), le=30, re=30); Q.ik(c, 'R' if sg > 0 else 'L', (-sg * 1.25, -.95, 1.75 - .12 * hd), (-sg * 1, .3, -.6)); c.key(f); c.brush.keyframe_insert('location', frame=f)
# ---- my shadow on the tiles
c = W.shade(hair='#101011'); P, R = Q.free_hat(c); Q.brush(c, ink=B._M['ShadeInk']); SX = -.80
def lay(f, x=SX, z=.0, rz=0): W.lay(c, f, (x, Y - .028, z), rz, 0, .012, 1.0)
c.root.location = (0, 0, 0); O = (0, 0, 0)
for f, k in keys:
    if f < 38.5: Q.scrub(c, f, k, RZ, O, (sleepy(f), 12, 5 * math.sin(f / 19)), (3, 2 * k, 1.5 * math.sin(f / 13)))
for f in (-1, 39): lay(f)
kf = lambda f, rz, **kw: c.at(f, O, rz, 'stand', **kw)
Q.scrub(c, 39.5, 0, RZ, O, (2, 8, 0)); c.brush.keyframe_insert('scale', frame=40)
def hat_h(f, tgt, rz=0, pole=(1, 0, -.4), ra=(4, 16), re=14, **kw):
    c.root.location = O; c.root.rotation_euler = (0, 0, math.radians(rz)); c.P('stand', ra=ra, re=re, **kw); Q.ik(c, 'L', tgt, pole); c.key(f)
kf(42.5, -10, la=(0, 14), ra=(10, 14), re=40, head=(0, 0, -6)); c.brush.scale = (.01,) * 3; c.brush.keyframe_insert('scale', frame=42.5); lay(42.5)
hat_h(44, (2.35, -.3, 1.9), body=(0, 0, 4), head=(0, 0, 8)); lay(44, SX + .02)
hat_h(46.5, (1.66, -.3, 3.30), body=(0, 0, 3), head=(0, 0, 12)); lay(46.5, SX, .02); hat_h(47.5, (1.62, -.3, 3.36), body=(0, 0, 3), head=(0, 0, 12)); lay(47.5, SX, .03)
hat_h(50, (.95, -.3, 3.34), ra=(4, 26), re=30); lay(50, SX - .02); hat_h(52, (.98, -.3, 2.98), ra=(4, 34), re=60, head=(0, 0, -3), body=(0, 0, -2)); lay(52, SX - .03, -.012)
cool = dict(ra=(-4, 34), re=100, head=(0, 0, -9), body=(0, 0, -5), ll=(0, 14), lk=0)
hat_h(54, (1.0, -.3, 3.06), **cool); lay(54, SX - .03); hat_h(56, (.98, -.3, 2.98), **cool); lay(56, SX - .01); hat_h(60, (.98, -.3, 3.0), **cool); lay(60, SX - .01)
for f, v in ((1, 0), (46, 0), (53, 1)): W.rim(c, f, v)
# ---- the hat: on the peg -> in the fist -> on the head (a flat cut-out from the moment it is taken)
def hat(f, x, z, roll, sy, y, tilt=0): P.location = (x, y, z); P.scale = (1, sy, 1); R.rotation_euler = (math.radians(tilt), math.radians(roll), 0); [o.keyframe_insert(p, frame=f) for o, p in ((P, 'location'), (P, 'scale'), (R, 'rotation_euler'))]
def head_hat(f):
    s.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); w = c.neck.matrix_world @ Vector((0, 0, c.hh + .02 * c.U)); up = c.neck.matrix_world @ Vector((0, 0, c.hh + c.U)) - w; return w.x, w.z, math.degrees(math.atan2(up.x, up.z))
for f in (-1, 46.8): hat(f, HX, HZ, 0, .50, Y - .15)
hat(48.2, HX + .01, HZ + .055, 5, .25, Y - .16); hx, hz, ro = head_hat(50); hat(50, hx + .05, hz + .15, 7, .06, Y - .06); hx, hz, ro = head_hat(52); hat(52, hx, hz - .012, ro, .04, Y - .045)
for f in (53, 54, 55, 56, 58, 60): hx, hz, ro = head_hat(f); hat(f, hx, hz, ro - 5 * W.sm(52, 54, f), .04, Y - .045)
W.face_light((-.55, -1.0, 1.75), 14, '#ffe8cc', .35)
cam = T.camera(*path(1)[:2], le0)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
