"""SHOT 10 (36.42-38.42 s, 2.0 s, 24 frames @12 fps): "The mirror slowly turns."
Close low angle on the mirror in bright sun, camera pulling back. The mirror turns on its frame towards the sun (tilt 26 -> 10 deg),
the motor gear spins, the control box blinks green, and a brilliant glint blooms across the steel as the sun peeks over its top edge.
usage: /opt/bpy/bin/python shot10.py -- <a|b|c|anim> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q4 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FR = 24; NN = '10'; rad = math.radians
T0, T1 = 26.0, 10.0                     # rest tilt (contract) -> tilt facing the sun (carried into shot 11)

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; Q.threads1(s)
Q.world_base()
z = L.ledge_z()
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(T0))
F = Vector((L.LEDGE[0], L.MIRROR_Y, z))
L.ledge_props(F + Vector((0, -8, 0)))
kl = L.key_light(F + Vector((0, 2, 3.0)), (0.3, 1.0, 0.5), energy=9000); kl.visible_glossy = False   # its disc showed in the mirror
gear = Q.motor_gear(mroot)
L.anim_setup(FR)

# camera: close and low under the mirror's north face, pulling back and down over the ledge lip (drone feel)
P = F + Vector((0, 0, L.PIVOT_H))                    # pivot (world)
C0, C1, C2 = F + Vector((0.8, 5.4, 0.6)), F + Vector((1.2, 9.0, 0.8)), F + Vector((1.5, 11.2, 1.1))
cam, tgt, fo = Q.cam_rig(C0, P + Vector((0.2, 0, 1.6)), lens=16, fstop=6.0, focus=P)
Q.cam_key(cam, tgt, 1, C0, P + Vector((0.3, 0, 0.9)), lens=16, fo=fo, focus=P + Vector((0, 1.0, 0)))
Q.cam_key(cam, tgt, 12, C1, P + Vector((0.2, 0, 0.9)), lens=17, fo=fo, focus=P + Vector((0, 0.6, 0)))
Q.cam_key(cam, tgt, FR, C2, P + Vector((0.1, 0, 1.0)), lens=19, fo=fo, focus=P)

# the mirror turns: hold, ease through, settle (a tiny overshoot so the steel feels heavy)
for f, t in ((1, T0), (4, T0), (16, T1 - 0.8), (20, T1), (FR, T1)):
    pivot.rotation_euler = (rad(t), 0, 0); pivot.keyframe_insert('rotation_euler', frame=f)
# motor gear spins while the mirror moves
for f, a in ((1, 0), (4, 0), (20, 7.5), (FR, 7.5)):
    gear.rotation_euler = (a, 0, 0); gear.keyframe_insert('rotation_euler', frame=f)
Q.led_keys(FR, period=4)

# the glint: a hot star blooming on the steel near its top edge + the sun peeking over the frame
gl = Q.flare('Glint', 2.6, (0.6, -3.2, 1.5)   # 2.5 m in front of the steel so the sprite never cuts through it
            , (1.0, 0.95, 0.8), strength=14, star=1.0, cam=cam)
gl.parent = pivot
gm = gl.active_material
for f, v in ((1, 0.0), (12, 0.0), (19, 1.0), (21, 0.85), (FR, 1.0)):
    Q.key_node(gm, 'AMT', 1, v, f)
for f, sc in ((1, 0.2), (12, 0.4), (19, 1.9), (FR, 2.1)):
    gl.scale = (sc,) * 3; gl.keyframe_insert('scale', frame=f)
Q.sun_sprite(cam)

L.smooth_keys()
Q.constant(bpy.data.materials['led_green'].node_tree)

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(R, 'tmp', 'shot' + NN), 'shot' + NN)
else:
    f = int(mode) if mode.isdigit() else Q.frame_for(mode, FR, b=14)
    s.frame_set(f)
    out = os.path.join(R, f'shot{NN}-{mode}.jpg') if not mode.isdigit() else os.path.join(R, 'tmp', f'shot{NN}-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
