"""SHOT 01 (0-4.08 s, F49): If@1 you@3 saw@6 a@8 fishing@11 hook@16 hanging@19 from@23 the@25 sky,@27 would@38 you@40 grab@42 it?@45
HOOK: golden wheat field, red barn, windmill. A shiny hook as tall as I am and more drops out of the sky on its line, a 100 note on its point; I walk up the path, stop, look up the endless line, half raise a hand.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 49; KEYF = dict(a=3, b=18, c=47)
s = W.setup('field', spp, pct); T.anim_setup(F); W.field(F, clear=lambda x, y: abs(x) < (1.45 if y > -1.5 else 2.1))
# ---- camera: one slow push-in, sinking a little while it tilts up the line. SHOT 15 = the same path x 36.6 (see CONTRACT)
def path(f): t = W.sm(12, 47, f) * .85 + (f - 1) / (F - 1) * .15; return Vector((.45, -5.5, 1.75)).lerp(Vector((.55, -4.1, .95)), t), Vector((.25, 4, 2.75)).lerp(Vector((.30, 4, 4.0)), t), 24 - 1.5 * t
# ---- the hook: falls in, stops with a little bounce at hook@16, swings, slowly calmer
h = W.hook(); W.flutter(h.bill, F, amp=.55); EY = 1.15; Z = 4.95
for f, z in ((-3, 11.5), (1, 9.0), (7, 6.6), (12, 4.75), (15, 5.15), (18, 4.88), (21, 4.98), (25, Z), (F + 4, Z)): W.fkey(h.root, f, location=(-.12, EY, z))
for f in range(1, F + 5, 2): k = max(0, f - 10); w = .13 * math.exp(-k / 26) * math.sin(k * math.tau / 17) * W.sm(9, 14, f); W.fkey(h.root, f, rotation_euler=(.25 * w, w, .5 * w))
# ---- me: up the path, stop, look up, hand half up
m = W.me(); P0, P1 = (-.16, 5.0, 0), (-.16, 1.75, 0); A.walk(m, 1, 21, P0, P1, 9, 0, dict(head=(-4, 0, 0)), expr='smile')
A.plant(m, 24, P1, 4, 'stand', 'flat', head=(-14, 4, 0)); A.plant(m, 28, P1, 4, 'stand', 'open', head=(-26, 6, 0), body=(-3, 0, 0), la=(4, 10), ra=(4, 10)); A.plant(m, 37, P1, 4, 'stand', None, head=(-28, -4, 0), body=(-3, 0, 0), la=(4, 10), ra=(4, 10))
A.plant(m, 42, P1, 8, 'stand', None, head=(-24, 12, 0), body=(-2, 0, 0), la=(104, 12), le=34, ra=(6, 12)); A.plant(m, 46, P1, 8, 'stand', None, head=(-24, 13, 0), body=(-2, 0, 0), la=(118, 10), le=24, ra=(6, 12)); A.plant(m, F + 3, P1, 8, 'stand', None, head=(-24, 12, 0), body=(-2, 0, 0), la=(114, 10), le=28, ra=(6, 12))
W.face_light((.9, -1.6, 2.2), 55)
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
