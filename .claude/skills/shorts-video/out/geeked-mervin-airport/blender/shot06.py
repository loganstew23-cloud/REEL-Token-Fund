"""SHOT 06 (20.96-23.57 s): Mervin giggles, too geeked to explain.
Security, day. Close three-quarter shot of Mervin's face from his left, grey bin still on his head as a helmet. A slow dopey
grin, then his red droopy eyes squeeze shut and he giggles silently: shoulders bouncing, head bobbing, duck tower wobbling
harder and harder until the top duck pops off and falls past the camera. He opens his eyes, raises a finger to explain...
forgets, and giggles again.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|dry|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K, gk2, gk3

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 31; KEYF = dict(a=1, b=17, c=FRAMES)
rad = math.radians
O = W.SEC
GIG0 = 4             # giggle starts
POP = 14             # top duck pops off
EXPLAIN = 24         # finger up, mouth open... nothing

s = W.setup_inside(spp, pct)
sec = W.security(); K.fix_arch(sec)
T.anim_setup(FRAMES)
W.luggage_tower('Lug', (O.x - 0.8, O.y + 6.8, 0), 10)
W.alarm_on(sec, 1, False)

mv = W.mervin(); bn = K.bin_helmet(mv)
MPOS = O + Vector((-1.0, 1.0, 0)); MRZ = -30
def MP(f, lean=0, nod=0, turn=-26, tilt=0, side=0, twist=0, arms=None, ex='smile', eyes=None, look=(0, 0), bob=0.0):
    mv.place(MPOS, MRZ); mv.bob(bob)
    mv.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, side=side, twist=twist, arms=arms, legs={'L': (3, 5, 5), 'R': (-3, 5, 5)})
    mv.expr(ex, eyes=eyes); mv.look_at(*look); mv.key(f)
HANG = {'L': (10, 10, 25), 'R': (10, 10, 25)}
MP(1, nod=4, turn=-12, arms=HANG, ex='neutral', look=(0.5, -0.2))
MP(3, nod=6, turn=-10, tilt=4, arms=HANG, ex='smile', look=(0.6, 0.1))                                    # slow dopey grin
for i, f in enumerate(range(GIG0, EXPLAIN - 1, 2)):                                                       # the giggle
    up = i % 2 == 0; k = min(1.0, 0.5 + i * 0.12)
    MP(f, lean=(-4 if up else 2) * k, side=(2.5 if up else -2) * k, twist=(3 if up else -1.5) * k, nod=(-6 if up else 4) * k + 4, turn=-8,
       tilt=(7 if up else -3) * k, bob=(0.035 if up else -0.02) * k,
       arms={'L': (22 if up else 14, 14, 45 if up else 30), 'R': (20 if up else 12, 14, 40 if up else 28)},
       ex='laugh' if (up and i % 4 == 2) else 'smile', eyes='shut')
MP(EXPLAIN - 1, nod=-6, turn=-10, tilt=-4, arms=HANG, ex='neutral', look=(0.4, 0.9))                    # eyes open: where did the duck go
MP(EXPLAIN + 1, lean=-4, nod=-2, turn=-4, tilt=6, arms={'L': (95, 10, 70, 0), 'R': (10, 10, 25)}, ex='open', look=(0.7, 0.3))   # finger up to explain
MP(EXPLAIN + 3, lean=-4, nod=0, turn=-4, tilt=8, arms={'L': (100, 10, 75, 0), 'R': (10, 10, 25)}, ex='neutral', look=(0.2, 0.6))  # ...
MP(EXPLAIN + 5, lean=6, nod=10, turn=-6, tilt=14, side=4, arms={'L': (25, 15, 50), 'R': (22, 15, 45)}, ex='laugh', eyes='shut', bob=0.03)
MP(FRAMES, lean=-2, nod=4, turn=-8, tilt=4, side=-3, arms={'L': (18, 14, 35), 'R': (16, 14, 30)}, ex='smile', eyes='shut', bob=-0.01)

# duck tower: wobble grows with the giggle; the bin rattles
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    amp = 0.6 if f < GIG0 else (min(2.4, 0.9 + (f - GIG0) * 0.12) if f < EXPLAIN else 1.0)
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * amp, phase=i * 0.9)
for i, f in enumerate(range(1, FRAMES + 1, 2)):
    j = 0 if f < GIG0 else (1 if i % 2 else -1)
    bn.rotation_euler = (rad(-6 + 3 * j), rad(8 + 5 * j), rad(2 * j)); bn.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- camera: close three-quarter from his left, drifting in
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
head0 = mv.head.matrix_world.translation.copy()
Mr = mv.root.matrix_world.to_3x3()
def loc(x, y, z): return head0 + Mr @ Vector((x, y, z))          # Mervin space: +x his left, -y his front
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
CAMK = [(1, (1.0, -1.05, 0.34), 24), (POP, (0.92, -0.95, 0.32), 25), (FRAMES, (0.85, -0.88, 0.3), 25)]
def cam_at(f):
    for (fa, a, la), (fb, b, lb) in zip(CAMK, CAMK[1:]):
        if fa <= f <= fb:
            t = (f - fa) / (fb - fa); return Vector(a).lerp(Vector(b), t), la + (lb - la) * t
for f in list(range(1, FRAMES + 1, 3)) + [FRAMES]:          # follow the bobbing head (damped) so the face stays framed
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    hd = mv.head.matrix_world.translation
    tgt = head0.lerp(hd, 0.7) + Mr @ Vector((0.0, -0.17, 0.27))
    off, lens = cam_at(f)
    LP.cam_key(cam, f, head0.lerp(hd, 0.5) + Mr @ off, tgt, lens=lens)
gk3.shake(cam, FRAMES, lambda f: (0.004, 0.25) if GIG0 <= f < EXPLAIN else (0.0, 0.0), seed=6, every=2)

# ---------------------------------------------------------------- the top duck pops off and falls past the camera
top = mv.ducks[-1]
bpy.context.scene.frame_set(POP); bpy.context.view_layer.update()
M0 = top.matrix_world.copy()
fd = LP.duck('FallDuck', 0.19, None, (0, 0, 0), 0)
p0 = M0.translation.copy()
bpy.context.scene.frame_set(POP + 6); bpy.context.view_layer.update()
cp = cam.matrix_world.translation.copy(); cq = cam.matrix_world.to_3x3()
p_end = cp + cq @ Vector((-0.12, -0.32, -0.35))                 # just below-left of the lens, in front of it
_c = cp + cq @ Vector((-0.2, 0.06, -0.8))                       # frame centre, just in front of the camera
p_mid = _c * 2 - (p0 + p_end) * 0.5                            # bezier control so the fall passes _c at t = 0.5
for f in range(1, FRAMES + 1):
    if f < POP:
        t = None
    else:
        t = min(1.0, (f - POP) / 6.0)
    if t is None:
        fd.matrix_world = M0; fd.scale = (0.001, 0.001, 0.001)
    else:
        a = p0.lerp(p_mid, t); b = p_mid.lerp(p_end, t); fd.location = a.lerp(b, t)
        fd.rotation_euler = (rad(-260 * t), rad(140 * t), rad(30 + 200 * t)); fd.scale = (1, 1, 1) if f < POP + 7 else (0.001, 0.001, 0.001)
    fd.keyframe_insert('location', frame=f); fd.keyframe_insert('rotation_euler', frame=f); fd.keyframe_insert('scale', frame=f)
for f, sc in ((1, 1.0), (POP - 1, 1.0), (POP, 0.001), (FRAMES, 0.001)):
    top.scale = (sc, sc, sc); top.keyframe_insert('scale', frame=f)
LP.LINEAR.add('FallDuck')

# ---------------------------------------------------------------- face light
LP.area('Q2_face6', loc(1.6, -1.8, 0.9), loc(0, 0, 0.1), energy=110, rgb=(1.0, 0.86, 0.68), size=2)
LP.area('Q2_rim6', loc(-1.4, 1.2, 1.0), loc(0, 0, 0.2), energy=160, rgb=(0.7, 0.85, 1.0), size=2)

LP.finish()
for fc in LP.fcurves(fd):                       # the fall: constant per-frame keys, no easing overshoot
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
gk2.screen(cam, [('head', lambda: mv.head.matrix_world.translation), ('eyeL', lambda: mv.eyes['L'].matrix_world.translation),
                 ('bin', lambda: bn.matrix_world.translation), ('duck', lambda: fd.matrix_world.translation)], [1, POP, POP + 3, POP + 6, FRAMES], s)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'dry':
    pass
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
