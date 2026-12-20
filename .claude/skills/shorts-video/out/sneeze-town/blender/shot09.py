"""SHOT 09 (32.85-35.19 s, F28): And it smelled like flowers.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
SQUARE in front of the bakery, pollen in the air (yellow dots + a faint yellow veil). Three 45 mm close-ups linked by whip pans
along a row of townspeople: ME sniffs (micro nods up), eyes 'chill' -> wide on "smelled" (f10); whip to the COP on "like" (f14):
sniffs, freezes wide-eyed; whip to MRS. PATTERSON on "flowers" (f18): sniff, then her head tilts back into the 'ah' build-up."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 28; KEYF = dict(a=8, b=15, c=27)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = W.sky()
sun.data.color = (1.0, 0.9, 0.68)                     # warm pollen light
W.ground(fields=False); W.square(statue_on=False)
G = 0.05
ME, COP, PAT = (-1.5, 12.0, G), (0.5, 12.25, G), (2.5, 12.0, G)
W.extras([(1, (-3.2, 16.6, G), 160, 'idle', 'flat'), (6, (4.4, 17.2, G), -150, 'idle', 'meh'), (3, (-0.3, 17.8, G), 200, 'idle', 'flat')], 1, FRAMES)
K.pollen_air('pollen', (0.5, 12.5, 1.6), (8.0, 6.0, 2.8), n=300, f0=1, f1=FRAMES, drift=(0.5, -0.35, 0.12), r=(0.005, 0.012), seed=11)
T.anim_setup(FRAMES)

# ---- ME: idle 'meh', sniffs f3-8, eyes go wide on "smelled" (f10)
me = W.me()
A.plant(me, 1, ME, 6, 'idle', 'meh')
K.sniff(me, 3, 8, ME, 6, 'idle', up=-10, base=-1)
A.plant(me, 10, ME, 6, 'idle', None, head=(-4, 0, 0), body=(-4, 0, 0), le=30, re=30)
me.set_face('flat', 'eyes_wide', None, f=10)
A.plant(me, 12, ME, 6, 'idle', None, head=(-2, -4, 0), body=(-3, 0, 0), le=30, re=30)
A.plant(me, FRAMES, ME, 6, 'idle', None, head=(-2, -6, 0), body=(-3, 0, 0), le=30, re=30)

# ---- COP: hands on belt, sniffs f9-14, freezes wide-eyed on "like" (f14-15)
cop = W.cop()
belt = dict(la=(-8, 28), ra=(-8, 28), le=70, re=70)
A.plant(cop, 1, COP, -4, 'stand', 'flat', **belt)
A.plant(cop, 9, COP, -4, 'stand', 'meh', **belt)
K.sniff(cop, 10, 14, COP, -4, 'stand', up=-11, base=-1, **belt)
A.plant(cop, 15, COP, -4, 'stand', None, head=(-6, 0, 0), body=(-3, 0, 0), la=(-4, 34), ra=(-4, 34), le=40, re=40)
cop.set_face('flat', 'eyes_wide', 'brow_worried', f=15)
A.plant(cop, FRAMES, COP, -4, 'stand', None, head=(-6, 0, 0), body=(-3, 0, 0), la=(-4, 34), ra=(-4, 34), le=40, re=40)

# ---- MRS. PATTERSON: content, sniff on "flowers" (f18-20), then the 'ah' build-up tilts her head back (f21-28)
pat = W.patterson()
bag = dict(la=(8, 4), le=30)
A.plant(pat, 1, PAT, -6, 'stand', 'smile', **bag)
K.sniff(pat, 17, 20, PAT, -6, 'stand', up=-10, base=-2, **bag)
pat.face(17, 'flat')
A.plant(pat, 22, PAT, -6, 'ah', 'ah', head=(-14, 0, 0), body=(-5, 0, 0), **bag)
A.plant(pat, 25, PAT, -6, 'ah', None, head=(-24, 0, 0), body=(-10, 0, 0), **bag)
A.plant(pat, FRAMES, PAT, -6, 'ah', None, head=(-27, 0, 0), body=(-13, 0, 0), **bag)

# ---- camera: 45 mm close-ups, slow push on each, whip pans f9-11 and f16-18
cam = B.cam((0, 0, 0), (0, 0, -1), lens=45)
def on(p, z, d, dx=0.0):
    return Vector((p[0] + dx + 0.12, p[1] - d, z + 0.03)), Vector((p[0] + dx, p[1], z))
for f, p, z, d, dx in [(1, ME, 1.34, 2.95, 0.05), (9, ME, 1.36, 2.65, 0.0),
                       (11, COP, 1.54, 2.85, -0.12), (12, COP, 1.54, 2.8, -0.04), (16, COP, 1.55, 2.6, 0.0),
                       (18, PAT, 1.28, 2.8, -0.12), (19, PAT, 1.28, 2.75, -0.04), (FRAMES, PAT, 1.30, 2.4, 0.0)]:
    l, k = on(p, z, d, dx); T.cam_key(cam, f, l, k, lens=45, focus=d, fstop=2.8)
K.veil(cam, 0.07); K.fill(cam, 110)

B.finish()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
