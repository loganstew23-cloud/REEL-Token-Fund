"""SHOT 04 (F39): So we tied balloons to our houses, and just took off.
Our house on the last piece of garden: patchwork balloons swell up, me on the porch roof pulls the last knot, ropes go tight, the house creaks, rips out of the ground and flies. Neighbours follow.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=9, b=25, c=37); rad = math.radians; ZB = .95
s = W.setup('red', spp, pct); Q.threads(s); W.terrain(); Q.lava_plane(F); W.field([0, 1, 2, 3, 4, 6, 7, 8, 9], None, F)
r = random.Random(3)
for k in range(110):
    y = 95 + 900 * r.random() ** 1.6; x = r.uniform(-.5, .55) * (y + 90); z = W.gz(x, y); W.put(W.cottage(r.randrange(8), 1), (x, y, z - .3), (0, 0, r.uniform(-.7, .7)), 1 + y / 900) if k % 4 == 0 else W.put(W.tree_mesh(k), (x, y, z), (0, 0, k), r.uniform(1.2, 2.1) * (1 + y / 700))
h = W.my_house((0, 0, ZB), fly=True); bpy.data.objects.remove(W.H['ropes']); T.anim_setup(F)
# ================================================================ HOW THE HOUSE MOVES (local 0 = on the ground)
LIFT = [(1, 0), (19, 0), (20.5, .10), (22, .03), (24, .16), (26, .06), (27.5, .30), (29, .85), (30.5, 1.65), (32, 2.8), (34, 4.9), (36, 7.6), (38, 10.8), (39, 12.6), (41, 16.4)]
TLT = [(1, 0, 0), (19, 0, 0), (20.5, .5, -1.4), (22, -.4, 1.5), (24, .5, -1.8), (26, -.6, 1.6), (28, 1.0, -2.6), (30, -1.6, 3.4), (32, .8, -2.4), (35, -.8, 1.8), (39, .4, -1.0), (41, .2, -.6)]
def lift(f):
    for (a_, u), (b_, v) in zip(LIFT, LIFT[1:]):
        if a_ <= f <= b_: return u + (v - u) * (f - a_) / (b_ - a_)
    return LIFT[-1][1] if f > 1 else 0
# ================================================================ me on the porch roof: gather, PULL the knot @9, pat, look up, hang on, cheer
m, k = W.me(), W.kid(); m.root.parent = h; k.root.parent = h; PZ = Q.porch_z; MX, MY = 2.15, -2.35; GZ = lambda y: ZB + PZ(y) - .02
PULL = dict(ll=(16, 6), lk=22, rl=(-14, 6), rk=18)
def me_(f, rz, ex=None, x=MX, y=MY, **o): A.plant(m, f, (x, y, PZ(y)), rz, 'stand', ex, GZ(y - .12), **{**PULL, **o})
HI, MID, LO = ((132, 38), 4), ((56, -86), 6), ((44, -56), 8)          # solved so the hand sits in front of the chest centre, on the rope
def tie(f, l, r_, ex=None, **o): me_(f, 34, ex, la=l[0], le=l[1], ra=r_[0], re=r_[1], **o)
tie(1, HI, LO, 'determined', head=(-10, 6, 0), body=(-2, 6, 0)); tie(2.6, LO, HI, head=(-8, 6, 0), body=(3, -6, 0)); tie(4.2, HI, LO, head=(-10, 6, 0), body=(-2, 6, 0)); tie(5.8, LO, HI, head=(-8, 6, 0), body=(3, -6, 0)); tie(7.6, HI, HI, head=(-18, 6, 0), body=(-7, 0, 0))
tie(9, MID, MID, 'strain', head=(2, 4, 0), body=(14, 0, 0), ll=(34, 8), lk=56, rl=(-6, 8), rk=40); tie(10.6, LO, LO, head=(0, 4, 0), body=(22, 0, 0), ll=(38, 8), lk=64, rl=(-6, 8), rk=48)
me_(12.5, 30, 'grin', la=(40, 14), le=60, ra=(40, 14), re=60, head=(-4, 0, 0), body=(-4, 0, 0)); me_(15, 24, None, la=(10, 40), le=80, ra=(10, 40), re=80, head=(-24, 14, 0), body=(-8, 0, 0)); me_(19, 24, None, la=(10, 40), le=80, ra=(10, 40), re=80, head=(-26, 16, 0), body=(-8, 0, 0))
me_(20.6, 20, 'shock', la=(60, 60), le=10, ra=(50, 70), re=10, head=(-10, 0, 0), body=(10, 0, 6), ll=(24, 14), lk=40, rl=(-10, 14), rk=30); me_(22.4, 26, None, la=(70, 50), le=10, ra=(40, 70), re=10, head=(-6, 0, 0), body=(-8, 0, -8), ll=(10, 14), lk=20, rl=(-16, 14), rk=26)
me_(24.5, 30, None, la=(96, 6), le=30, ra=(20, 60), re=20, head=(-4, 0, 0), body=(6, 0, 5), ll=(20, 12), lk=36, rl=(-10, 12), rk=24)
for f, z, t in ((27, 26, 3), (29.5, 34, -6), (31, 28, 5)): me_(f, 28, 'scream' if f == 27 else None, la=(104, 4), le=34, ra=(30 + z, 60), re=20, head=(10, -6, 0), body=(8, 0, t), ll=(26, 14), lk=48, rl=(-8, 14), rk=36)
for f, q in ((33.5, 0), (35.5, 1), (37.5, 0), (39.5, 1)): me_(f, 22, 'grin' if f == 33.5 else None, la=(108, 2), le=26, ra=(20, 156 - 26 * q), re=8 + 26 * q, head=(4, -4, 4 - 8 * q), body=(0, 0, 3 - 6 * q))
for f in range(1, F + 3, 2): A.key_obj(m.tail, f, rot=(-24 - (14 if f < 28 else 40) * abs(math.sin(f * .7)), 0, 16 * math.sin(f * .6)))
for sd in 'LR': k.hip[sd].scale = (.001,) * 3
KP = [(1, 'worried', dict(la=(60, 10), ra=(60, 10), le=30, re=30, head=(-8, 24, 0))), (6, None, dict(la=(60, 10), ra=(60, 10), le=30, re=30, head=(-10, 30, 0))), (11, 'open', dict(la=(70, 14), ra=(70, 14), le=20, re=20, head=(-16, 26, 0))), (18, None, dict(la=(70, 14), ra=(70, 14), le=20, re=20, head=(-20, 10, 0))), (21, 'shock', dict(la=(80, 30), ra=(80, 30), le=20, re=20, head=(0, -10, 0), body=(10, 0, 6))), (24, None, dict(la=(80, 30), ra=(80, 30), le=20, re=20, head=(4, 0, 0), body=(10, 0, -6))), (28, 'scream', dict(la=(140, 30), ra=(140, 30), le=40, re=40, head=(8, 0, 0), body=(10, 0, 5)))] + [(f, 'grin' if f == 31 else None, dict(la=(150 if q else 120, 26), ra=(120 if q else 150, 26), le=10 + 30 * q, re=40 - 30 * q, head=(6, 0, 8 * (1 if q else -1)), body=(14, 0, 5 * (1 if q else -1)))) for f, q in ((31, 0), (32.5, 1), (34, 0), (35.5, 1), (37, 0), (38.5, 1), (40, 0))]
for f, ex, o in KP: k.at(f, (0, -.34, 3.76), 0, 'stand', ex, **{**dict(body=(8, 0, 0)), **o})
# ================================================================ BALLOONS swell, rise, pull the ropes tight; every rope is alive
BA = W.H['bal']; TOP = [Vector((-4.6, 3.4, 15.5)), Vector((5.2, 3.0, 16.8)), Vector((.3, 6.0, 23.5))]
LOW = [Vector((-4.3, 3.6, 10.2)), Vector((4.0, 2.6, 9.3)), Vector((.2, 6.2, 14.6))]; FILL = [(-9, 8), (-1, 13.5), (-22, -4)]; RISE = [(4, 18), (9, 19), (-3, 16)]
def fill(i, f): a_, b_ = FILL[i]; return T.ease((f - a_) / (b_ - a_))
def mouth(i, f):
    a_, b_ = RISE[i]; u = T.ease((f - a_) / (b_ - a_)); p = LOW[i].lerp(TOP[i] - Vector((0, 0, 1.3)), u); j = f - (19.6 + .5 * i)
    up = 0 if j < 0 else 1.3 * (1 + .16 * math.exp(-j / 3) * math.cos(j * 1.5)) if j > 1 else 1.5 * j; sw = .25 * (1 - .6 * (f > 21))
    return p + Vector((sw * math.sin(f * .33 + i * 2), sw * .6 * math.cos(f * .27 + i), up + .10 * math.sin(f * .4 + i)))
CS = [((-4.9, .1, 6.6), (-4.9, 7.9, 6.6), (0, 4, 8.7)), ((4.9, .1, 6.6), (4.9, 7.9, 6.6), (0, 4, 8.7)), ((-3, 4, 8.7), (3, 4, 8.7), (0, 4, 8.7))]
RP = [[Q.Rope(f'rp{i}{j}', .055, 8, h) for j in range(3)] for i in range(3)]; hero = Q.Rope('hero', .05, 26, h, B.mat('RopeR', '#ff5a4e', .8)); RING = Vector((MX + .62, MY - .62, PZ(MY - .62) + .16))
rg = Q.ring(.15, .035, B.mat('OvenG', '#3a2a40', .15), 16, 8); rg.parent = h; rg.location = RING; rg.rotation_euler = (rad(90), 0, rad(30)); T.cyl('rgb', .16, .20, .07, RING - Vector((0, 0, .16)), B.mat('OvenG', '#3a2a40', .15), seg=16).parent = h
def over(p):                                                                                              # the rope lies ON the big roof, never through it
    return Vector((p.x, p.y, max(p.z, 6.44 + .575 * p.y + .34))) if p.y > -.80 else p
sc = bpy.context.scene; HAND = {}
for f in range(1, 14): sc.frame_set(f); bpy.context.view_layer.update(); HAND[f] = (m.hand_world('L') + m.hand_world('R')) / 2 - Vector((0, 0, ZB))
kn = W.put(W.join([Q.ring(.10, .055, B.mat('RopeR', '#ff5a4e', .8), 14, 8), T.sphere('q', .10, (0, 0, .02), B.mat('RopeR', '#ff5a4e', .8), seg=12, ring=8)] + [T.tube('te', [(.05 * s_, 0, 0), (.20 * s_, -.04, -.02), (.26 * s_, -.05, -.18)], .04, B.mat('RopeR', '#ff5a4e', .8)) for s_ in (-1, 1)], 'Knot'), RING + Vector((0, 0, .34)), parent=h)
for f, z, q in ((1, .62, 1.7), (5, .60, 1.55), (7.5, .66, 1.8), (9, .24, .95), (10, .20, 1.12), (12, .20, 1.0)): A.key_obj(kn, f, RING + Vector((0, 0, z)), (0, 0, 20 * (f < 9)), q)
for f in range(1, F + 3):
    for i, e in enumerate(BA):
        g = fill(i, f); M_ = mouth(i, f); w = (1 - g); e.location = M_; e.rotation_euler = (rad(9 * w * math.sin(f * .9 + i) + 1.5 * math.sin(f * .3 + i)), rad(9 * w * math.cos(f * .8 + i) + (6 if i == 1 else -4) * w), 0); xy = (.70 + .30 * g) * (1 + .05 * w * math.sin(f * 1.7)); e.scale = (xy, xy * (1 + .06 * w * math.sin(f * 2.1 + 1)), max(.10, .13 + .87 * g) * (1 + .07 * w * math.sin(f * 1.9 + 2)) * (1 + .05 * math.exp(-abs(f - 20 - .5 * i) / 2)))
        for c in ('location', 'rotation_euler', 'scale'): e.keyframe_insert(c, frame=f)
        for j, ro in enumerate(RP[i]):
            if f > 26 and f % 3: continue
            dv = Vector(CS[i][j]) - M_; dv.z = 0; b = M_ + (dv.normalized() if dv.length > .6 else Vector((0, 1, 0))) * .95 + Vector((0, 0, .1)); L = (Vector(CS[i][j]) - (TOP[i])).length; ro.pts(f, Q.sag(CS[i][j], b, max(0, .42 * math.sqrt(max(0, L * L - (Vector(CS[i][j]) - b).length ** 2)) * (f < 20.5 + .5 * i))))
    b = mouth(1, f) + Vector((-.5, -.8, .1)); t = T.ease((f - 11) / 3)
    if f <= 26 or f % 3 == 0:
        if f < 14: hd = HAND[f].lerp(RING.lerp(b, .12), t); S_ = Q.sag(hd, b, (.62 - .35 * T.ease((f - 7) / 2)) * (1 - .6 * t)); hero.pts(f, [RING + Vector((0, 0, .12)), RING.lerp(hd, .5) + Vector((0, 0, .05)), hd] + S_[1:], over)
        else: hero.pts(f, Q.sag(RING + Vector((0, 0, .12)), b, max(0, .32 * (1 - (f - 14) / 6))), over)
# ================================================================ HOUSE keys (after everything local is solved)
for f, z in LIFT: h.location = (0, 0, ZB + z); h.keyframe_insert('location', frame=f)
for f, x, y in TLT: h.rotation_euler = (rad(x), rad(y), 0); h.keyframe_insert('rotation_euler', frame=f)
# ================================================================ NEIGHBOURS
for j, (i, x, y, rz, f0, sp_) in enumerate(((1, -15.5, 8, 14, 24, .22), (6, 16.5, 13, -14, 27, .24), (3, -9.0, 31, 6, 17, .20), (7, 12, 38, -10, 21, .19), (8, -27, 45, 10, 12, .16), (4, 31, 52, -8, 15, .17), (2, 2, 62, 0, 9, .14))):
    e = W.float_house(i, (x, y, ZB - .1), 1.0, rz); r2 = random.Random(j)
    for f in range(1, F + 3, 2): t = max(0, f - f0); c_ = max(0, min(1, (f - f0 + 7) / 5)); A.key_obj(e, f, (x, y, ZB - .1 + (.034 * t * t if t < 14 else .034 * 196 + .95 * (t - 14)) * sp_ / .2 + .07 * c_ * abs(math.sin(f * 1.1 + j))), (1.6 * c_ * math.sin(f * .7 + j), 2.0 * c_ * math.sin(f * .55 + j * 2), rz))
    if j < 2:
        W.crowd([(-2.2, -1.6, .02, 20), (2.4, -1.5, .02, -20)], j + 2, f'nb{j}'); [setattr(bpy.data.objects[f'nb{j}{q}'], 'parent', e) for q in (0, 1)]
# ================================================================ GROUND: islands, props, broken pipe, rim of torn earth
I1 = Q.islet('isA', (-.6, -9.6), 5.2, 2.6, 1); W.flowers([(-1.6 + .5 * j, -.5 + .3 * (j % 3)) for j in range(6)], .62, I1); I2 = Q.islet('isB', (9.6, -7.0), 4.6, 4.0, 2); W.put(W.tree_mesh(1), (10.6, -6.2, .5), (0, 0, 1), .72); W.flowers([(-.9 + .5 * j, -.9 + .35 * (j % 2)) for j in range(4)], .62, I2)
BT.mailbox('mbox', (.9, -9.5, .60), -12, '#e5483f'); W.fence(-3.2, -.2, -9.2).location.z = .50; Q.islet('isC', (-9.5, -5.0), 4.0, 3.2, 3); W.lamp('lpA', (-9.7, -5.0, .5)); Q.islet('isD', (12.5, 3.0), 4.4, 5, 4); W.put(W.tree_mesh(3), (12.4, 3.4, .5), (0, 0, 2), .95); Q.flame((12.4, 3.4, 3.2), 2.1, F, .5); Q.flame((-9.6, -4.1, .6), 1.0, F, 1.5); Q.flame((-3.1, -9.2, 1.3), .55, F, 2.5)
gn = W.put(Q.gnome(), (5.2, -9.6, .62), (0, 0, rad(20)), 1.25); W.put(Q.plate_mesh(2), (0, 0, .0), (0, 0, 1), .55, gn)
for f in range(1, F + 3, 3): A.key_obj(gn, f, (5.4 - .035 * f, -9.8 + .012 * f, .60 + .06 * math.sin(f * .5)), (6 * math.sin(f * .4), 6 * math.cos(f * .33), 20 + f))
CH = 7.9; rim = []; Dm = W.two('Dirt', '#a8683f', '#74432e', .7, .95)
for j in range(64):
    an = j * math.tau / 64 + r.uniform(-.03, .03); q = CH + r.uniform(-.1, .55); x, y = math.copysign(abs(math.cos(an)) ** .6, math.cos(an)) * q, 1.4 + math.copysign(abs(math.sin(an)) ** .6, math.sin(an)) * q; o = bpy.data.objects.new('rimr', W.K.rock_mesh(j % 6)); T.link(o); o.location = (x, y, .5 + r.uniform(-.05, .15)); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), 0); o.scale = (r.uniform(.30, .62),) * 3; o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(Dm); rim.append(o)
W.put(W.join(rim, 'Rim'), (0, 0, 0))
PI = Vector((3.4, -4.9, .3)); T.cyl('gp', .17, .17, 1.0, PI + Vector((0, 0, .1)), B.mat('Pipe0', '#8fb7c9', .4), seg=14); T.cyl('gp2', .24, .24, .16, PI + Vector((0, 0, .5)), B.mat('PipeR', '#c7dbe6', .35), seg=14)
Wm = B.mat('SprayW', '#8fdcff', .15, emit=.35); r = random.Random(9); wd = W.join([T.sphere('d', 1, (0, 0, 0), Wm, (1, 1, 1.5), seg=10, ring=8)], 'DropM')
for j in range(120): Q.fall(W.put(wd, (0, 0, 0)), 28.6 + r.uniform(0, 11), PI + Vector((0, 0, .6)), (r.uniform(-.10, .12), r.uniform(-.14, .05), r.uniform(.42, .66)), F, (0, 0, 0), r.uniform(.045, .115), .45, .034, 1.2)
for j in range(26): Q.fall(W.put(wd, (0, 0, 0)), 29.5 + r.uniform(0, 9.5), (-2.0 + r.uniform(-.1, .1), -1.2 + r.uniform(-.1, .1), max(.8, lift(30 + j * .36) - 6.4)), (r.uniform(-.05, .05), r.uniform(-.08, .02), 0), F, (0, 0, 0), r.uniform(.06, .15), .45, .034, 1.2)
# underside of our garden: stones, clods and torn roots stick out of the earth
un = []; Rt = W.two('RootM', '#c98a5a', '#7a4a30', 3, .9); PR = ((-.55, .99), (-1.3, .93), (-2.3, .78), (-3.4, .57), (-4.6, .34), (-5.6, .13))
def under(an, z): R_ = next((s0 + (s1 - s0) * (z0 - z) / (z0 - z1) for (z0, s0), (z1, s1) in zip(PR, PR[1:]) if z1 <= z <= z0), .13) * 7.6; return Vector((math.copysign(abs(math.cos(an)) ** .6, math.cos(an)) * R_, 1.4 + math.copysign(abs(math.sin(an)) ** .6, math.sin(an)) * R_, z))
for j in range(120):
    o = bpy.data.objects.new('ur', W.K.rock_mesh(j % 6).copy()); T.link(o); o.data.materials.clear(); o.data.materials.append([Dm, W.two('ChRock', '#b9a0b0', '#8a7590', 1.5, .9), W.two('Char', '#7a4634', '#3a1c26', 1.4, .95)][j % 3]); o.location = under(r.uniform(3.0, 6.5), -.7 - 4.6 * r.random()); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), 0); o.scale = (r.uniform(.14, .42),) * 3; un.append(o)
for j in range(34):
    p = under(r.uniform(3.0, 6.5), -.6 - 3.6 * r.random()); L_ = r.uniform(.7, 1.9); w1, w2 = r.uniform(-.3, .3), r.uniform(-.3, .3); un.append(T.tube('rt', [p + Vector((0, .3, .2)), p + Vector((w1 * .4, -.18, -.1)), p + Vector((w1, -.25, -L_ * .5)), p + Vector((w2, -.2, -L_))], r.uniform(.03, .065), Rt))
W.put(W.join(un, 'UnderM'), (0, 0, 0), parent=h)
# ================================================================ RIP: dirt clods, bricks, sparks, dust
cl = []
for j in range(3): me_c = W.K.rock_mesh(j).copy(); me_c.materials.clear(); me_c.materials.append(Dm); cl.append(me_c)
bk = W.join([Q.rb((.42, .20, .16), (0, 0, 0), B.mat('Brick', '#c9614a', .8), .02)], 'BrickM')
for j in range(74):
    f0 = 28 + 10.5 * r.random() ** 1.25; an = r.uniform(0, 6.28); q = r.uniform(2.5, 7.4); fz = lift(f0) + ZB - (1.0 + (7.6 - q) * .55); front = -abs(math.sin(an)) if r.random() < .6 else math.sin(an); Q.fall(W.put(cl[j % 3] if j % 5 else bk, (0, 0, 0)), f0, (math.cos(an) * q, 1.4 + front * q, max(.7, fz)), (math.cos(an) * r.uniform(.02, .13), front * r.uniform(.02, .14), r.uniform(.02, .26) if f0 < 31 else r.uniform(0, .1)), F, (r.uniform(-30, 30), r.uniform(-30, 30), 9), r.uniform(.12, .38) if j % 5 else 1.0, .4)
du = W.puff_mat('DustQ', '#8a5038', '#f0b684', '#ff7a30', .15)
for j in range(26):
    an = j * math.tau / 26; q = 7.9; x, y = math.cos(an) * q, 1.4 + math.sin(an) * q; o = W.put(W.puff_mesh(j, du), (x, y, .6), (0, 0, j), .001); f0 = 28 + (j * 7 % 5) * .35; sz = r.uniform(.34, .72)
    for t, u, g in ((-.1, 0, 0), (0, 0, .15), (2, .9, .85), (5, 1.9, 1.0), (9, 2.9, .55), (12, 3.4, .001)): A.key_obj(o, f0 + t, (x + math.cos(an) * u * 1.1, y + math.sin(an) * u * 1.1, .6 + u * .55), scale=max(.001, sz * g))
Q.sparks(F, lambda f, r: (lambda an: (math.cos(an) * 7.6, 1.4 + math.sin(an) * 7.6, .6))(r.uniform(3.4, 6.1)), 70, 7, (.22, .52), (.03, .08), (0, -.03), (8, 15), f0=30); Q.sparks(F, lambda f, r: (r.uniform(-9, 12), r.uniform(-12, -7), .5), 34, 8, (.10, .22), (.02, .045))
# ================================================================ LIGHT
W.underlight(-.0, .62, 60).location.z = .62; W.H['porch_fill'].data.energy = 330; W.light('FaceF', (4.2, -6.4, 6.2), 420, '#ffd9b0', 1.0, h); ul = W.light('RipL', (1, -4, 1.4), 0, '#ff7426', 2.0)
for f, e in ((1, 200), (27, 260), (29, 2600), (34, 2000), (39, 1500)): ul.data.energy = e; ul.data.keyframe_insert('energy', frame=f)
# ================================================================ CAMERA: one steady pull-back and tilt up; the house climbs faster than the lens
cam = T.camera((0, 0, 4), (0, 10, 4), 25)
def path(f):
    t = max(0, min(1, (f - 1) / 38.0)); v = .45 * t + .55 * T.ease(t); u = T.ease((f - 22) / 18.0)
    return Vector((5.0 + 2.2 * v, -10.7 - 9.5 * v, 5.8 - 2.0 * T.ease(t * 1.4) + 1.9 * u)), Vector((1.9 - 1.2 * v, .5, 7.7 + 1.6 * v + 5.2 * u)), 24.5 - 1.0 * v
for f in range(1, F + 3, 2): loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)
if os.environ.get('CAMX'):
    v = eval(os.environ['CAMX']); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.location = v[0]; T.aim(cam, v[1]); cam.data.lens = v[2]
W.finish(); A.render_block(s, mode, KEYF, __file__)
