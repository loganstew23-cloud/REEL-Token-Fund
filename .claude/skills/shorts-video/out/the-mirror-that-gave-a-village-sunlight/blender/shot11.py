"""SHOT 11 (38.42-42.75 s, 4.33 s, 52 frames @12 fps): "You see, a computer tilts the mirror with the sun, so its light lands on the square."
From behind the mirror on the ledge, looking down at the shadowed village; the camera pushes forward and up over the mirror's top edge.
The motor tilts the mirror in small steps (the control box blinks), a soft shaft of sunlight shoots from the mirror down the valley and
lands as a golden patch on the square; the rest of the village stays in blue shadow. Tiny villagers throw up their arms.
usage: /opt/bpy/bin/python shot11.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q4 as Q, kit_q2 as Q2

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FR = 52; NN = '11'; rad = math.radians
TILTS = [10.0, 10.7, 11.4, 12.1, 12.8]      # shot 10 ends at 10 deg; the computer nudges it after the sun (<=13 keeps the frame clear)

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; Q.threads1(s)
Q.world_base()
z = L.ledge_z()
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(TILTS[0]))
F = Vector((L.LEDGE[0], L.MIRROR_Y, z)); P = F + Vector((0, 0, L.PIVOT_H))
L.ledge_props(F + Vector((0, -8, 0)))
for o in bpy.data.objects:            # the half-sunk snow rocks read as glass bubbles from above: hide them here
    if o.name.startswith('rock') and o.name[4:].isdigit(): o.hide_render = True
kl = L.key_light(P + Vector((0, -2, -2)), (0.4, -1.0, 0.6), energy=9000); kl.visible_glossy = False
gear = Q.motor_gear(mroot)
L.anim_setup(FR)

# ---- the computer nudges the mirror after the sun: hold, small step, hold ... (gear turns on each step, LED blinks)
steps = [(1, 4), (4, 8), (16, 20), (28, 32), (40, 44)]
ang = 0.0
for k, (a, b) in enumerate(steps[1:]):
    pivot.rotation_euler = (rad(TILTS[k]), 0, 0); pivot.keyframe_insert('rotation_euler', frame=a)
    gear.rotation_euler = (ang, 0, 0); gear.keyframe_insert('rotation_euler', frame=a)
    ang += 1.6
    pivot.rotation_euler = (rad(TILTS[k + 1]), 0, 0); pivot.keyframe_insert('rotation_euler', frame=b)
    gear.rotation_euler = (ang, 0, 0); gear.keyframe_insert('rotation_euler', frame=b)
pivot.rotation_euler = (rad(TILTS[0]), 0, 0); pivot.keyframe_insert('rotation_euler', frame=1)
gear.rotation_euler = (0, 0, 0); gear.keyframe_insert('rotation_euler', frame=1)
Q.led_keys(FR, period=4)

# ---- the shaft of light: from the mirror face down to the square, growing down the valley, then the patch lights up
tm = rad(11.4); n = Vector((0, math.cos(tm), -math.sin(tm)))
start = P + n * 0.8; end = Q.at(0, 0) + Vector((0, 0, -0.2))
bm_ = Q.beam_mat(rgb=(1.0, 0.72, 0.4), strength=2.2, alpha=0.7)
bmo = Q.beam(start, end, w0=(3.7, 2.2), r1=25.0, mat=bm_)   # faces the camera once it exists (below)
for f, sz in ((1, 0.001), (8, 0.001), (20, 1.0), (FR, 1.0)):
    bmo.scale = (1, 1, sz); bmo.keyframe_insert('scale', frame=f)
for f, v in ((1, 0.0), (8, 0.0), (12, 1.0), (FR, 1.0)):
    Q.key_node(bm_, 'AMT', 1, v, f)
patch = Q.patch_light(rgb=(1.0, 0.74, 0.46))     # warmer than shot 12's close-up: must read from the ledge
E = patch.data.energy
for f, e in ((1, 0.0), (17, 0.0), (22, E * 1.15), (26, E), (FR, E)):
    patch.data.energy = e; patch.data.keyframe_insert('energy', frame=f)
film = Q.gold_film(albedo=(1.0, 0.8, 0.52), fac=0.6); fm = film.active_material   # a bit warmer: it must read from 370 m
for f, v in ((1, 0.0), (17, 0.0), (22, 1.0), (FR, 1.0)):
    Q.key_node(fm, 'AMT', 1, v, f)
# ---- the square: tiny people; villagers throw up their arms when the light lands
cast = Q.square_cast()
for i, t in enumerate(cast['dancers']):
    t.pose(); t.key(1); t.key(21 + i % 3)
    Q.dance_keys(t, 24 + i % 3, FR, t.root.location.copy(), rot=t.root.rotation_euler.z, step=3, phase=i, style=i % 3)
for i, t in enumerate(cast['kids']):
    t.pose(); t.key(1); t.key(22)
    Q.dance_keys(t, 25, FR, t.root.location.copy(), rot=0, step=2, phase=i, style=0, hop=0.1)
for t in cast['towns'] + [cast['rival']]:
    Q.pose_true(t, **Q.arms_folded(t)); t.key(1); t.key(24)
    Q.pose_true(t, armL=Q.arms_folded(t)['armL'], armR=Q.shade_eyes(t, -1)); t.key(30); t.key(FR)
m = cast['mayor']; hat = Q2.hat('mayor_hat'); hat.parent = m.root; hat.location = Q2.hat_on_head(m)   # same hat as shot 12
m.expr('smile'); m.pose(); m.key(1); m.key(22)
Q.pose_true(m, armL=Q.arm_up(m, 1, 1.0), armR=Q.arm_up(m, -1, 1.0)); m.key(28); m.key(FR)

# ---- camera: high behind the mirror (the whole mirror in frame, the village just past its top edge), then pushing forward
#      and down over the top edge while zooming in on the square as the light lands
look = Q.at(0, -4) + Vector((0, 0, 2))
C0, C1, C2 = Vector((23.8, -364.5, 197.8)), Vector((24.8, -359.0, 195.0)), Vector((25.4, -352.5, 191.8))
cam, tgt, fo = Q.cam_rig(C0, look, lens=20, fstop=8.0, focus=look)
Q.cam_key(cam, tgt, 1, C0, Vector((17.9, -287.3, 141.2)), lens=20)
Q.cam_key(cam, tgt, 26, C1, Vector((12.0, -230.0, 110.0)), lens=26)
Q.cam_key(cam, tgt, FR, C2, look, lens=36)
Q.face_cam(bmo, cam)
cam.data.dof.use_dof = False            # everything here is far away: keep it sharp (depth comes from the haze)

L.smooth_keys()
Q.constant(bpy.data.materials['led_green'].node_tree)
# the mirror steps: hold flat between nudges (Bezier with flat holds already), keep it

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(R, 'tmp', 'shot' + NN), 'shot' + NN)
else:
    f = int(mode) if mode.isdigit() else Q.frame_for(mode, FR, b=24)
    s.frame_set(f)
    out = os.path.join(R, f'shot{NN}-{mode}.jpg') if not mode.isdigit() else os.path.join(R, 'tmp', f'shot{NN}-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
