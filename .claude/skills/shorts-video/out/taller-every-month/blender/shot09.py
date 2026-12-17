"""SHOT 09 (27.06-31.09 s): Month four, six eight, and the basketball coach is following me home.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
MAPLE STREET, late afternoon (sun low from the south-west). Me (m4, 2.10 m) stroll home +X along the north sidewalk, hands low,
'chill'. The COACH (clipboard in his left hand, basketball in his right) tiptoes 6 m behind. Glance 1 (fr 12-18, "six eight"):
I look back over my shoulder, he freezes behind a skinny lamp post (way wider than it), then peeks round it. Glance 2
(fr 28-34, "basketball coach"): he drops behind a little bush, only his white cap and eyes above it. On "following me home"
(fr 36-48) he gives up hiding, jogs at me grinning with the ball held out; I glance back a 3rd time, unbothered ('meh').
Camera: front three-quarter from the road, tracking with me, both of us in frame (me near, him in depth)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 48; KEYF = dict(a=15, b=31, c=45)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky(elev=24, azim=-70)
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-46, x1=20)
K.fix_lamps()

SW = 0.12                                    # north sidewalk top
HY = 6.0                                     # my lane
POST = Vector((-18.3, 7.35, 0.0))           # the gag lamp post (coach hides behind it)
BUSH = Vector((-15.55, 7.75, 0.0))          # the little bush (coach crouches behind it)
W.lamp('gaglamp', tuple(POST)); W.bush('gagbush', tuple(BUSH), 0.95, '#4fae3f')

me = W.hero(4); co = W.coach()
cb = W.clipboard('cb'); W.hold(co, cb, 'L', (0.0, -0.15, -1.2), (0, 0, rad(90)))
ball = W.basketball('ball', (0, 0, 0), 0.2); W.hold(co, ball, 'R', (0.05, -0.62, -1.0))
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- ME: a long, easy stroll; glances back over my right shoulder
X0, X1 = -14.0, -6.6
def xh(f): return X0 + (X1 - X0) * (f - 1) / (FRAMES - 1)
def my_over(f):
    d = dict(head=(-4, 0, 3))
    for (g0, g1, amt) in ((12, 18, 1.0), (28, 34, 1.0), (42, 49, 1.0)):
        if g0 <= f <= g1:
            k = 1.0 if g0 + 2 <= f <= g1 - 2 else 0.55
            d = dict(head=(-6, -108 * k * amt, -4), body=(2, -40 * k * amt, 0))
    return d
K.walk(me, 1, FRAMES, (X0, HY, SW), (X1, HY, SW), period=12, rot_z=90, sw=24, arms=0.35, over=my_over)
me.face(1, 'chill'); me.face(13, 'meh'); me.face(19, 'chill'); me.face(29, 'meh'); me.face(36, 'chill'); me.face(43, 'meh')

# ---------------------------------------------------------------- COACH
CY = 6.55
# 1) tiptoe up behind the lamp post (fr 1-11)
K.sneak(co, 1, 10, (-20.4, CY, SW), (POST.x - 0.42, POST.y - 0.05, 0.0), period=6, rot_z=90,
        over=lambda f: dict(head=(-14, 0, 0)))
co.face(1, 'smirk')
# 2) FREEZE behind the post: stiff as a board, belly sucked in, arms pinned (fr 11-18), then peek round it (fr 16-18)
PZ = (POST.x - 0.42, POST.y + 0.14, 0.0)
K.act(co, 11, PZ, 90, 'stand', 'shock', ground=0.0, la=(0, -2), ra=(0, -2), le=4, re=4, head=(4, 0, 0), lift=0.02)
K.act(co, 12, PZ, 90, 'stand', None, ground=0.0, la=(0, -3), ra=(0, -3), le=2, re=2, head=(-2, 0, 0), lift=0.04)
K.act(co, 15, PZ, 90, 'stand', None, ground=0.0, la=(0, -3), ra=(0, -3), le=2, re=2, head=(-2, 0, 0), lift=0.04)
K.act(co, 17, PZ, 90, 'stand', 'grin', ground=0.0, la=(0, -3), ra=(0, -3), le=2, re=2, head=(0, 0, 20), body=(0, 0, 16))
K.act(co, 19, PZ, 90, 'stand', None, ground=0.0, la=(0, -3), ra=(0, -3), le=2, re=2, head=(0, 0, 16), body=(0, 0, 13))
# 3) tiptoe on to the bush (fr 20-27)
K.sneak(co, 20, 27, (PZ[0] + 0.2, CY, SW), (BUSH.x - 0.95, BUSH.y - 0.1, 0.0), period=4, rot_z=90,
        over=lambda f: dict(head=(-14, 0, 0)))
co.face(20, 'smirk')
# 4) DROP behind the bush, only the cap + eyes above it (fr 28-35)
BZ = (BUSH.x - 0.95, BUSH.y - 0.05, 0.0)
CROUCH = dict(ll=(85, 14), rl=(85, 14), lk=125, rk=125, la=(60, 10), ra=(40, 10), le=70, re=60, body=(22, 0, 0), head=(-20, 0, 0))
K.act(co, 28, BZ, 90, 'stand', 'shock', ground=0.0, **dict(CROUCH, body=(30, 0, 0)))
K.act(co, 30, BZ, 90, 'stand', None, ground=0.0, **CROUCH)
K.act(co, 34, BZ, 90, 'stand', 'smirk', ground=0.0, **dict(CROUCH, head=(-24, -6, 0)))
# 5) give up hiding: pop up and JOG at me, grinning, ball held out (fr 36-48)
K.act(co, 36, BZ, 90, 'stand', 'grin', ground=0.0, la=(30, 10), ra=(60, 6), le=40, re=20, lift=0.06, head=(-6, 0, 0))
K.walk(co, 37, FRAMES, (BZ[0] + 0.3, 6.8, SW), (-10.6, 6.6, SW), period=6, rot_z=90, sw=34, up=0.06,
       over=lambda f: dict(ra=(58, -8), re=8, la=(55, 14), le=70, body=(10, 0, 0), head=(-8, 0, 0)))
co.face(37, 'grin')

# ---------------------------------------------------------------- camera: front 3/4 from the road, tracking with me
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
for f, dx, y, z, lx, lz, lens in ((1, 5.2, 0.4, 1.1, -2.1, 2.0, 32), (16, 5.0, 0.5, 1.15, -2.3, 1.95, 33),
                                    (30, 4.8, 0.6, 1.2, -2.5, 1.85, 33), (40, 4.6, 0.7, 1.25, -2.2, 1.9, 34),
                                    (FRAMES, 4.3, 0.8, 1.3, -1.8, 2.0, 35)):
    x = xh(f)
    T.cam_key(cam, f, Vector((x + dx, y, z)), Vector((x + lx, 6.6, lz)), lens=lens, focus=Vector((x - 1.0, 6.3, 1.4)) - Vector((0, 0, 0)), fstop=5.6)

B.finish()
K.render_block(s, mode, KEYF, __file__)
