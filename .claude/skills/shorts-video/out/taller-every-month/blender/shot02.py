"""SHOT 02 (4.14-8.12 s, F48): Before that, I was five foot nothing, and the whole town let me know.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
DOWNTOWN north sidewalk. Me (month 0, 1.40 m) trudge +X past the shop fronts, hands down, eyes on the ground ('meh').
The townspeople turn to me one by one, point and laugh; the old lady pats the top of my head on "five foot nothing" (f19-25);
the barber laughs from his shop doorway (foreshadows 04). Camera: low tracking dolly from the road at my eye height, moving
with me; on "whole town" (f33) it cranes up and back to show the whole row of people pointing at the tiny kid."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 48; KEYF = dict(a=10, b=22, c=44)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.town(detail=0.5, downtown_on=True, school_on=False, x0=50, x1=125)
K.downtown_plaza(60, 112)
T.anim_setup(FRAMES)

G = 0.12                                   # sidewalk / plaza top
X0, X1, HY = 78.4, 84.9, 6.30              # my walk
def hx(f): return X0 + (X1 - X0) * (f - 1) / (FRAMES - 1)
def head(f): return Vector((hx(f), HY, G + 1.3))

# ---- me: short quick steps, hands down, head hung; nods under the pat
me = W.hero(0)
PAT = {19: 0, 21: 1, 23: 0, 25: 1}          # old lady's hand: up / down (on my head)
def me_over(f):
    d = dict(la=(-4 + 10 * math.sin(f), 4), ra=(4 - 10 * math.sin(f), 4), le=10, re=10, head=(16, 0, 0), body=(6, 0, 0))
    if 20 <= f <= 26: d['head'] = (24, -6, -6); d['body'] = (9, 0, -3)          # shrinks under the pats
    if f >= 30: d['head'] = (14, -14, 0)                                          # side-eye at the laughing crowd
    return d
K.walk(me, 1, FRAMES, (X0, HY, G), (X1, HY, G), period=8, rot_z=90, sw=24, up=0.02, over=me_over)
me.face(1, 'meh'); me.face(20, 'frown'); me.face(27, 'meh'); me.face(36, 'flat')

# ---- the town, one by one (turn frames on the words)
tgt = lambda f: (hx(f), HY)
people = [
    # (builder, loc, idle rot, turn frame, idle pose)
    (lambda: W.townie(4), (76.9, 7.45), 200, 3, 'idle'),      # red cap: right behind me at the start ("Before")
    (lambda: W.townie(0), (81.7, 9.4), 175, 8, 'idle'),      # glasses: looking in the shop window ("that")
    (lambda: W.townie(2), (83.5, 7.75), -110, 26, 'idle'),    # yellow quiff, chatting with teal ("nothing")
    (lambda: W.townie(3), (84.45, 8.05), 110, 28, 'idle'),
    (lambda: W.barber(), (86.0, 11.6), 0, 30, 'stand'),       # the barber in his doorway
    (lambda: W.townie(5), (87.7, 7.35), 30, 33, 'idle'),      # "whole"
    (lambda: W.townie(6), (74.5, 11.55), 0, 36, 'stand'),     # shop owner in the next doorway ("town")
    (lambda: W.townie(7), (89.6, 8.9), -150, 38, 'idle'),
]
for k, (mk, (x, y), r0, ft, ip) in enumerate(people):
    K.laugh_point(mk(), (x, y, G), r0, ft, FRAMES, tgt, G, idle=ip, idle_expr='smile', seed=k)

# ---- the old lady pats my head ("five foot nothing"), then chuckles
ol = W.townie(1, 'oldlady')
OLY = HY + 0.6; OLR = 0          # square to the street, 0.6 m behind my lane (clear of my swinging arm)
ol.root.location = (hx(21) + 0.5, OLY, G); ol.root.rotation_euler = (0, 0, rad(OLR))
HT = K.head_top(me, 21); print('my head top', HT)
fwd = K.reach(ol, 'R', HT + Vector((0, 0.02, 0.08)), None, lock_y=True, ra=(120, -4), re=12, la=(8, 6), body=(24, 0, 0), head=(18, -14, 0))
OL = ol.root.location.copy(); print('old lady at', OL, 'fwd', fwd)
def ol_pose(f, up):
    return dict(ra=(fwd + (16 if up else 0), -4), re=12 + (14 if up else 0), la=(8, 6), body=(24, 0, 0), head=(18, -14, 0))
K.plant(ol, 1, OL, OLR - 25, 'idle', 'smile')
K.plant(ol, 13, OL, OLR - 30, 'idle', None, head=(6, -20, 0))
K.plant(ol, 17, OL, OLR, 'stand', 'happy', ra=(80, -6), re=30, body=(12, 0, 0), head=(12, -12, 0))     # reaching out
for f, dn in PAT.items():
    K.plant(ol, f, OL, OLR, 'stand', None, **ol_pose(f, not dn))
K.plant(ol, 28, OL, OLR - 20, 'stand', 'grin', ra=(40, 10), re=90, la=(30, -20), le=90, body=(-4, 0, 0), head=(-12, -25, 6))  # chuckle
K.laugh_point(ol, OL, OLR - 20, 31, FRAMES, tgt, G, idle='stand', f_start=29, idle_expr='happy', seed=9)

# ---- camera: low dolly from the road at my eye height, moving with me; crane up + back on "whole town" (f33)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=28)
T.cam_key(cam, 1,  Vector((hx(1) - 1.25, 1.95, 1.10)), Vector((hx(1) + 0.55, 7.8, 1.40)), lens=26, focus=4.7, fstop=4)
T.cam_key(cam, 9,  Vector((hx(9) - 0.95, 2.05, 1.10)), Vector((hx(9) + 0.50, 7.8, 1.40)), lens=26, focus=4.5, fstop=4)
T.cam_key(cam, 17, Vector((hx(17) + 0.10, 2.30, 1.12)), Vector((hx(17) + 0.10, 7.4, 1.42)), lens=27, focus=4.1, fstop=4)   # swings ahead
T.cam_key(cam, 23, Vector((hx(23) + 0.95, 2.55, 1.15)), Vector((hx(23) - 0.05, 7.0, 1.42)), lens=28, focus=3.9, fstop=4)   # the pat, 3/4 front
T.cam_key(cam, 30, Vector((hx(30) + 0.80, 2.30, 1.20)), Vector((hx(30) + 0.10, 7.6, 1.40)), lens=27, focus=4.2, fstop=4)
T.cam_key(cam, 35, Vector((hx(35) + 0.30, 1.30, 1.90)), Vector((hx(35) + 0.40, 8.2, 1.15)), lens=25, focus=5.6, fstop=5)
T.cam_key(cam, 41, Vector((hx(41) - 0.10, 0.60, 2.70)), Vector((hx(41) + 0.45, 9.4, 1.25)), lens=23, focus=7.0, fstop=7)
T.cam_key(cam, FRAMES, Vector((hx(FRAMES) - 0.30, 0.10, 3.20)), Vector((hx(FRAMES) + 0.40, 9.8, 1.25)), lens=22, focus=7.8, fstop=8)

B.finish()
K.lean_paths(s)
K.render_block(s, mode, KEYF, __file__)
