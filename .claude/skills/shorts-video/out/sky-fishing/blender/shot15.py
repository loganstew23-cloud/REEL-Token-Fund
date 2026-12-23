"""SHOT 15 (F55): This@4 one@7 was@9 as@11 big@14 as@16 a@18 church,@20 with@30 a@32 brand-new@34 boat@40 on@43 it.@45
LOOP: same framing as shot 01 x 36.6 (camera = its path backwards). A hook as big as a church hangs over the lake; a small cloud slides off the bait: a shiny new red boat. The giant, tiny below, looks up and reaches.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 55; KEYF = dict(a=8, b=34, c=53); K = 36.6
s = W.setup('lake', spp, pct); T.anim_setup(F)
W.lake(F, keep=lambda x, y: not (abs(x + 2) < 34 + max(0, y) * .30 and y < 150) and (y > -120 or abs(x) > 90))
def path01(f): t = W.sm(12, 47, f) * .85 + (f - 1) / 48 * .15; return Vector((.45, -5.5, 1.75)).lerp(Vector((.55, -4.1, .95)), t), Vector((.25, 4, 2.75)).lerp(Vector((.30, 4, 4.0)), t), 24 - 1.5 * t
def path(f): l, t, le = path01(47 - (f - 1) * 46 / (F - 1)); return l * K, t * K, le
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 4, 2): l, t, le = path(min(f, F)); T.cam_key(cam, f, l, t, lens=le)
# ---- the colossal hook: hangs almost still, slow heavy sway
h = W.hook(88, 1200, False); EYE = Vector((-.12, 1.15, 4.95)) * K; h.root.location = EYE
for f in range(-1, F + 5, 2): w = .020 * math.sin((f - 6) * math.tau / 44); W.fkey(h.root, f, rotation_euler=(.3 * w, w, .5 * w))
bt = Q.bait_boat(h, 17); Q.gift_bow((-19.5, -10, 10.5), 9, bt, (0, 0, -90)); Q.gleam('G1', EYE + h.tip + Vector((52, -22, 6)), 20, cam, 36, 8)
# ---- the giant stands in his boat
fi = W.fisher((-.16 * K, 112, -5), 0, rod_=False); g = fi.g; P = (0, -8, 4.0)
for f, kw in ((-2, dict(head=(-20, 6, 0), body=(-2, 0, 0), la=(6, 10), ra=(4, 10))), (18, dict(head=(-27, 5, 0), body=(-3, 0, 0), la=(6, 10), ra=(4, 10))), (34, dict(head=(-27, 9, 0), body=(-3, 0, 0), la=(12, 10), ra=(4, 10))), (45, dict(head=(-24, 13, 0), body=(-2, 0, 0), la=(166, 10), le=6, ra=(8, 14))), (49, dict(head=(-24, 12, 0), body=(-2, 0, 0), la=(158, 10), le=10, ra=(8, 14))), (F + 4, dict(head=(-24, 12, 0), body=(-2, 0, 0), la=(163, 10), le=8, ra=(8, 14)))): A.plant(g, f, P, 0, 'stand', {-2: 'flat', 34: 'open', 45: 'smile'}.get(f), **kw)
[g.face(f, 'smile') for f in (49, 53, 57)]; W.hand(g, 34, 'L', .3); W.hand(g, 45, 'L', .05)
# ---- small clouds slide past in front of the hook; one hides the bait until 'with a brand-new'
def drift(o, p0, p1, f0=-2, f1=F + 5): [W.fkey(o, f, location=p) for f, p in ((f0, p0), (f1, p1))]; Q.fcurve_linear(o)
c0 = W.cloud((0, 0, 0), 52, 3, n=12); [W.fkey(c0, f, location=p) for f, p in ((-2, (58, 6, 108)), (16, (70, 6, 110)), (24, (96, 6, 113)), (38, (225, 6, 120)), (60, (420, 6, 130)))]; drift(W.cloud((0, 0, 0), 17, 6), (-64, 10, 122), (-8, 10, 126)); drift(W.cloud((0, 0, 0), 20, 9), (-92, 90, 196), (-60, 90, 200)); drift(W.cloud((0, 0, 0), 26, 12), (120, 150, 60), (150, 150, 64))
for k, (x, y, z, r, sp) in enumerate(((0, 10, 150, 34, 9), (20, 5, 105, 40, 11), (-10, 0, 172, 30, 8))): Q.gull(f'Gu{k}', F, lambda f, x=x, y=y, z=z, r=r, sp=sp, k=k: (x + r * math.cos(f / sp / 2 + k * 2), y + r * .8 * math.sin(f / sp / 2 + k * 2) - 10, z + 4 * math.sin(f / 9 + k)), 5.5, 8 + k, k * .3)
for x, y, r, fl in ((-52, -58, 13, '#ff7ab8'), (-34, -30, 8, None), (-66, -18, 15, None), (-44, 8, 9, '#fff4e0'), (54, -62, 15, None), (38, -40, 8, '#ffb03a'), (64, -20, 13, '#ff7ab8'), (45, 4, 9, None), (-60, 44, 11, '#ff7ab8'), (66, 40, 12, '#fff4e0'), (18, -76, 6, None), (-20, -70, 5, None)): W.pad((x, y, .1), r, x * .7, fl)
W.reeds([(-74, -30, -1), (-80, 10, -1), (78, -24, -1), (88, 6, -1), (-92, 50, -1), (96, 60, -1)], F, 1.15)
W.face_light((2, 48, 84), 210000, r=12).visible_glossy = False
W.finish(); A.render_block(s, mode, KEYF, __file__)
