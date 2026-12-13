"""SHOT 11 (39.38-43.30 s): You see, airplane wings are built to bend, so they flex in wind instead of snapping.
The true-fact reveal. Outside on the runway, camera low and side-on to the plane (far side, sunlit), the far wing tip close in front. Wind streaks
blow past left -> right; the long wing bends up and down smoothly like a diving board while the fuselage stays dead
level; two big yellow curved arrows above and below the wing tip pulse with the bend. Dumb gag: a giant rubber duck
sits on the wing tip and gets boinged into the air like off a diving board, then lands back. Windsock flaps.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 52; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
gt = W.gate(); K.plane_clear(gt)
T.anim_setup(FRAMES)
plane = gt['plane']; P = plane.root.location.copy()
chain = plane.wing[1]          # far wing (+Y): its tip swings up and down right in front of the camera

# ---- the bend: smooth sine, two full flexes (up first), the fuselage never moves
AMP = 17.0; PER = 26.0
def bend_at(f): return AMP * math.sin((f - 1) / PER * 2 * math.pi)
for f in range(1, FRAMES + 1, 2):
    K.bend_up(plane, f, bend_at(f))
K.bend_up(plane, FRAMES, bend_at(FRAMES))

bpy.context.view_layer.update()
root_w = chain[0].matrix_world.translation.copy()           # near wing root (world)
tip0 = chain[-1].matrix_world.translation.copy()             # tip at rest (frame 1, bend 0)

# ---- big yellow curved arrows above and below the tip (they face the camera, curl the way the tip swings)
RA = 2.6; AC = Vector((tip0.x + RA, tip0.y - 0.8, tip0.z))
A_up = K.curved_arrow('ArrowUp', AC, RA, 162, 112, width=0.42, thick=0.08, head=0.9)
A_dn = K.curved_arrow('ArrowDn', AC, RA, 198, 248, width=0.42, thick=0.08, head=0.9)
for f in range(1, FRAMES + 1, 2):
    v = math.cos((f - 1) / PER * 2 * math.pi)          # >0 tip moving up
    for o, sg in ((A_up, 1), (A_dn, -1)):
        k = 1.0 + 0.12 * max(0.0, v * sg)
        o.scale = (k, k, k); o.keyframe_insert('scale', frame=f)
        o.location = AC + Vector((0, 0, 0.6 * bend_at(f) / AMP)); o.keyframe_insert('location', frame=f)

# ---- giant rubber duck riding the wing tip like a diving board (child of the last wing segment)
dk = LP.empty('TipDuckP', (-2.0, 1.2, 0.1), chain[4], (0, 0, rad(160)))
duck = LP.duck('TipDuck', 0.7, dk, (0, 0, 0), 0)
# launched when the tip whips back down from its top (f7 -> f13) and again on the second flex, lands on the board
for f, z, rx in ((1, 0, 0), (7, 0, 0), (9, 1.4, 120), (11, 2.3, 260), (13, 1.8, 360), (15, 0.0, 360), (16, -0.05, 360), (17, 0, 360),
                 (33, 0, 360), (35, 1.5, 500), (37, 2.6, 640), (39, 2.0, 720), (41, 0.0, 720), (42, -0.05, 720), (43, 0, 720), (FRAMES, 0, 720)):
    duck.location = (0, 0, z); duck.keyframe_insert('location', frame=f)
    duck.rotation_euler = (rad(rx), 0, 0); duck.keyframe_insert('rotation_euler', frame=f)
for f, sq in ((15, 1.0), (16, 0.6), (17, 1.12), (18, 1.0), (41, 1.0), (42, 0.6), (43, 1.12), (44, 1.0)):
    duck.scale = (1 + (1 - sq) * 0.6, 1 + (1 - sq) * 0.6, sq); duck.keyframe_insert('scale', frame=f)
duck.scale = (1, 1, 1); duck.keyframe_insert('scale', frame=1)

# ---- camera: low on the tarmac behind the near wing, looking forward across it; slow drift + gentle push
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
LP.cam_key(cam, 1, Vector((P.x - 3.2, P.y + 2.4, 4.9)), Vector((P.x - 0.8, P.y + 16.0, 2.6)), lens=18)
LP.cam_key(cam, 26, Vector((P.x - 3.0, P.y + 2.6, 4.8)), Vector((P.x - 0.9, P.y + 16.0, 2.7)), lens=18)
LP.cam_key(cam, FRAMES, Vector((P.x - 2.8, P.y + 2.8, 4.7)), Vector((P.x - 1.0, P.y + 16.0, 2.8)), lens=18.5)

# ---- wind streaks blowing left -> right across the frame, windsock flapping the same way
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
Mc = cam.matrix_world.to_3x3(); right = Mc @ Vector((1, 0, 0)); up = Mc @ Vector((0, 0, 1)); fwd = Mc @ Vector((0, 0, -1))
K.streaks('Wind', cam.location + fwd * 9.0 + up * 1.5, right, up, fwd, FRAMES, n=24, span=(12.0, 14.0), depth=(-4.0, 6.0), speed=1.2)
ws = K.windsock('Sock', (P.x + 7.0, P.y + 15.0, 0), 4, rot_z=math.degrees(math.atan2(right.y, right.x)))
K.sock_flap(ws, FRAMES, amp=12, period=6, droop=3)
# taxiway clutter: a couple of orange cones (one blown over and rolling)
for k, (dx, dy) in enumerate(((3.5, P.y + 9.0), (-5.0, P.y + 11.0))):
    c = LP.cyl(f'Cone{k}', 0.2, 0.03, 0.55, (P.x + dx, dy, 0.275), LP.mat('Cone', W.ORANGE, floor=0.4), seg=6)
cone = bpy.data.objects['Cone1']
for f in (1, FRAMES):
    a = (f - 1) / (FRAMES - 1)
    cone.location = (P.x - 5.0 + right.x * 2.2 * a, P.y + 11.0 + right.y * 2.2 * a, 0.2); cone.rotation_euler = (rad(90), rad(720 * a), math.atan2(right.y, right.x) + rad(90))
    cone.keyframe_insert('location', frame=f); cone.keyframe_insert('rotation_euler', frame=f)
LP.LINEAR.add('Cone1')

# ---- light: soft warm fill on the wing from the camera side
LP.area('WingFill', Vector((P.x - 6, P.y + 6, 8)), Vector((P.x - 1, P.y + 10, 2.5)), energy=1500, rgb=(1.0, 0.92, 0.8), size=8)

if os.environ.get('Q4REPORT'):
    K.report(cam, {'tip': lambda: chain[-1].matrix_world.translation, 'root': root_w, 'nose': P + Vector((14, 0, 0)), 'tail': P + Vector((-12, 0, 4)),
                   'aup': lambda: A_up.matrix_world @ Vector((math.cos(rad(122)) * RA, 0, math.sin(rad(122)) * RA)),
                   'adn': lambda: A_dn.matrix_world @ Vector((math.cos(rad(238)) * RA, 0, math.sin(rad(238)) * RA)), 'sock': ws[0].matrix_world.translation},
             [1, 7, 13, 20, 26, FRAMES])

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
