"""SHOT 03 (F52): and@4 I'm@5 the@7 guy@9 who@11 missed@14 his@16 own@18 birthday@21 dinner@27 digging@31 a@35 quarter@37 out@41 of@43 a@44 drain.@46
Night street. My party waits behind the lit window (cake, balloons, four guests in hats); the camera sinks down to me: flat on the pavement in my party hat, one arm down the drain. A quarter glints; I stretch, get it, hold it up.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 52; KEYF = dict(a=5, b=37, c=50)
s = W.setup('street', spp, pct); T.anim_setup(F); Q.party_street(F); Q.cat((1.02, .62, .14), -28, F)
def path(f): t = W.sm(-3, 33, f) * .94 + (f - 1) / (F - 1) * .06; return Vector((.06, -1.05, 2.25)).lerp(Vector((.05, -2.50, 1.38)), t), Vector((0, 3.3, 2.02)).lerp(Vector((-.05, .45, .58)), t), 25
# ---- me, flat on my belly, chest on the kerb
m = W.me(party=True); U = m.U; PZ = .14
def lie(f, y=.72, ra=(100, 4), re=0, head=(-84, 0, 0), la=(148, 2), le=30, lk=0, rk=0, roll=0, expr=None):
    m.root.location = (0, y, PZ); m.root.rotation_euler = (0, 0, 0); m.pose(la=la, ra=ra, le=le, re=re, ll=(8, 5), rl=(8, 5), lk=lk, rk=rk, head=head, body=(95, 0, roll), lift=-1.24 * U); m.key(f)
    if expr: m.face(f, expr)
R1 = dict(ra=(112, -4), re=8); lie(-2, lk=70, rk=20, expr='flat', **R1)
for k, f in enumerate(range(6, 31, 6)): lie(f, y=.72 + .012 * (k % 2), lk=(20, 72)[k % 2], rk=(72, 20)[k % 2], ra=(108 + 10 * (k % 2), -4 + 5 * (k % 2)), re=(20, 2)[k % 2], head=(-84, (-6, 5)[k % 2], 0))
lie(33, y=.66, lk=60, rk=30, ra=(104, -2), re=14, head=(-80, -8, -4)); lie(37, y=.60, lk=34, rk=66, ra=(118, -2), re=0, head=(-76, -10, -7), expr='open'); lie(41, y=.58, lk=60, rk=40, ra=(118, -4), re=0, head=(-74, -8, -7), expr='flat')
lie(43, y=.60, lk=50, rk=40, ra=(120, -3), re=4, head=(-78, -6, -4)); lie(47, y=.70, lk=20, rk=70, ra=(168, 6), re=52, head=(-88, -8, 4), expr='smile'); lie(50, y=.70, lk=66, rk=24, ra=(166, 6), re=58, head=(-90, -10, 5)); lie(F + 4, y=.70, lk=20, rk=70, ra=(167, 6), re=57, head=(-90, -9, 5))
for f, x, z in ((-2, 0, 0), (12, -.4, -.4), (22, .3, .2), (31, -.6, -.9), (43, -.5, -.6), (47, -.8, .3), (F + 3, -.7, .1)): m.gaze(f, x, z)
# ---- the quarter: on the ledge, then in my hand
q = Q.quarter(.11); g = Q.glint(.17); C0 = Vector((-.28, -.30, -.26)); sc = bpy.context.scene
def hp(f): sc.frame_set(int(f)); bpy.context.view_layer.update(); return m.el['R'].matrix_world @ Vector((0, 0, -1.22 * U))
W.fkey(q, -2, location=C0, rotation_euler=(math.radians(-38), math.radians(8), .1)); W.fkey(q, 42, location=C0, rotation_euler=(math.radians(-38), math.radians(8), .1))
for f in range(43, F + 4): p = hp(f); t = W.sm(42, 45, f); W.fkey(q, f, location=C0.lerp(p, t), rotation_euler=(math.radians(-38 + 22 * t), math.radians(8), .1 + .12 * math.sin(f * .9)))
for f, v in ((-2, .15), (8, .5), (14, .1), (22, .6), (28, .1), (33, .25), (37, 1), (40, .3), (42, .001), (46, .001), (49, 1), (52, .55), (56, .8)): p = C0 + Vector((.0, -.13, .10)) if f < 43 else hp(min(f, F + 3)) + Vector((.10, -.07, .10)); W.fkey(g, f, scale=(v,) * 3, location=p, rotation_euler=(-.45, f * .035, 0))
W.face_light((.35, -1.7, 1.05), 75); W.light('Moon2', (-2.6, -3.4, 4.2), 420, '#b4c4ff', .8)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
