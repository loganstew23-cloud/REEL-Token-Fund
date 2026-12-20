"""SHOT 06 (16.58-20.33 s): Month two, five ten, and girls start saying hi in the hallway.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
SCHOOL HALLWAY. Me (m2, 1.75 m: now as tall as everyone, just under the lockers' 1.9 m top) walk toward the camera down the
corridor, relaxed, 'chill'. Three girls at the lockers turn as I pass ("girls start saying hi", fr 22-38): girl 0 (W) waves,
girl 1 (E) waves, girl 2 (W) tucks her hair and waves. I give each a tiny chin nod without stopping. Students at lockers behind.
Camera: dollies backward ahead of me, low angle, the girls slide in from the frame edges."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 45; KEYF = dict(a=8, b=26, c=38)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
K.lean_interior(s)
W.sky(clouds=False)
W.hallway()
K.hallway_lights(panel=0.15)
bpy.context.view_layer.update(); K.cull_hall(lambda y: y < -294.5)   # behind the camera: not rendered
T.anim_setup(FRAMES)

# ---- me: walk +Y (toward the camera) down the middle, chill; chin nod to each girl as I pass
Y0, Y1 = -306.0, -299.0
def hy(f): return Y0 + (Y1 - Y0) * (f - 1) / (FRAMES - 1)
me = W.hero(2)
NODS = [(22, 28), (31, -28), (37, 26)]          # (frame, head turn: + = my left = W side)
def head_at(f):
    for fn, turn in NODS:
        if fn - 3 <= f <= fn + 3:
            k = f - fn
            nod = {-3: 0, -2: -3, -1: -4, 0: 13, 1: 10, 2: 2, 3: 0}[k]
            return dict(head=(nod - 4, turn * (1 - abs(k) / 5.0), 6))
    return dict(head=(-5, 0, 6))
K.walk(me, 1, FRAMES, (0.05, Y0, 0), (0.05, Y1, 0), period=12, rot_z=180, sw=18, up=0.03,
       over=lambda f: dict(head_at(f), la=(-0.0 + (-14 if (f // 3) % 4 == 0 else 14 if (f // 3) % 4 == 2 else 0), 4), le=12, re=12))
me.face(1, 'chill')

# ---- the girls at the lockers
SPOTS = [(-1.4, -302.6, 'W'), (1.4, -301.4, 'E'), (-1.4, -300.3, 'W')]
g = [W.girl(i) for i in range(3)]
def girl_keys(c, x, y, side, f_turn, f_after, wave=True, tuck=False):
    face_locker = -90 if side == 'W' else 90
    sg = 1 if side == 'W' else -1
    to_me = 128 * sg                              # turned to the corridor as I come alongside (face half to the camera)
    after = 160 * sg                             # watching me walk on (+Y, towards the camera)
    WV = (lambda k: dict(ra=(10, 150 if k == 'a' else 120), re=30 if k == 'a' else 60, la=(0, 6), le=8)) if side == 'W' else \
         (lambda k: dict(la=(10, 150 if k == 'a' else 120), le=30 if k == 'a' else 60, ra=(0, 6), re=8))   # wave with the far arm (never across her face)
    loc = (x, y, 0)
    c.at(1, loc, face_locker, 'stand', 'smile', la=(30, 6), le=60, head=(6, 0, 0))            # busy at her locker
    c.at(f_turn - 6, loc, face_locker, 'stand', None, la=(34, 6), le=64, head=(8, 0, 0))
    c.at(f_turn - 2, loc, face_locker - 10 * sg, 'stand', None, head=(0, -25 * sg, 0))                  # glance over her shoulder at me
    c.at(f_turn, loc, to_me + 10 * sg, 'stand', 'happy', head=(-6, 0, -8 * sg))                           # turn (overshoot)
    c.at(f_turn + 1, loc, to_me, 'stand', None, head=(-4, 0, -6))
    f = f_turn + 2
    if tuck:   # far hand tucks her hair behind the ear, head tilted the other way, shy smile
        T_ = (lambda a, e: dict(ra=a, re=e)) if side == 'W' else (lambda a, e: dict(la=a, le=e))
        c.at(f, loc, to_me, 'stand', 'smile', head=(-2, 0, -14 * sg), **T_((40, 62, 0), 140))
        c.at(f + 3, loc, to_me, 'stand', None, head=(0, 0, -16 * sg), **T_((44, 66, 0), 150))
        f += 5
    for j in range((2 if tuck else 3) if wave else 0):
        c.at(f + 2 * j, loc, to_me + j * 12 * sg, 'stand', 'grin' if j == 0 else None, head=(-6, 0, (-8 + 3 * j) * sg), body=(0, 0, 3 * sg),
             **WV('a' if j % 2 == 0 else 'b'))
    f += 6
    c.at(min(f_after, FRAMES), loc, after, 'stand', 'smile', la=(4, 8), ra=(4, 8), head=(-4, 0, -6 * sg))
    if f_after < FRAMES: c.at(FRAMES, loc, after + (10 if side == 'W' else -10), 'stand', None, la=(4, 8), ra=(4, 8), head=(-4, 10 * sg, -6 * sg))
girl_keys(g[0], *SPOTS[0], 20, 36)
girl_keys(g[1], *SPOTS[1], 28, 43)
girl_keys(g[2], *SPOTS[2], 33, FRAMES, wave=True, tuck=True)

# ---- background students at their lockers
W.extras([('townie', 2, (1.62, -309.2, 0), 90, 'idle|stand', 'smile'),
          ('townie', 7, (-1.62, -310.6, 0), -90, 'stand|idle', 'flat'),
          ('townie', 4, (1.5, -312.2, 0), 60, 'idle|point', 'grin')], 1, FRAMES)

# ---- camera: low dolly backward ahead of me
cam = B.cam((0, 0, 0), (0, 0, -1), lens=22)
for f, dist, lens, z in [(1, 6.4, 20, 1.0), (12, 5.5, 20, 0.98), (24, 4.4, 19, 0.95), (36, 3.6, 19, 0.95), (FRAMES, 2.9, 21, 0.96)]:
    y = hy(f) + dist
    T.cam_key(cam, f, Vector((-0.12 + 0.004 * f, y, z)), Vector((0.05, hy(f) - 1.0, 1.32)), lens=lens, focus=dist, fstop=4.5)

B.finish()
K.render_block(s, mode, KEYF, __file__)
