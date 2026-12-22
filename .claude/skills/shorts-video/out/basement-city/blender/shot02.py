"""SHOT 02 (4.32-11.40 s, F85): In 1963, a man in Turkey really found one. About 18 floors deep, with room for 20,000 people.
TRUE STORY. A man in a small stone cellar hits the wall, it falls away into the dark, he leans in with his oil lamp. The lens goes through the gap and sinks past 18 carved floors full of people. At the very bottom one last lamp goes out.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 85; KEYF = dict(a=20, b=33, c=72); rad = math.radians; GIANT = (30.0, .62, 34.0)   # distance, how far down the frame (1 = bottom edge), body height
s = W.setup('old', spp, pct); T.anim_setup(F)
last = Q.cutaway(F); Q.depth_dark(-34, -58); Q.cellar(); w = Q.stone_wall()
# ---- the wall: three hits, then it falls away from us into the dark
HP = (.05, 1.05); HITS = (6, 12, 18); FALL = 19.5
W.burst(w, FALL, F, .50, hit=HP, floor=0, edge=.45, crumbs=0)
for o, p in w['loose']:
    d = math.hypot(p.x - HP[0], p.z - HP[1])
    for i, h in enumerate(HITS):
        k = max(0, 1 - d / 1.5) * (.012 + .012 * i)
        for f, q in ((h - .5, 0), (h + .5, 1), (h + 2, .45)): A.key_obj(o, f, p + Vector((0, k * q * 2.2, -k * q * .5)), (k * q * 160, 0, k * q * 110 * (1 if p.x > HP[0] else -1)))
for i, h in enumerate(HITS): Q.soft_dust(h, (HP[0], -.25, HP[1]), F, 7, reach=.6, size=.13, seed=20 + i)
Q.soft_dust(FALL, (.6, .25, .7), F, 20, reach=1.7, size=.36, seed=5, dirv=(0, .9, 0)); Q.soft_dust(FALL + 1.5, (.6, -.35, .25), F, 9, reach=1.1, size=.22, seed=6)
for o, _ in w['loose']: B.show(o, 1, True); B.show(o, FALL + 27, False)
# ---- the man
m = Q.man63(); pk = Q.pickaxe(); BT.hold(m, pk, 'R', (0, -.05, -.86), (rad(45), 0, 0)); X, Y, RZ = -.72, -.80, 122
def P(f, ex=None, x=X, y=Y, rz=RZ, **k): b = k.get('body', (0,))[0]; k.setdefault('ll', (b + 8, 0)); k.setdefault('rl', (b - 14, 0)); k.setdefault('lk', 8); k.setdefault('rk', 6); A.plant(m, f, (x, y, 0), rz, 'stand', ex, None, **k)
def tilt(f, a): pk.rotation_euler = (rad(a), 0, 0); pk.keyframe_insert('rotation_euler', frame=f)
UP = dict(ra=(152, 4), re=26, la=(144, -20), le=30, body=(-10, -6, 0), head=(-2, -26, 0)); DN = dict(ra=(50, -4), re=6, la=(54, -30), le=22, body=(14, 8, 0), head=(-2, -22, 0)); BK = dict(ra=(86, 0), re=20, la=(84, -24), le=34, body=(4, 2, 0), head=(0, -30, 0))
# stand exactly so far from the wall that the spike bites into it
P(1, None, **DN); tilt(1, 16); bpy.context.view_layer.update(); tp = pk.matrix_world @ Vector((0, -.71, -.44)); X += HP[0] - tp.x; Y += -.20 - tp.y; HZ = tp.z; print('spike', [round(v, 2) for v in tp], 'man', round(X, 2), round(Y, 2))
P(1, 'flat', **BK); tilt(1, 40); P(3.5, None, **UP); tilt(3.5, 48)
for i, h in enumerate(HITS):
    P(h, None, **DN); tilt(h, 16); P(h + 1, None, **dict(DN, body=(16, 9, 0))); tilt(h + 1, 14)
    if i < 2: P(h + 4, None, **UP); tilt(h + 4, 48)
P(21, 'open', **dict(BK, body=(-6, 0, 0), head=(-6, -34, 0))); tilt(21, 40)
# he drops the pickaxe (a free copy falls), grabs the oil lamp from the stool beside him with his near hand and holds it into the gap
Q.frame(21); M0 = pk.matrix_world.copy(); p2 = Q.pickaxe('PickFree'); p2.rotation_mode = 'QUATERNION'; q0 = M0.to_quaternion(); q1 = Vector((0, -1, 0)).rotation_difference(Vector((.62, -.78, 0))) @ __import__('mathutils').Quaternion((0, 1, 0), rad(82))
for f, l, k, dz in ((1, 0, 0, 0), (21, 0, 0, 0), (22.5, .3, .35, 0), (24.5, 1, 1, 0), (25.3, 1.04, 1, .05), (26.2, 1.06, 1, 0)): p2.location = M0.translation.lerp(Vector((-.36, -.80, 0)), l); p2.location.z = [M0.translation.z, .85 * M0.translation.z, .045 + dz][0 if f <= 21 else 1 if f < 23 else 2]; p2.rotation_quaternion = q0.slerp(q1, k); p2.keyframe_insert('location', frame=f); p2.keyframe_insert('rotation_quaternion', frame=f)
for q in pk.children_recursive: B.show(q, 1, True); B.show(q, 21, False)
for q in p2.children_recursive: B.show(q, 1, False); B.show(q, 21, True)
P(23.5, 'open', x=X - .12, y=Y - .12, ra=(60, 40), re=70, la=(60, 40), le=80, body=(-9, 0, 0), head=(-6, -44, 0))
ST = Vector((-.62, -1.38, 0)); W.put(W.join([T.cyl('s', .24, .24, .06, (0, 0, .67), W.wood(), seg=18)] + [T.cyl('l', .03, .03, .66, (math.cos(k * 2.1) * .15, math.sin(k * 2.1) * .15, .33), W.wood(), seg=8) for k in range(3)], 'Stool'), ST); LP = ST + Vector((0, 0, .70)); e, ol = Q.oil_lamp()
GX, GY, RG = -1.22, -1.02, 88; m.root.location = (GX, GY, 0); m.root.rotation_euler = (0, 0, rad(RG)); q = dict(body=(14, -14, 0), head=(12, -20, 0), la=(6, 16), le=20, ll=(22, 0), rl=(2, 0), lk=10, rk=8); A.plant(m, 27, (GX, GY, 0), RG, 'stand', None, None, **q); b = A.reach_grid(m, 'R', LP + Vector((0, 0, .10)), range(-20, 111, 8), range(-30, 91, 10), (0, 15, 30, 50), **q); A.plant(m, 27, (GX, GY, 0), RG, 'stand', None, None, ra=(b[1], b[2]), re=b[3], **q); bpy.context.view_layer.update(); d_ = LP + Vector((0, 0, .10)) - m.hand_world('R'); GX += d_.x; GY += d_.y; print('reach', b, 'shift', [round(v, 2) for v in d_], 'root', round(GX, 2), round(GY, 2))
P(26.5, 'open', x=GX, y=GY, rz=RG, ra=(b[1], b[2]), re=b[3], **q); P(27.5, None, x=GX, y=GY, rz=RG, ra=(b[1], b[2]), re=b[3], **q)
P(30, None, x=(GX - .22) / 2, y=(GY - .36) / 2, rz=138, ra=(80, 14), re=40, la=(16, 14), le=24, body=(6, 0, 0), head=(-2, -14, 0), ll=(34, 0), rl=(-20, 0), lk=14, rk=22)
for f, h, u in ((33, -30, 96), (38, -20, 98), (43, -4, 95), (60, 0, 93)): P(f, None, x=-.22, y=-.36, rz=164, ra=(u, 4), re=6, la=(24, 24), le=40, body=(17, 6, 0), head=(-8, h, 0), ll=(36, 0), rl=(4, 0), lk=24, rk=0)
Q.carry(e, m, 'R', 27.5, F + 2, rest=LP, off=(0, 0, .10), swing=.12, blend=1.0)
Q.key_light(ol, [(f, 1 + .10 * math.sin(f * 2.3) + .06 * math.sin(f * 5.1)) for f in range(1, F + 2, 2)])
# ---- the hen: pecks, then runs from the noise
hn = W.put(Q.hen_mesh(), (.95, -1.7, 0), (0, 0, 0))
for f, x, y, z, rx, rz in ((1, 1.0, -1.75, 0, 0, 60), (3, 1.0, -1.75, 0, 38, 60), (4.5, 1.0, -1.75, 0, 0, 60), (6.5, 1.0, -1.75, .10, -8, 40), (8, .98, -1.80, 0, 0, 20), (11, .98, -1.80, 0, 34, 20), (12.5, .98, -1.8, .12, -6, 0), (14, .96, -1.86, 0, 0, -10), (19, .96, -1.86, 0, 0, -10), (20.5, .90, -2.05, .35, -18, -30), (22.5, .60, -2.5, .0, 0, -50), (24, .25, -2.8, .14, -8, -55), (26, -.15, -3.1, 0, 0, -60), (28, -.6, -3.4, .12, -8, -62), (31, -1.4, -3.8, 0, 0, -62), (36, -2.0, -4.6, 0, 0, -40)): A.key_obj(hn, f, (x, y, z), (rx, 0, rz))
# ---- a bucket on a rope goes down with us, a second hen looks out of it
RP = Vector((1.62, 6.3, 0)); bk = B.empty('Bucket', RP); W.put(W.join([Q.loft([(0, 0), (.22, 0), (.29, .42), (.26, .42), (.2, .04), (0, .04)], W.wood('Bkt', '#c98a4c', '#96602f'), 20), T.tube('bh', [(math.cos(t) * .28, 0, .40 + math.sin(t) * .34) for t in [math.pi * j / 10 for j in range(11)]], .016, W.Ir())] + [T.tube('bb', [(math.cos(k * math.tau / 24) * q, math.sin(k * math.tau / 24) * q, z) for k in range(25)], .014, W.Ir()) for q, z in ((.245, .10), (.285, .33))] + [T.cyl('rp', .022, .022, 70, (0, 0, 35.72), W.M('Rope', '#e8c890', .9), seg=8)], 'BucketM'), (0, 0, 0), parent=bk); h2 = W.put(Q.hen_mesh(), (0, 0, .20), (0, 0, rad(-30)), 1.15, bk)
for f in range(40, F + 3, 4): A.key_obj(h2, f, rot=(0, 0, -30 + 28 * math.sin(f * .55)))
# ---- the last lamp at the bottom goes out
out = [(1, 1), (74, 1), (74.8, .35), (75.6, 1), (76.6, .2), (77.2, .75), (78, .0), (88, .0)]; Q.key_light(W.H['last'], out); Q.key_glow('GlowLast', [(f, max(k, .02)) for f, k in out]); Q.key_glow('GlowHalo', out)
# ---- light
W.light('Day', (2.2, -4.2, 2.3), 330, '#6a9cff', .5); W.light('Cool', (6, 6, -20), 9000, '#5a7aff', 2.0); W.light('Fill', (.9, -3.4, 2.3), 45, '#ffd09a', .5); g = W.light('Gap', (.8, 1.8, 1.4), 160, '#ff9a4a', .6); Q.key_light(g, [(1, .2), (FALL, .2), (24, 1), (87, 1)])
P_ = [(1, (1.50, -4.60, 1.50), (-.34, 0, 1.02), 22), (20, (1.44, -4.28, 1.50), (-.36, 0, 1.02), 22), (34, (1.30, -3.35, 1.50), (-.02, 1.8, .92), 22), (41, (1.16, -1.62, 1.48), (.24, 8.0, -.6), 22), (47, (.86, .62, 1.30), (.30, 14, -3.4), 22), (52, (.76, 2.0, -1.2), (.24, 18, -7.0), 22), (64, (.50, 2.3, -11.6), (.06, 18.5, -18.8), 22), (76, (.32, 2.3, -25.0), (0, 18.5, -34.2), 22), (87, (.20, 2.3, -37.2), (0, 18.5, -48.2), 22)]
path = Q.catmull(P_); Q.cam_path(P_, F)
for f in range(1, F + 3, 2): z = path(max(f, 44))[0].z; A.key_obj(bk, f, RP + Vector((.05 * math.sin(f * .21), .04 * math.cos(f * .17), min(-.6, z * .985) - 1.75 )), (2 * math.sin(f * .21), 0, f * 1.1))
# ---- in the black below the last floor the stone giant (shot 1) opens its eyes when the last lamp is out
Q.frame(F); cam = s.camera; fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=s)]; o_ = cam.matrix_world.translation; mid = (fr[0] + fr[1] + fr[2] + fr[3]) / 4
dn = ((fr[1] + fr[2]) / 2 - mid); TG = o_ + (mid + dn * GIANT[1] - o_).normalized() * GIANT[0]; print('giant eyes at', [round(v, 1) for v in TG])
L0 = {o for o in bpy.data.objects if o.type == 'LIGHT'}; GD = B.flat('GiantDark', '#0a1026') if hasattr(B, 'flat') else B.glow('GiantDark', '#0a1230', .35); gi = W.statue(TG, GIANT[2], 0, dict(ra=(4, 6), la=(4, 6), head=(-30, 0, 0))); bpy.context.view_layer.update(); ey = [o for o in gi.root.children_recursive if '.f_eyes_e' in o.name]; c_ = sum((o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8) for o in ey), Vector()) / len(ey)
gi.root.animation_data_clear(); gi.root.location = Vector(gi.root.location) + TG - c_
for o in gi.root.children_recursive:
    if o.type == 'LIGHT' or o.name.startswith(('StG', 'StC')): o.hide_render = True
W.statue_eyes(79, 80.6)
for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o not in L0]: print('giant light off', o.name, o.data.energy); bpy.data.objects.remove(o)   # his lamp must not tint the city
for o in gi.root.children_recursive:      # only the eyes and a faint dark shape: nothing of him before the lamp is out
    if o.type == 'MESH' and '.f_eyes_e' not in o.name: o.data.materials.clear(); o.data.materials.append(GD)
    if o.type == 'MESH': B.show(o, 1, False); B.show(o, 78.5, True)
W.finish(); A.render_block(s, mode, KEYF, __file__)
