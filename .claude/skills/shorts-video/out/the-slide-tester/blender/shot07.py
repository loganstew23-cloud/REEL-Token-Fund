"""SHOT 07 (21.23-24.01 s): So I climb all two hundred stairs.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
The '200' sign at the stair foot reads first. Me pumps up (determined) and charges the first flight; then time skips: he whizzes
up the switchbacks (flights 2-10 in a blur); the last two flights slow right down, slumped and dragging; he staggers onto the
top landing and folds over, hands on knees, panting. Camera orbits and rises up the stair tower with him."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 33; KEYF = dict(a=2, b=16, c=31)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False, props=True)
T.anim_setup(FRAMES)
ST = H['stairs']                                   # 200 step tops; flight 0 = 0..16, flight 10 = 167..182, flight 11 = 183..199

# ---- me: pump up -> charge flight 1 -> time-skip blur -> slump up the last flights -> hands on knees, panting
h = W.hero(); P0 = Vector((5.6, 38.75, 0))
h.at(1, P0, 180, 'stand', 'determined', la=(30, 10), ra=(30, 10), le=110, re=110, head=(-22, 0, 0))          # fists up, looks up the tower
h.at(3, P0 + Vector((0, 0.1, 0)), 182, 'stand', None, la=(-25, 10), ra=(-25, 10), le=60, re=60, ll=(15, 0), rl=(15, 0),
     lk=35, rk=35, body=(18, 0, 0), head=(-10, 0, 0), lift=-0.12)                                             # crouch: anticipation
K.climb(h, H, 4, 11, 0, 17, power=1.0, over=lambda f, u: dict(la=(-55 if f % 2 else 55, 8), ra=(55 if f % 2 else -55, 8), le=80, re=80,
        body=(20, 0, 0), head=(-12, 0, 0)))                                                                    # energetic first flight
h.face(4, 'grin')
K.climb(h, H, 12, 21, 19, 166, power=1.0, every=2, over=lambda f, u: dict(body=(22, 0, 0), head=(-14, 0, 0)))   # time skip: jump cuts up the flights
h.face(12, 'flat')
K.climb(h, H, 22, 25, 168, 183, power=0.9, over=lambda f, u: dict(la=(5, 6), ra=(5, 6), le=15, re=15, body=(28, 0, 0), head=(18, 0, 4)))
h.face(22, 'tired')
K.climb(h, H, 26, 30, 184, 199, power=0.8, over=lambda f, u: dict(la=(0, 4), ra=(0, 4), le=8, re=8, body=(36, 0, 0), head=(26, 0, 8),
        lift=-0.04))                                                                                            # dragging up the last one
TOP = Vector((6.15, 39.55, ST[-1].z))
def pant(f, k):
    h.at(f, TOP, 0, 'stand', None, la=(52 if k else 56, -4), ra=(52 if k else 56, -4), le=12, re=12, ll=(30, 2), rl=(30, 2), lk=38, rk=38,
         body=(52 if k else 58, 0, 0), head=(-66 if k else -58, 0, 0), lift=-0.16 if k else -0.19)
pant(31, 0); h.face(31, 'open'); pant(32, 1); h.face(32, 'tired'); pant(33, 0); h.face(33, 'open')

# ---- a few kids already waiting in the queue ropes (they watch him go)
W.extras([('kid', 0, (10.4, 30.8, 0), 200, 'stand', 'smile'), ('kid', 3, (12.4, 31.6, 0), 210, 'idle', 'open'),
          ('kid', 6, (10.4, 32.4, 0), 190, 'cheer|stand', 'grin')], 1, FRAMES)

# ---- camera: low on the '200' sign -> orbits and rises with him -> settles on the top landing
def mez(f):
    """me's feet height (approximate, from the climb mapping) for camera tracking."""
    if f <= 3: return 0.0
    if f <= 11: return ST[min(199, int(17 * (f - 4) / 7))].z
    if f <= 21: return ST[min(199, int(19 + 147 * (f - 12) / 9))].z
    if f <= 25: return ST[min(199, int(168 + 15 * ((f - 22) / 3) ** 0.9))].z
    if f <= 30: return ST[min(199, int(184 + 15 * ((f - 26) / 4) ** 0.8))].z
    return TOP.z
cam = B.cam((5.1, 33.2, 1.35), (5.0, 38.6, 1.35), lens=28, focus=5.0, fstop=4)
C0 = Vector((6.0, 41.5, 0))
T.cam_key(cam, 1, Vector((5.05, 33.25, 1.3)), Vector((5.0, 38.6, 1.45)), lens=28, focus=5.0, fstop=4.5)
T.cam_key(cam, 3, Vector((5.35, 33.3, 1.45)), Vector((5.1, 38.8, 1.5)), lens=28, focus=5.3, fstop=4.5)
def orbit(f, z, look_z=None):
    u = (f - 5) / 25.0
    a = rad(-2 + 62 * min(1, (f - 5) / 6.0) + 18 * max(0, min(1, (f - 11) / 15.0)))   # south ('200') -> east side: flights in profile
    R = 7.4 + 0.6 * math.sin(math.pi * u)
    loc = C0 + Vector((math.sin(a) * R, -math.cos(a) * R, z + 1.7 + 0.5 * u))
    T.cam_key(cam, f, loc, C0 + Vector((0, -0.8, (look_z if look_z is not None else z) + 0.9)), lens=26, focus=R - 0.5, fstop=8)
for f in (5, 7, 9, 11, 22, 24, 26):
    orbit(f, mez(f))
for f in (12, 14, 16, 18, 20):                       # jump cuts: the camera snaps with him (held 2 frames each)
    i = int(19 + 147 * (f - 12) / 9.0); orbit(f, ST[i].z)
T.cam_key(cam, 30, Vector((8.9, 36.3, TOP.z + 1.1)), TOP + Vector((0, 0, 0.62)), lens=32, focus=4.2, fstop=5.6)
T.cam_key(cam, FRAMES, Vector((8.55, 36.4, TOP.z + 1.0)), TOP + Vector((0, 0, 0.6)), lens=33, focus=3.95, fstop=5.6)

B.finish()
K.constant_range(K.rig_objs(h) + [cam], 12, 20)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
