"""SHOT 03 (8.12-11.11 s, F36): My friends only kept me around because I made a good armrest.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
SCHOOLYARD edge, by the hoop and the court fence. Me (month 0) between TYLER and JAY (they stand on the concrete ledge behind me),
MARCUS in front scrolling his phone. Tyler and Jay chat to each other OVER my head (heads turned, mouths going, hands gesturing);
on "armrest" (f28) both drop an elbow onto the top of my head, forearms flat on my hair, and lean on me: my head sinks
(nod down, knees give), I stare flat at the camera ('meh'). Camera: slow push-in from the front, 35 mm."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=12, b=29, c=35)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.town(detail=0.5, downtown_on=False, school_on=True, houses=False, x0=-165, x1=-100)
K.court_fence(-150.0, -128.0, 26.62)
CT = 0.05                                    # court top
LY0, LY1, LZ = 25.95, 26.52, 0.33            # concrete ledge along the fence (the friends stand on it)
B.rbox('ledge', (4.2, LY1 - LY0, LZ), (-136.9, (LY0 + LY1) / 2, LZ / 2), M := B.mat('Ledge', '#cfcac0', rough=0.8), None, 0.03)
bag = B.rbox('bag', (0.42, 0.24, 0.34), (-135.35, 26.3, LZ + 0.17), B.mat('Backpack', '#e74c3c', rough=0.6), None, 0.08)
B.rbox('bag_pk', (0.3, 0.06, 0.16), (-135.35, 26.17, LZ + 0.12), B.mat('BackpackP', '#c0392b', rough=0.6), None, 0.04)
T.anim_setup(FRAMES)

HX, HY = -137.2, 25.80
me = W.hero(0); ty = W.friend(0); jay = W.friend(1); mar = W.friend(2)

# ---- me: stand, glance up at each of them, then squashed under two elbows (f28), stare flat at the camera
K.plant(me, 1, (HX, HY, CT), 0, 'stand', 'meh', la=(0, 4), ra=(0, 4), le=6, re=6, head=(2, 0, 0))
K.plant(me, 8, (HX, HY, CT), 0, 'stand', None, la=(0, 4), ra=(0, 4), le=6, re=6, head=(-14, -22, 0))      # eyes up at Tyler talking
K.plant(me, 14, (HX, HY, CT), 0, 'stand', None, la=(0, 4), ra=(0, 4), le=6, re=6, head=(-14, 22, 0))     # ... at Jay answering
K.plant(me, 20, (HX, HY, CT), 0, 'stand', 'flat', la=(0, 4), ra=(0, 4), le=6, re=6, head=(0, 0, 0))
K.plant(me, 26, (HX, HY, CT), 0, 'stand', None, la=(0, 4), ra=(0, 4), le=6, re=6, head=(-3, 0, 0))
SQ = dict(la=(4, 10), ra=(4, 10), le=10, re=10, ll=(14, 3), rl=(14, 3), lk=26, rk=26, body=(0, 0, 0))
K.plant(me, 28, (HX, HY, CT), 0, 'stand', 'meh', **SQ, head=(7, 0, 0))
K.plant(me, 29, (HX, HY, CT), 0, 'stand', None, **dict(SQ, ll=(20, 3), rl=(20, 3), lk=36, rk=36), head=(9, 0, 0))   # overshoot
K.plant(me, 31, (HX, HY, CT), 0, 'stand', None, **SQ, head=(6, 0, 0))
K.plant(me, FRAMES, (HX, HY, CT), 0, 'stand', None, **SQ, head=(6, 0, -3))

# ---- Tyler (left of me, screen-left) + Jay (right): chat over my head, then elbows down onto it
def talk(c, f0, f1, side, turn, every=3):
    for k, f in enumerate(range(f0, f1 + 1, every)):
        c.face(f, ['open', 'grin', 'smile', 'open'][k % 4])
TY_R, JA_R = -22, 22                         # bodies turned a little outward, heads turned in toward each other
FOREARM = {-1: (-0.22, -1.0, -0.05), 1: (0.22, -1.0, -0.05)}    # forearms lie flat on my hair, pointing forward (seen 3/4 from the camera)
def friend_keys(c, side, rot, sgn, f_talk_hand):
    key = 'la' if side == 'L' else 'ra'; free = 'ra' if side == 'L' else 'la'; fe = 're' if side == 'L' else 'le'
    base = dict(body=(22, 0, -3 * sgn), head=(-6, -sgn * 40, sgn * 6), **{free: (6, 8)})
    def tgt(f, extra=Vector()):
        return K.head_top(me, f, 1.40) + Vector((sgn * 0.105, 0.03, 0.157 - 0.012)) + extra
    # solve where he stands along the ledge so his inner elbow reaches my hair at f28
    E28 = tgt(28)
    c.root.location = (HX + sgn * 0.75, LY0 + 0.22, LZ); c.root.rotation_euler = (0, 0, rad(rot)); c.P('stand', **base)
    miss = K.arm_rest(c, side, E28, FOREARM[sgn]); loc = c.root.location.copy()
    print(c.name, 'stands at', loc, 'reach', round(miss, 3), 'upper arm', round(0.75 * c.U, 3))
    rest = lambda f, extra=Vector(), body=None: (lambda cc: K.arm_rest(cc, side, tgt(f, extra), FOREARM[sgn], solve_x=False))
    # before: chat (free hand gestures), arms down
    ch = dict(body=(2, 0, 0), head=(-8, -sgn * 46, sgn * 4), **{key: (-6, 4)})
    K.plant(c, 1, loc, rot, 'idle', 'smile', **ch)
    for k, f in enumerate(range(3, 25, 3)):
        g = (k % 2 == (0 if f_talk_hand else 1))
        gest = {free: ((42, 38) if g else (24, 26)), fe: (85 if g else 55)}     # gestures out on their far side
        K.plant(c, f, loc, rot, 'idle', None, **dict(ch, **gest, body=(2 + 2 * g, 0, 0)))
    # anticipation: elbow cocked up high, then DROP on my head (f28), small overshoot (f29), lean (31..)
    K.plant(c, 26, loc, rot, 'stand', 'grin', post=rest(28, Vector((sgn * 0.05, 0.05, 0.2))), **dict(base, body=(8, 0, -2 * sgn)))
    K.plant(c, 28, loc, rot, 'stand', None, post=rest(28), **base)
    K.plant(c, 29, loc, rot, 'stand', None, post=rest(29), **dict(base, body=(25, 0, -5 * sgn)))
    K.plant(c, 31, loc, rot, 'stand', 'smile', post=rest(31), **base)
    K.plant(c, FRAMES, loc, rot, 'stand', None, post=rest(FRAMES), **dict(base, head=(-10, -sgn * 46, sgn * 8)))
    return loc
TL = friend_keys(ty, 'L', TY_R, -1, True)
JL = friend_keys(jay, 'R', JA_R, 1, False)
talk(ty, 2, 26, 'L', 1); talk(jay, 5, 26, 'R', -1)
ty.face(30, 'open'); ty.face(33, 'grin'); jay.face(32, 'open'); jay.face(35, 'grin')

# ---- Marcus in front, scrolling his phone (thumb flicks), smirks at the screen
ph = W.phone('mphone'); W.hold(mar, ph, 'R', (0.0, -0.5, -0.95), (0, 0, 0))      # lies on the palm, screen up at his face
ML = (HX - 0.5, HY - 1.3, CT); MR = 24
for k, f in enumerate(range(1, FRAMES + 1, 2)):
    fl = k % 3 == 0
    K.plant(mar, f, ML, MR, 'stand', None, ra=(4 + (3 if fl else 0), -22), re=84 - (6 if fl else 0), la=(0, 5), le=8,
            head=(34, 0, 4 if k % 4 < 2 else -2), body=(6, 0, 0))
mar.face(1, 'flat'); mar.face(20, 'smirk'); mar.face(30, 'grin')

# ---- camera: slow push-in from the front, 35 mm
cam = B.cam((0, 0, 0), (0, 0, -1), lens=35)
T.cam_key(cam, 1, Vector((HX + 1.55, HY - 4.2, 1.95)), Vector((HX - 0.20, HY, 1.15)), lens=30, focus=4.6, fstop=4)
T.cam_key(cam, 20, Vector((HX + 1.40, HY - 3.7, 1.95)), Vector((HX - 0.08, HY, 1.20)), lens=32, focus=4.0, fstop=3.5)
T.cam_key(cam, FRAMES, Vector((HX + 1.20, HY - 3.15, 1.92)), Vector((HX + 0.0, HY, 1.28)), lens=35, focus=3.4, fstop=3.2)

B.finish()
K.lean_paths(s)
K.render_block(s, mode, KEYF, __file__)
