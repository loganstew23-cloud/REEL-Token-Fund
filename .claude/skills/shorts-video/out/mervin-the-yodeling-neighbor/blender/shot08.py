"""SHOT 08 (27.43-31.18 s): But that night, a line of frost creeps along the pipe under your sink.
Your kitchen at night, cold blue moonlight only. Very close on the copper pipe under the open sink cabinet, pushing in slowly.
White frost creeps along the pipe left to right in jagged crystals, a tiny icicle grows under it, the pipe shudders once.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 45; KEYF = dict(a=1, b=23, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
LP.FLOOR[0] = 0.012                                 # dark under-sink close-up: lit by the cold moon only (frost keeps its own glow)
yk = W.your_kitchen()
T.anim_setup(FRAMES)
O = yk['origin']; pts = yk['pipe_pts']

# ---- cold blue moonlight only: dim the outdoor moon + sky fill, one cold shaft from the window side onto the pipe
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.name.startswith('Sun'): o.data.energy = 0.12
for n in s.world.node_tree.nodes:
    if n.type == 'BACKGROUND' and not n.inputs['Color'].is_linked: n.inputs['Strength'].default_value = 0.45
bpy.data.objects['YK_moon'].data.energy = 3
sd = bpy.data.lights.new('MoonBeam', 'SPOT'); sd.energy = 22; sd.color = (0.22, 0.4, 1.0); sd.spot_size = rad(50); sd.spot_blend = 0.45
sd.shadow_soft_size = 0.05
beam = bpy.data.objects.new('MoonBeam', sd); T.link(beam); beam.location = O + Vector((-0.85, 1.25, 0.86)); T.aim(beam, O + Vector((0.0, 2.3, 0.42)))
LP.point('MoonGlint', O + Vector((0.5, 1.3, 0.7)), 2.5, (0.6, 0.75, 1.0), 0.3)
# under-sink clutter (gives the close-up depth): bucket, dish-soap bottle, sponge, a stray rubber duck
LP.cyl('UB_bucket', 0.16, 0.13, 0.26, O + Vector((0.62, 2.12, 0.075)), LP.mat('Bucket', '#3d6fb8', LP.pix_noise('bk', 8, 0.8, 1.0), 4), seg=8, base=True)
LP.cyl('UB_bucketIn', 0.145, 0.145, 0.01, O + Vector((0.62, 2.12, 0.33)), LP.mat('BucketIn', '#1c3460'), seg=8)
LP.box('UB_soap', (0.08, 0.06, 0.22), O + Vector((-0.78, 2.28, 0.075)), LP.mat('Soap', '#5cbf6a'), origin=(0, 0, -1))
LP.cyl('UB_soapcap', 0.02, 0.015, 0.05, O + Vector((-0.78, 2.28, 0.295)), LP.mat('SoapCap', '#f2efe6'), seg=5, base=True)
LP.box('UB_sponge', (0.12, 0.07, 0.04), O + Vector((0.3, 1.9, 0.075)), LP.mat('Sponge', '#f2c21a'), origin=(0, 0, -1), rot=(0, 0, rad(20)))
LP.duck('UB_duck', 0.1, None, O + Vector((-0.42, 1.92, 0.075)), -25)
# ---- frost creeps along the pipe (left riser bottom -> U-bend -> right riser to the drain), icicle, one shudder
rig = K.pipe_rig()
frost = K.frost_pipe('Frost', pts, 4, 34, r=0.04, rig=rig)
ic_top = pts[2].lerp(pts[3], 0.55) + Vector((0, 0, -0.042))
ice = K.icicle('Icicle', ic_top, 24, 36, length=0.13, r=0.02, rig=rig)
K.shudder(rig, 38, amp=0.014, n=4)
import random
rr = random.Random(3); crumbM = LP.mat('Frost', '#eef6ff')
for i in range(7):                                    # the shudder shakes a few frost crumbs loose: they drop to the cabinet floor
    p0 = pts[2].lerp(pts[3], rr.uniform(0.05, 0.95)) + Vector((0, rr.uniform(-0.03, 0.03), -0.05))
    cr = LP.ball(f'Crumb{i}', rr.uniform(0.008, 0.014), p0, crumbM, ico=True)
    cr.scale = (0.001,) * 3; cr.keyframe_insert('scale', frame=38)
    cr.scale = (1,) * 3; cr.keyframe_insert('scale', frame=39)
    cr.keyframe_insert('location', frame=38 + i % 2)
    cr.location = (p0.x + rr.uniform(-0.03, 0.03), p0.y, 0.09); cr.keyframe_insert('location', frame=42 + i % 3)

# ---- camera: very close in front of the open cabinet, low, pushing in slowly towards the U-bend / icicle
look0 = O + Vector((-0.2, 2.2, 0.47)); look1 = O + Vector((-0.06, 2.2, 0.42))
C0 = O + Vector((-0.3, 0.88, 0.62)); C1 = O + Vector((-0.16, 1.18, 0.53))
cam = LP.camera(C0, look0, 26)
LP.cam_key(cam, 1, C0, look0, lens=26)
LP.cam_key(cam, FRAMES, C1, look1, lens=27)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    K.screen({f'p{i}': p for i, p in enumerate(pts)} | {'ice': ic_top}, [1, 23, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
