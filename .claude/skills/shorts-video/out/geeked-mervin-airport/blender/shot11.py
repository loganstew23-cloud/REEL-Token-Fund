"""SHOT 11 (39.38-43.30 s): You see, airplane wings are built to bend, so they flex in wind instead of snapping.
The true-fact reveal, calm and clear. Outside on the runway, camera low-ish behind and beside the plane (far, sunlit side):
the fuselage with its teal 17 tail sits dead level while the long wing bends up and down smoothly like a diving board
(the far wing is swapped for one smooth bendable wing, kit_q4.smooth_wing); wind streaks blow past left -> right; two big
yellow curved arrows above and below the wing tip ride with it and swell in the swing direction. Dumb gag: a giant rubber
duck sits on the wing tip and gets boinged into the air like off a diving board, twice, landing with a squash.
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
FRAMES = 52; KEYF = dict(a=1, b=33, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
gt = W.gate(); K.plane_clear(gt)
T.anim_setup(FRAMES)
plane = gt['plane']; P = plane.root.location.copy()

# ---- the bend: smooth sine, two full flexes (up first); the near wing (out of view) flexes along
wing, bmod = K.smooth_wing(plane, 1)
UP, DN = 24.0, 13.0; PER = 26.0
def bend_at(f):
    v = math.sin((f - 1) / PER * 2 * math.pi); return v * (UP if v > 0 else DN)
KF = list(range(1, FRAMES + 1, 2)) + [FRAMES]
for f in KF:
    K.wing_bend(bmod, f, bend_at(f)); K.bend_up(plane, f, bend_at(f) * 0.6)

def tip_at(f):
    """World point on top of the bent wing near its tip (evaluated mesh)."""
    s.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    e = wing.evaluated_get(dg); me = e.to_mesh(); n = 16
    a, b = me.vertices[4 * (n - 1)].co.copy(), me.vertices[4 * (n - 1) + 1].co.copy()
    p = wing.matrix_world @ ((a + b) / 2); e.to_mesh_clear(); return p

# ---- camera: behind and beside the plane on the sunlit side, a little above the wing; slow drift + push
cam = LP.camera((0, 0, 0), (0, 0, 0), 20)
LP.cam_key(cam, 1, Vector((P.x - 17.0, P.y + 21.0, 6.4)), Vector((P.x - 5.2, P.y + 13.2, 3.6)), lens=21)
LP.cam_key(cam, 26, Vector((P.x - 16.4, P.y + 21.3, 6.2)), Vector((P.x - 5.2, P.y + 13.3, 3.6)), lens=21.5)
LP.cam_key(cam, FRAMES, Vector((P.x - 15.8, P.y + 21.6, 6.0)), Vector((P.x - 5.2, P.y + 13.4, 3.6)), lens=22)
s.frame_set(1); bpy.context.view_layer.update()
CR = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); CB = cam.matrix_world.to_3x3() @ Vector((0, 0, 1))   # screen right, towards camera
ARZ = math.atan2(CB.x, -CB.y)          # local -Y of the arrows faces the camera



# ---- big yellow curved arrows above and below the tip, riding with it; the one in the swing direction swells
A_up = K.curved_arrow('ArrowUp', (0, 0, 0), 1.9, 200, 150, width=0.42, thick=0.08, head=0.95)
A_dn = K.curved_arrow('ArrowDn', (0, 0, 0), 1.9, 160, 210, width=0.42, thick=0.08, head=0.95)
# ---- giant rubber duck riding the tip like a diving board: launched off the top of each flex, lands back with a squash
duck = LP.duck('TipDuck', 0.75, None, (0, 0, 0), 0)
TIP0 = tip_at(1)
HOP = {9: (1.2, 120), 11: (2.2, 250), 13: (1.6, 360), 35: (1.4, 480), 37: (2.5, 620), 39: (1.8, 720)}
SQ = {15: 0.55, 16: 1.15, 41: 0.55, 42: 1.15}
for f in sorted(set(KF + list(HOP) + list(SQ) + [14, 17, 40, 43])):
    tp = tip_at(f); v = math.cos((f - 1) / PER * 2 * math.pi)
    spin = 0 if f <= 7 else 360 if f < 33 else 720
    h, sp = HOP.get(f, (0.0, spin)); q = SQ.get(f, 1.0)
    K.key_tf(duck, f, loc=tp + Vector((0.4, 0, 0.1 + h)), rot=(rad(sp), 0, rad(150)), sc=(1 + (1 - q) * 0.6, 1 + (1 - q) * 0.6, q))
    for o, sg, dz in ((A_up, 1, 1.6), (A_dn, -1, -1.25)):
        k = 1.0 + 0.18 * max(0.0, v * sg)
        p = tp + CR * 1.75 + CB * 0.6; p.z = TIP0.z + dz      # fixed heights around the resting tip: it swings between them
        K.key_tf(o, f, loc=p, rot=(0, 0, ARZ), sc=k)

# ---- wind streaks blowing left -> right across the frame, windsock flapping the same way
s.frame_set(1); bpy.context.view_layer.update()
Mc = cam.matrix_world.to_3x3(); right = Mc @ Vector((1, 0, 0)); up = Mc @ Vector((0, 1, 0)); fwd = Mc @ Vector((0, 0, -1))
K.streaks('Wind', cam.location + fwd * 12.0 + up * 1.0, right, up, fwd, FRAMES, n=24, span=(14.0, 16.0), depth=(-5.0, 6.0), speed=1.4)
ws = K.windsock('Sock', (P.x + 4.0, P.y + 21.0, 0), 4, rot_z=math.degrees(math.atan2(right.y, right.x)))
K.sock_flap(ws, FRAMES, amp=12, period=6, droop=3)
# taxiway clutter: an orange cone, plus one blown over and rolling along with the wind
LP.cyl('Cone0', 0.2, 0.03, 0.55, (P.x - 3.0, P.y + 16.5, 0.275), LP.mat('Cone', W.ORANGE, floor=0.4), seg=6)
cone = LP.cyl('Cone1', 0.2, 0.03, 0.55, (0, 0, 0), LP.mat('Cone', W.ORANGE, floor=0.4), seg=6)
for f in (1, FRAMES):
    a = (f - 1) / (FRAMES - 1)
    cone.location = Vector((P.x - 5.5, P.y + 13.0, 0.2)) + Vector((right.x, right.y, 0)) * 3.0 * a
    cone.rotation_euler = (rad(90), rad(900 * a), math.atan2(right.y, right.x) + rad(90))
    cone.keyframe_insert('location', frame=f); cone.keyframe_insert('rotation_euler', frame=f)
LP.LINEAR.add('Cone1')

# ---- light: soft warm fill on the wing from the camera side
LP.area('WingFill', Vector((P.x - 10, P.y + 8, 9)), Vector((P.x - 1, P.y + 9, 2.5)), energy=2500, rgb=(1.0, 0.92, 0.8), size=8)

if os.environ.get('Q4REPORT'):
    K.report(cam, {'tip': lambda: tip_at(s.frame_current), 'nose': P + Vector((14, 0, 0)), 'tail': P + Vector((-12, 0, 4)), 'root': P + Vector((0, 2, -0.9)),
                   'aup': lambda: A_up.matrix_world.translation - CR * 1.75, 'adn': lambda: A_dn.matrix_world.translation - CR * 1.75,
                   'sock': ws[0].matrix_world.translation}, [1, 7, 13, 20, 26, FRAMES])

LP.finish()
for fc in LP.fcurves(wing):                       # keep the flex silky (no clamped flats between keys)
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO'
    fc.update()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
