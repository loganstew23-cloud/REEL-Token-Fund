"""SHOT 08 (F56): They@4 had@6 a@8 plan:@9 wait@21 till@24 he@26 casts,@28 then@38 slide@42 down@46 the@48 line.@50
The mailman draws the plan on the wooden wall with chalk on a long stick: the giant (hat, boat), wait@21, the rod and the line@28, little stick people sliding down it@42, a fat arrow@48. I watch and nod.
usage: python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q, bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 56; KEYF = dict(a=9, b=31, c=55)
s = W.setup('bucket', spp, pct); T.anim_setup(F); rad = math.radians; up = lambda: bpy.context.view_layer.update(); W.bucket(F); W.camp(); FL = Q.FL
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('Laundry') or (o.name.startswith('Cl') and o.name[2:].isdigit())]           # it hangs right in front of this wall
# ---- the drawing (u = right, z = up, metres on the wall)
C = Q.Chalk(.040); X = -1.15; _add = C.add; C.add = lambda pts, *k, **kw: _add([(u * 1.16 - .05, 2.35 + (z - 2.1) * 1.30) for u, z in pts], *k, **kw)
C.add(Q.circle(.28, 5.25, .19), -9, -8); [C.add([(.28 + math.sin(q) * .27, 5.25 + math.cos(q) * .25), (.28 + math.sin(q) * .40, 5.25 + math.cos(q) * .37)], -8, -7) for q in [k * math.tau / 8 for k in range(8)]]      # sun
C.add(Q.circle(X, 4.12, .30), -6, -4); C.add([(X - .55, 4.36), (X, 4.42), (X + .55, 4.36)], -3, -1.5); C.add([(X - .28, 4.42), (X - .22, 4.72), (X + .22, 4.72), (X + .28, 4.42)], -1, 1.5, smooth=False)      # head, hat (already there at frame 1)
C.add([(X, 3.80), (X, 2.95)], 2.5, 4); C.add([(X - .95, 3.02), (X - .72, 2.52), (X + .72, 2.52), (X + .98, 3.02), (X - .95, 3.02)], 5, 10, smooth=False)                            # body, boat
C.add([(X - .12, 4.03), (X, 3.98), (X + .12, 4.03)], 11, 12); C.add([(X, 3.55), (X + .48, 3.42)], 13, 14.5); C.add([(X - 1.05, 2.42), (X - .8, 2.34), (X - .5, 2.44), (X - .2, 2.34), (X + .1, 2.44), (X + .4, 2.34), (X + .7, 2.44), (X + 1.0, 2.36)], 15.5, 18.5)      # smile, arm, waves
LX = 1.02; C.add([(X + .36, 3.30), (X + .75, 3.86), (X + 1.35, 4.42), (LX, 4.72)], 24, 27.5, .044); C.add([(LX, 4.72), (LX + .03, 3.7), (LX, 2.35)], 28, 32); C.add([(LX, 2.35), (LX, 2.14), (LX + .10, 2.02), (LX + .22, 2.10), (LX + .22, 2.26)], 32, 33.5)      # rod, line, hook
def man(z, f, sd=1):
    """A little stick person holding on to the line."""
    u = LX + sd * .27; C.add(Q.circle(u, z + .23, .095, n=9), f, f + 1.2, .026, wob=.004); C.add([(u, z + .13), (u, z - .13), (u + sd * .10, z - .36)], f + 1.4, f + 2.2, .026, False, .004); C.add([(u, z + .04), (LX, z + .16)], f + 2.3, f + 2.8, .026, wob=.002); C.add([(u, z - .13), (u - sd * .10, z - .35)], f + 2.9, f + 3.4, .026, wob=.002)
man(4.05, 35, -1); man(3.42, 39, 1); man(2.80, 43, -1)
C.add([(LX + .62, 3.9), (LX + .66, 3.2), (LX + .62, 2.45)], 47.5, 50, .050); C.add([(LX + .38, 2.74), (LX + .62, 2.38), (LX + .88, 2.76)], 50.5, 52, .050, False)      # arrow down
# ---- mailman with the chalk stick
p = W.mailman(); PX = (-.05, 17.25, FL); U = p.U; rest = lambda f: Vector((.35, 18.2, 3.35))
sh = lambda: p.sh['L'].matrix_world.translation.copy()
TURN = lambda f: W.sm(18.5, 21, f) * (1 - W.sm(22, 24.5, f)) * .75 + W.sm(51.5, 54, f)
def armto(tgt):
    """Straight left arm towards tgt."""
    up(); d = (Vector(tgt) - sh()).normalized(); loc = p.pelvis.matrix_world.to_3x3().normalized().inverted() @ d; p.sh['L'].rotation_euler = Vector((0, 0, -1)).rotation_difference(loc).to_euler('XYZ', p.sh['L'].rotation_euler); p.el['L'].rotation_euler = (rad(-6), 0, 0)
say = lambda f: W.sm(18.5, 21, f) * (1 - W.sm(22, 24, f))
for f in range(-3, F + 5, 1):
    t = C.tip(f, rest); w = say(f); tu = TURN(f); hd = (W.lerp(-14 - 4 * (t.z - 3.5), -3, tu), W.lerp(30 - 5 * t.x, 14, tu), 0)
    A.plant(p, f, PX, 122 - 74 * tu, 'stand', None, post=lambda c, t=t: armto(t), head=hd, ra=(8 + 44 * w, 10 + 10 * w), re=16 + 60 * w)
for f, e in ((-3, 'smile'), (20, 'open'), (24, 'smile'), (44, 'flat'), (52.5, 'smile')): p.face(f, e)
st_ = B.empty('Stick'); PL = 3.3; T.cyl('stk', .026, .032, PL, (0, 0, PL / 2 + .10), W.two('Bamboo', '#f0c465', '#cf9a3e', 9, .5), seg=12).parent = st_; T.cyl('stc', .036, .044, .20, (0, 0, .10), C.m, seg=14).parent = st_; [setattr(T.cyl('stb', .038, .038, .05, (0, 0, z), B.mat('BandR', '#ff4f5e', .6), seg=14), 'parent', st_) for z in (.22, 1.15, 2.1)]
# ---- me: watching, two small nods
m = W.me(); Q.bill_in_fist(m); ME = (1.40, 16.95, FL)
for f, h in ((-3, (-20, -24, 0)), (8, (-18, -24, 0)), (12, (-6, -18, 0)), (15, (-18, -22, 0)), (21, (-8, 8, 0)), (26, (-18, -14, 0)), (31, (-22, -34, 0)), (40, (-20, -36, 0)), (48, (-12, -30, 0)), (50.5, (4, -6, 0)), (52.5, (-10, 2, 0)), (54.5, (4, 4, 0)), (56.5, (-7, 4, 0)), (F + 4, (-6, 4, 0))): A.plant(m, f, ME, -76, 'stand', None, head=h, la=(12, 10), le=26, ra=(5, 8), re=12)
for f, e in ((-3, 'smile'), (26, 'open'), (35, 'smile')): m.face(f, e)
# ---- a few listeners
Q.townsfolk(((3, -1.95, 17.7, 118, 'idle'), (6, -2.55, 16.3, 140, 'arms'), (9, 2.75, 17.5, -118, 'idle')), F, seed=9); [Q.bob(o, F, .02, k) for k, o in enumerate((Q.duck((-1.05, 16.9, .02), 30, .30), Q.ring_buoy((.62, 16.75, .11), .24)))]
W.sweep('Bunt', [Q.wall_pt(-4 + .4 * k, 8.0 - .55 * math.sin(math.pi * k / 20), .22) for k in range(21)], .025, B.mat('RopeW', '#fff2d8', .9), 6)
for k, c in enumerate(('#ff5a6a', '#5fd0ff', '#ffd23f', '#8fe08a', '#ff8fc8', '#ffffff', '#ff8a3d', '#5fd0ff', '#ffd23f')): v = -3.6 + .9 * k; o = B.rbox(f'Flag{k}', (.62, .035, .62), Q.wall_pt(v, 7.65 - .55 * math.sin(math.pi * (v + 4) / 8), .22), B.mat('Cloth' + c, c, .9), None, .015); [W.fkey(o, f, rotation_euler=(rad(4 * math.sin(f * .3 + k)), 0, -v / 19)) for f in range(-2, F + 6, 4)]
W.face_light((.6, 14.6, 2.9), 90); W.face_light((-.2, 14.6, 5.6), 260, name='WallL')
# ---- camera: slow push towards the drawing, drifting from him to the line
def path(f): t = W.sm(2, 54, f) * .85 + (f - 1) / 55 * .15; return Vector((-.45, 11.5, 2.05)).lerp(Vector((.55, 12.30, 2.30)), t), Vector((-.10, 19, 2.95)).lerp(Vector((.12, 19, 3.2)), t), 24
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); C.linear()
for k in range(-4, 2 * F + 6):                                                                                  # the stick runs through his fist, chalk end on the stroke
    f = k / 2; s.frame_set(math.floor(f), subframe=f % 1); up(); h = p.hand_world('L'); t = C.tip(f, rest); st_.location = t; st_.rotation_euler = (h - t).to_track_quat('Z', 'Y').to_euler('XYZ', st_.rotation_euler); st_.keyframe_insert('location', frame=f); st_.keyframe_insert('rotation_euler', frame=f)
A.linear([st_]); A.render_block(s, mode, KEYF, __file__)
