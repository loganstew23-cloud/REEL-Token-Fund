"""SHOT 03 (9.67-12.75 s): Then my manager Greg walks me over to the new one.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
Main pool's west side. Greg (clipboard in his LEFT hand) walks +Y with his RIGHT hand on my shoulder, proud grin; me beside him.
Camera low behind-left, tracking; on "the new one" (fr 26-30) both stop, the camera tilts UP and widens to reveal the loop and
the 90 ft tower towering over them; I tilt my head way back, mouth open; Greg sweeps his clipboard up at it."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 37; KEYF = dict(a=8, b=22, c=34)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=True)
T.anim_setup(FRAMES)

GX, MX = -9.95, -8.5            # Greg / me lanes (clear of the loungers at x < -10.6 and of the coping at x > -7.95)
Y0, Y1, FS = -3.6, 0.9, 27      # walk from Y0 to Y1 over 1..FS, then stop
g = W.greg(); me = W.hero()
cb = W.clipboard('cb'); W.hold(g, cb, 'L', (0, -0.3, -0.85), (1.2, 0, 0))
SHOULDER = dict(ra=(6, 82), re=30)
K.walk(g, 1, FS, (GX, Y0, 0), (GX, Y1, 0), period=12, rot_z=180, sw=22, over=lambda f: dict(SHOULDER, la=(22 + 4 * math.sin(f), 6), le=55, head=(-2, -14 if f < 14 else 0, 0)))
K.walk(me, 1, FS, (MX, Y0, 0), (MX, Y1, 0), period=12, rot_z=180, sw=26, over=lambda f: dict(head=(-6 if f < 20 else -18, 10 if f < 12 else 0, 0)))
# stop + look up (fr 27-37)
g.at(29, (GX, Y1 + 0.08, 0), 180, 'stand', None, ra=(6, 82), re=30, la=(70, 10), le=40, head=(-14, 0, 0), body=(-4, 0, 0))
g.at(32, (GX, Y1 + 0.08, 0), 180, 'stand', None, ra=(6, 82), re=30, la=(125, 12), le=20, head=(-22, 0, 0), body=(-6, 0, 0))   # clipboard sweeps up at it
g.at(FRAMES, (GX, Y1 + 0.08, 0), 180, 'stand', None, ra=(6, 82), re=30, la=(120, 12), le=22, head=(-22, -6, 0), body=(-6, 0, 0))
me.at(29, (MX, Y1 + 0.1, 0), 180, 'stand', None, la=(4, 8), ra=(4, 8), le=10, re=10, head=(-30, 0, 0), body=(-4, 0, 0))
me.at(31, (MX, Y1 + 0.1, 0), 180, 'stand', None, la=(-6, 14), ra=(-6, 14), le=10, re=10, head=(-58, 0, 0), body=(-12, 0, 0))   # head way back
me.at(FRAMES, (MX, Y1 + 0.08, 0), 180, 'stand', None, la=(-4, 14), ra=(-4, 14), le=12, re=12, head=(-55, 0, 4), body=(-11, 0, 0))
g.face(1, 'smile'); g.face(13, 'grin')
me.face(1, 'flat'); me.face(18, 'smile'); me.face(28, 'open')

# a couple of guests on the far deck so the pool side isn't empty
W.extras([('guest', 1, (-12.2, 10.5, 0), 120, 'idle', 'smile'), ('kid', 4, (-5.8, 11.6, 0), 200, 'wave_a|wave_b', 'grin')], 1, FRAMES)

# ---- camera: low behind-left tracking -> tilt UP + widen on "the new one" (fr 26-31)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
def yc(f): return Y0 + (Y1 - Y0) * min(1.0, (f - 1) / (FS - 1))
for f in (1, 9, 17, 24):
    y = yc(f); c = Vector((GX - 0.35, y - 3.3, 0.75))
    T.cam_key(cam, f, c, Vector((-8.9, y + 1.2, 1.15)), lens=30, focus=3.4, fstop=3.5)
T.cam_key(cam, 27, Vector((GX - 0.3, yc(27) - 3.5, 0.6)), Vector((-8.0, yc(27) + 3.0, 2.6)), lens=27, focus=3.6, fstop=4)
T.cam_key(cam, 31, Vector((GX + 0.2, yc(27) - 3.1, 0.38)), Vector((-4.0, 20.0, 8.8)), lens=21, focus=3.4, fstop=8)
T.cam_key(cam, FRAMES, Vector((GX + 0.3, yc(27) - 3.4, 0.36)), Vector((-3.6, 21.0, 9.6)), lens=20, focus=3.6, fstop=8)

B.finish()
K.render_block(s, mode, KEYF, __file__)
