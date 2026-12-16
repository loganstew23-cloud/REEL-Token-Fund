"""SHOT 13 (37.58-41.07 s): I skip across the pool like a rock and land face first in the nachos.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
Side tracking shot across the main pool (camera east of the pool, moving -Y with me). Me, already airborne off the lip,
flat-spins like a skipping stone and skims the water 3 times (splashes getting smaller, bounces lower), the last skip
throws him over the far coping; he barrel-rolls face down, arms out like Superman, and SLAMS face first into the main
nacho tray on the snack-bar counter (fr 28, "face first"): chips burst up, the cheese blob squashes, the vendor in the
serving window jumps back with his hands up. Legs flop down and dangle over the counter front. Camera swings from the
side view round to a 3/4 front view of the counter for the hit; small shake on the impact."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 42; KEYF = dict(a=9, b=22, c=33)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=True, twisty=False)
SN = H['snack']
SN['tray'].location.y = 1.75                       # main tray a touch further back on the counter (head lands in it)
vspot = K.snack_open(SN)
T.anim_setup(FRAMES)

# ---- me: pivot at the belly; flat skipping-stone spin, 3 skips, barrel roll face down, slam into the tray
h = W.hero(); K.lose_right_flipflop(h)
P = K.pivot(h, 'heroPiv')
WZ = 0.02                                           # pivot height with the body lying on the water surface
IMPACT = 28
LAND = Vector((1.5, -15.13, 1.31))
# arcs: (f0, f1, y0, y1, z0, z1, apex extra)
ARCS = [(1, 5, 10.0, 5.6, 2.75, WZ, 0.25), (5, 11, 5.6, 0.6, WZ, WZ, 1.05), (11, 16, 0.6, -3.6, WZ, WZ, 0.55),
        (16, IMPACT, -3.6, LAND.y, WZ, LAND.z, 1.7)]
def spin(f):                                         # flat spin about world Z (degrees), ends on 540 = head -Y
    pts = [(1, 0), (5, 70), (11, 190), (16, 290), (24, 500), (IMPACT, 540)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= f <= b: return va + (vb - va) * (f - a) / (b - a)
    return 540
def roll(f):                                         # barrel roll onto the belly during the last arc
    if f <= 17: return 0
    if f >= 24: return 180
    u = (f - 17) / 7; return 180 * (3 * u * u - 2 * u ** 3)
HP = {}
for (f0, f1, y0, y1, z0, z1, hp) in ARCS:
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0)
        z = z0 + (z1 - z0) * u + 4 * hp * u * (1 - u)
        if f == f1 and f1 != IMPACT: z = WZ - 0.05      # dip into the water on each skip
        HP[f] = Vector((1.5 + 0.08 * math.sin(f * 0.7), y0 + (y1 - y0) * u, z))
        K.kp(P, f, HP[f], (-90, roll(f), spin(f)))
K.kp(P, IMPACT + 1, LAND + Vector((0, -0.03, 0.06)), (-90, 180, 180))     # tiny rebound
K.kp(P, IMPACT + 3, LAND, (-90, 180, 180))
K.kp(P, FRAMES, LAND, (-90, 180, 180))
# limbs
star = dict(la=(0, 80), ra=(0, 80), le=12, re=12, ll=(0, 16), rl=(0, 16), head=(-10, 0, 0))
for f in range(1, 17, 3):
    w = 6 * math.sin(f)
    h.pose(**dict(star, la=(w, 80 + w), ra=(-w, 80 - w), ll=(w, 16), rl=(-w, 16))); h.key(f, root=False)
h.pose(la=(0, 120), ra=(0, 120), le=10, re=10, ll=(0, 8), rl=(0, 8), head=(-20, 0, 0)); h.key(20, root=False)
h.pose(la=(0, 168), ra=(0, 168), le=0, re=0, ll=(0, 4), rl=(0, 4), lk=10, rk=10, head=(-25, 0, 0)); h.key(25, root=False)   # Superman
h.pose(la=(0, 168), ra=(0, 168), le=0, re=0, ll=(0, 4), rl=(0, 4), lk=5, rk=5, head=(-15, 0, 0)); h.key(IMPACT - 1, root=False)
h.pose(la=(0, 110), ra=(0, 105), le=20, re=25, ll=(10, 10), rl=(10, 12), lk=20, rk=25, head=(12, 0, 0)); h.key(IMPACT, root=False)  # SLAM
h.pose(la=(0, 98), ra=(0, 94), le=30, re=35, ll=(55, 8), rl=(60, 10), lk=30, rk=20, head=(8, 0, 4)); h.key(IMPACT + 3, root=False)
h.pose(la=(0, 92), ra=(0, 90), le=35, re=40, ll=(90, 6), rl=(80, 8), lk=12, rk=25, head=(6, 0, 4)); h.key(IMPACT + 6, root=False)
h.pose(la=(0, 90), ra=(0, 88), le=35, re=40, ll=(72, 6), rl=(86, 8), lk=22, rk=10, head=(6, 0, 4)); h.key(IMPACT + 10, root=False)
h.pose(la=(0, 90), ra=(0, 88), le=35, re=40, ll=(80, 6), rl=(78, 8), lk=16, rk=16, head=(6, 0, 4)); h.key(FRAMES, root=False)
h.face(1, 'scream'); h.face(20, 'shock'); h.face(IMPACT, 'tired')
# splashes (smaller each skip) + a skim streak of droplets
for i, (f, y, sz) in enumerate(((5, 5.6, 1.25), (11, 0.6, 0.9), (16, -3.6, 0.6))):
    W.splash(f'skip{i}', (1.5, y, W.WATER_Z), f, sz, n=16 - 3 * i, seed=3 + i, life=9)
# impact: chips burst, cheese squash
K.chip_burst(SN['tray'], IMPACT, n=12, up=1.7, spread=1.2, life=10)
K.head_chip(h, f_on=IMPACT + 1)

# ---- the vendor in the serving window: idles, sees him coming, jumps back hands up
v = W.guest(4, 'vendor')
vp = vspot + Vector((-1.1, 0.1, 0))
v.at(1, vp, 180, 'idle', 'smile', la=(30, 8), ra=(40, 8), le=50, re=60)
v.at(16, vp, 180, 'idle', None, la=(30, 8), ra=(40, 8), le=50, re=60, head=(4, -10, 0))
v.at(22, vp, 180, 'stand', 'open', la=(20, 10), ra=(20, 10), le=30, re=30, head=(-14, 10, 0), body=(-4, 0, 0))
v.at(IMPACT, vp, 180, 'stand', None, la=(30, 20), ra=(30, 20), le=60, re=60, head=(-6, 0, 0), body=(6, 0, 0))   # anticipation flinch
v.at(IMPACT + 2, vp + Vector((-0.15, -0.45, 0.22)), 185, 'stand', 'scream', la=(165, 30), ra=(165, 30), le=15, re=15, head=(-12, 0, 0), body=(-14, 0, 0))
v.at(IMPACT + 5, vp + Vector((-0.2, -0.6, 0.0)), 185, 'stand', None, la=(155, 32), ra=(160, 30), le=25, re=20, head=(-8, 0, 0), body=(-10, 0, 0))
v.at(FRAMES, vp + Vector((-0.2, -0.6, 0.0)), 188, 'stand', 'shock', la=(150, 34), ra=(155, 32), le=30, re=25, head=(-6, -8, 0), body=(-8, 0, 0))

# ---- a few guests watching from the far (west) deck
W.extras([('guest', 0, (-9.6, 4.5, 0), -90, 'stand|idle', 'open'), ('guest', 3, (-9.4, -2.0, 0), -100, 'point', 'open'),
          ('kid', 1, (-9.2, 0.8, 0), -80, 'cheer|stand', 'grin'), ('guest', 2, (-4.0, -12.4, 0), -20, 'stand|idle', 'open')], 1, FRAMES)

# ---- camera: side track -Y with me, swing round to the 3/4 front of the counter for the slam
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
cam = B.cam((10.0, 9.0, 2.8), (1.5, 9.4, 1.8), lens=24, focus=8.5, fstop=5)
SIDE = lambda f: Vector((8.3 - 0.02 * f, HP[f].y + 0.5, 1.75 + 0.2 * HP[f].z))
FRONT = Vector((5.0, -13.2, 2.6))
for f in list(range(1, IMPACT, 2)) + [IMPACT]:
    w = sm((f - 16) / (IMPACT - 16))
    loc = SIDE(f).lerp(FRONT, w)
    look = Vector((HP[f].x, HP[f].y - 0.4 * w, 0.55 + 0.6 * HP[f].z)).lerp(Vector((1.4, -15.8, 1.4)), sm((f - 22) / 6) * 0.7)
    T.cam_key(cam, f, loc, look, lens=27 + 1 * w, focus=(look - loc).length, fstop=5)
T.cam_key(cam, FRAMES, Vector((4.6, -13.6, 2.5)), Vector((1.6, -15.75, 1.2)), lens=24, focus=3.6)

B.finish()
K.relinear()
B.shake(cam, IMPACT, IMPACT + 6, amp=0.02, freq=8)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
