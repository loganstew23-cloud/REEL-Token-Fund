"""SHOT 12 (42.75-47.02 s, 4.27 s): The hand springs back up, and the rich watch their gold party melt away.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
f1-13 ("The hand springs back up"): wide from beyond the fingertips: the hand SPRINGS up out of its sag (z -8 -> +2.5
overshoot -> -0.6 -> 0, CONTRACT), the giant relieved behind it; tower 37 lies half-sunk in the lava in the foreground.
f13-26 ("and the rich watch"): the camera flies low over the melting tower ('37' face up, glowing red-hot, gold drips,
a spreading gold slick, smoke) and rises up the fingertip. f26-51 ("their gold party melt away"): on the curled tip the
Mayor and the rich in their party clothes (confetti at their feet) stare down over the edge in shock (hands to heads,
knees buckling); Toby stands at the edge beside them, arms crossed, smirking, one brow up: satisfied."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=1, b=28, c=FRAMES)
LZ = W.LAVA_Z

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES)
G = W.giant()
for l in G['lids']: l.rotation_euler = (0, 0, 0)            # eyes open now (relief, shot 11)
H = W.hand(crowd_n=0)
K.t37_plinth(H); K.t37_side_number(H)
T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), B.mat('RedPaint', '#e0231c')).parent = H['root']
W.smoke_clouds(centre=(0, -400, 0))
# ---------------------------------------------------------------- the spring (snappy overshoot)
for f, z, tl in ((1, -8, 9), (5, 2.5, 8.2), (8, -0.6, 9.3), (11, 0.25, 8.9), (14, 0, 9), (FRAMES, 0, 9)): K.hand_pose(H, f, z, tl)
K.hand_pose(H, 14, 0, 9); bpy.context.view_layer.update()       # build everything on the hand at its final pose
K.crowd(H, 420, 14, 160, seed=31, bias=1.5, avoid=((22, 315, 30),))

# ---------------------------------------------------------------- tower 37: half-sunk, melting
t37 = K.detach(H['tower37'])
mm = K.melt_mat()
for o in [t37] + list(t37.children):
    if o.type == 'MESH' and not o.name.startswith('num'):
        o.data.materials.clear(); o.data.materials.append(mm)
# the lava has carried it a little further out and turned it (so '37', face up, reads from the fingertip side)
TC = Vector((24, 368, 0))
for f, z, sq, yaw in ((1, -27.8, 1.0, 152), (26, -29.0, 0.97, 156), (FRAMES, -31.2, 0.9, 160)):
    t37.location = (TC.x, TC.y + f * 0.06, z); t37.rotation_euler = (rad(-90), 0, rad(yaw)); t37.scale = (1.0, sq, 1.0)
    t37.keyframe_insert('location', frame=f); t37.keyframe_insert('scale', frame=f); t37.keyframe_insert('rotation_euler', frame=f)
dp = []
ax = Vector((math.sin(rad(-156)), math.cos(rad(-156)), 0)) * -1; sd = Vector((ax.y, -ax.x, 0))
for k in range(9):
    q = TC + ax * (-22 + k * 5.3)
    dp += [tuple(q + sd * 6.4 + Vector((0, 0, -25.2))), tuple(q - sd * 6.4 + Vector((0, 0, -25.4)))]
K.drips('drip', dp, 1, FRAMES, length=4.0, seed=7)
K.slick('goldSlick', (TC.x, TC.y + 1.5, LZ + 0.15), 1, FRAMES, r0=9, r1=17, stretch=(1.0, 3.6)).rotation_euler = (0, 0, rad(-24))
W.bubbles('bub', (TC.x, TC.y), n=12, f0=1, f1=FRAMES, r=34, seed=9)
W.BW.smoke('meltSmoke', (TC.x + 12, TC.y + 10, LZ + 2), 1, FRAMES, n=6, rise=34, size=2.6, rgb='#8d847e', drift=(0.4, 0.3, 0), seed=4)

# ---------------------------------------------------------------- the rich + Mayor on the curled tip, Toby beside them
def gz(x, y): z = K.ground(H, x, y); return (z if z is not None else 0.4)
K.confetti(H, (22.5, 328.5), n=260, r=(8.5, 6.5), seed=8)
K.party_props(H)
cast = []
m = W.mayor(); m.root.parent = H['root']; cast.append((m, 22.2, 326.4))
for i, x, y in ((3, 20.1, 326.6), (1, 18.2, 326.1), (4, 26.4, 326.3), (0, 21.3, 323.6), (2, 24.9, 323.5)):
    r_ = W.rich(i, f'tiprich{i}'); r_.root.parent = H['root']; cast.append((r_, x, y))
CHEEKS = dict(la=(62, -22), ra=(62, -22), le=128, re=128)
REACT = {   # (pose overrides at 'the rich watch', pose overrides at 'melt away'): shock faces turned down to the lava
    'mayor':    (dict(la=(25, 35), ra=(25, 35), le=20, re=20, head=(17, 0, 0), body=(8, 0, 0), lk=18, rk=18, lift=-0.08), 'open',
                 dict(CHEEKS, head=(20, 0, 4), body=(12, 0, 0), lk=28, rk=28, lift=-0.13), 'scream'),
    'tiprich3': (dict(CHEEKS, head=(16, 10, 0)), 'shock', dict(CHEEKS, head=(20, 6, -6), body=(8, 0, 0)), 'scream'),
    'tiprich0': (dict(la=(0, 8), ra=(55, 5), re=0, head=(18, 0, 0), body=(8, 0, 0)), 'shock', dict(la=(130, 20), ra=(130, 20), le=135, re=135, head=(22, 0, 0), body=(10, 0, 0)), 'scream'),
    'tiprich1': (dict(CHEEKS, head=(15, -6, 4)), 'open', dict(CHEEKS, head=(21, -4, 6), body=(10, 0, 0)), 'scream'),
    'tiprich4': (dict(la=(55, 5), ra=(0, 8), le=0, head=(17, -8, 0), body=(9, 0, 0)), 'shock', dict(CHEEKS, head=(22, -6, 0), body=(12, 0, 0)), 'scream'),
    'tiprich2': (dict(la=(30, 25), ra=(30, 25), le=40, re=40, head=(10, 8, 0)), 'shock', dict(la=(130, 20), ra=(130, 20), le=135, re=135, head=(14, 0, 0)), 'worried'),
}
for k, (c, x, y) in enumerate(cast):
    z = gz(x, y); rz = 180 + (x - 22.4) * 2.0
    o0, e0, o1, e1 = REACT[c.name]; d = k % 3
    c.at(1, (x, y, z), rz, 'stand', 'smile', head=(-4, 0, 0))                     # still partying when the hand drops
    c.at(6, (x, y, z), rz, 'cheer', 'grin', lift=0.08)
    c.at(10, (x, y, z), rz, 'cheer', None)
    c.at(15 + d, (x, y, z), rz, 'stand', e0, **o0)
    c.at(21 + d, (x, y, z), rz, 'stand', None, **dict(o0, head=(o0['head'][0] + 4, o0['head'][1], o0['head'][2])))
    c.at(29 + d, (x, y, z), rz, 'stand', e1, **o1)
    c.at(36 + d, (x, y, z), rz, 'stand', None, **dict(o1, head=(o1['head'][0] + 5, o1['head'][1], o1['head'][2])))
    c.at(44, (x, y, z), rz, 'stand', None, **o1)
    c.at(FRAMES, (x, y, z), rz, 'stand', None, **dict(o1, head=(o1['head'][0] + 4, o1['head'][1], o1['head'][2])))
t = W.toby(); t.root.parent = H['root']
tx, ty = 24.3, 327.2; tz = gz(tx, ty)
CROSS = dict(la=(30, -34, -50), ra=(24, -36, -52), le=108, re=102, head=(6, -10, 8), body=(-5, 0, 0))   # arms crossed (inward twist; tested)
t.at(1, (tx, ty, tz), 176, 'stand', 'flat', head=(10, 0, 0))
t.at(10, (tx, ty, tz), 176, 'stand', None, **dict(CROSS, head=(16, 0, 0)))
t.at(22, (tx, ty, tz), 180, 'stand', 'smirk', **dict(CROSS, head=(14, 4, 6)))        # looks down at the gold: satisfied
t.at(28, (tx, ty, tz), 182, 'stand', None, **dict(CROSS, head=(6, 4, 8)))            # little nod
t.at(33, (tx, ty, tz), 184, 'stand', None, **dict(CROSS, head=(14, 4, 8)))
t.at(40, (tx, ty, tz), 188, 'stand', None, **dict(CROSS, head=(2, 8, 12)))           # then up at us, one brow up
t.at(FRAMES, (tx, ty, tz), 190, 'stand', None, **dict(CROSS, head=(0, 8, 13)))

# ---------------------------------------------------------------- camera: wide -> low over the melting tower -> up to the tip
cam = B.cam((160, 620, 30), (10, 150, 40), lens=22); cam.data.clip_start = 0.1; cam.data.clip_end = 30000
T.cam_key(cam, 1, Vector((84, 500, 50)), Vector((10, 150, 26)), lens=22, focus=360.0, fstop=5.6)
T.cam_key(cam, 13, Vector((52, 432, 22)), Vector((24, 372, -22)), lens=22, focus=70.0)
T.cam_key(cam, 19, Vector((40, 408, 14)), Vector((24, 366, -22)), lens=22, focus=50.0)
def chk(f, loc, look, lens, focus):
    L = K.hw(H, loc); A = K.hw(H, look); T.cam_key(cam, f, L, A, lens=lens, focus=(K.hw(H, focus) - L).length)
# then up to them: just past the curled tip, low, looking back up at the faces (the slope hides the floor)
chk(27, (22.8, 335.4, 6.2), (22.7, 326.4, 10.1), 36, (22.6, 326.6, 8.6))
chk(40, (23.0, 334.9, 6.4), (22.9, 326.4, 10.2), 37, (22.8, 326.6, 8.6))
chk(FRAMES, (23.3, 334.4, 6.5), (23.1, 326.4, 10.3), 39, (23.2, 326.8, 8.6))
# molten-gold glow from the lava below the tip, warm on their shocked faces
gl = bpy.data.lights.new('MeltGlow', 'POINT'); gl.color = (1.0, 0.5, 0.15); gl.energy = 1.4e4; gl.shadow_soft_size = 6
go = bpy.data.objects.new('MeltGlow', gl); T.link(go); go.parent = H['root']; go.location = (22.5, 346.0, -8.0)

B.finish()
# lead fix: a fingertip tower (and its cap) poked up across the giant's face behind the group in the close-up: hide every
# finger tower that falls inside the close-up frame, from the whip (f24) on
from bpy_extras.object_utils import world_to_camera_view as w2c
s.frame_set(40)
for o in list(bpy.data.objects):
    if o.name.startswith('goldtower') and o.type == 'MESH':
        p_ = w2c(s, cam, o.matrix_world.translation)
        if -0.3 < p_.x < 1.3 and p_.z > 0:
            for ob in [o] + list(o.children_recursive):
                ob.hide_render = False; ob.keyframe_insert('hide_render', frame=23)
                ob.hide_render = True; ob.keyframe_insert('hide_render', frame=24)
s.frame_set(1)
for o in bpy.data.objects:
    if o.name.startswith(('LavaDrift', 'meltSmoke')):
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
