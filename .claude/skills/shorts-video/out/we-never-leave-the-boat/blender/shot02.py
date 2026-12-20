"""SHOT 02 (2.47-9.07 s): There's no land left. Just ocean, forever. And one giant ship carries the last city on Earth.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]
Straight on from shot 01's dive: the camera pulls out of the dive low over the faceted waves and skims forward fast with gulls,
banking across an empty horizon (no land anywhere). On "one giant ship" it whips left onto the stern (smoking black stacks) and
rises along the ship: paddle wheels turning, dense pastel city, up to the white sun-deck terrace with glass towers and gold dome."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, random
from mathutils import Vector, Quaternion
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 79; KEYF = dict(a=6, b=30, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=36, azim=-50, energy=3.4)
T.anim_setup(FRAMES)

# ---- sea, ship, smoke, wheels, clouds
oc = W.ocean(1, FRAMES, flow=1.2, res=10, rep=14, scale=3.2, chop=1.5); K.keep_linear(oc); K.whitecaps(oc)
H = W.ship_city(detail=1.0)
W.ship_crowd(H)
K.smoke_all(H, 1, FRAMES, n=6)
W.spin(H['wheels'], 1, FRAMES, 0.9); K.keep_linear(H['wheels'])
cl = B.clouds(centre=(300, -200, 0), n=16, r=(350, 1700), z=(150, 300), size=(45, 95), seed=5)
for i, c in enumerate(cl):          # drift slowly with the wind
    c.keyframe_insert('location', frame=1); c.location.x += 18 * (1 if i % 2 else -1); c.keyframe_insert('location', frame=FRAMES)

# ---- camera path (12 fps keys).  roll in degrees = bank.
def ck(cam, f, loc, look, lens, roll=0.0):
    T.cam_key(cam, f, Vector(loc), Vector(look), lens=lens)
    q = cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), rad(roll))
    cam.rotation_euler = q.to_euler('XYZ', cam.rotation_euler); cam.keyframe_insert('rotation_euler', frame=f)

cam = B.cam((420, -790, 46), (470, -650, 0), lens=22)
cam.data.clip_start = 0.5; cam.data.clip_end = 30000
P = [  # frame, cam, look, lens, roll
    (1,  (420, -795, 44), (470, -660, 0), 22, -4),      # still diving (continues shot 01), nose down
    (8,  (408, -720, 15), (560, -430, 8), 22, -10),     # pulled out of the dive, skimming low, banked
    (20, (392, -640, 13), (640, -330, 10), 24, -6),      # skim fast over the faceted waves: no land
    (34, (370, -545, 15), (700, -240, 16), 24, 6),      # bank the other way across the empty horizon
    (42, (330, -490, 20), (150, -250, 40), 26, 10),     # whip left ... (ocean, forever -> one giant ship)
    (50, (215, -430, 44), (0, -200, 62), 26, 4),        # stern + smoking stacks fill the frame
    (64, (160, -230, 100), (0, -40, 62), 24, 0),         # rising along the side: wheels, city
    (FRAMES, (150, -40, 150), (0, 95, 78), 22, -3),     # up and out: the whole city + sun-deck terrace, towers, gold dome
]
for f, l, a, ln, r in P: ck(cam, f, l, a, ln, r)

# ---- gulls riding along the skim (speed and scale cues), flapping
def cam_at(f):
    for (f0, l0, a0, *_), (f1, l1, a1, *_) in zip(P, P[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / (f1 - f0); return Vector(l0).lerp(Vector(l1), t), Vector(a0).lerp(Vector(a1), t)
    return Vector(P[-1][1]), Vector(P[-1][2])
# gulls placed in the camera's view (forward d, right x, up z), flying the camera's way and slowly falling behind
for i, (d, x, z, s_) in enumerate([(13, -2.6, 1.6, 1.0), (24, 4.0, 3.8, 1.15), (18, 1.2, -0.7, 0.9), (34, -6.0, 5.5, 1.0), (42, 7.0, 2.4, 1.1)]):
    g = K.gull(f'gull{i}', (0, 0, 0), s_)
    keys = []
    for f in (1, 8, 16, 24, 32, 40, 48):
        c, a = cam_at(f); fw = (a - c); fw.z = 0; fw.normalize(); rt = Vector((fw.y, -fw.x, 0))
        dd = d - (f - 1) * (0.12 + 0.04 * i)
        p = c + fw * dd + rt * (x + 1.5 * math.sin(f * 0.3 + i)) + Vector((0, 0, z + 0.8 * math.sin(f * 0.4 + i)))
        yaw = -math.degrees(math.atan2(fw.x, fw.y))
        keys.append((f, p, (4, 10 * math.sin(f * 0.5 + i), yaw)))
    K.fly(g, keys); K.flap(g, 1, FRAMES, period=4 + (i % 2), amp=38)
B.finish()
K.relinear()
for fc in B._fcurves(cam.animation_data.action):     # keep the camera fast through the whip (no dead stops at keys)
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO'
B.shake(cam, 2, 40, amp=0.004, freq=5)               # light buffeting low over the waves
W.embiggen()                                         # way bigger ship + crowds (user 2026-12-14)
W.underwater()                                       # the camera dips under the waves here: real underwater look (user 2026-12-14)
_rb = random.Random(9); _Mbub = B.mat('Bubble', '#e8fbff', rough=0.05, emit=0.4, haze=False)
for _f in range(1, 40):                                    # bubble trail wherever the camera is under the surface
    bpy.context.scene.frame_set(_f); _cm = bpy.context.scene.camera.matrix_world
    if _cm.translation.z > -2.0: continue
    for _k in range(6):
        _p = _cm @ Vector((_rb.uniform(-3, 3), _rb.uniform(-5, 5), -_rb.uniform(4, 16)))
        _p.z = min(_p.z, -1.5); T.sphere(f'bubble{_f}_{_k}', _rb.uniform(0.08, 0.3), _p, _Mbub, seg=10, ring=6)
bpy.context.scene.frame_set(1)
for g in [o for o in bpy.data.objects if o.name.startswith('gull') and o.animation_data and o.animation_data.action]:
    for fc in B._fcurves(g.animation_data.action):          # gulls ride with the camera: keep them in the air when it dips under
        if fc.data_path == 'location' and fc.array_index == 2:
            for kp in fc.keyframe_points:
                d = max(kp.co.y, 10.0) - kp.co.y; kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
