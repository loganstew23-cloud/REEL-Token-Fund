"""SHOT 11 (39.79-42.75 s, 2.96 s): You see, even a giant can only hold up so much weight.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
Relief. f1-6: close on the giant's tired stone face, heavy lids drooping (rotation x -35), head sagging. f6-14 ("even a
giant"): the lids LIFT (-35 -> +6 overshoot -> 0), his head comes up; f10-24: his mouth rounds and he exhales a big puff of
grey smoke that billows toward the camera. f14-36 ("can only hold up so much weight"): the camera pulls back along his arm
while the arm straightens: the hand rises out of the lava (z -30 -> -8) and levels (tilt 24 -> 9, CONTRACT); tower 37 lies
half-sunk in the lava past the fingertips."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K
import bpy
from mathutils import Vector, Euler
import toolkit as T, blocky as B
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=1, b=14, c=FRAMES)

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant()
H = W.hand(crowd_n=0)
K.hand_pose(H, 1, -30, 24); K.hand_pose(H, 14, -29.2, 23.2)
K.hand_pose(H, 30, -7.2, 8.6); K.hand_pose(H, FRAMES, -8, 9)
W.smoke_clouds(centre=(0, -400, 0))
K.t37_plinth(H); K.t37_side_number(H)
T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), B.mat('RedPaint', '#e0231c')).parent = H['root']
K.hand_pose(H, 1, -30, 24); bpy.context.view_layer.update()
K.crowd(H, 380, 14, 130, seed=21, bias=1.8)
# tower 37 lies where it fell in shot 10 (flat, '37' face up), half-sunk; bubbles + smoke around it
t37 = K.detach(H['tower37']); t37.rotation_euler = (rad(-90), 0, 0); t37.location = (22, 351, -27.0)
t37.keyframe_insert('location', frame=1); t37.location = (22, 351.5, -27.8); t37.keyframe_insert('location', frame=FRAMES)
W.bubbles('bub', (22, 352), n=10, f0=1, f1=FRAMES, r=40, seed=3)

# ---------------------------------------------------------------- the giant's relief
gr = G['root']; mouth = bpy.data.objects['Giant_mouth']
def gkey(f, nod, lid, mo=(1, 1, 1)):
    gr.rotation_euler = (rad(nod), 0, 0); gr.keyframe_insert('rotation_euler', frame=f)
    for l in G['lids']: l.rotation_euler = (rad(lid), 0, 0); l.keyframe_insert('rotation_euler', frame=f)
    mouth.scale = mo; mouth.keyframe_insert('scale', frame=f)
# NOTE: in world.py's lid geometry, rotation x 0..+35 is what covers the eye (drooping) and -35 shows it fully (open):
# tested 2026-12-14 (renders at -60/-35/0/+25). So the relief lift is +34 (heavy droop) -> -42 (overshoot) -> -35 (open).
gkey(1, -7, 34); gkey(5, -8, 36)
gkey(11, 1.5, -42); gkey(14, 0, -35)
gkey(17, 0.5, -35, (0.55, 1.4, 4.2)); gkey(24, 1.0, -33, (0.6, 1.4, 3.6)); gkey(29, 0, -35, (1, 1, 1)); gkey(FRAMES, 0.5, -35)
mpos = gr.matrix_world @ Vector((0, 150, -95)) if False else Vector((0, -760 + 150, 250 - 95))
K.exhale('breath', tuple(mpos + Vector((0, 12, 0))), (0.55, 1.0, 0.35), 15, 30, n=12, dist=260, size=(14, 62), seed=5, fade=8)

# ---------------------------------------------------------------- camera: on the face, then back along the arm
cam = B.cam((60, -300, 300), (0, -630, 275), lens=38); cam.data.clip_start = 1.0; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((120, 40, 236)), Vector((0, -640, 196)), lens=36, focus=690.0, fstop=5.6)
T.cam_key(cam, 12, Vector((110, -10, 232)), Vector((0, -640, 202)), lens=36, focus=640.0)
T.cam_key(cam, 24, Vector((150, 200, 170)), Vector((0, -480, 150)), lens=28, focus=700.0)
T.cam_key(cam, FRAMES, Vector((92, 520, 108)), Vector((6, -60, 62)), lens=26, focus=560.0)

B.finish()
for o in bpy.data.objects:
    if o.name.startswith('LavaDrift'):
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

if mode != 'anim':                      # stills use the same lean light paths the anim queue uses (T.render_anim)
    c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2); c.glossy_bounces = min(c.glossy_bounces, 2)
    c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
    c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, 0.04); c.adaptive_min_samples = 4
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
elif mode == 'abc':                     # the three key frames in one process (same outputs as a, b, c)
    for k in 'abc':
        s.frame_set(KEYF[k]); out = os.path.join(D, 'renders', f'shot{NN}-{k}.jpg'); T.render(out); print('wrote', out)
elif mode.startswith('multi'):
    for f in [int(x) for x in mode.split(':')[1].split(',')]:
        s.frame_set(f); out = os.path.join(D, 'renders', 'tmp', f'shot{NN}-f{f:02d}.jpg'); T.render(out); print('wrote', out)
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
