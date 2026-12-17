"""SHOT 13 (43.71-46.55 s): The kids who called me short need a ladder to talk to me.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
Schoolyard court, right in front of the hoop (rim 3.05 m = his head). Me (m12, 3.5 m) stand still, hands relaxed; a ladder leans
against MY CHEST. TYLER climbs 3 rungs (fr 1-16) until his face is near mine and talks fast with hand gestures (fr 18-34);
JAY holds the ladder, MARCUS looks up from below. I look down at Tyler, 'meh' -> tiny 'chill' smirk on "ladder" (fr 22).
Camera: low behind-left of the kids, tilting up past the ladder to my face, rising slowly."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 34; KEYF = dict(a=6, b=22, c=31)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.town(detail=0.5, downtown_on=False, school_on=True, houses=False, cars=False, x0=-175, x1=-95)
CZ = 0.05                                          # court top
HX, HY = -139.0, 21.6                              # me: in front of the hoop (hoop pole y 25.9, board y 25.5)
LEAN, LL = 22.0, 2.6
me = W.hero(12)
U = me.U
# ladder: top resting on my upper chest (torso front y = HY - 0.5U)
dy = LL * math.sin(rad(LEAN))
LX = HX + 0.78
lad = W.ladder('ladder', (LX, HY - 0.5 * U - 0.05 - dy, CZ), LL, 0, LEAN)
T.anim_setup(FRAMES)

# ---- me: still, hands relaxed, looking down at Tyler
me.at(1, (HX, HY, CZ), 0, 'pockets', 'meh', head=(18, 16, 4), body=(-3, 0, 0))
me.at(12, (HX, HY, CZ), 0, 'pockets', None, head=(20, 14, 2), body=(-3, 0, 0))
me.at(20, (HX, HY, CZ), 0, 'pockets', None, head=(24, 18, 6), body=(-3, 0, 0))
me.at(22, (HX, HY, CZ), 0, 'pockets', 'chill', head=(26, 20, 8), body=(-3, 0, 0))      # "ladder": tiny smirk
me.at(28, (HX, HY, CZ), 0, 'pockets', None, head=(22, 18, 6), body=(-3, 0, 0))          # slow nod (listening)
me.at(31, (HX, HY, CZ), 0, 'pockets', None, head=(27, 18, 8), body=(-3, 0, 0))
me.at(FRAMES, (HX, HY, CZ), 0, 'pockets', None, head=(25, 18, 7), body=(-3, 0, 0))

# ---- TYLER climbs rungs 1 -> 4, then talks
ty = W.friend(0)
def on_rung(k, dz=0.0):
    p = K.ladder_rung(lad, k); return (p.x, p.y - 0.06, p.z + dz)
CL_A = dict(la=(150, -8), le=25, ra=(115, -8), re=40, ll=(0, 0), rl=(0, 0), lk=5, rk=5, body=(6, 0, 0), head=(-14, 0, 0))
CL_B = dict(la=(115, -8), le=40, ra=(150, -8), re=25, ll=(55, 0), rl=(0, 0), lk=85, rk=5, body=(10, 0, 0), head=(-18, 0, 0))
CL_C = dict(la=(150, -8), le=25, ra=(115, -8), re=40, ll=(0, 0), rl=(55, 0), lk=5, rk=85, body=(10, 0, 0), head=(-18, 0, 0))
steps = [(1, 1, CL_A), (3, 1, CL_B), (5, 2, CL_A), (7, 2, CL_C), (9, 3, CL_A), (11, 3, CL_B), (14, 4, CL_A)]
for f, k, P in steps:
    ty.root.location = on_rung(k, 0.06 if P is CL_A else 0.0); ty.root.rotation_euler = (0, 0, rad(180)); ty.pose(**P); ty.key(f)
ty.face(1, 'determined')
TOP = on_rung(4)                                    # feet z ~1.46 -> Tyler's eyes ~3.1 m = level with mine
HOLD = dict(la=(62, -12), le=12, ll=(0, 3), rl=(0, 3), lk=4, rk=4)
ty.at(16, TOP, 180, 'stand', 'grin', ra=(62, -12), re=12, body=(-6, 0, 0), head=(-16, 14, 0), **HOLD)     # arrives, face level
ty.at(18, TOP, 180, 'stand', None, ra=(70, 30), re=70, body=(-8, 4, 0), head=(-18, 18, 4), **HOLD)        # starts talking
ty.at(21, TOP, 180, 'stand', None, ra=(95, 45), re=30, body=(-9, -4, 0), head=(-16, 10, -4), **HOLD)
ty.at(24, TOP, 180, 'stand', None, ra=(60, 20), re=90, body=(-7, 6, 0), head=(-19, 18, 6), **HOLD)
ty.at(27, TOP, 180, 'stand', None, ra=(100, 55), re=20, body=(-9, -4, 0), head=(-16, 8, -3), **HOLD)
ty.at(30, TOP, 180, 'stand', None, ra=(75, 25), re=80, body=(-8, 4, 0), head=(-19, 16, 5), **HOLD)
ty.at(FRAMES, TOP, 180, 'stand', None, ra=(90, 40), re=40, body=(-9, 0, 0), head=(-17, 12, 0), **HOLD)
K.talk(ty, 18, FRAMES, 'open', 'grin')

# ---- JAY holds the ladder (beside it, both hands on the near rail); MARCUS looks up from below
jay = W.friend(1)
r0 = K.ladder_rung(lad, 1)
JX, JY = LX + 0.72, r0.y - 0.35
for f, hd, bd in [(1, (-30, -10, 0), (8, 0, 0)), (9, (-38, -14, 0), (8, 0, 0)), (16, (-42, -18, 0), (10, 0, 0)), (24, (-36, -10, 4), (8, 0, 0)), (FRAMES, (-40, -14, 0), (9, 0, 0))]:
    jay.at(f, (JX, JY, CZ), 250, 'stand', None, la=(68, -30), ra=(58, -6), le=25, re=35, head=hd, body=bd)
jay.face(1, 'determined'); jay.face(18, 'open')
mar = W.friend(2)
MX, MY = HX - 2.1, HY - 1.7
mar.at(1, (MX, MY, CZ), 165, 'stand', 'open', la=(0, 6), ra=(0, 6), head=(-32, 0, 0), body=(-4, 0, 0))
mar.at(10, (MX, MY, CZ), 165, 'stand', None, la=(0, 6), ra=(0, 6), head=(-40, 6, 0), body=(-6, 0, 0))
mar.at(16, (MX, MY, CZ), 165, 'stand', None, la=(0, 6), ra=(60, -10), re=120, head=(-48, 10, 4), body=(-8, 0, 0))   # shades eyes, way up
mar.at(FRAMES, (MX, MY, CZ), 165, 'stand', None, la=(0, 6), ra=(60, -10), re=125, head=(-50, 10, 4), body=(-8, 0, 0))
mar.face(16, 'worried')

# a few students far back on the court so the yard isn't empty
W.extras([('townie', 2, (-145.5, 23.0, CZ), 150, 'idle', 'grin'), ('girl', 0, (-132.5, 23.8, CZ), 200, 'point', 'happy'),
          ('townie', 6, (-133.8, 24.2, CZ), 210, 'clap_a|clap_b', 'grin')], 1, FRAMES)

# ---- camera: low behind-left of the kids, tilting up past the ladder to my face
cam = B.cam((0, 0, 0), (0, 0, -1), lens=26)
T.cam_key(cam, 1, Vector((HX - 3.5, HY - 6.0, 0.6)), Vector((HX + 0.5, HY - 1.0, 1.05)), lens=30, focus=6.2, fstop=4.5)
T.cam_key(cam, 10, Vector((HX - 3.4, HY - 5.85, 0.9)), Vector((HX + 0.4, HY - 0.8, 1.8)), lens=28, focus=6.0, fstop=4.5)
T.cam_key(cam, 20, Vector((HX - 3.25, HY - 5.55, 1.35)), Vector((HX + 0.2, HY - 0.6, 2.8)), lens=26, focus=5.8, fstop=4.5)
T.cam_key(cam, FRAMES, Vector((HX - 3.05, HY - 5.15, 1.6)), Vector((HX + 0.15, HY - 0.5, 2.95)), lens=27, focus=5.4, fstop=4.5)

B.finish()
K.render_block(s, mode, KEYF, __file__)
