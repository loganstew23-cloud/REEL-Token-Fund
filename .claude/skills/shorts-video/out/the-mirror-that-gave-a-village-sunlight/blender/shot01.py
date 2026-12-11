"""SHOT 1 (0.0-4.2 s): the mayor bolts the giant mirror onto the mountain ledge; the mirror reflects the shadowed valley.
usage: /opt/bpy/bin/python shot01.py -- [frame a|b] [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
frame = argv[0] if argv else 'a'; TILT = float(argv[3]) if len(argv) > 3 else 25; YAW = float(argv[4]) if len(argv) > 4 else -0.12; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 96

s = L.reset(samples=spp, exposure=-1.0)
s.render.resolution_percentage = pct
L.sky(elev=34, azim=0, strength=0.45)
sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = L.terrain()
L.peaks()
L.village(); L.sunny_town()
L.village_shadow(sunl)
led = L.ledge(); z = L.ledge_z()
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)])
mroot, pivot = L.mirror(rot_z=math.pi + YAW, tilt=math.radians(TILT))
F = Vector((L.LEDGE[0], L.MIRROR_Y, z))                       # mirror root (world); the slab's front edge is 1.4 m north
L.ledge_props(F + Vector((0, -8, 0)))
L.key_light(F + Vector((1.5, 3.0, 1.5)), (0.9, 0.9, 0.9), dist=24, size=18, energy=26000)

# ---- SHOT 1 action (50 frames at 12 fps = 4.19 s): the mayor cranks the last anchor bolt tight three times, stands, steps back,
# wipes his brow and admires the mirror; the camera starts on his hands and rises and pulls back like a drone.
FR = 50
L.anim_setup(FR)
bolt = Vector((F.x + 2.3, F.y + 1.1, z + 0.25))                 # the slab's front-right anchor bolt (world)
boltm = L.pbr('bolt_steel', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0)
nut = L.cyl('nut', 0.065, 0.065, 0.07, (bolt.x, bolt.y, bolt.z + 0.08), boltm, seg=6, smooth=False)
# horizontal wrench: jaw on the nut, handle pointing back to the mayor's right hand; turns about the bolt
wpiv = bpy.data.objects.new('wrench_pivot', None); L.link(wpiv); wpiv.location = (bolt.x, bolt.y, bolt.z + 0.08)
wm = L.pbr('wrench', rgb=(0.62, 0.64, 0.68), rough=0.28, metal=1.0)
jaw = L.cyl('w_jaw', 0.1, 0.1, 0.045, (0, 0, 0), wm, seg=20); jaw.parent = wpiv
hdl = L.box('w_handle', (0.36, 0.045, 0.028), (0.2, 0, 0), wm, bevel=0.01); hdl.parent = wpiv
grip = L.box('w_grip', (0.13, 0.06, 0.04), (0.33, 0, 0), L.pbr('grip_red', rgb=(0.75, 0.08, 0.06), rough=0.5), bevel=0.012); grip.parent = wpiv
base_ang = math.atan2(-0.32, 0.18)                               # handle direction (world) towards the mayor's right hand

m = L.mayor(); KNEEL = 0.22
home = Vector((F.x + 2.3, F.y + 0.6, z + 0.25))           # on the slab top, feet clear of its front edge (~F.y+1.08 here)
def at(f, root_xy=None, dz=-KNEEL, wr=None, armL=None, armR=None, legL=None, legR=None, face=None, eyes_up=0.0):
    m.place(((root_xy or home).x, (root_xy or home).y, home.z + dz), rot_z=math.radians(180))
    bpy.context.view_layer.update()
    if wr is not None:   # hand on the wrench grip
        wpiv.rotation_euler = (0, 0, base_ang + math.radians(wr)); wpiv.keyframe_insert('rotation_euler', frame=f)
        bpy.context.view_layer.update()
        g = wpiv.matrix_world @ Vector((0.33, 0, 0.03)); armR = (m.root.matrix_world.inverted() @ (g + Vector((0, 0, 0.05)))).to_tuple()
        armR = ((armR[0] - 0.05, armR[1] + 0.16, armR[2] + 0.2), armR)
    m.pose(armL=armL, armR=armR, legL=legL, legR=legR)
    if face: m.expr(face)
    for side, u in (('L', 0.3), ('R', -0.3)):
        m.face['eye' + side].location = m.surf(u, 0.12 + eyes_up, m.r * 0.012)
    m.key(f)

KNEEL_LEGS = dict(legL=((0.09, -0.3, 0.52), (0.09, -0.32, 0.24)), legR=((-0.09, -0.02, 0.25), (-0.09, 0.3, 0.25)))
BRACE = ((0.22, -0.18, 0.66), (0.14, -0.3, 0.52))               # left hand braced on his knee
crank = [(1, -28), (6, 26), (11, -28), (16, 26), (21, -28), (26, 26)]
for f, a in crank:
    at(f, wr=a, armL=BRACE, face='proud', **KNEEL_LEGS)
# bolt turns a little with every forward crank
for f, rz in [(1, 0), (6, 0.9), (11, 0.9), (16, 1.8), (21, 1.8), (26, 2.7)]:
    nut.rotation_euler = (0, 0, rz); nut.keyframe_insert('rotation_euler', frame=f)
# lets go, stands up and steps back towards the camera
at(30, dz=-0.1, armL=((0.2, -0.1, 0.7), (0.22, -0.2, 0.55)), armR=((-0.2, -0.1, 0.7), (-0.22, -0.2, 0.55)), face='proud',
   legL=((0.09, -0.2, 0.42), (0.09, -0.18, 0.1)), legR=((-0.09, 0.05, 0.3), (-0.09, 0.2, 0.08)))
SIDE = -0.3                                                     # steps sideways too, clear of the wrench left on the nut
STEP_L = dict(legL=((0.1, 0.14, 0.32), (0.1, 0.2, 0.04)))     # backward steps: alternate legs lift
STEP_R = dict(legR=((-0.1, 0.14, 0.32), (-0.1, 0.2, 0.04)))
at(33, root_xy=home + Vector((SIDE, 0.38, 0)), dz=0.0, face='smile', **STEP_L)
at(35, root_xy=home + Vector((SIDE, 0.78, 0)), dz=-0.23, face='smile', **STEP_R)
at(37, root_xy=home + Vector((SIDE, 1.08, 0)), dz=-0.25, face='smile', **STEP_L)
at(39, root_xy=home + Vector((SIDE, 1.28, 0)), dz=-0.23, face='smile', **STEP_R)
at(40, root_xy=home + Vector((SIDE, 1.38, 0)), dz=-0.25, face='smile')
# wipes his brow (right hand sweeps across the top of the head), then hands on hips, looking up at the mirror
at(42, root_xy=home + Vector((SIDE, 1.38, 0)), dz=-0.25, face='smile', armR=((-0.26, -0.12, 1.12), (-0.18, -0.3, 1.36)))
at(44, root_xy=home + Vector((SIDE, 1.38, 0)), dz=-0.25, face='smile', armR=((-0.1, -0.2, 1.15), (0.16, -0.3, 1.38)))
HIPS = dict(armL=((0.28, -0.02, 0.72), (0.14, -0.06, 0.6)), armR=((-0.28, -0.02, 0.72), (-0.14, -0.06, 0.6)))
at(47, root_xy=home + Vector((SIDE, 1.38, 0)), dz=-0.23, face='proud', eyes_up=0.12, **HIPS)
at(50, root_xy=home + Vector((SIDE, 1.38, 0)), dz=-0.25, face='proud', eyes_up=0.14, **HIPS)

# camera: close on the hands -> rises and pulls back to the mirror reveal (eased), aim and focus glide with it
tgt = bpy.data.objects.new('cam_target', None); L.link(tgt)
foc = bpy.data.objects.new('cam_focus', None); L.link(foc)
cam = L.camera(bolt + Vector((1.05, 0.55, 0.35)), bolt, lens=18, focus=None)
cam.data.lens = 18; cam.data.keyframe_insert('lens', frame=1); cam.data.lens = 20; cam.data.keyframe_insert('lens', frame=20); cam.data.lens = 18; cam.data.keyframe_insert('lens', frame=FR)
cam.data.dof.use_dof = True; cam.data.dof.focus_object = foc
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
for f, cp, tp, fp, fs in [(1, bolt + Vector((1.05, 0.55, 0.35)), bolt + Vector((0.12, -0.1, 0.18)), bolt + Vector((0.15, -0.1, 0.1)), 2.8),
                          (20, bolt + Vector((1.5, 1.6, 0.8)), bolt + Vector((0, -0.4, 0.6)), bolt + Vector((0, -0.3, 0.4)), 3.5),
                          (FR, F + Vector((3.1, 4.6, 1.15)), F + Vector((1.3, 0, 3.4)), home + Vector((SIDE, 1.38, 0.45)), 7.0)]:
    cam.location = cp; cam.keyframe_insert('location', frame=f)
    tgt.location = tp; tgt.keyframe_insert('location', frame=f)
    foc.location = fp; foc.keyframe_insert('location', frame=f)
    cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
L.smooth_keys()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if frame == 'anim':
    L.render_anim(os.path.join(D, 'renders', 'tmp', 'shot01'), 'f')
else:
    s.frame_set({'a': 1, 'b': 25, 'c': FR}[frame])
    out = os.path.join(D, 'renders', f'shot01-{frame}.jpg'); L.render(out); print('wrote', out)
