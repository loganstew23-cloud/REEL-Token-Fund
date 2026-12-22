"""SHOT 10 (F40): After floor one hundred, the lamps turned on before I got there.
The stair runs down round a huge dark well. The wall lamps ahead of me are off; at 'turned on' they pop on one by one, faster and faster, running away down the spiral.
I stop with one foot in the air. Behind me the lamps go off one by one.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q3 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 40; KEYF = dict(a=4, b=30, c=39); rad = math.radians
s = W.setup('stair', spp, pct); T.HAZE[:] = [B.lin('#0f3478'), 14, 170, .80]
Q.well(zbot=-190, arms='all'); T.anim_setup(F)
FR = [(1, 0), (21.6, 0), (22.2, 1), (24.4, 1), (25, 2), (26.4, 2), (27, 3), (28, 4), (29, 6), (30, 8.5), (32, 16), (34, 29), (36, 48), (38, 76), (40, 112), (42, 130)]; BK = [(1, -6), (13, -6), (13.6, -5), (18.5, -5), (19, -4), (25.5, -4), (26, -3), (31, -3), (31.5, -2), (36, -2), (36.5, -1), (42, -1)]
for f, v in FR: Q.lamps_key(f, v)
for f, v in BK: Q.lamps_key(f, None, v)
for n in ('WellSt', 'WellStep', 'WellNose', 'WLamp'):
    for fc in B._fcurves(B._M[n].node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
val = lambda K_, f: next((p[1] + (q[1] - p[1]) * (f - p[0]) / (q[0] - p[0]) for p, q in zip(K_, K_[1:]) if p[0] <= f <= q[0]), K_[-1][1])
cl = lambda x: max(0.0, min(1.0, x))
for n in (-1, 0, 1):        # the three lamps round me also cast real light and shadows
    p = Q.spos(Q.LAMPK + n * Q.SEG, Q.WW / 2 - .75)[0]; p.z = -Q.RISE * (Q.LAMPK + n * Q.SEG) + Q.LAMPH; l = W.light(f'LmpR{n}', p, 0, '#ffae4a', .16)
    for f in [x / 2 for x in range(2, 84)]: l.data.energy = 130 * cl(val(FR, f) - n) * cl(n - val(BK, f)); l.data.keyframe_insert('energy', frame=f)
# ---- me
m = W.me(); Q.treads(m); lan = W.lantern(m, 'L', 150); OFF = -.70; hw = .5 * m.U
Q.stair_walk(m, 1, 33, -7, 8, OFF, 'R', lambda f: dict(la=(46, 10), le=34, head=(10 - 6 * W.sm(22, 27, f), 8 + 16 * W.sm(22, 27, f), 0), body=(3, 0, 0)))
root, rz = Q.spos(1.25, OFF); root.z = Q.spos(1)[0].z; sup = Q.spos(1, OFF + hw)[0]
for f, i, h, ex in ((35, 2.0, .24, {}), (37, 1.95, .36, dict(body=(-5, 0, 0))), (40, 1.95, .34, dict(body=(-6, 0, 0))), (43, 1.95, .34, dict(body=(-6, 0, 0)))):
    ft = Q.spos(i, OFF - hw)[0]; ft.z = -Q.RISE + h; Q.act(m, f, root, rz, FL=ft, FR=sup, dip=.02, **{**dict(la=(58, 14), le=40, ra=(-16, 34), re=30, head=(6, 26, 0)), **ex})
for f, e in ((1, 'frown'), (23, 'flat'), (26, 'open'), (33, 'shock')): m.face(f, e)
W.upright(lan, list(range(1, F + 3, 2)), lambda f: ((8 if f < 34 else 4) * math.sin(f * .7), 0, 0))
# ---- light
W.light('Rim', Q.spos(-6, -2.4, 3.4)[0], 170, '#5f9cff', .6); W.light('Face', Q.spos(5.5, -.6, 1.9)[0], 48, '#ffcf98', .4)
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
S = lambda i, o, h: tuple(Q.spos(i, o)[0].xy) + (-Q.RISE * i + h,)
P = [(1, S(6.6, -1.35, 3.9), (-.58, 1.26, .20), 18), (14, S(8.2, -1.35, 3.95), (.05, 1.48, -.26), 18), (27, S(9.9, -1.35, 4.0), (.70, 1.82, -.72), 17.5), (42, S(11.6, -1.35, 4.0), (1.36, 2.20, -1.30), 17)]
for f in range(1, F + 3): loc, tgt, le = Q.catmull(P, f); T.cam_key(cam, f, loc, tgt, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
