"""SHOT 05 (F73): Turns@4 out@9 there's@12 a@15 lake@17 on@20 top@22 of@25 the@26 clouds@27 where@38 an@40 old@43 giant@47 fishes@53 from@58 a@60 leaky@62 rowboat.@66
I burst up out of turquoise water, hanging on the hook by my hood; the camera pulls back and round: lake, lilies, reeds, clouds, then the giant in his patched rowboat, the rod bending over me. Three leaks squirt@62, he plugs one with his thumb.
usage: python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 73; KEYF = dict(a=9, b=34, c=71)
s = W.setup('lake', spp, pct); T.anim_setup(F); rad = math.radians
B.mat('JetW', '#a4f0fb', .08, emit=.22)
# ---- the giant: his rod tip is straight above me (me = x 0, y 0)
g = W.fisher(rz=52, rod_=False); G = g.g; W.hand(G, None, 'R', .95); g.rod = W.rod(G, 'R', 118); g.rod.root.rotation_euler = (rad(134), 0, rad(-46)); bpy.context.view_layer.update(); tip = g.rod.tip.matrix_world.translation.copy(); g.root.location -= Vector((tip.x, tip.y, 0)); bpy.context.view_layer.update()
hd = G.neck.matrix_world.translation.copy(); print('tip', g.rod.tip.matrix_world.translation, 'head', hd, 'boat', g.root.location)
W.lake(F, keep=lambda x, y: math.hypot(x, y) > 26 and (Vector((x, y)) - g.root.location.xy).length > 84)
for x, y, r, rz, c in ((-9, 13, 4.2, 1, '#ff7ab8'), (12, 9, 3.4, 3, None), (-17, 24, 6, 2, '#fff4e0'), (6.5, -4.5, 1.8, 2, '#ffb03a'), (-6.2, -5.2, 1.5, 5, '#ff7ab8'), (22, 26, 7, 4, '#ffb03a')): W.pad((x, y, .06), r, rz, c)
# ---- hook + me: burst out of the water, hoisted up, hang and turn a little
HX = -.52; h = W.hook(bill_=False, line_=tip.z - 7.8); zs = ((-3, .7), (1, 2.3), (4, 5.6), (7, 7.5), (10, 8.1), (13, 7.8), (18, 8.4), (40, 12.6), (58, 16.2), (68, 17.4), (F + 4, 17.6))
for f, z in zs: W.fkey(h.root, f, location=(HX, 0, z))
sw = lambda f: 3.2 * math.exp(-max(0, f - 8) / 34) * math.sin((f - 8) * math.tau / 15)
RZ = lambda f: -40 - 4 * W.sm(14, 64, f)
for f in range(-3, F + 5, 2): W.fkey(h.root, f, rotation_euler=(0, rad(sw(f)), rad(RZ(f) + 40)))
def bend(f): s.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return h.root.matrix_world @ (h.bend - Vector((0, 0, .045)))
m = W.me(); Q.hood(m); Q.peak(m, -3, 1)
for f in range(-3, F + 5, 2):
    k = math.sin(f * .55) * (1 - .75 * W.sm(8, 34, f)); u = 1 - W.sm(2, 14, f); up = W.sm(40, 50, f)
    Q.hang(m, f, bend(f), RZ(f), (3 * k, sw(f - 2) * 1.2), la=(8 + 6 * k + 30 * u, 16 + 40 * u), ra=(4 - 6 * k + 30 * u, 16 + 40 * u), ll=(8 + 9 * k, 4), rl=(-2 - 9 * k, 4), lk=16 + 8 * k, rk=12 - 6 * k, head=(6 - 8 * W.sm(10, 18, f) - 12 * up, 16 * W.sm(18, 26, f) - 28 * W.sm(30, 40, f) + 4 * up, 0))
for f, e in ((-3, 'sleep'), (6, 'open'), (13, 'flat'), (17, 'smile'), (40, 'flat'), (47, 'open')): m.face(f, e)
Q.note(m, -3, F + 4, F=F)
Q.splash((0, 0, 0), 1, 1.25, 60, seed=3); feet = {}
def foot(f):
    k = int(f)
    if k not in feet: s.frame_set(k); bpy.context.view_layer.update(); feet[k] = [m.kn[d].matrix_world @ Vector((0, 0, -1.05 * m.U)) for d in 'LR'] + [m.el[d].matrix_world @ Vector((0, 0, -1.1 * m.U)) for d in 'LR']
    return feet[k]
Q.drip(foot, 9, 60, 34)
# ---- the giant acts: looks at the catch, water squirts in, thumb on it
for j, (jt, sc, pos) in enumerate(zip(g.jets, (1.75, 2.35, 2.5), ((13, -14, 3.9), (4, -31, 4.5), (4, -47, 7)))):
    jt.location = pos
    t = 60 + j * 1.5; W.fkey(jt, t, scale=(.001,) * 3); W.fkey(jt, t + 2, scale=(sc * .9, sc * .9, sc * 1.12)); W.fkey(jt, t + 3.5, scale=(sc,) * 3); [W.fkey(jt, t + 3.5 + q, scale=(sc, sc, sc * (1 + .05 * (-1) ** (q // 2)))) for q in range(2, 14, 2) if j or q < 5]
W.fkey(g.jets[0], 68, scale=(1.75,) * 3); W.fkey(g.jets[0], 69.5, scale=(1.6, 1.6, .35)); W.fkey(g.jets[0], F + 3, scale=(1.5, 1.5, .25))
base = dict(ra=(48, 10), re=42, lk=78, rk=78)
for f, hh, la, le in ((1, (8, -14, 0), (24, 14), 40), (30, (8, -14, 0), (24, 14), 40), (44, (10, -18, 2), (24, 14), 40), (52, (12, -18, 0), (26, 14), 42), (61, (12, -16, 0), (26, 14), 42), (65, (17, 10, 0), (66, 6), 24), (68.5, (14, 8, 0), (38, 4), 14), (70, (14, 8, 0), (41, 4), 14), (F + 3, (13, 6, 0), (39, 4), 14)): G.sit_at(W.seat(), 0, 'sit', f, None, head=hh, la=la, le=le, **base)
G.face(1, 'smile'); G.face(62, 'flat'); G.face(69, 'smile'); [G.gaze(f, x, z) for f, x, z in ((40, -.6, 0), (60, -.6, 0), (62, .5, -.6), (F + 3, .5, -.5))]
W.face_light((-2.6, -2.8, 6.2), 90)
# ---- camera: calm pull back + a quarter arc, me stays in the lower third while boat and giant rise behind me
gd = Vector((hd.x, hd.y, 0)).normalized(); az1 = math.atan2(gd.x, gd.y) + rad(17); az0 = az1 + rad(68)
def path(f):
    t = W.sm(3, 64, f) * .92 + (f - 1) / (F - 1) * .08; az = az0 + (az1 - az0) * t; d = Vector((math.sin(az), math.cos(az), 0)); r = 5.2 + 8.4 * t; l = -d * r + Vector((0, 0, 2.6 + 7.6 * W.sm(8, 66, f))); e = rad(9 + 5 * t); y = az - rad(8 * t); return l, l + Vector((math.sin(y) * math.cos(e), math.cos(y) * math.cos(e), math.sin(e))) * 10, 24
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
