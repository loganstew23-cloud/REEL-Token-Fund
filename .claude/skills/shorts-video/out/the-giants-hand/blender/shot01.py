"""SHOT 01 (0.00-5.40 s): In this world, the ground is always lava, so 9,000 of us live on a giant's hand.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]
Hook. f1-24 ("In this world, the ground is always lava"): the camera dives from high in the hazy orange sky, down past dark
smoke clouds, over an endless glowing lava sea with no land anywhere, bubbles popping. f24-44 ("so 9,000 of us"): it lands in
the hero LOW 3/4 side view: the giant's open hand looming over the lava (fingers, thumb, forearm rising out of the lava, a gap
of glowing lava under the fingers), the town packed on it with smoke rising, and the giant's tired stone face behind (his heavy
lids droop and blink); a lava blob splashes up by the forearm. f44-65 ("live on a giant's hand"): the camera swings round
the thumb and pushes in on the wrist gate: the '9,000' sign, wrist folk waving under it, the whole city rising behind."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 65; KEYF = dict(a=1, b=34, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
s.render.motion_blur_shutter = 0.35          # the fly-over is very fast: a shorter shutter keeps the city readable
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant(); K.giant_neck(G)
H = W.hand(crowd_n=320)
K.key_hand(H, 1, 0.0); K.key_hand(H, FRAMES, 0.0)
W.smoke_clouds(centre=(0, -400, 0))
# smoke clouds along the dive (the camera slides past them: parallax + depth); pushed clear of the path after the camera is keyed
DIVE = []
for i, (p, sz) in enumerate((((420, 1900, 820), 110), ((980, 1800, 700), 120), ((330, 1350, 420), 90), ((800, 1250, 330), 85), ((560, 2300, 980), 130), ((640, 1000, 200), 60), ((150, 900, 520), 120))):
    cl = B.cloud(f'diveCloud{i}', p, size=sz, seed=40 + i)
    for c in cl.children: c.data.materials.clear(); c.data.materials.append(K.smoke_mat_light())
    cl.keyframe_insert('location', frame=1); cl.location.x += 18; cl.keyframe_insert('location', frame=FRAMES); K.keep_linear(cl)
    DIVE.append((cl, sz))
W.bubbles('bub', (70, -150), n=10, f0=1, f1=FRAMES, r=90, seed=2)
W.bubbles('bubf', (140, 330), n=8, f0=1, f1=FRAMES, r=70, seed=5)
W.lava_splash('splA', (78, -175, W.LAVA_Z + 1), 29, n=14, spread=(14, 8), rise=26, size=3.2, dur=12, seed=3)
W.lava_splash('splB', (-60, 360, W.LAVA_Z + 1), 8, n=10, spread=(12, 8), rise=20, size=2.6, dur=11, seed=8)
K.town_smoke(H, 1, FRAMES, [(28, 66, 24, 5), (-52, 118, 24, 5.5), (44, -18, 5, 2.5), (-8, 150, 22, 5)], n=8)

# ---- the giant: tired, heavy lids droop further and blink; slow breathing
gr = G['root']
for f, dz in ((1, 0), (20, -4), (40, 2), (FRAMES, -3)):
    gr.location.z = 250 + dz; gr.keyframe_insert('location', frame=f)
for lid in G['lids']:
    for f, a in ((1, -35), (28, -38), (33, -62), (36, -30), (46, -40), (FRAMES, -42)):
        lid.rotation_euler.x = rad(a); lid.keyframe_insert('rotation_euler', frame=f)

# ---- wrist folk at the gate (end close-up): one leans on the post and waves, two walk past, a kid hops
F = []
f0 = W.folk(0, 'gfolk0'); f0.root.parent = H['root']
f0.at(1, (-11.5, -55.5, 0.4), 0, 'stand', 'smile', head=(0, 10, 0))
f0.at(50, None, None, 'idle', None)
f0.at(54, None, None, 'wave_a', 'grin'); f0.at(57, None, None, 'wave_b'); f0.at(60, None, None, 'wave_a'); f0.at(63, None, None, 'wave_b'); f0.at(FRAMES, None, None, 'wave_a')
f1 = W.folk(2, 'gfolk1'); f1.root.parent = H['root']
B.walk(f1, 1, FRAMES, (-24, -51, 0.4), (-4, -50, 0.4), period=10, expr='smile')
f2 = W.folk(4, 'gfolk2'); f2.root.parent = H['root']
B.walk(f2, 1, FRAMES, (20, -47, 0.4), (6, -53, 0.4), period=12, expr='flat')
kid = W.folk(5, 'gkid'); kid.root.parent = H['root']; kid.root.scale = (0.72,) * 3
for f, lift, pose in ((1, 0, 'stand'), (50, 0, 'stand'), (53, 0.5, 'cheer'), (55, 0, 'stand'), (58, 0.5, 'cheer'), (60, 0, 'stand'), (63, 0.5, 'cheer'), (FRAMES, 0.2, 'cheer')):
    kid.at(f, (9.5, -55.8, 0.4 + lift), 10, pose, 'grin' if f >= 53 else 'smile')
XT = W.BW.extras([('worker', 1, (-5.5, -54.2, 0.4), 15, 'stand', 'idle', 'smile'), ('worker', 3, (-1.5, -56.6, 0.4), -10, 'stand', 'wave_a|wave_b', 'grin'),
                   ('worker', 4, (3.5, -52.8, 0.4), 160, 'stand', 'stand', 'smile'), ('worker', 0, (12.0, -53.6, 0.4), -20, 'stand', 'point', 'open'),
                   ('worker', 2, (-18.5, -54.0, 0.4), 25, 'stand', 'cheer', 'grin'), ('worker', 5, (17.5, -56.2, 0.4), -35, 'stand', 'idle', 'smile')], 1, FRAMES, seed=4)
for c in XT: c.root.parent = H['root']
K.clear_crowd(H, [(-5.5, -54.2), (-1.5, -56.6), (3.5, -52.8), (12, -53.6), (-18.5, -54), (17.5, -56.2), (-11.5, -55.5), (9.5, -55.8)] + [(x, -50.5) for x in range(-24, -2, 2)] + [(x, -50) for x in range(6, 22, 2)], r=2.5)

# ---- camera: high-sky dive past the smoke clouds -> LOW 3/4 hero (forearm, gap, giant's face) -> swing round the thumb -> gate
cam = B.cam((700, 2150, 760), (0, -200, 0), lens=24)
cam.data.clip_start = 0.5; cam.data.clip_end = 30000
gate = K.hw(H, (0, -58.6, 9.0))
T.cam_key(cam, 1, Vector((700, 2150, 760)), Vector((0, -200, 40)), lens=24, focus=2200, fstop=5)
T.cam_key(cam, 11, Vector((570, 1550, 430)), Vector((0, -120, -20)), lens=27, focus=1500)
T.cam_key(cam, 20, Vector((420, 980, 120)), Vector((-50, -220, 80)), lens=32, focus=1000)
T.cam_key(cam, 26, Vector((330, 820, 4)), Vector((-40, -250, 108)), lens=34, focus=800)
T.cam_key(cam, 38, Vector((405, 760, 7)), Vector((-55, -262, 112)), lens=33, focus=760)
T.cam_key(cam, 46, Vector((170, 440, 125)), Vector((0, 120, 20)), lens=24, focus=330)
T.cam_key(cam, 50, Vector((105, 285, 122)), Vector((0, 40, 10)), lens=23, focus=260)
T.cam_key(cam, 54, Vector((36, 100, 88)), Vector((0, -62, -12)), lens=22, focus=190)
c59 = K.hw(H, (14, -84, 26)); cend = K.hw(H, (3, -90, 15.0)); signc = K.hw(H, (0, -58.6, 5.0))
T.cam_key(cam, 60, c59, K.hw(H, (0, -58, 0)), lens=22, focus=(c59 - gate).length)
T.cam_key(cam, FRAMES, cend, signc, lens=19, focus=(cend - gate).length)
B.finish()
K.relinear()
K.clear_path(cam, DIVE, 1, 30)
B.shake(cam, 24, 38, amp=0.005, freq=5)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
