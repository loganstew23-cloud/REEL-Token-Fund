"""SHOT 08 (F33): For a whole year, nobody saw the sky.
Porch corner in the dark: the calendar loses page after page, they fly past the lens; I sit under a blanket, my sister draws a yellow sun; lanterns go on all over the city under the ash ceiling.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 33; KEYF = dict(a=5, b=16, c=30); rad = math.radians; ez = T.ease
s = W.setup('ash', spp, pct); W.lava_sea(F=F); W.underlight(power=1.3); T.anim_setup(F); Z = -262
AW = W.puff_mat('AshWall', '#2c1f52', '#a56a9c', None, .12); PM = (W.puff_mat('PlumeHot', '#7a3350', '#ffbd9c', '#ff6420'), AW)
for k, (x, y, h, R, lk) in enumerate(((40, 220, 90, 90, 1), (-10, 330, 110, 112, 2), (120, 360, 130, 130, 2))): Q.burn_volcano(f'S{k}', (x, y, Z), h, R, k + 1, lk, F, .30, .95, 10, hi=k < 1, top_z=1.0, mats=PM)
Q.burn_volcano('B0', (-120, 600, Z), 330, 270, 8, 1, F, .3, .9, 12, hi=True, top_z=1.2, mats=PM); Q.burn_volcano('B1', (260, 560, Z), 340, 280, 9, 2, F, .3, .9, 12, hi=True, top_z=1.2, mats=PM)
Q.ash_wall(F, 700, ((1, 560), (F, 600)), 110, 6, (-60, 420), AW); Q.ash_wall(F, 210, ((1, 330), (F, 350)), 60, 9, (105, 160), W.puff_mat('AshDeck', '#2f2258', '#8a5aa8', None, .10), (34, 58), 420, 640)
# ---- the lantern city: every house has a string under its eaves, bridges too; groups 0..7 go on from near to far
CITY = [(26, 19, -2, 1, -20), (6.5, 38, 2.5, 3, 10), (34, 44, 6, 7, -20), (18, 60, -9, 5, -4), (-9, 62, 10, 6, 14), (46, 74, -6, 0, -22), (26, 86, 15, 9, -8), (3, 92, -6, 2, 6), (62, 104, 18, 4, -24), (-22, 104, 18, 8, 14), (40, 122, 4, 3, -12), (14, 126, 20, 1, 0), (-6, 150, 4, 5, 8), (70, 150, -4, 2, -20), (34, 164, 26, 6, -8), (-40, 160, 12, 7, 16), (10, 190, 14, 0, 0), (58, 196, 12, 9, -14)]
for j, o in enumerate(Q.houses(CITY, F, 4, 100)):
    d = CITY[j][1]; g = min(7, int(d / 24)); fl = 1 + (CITY[j][3] % 3 == 1); sc = 1 + d / 190; Q.lan_line((-5.0, -.75, 3.1 * fl + .1), (5.0, -.75, 3.1 * fl + .1), 7, .30, g, 1.1 * sc, o)
    for q in (-1, 1): Q.lan_line((q * 5.2, -.6, 3.1 * fl), (q * 1.2, 2.4, 3.1 * fl + 7.0), 5, .5, g, 1.0 * sc, o)
BR = [((20.2, 20.5, -1.9), (12.2, 37.5, 2.5), .9, 1), ((29, 27, -2), (32, 42, 6), 1.0, 1), ((11, 46, 2.5), (15, 57.5, -9), 1.2, 2), ((1, 44, 2.5), (-6, 60, 10), 1.4, 2), ((24, 64, -9), (42, 73, -6), 1.6, 3), ((38, 52, 6), (29, 84, 15), 2.0, 3)]; POS = []
for j, (p, q, sg, g) in enumerate(BR):
    pos = W.bridge(f'br{j}', p, q, sg); POS.append(pos); Q.lan_line(Vector(p) + Vector((0, 0, 3.0)), Vector(q) + Vector((0, 0, 3.0)), 11, 1.0, g, 1.0 + .2 * g)
    for t in (0, 1): e = pos(t); T.cyl('bp', .06, .06, 3.0, e + Vector((0, 0, 1.5)), W.M('Rope', '#e8c890', .9), seg=6)
W.city(F, 60, 5, False, False, False); r = random.Random(8)
for k in range(90): y = 90 + 260 * r.random(); Q.put(Q.lan_proto(3 + min(4, int(y / 80)), k % 4), (r.uniform(-.40, .62) * y + 8, y, r.uniform(-.10, .16) * y), (0, 0, 0), .9 + y / 120)
for j in range(4):                                                                                                 # neighbours carry lanterns over the near bridge
    c = W.folk((1, 6, 3, 0)[j], f'lw{j}'); v = .0085; Q.run_on(c, 1, F + 4, lambda f, j=j: POS[0](min(1, .12 + .20 * j + v * f)) + Vector((0, 0, .035)), 180 - 25, 24, 40, 20, .03, 3, 12, lambda f: dict(ra=(62, 8), re=28)); c.face(1, 'flat')
    e = B.empty(f'hl{j}', (0, -.05, -1.0 * c.U), c.el['R'], (rad(90), 0, 0)); Q.put(Q.lan_proto(0, j % 4), (0, 0, -.42), (0, 0, 0), 1.0, e); T.cyl(f'hs{j}', .012, .012, .3, (0, 0, -.12), W.M('Rope', '#e8c890', .9), seg=5).parent = e
# ---- porch corner: calendar, chair, my sister's drawing table
h = W.my_house(fly=True); W.porch_set(h); Q.side_deck(h); W.H['porch_fill'].data.energy = 40
T.cyl('pole', .06, .05, 3.0, (10.45, -.10, 1.9), W.M('TrimW', '#fffdf6', .5), seg=10).parent = h; W.garland((5.05, -.12, 3.30), (10.45, -.12, 3.3), 7, .20, h, 'gp', .85)
cal, pages = Q.calendar((4.62, -.10, 2.02))
CU = [Q.page_mesh(n, 2.2 + .5 * (n % 4)) for n in range(1, 11)]
def path(f):
    t = max(0, min(1, (f - 1) / 32.0)); g = .55 * t + .45 * ez(t); loc = Vector((5.10, -2.60, 2.08)).lerp(Vector((7.48, -4.22, 2.78)), g); tgt = Vector((4.98, 0, 1.94)).lerp(Vector((7.56, 0, 2.42)), g); d = (tgt - loc).normalized(); return loc, loc + d * 10, 26
def frame(f): loc, tg, _ = path(f); d = (tg - loc).normalized(); rt = d.cross(Vector((0, 0, 1))).normalized(); return loc, d, rt, rt.cross(d)
r = random.Random(2)
for n in range(10):
    f0 = 2.0 + n * 2.05; pg, fly = pages[n], Q.put(CU[n], (0, 0, 0), (0, 0, 0), .001, None, f'fly{n}'); p0 = Vector(cal.location) + Vector((0, -.05, 0)); pg.rotation_mode = 'XYZ'
    for f, ry, sc in ((1, 0, 1), (f0 - 1.5, 0, 1), (f0 - .5, -9, 1), (f0, -16, 1), (f0 + .1, -16, .001)): A.key_obj(pg, f, rot=(-14 * (ry != 0), ry, 0), scale=sc)
    loc, d, rt, up = frame(f0 + 6); L = 9.0 if n % 2 == 0 else 13.0; sx = (-1, 1, 1, -1, -1)[n % 5]
    mid, end = (loc + d * 1.75 + rt * sx * .70 + up * (.85 if n % 4 < 2 else -.80), loc - d * .3 + rt * sx * 1.9 + up * (1.7 if n % 4 < 2 else -1.6)) if n % 2 == 0 else (Vector((6.2 + .15 * n, -1.5, 3.5 + .15 * (n % 3))), Vector((12 + n * .5, 9 + n, 5.5 + n * .3)))
    A.key_obj(fly, 1, p0, (0, 0, 0), .001); A.key_obj(fly, f0 - .1, p0, (-14, -16, 0), .001); sp = [r.uniform(-1, 1) for _ in range(3)]
    for i in range(int(L) + 1):
        t = i / L; p = p0 * (1 - t) ** 2 + (mid * 2 - (p0 + end) * .5 if n % 2 == 0 else mid) * 2 * t * (1 - t) + end * t * t; A.key_obj(fly, f0 + i, p, (-14 + 200 * t * sp[0] * .6, -16 + 150 * t * sp[1], 170 * t * sp[2] * .7), 1.0)
    A.key_obj(fly, f0 + int(L) + 1, scale=.001)
rk = Q.rocker('Rock', (6.72, -1.0, .5), 14, h); m = W.me(); m.root.parent = rk; Q.blanket(rk); SZ = .46 + .49 * m.U - 2 * m.U
for f in range(1, F + 5, 4): A.key_obj(rk, f, rot=(2.6 * math.sin(f * .26), 0, 14))
mg = B.empty('mug', (0, -.45 * m.U - .07, -.84 * m.U), m.el['R']); T.cyl('mg1', .07, .06, .15, (0, 0, 0), W.M('MugR', '#e5483f', .3), seg=16).parent = mg; T.cyl('mg2', .055, .055, .01, (0, 0, .075), W.M('Cocoa', '#6b3a22', .4), seg=16).parent = mg
for f, tz, hd in ((1, 1.12, (10, 14, 0)), (8, 1.14, (8, 22, 0)), (13, 1.12, (4, 10, 0)), (19, 1.10, (-20, 4, 0)), (24, 1.10, (-30, 0, 0)), (28, 1.10, (-28, -4, 4)), (33, 1.10, (-22, -4, 5))):
    Q.act(m, f, (0, .02, SZ), 0, 'sit', None, None, None, head=hd, body=(-5, 0, 0), ra=(26 + (tz - 1.1) * 300, -20), re=70, la=(18, 4), le=62)
    q = (m.sh['R'].rotation_euler.to_matrix() @ m.el['R'].rotation_euler.to_matrix()).inverted().to_euler(); mg.rotation_euler = q; mg.keyframe_insert('rotation_euler', frame=f)
for f, e in ((1, 'tired'), (4, 'flat'), (15, 'flat'), (20, 'worried')): m.face(f, e)
Q.tailflap(m, F, 5, -8); W.light('mugL', (0, 0, 0), 0)
KX, KY = 8.02, -.98; k = W.kid(); B.rbox('dtab', (.72, .44, .06), (KX, KY - .46, .99), W.two('CrateW', '#d9a05a', '#b5793c', 3, .8), h, .02); B.rbox('dcr', (.60, .36, .46), (KX, KY - .46, .73), W.two('CrateD', '#a86f3c', '#85532a', 3, .85), h, .02)
for j, c in enumerate(('#ff4f6d', '#3f8fe8', '#5fcf62', '#ff7f3f')): T.cyl(f'cry{j}', .014, .014, .12, (KX + .27, KY - .54 + .045 * j, 1.035), W.M(f'Cry{j}', c, .5), seg=8, rot=(rad(90), 0, .4 * j)).parent = h
pp = B.empty('Draw', (KX - .02, KY - .46, 1.03)); T.box('dp', (.46, .006, .40), (0, 0, 0), W.M('Paper', '#fff8ea', .8, emit=.06)).parent = pp; SY = W.M('DrawSun', '#ffc414', .7, emit=.55); sn = T.cyl('ds', .088, .088, .004, (0, -.005, 0), SY, seg=26, rot=(rad(90), 0, 0)); sn.parent = pp
for f, q in ((1, .45), (6, .8), (10, 1)): A.key_obj(sn, f, scale=(q, q, 1))
for j in range(10):
    an = j * math.tau / 10; ry = T.box(f'dr{j}', (.062, .004, .017), (math.cos(an) * .137, -.005, math.sin(an) * .137), SY, rot=(0, -an, 0)); ry.parent = pp
    for f, q in ((1, .001 if j > 2 else 1), (4 + j * 1.2, .001 if j > 2 else 1), (5 + j * 1.2, 1)): A.key_obj(ry, f, scale=q)
def paper(f): u = ez((f - 18.5) / 6.5); return Vector((KX - .02, KY - .46 + .25 * u, 1.03 + .92 * u + .05 * math.sin(math.pi * u))), -84 + 84 * u + 5 * math.sin(f * .8) * u
for f in range(1, F + 3): p, rx = paper(f); A.key_obj(pp, f, p, (rx, 0, 0))
cr = T.cyl('cryY', .018, .018, .15, (.0, -.34 * k.U, -1.06 * k.U), W.M('CryY', '#ffd62e', .5), seg=8, rot=(rad(20), 0, 0)); cr.parent = k.el['R']; [A.key_obj(cr, f, scale=q) for f, q in ((1, 1), (18, 1), (19, .001))]
for f in list(range(1, 19, 2)) + [20, 22, 24, 26, 28, 30, 33]:
    p, rx = paper(f)
    if f < 19: w_ = f * 1.25; Rt, Lt = p + Vector((math.cos(w_) * .09, math.sin(w_) * .07, .08)), p + Vector((.17, .10, .05)); hd = (22, 6 * math.sin(f * .5), 5 * math.sin(f * .4))
    else: Rt, Lt = p + Vector((-.21, .06, -.24)), p + Vector((.21, .06, -.24)); hd = (-10, -6, 0)
    if f == 20: Rt = Rt.lerp(p + Vector((-.21, -.02, .05)), .6)
    Q.act(k, f, (KX, KY, .5), 0, 'stand', Rt, Lt, None, head=hd, body=(6 if f < 19 else -2, 0, 0))
for f, e in ((1, 'smile'), (12, 'open'), (20, 'smile'), (25, 'grin')): k.face(f, e)
# ---- black snow, light
for q, (ar, zz, n_, sz, fa) in enumerate((((5.7, 13, -2.2, 3), (-2, 7), 330, (.018, .038), .20), ((3, 26, 3, 14), (-6, 16), 700, (.03, .065), .24), ((-10, 46, 14, 36), (-14, 34), 1000, (.06, .12), .35))): W.black_snow(F, ar, zz, n_, sz, fa, q + 1, '#120c1a', (.03, 0))
Q.dust(-20, -10, .8)
W.light('calL', (5.35, -1.5, 2.9), 34, '#ffc07a', .35); W.light('lanW', (7.4, -3.0, 3.0), 95, '#ffb868', .4); W.light('rimV', (9.8, -2.6, 2.4), 45, '#8f8cff', .8)
cg = W.light('cityG', (17, 20, 9), 0, '#ff9a50', 2.5)
for f, e in ((1, 0), (9, 0), (13, 4200), (33, 4200)): cg.data.energy = e; cg.data.keyframe_insert('energy', frame=f)
wm = bpy.data.materials['WinWarm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, .16), (8, .16), (15, 1.4)): Q.key_in(wm, f, v * T.gain())
Q.lantern_look(); Q.lan_wave(7.5, 18)
cam = T.camera((0, -12, 2), (0, 0, 3), 26)
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
