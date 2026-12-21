"""SHOT 04 (14.06-19.35 s, F63): Past the glass, there's only white fog. Grandpa says that's the end of the world.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
North edge: the glass wall comes down to the snow drift. f1-28 the camera starts low behind Grandpa's bench (two backs, the curved
glass, the fog's huge dark shapes drifting) and pushes over their heads up to the glass while the lens goes 24 -> 50 (dolly-zoom):
the frame fills with fog. f28-34 a fast swing out to the side; f34-63 a slow arc toward their faces, the fog glowing behind.
Grandpa lifts his arm on "Grandpa" (f39) and points at the fog, then nods slowly ("the end of the world" f52-57), 'flat' and wise.
I look at the fog, then at him ('worried')."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 63; KEYF = dict(a=1, b=26, c=52)
rad = math.radians
F_GP, F_SAYS, F_END, F_WORLD = 39, 45, 52, 57

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']
bench = W.H['bench']; GZ = bench.location.z; SEAT = GZ + 0.53
gz = W.ground_z
fog = W.H['fog']
# world.py puts the bench INSIDE outer-ring house14 (a = 90 deg, r 37.5, body out to r 44.5) and pine 'pineo1' (r 41, 90 deg):
# both hidden for this shot (reported to the lead)
for n in ('house14', 'pineo1'):
    o = bpy.data.objects[n]
    for x in [o] + list(o.children_recursive): x.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith(('house14_', )): o.hide_render = True
fog.rotation_euler = (0, 0, 0); fog.keyframe_insert('rotation_euler', frame=1)
fog.rotation_euler = (0, 0, rad(10)); fog.keyframe_insert('rotation_euler', frame=FRAMES)

# ---------------------------------------------------------------- Grandpa + me on the bench, facing the glass (+Y)
gp = W.grandpa(); gp.root.parent = t
me = W.me(); me.root.parent = t
GPX, MEX, BY = -0.5, 0.55, 40.0
def gsit(f, expr=None, **over): gp.sit_at((GPX, BY, SEAT), 180, 'sit', f, expr, **over)
def msit(f, expr=None, **over): me.sit_at((MEX, BY, SEAT), 180, 'sit', f, expr, **over)
HANDS = dict(la=(35, 6), ra=(35, 6), le=50, re=50)
gsit(1, 'flat', **HANDS, head=(-4, 0, 0))
gsit(F_GP - 4, None, **HANDS, head=(-6, 0, 0))
gsit(F_GP - 1, None, **dict(HANDS, ra=(60, 10), re=40), head=(-8, 0, 0))
POINT = dict(HANDS, ra=(146, -6), re=0)
gsit(F_GP + 2, 'flat', **POINT, head=(-12, 0, 0))
gsit(F_SAYS, None, **POINT, head=(-6, 4, 0))
for k, f in enumerate((48, 51, 54, 57, 60)):            # slow, wise nods
    gsit(f, None, **dict(POINT, ra=(146 - k * 3, -6)), head=(10 if k % 2 == 0 else -8, 6, 0))
gsit(FRAMES, None, **dict(POINT, ra=(132, -6), re=10), head=(4, 8, 0))
gp.face(F_WORLD, 'sleep'); gp.face(F_WORLD + 2, 'flat')   # a slow blink on "world"

msit(1, 'flat', **HANDS, head=(-6, 0, 0))
msit(18, None, **HANDS, head=(-10, -6, 0))
msit(F_GP, 'open', **HANDS, head=(-12, -4, 0))
msit(F_SAYS - 1, None, **HANDS, head=(-6, 10, 0))
msit(F_SAYS + 2, 'worried', **dict(HANDS, la=(30, 6), le=60), head=(-2, 48, 0), body=(0, 8, 0))   # looks at grandpa
msit(F_END, None, **dict(HANDS, la=(30, 6), le=60), head=(-6, 52, 4), body=(0, 10, 0))
msit(F_WORLD + 1, 'worried', **dict(HANDS, la=(30, 6), le=60), head=(-14, 24, 0), body=(0, 6, 0))     # back at the fog
msit(FRAMES, None, **dict(HANDS, la=(30, 6), le=60), head=(-16, 18, 0), body=(0, 6, 0))

# ---------------------------------------------------------------- slow snow
W.snow(n=20000, size=(0.045, 0.1))
W.snow('SnowNear', n=450, size=(0.02, 0.04), half=4.0, centre=(0.0, 40.6, 14 + gz(0, 41.5) + 2.0), seed=13)
T.anim_setup(FRAMES)
W.snow_fall(1, FRAMES, 0.7, 1.5)

# ---------------------------------------------------------------- camera: push over their heads to the glass (dolly-zoom), swing to the side, slow arc to the faces
rig = K.Rig((0, 36, 1.5), (0, 46, 3), lens=24, fstop=6.3)
def P(x, y, h): return Vector((x, y, gz(x, y) + h))
HEADS = Vector((0.0, BY, SEAT + 1.0))
rig.key(1, P(0.1, 36.2, 1.25), Vector((0.0, 46.0, 2.6)), 0, 24, focus=HEADS)
rig.key(10, P(0.08, 38.0, 1.7), Vector((0.0, 46.5, 2.9)), 0, 28, focus=HEADS)
rig.key(18, P(0.06, 39.8, 2.15), Vector((0.0, 47.0, 3.0)), 0, 34, focus=7.0)
rig.key(24, P(0.05, 42.0, 1.4), Vector((0.0, 48.0, 3.2)), 0, 44, focus=5.0)
rig.key(28, P(0.04, 43.2, 1.05), Vector((0.1, 49.0, 3.3)), 0, 50, focus=4.0)
rig.key(31, P(-1.2, 43.4, 0.95), Vector((-0.6, 44.0, 2.2)), -6, 36, focus=3.5)
FACES = Vector((0.0, BY + 0.1, SEAT + 0.75))
rig.key(34, P(-2.7, 42.7, 0.8), FACES, -3, 30, focus=FACES)
rig.key(F_GP, P(-2.55, 42.95, 0.8), FACES + Vector((0, 0.3, 0.1)), -2, 30, focus=FACES)
rig.key(F_END, P(-2.0, 43.3, 0.75), FACES + Vector((0.1, 0.2, 0.1)), -1, 32, focus=FACES)
rig.key(FRAMES, P(-1.55, 43.5, 0.72), FACES + Vector((0.15, 0.1, 0.08)), 0, 34, focus=FACES)
W.face_light(FACES + Vector((0, 0, 0.1)), Vector((-1.6, 43.2, SEAT + 1.6)), 35, 1.4, (0.82, 0.9, 1.0), 'FogKey')
W.face_light(FACES + Vector((0, 0, 0.1)), Vector((1.8, 38.0, SEAT + 1.8)), 20, 1.4, (1.0, 0.8, 0.6), 'TownRim')

B.finish()
if os.environ.get('CHECK'):
    K.check_cam(rig, 1, FRAMES, [], 0)
    for f in (1, 18, 28, 34, 52, 63):
        p = K.cam_world(rig, f); print('cam', f, tuple(round(v, 2) for v in p), 'above snow', round(p.z - gz(p.x, p.y), 2))
    if os.environ.get('DRY'): sys.exit()
K.lean(s)
A.render_block(s, mode, KEYF, __file__)
