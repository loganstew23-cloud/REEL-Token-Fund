"""SHOT 09 (F51): That's when I saw the footprints, coming up the stairs. Same boots as mine.
Glowing dusty boot prints come UP the stair out of the dark. I walk down beside them, turn, crouch, stamp my own boot next to the last one: the same print. I look up: whoever made them went past us.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q3 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=4, b=37, c=49); rad = math.radians
s = W.setup('stair', spp, pct); T.HAZE[:] = [B.lin('#123a80'), 9, 95, .85]
Q.well(zbot=-120); T.anim_setup(F); Q.lamps_key(1, -999, -999)
U = 1.62 / 5.15; LANE = .34; TOP = 4; pm = Q.print_mesh()
# ---- the prints: toes point UP the stair, left right left right, the last one is beside me
for k in range(0, 44):
    i = TOP + k; off = LANE + (0 if k % 2 == 0 else .36); p, rz = Q.spos(i + .11, off); W.put(pm, p, (0, 0, rad(rz + 180 + (5 if k % 2 == 0 else -5) + 3 * math.sin(k * 2.1))), (1 if k % 2 == 0 else -1, 1, 1), name=f'pr{k}').pass_index = i
for f, v in ((1, 60), (7, 46), (25, 3), (27, -8), (55, -8)): W.V.key_val(B._M['PrintG'], 'Wave', f, v)      # the glow climbs the stair, print after print, up to my feet
# ---- me
m = W.me(); Q.treads(m); lan = W.lantern(m, 'L', 170); OFF = LANE - .37 - .5 * U; hw = .5 * U
Q.stair_walk(m, 1, 23, -2, 6, OFF, 'L', lambda f: dict(la=(34, 6), le=30, head=(20, -22, 0), body=(6, -4, 0)))
def FT(i, o): return Q.spos(i, o)[0]
c4, r4 = Q.spos(4, OFF); r5 = r4 + 180
# turn round on the step (over the left shoulder), little steps
for f, t in ((24, .08), (25.5, .3), (27, .62), (29, .9), (31, 1.0)):
    Q.act(m, f, c4, r4 - 180 * t, ll=(10 * math.sin(f * 1.7), 0), rl=(-10 * math.sin(f * 1.7), 0), lk=12, rk=12, la=(40, 8), le=34, ra=(8, 10), re=20, head=(18, 10 * (1 - t) + 14, 0), body=(6, 0, 0), up=0)
rz = r4 - 180; root, _ = Q.spos(5.0, OFF); root.z = Q.spos(5)[0].z
FLp = FT(4.11, OFF + hw); FRp = FT(5.45, OFF - hw); UPF = FLp + Vector((0, 0, .26)); H1 = Q.spos(4.15, OFF + hw + .52)[0] + Vector((0, 0, .92))
def cr(f, foot, dip, body, head, expr=None, hz=0.0): Q.act(m, f, root, rz, 'stand', expr, L=H1 + Vector((0, 0, hz)), ra=(-14, 26), re=40, FL=foot, FR=FRp, dip=dip, body=(body, 0, 0), head=(head, 12, 0))
cr(33.5, FLp + Vector((0, 0, .03)), .03, 10, 18)
def sole_up(f, hip, knee, body, head):      # leg out in front: the dusty sole of my own boot faces us, right above the print
    cr(f, UPF, .0, body, head, None, .06); m.hip['L'].rotation_euler = (rad(-hip - body), 0, 0); m.kn['L'].rotation_euler = (rad(knee), 0, 0); m.key(f)
sole_up(36, 98, 8, -8, 24); sole_up(38.8, 101, 6, -9, 25)
cr(40.2, UPF, .02, 6, 16); cr(41.2, FLp, .08, 15, 14); cr(44.6, FLp, .08, 15, 12)
back = Q.spos(4.95, OFF + hw)[0]; back.z = UPF.z + .02
cr(46, back, .04, 8, 4); cr(48.5, back + Vector((0, 0, .01)), .03, 2, -18, None, .06); cr(52, back + Vector((0, 0, .01)), .03, 0, -23, None, .08)
for f, e in ((1, 420), (22, 420), (32, 150), (55, 150)): W.H['lan'].data.energy = e; W.H['lan'].data.keyframe_insert('energy', frame=f)
for f, e in ((1, 'frown'), (24, 'flat'), (36, 'determined'), (42, 'open'), (46, 'worried'), (48, 'shock')): m.face(f, e)
W.upright(lan, list(range(1, F + 3, 2)), lambda f: (6 * math.sin(f * .6) * (1 if f < 32 else .5), 0, 0))
# ---- my own print appears under the boot, dust puff
mp, _ = Q.spos(4.11, OFF + hw); mine = W.put(pm, mp, (0, 0, rad(rz))); mine.pass_index = 4 
for f, k in ((1, .001), (41, .001), (41.2, 1), (55, 1)): A.key_obj(mine, f, None, None, k)
r = random.Random(3); dm = Q.M('DustY', '#ffd05a', .9, emit=.5)
for k in range(34):
    an = r.uniform(0, 6.28); d = Vector((math.cos(an), math.sin(an), 0)); p = mp + Vector((d.x * .19, d.y * .17, .02)); o = T.sphere(f'dy{k}', 1, p, dm, seg=8, ring=6); v = r.uniform(.12, .42); sz = r.uniform(.004, .011); g = r.uniform(0, 1)
    for f, t, kk in ((1, 0, .001), (41, 0, .001), (42 + g * .5, .5, 1), (45 + g, .9, .8), (49 + g * 2, 1.05, .001)): A.key_obj(o, f, p + d * v * t + Vector((0, 0, r.uniform(.10, .22) * math.sin(min(1, t) * 2.6))), None, max(.0005, sz * kk))
# ---- light
W.light('Face', Q.spos(1.6, .5, 1.15)[0], 22, '#ffcf98', .35); W.light('Rim', Q.spos(9, -1.2, 2.6)[0], 150, '#4f8fff', .6); sl = W.light('SoleL', Q.spos(2.2, .30, .75)[0], 0, '#ffc27a', .12)
for f, e in ((1, 0), (33, 0), (36, 9), (42, 8), (47, 5), (55, 5)): sl.data.energy = e; sl.data.keyframe_insert('energy', frame=f)
W.light('Deep', Q.spos(22, -.3, 3.0)[0], 420, '#3f8fff', 1.0)
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
S = lambda i, o, h: tuple(Q.spos(i, o)[0].xy) + (-Q.RISE * i + h,)
P = [(1, S(-2.0, .95, 2.45), S(5.6, .30, 0), 24), (12, S(-1.5, .92, 2.34), S(5.1, .27, .03), 24.5), (24, S(-.5, .82, 2.14), S(4.5, .20, .12), 26), (35, S(.9, .52, 1.95), S(4.2, .14, .32), 31), (40, S(1.35, .42, 1.88), S(4.15, .13, .36), 35), (44, S(1.48, .38, 1.84), S(4.2, .12, .42), 34), (48, S(1.55, .36, 1.80), S(4.46, .09, .78), 29.5), (54, S(1.55, .36, 1.78), S(4.55, .08, .84), 29)]
for f in range(1, F + 3): loc, tgt, le = Q.catmull(P, f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
