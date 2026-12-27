"""SHOT 03 (F48): Well,@4 Sunday@11 at@16 3:00@17 a.m.,@21 400@29 socks@37 turned@42 up.@45
My bedroom at night. I sleep, glasses on. @17 one eye opens at the clock (3:00). @27 the window bursts open: a flood of striped socks pours in; the bed lifts off, turns and rides it; @42-45 I sit bolt upright near the ceiling lamp, socks on my head, staring at the lens.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 48; KEYF = dict(a=19, b=34, c=47); sm = W.sm; L = Q.lerp
s = W.setup('indoor', spp, pct); T.anim_setup(F)
R = Q.bedroom(); Q.night_outside(); sea = Q.Sea(F).build()
# ---- bed: floats up, drifts forward, turns its foot to us
bed = Q.bed(); PX = .12
def bedf(f):
    t = sm(29, 47, f); x, y = L(-.05, .02, t), L(.85, .35, t); lift = max(0, sea.level(f) + .16 - .22) * sm(29, 34, f); w = sm(30, 35, f)
    return Vector((x, y, lift + .035 * w * math.sin(f * .62))), (w * 4.5 * math.sin(f * .50 + .6), w * 5.0 * math.sin(f * .43 + 2.2), -62 * t)
for f in [1, 27] + [q * 1.0 for q in range(28, F + 6)]: p, r = bedf(f); Q.k(bed, f, p, r)
q = Q.quilt(bed, PX); sk = q.data.shape_keys.key_blocks['sit']
for f, v in ((1, 0), (38.5, 0), (42.5, 1), (54, 1)): sk.value = v; sk.keyframe_insert('value', frame=f)
# ---- me
m = W.me(); U = m.U; Q.wink(m, 1); m.root.parent = bed
def pose(f, body, head, arms=None, expr=None):
    m.sit_at((PX, 0, .59), 90, 'sit', None, None, body=(body, 0, 0), ll=(90 + body, 2), rl=(90 + body, 2), lk=0, rk=0, head=head, la=(0, 5), ra=(0, 5), le=6, re=6)
    if arms:
        bpy.context.view_layer.update(); mw = bed.matrix_world
        for sd, x in (('L', 1), ('R', -1)): h, p = arms; Q.ik(m, sd, mw @ Vector((PX + h[0], x * h[1], .58 + h[2])), mw.to_3x3() @ Vector((p[0], x * p[1], p[2])))
    m.key(f)
    if expr: m.face(f, expr)
s.frame_set(1)
pose(1, -87, (10, -62, 0), expr='sleep'); pose(16, -87, (10, -62, 0)); m.face(17, 'wink'); pose(19, -86, (16, -66, 0)); pose(26, -86, (16, -66, 0)); m.face(28, 'open'); pose(29.5, -78, (24, -40, 0)); pose(35, -76, (24, -52, 0)); m.face(36, 'shock')
FL = ((.16, .74, .17), (-.6, .6, .2)); UP = ((.34, .86, .62), (-.5, .5, -.6))
for f, b, h, ar in ((39.5, -80, (26, -50, 0), None), (42.5, -20, (6, -34, 0), UP), (44.5, 7, (-2, -30, 0), FL), (46.5, 0, (-2, -29, 0), FL), (49, 1, (-2, -29, 4), FL), (54, 1, (-2, -29, 4), FL)): s.frame_set(int(f)); pose(f, b, h, ar)
m.face(44, 'open')
for f, x, z in ((1, 0, 0), (17, 0, 0), (18, -.6, 1.2), (26, -.6, 1.2), (28, 0, 0), (54, 0, 0)): m.gaze(f, x, z)
# ---- socks that land on me and the bed
def drop(par, f, loc, rot, sc, kc, up=1.5):
    o = W.item('sock', (0, 0, 0), (0, 0, 0), sc, kc); o.parent = par; o.hide_render = True; o.keyframe_insert('hide_render', frame=0); o.hide_render = False; o.keyframe_insert('hide_render', frame=f - 4); l = Vector(loc)
    for df, z, t in ((-4, up, 60), (-2, up * .55, 25), (0, 0, 0), (1.2, .04, 4), (2.4, 0, 0), (60, 0, 0)): Q.k(o, f + df, l + Vector((0, 0, z)), (rot[0] + t, rot[1] - t, rot[2] + t))
    return o
Hd = m.head; hz = 1.36 * U
drop(Hd, 42, (-.07, -.05, hz), (6, 10, 200), 1.7, 1, .8); drop(Hd, 45, (.10, .02, hz + .05), (-6, -8, 20), 1.55, 6, .9)
for j, (f, x, y, z, rz, kc) in enumerate(((33, .55, -.35, .97, 40, 2), (35, .80, .30, .97, 120, 5), (36.5, .45, .45, .98, 250, 0), (38, .95, -.45, .80, 300, 3), (41, .70, .05, .98, 10, 8), (31.5, .90, .62, .72, 80, 7))): drop(bed, f, (x, y, z), (0, 0, rz), 1.4, kc, 1.4)
# ---- window burst, curtains, ceiling lamp
for e, sd in R['panes']:
    for f, v in ((1, 0), (26.4, 0), (27.0, -4), (28.4, 118), (30, 96), (32, 112), (35, 104), (39, 112), (44, 106), (52, 110)): Q.k(e, f, rot=(0, 0, sd * v))
for e, sd in R['curtains']:
    for f, v in ((1, 0), (27, 0), (29, 46), (31, 30), (34, 40), (38, 28), (42, 36), (47, 26), (53, 32)): Q.k(e, f, rot=(-v, 0, sd * v * .35))
for f, v in ((1, 0), (28, 0), (31, 11), (35, -9), (39, 8), (43, -6), (47, 5), (52, -3)): Q.k(R['lamp'], f, rot=(v, v * .6, 0))
# ---- night table; clock and lamp go for a swim
Wd = Q.N_wood(); B.rbox('nt', (.72, .46, .50), (-1.72, .30, .25), Wd, None, .04); B.rbox('nd', (.60, .03, .18), (-1.72, .065, .34), W.M('NtDraw', '#ffd890', .6), None, .02); T.sphere('nk', .03, (-1.72, .03, .34), W.M('Brass', '#ffc24a', .25, .7), seg=10, ring=7)
ck = Q.clock((-1.60, .18, .50), 12); lp = Q.bedlamp((-1.95, .38, .50)); nl = W.light('NightL', (0, 0, .38), 85, '#ffb45a', .14); nl.parent = lp; lp.children[3].visible_shadow = False
for f in range(1, F + 6):
    for o, x, y, dz, ph in ((ck, -1.60, .18, -.02, 0), (lp, -1.95, .38, -.06, 1.7)):
        w = sm(30, 36, f); t = sm(30, 48, f); X, Y = x + .10 * t, y + (.45 if o is lp else -.35) * t; z = max(.50, sea.h(X, Y, f) + dz); Q.k(o, f, (X, Y, z), (9 * w * math.sin(f * .55 + ph), 10 * w * math.sin(f * .45 + ph), (12 if o is ck else 0) + 14 * t))
# ---- light: blue moon through the window, warm lamp, soft fills
mo = BT.area('MoonIn', (Q.WX + .5, 3.6, 3.9), 300, 1.6, (.45, .60, 1.0)); mo.rotation_euler = (Vector((-.4, -.6, .4)) - mo.location).to_track_quat('-Z', 'Y').to_euler()
W.light('FillB', (1.7, -1.6, 2.9), 135, '#8fa8ff', .8); W.light('FillW', (-1.7, -2.2, 2.6), 115, '#ffc08a', .7)
fl = W.face_light((.0, 0, 0), 34, '#ffd8a8', .3); 
for f in range(1, F + 6, 3): t = sm(28, 46, f); fl.location = Vector((-.75, -.75, 1.45)).lerp(Vector((.45, -1.35, 3.0)), t); fl.keyframe_insert('location', frame=f)
def path(f): t = .25 * sm(0, 50, f) + .75 * sm(14, 50, f); return Vector((-1.10, -2.10, 1.22)).lerp(Vector((.46, -3.05, 3.02)), t), Vector((-1.10, .8, 1.02)).lerp(Vector((.24, .4, 2.40)), t), 26
cam = T.camera(*path(1)[:2], 26)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); sea_fix = [setattr(k, 'interpolation', 'LINEAR') for fc in B._fcurves(sea.lin.animation_data.action) for k in fc.keyframe_points]; Q.block(s, mode, KEYF, __file__)
