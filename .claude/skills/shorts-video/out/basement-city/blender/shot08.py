"""SHOT 08 (F53): Floor eighty was nothing but doors. Every single one was my front door.
An endless hall made of my own red front door. I walk down the middle with the lantern looking left and right, stop at one, the brass 7 shines, I reach for the knob;
behind me one door opens a hand's width by itself and I freeze.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
import kit_q3 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 53; KEYF = dict(a=10, b=40, c=52); rad = math.radians
s = W.setup('doors', spp, pct); T.HAZE[:] = [B.lin('#06142f'), 9, 80, .95]; HW = 2.7; CY = 4.0
Q.hall(HW=HW, skip={(-1, CY, 0)}, landing=-1); T.anim_setup(F)
# ---- the door that opens by itself (same wall, further down the hall, behind me). Hinge on the camera side's far edge so the gap faces us
rt = B.empty('Creep', (-HW, CY, .06), None, (0, 0, rad(90))); W.put(W._P['P_doorf'], (0, 0, 0), parent=rt); hg = B.empty('CreepH', (.55, 0, .04), rt); W.put(W._P['P_door'], (-1.1, 0, 0), parent=hg)
gl = T.box('CreepGl', (.02, 1.12, 2.26), (-HW - .06, CY, 1.2), None); gl.visible_shadow = False
g = W.mk('CreepGlow'); em = g.N.new('ShaderNodeEmission'); z = g.xyz(g.g.outputs['Position'])['Z']; g.L.new(g.ramp(g.rng(z, .0, 2.4), [(0, '#ffd884'), (.45, '#ffb038'), (1, '#c8501c')]), em.inputs['Color']); em.inputs['Strength'].default_value = 1.05 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); gl.data.materials.clear(); gl.data.materials.append(g.m)
cl = W.light('CreepL', (-HW + .16, CY - .48, 1.30), 0, '#ffb04a', .08)
for f, r in ((1, 0), (43.5, 0), (45, 7), (47.5, 26), (50, 32), (55, 34)): A.key_obj(hg, f, rot=(0, 0, r))
for f, e in ((1, 0), (43.5, 0), (45, 60), (48, 420), (55, 480)): cl.data.energy = e; cl.data.keyframe_insert('energy', frame=f)
# ---- me
m = W.me(); lan = W.lantern(m, 'L', 200); Z = .055; UP = 3.6; ST = (-1.90, .66, Z)
def over(f):
    look = -34 * math.sin((f - 2) / 26 * math.tau * 1.05); return dict(la=(52, 10), le=34, ra=(12 * math.sin((f + 3) * .62), 8), re=16, head=(-3, look, 0), body=(2, look * .12, 0))
A.walk(m, 1, 25, (.05, UP + .25, Z), (-.80, 1.25, Z), 8, -12, over, .02, 22)
Q.act(m, 28, (-1.35, .92, Z), -30, ll=(12, 0), rl=(-12, 0), rk=12, la=(58, 10), le=34, ra=(6, 8), re=14, head=(-3, -24, 0))
LH = (-2.06, -.06, 1.20)
Q.act(m, 32, ST, -44, la=(70, 8), le=40, ra=(4, 8), re=14, head=(-4, -10, 0), body=(2, 0, 0))
Q.act(m, 38, ST, -40, L=LH, ra=(4, 8), re=14, head=(-2, 4, 0), body=(5, 0, 0))
Q.act(m, 43, ST, -40, L=LH, ra=(6, 8), re=16, head=(0, 2, 0), body=(5, 0, 0))
Q.act(m, 46.5, ST, -40, L=LH, R=(-2.40, .43, 1.10), head=(6, -4, 0), body=(7, 0, 0))
Q.act(m, 49, ST, -34, L=LH, R=(-2.33, .43, 1.15), head=(-6, 44, 0), body=(0, 0, 0))
Q.act(m, 53, ST, -33, L=LH, R=(-2.30, .43, 1.17), head=(-8, 56, 0), body=(-1, 0, 0))
for f, e in ((1, 'frown'), (30, 'flat'), (38, 'open'), (43, 'worried'), (48, 'shock')): m.face(f, e)
for f, d in ((1, 0), (49.5, 0), (50.5, 14), (55, 16)): Q.eyes(m, f, d)
W.upright(lan, list(range(1, F + 3, 2)), lambda f: (5 * math.sin(f * .62) * (1 if f < 30 else .35), 0, 0))
# ---- light: cold rim down the hall, a soft face fill, blue depth
W.light('Rim', (2.2, 3.4, 4.2), 150, '#5f9cff', .8); W.light('Fill', (.9, -2.2, 2.3), 75, '#ffd9b0', .6); W.light('Deep', (0, 13, 3.4), 420, '#3f7fff', 1.2)
cam = T.camera((0, -4, 1.7), (0, 0, 1.4), 24)
P = [(1, (.42, -4.30, 2.35), (-.10, 3.0, 1.72), 19.5), (14, (.46, -3.62, 2.12), (-.28, 2.5, 1.55), 20), (26, (.50, -2.86, 1.90), (-.85, 1.6, 1.44), 21.5), (38, (.53, -2.12, 1.72), (-1.62, .86, 1.36), 23.5), (46, (.54, -1.84, 1.62), (-1.84, .74, 1.38), 24.5), (56, (.54, -1.68, 1.58), (-1.90, .70, 1.38), 25)]
for f in range(1, F + 3): loc, tgt, le = Q.catmull(P, f); T.cam_key(cam, f, loc, tgt, lens=le)
fl = T.flare('Glint', .22, (-HW + .14, .07, 1.38), (1, .80, .40), 3.0, 1.0, cam)      # the brass 7 catches the lantern
for f, k in ((1, .001), (37, .001), (39, .17), (41, .09), (43, .001), (55, .001)): A.key_obj(fl, f, None, None, k)
W.finish(); A.render_block(s, mode, KEYF, __file__)
