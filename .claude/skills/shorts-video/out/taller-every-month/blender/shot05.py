"""SHOT 05 (13.67-16.58 s): Then on my birthday, my feet were hanging off the bed.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
BEDROOM, birthday morning (indoor morning light). Start on the red '16' balloon tied to the bed foot; the camera tilts DOWN its
string to the footboard, where my feet (m1) hang out past it and wiggle ("feet ... hanging", fr 19-24). On "off the bed" I sit up
fast ('shock'), look down at my feet, then at the camera ('worried'). Gifts on the floor; the balloons bob."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=4, b=21, c=33)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
K.lean_interior(s)
W.sky(elev=30, azim=-20, clouds=False)                     # morning: low warm sun through the north window
H = W.bedroom()
bpy.data.objects['bed_blank'].hide_render = True          # he lies ON the mattress; a duvet over his thighs instead (below)

# ---- props: duvet over his lap (stays when he sits up), balloons on a pivot at the tie point so they bob
BX = 1.75                                                  # bed centre x; footboard y 299.88..300.0, top z 0.62; mattress top 0.55
duv = B.rbox('duvet', (1.02, 0.56, 0.34), (BX, 300.27, 0.75), B.mat('Duvet', '#3b6fd8', rough=0.85), None, 0.12)
B.rbox('duvet_fold', (1.04, 0.14, 0.1), (BX, 300.52, 0.9), B.mat('DuvetFold', '#f3f3f3', rough=0.8), None, 0.05)
tie = Vector((1.25, 299.94, 0.62))
piv = B.empty('balloon_pivot', tie); bpy.context.view_layer.update()
for o in [bpy.data.objects['balloon2']] + list(bpy.data.objects['balloon2'].children_recursive):   # blue one re-tied behind-left (it hid the '16')
    bpy.data.objects.remove(o)
W.balloon('balloon2', '', (0.92, 299.98, 1.98), '#3498db', string_to=tuple(tie))
for n in ('balloon', 'balloon2'):
    o = bpy.data.objects[n]; mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
T.anim_setup(FRAMES)
for f, rx, ry in [(1, 0, 0), (9, 2.0, -1.5), (17, -1.5, 1.5), (25, 1.0, -1.0), (27, -4.0, 3.0), (30, 2.5, -2.0), (35, -0.5, 0.5)]:
    piv.rotation_euler = (rad(rx), rad(ry), 0); piv.keyframe_insert('rotation_euler', frame=f)

# ---- me (month 1) lying on my back, head on the pillow, knees over the footboard, lower legs + feet hanging past it
me = W.hero(1)
U = me.U
ROOT = Vector((BX, 299.85 - 1.0 * U, 0.60 + 0.5 * U))     # lying frame: root = feet line; knee lands over the footboard
def lie(f, expr=None, **pose):
    me.root.location = ROOT; me.root.rotation_euler = (rad(-90), 0, 0)
    d = dict(la=(0, 12), ra=(0, 12), le=10, re=10, ll=(7, 3), rl=(7, 3), lk=52, rk=52, head=(8, 0, 0))
    d.update(pose); me.pose(**d); me.key(f)
    if expr: me.face(f, expr)
lie(1, 'sleep')
lie(16, None)
# feet wiggle ("feet ... hanging", 19-24): splay + kick alternating
for f, sgn in [(18, 1), (19, -1), (20, 1), (21, -1), (22, 1), (23, -1)]:
    lie(f, None, ll=(6 + 3 * sgn, 3 + 9 * sgn), rl=(6 - 3 * sgn, 3 - 9 * sgn), lk=52 + 12 * sgn, rk=52 - 12 * sgn, head=(8 + (f - 18), 0, 0))
me.face(20, 'meh')                                         # eyes crack open
# sit up FAST on "off the bed" (anticipation 24, up 26 overshoot, settle 28)
lie(24, 'open', head=(-8, 0, 0), la=(8, 22), ra=(8, 22), le=30, re=30, ll=(6, 3), rl=(6, 3))
SIT = dict(ll=(97, 4), rl=(97, 4), lk=52, rk=52)
lie(26, 'shock', body=(104, 0, 0), la=(48, 18), ra=(48, 18), le=60, re=60, head=(-14, 0, 0), **SIT)
lie(28, None, body=(88, 0, 0), la=(36, 16), ra=(36, 16), le=50, re=50, head=(-6, 0, 0), **SIT)
# look down at my feet (29-31), then at the camera (33-35)
lie(30, None, body=(96, 0, 0), la=(30, 14), ra=(30, 14), le=46, re=46, head=(36, 0, 0), **SIT)
lie(31, None, body=(95, 0, 0), la=(30, 14), ra=(30, 14), le=46, re=46, head=(34, 0, 0), **SIT)
lie(33, 'worried', body=(89, 0, 0), la=(40, 16), ra=(40, 16), le=72, re=72, head=(-6, -12, 6), **SIT)
lie(35, None, body=(90, 0, 0), la=(42, 17), ra=(42, 17), le=76, re=76, head=(-4, -13, 8), **SIT)

# ---- camera: on the '16' balloon -> tilt down the string to the footboard + feet -> pull back as I sit up
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1, Vector((2.04, 298.3, 1.64)), Vector((1.16, 299.75, 1.6)), lens=40, focus=1.75, fstop=2.8)
T.cam_key(cam, 7, Vector((2.02, 298.28, 1.58)), Vector((1.18, 299.75, 1.5)), lens=36, focus=1.75, fstop=2.8)
T.cam_key(cam, 15, Vector((2.0, 298.3, 1.3)), Vector((1.45, 299.85, 0.68)), lens=28, focus=1.7, fstop=2.8)
T.cam_key(cam, 22, Vector((2.02, 298.42, 1.3)), Vector((1.7, 299.85, 0.6)), lens=27, focus=1.55, fstop=3.2)
T.cam_key(cam, 26, Vector((2.04, 298.22, 1.22)), Vector((1.7, 300.1, 1.0)), lens=24, focus=2.0, fstop=4)
T.cam_key(cam, FRAMES, Vector((2.0, 298.4, 1.24)), Vector((1.72, 300.15, 1.12)), lens=26, focus=1.85, fstop=4)

B.finish()
B.shake(cam, 25, 29, amp=0.012, freq=8)                   # the bed jolts as I sit up
K.render_block(s, mode, KEYF, __file__)
