"""SHOT 09 (27.36-30.40 s, F36): The news sent a helicopter just to get my good side.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]
STREET, DAY. Me (12 m) stand in Maple Street in front of our house. The news helicopter (the 7 on its door) swings round from
behind my right shoulder, buzzes close past the camera across my forehead ("helicopter", fr 12) and hovers off my left side,
nose to me. I follow it with my head (chill), smooth my hair with one hand ("just to get my", fr 20-26), then strike the
'cool' pose: chin up, head turned so my good cheek faces its camera, eyes half-lidded, smirk ("good side", fr 29-32).
Camera: orbits at head height from front-right to front-left, the house roofs and the town far below."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W, T, B = W2.W, W2.T, W2.B
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # world2 puts Part 1's folder first: its kit_q3 would shadow ours
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=12, b=22, c=32)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=1.0, downtown_on=False, school_on=False, x0=-90, x1=90)
K.fix_lamps()
W2.mountains()
K.hide(['eye_L', 'eye_R', 'pupil_L', 'pupil_R', 'eye_lid_L', 'eye_lid_R'])   # day: no hint of the breather's eyes (glow leaks round the lids)
K.hide([f'vt{k}' for k in range(15) if abs(-84 + 12 * k + 6) < 20 and k % 2 == 0] + ['lampS2'])   # trees/lamps between the camera and me

# ---------------------------------------------------------------- me
G = Vector((0.0, 0.6, 0.03))           # feet on the road
me = W2.giant(12)
U = me.U
heli = W2.helicopter('heli', (0, 0, 12), 0)
T.anim_setup(FRAMES)

HEAD = Vector((G.x, G.y, 4.0 * U + 0.64 * U))      # face centre (approx.)

# helicopter flight: angle b around my head (0 = in front of me, + = my left / +X), radius r, height z
PATH = [(1, -128, 9.5, 11.6), (5, -95, 9.5, 11.9), (9, -45, 10.0, 12.4), (12, -8, 10.5, 12.6), (15, 25, 10.0, 12.3),
        (19, 40, 9.0, 11.8), (23, 44, 8.6, 11.5), (28, 46, 8.4, 11.3), (32, 46, 8.4, 11.45), (36, 47, 8.4, 11.3)]
def hp(b, r, z): return Vector((HEAD.x + r * math.sin(rad(b)), HEAD.y - r * math.cos(rad(b)), z))
prev_yaw = None
for i, (f, b, r, z) in enumerate(PATH):
    p = hp(b, r, z)
    if f <= 19:     # flying: nose along the path (counter-clockwise seen from above), pitched down, banked into the turn
        yaw = b + 90; pitch = 12 if f <= 15 else 7; roll = 14
    else:           # hovering: nose turns to me, level
        to = HEAD - p; yaw = math.degrees(math.atan2(to.x, -to.y)) + (0 if f < 28 else 0); pitch = 2; roll = 0
    if prev_yaw is not None:
        yaw = prev_yaw + ((yaw - prev_yaw + 180) % 360 - 180)
    prev_yaw = yaw
    K.key_obj(heli, f, loc=p, rot=(pitch, roll, yaw))
W2.spin('heli', 1, FRAMES)

# head follows the helicopter: turn = its angle, clipped, rest goes into a small body twist
def look(b, nod=-6, tilt=0):
    t = max(-78, min(78, b)); tw = max(-14, min(14, (b - t) * 0.5 + t * 0.12))
    return dict(head=(nod, t - tw, tilt), body=(0, tw, 0))
POCK = dict(la=(-4, 4), ra=(-4, 4), le=8, re=8)
K.plant(me, 1, G, 0, 'pockets', 'chill', **dict(POCK, **look(-120, -4)))
K.plant(me, 5, G, 0, 'pockets', None, **dict(POCK, **look(-92, -6)))
K.plant(me, 9, G, 0, 'pockets', None, **dict(POCK, **look(-40, -10)))
me.face(8, 'sleep'); me.face(9, 'chill')                                     # slow bored blink
K.plant(me, 12, G, 0, 'pockets', 'meh', **dict(POCK, **look(-6, -14)))          # it buzzes right past my forehead
K.plant(me, 16, G, 0, 'pockets', None, **dict(POCK, **look(32, -10)))
K.plant(me, 19, G, 0, 'pockets', 'chill', **dict(POCK, **look(42, -6)))
# smooth my hair (right hand up to the right side of my head; head tilts into the hand)
HAIR = HEAD + Vector((-0.95 * U * 0.66, 0.25 * U, 0.75 * U))
def hair_post(c):
    K.reach_grid(c, 'R', HAIR, fwds=range(90, 181, 6), outs=range(-30, 91, 6), bends=(60, 80, 100, 120, 140),
                 la=(-4, 4), le=8, head=(-8, 40, -16), body=(0, 6, -3))
K.plant(me, 21, G, 0, 'pockets', 'chill', post=hair_post, la=(-4, 4), le=8, head=(-8, 40, -16), body=(0, 6, -3))
miss = (me.hand_world('R') - HAIR).length; print('hair reach miss', round(miss, 2))
HAIR2 = HAIR + Vector((-0.1 * U, 0.55 * U, -0.1 * U))     # swipe back over the ear
def hair_post2(c):
    K.reach_grid(c, 'R', HAIR2, fwds=range(90, 181, 6), outs=range(-30, 91, 6), bends=(60, 80, 100, 120, 140),
                 la=(-4, 4), le=8, head=(-10, 44, -18), body=(0, 6, -3))
K.plant(me, 24, G, 0, 'pockets', None, post=hair_post2, la=(-4, 4), le=8, head=(-10, 44, -18), body=(0, 6, -3))
# GOOD SIDE: snap into 'cool': chin up, cheek to the camera in the sky, half-lidded eyes, smirk (overshoot, settle)
K.plant(me, 27, G, 0, 'cool', None, la=(-4, 4), ra=(-4, 4), head=(-4, 30, 6), body=(-2, 8, 3))
K.plant(me, 29, G, 0, 'cool', 'chill', head=(-20, 52, 12), body=(-5, 12, 5))
K.plant(me, 31, G, 0, 'cool', None, head=(-16, 48, 10), body=(-4, 11, 4))
K.plant(me, 36, G, 0, 'cool', None, head=(-17, 50, 11), body=(-4, 11, 4))

# ---------------------------------------------------------------- camera: orbit at head height (front-right -> front-left)
cam = B.cam((0, -20, 11), HEAD, lens=30)
for f, a, R, z, look, lens in ((1, -28, 23.0, 11.6, (1.2, 0.6, 8.2), 36), (12, -12, 22.5, 11.8, (1.2, 0.6, 8.5), 37),
                               (22, 4, 22.0, 11.8, (1.8, 0.2, 9.0), 37), (30, 14, 21.5, 11.7, (2.6, -0.6, 9.6), 33),
                               (36, 19, 21.0, 11.6, (2.8, -0.7, 9.7), 34)):
    p = Vector((HEAD.x + R * math.sin(rad(a)), HEAD.y - R * math.cos(rad(a)), z))
    T.cam_key(cam, f, p, Vector(look), lens=lens, focus=R - 1.0, fstop=5.6)

B.finish()
W2.lin_after_finish('heli')
B.shake(cam, 10, 15, amp=0.006, freq=8, seed=3)          # rotor wash as it buzzes past
K.render_block(s, mode, KEYF, __file__)
