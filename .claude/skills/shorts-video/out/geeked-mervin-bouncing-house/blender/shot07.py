"""SHOT 07 (22.27-26.85 s): But that night, your porch water glass ripples, like Mervin's geek is spreading.
Night. Very close on the glass of water on your porch rail, Mervin's purple house on its red balls behind it.
Rings ripple across the water by themselves (in time with the house jiggling on its balls), then a second time, stronger:
a drop hops out, the leaf on the rail twitches, and the glass itself starts to sway slowly like geeked Mervin.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K
import prev_k1 as K1

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 55; KEYF = dict(a=1, b=34, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
K1.fix_gables()
T.anim_setup(FRAMES)

# ---- the glass (open cup: W's glass is capped), water surface, rail leaf
G = K.open_glass(st); cup, water = G['cup'], G['water']; C = cup.location.copy()
rw = G['r_in']

# first ripple (gentle), second ripple (stronger, faster, more rings)
K.ripples(water, rw, [11, 14, 17], life=8, name='RipA')
K.ripples(water, rw, [30, 32, 34, 36, 38, 41, 44], life=6, name='RipB', strong={30, 32, 34})
K.water_bob(water, [(1, 0), (10, 0), (11, -0.003), (12, 0.004), (13, -0.002), (15, 0.002), (18, 0), (29, 0), (30, -0.006), (31, 0.008),
                    (32, -0.005), (34, 0.006), (36, -0.004), (38, 0.003), (41, -0.002), (44, 0.0015), (FRAMES, 0)])
K.jump_drop('Q3Drop', water, 33, height=0.075, r=0.011)

# glass: tiny clinks on the rail during the 2nd ripple, then a slow tipsy sway (the geek spreads), pivot at its foot
for f, x, ry, rx in ((1, 0, 0, 0), (29, 0, 0, 0), (30, 0.004, 3, 0), (31, -0.003, -2.5, 0), (32, 0.003, 2, 0), (34, 0, -1, 0), (37, 0, 0, 0),
                     (41, 0, 6, 1), (45, 0, -5, -1), (49, 0, 6.5, 1), (53, 0, -5.5, -1), (FRAMES, 0, -4, -1)):
    K.key_tf(cup, f, loc=C + Vector((x, 0, 0.004 if f in (30, 32) else 0)), rot=(rad(rx), rad(ry), 0))
    if f >= 37:                                   # water sloshes: the surface lags behind the glass's sway (counter-tilt, overshoot)
        water.rotation_euler = (rad(-rx * 0.5), rad(-ry * 0.75), 0); water.keyframe_insert('rotation_euler', frame=f + 1)
water.rotation_euler = (0, 0, 0); water.keyframe_insert('rotation_euler', frame=1); water.keyframe_insert('rotation_euler', frame=37)

LEAF = Vector((C.x + 0.42, C.y + 0.0, 1.092))
lf = K.leaf('RailLeaf', LEAF, 25, size=0.12)
for f, dz, rz, rx in ((1, 0, 25, 0), (12, 0, 25, 0), (13, 0.006, 28, 6), (14, 0, 26, 0), (29, 0, 26, 0), (30, 0.03, 36, 18), (31, 0.012, 40, 8),
                      (32, 0, 42, 0), (34, 0.022, 50, -14), (35, 0.008, 54, -4), (36, 0, 56, 0), (41, 0.004, 52, 4), (45, 0.004, 60, -4), (49, 0.004, 52, 4),
                      (FRAMES, 0, 56, 0)):
    K.key_tf(lf, f, loc=LEAF + Vector((0, 0, dz)), rot=(rad(rx), 0, rad(rz)))

# ---- Mervin's house in the back jiggles on its balls in time with the rings (gentle, then like jelly), then sways along
K.house_jelly(st, [(1, 0, 0, 0), (9, 0, 0, 0), (10, 1.2, 0.3, -0.05), (12, -1.0, -0.2, 0.03), (14, 0.7, 0.2, -0.02), (17, -0.3, 0, 0.01), (20, 0, 0, 0),
                   (28, 0, 0, 0), (29, 2.6, 0.6, -0.1), (31, -2.4, -0.5, 0.06), (33, 2.0, 0.4, -0.06), (35, -1.6, -0.3, 0.04), (38, 1.0, 0.2, -0.02),
                   (41, 2.2, 0.3, 0), (45, -2.0, -0.3, 0), (49, 2.3, 0.3, 0), (53, -2.0, -0.2, 0), (FRAMES, -1.6, -0.2, 0)])
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

# ---- light: warm porch light on the glass, cool moon rim, warm bounce on the rail
LP.area('GlassKey', C + Vector((-0.7, -0.6, 0.9)), C + Vector((0, 0, 0.1)), energy=9, rgb=(1.0, 0.8, 0.55), size=0.6)
LP.area('GlassRim', C + Vector((0.9, 0.5, 0.6)), C + Vector((0, 0, 0.1)), energy=6, rgb=(0.55, 0.7, 1.0), size=0.6)
LP.point('MervinBallGlow', (W.MERVIN_HOUSE['x'] - 1.5, -5.5, 1.6), 140, (1.0, 0.7, 0.45), 0.5)

# ---- drifting leaves in the night air between the porch and Mervin's house
import random
rr = random.Random(5)
for i in range(7):
    p0 = Vector((rr.uniform(-4.5, 1.5), rr.uniform(-4.0, -1.0), rr.uniform(2.5, 5.0)))
    l = K.leaf(f'Drift{i}', p0, rr.uniform(0, 360), size=0.16, rgb=['#d9772b', '#e0a93a', '#b0482a'][i % 3])
    for f in range(1, FRAMES + 1, 6):
        u = (f - 1) / FRAMES
        K.key_tf(l, f, loc=p0 + Vector((u * 1.6 + 0.25 * math.sin(f * 0.4 + i), 0.3 * math.sin(f * 0.3 + i), -u * 2.4)),
                 rot=(math.sin(f * 0.5 + i) * 0.9, math.cos(f * 0.4 + i) * 0.6, f * 0.12 + i))

# ---- camera: very close behind the glass, looking along the rail at Mervin's house; slow push in + drift.
#      The right porch post stands in the line of sight: camera-invisible here (it still casts its shadow; roof corner is off frame)
bpy.data.objects['PorchPost1.6'].visible_camera = False
for o in bpy.data.objects:                       # the car (driveway, middle ground) would hide the balls: kept out of this close-up's view
    if o.name == 'Car' or o.name.startswith('Car_'): o.visible_camera = False
AIM = Vector((float(os.environ.get('AX', 6.0)), float(os.environ.get('AY', -1.5)), 0))
look_dir = (AIM - Vector((C.x, C.y, 0))).normalized()
side = Vector((-look_dir.y, look_dir.x, 0))
DST, LZ = float(os.environ.get('DST', 0.33)), float(os.environ.get('LZ', -0.12))
C0 = C + look_dir * -DST + side * 0.03 + Vector((0, 0, float(os.environ.get('CZ', 0.36))))
C1 = C + look_dir * -(DST - 0.09) + side * -0.02 + Vector((0, 0, float(os.environ.get('CZ', 0.36)) - 0.06))
L0 = C + look_dir * 1.2 + Vector((0, 0, LZ + 0.04)); L1 = C + look_dir * 1.2 + Vector((0, 0, LZ - 0.04))
LENS = float(os.environ.get('LENS', 22))
cam = LP.camera(C0, L0, LENS)
LP.cam_key(cam, 1, C0, L0, lens=LENS)
LP.cam_key(cam, FRAMES, C1, L1, lens=LENS + 1)
LP.moon(C0, Vector((0.55, 0.55, 0.62)), dist=420, r=26)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    K.screen({'glass': C, 'water': C + Vector((0, 0, 0.115)), 'leaf': LEAF, 'balls': (W.MERVIN_HOUSE['x'], -3, 0.6), 'roof': (6, 0, 11.6),
              'door': (5.5, -3.1, 2.2), 'post': (-5.4, -4.67, 1.5)}, [1, 34, FRAMES])
    K.visible({'balls': (W.MERVIN_HOUSE['x'] - 2, -3.5, 0.6), 'door': (5.5, -3.1, 2.2)}, [1, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
