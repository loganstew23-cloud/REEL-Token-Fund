"""SHOT 12 (43.72-47.56 s): So the plane leaves for Hawaii, carrying only Mervin's goose in your window seat.
The payoff, two beats in one move. Beat 1 (f1-19): outside the terminal, close on the glass: you and Mervin press your
faces flat to the window (Mervin's huge nose squashed, hands splayed, greasy prints), Mervin still hugging the trash can
with one arm and one leg; your eyes follow the plane rolling away. Whip (f19-27): the camera spins round after the plane
and catches up with one oversized window. Beat 2 (f27-57): close on that window as the plane (rolling +X, left -> right)
flaps its wings and lifts off: the goose sits in your window seat in tiny pink sunglasses and a flower lei, waving a wing.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, lowpoly as LP
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 57; KEYF = dict(a=1, b=40, c=FRAMES)
rad = math.radians

s = W.setup_inside(spp, pct)
gt = W.gate(); K.plane_clear(gt)
T.anim_setup(FRAMES)
G = W.GATE; plane = gt['plane']; P0 = plane.root.location.copy(); YB = gt['window_y']

# ================================================================ the plane: oversized window seat, goose, take-off
bw = K.big_window(plane, k=2, w=0.95, h=1.25, zc=0.55)
cab = bw['cabin']
gs = W.goose(); gs.root.parent = cab; gs.root.scale = (1.05, 1.05, 1.05)
K.goose_shades(gs); K.goose_lei(gs)
# fill light on the hull around the window (rides with the plane)
fill = LP.area('WinFill', (0, 0, 0), (0, 1, 0), energy=110, rgb=(1.0, 0.9, 0.78), size=2.5)
fill.parent = plane.root; fill.location = bw['centre'] + Vector((0.6, -3.2, 1.2)); T.aim(fill, plane.root.matrix_world @ bw['centre'])
fill.rotation_euler = (Vector(bw['centre']) - fill.location).to_track_quat('-Z', 'Y').to_euler()

def plane_at(f):
    x = P0.x + 0.011 * (f - 1) ** 2
    z = P0.z + (0.034 * (f - 38) ** 2 if f > 38 else 0.0)
    pitch = 0.0 if f <= 36 else min(10.0, (f - 36) * 1.0)
    return Vector((x, P0.y, z)), pitch
for f in list(range(1, FRAMES + 1, 2)) + [FRAMES]:
    p, pitch = plane_at(f)
    K.key_tf(plane.root, f, loc=p, rot=(0, rad(-pitch), 0))
# the plane flaps its wings like a bird to get up (the title gag), gentle at first
for i, f in enumerate(list(range(1, FRAMES + 1, 3)) + [FRAMES]):
    amp = 4 if f < 24 else 22
    K.bend_up(plane, f, amp * (1 if i % 2 else -0.6))

# goose: settled in the seat, turns to the window, waves one wing (honks), lei bounces
GL = Vector((0.05, -0.12, -0.66))
for f in range(1, FRAMES + 1, 2):
    gs.place(GL, -8 if f < 30 else -14)
    k = (f // 2) % 2
    gs.pose(neck=8 + 6 * k, head=-6 - 4 * k, turn=-12, beak=(30 if k and f > 30 else 0), wings=10, lean=-4)
    w = gs.wing['L']; w.rotation_euler = (rad(-30 if k else 25), rad(-145), rad(0))      # waving wing, high
    gs.key(f)

# ================================================================ beat 1: you and Mervin squashed on the glass
X0 = 297.25; X1 = 300.0
pane = K.glass_pane('Q4Pane', X0 + 0.06, X1 - 0.06, YB, 0.5, 3.55)
can = gt['can']; can.location = (X1 - 0.5, YB - 0.42, 0); can.rotation_euler = (0, 0, rad(20))
mv = W.mervin(); yo = W.you()
nose = bpy.data.objects['Mervin_noseR']; noset = bpy.data.objects['Mervin_nosetip']
GY = YB - 0.012                                 # inner face of the glass

def press(c, f, x, front_obj, lean, arms, legs, expr, eyes, look, head_sc, nod=0, turn=0, tilt=0, extra=None):
    """Place c facing the glass (+Y) and slide it so front_obj (nose tip / head) just touches the glass."""
    c.place(Vector((x, GY - 0.6, 0)), 180); c.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms, legs=legs)
    c.head.scale = head_sc
    if extra: extra(f)
    c.expr(expr, eyes=eyes); c.look_at(*look); c.key(f); c.head.keyframe_insert('scale', frame=f)
    s.frame_set(f); bpy.context.view_layer.update()
    tip = front_obj.matrix_world.translation.y + (0.05 if front_obj == noset else c.head_r * 0.95)
    c.root.location.y += GY - tip; c.root.keyframe_insert('location', frame=f)

HUG = lambda arm_fwd: {'L': (arm_fwd, 22, 30, 0), 'R': (35, 55, 85, 0)}         # left hand up on the glass, right arm round the can
MLEG = {'L': (0, 3, 0), 'R': (25, 40, 70)}                                     # right leg hooked round the can
def nose_sq(f, k):
    nose.scale = (1.35, 1.35, k); nose.keyframe_insert('scale', frame=f)
for f, sq, ex, eyes, look, nod, tilt in ((1, 1.0, 'open', 'wide', (0.0, 0.1), -4, 0), (3, 0.42, 'yell', 'wide', (0.0, 0.1), -6, 4),
                                         (6, 0.5, 'yell', 'shut', (-0.3, 0.1), -6, -4), (9, 0.42, 'yell', 'wide', (-0.5, 0.15), -5, 4),
                                         (12, 0.48, 'open', 'wide', (-0.7, 0.2), -6, -3), (15, 0.42, 'yell', 'wide', (-0.85, 0.25), -6, 3),
                                         (19, 0.45, 'yell', 'wide', (-0.95, 0.3), -5, -2)):
    press(mv, f, X1 - 1.05, noset, -6, HUG(118 if f > 1 else 60), MLEG, ex, eyes, look, (1.08, 0.9, 1.0) if f > 1 else (1, 1, 1), nod=nod, tilt=tilt,
          extra=lambda ff, sq=sq: nose_sq(ff, sq))
for i, f in enumerate((1, 3, 6, 9, 12, 15, 19)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * 1.2, phase=i * 0.8)
YARMS = {'L': (92, 48, 35), 'R': (92, 48, 35)}
for f, ex, eyes, look in ((1, 'neutral', 'open', (0.0, 0.0)), (3, 'neutral', 'open', (0.0, 0.0)), (7, 'neutral', 'open', (-0.5, 0.1)),
                          (10, 'neutral', 'shut', (-0.6, 0.1)), (11, 'neutral', 'open', (-0.7, 0.15)), (15, 'line', 'open', (-0.85, 0.2)), (19, 'neutral', 'open', (-0.95, 0.25))):
    press(yo, f, X0 + 0.75, yo.head, -4, YARMS if f > 1 else {'L': (40, 10, 30), 'R': (40, 10, 30)}, {'L': (0, 4, 0), 'R': (0, 4, 0)}, ex, eyes, look,
          (1.14, 0.8, 1.0) if f > 1 else (1, 1, 1), nod=-4)
# greasy prints on the glass (outside view), appear as the faces and mittens hit it
for k, (x, z, sz) in enumerate(((X1 - 1.05, 1.98, (0.3, 0.22)), (X1 - 1.4, 2.35, (0.12, 0.14)), (X0 + 0.75, 1.32, (0.34, 0.26)),
                                (X0 + 0.45, 1.6, (0.1, 0.12)), (X0 + 1.05, 1.62, (0.1, 0.12)), (X1 - 0.75, 2.6, (0.09, 0.11)))):
    sm = K.smudge(f'Print{k}', (x, YB + 0.015, z), sz); K.key_vis(sm, 1, False); K.key_vis(sm, 4, True)

# ================================================================ camera
cam = LP.camera((0, 0, 0), (0, 0, 0), 22)
C1 = Vector((X0 + 0.55, YB + 2.7, 1.8)); L1 = Vector((X0 + 1.3, YB, 1.72))
LP.cam_key(cam, 1, C1 + Vector((-0.25, 0.25, 0.05)), L1, lens=22)
LP.cam_key(cam, 19, C1 + Vector((0.15, -0.25, -0.02)), L1 + Vector((0.1, 0, 0)), lens=23)
# window camera relative to the plane (rides along, pitches with it)
WOFF = Vector((-0.35, -2.2, 0.3)); WLOOK = Vector((0.0, 0.0, 0.08))
def win_cam(f):
    s.frame_set(f); bpy.context.view_layer.update(); M = plane.root.matrix_world
    c = bw['centre']; e = min(1.0, max(0.0, (f - 46) / 11)); e = e * e * (3 - 2 * e)
    off = WOFF.lerp(Vector((-0.6, -4.6, -1.0)), e); lk = WLOOK.lerp(Vector((0.0, 0.0, -0.7)), e)   # at the end: ease back so the ground drops away
    return M @ (c + off), M @ (c + lk)
# whip: yaw from looking -Y round through +X to +Y while flying out to the window
pA = cam.location.copy(); s.frame_set(19)
for f in range(20, 28):
    t = (f - 19) / 8; e = t * t * (3 - 2 * t)
    cw, lw = win_cam(f)
    pos = (C1 + Vector((0.15, -0.25, -0.02))).lerp(cw, e)
    yaw = rad(-90 + 180 * e)
    dirv = Vector((math.cos(yaw), math.sin(yaw), 0.0)); pitch = (lw - cw).normalized().z * e
    look = pos + dirv * 4.0 + Vector((0, 0, pitch * 4.0))
    if f == 27: look = lw
    LP.cam_key(cam, f, pos, look, lens=23 - e * 1.0)
for f in list(range(29, FRAMES + 1, 2)) + [FRAMES]:
    cw, lw = win_cam(f); LP.cam_key(cam, f, cw, lw, lens=22)

if os.environ.get('Q4REPORT'):
    K.report(cam, {'mvhead': lambda: mv.head.matrix_world.translation, 'yohead': lambda: yo.head.matrix_world.translation, 'can': lambda: can.matrix_world.translation + Vector((0, 0, 0.9)),
                   'goosehead': lambda: gs.head.matrix_world.translation, 'win': lambda: plane.root.matrix_world @ bw['centre']}, [1, 10, 19, 23, 27, 40, FRAMES])

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
