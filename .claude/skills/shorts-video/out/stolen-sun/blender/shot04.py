"""SHOT 04 (F42): The@4 clouds@6 had@10 frozen@13 solid,@19 so@29 I@31 could@31 walk@34 on@37 them.@38
A round hole in a frozen cloud, the town glows far below. I climb out of it on my endless ladder, hand over hand, step onto the cloud, stamp twice (@15 and @19: ice rings, chips) and walk off with my arms out while the frozen sky-land opens behind me.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 42; KEYF = dict(a=9, b=20, c=40); rad = math.radians; rr = random.Random(5); lerp = Q.lerp; cz = W.cz
s = W.setup('cloud', spp, pct); T.anim_setup(F); HX, HY, R = 0.0, 2.0, 2.2
# ---- ladder: leans on the near rim, foot far below
u = Vector((-.22, -.975, 0)).normalized(); RIM = Vector((HX, HY, .10)) + u * R * .93; dn = (-u * math.cos(rad(72)) - Vector((0, 0, 1)) * math.sin(rad(72))).normalized(); TOP = RIM - dn * .85
ld = Q.ladder(15.0); X = Vector((-u.y, u.x, 0)); ld.matrix_world = Matrix.Translation(TOP) @ Matrix((X, dn, X.cross(dn))).transposed().to_4x4(); LP = lambda d, x=0.0: TOP + dn * d + X * x      # point on the ladder d metres below its top
for f, v in ((1, .8), (2.5, -.5), (4, .7), (6, -.5), (8, .5), (10, -.3), (12, .3), (14, 0), (42, 0)): ld.rotation_mode = 'XYZ'; b0 = ld.rotation_euler.copy() if f == 1 else b0; ld.rotation_euler = (b0.x, b0.y + rad(v), b0.z); ld.keyframe_insert('rotation_euler', frame=f)
# ---- me: hand over hand out of the hole
me = W.me(); U = me.U; RZ = math.degrees(math.atan2(u.x, -u.y)); G = lambda x, y: cz(x, y) + .01
def climb(f, z, up_l, up_r, leg, ex=None, off=.33, head=(-14, 18, 0), body=(6, 0, 0)):
    """Feet height z; each hand grips a rail up_l / up_r metres above the shoulders."""
    dz = (TOP.z - (z + 1.0)) / -dn.z; q = LP(dz) - u * off; me.root.location = (q.x, q.y, z); me.root.rotation_euler = (0, 0, rad(RZ)); st = dict(ll=(34 if leg > 0 else 6, 4), rl=(6 if leg > 0 else 34, 4), lk=62 if leg > 0 else 14, rk=14 if leg > 0 else 62, head=head, body=body); arms = {}
    for sd, h in (('L', up_l), ('R', up_r)):
        k1, k2 = ('la', 'le') if sd == 'L' else ('ra', 're'); d = max(.03, (TOP.z - (z + 3.75 * U + h)) / -dn.z); mi, fw, ou, be = A.reach_grid(me, sd, LP(d, .27 if sd == 'L' else -.27) - u * .05, range(20, 176, 12), range(-30, 31, 10), (0, 25, 50, 75, 100, 125), **st); arms[k1], arms[k2] = (fw, ou), be
        if mi > .08: print('hand miss', f, sd, round(mi, 2))
    me.pose(**st, **arms); me.key(f)
    if ex: me.face(f, ex)
climb(-1, -1.68, .30, -.02, 1, 'open'); climb(1, -1.50, .12, .32, -1); climb(3, -1.22, .34, .06, 1, 'open', head=(-14, 30, 0)); climb(5, -.92, .08, .34, -1, 'shock', head=(-8, 38, 0)); climb(7, -.60, .32, .04, 1, None, head=(-4, 34, 0)); climb(9, -.28, .02, .28, -1, None, head=(-2, 8, 0)); climb(11, .05, .10, -.05, 1, 'open', head=(6, 12, 0), body=(12, 0, 0))
S0 = Vector((.72, -1.14, 0)); S0.z = G(S0.x, S0.y); PL = lambda f, p, rz, ex=None, **k: A.plant(me, f, tuple(p), rz, 'stand', ex, **k)
PL(13, (.22, -.42, .44), 4, None, la=(40, 60), le=20, ra=(30, 50), re=30, ll=(58, 4), lk=60, rl=(-6, 4), rk=20, head=(22, 0, 0), body=(8, 0, 0)); 
def G_(f, rz=14, ex=None, p=S0, **k): PL(f, p, rz, ex, **k)
BAL = dict(la=(8, 62), ra=(8, 62), le=22, re=22)
G_(15, ex='meh', la=(16, 40), ra=(16, 40), le=30, re=30, head=(18, 0, 0), body=(6, 0, 0))
# stamp 1 (right foot) @16.5, stamp 2 (left foot, harder) @19
G_(15.7, rl=(62, 2), rk=74, la=(20, 54), ra=(4, 54), le=24, re=24, head=(14, -4, 0), body=(-4, 0, 4)); G_(16.6, 14, None, la=(6, 34), ra=(16, 34), le=30, re=30, head=(18, -4, 0), body=(10, 0, -3), ll=(10, 0), lk=20, rl=(10, 0), rk=20); G_(17.3, la=(8, 40), ra=(8, 40), le=26, re=26, head=(12, 0, 0), body=(4, 0, 0))
G_(18.2, ll=(76, 2), lk=88, la=(-10, 70), ra=(40, 70), le=30, re=30, head=(12, 6, 0), body=(-8, 0, -5)); G_(19, 14, 'determined', la=(26, 40), ra=(-6, 40), le=36, re=36, head=(18, 4, 0), body=(14, 0, 3), ll=(16, 0), lk=32, rl=(16, 0), rk=32); G_(20.2, la=(10, 34), ra=(10, 34), le=26, re=26, head=(12, 4, 0), body=(4, 0, 0))
G_(23, 14, 'open', la=(8, 26), ra=(8, 26), le=24, re=24, head=(10, 0, 0), body=(2, 0, 0)); G_(25.5, 16, 'grin', la=(14, 36), ra=(14, 36), le=54, re=54, head=(-4, -2, 4), body=(-3, 0, 0), lift=0); G_(28, 26, None, la=(10, 40), ra=(10, 40), le=40, re=40, head=(-6, -10, 0), body=(-2, 0, 0))
# careful walk, arms out, then steadier, looking up in wonder
S1 = Vector((2.15, -1.95, 0)); HD = 52; k = 0
for f in (30, 32, 34, 36, 38, 40, 42, 44):
    t = (f - 30) / 14; p = S0.lerp(S1, t); p.z = G(p.x, p.y); sg = (1, 0, -1, 0)[k % 4]; wb = (1 - t) * (10 if k % 2 else -10); arms = dict(la=(6 + wb, lerp(84, 44, t)), ra=(6 - wb, lerp(84, 44, t)), le=lerp(6, 20, t), re=lerp(6, 20, t))
    A.plant(me, f, tuple(p), HD if f > 30 else 40, 'stand', {30: 'open', 36: 'shock', 40: 'grin'}.get(f), ll=(sg * 26, 2), rl=(-sg * 26, 2), lk=8 if sg > 0 else (40 if sg < 0 else (8 if k % 4 == 1 else 36)), rk=8 if sg < 0 else (40 if sg > 0 else (36 if k % 4 == 1 else 8)), body=(2, sg * 3, wb * .7), head=(lerp(3, -16, T.ease((f - 31) / 7)), lerp(-22, -44, T.ease((f - 30) / 4)), -wb * .5), **arms); k += 1
# ---- the frozen land
gr = W.cloudland(fine=.5, near=(-11, 11, -8, 14)); Q.soft_cracks(W.cloud_ice()); Q.cut_hole(gr, HX, HY, R); Q.city_below(); W.aurora(F)
Q.ring_fx((S0.x - .16, S0.y - .06, cz(S0.x, S0.y)), 16.6, .95, 'r1', (HX, HY, R)); Q.ring_fx((S0.x + .20, S0.y - .08, cz(S0.x, S0.y)), 19, 1.9, 'r2', (HX, HY, R))
C = W.cloud_ice()
for k, (x, y, sz) in enumerate(((-3.3, 4.7, .8), (-4.1, 3.4, .55), (3.6, 4.2, .75), (4.6, 5.6, 1.2), (-4.9, 6.6, 1.5), (1.2, 5.9, .45), (-3.9, -.6, .6), (4.9, 1.5, .8))): q = W.put(W.puff(k, C), (x, y, cz(x, y) + sz * .12), (0, 0, k * 1.3)); q.scale = (sz * 1.25, sz * 1.1, sz * .8)
Q.crystals((.10, -1.95, cz(.10, -1.95) - .03), .46, 3); Q.crystals((3.25, -1.0, cz(3.25, -1.0) - .03), .85, 9, 11); Q.crystals((-3.0, .3, cz(-3, .3) - .03), 1.1, 4, 12); Q.crystals((3.7, 1.7, cz(3.7, 1.7) - .03), 1.0, 5, 10); Q.crystals((2.9, 6.5, cz(2.9, 6.5) - .03), 1.5, 6, 12); Q.kite((-2.6, 5.7, cz(-2.6, 5.7) + 1.05), (8, 22, 18), 1.15)
bl = W.blimp((-27, 92, 11.5), rz=62, s=1.0); bl.rotation_euler = (rad(-9), rad(7), rad(62))
Q.snow_air(F, box=(-7, 8, -2.0, 24, -.2, 9), n=520, fall=.05, r=(.006, .017), c='#eafcff')
# ---- light
W.light('HoleGlow', (HX, HY + .3, -1.3), 260, '#ffae52', .9); fl = W.light('FaceL', (1.5, -3.6, 2.5), 80, '#ffd9b0', .6)
for f, p, v in ((1, (.6, -2.4, 1.9), 46), (12, (1.2, -3.4, 2.4), 70), (44, (2.9, -4.4, 2.8), 95)): fl.location = p; fl.data.energy = v; fl.keyframe_insert('location', frame=f); fl.data.keyframe_insert('energy', frame=f)
W.light('Rim', (-3.2, 3.6, 3.4), 160, '#59f0c8', .8)
def path(f): t = T.ease((f - 1) / (F - 1)) * .6 + (f - 1) / (F - 1) * .4; return Vector((.95, -4.3, 2.15)).lerp(Vector((1.5, -6.95, 3.8)), t), Vector((0, 2.2, .95)).lerp(Vector((1.0, 7.0, 2.3)), t), 25
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.threads(s); W.finish(); A.render_block(s, mode, KEYF, __file__)
