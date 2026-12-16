"""SHOT 15 (45.29-47.87 s): Next day, it's the most popular ride in the park.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]
Next morning (low warm sun). High drone sweep along a HUGE queue of kids and guests: from the stair foot it snakes through
all three queue-rope lanes, then runs down the east deck past the lifeguard chair. People cheer, jump, wave, clap. A kid
rides out of the runout arms up, launches off the lip and splashes into the pool ("popular ride"), then pops up cheering.
Camera rises and pushes north over the pool's south-east corner, the loop + tower + queue filling the frame."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 31; KEYF = dict(a=6, b=19, c=28)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=28, azim=-60)
H = W.park(detail=0.5, kiddie=False, twisty=False)
T.anim_setup(FRAMES)

# ---- the queue: a path from the stair foot outwards, one person every ~1.05 m
path = [Vector(p) for p in [(5.2, 38.2), (8.0, 38.7), (10.4, 38.7), (10.4, 29.4), (12.4, 29.4), (12.4, 38.7), (14.4, 38.7),
                            (14.4, 29.4), (14.2, 26.0), (13.9, 14.0), (13.9, 7.4)]]
pts = []; d = 0.0; step = 1.05
for a, b in zip(path, path[1:]):
    L = (b - a).length; t = 0.0 if not pts else step - d
    while t <= L:
        pts.append((a.lerp(b, t / L), (a - b).normalized())); t += step
    d = L - (t - step)
r = random.Random(7)
POSES = ['cheer|stand', 'wave_a|wave_b', 'clap_a|clap_b', 'idle', 'cheer|idle', 'stand|cheer', 'point|stand']
EXPR = ['grin', 'smile', 'grin', 'open', 'happy']
specs = []
for i, (p, fwd) in enumerate(pts):
    rz = math.degrees(math.atan2(fwd.x, -fwd.y)) + r.uniform(-35, 35)
    if r.random() < 0.25: rz += 150                                   # chatting with the person behind
    jit = Vector((r.uniform(-0.18, 0.18), r.uniform(-0.18, 0.18)))
    cast = 'kid' if r.random() < 0.6 else 'guest'
    specs.append((cast, r.randrange(8 if cast == 'kid' else 6), (p.x + jit.x, p.y + jit.y, 0), rz, r.choice(POSES), r.choice(EXPR)))
crowd = W.extras(specs, 1, FRAMES, seed=4)
print('QUEUE', len(specs))

# ---- lifeguard on his chair, helmet on, thumbs up
lg = W.lifeguard(); lg.sit_at(Vector((12.6, 6.0, 2.11)), 90, 'sit', f=1, expr='smile')
lg.sit_at(Vector((12.6, 6.0, 2.11)), 90, 'sit', f=14, ra=(70, 10), re=90, head=(-6, -20, 0))
lg.sit_at(Vector((12.6, 6.0, 2.11)), 90, 'sit', f=FRAMES, ra=(75, 10), re=95, head=(-8, -24, 0))

# ---- a kid rides the runout arms up, launches off the lip, splashes, pops up cheering
k = W.kid(5, 'rider')
m = W.SLIDE['marks']
SIT = dict(body=(58, 0, 0), ll=(-52, 14), rl=(-52, 14), la=(165, 35), ra=(165, 35), le=10, re=10, head=(-14, 0, 0))   # sits up, arms high
W.ride(k, 1, 12, m['loop_end'] + 1.0, m['lip'], power=1.0, arms='up', over=SIT)
k.face(1, 'happy')
rot = k.root.rotation_euler.copy(); p0 = Vector(k.root.location)
for f in range(13, 19):
    u = (f - 12) / 6
    k.root.location = p0 + Vector((0, -6.2 * u, 1.0 * 4 * u * (1 - u) - 2.6 * u * u)); k.root.rotation_euler = rot
    k.pose(**dict(SIT, ll=(-40, 22), rl=(-40, 22))); k.key(f)
SPL = Vector((1.5, p0.y - 6.2, W.WATER_Z))
W.splash('ksplash', SPL, 19, 2.1, n=26, seed=9, life=10)
B.show(k.root, 1, True); B.show(k.root, 19, False); B.show(k.root, 24, True)
k.root.rotation_euler = (0, 0, rad(-20))
k.at(24, SPL + Vector((0, 0, -1.0)), -20, 'cheer', 'grin', lift=0.0)
k.at(26, SPL + Vector((0, 0, -0.72)), -20, 'cheer', None, lift=0.05)
k.at(FRAMES, SPL + Vector((0, 0, -0.8)), -10, 'cheer', None, la=(20, 140), ra=(20, 165))
W.splash('kpop', SPL + Vector((0, 0, 0)), 24, 0.8, n=10, seed=2, life=6)

# ---- camera: high drone sweep, rising and pushing north over the pool's south-east corner
cam = B.cam((10.0, 0.0, 4.0), (3.0, 12.0, 2.4), lens=20, focus=9, fstop=8)
T.cam_key(cam, 1, Vector((5.6, 8.4, 4.4)), Vector((1.5, 14.5, 2.2)), lens=24, focus=7.5, fstop=8)
T.cam_key(cam, 12, Vector((6.8, 4.2, 4.8)), Vector((1.6, 8.8, 1.7)), lens=23, focus=7.5)
T.cam_key(cam, 20, Vector((10.6, -1.8, 8.2)), Vector((3.0, 9.5, 1.2)), lens=20, focus=12)
T.cam_key(cam, FRAMES, Vector((13.4, -3.5, 14.0)), Vector((4.5, 21.0, 3.5)), lens=18, focus=22)

B.finish()
K.relinear()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
