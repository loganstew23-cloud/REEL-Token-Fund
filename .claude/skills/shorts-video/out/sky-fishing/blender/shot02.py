"""SHOT 02 (F51): I'd@5 like@8 to@10 say@12 no,@16 but@25 this@28 one@30 had@32 100@36 dollars@40 on@46 it,@48
Same spot as shot 01, closer. I lower my hand, shake my head (small no), turn and walk off past the hook, stop on "but"; the eyes slide back to the note, then the head, then me: small smile.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=13, b=29, c=49)
s = W.setup('field', spp, pct); T.anim_setup(F); W.field(F, clear=lambda x, y: abs(x) < (1.72 if -.9 < y < 1.5 and x > 0 else 1.45 if y > -1.5 else 2.1))
# ---- camera: one slow push-in on the note and the face
def path(f): t = W.sm(1, 47, f) * .9 + (f - 1) / (F - 1) * .1; return Vector((.42, -4.25, 1.50)).lerp(Vector((.80, -3.05, 1.72)), t), Vector((.36, 1, 2.62)).lerp(Vector((.80, 1, 2.22)), t), 27 + 2 * t
# ---- the hook hangs where shot 01 left it, small lazy swing
h = W.hook(); h.bill.location.y -= .10; W.flutter(h.bill, F, amp=.7)
for f in range(-1, F + 5, 2): w = .030 * math.sin(f * math.tau / 30); W.fkey(h.root, f, location=(-.12, 1.15, 4.95 + .02 * math.sin(f / 9)), rotation_euler=(.3 * w, w, .8 * w))
# ---- me
m = W.me(); P1, P2 = Vector((-.16, 1.75, 0)), Vector((.52, .60, 0)); up = dict(body=(-2, 0, 0), ra=(4, 10))
A.plant(m, -1, P1, 8, 'stand', 'open', head=(-24, 12, 0), la=(114, 10), le=28, **up); A.plant(m, 3, P1, 8, 'stand', None, head=(-22, 12, 0), la=(108, 10), le=30, **up); A.plant(m, 8, P1, 4, 'stand', 'flat', head=(-6, 4, 0), la=(6, 9), le=12, ra=(4, 9))
for f, y in ((10, 13), (12.5, -15), (15, 12), (17, -4)): A.plant(m, f, P1, 4, 'stand', None, head=(-3, y, 0), la=(4, 9), le=12, ra=(46, 14) if f < 16 else (10, 9), re=72 if f < 16 else 20)
A.walk(m, 18, 26, P1, P2, 8, None, dict(head=(-1, 0, 0)), expr='flat')
r0 = A.face_to(P1, P2); P = dict(la=(2, 8), ra=(-2, 8), le=12, re=12)
A.plant(m, 27, P2, r0, 'stand', None, head=(0, 0, 0), **P); A.plant(m, 30, P2, r0, 'stand', None, head=(-1, 2, 0), **P); A.plant(m, 34, P2, r0 + 6, 'stand', 'open', head=(-14, 18, 0), **P)
A.plant(m, 38, P2, r0 + 10, 'stand', None, head=(-18, 20, -3), body=(-2, 0, 0), **P); A.plant(m, 43, P2, r0 + 10, 'stand', 'smile', head=(-19, 21, -4), body=(-2, 0, 0), la=(26, 12), le=50, ra=(0, 8), re=12); A.plant(m, F + 3, P2, r0 + 10, 'stand', None, head=(-17, 20, -4), body=(-2, 0, 0), la=(30, 12), le=54, ra=(0, 8), re=12)
for f, x, z in ((-1, .3, .9), (6, .3, .7), (9, 0, 0), (27, 0, 0), (29, .95, .55), (34, .8, .8), (F + 3, .8, .9)): m.gaze(f, x, z)
W.face_light((1.0, -1.7, 2.1), 60)
cam = T.camera(*path(1)[:2], 27)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
