"""SHOT 01 (0.00-3.82 s): My summer job is going down every water slide before the kids are allowed to.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
Twisty tower, RED spiral slide into the twist pool. Me rides it arms UP, grinning, fast; drone chase from behind/above swings
round to his front as he flies off the end and SPLASHES into the twist pool (fr 21). Camera whips round to the pool's west side:
me pops up from the water (fr 30) with a big grin and a thumbs up ("kids" fr 34) while behind him a row of 6 kids is pressed
against a keep-back rope on the east deck, leaning over it, pouting; one stamps, one has his arms crossed."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 46; KEYF = dict(a=4, b=11, c=38)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=True)
T.anim_setup(FRAMES)

# ---- ME: rides the red spiral arms up (fr 1-15), flies off the end (15-20), splash (21), under water, pops up (30), thumbs up
h = W.hero(); th = K.thumb(h, 'R')
RS = W.SLIDES['red']; S0, S1, FE = 32.5, RS['L'], 15
track = W.ride(h, 1, FE, S0, S1, power=1.25, arms='up', slide='red', over=dict(head=(-20, 0, 0)))
h.face(1, 'grin')
bpy.context.view_layer.update()
p_end = h.root.location.copy(); r_end = h.root.rotation_euler.copy()
_, t_end, n_end = W.at_s(S1, 'red')
SPL = Vector((23.6, 39.9, W.WATER_Z))
for f, u in ((17, 0.3), (19, 0.68), (20, 0.86)):           # free flight: keep sliding pose, gentle arc down onto the water
    q = p_end.lerp(SPL + Vector((0, 0, 0.35)), u); q.z += 0.9 * math.sin(math.pi * u) * (1 - u)
    h.root.location = q; h.root.rotation_euler = (r_end.x + rad(10) * u, r_end.y, r_end.z)
    h.pose(la=(165, 25), ra=(165, 25), le=10, re=10, ll=(-8, 14), rl=(-8, 14), head=(-25, 0, 0)); h.key(f)
h.face(17, 'scream'); h.face(19, 'happy')
h.root.location = SPL + Vector((0.3, -0.3, -0.3)); h.key(21)
h.root.location = SPL + Vector((0.6, -0.4, -2.4)); h.key(23)                        # gone under
POP = Vector((26.0, 39.9, 0))
h.root.location = POP + Vector((0, 0, -2.6)); h.root.rotation_euler = (0, 0, rad(-95)); h.P('stand', la=(10, 20), ra=(10, 20)); h.key(28)
h.at(31, POP + Vector((0, 0, -0.55)), -95, 'cheer', 'grin', head=(-10, 0, 0))     # bursts up (overshoot)
h.at(33, POP + Vector((0, 0, -0.9)), -95, 'stand', None, la=(40, 25), ra=(55, 12), le=60, re=70, head=(-6, 0, 4))
h.at(35, POP + Vector((0, 0, -0.82)), -97, 'stand', 'grin', la=(35, 30), ra=(25, 5), le=50, re=70, head=(-6, 0, 6))   # thumbs up
K.thumb_key(th, 1, False); K.thumb_key(th, 34, True)
for f, dz, tl in ((38, -0.87, 8), (41, -0.81, 3), (44, -0.86, 8), (FRAMES, -0.83, 6)):     # treading water, smug head tilt
    h.at(f, POP + Vector((0, 0, dz)), -97, 'stand', None, la=(38, 32), ra=(24, 5), le=55, re=70, head=(-6, 0, tl))
W.splash('splash1', SPL, 21, size=1.3, n=16, seed=3, life=9)
W.splash('splash2', POP + Vector((0, 0, W.WATER_Z)), 30, size=0.6, n=10, seed=5, life=7)

# ---- KIDS pressed against a keep-back rope on the east deck (face -X, towards the pool and me)
W.rope_line('keepback', (32.15, 37.9, 0), (32.15, 44.3, 0), posts=2, c='#e74c3c')
kids = []
for i, y in enumerate((38.55, 39.5, 40.45, 41.4, 42.35, 43.3)):
    k = W.kid(i); kids.append(k); L = (32.62, y, 0)
    if i == 2:            # stamps his foot, fists down
        for f in range(1, FRAMES + 1, 4):
            up = (f // 4) % 2 == 0
            k.at(f, L, -90, 'stand', None, la=(-5, 18), ra=(-5, 18), le=30, re=30, ll=(35 if up else 0, 0), lk=60 if up else 0,
                 body=(10, 0, 0), head=(4, 0, 6 if up else -6), lift=0.04 if up else 0.0)
        k.face(1, 'angry')
    elif i == 4:          # arms crossed, head shaking
        for f in range(1, FRAMES + 1, 5):
            k.at(f, L, -90, 'stand', None, la=(25, -35), ra=(25, -35), le=125, re=125, body=(4, 0, 0), head=(6, 14 * (1 if (f // 5) % 2 else -1), 0))
        k.face(1, 'frown')
    else:                 # leaning over the rope, arms dangling over it, pouting, little sway
        for j, f in enumerate(range(1, FRAMES + 1, 6)):
            sw = 1 if (j + i) % 2 else -1
            k.at(f, L, -90 + 4 * sw, 'stand', None, la=(55, 8), ra=(50, 8), le=30, re=35, body=(20, 3 * sw, 2 * sw),
                 head=(-14, 6 * sw, 4 * sw))
        k.face(1, 'frown' if i % 2 else 'worried')
kids[0].face(30, 'angry'); kids[5].face(32, 'angry')

# ---- CAMERA: chase behind/above (1-8) -> swing to his front (15) -> whip round to the pool's west side, push in
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
def ride_pt(f):
    u = ((f - 1) / (FE - 1)) ** 1.25; sx = S0 + (S1 - S0) * u
    return W.at_s(sx - 0.45 * h.h, 'red')
for o in list(bpy.data.objects):          # the yellow spiral would fill the lens here: build only what the camera sees
    if o.name.startswith('tw_slide1') or o.name.startswith('tw_sup1_'): bpy.data.objects.remove(o, do_unlink=True)
up = Vector((0, 0, 1))
for f in range(1, FE + 1):
    p, t, n = ride_pt(f); a = min(1.0, max(0.0, (f - 2) / 6.0)); a = a * a * (3 - 2 * a)
    us = (f - 1) / (FE - 1); out = Vector((p.x - 26.0, p.y - (50.0 - 6.0 * (0.62 + 0.38 * us)), 0)).normalized()
    back = p - t * 2.4 + up * 2.3 + out * 1.3            # behind / above (outside the spiral)
    side = p + t * 1.8 + out * 2.3 + up * 2.9            # outside-front: tracks his grin + arms up
    T.cam_key(cam, f, back.lerp(side, a), (p + t * 1.6).lerp(p + t * 0.5, a), lens=24, focus=(p - back.lerp(side, a)).length, fstop=4)
T.cam_key(cam, 18, Vector((21.0, 38.5, 2.3)), SPL + Vector((0.3, 0, 0.5)), lens=24, focus=3.0, fstop=4)
T.cam_key(cam, 23, Vector((21.6, 38.9, 1.9)), Vector((27.0, 40.6, 0.5)), lens=25, focus=4.0, fstop=5)
T.cam_key(cam, 30, Vector((22.2, 39.1, 2.2)), Vector((30.5, 40.5, 0.6)), lens=27, focus=3.9, fstop=5)
T.cam_key(cam, FRAMES, Vector((22.6, 39.4, 2.1)), Vector((30.5, 40.6, 0.6)), lens=28, focus=3.5, fstop=5)

B.finish()
B.shake(cam, 20, 24, amp=0.012, freq=6)
K.render_block(s, mode, KEYF, __file__)
