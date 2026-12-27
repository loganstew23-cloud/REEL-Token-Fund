"""SHOT 01 (0-4.34 s, F52): If@2 everything@5 you@10 ever@13 lost@16 came@21 back@24 in@26 one@29 night,@32 where@41 would@43 you@44 put@46 it?@48
HOOK: moonlit lane of bright houses. A wave of lost things, higher than the porches, rolls down the hill at me in my dressing gown; I look back over my shoulder, then run toward the lens; at the end I hold up my hands: where to put it?
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 52; KEYF = dict(a=5, b=28, c=48); sm = W.sm
s = W.setup('night', spp, pct); T.anim_setup(F)
W.lane(-24, 125)
front = lambda f: 34 - 31.5 * (sm(-14, 50, f) * .55 + .45 * (f + 14) / 66)
W.flood(F, front, 6.2, 5.9, 70, 1000, roll=1.4, s=1.5)
W.scatter(26, (-3.8, 3.8, -5.5, 5), 4, keep=lambda x, y: abs(x) > 1.3)
def path(f): t = sm(1, 50, f); return Vector((1.5, -6.6, 1.25)).lerp(Vector((.9, -8.2, 1.75)), t), Vector((-.5, 8, 4.6)).lerp(Vector((-.1, 4, 3.5)), t), 22
m = W.me(); X = -.1
A.plant(m, 1, (X, .2, 0), 172, 'stand', 'open', head=(-10, 0, 0)); A.plant(m, 9, (X, .2, 0), 172, 'stand', None, head=(-16, 0, 0), la=(10, 24), ra=(10, 24))
A.plant(m, 15, (X, -.1, 0), 110, 'stand', 'shock', head=(-6, 40, 0), la=(20, 30), ra=(20, 30)); A.plant(m, 20, (X, -.4, 0), 30, 'stand', 'shock', head=(0, -10, 0), la=(30, 34), ra=(30, 34), le=40, re=40)
B.run(m, 22, 40, (X, -.5, 0), (X, -4.0, 0), rot_z=8, period=8, expr='scream')
A.plant(m, 43, (X, -4.1, 0), 6, 'stand', 'worried', la=(20, 30), ra=(20, 30), le=60, re=60)
for f, k in ((46, 1), (50, 1.06), (54, 1)): A.plant(m, f, (X, -4.1, 0), 6, 'stand', None, la=(34 * k, 46), ra=(34 * k, 46), le=78, re=78, head=(-4, 0, 9))
W.face_light((1.6, -6.8, 2.6), 90, '#ffd0a0'); W.light('Moon', (6, 6, 16), 2600, '#a8c0ff', 3)
cam = T.camera(*path(1)[:2], 22)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
