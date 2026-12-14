"""SHOT 03 (9.07-12.22 s): Behind us swim sharks the size of skyscrapers.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
Low over the churning wake behind the stern, three megalodons (130-160 m) follow the ship, backs at the surface, dorsal fins out,
tails sweeping. The camera pulls back and up over the stern until a black smokestack fills the foreground for scale; on
"skyscrapers" the nearest shark surges, its head and teeth breaking the surface in a spray of foam."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 38; KEYF = dict(a=4, b=22, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
sun = B.sunny(elev=34, azim=-140, energy=3.4)          # sun behind the ship -> sharks lit from the camera side
T.anim_setup(FRAMES)

oc = W.ocean(1, FRAMES, flow=1.2, res=9, rep=12, scale=2.6, chop=1.4); K.keep_linear(oc)
H = W.ship_city(detail=0.6)
W.ship_crowd(H)
K.smoke_all(H, 1, FRAMES, n=5)
W.spin(H['wheels'], 1, FRAMES, 0.45); K.keep_linear(H['wheels'])
B.clouds(centre=(0, -900, 0), n=12, r=(300, 1500), z=(150, 300), size=(45, 95), seed=8)

# ---- the three megalodons in the wake (nose towards the ship, +Y). Root z -10 puts the back hump just out of the water, fin out.
S0 = W.shark('sharkA', 150, (-30, -365, -10), rot_z=180)          # nearest: surges on "skyscrapers"
S1 = W.shark('sharkB', 160, (-135, -540, -10), rot_z=186)
S2 = W.shark('sharkC', 135, (85, -500, -9), rot_z=173)
W.swim(S0, 1, FRAMES + 6, period=20, amp=8); W.swim(S1, 1, FRAMES + 6, period=24, amp=7, phase=1.3); W.swim(S2, 1, FRAMES + 6, period=18, amp=8, phase=2.4)
for sh, dx in ((S1, 10), (S2, -8)):     # slow weave behind the ship
    r = sh['root']; r.keyframe_insert('location', frame=1); r.location.x += dx; r.keyframe_insert('location', frame=FRAMES)
# surge: anticipation dip -> burst up, nose high, jaw wide (teeth out of the water) on "skyscrapers" (~fr 28-34)
r0 = S0['root']
for f, y, z, rx in ((1, -365, -10, 0), (16, -360, -10.5, 0), (20, -358, -14, 4), (28, -322, 12, -27), (31, -314, 17, -32), (FRAMES, -310, 14, -29)):
    r0.location = (-30, y, z); r0.rotation_euler = (rad(rx), 0, rad(180)); r0.keyframe_insert('location', frame=f); r0.keyframe_insert('rotation_euler', frame=f)
j = S0['jaw']
for f, a in ((1, 0), (22, 0), (27, 12), (30, 40), (33, 34), (FRAMES, 42)):   # +x opens (W.snap_jaw sign lifts the jaw INTO the head)
    j.rotation_euler = (rad(a), 0, 0); j.keyframe_insert('rotation_euler', frame=f)
K.splash('surge', (-30, -330, 0), 24, FRAMES, n=14, spread=(44, 24), rise=16, size=4.5, seed=3)

# ---- camera: low over the wake, pulls back and up over the stern; a smokestack slides into the foreground
cam = B.cam((-50, -300, 9), (-20, -430, 4), lens=20)
cam.data.clip_start = 0.5; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((-52, -296, 8)), Vector((-22, -430, 6)), lens=20)
T.cam_key(cam, 12, Vector((-50, -266, 24)), Vector((-18, -430, 2)), lens=20)
T.cam_key(cam, 24, Vector((-47, -220, 58)), Vector((-12, -430, -2)), lens=22)
T.cam_key(cam, FRAMES, Vector((-45, -172, 82)), Vector((-8, -420, -4)), lens=25)

B.finish()
K.relinear()
B.shake(cam, 27, FRAMES, amp=0.006, freq=6)            # rumble as the shark breaks the surface
W.embiggen()                                           # way bigger ship + sharks (user 2026-12-14)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
