"""SHOT 12 (39.36-43.71 s): Month twelve, ten feet. I ride to school in the back of a truck.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
MAPLE STREET. Mom's red pickup drives +X at 6 m/s (wheels + hubcaps spinning), Mom at the wheel (seen through the open side window).
Me (m12, 3.50 m) sit in the truck bed, back against the tailgate, knees up, one arm draped over the side, the other on my knee:
my head and shoulders tower 1.5 m over the cab roof. "Ten feet" (fr 18-22): I turn my head to the camera, 'chill'; "ride to school"
(fr 32-40): one slow nod; road bumps bob me. A neighbour on the south lawn stops watering (the jet cuts out) and stares, mouth open.
Camera: drone tracking alongside at ~3.6 m, slowly swinging round to the front three-quarter."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 52; KEYF = dict(a=20, b=34, c=48)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-40, x1=40)
K.fix_lamps()
# back row behind the south houses (the high drone view looks down past them onto the next street)
for k, x in enumerate((-24, 0, 24)):
    wc, rc = W.HOUSE_COLS[(k + 3) % 6]; W.house(f'bk{k}', (x, -36, 0), 180, wc, rc, seed=k + 7)
for k, x in enumerate((-30, -12, 0, 12, 30)):
    W.tree(f'bkt{k}', (x + 3, -29 - (k % 2) * 3, 0), 7 + (k % 3), k + 3)
W.bush('nb_b', (1.4, -10.4, 0), 1.1); W.fence('nb_fence', (-6.0, -14.5), (6.0, -14.5), 1.0)

TY, X0, X1 = -1.6, -10.0, 15.5                 # lane (clear of the parked car at y -3.4), start/end x (0.5 m per frame)
truck = W.truck('truck', (X0, TY, 0.03), 90)
K.truck_cab_open('truck')
me = W.hero(12); mom = W.mom()
me.root.parent = truck; mom.root.parent = truck
T.anim_setup(FRAMES)
troot, wheels = K.truck_wheels('truck', 1, FRAMES, X0, X1, TY)
def xt(f): return X0 + (X1 - X0) * (f - 1) / (FRAMES - 1)

# ---------------------------------------------------------------- ME in the truck bed (local coords, facing forward = local -Y)
U = me.U; FLOOR = 1.0; PY = 2.2
LEGS = dict(ll=(112, 7), rl=(112, 7))
# solve the knee bend so the feet rest on the bed floor with the seat on it
me.root.location = (0, PY, FLOOR + 0.5 * U - 2.0 * U); me.root.rotation_euler = (0, 0, 0)
best = None
for lk in range(60, 150, 2):
    me.pose(**LEGS, lk=lk, rk=lk, body=(-8, 0, 0)); z = K.feet_min_z(me)
    if z >= FLOOR - 0.005 and (best is None or z < best[1]): best = (lk, z)
LK = best[0] if best else 95
SIT = dict(LEGS, lk=LK, rk=LK, la=(-4, 34), le=25, ra=(46, -14), re=48, body=(-8, 0, 0))
def me_key(f, head=(0, 0, 0), bob=0.0, expr=None, **over):
    me.root.location = (0, PY, FLOOR + 0.5 * U - 2.0 * U + bob); me.root.rotation_euler = (0, 0, 0)
    d = dict(SIT, head=head); d.update(over); me.pose(**d); me.key(f)
    if expr: me.face(f, expr)
me_key(1, head=(-4, 0, 0), expr='meh')
me_key(8, head=(-4, 0, 2), bob=0.025)
me_key(10, head=(-4, 0, 0))
me_key(16, head=(-2, 0, 0))
me_key(20, head=(-6, 52, 6), expr='chill')          # "ten feet": look at the camera
me_key(26, head=(-6, 50, 4), bob=0.02)
me_key(28, head=(-6, 50, 4))
me_key(32, head=(-6, 46, 4))
me_key(35, head=(12, 40, 4))                         # slow nod on "ride to school"
me_key(38, head=(-8, 40, 4))
me_key(42, head=(-4, 26, 2), bob=0.025)
me_key(44, head=(-4, 22, 2))
me_key(FRAMES, head=(-6, 18, 0), expr=None)
me.face(44, 'meh'); me.face(48, 'chill')

# ---------------------------------------------------------------- MOM driving (seat inside the cab, head in the window band)
mom.sit_at((0.45, -0.12, 0.63), 0, 'sit', f=1, expr='smile', la=(84, -8), ra=(84, -8), le=25, re=25)
mom.sit_at((0.45, -0.12, 0.63), 0, 'sit', f=24, la=(84, -8), ra=(84, -8), le=25, re=25, head=(0, 10, 0))
mom.sit_at((0.45, -0.12, 0.63), 0, 'sit', f=FRAMES, la=(84, -6), ra=(84, -10), le=25, re=25, head=(0, -4, 0))

# ---------------------------------------------------------------- the neighbour watering his lawn (south side), stops and stares
nb = W.townie(5, 'neighbour'); NB = (4.2, -8.5, 0.0)
noz = K.hose_rig(nb)
WATER = dict(ra=(52, -4), re=8, la=(0, 6), head=(8, 0, 0))
K.act(nb, 1, NB, -90, 'stand', 'smile', **WATER)
K.act(nb, 12, NB, -90, 'stand', None, **dict(WATER, ra=(54, 2)))
K.act(nb, 24, NB, -90, 'stand', None, **dict(WATER, ra=(52, -6), head=(4, 30, 0)))
K.act(nb, 27, NB, -90, 'stand', 'open', **dict(WATER, head=(-4, 70, 0)))
K.act(nb, 30, NB, -120, 'stand', 'shock', ra=(12, 4), re=10, la=(4, 8), head=(-10, 60, 0), body=(-4, 0, 0))
K.act(nb, 36, NB, -130, 'stand', None, ra=(8, 4), re=8, la=(2, 8), head=(-10, 50, 0), body=(-5, 0, 0))
K.act(nb, FRAMES, NB, -130, 'stand', None, ra=(8, 4), re=8, la=(2, 8), head=(-8, 62, 0), body=(-5, 0, 0))
# water jet (world space) from the nozzle tip at the watering pose to the lawn
nb.root.location = NB; nb.root.rotation_euler = (0, 0, rad(-90)); nb.P('stand', **WATER); bpy.context.view_layer.update()
tip = nb.el['R'].matrix_world @ Vector((0, 0, -0.86 * nb.U - 0.34))
jet = K.water_arc('jet', tip, (NB[0] - 1.9, NB[1] - 0.2, 0.02), up=0.3)
for o in jet: B.show(o, 1, True); B.show(o, 27, False)

# ---------------------------------------------------------------- camera: alongside at drone height -> front three-quarter
cam = B.cam((0, 0, 0), (0, 0, -1), lens=26)
KEYS = [(1, (-1.6, 6.6, 3.8), (-1.3, -1.6, 2.2), 26), (20, (-0.6, 6.4, 3.7), (-1.2, -1.6, 2.3), 27),
        (36, (2.2, 5.8, 3.5), (-1.0, -1.6, 2.3), 28), (FRAMES, (5.0, 4.6, 3.2), (-0.7, -1.6, 2.4), 29)]
def rel(f):
    for (fa, la, ta, lna), (fb, lb, tb, lnb) in zip(KEYS, KEYS[1:]):
        if fa <= f <= fb:
            t = (f - fa) / (fb - fa); t = t * t * (3 - 2 * t)
            L = Vector(la).lerp(Vector(lb), t); Tg = Vector(ta).lerp(Vector(tb), t); return L, Tg, lna + (lnb - lna) * t
for f in list(range(1, FRAMES, 3)) + [FRAMES]:
    L, Tg, ln = rel(f); off = Vector((xt(f), 0, 0))
    T.cam_key(cam, f, L + off, Tg + off, lens=ln, focus=(L - Tg).length, fstop=6)

B.finish()
K.linear([troot] + wheels)
K.render_block(s, mode, KEYF, __file__)
