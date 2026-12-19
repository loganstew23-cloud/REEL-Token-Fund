"""SHOT 05 (14.02-16.97 s): The kids who called me short? They call me sir now.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
FRONT LAWN by the sidewalk, DAY. Me (12 m) stand on the front lawn facing the street. Tyler, Jay and Marcus (Part 1's bullies)
stand in a row in front of my right sneaker, facing me. Fr 1-10 "the kids who called me short": old swagger (Tyler hands on hips,
Marcus arms crossed, Jay hands in pockets, 'smirk'). Fr 14 "short?": they look UP (camera tilts up with them), swagger drains:
'worried', lean back, gulp. Fr 28 "sir": all three snap a stiff salute together (1-2 frame anticipation, overshoot, hold),
Jay throws in a little bow. I look down at them, 'chill' smirk, one slow nod (fr 29-34).
Camera: at ground level beside my right sneaker (heel side), looking out at the boys past the toe, then tilts up to my face
leaning over them (low, steep), boys still in the bottom of frame."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W = W2.W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # Part 1's folder (added by world2) has its own kit_q2
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=8, b=16, c=31)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-40, x1=40)
K.fix_lamps()
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- me
GX, GY = 2.4, 12.4
me = W2.giant(12)
LEAN = 14
BOYS = Vector((-1.1, 8.0, 1.6))
CAMEND = Vector((-3.3, 5.3, 0.95))
LOOK = lambda f: BOYS if f < 14 else CAMEND      # from 'short?' on I look down at the lens (at them, at you)
def my(f, expr=None, nod=0, **kw):
    d = dict(body=(LEAN, 0, 0), ll=(LEAN, 4), rl=(LEAN, 4), la=(-4, 5), ra=(-4, 5), le=10, re=10)
    d.update(kw)
    def post(c):
        h = K.look_at(c, LOOK(f)); c.neck.rotation_euler = (rad(h[0] + nod), rad(4), rad(h[1]))
    K.plant(me, f, (GX, GY, 0), 0, 'stand', expr, post=post, **d)
my(1, 'meh', nod=-8)
my(12, None, nod=-6)
my(16, 'chill')                                  # looks down at them as they look up
my(27, None)
my(30, 'smirk', nod=12)                          # one slow nod on "sir"
my(33, 'chill', nod=-1)
my(35, None)

# ---------------------------------------------------------------- the boys (facing me, in front of my right sneaker)
ty, jy, mx = W.friend(0), W.friend(1), W.friend(2)
BY = 8.0
SPOTS = {'tyler': (-2.35, BY + 0.1), 'jay': (-1.15, BY - 0.3), 'marcus': (0.05, BY + 0.05)}
FACE = Vector((-0.9, 12.0, 10.0))     # they face the camera side, looking up at me
def spot(c): x, y = SPOTS[c.name]; return (x, y, 0.0)
def rz(c): return K.face_to(spot(c), FACE) + 180 * 0   # face me
SWAG = {'tyler': dict(la=(-6, 3), ra=(-6, 3), le=6, re=6, body=(-3, 0, 4), head=(-10, 14, 8), rl=(-6, 8), rk=6),  # 'cool' lean
        'jay': dict(la=(-8, 4), ra=(-8, 4), le=4, re=4, head=(-4, 0, -6), body=(-4, 0, 0)),    # hands in pockets, leaning back
        'marcus': dict(la=(4, 8), ra=(-4, 8), le=14, re=10, head=(-14, 0, 2), body=(-4, 0, 0))}  # chin up, chest out
SALUTE = dict(la=(0, 3), le=4, ra=(95, 55, 0), re=150, body=(-3, 0, 0), head=(-38, 0, 0))
for i, c in enumerate((ty, jy, mx)):
    p, r = spot(c), rz(c); sw = SWAG[c.name]; o = i * 1                     # one-frame offsets: not robotic
    K.plant(c, 1, p, r, 'stand', 'smirk', **sw)
    K.plant(c, 8 + o, p, r, 'stand', None, **dict(sw, head=(sw['head'][0] - 4, 10 * (1 if i % 2 else -1), sw['head'][2])))
    # "short?": look up up up, swagger drains
    K.plant(c, 12 + o, p, r, 'stand', 'open', **dict(sw, head=(-30, 0, 0)))
    K.plant(c, 14 + o, p, r, 'stand', 'worried', la=(5, 6), ra=(5, 6), le=20, re=20, body=(-8, 0, 0), ll=(-8, 4), rl=(-8, 4), head=(-28, 0, 4))
    K.plant(c, 18 + o, p, r, 'stand', None, la=(8, 4), ra=(8, 4), le=30, re=30, body=(-6, 0, 0), ll=(-6, 4), rl=(-6, 4), head=(-25, 0, -5))
    K.plant(c, 23, p, r, 'stand', None, la=(10, 4), ra=(10, 4), le=36, re=36, body=(-5, 0, 0), ll=(-5, 4), rl=(-5, 4), head=(-27, 0, 3))
    # anticipation (gulp, sink) then SNAP salute on "sir"
    K.plant(c, 26, p, r, 'stand', 'worried', la=(4, 2), ra=(4, 2), le=10, re=10, body=(6, 0, 0), ll=(6, 4), rl=(6, 4), lk=10, rk=10, head=(-30, 0, 0))
    bow = 22 if c.name == 'jay' else 0
    K.plant(c, 28, p, r, 'stand', 'determined', **dict(SALUTE, ra=(100, 60, 0), body=(-6 + bow, 0, 0), ll=(-6 + bow, 3), rl=(-6 + bow, 3),
                                                     head=(-36 - bow, 0, 0), lift=0.05))
    K.plant(c, 30, p, r, 'stand', None, **dict(SALUTE, body=(-2 + bow, 0, 0), ll=(-2 + bow, 3), rl=(-2 + bow, 3), head=(-40 - bow * 0.6, 0, 0)))
    K.plant(c, 35, p, r, 'stand', 'worried' if i == 1 else 'determined', **dict(SALUTE, body=(-2, 0, 0), ll=(-2, 3), rl=(-2, 3), head=(-42, 0, 0)))

# ---------------------------------------------------------------- camera: low beside my right sneaker, tilting up
cam = B.cam((0, 0, 0), (0, 0, -1), lens=18)
bpy.context.scene.frame_set(28); bpy.context.view_layer.update()
FACEW = me.neck.matrix_world @ Vector((0, 0, 0.7 * me.U))
def frame_both(c, w=0.62, dz=0.0):    # look target between my face and the boys' heads
    return FACEW * w + Vector((-1.1, BY, 1.6)) * (1 - w) + Vector((0, 0, dz))
for f, loc, look, lens in ((1, (-0.85, 11.9, 0.42), (-1.0, BY, 1.0), 20),
                           (12, (-1.05, 11.0, 0.8), (-1.0, BY, 1.35), 18),
                           (17, (-1.1, 10.75, 0.85), (-1.0, BY, 1.5), 17),     # holds on their faces as they look up
                           (21, (-4.3, 9.4, 0.75), frame_both(0, 0.45), 18),     # swing out past them...
                           (26, (-3.9, 6.2, 0.9), frame_both(0, 0.58), 17),      # ...round behind them: me looking down
                           (30, (-3.35, 5.4, 0.95), frame_both(0, 0.6), 16),
                           (35, (-3.2, 5.2, 0.95), frame_both(0, 0.61), 16)):
    T.cam_key(cam, f, Vector(loc), Vector(look), lens=lens, focus=Vector((-1.1, BY, 1.3)), fstop=8.0)

B.finish()
B.shake(cam, 27, 31, amp=0.006, freq=8)
K.render_block(s, mode, KEYF, __file__)
