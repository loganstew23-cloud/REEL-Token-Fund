"""SHOT 11 (37.61-42.53 s): You see, a dripping tap keeps water moving and lets pressure escape, so the pipe won't burst.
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
FRAMES = 59; KEYF = dict(a=1, b=30, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
mk = W.mervin_kitchen()
import kit_q2 as K2; K2.kitchen_fix(mk)   # visible basin, 4 m walls, lamp on cord: matches shot 5
O = mk['origin']
T.anim_setup(FRAMES)
TX = [O.x + x for x in (-1.2, -0.4, 0.4, 1.2)]

# ---- cut-open cabinet + pipe under the sink: supply from the floor, manifold, one riser up to each tap
K.cutaway_counter(O)
Cu = LP.mat('Copper', '#c8763a', metal=0.55, rough=0.35); IN = LP.mat('PipeInside', '#1d2a3a', floor=0.3)
PY, PZ, R = 2.3, 0.5, 0.06
XS = O.x - 1.45
lanes = [((XS, PY, 0.05), (XS, PY, PZ)), ((XS, PY, PZ), (TX[-1], PY, PZ))] + [((x, PY, PZ), (x, PY, 0.92)) for x in TX]
for i, (a, b) in enumerate(lanes):
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    K.half_pipe(f'CutPipe{i}', a - d * (R if i else 0), b + d * (R * 0.6 if i == 1 else 0), R, Cu, IN)
LP.cyl('PipeFloorFlange', 0.1, 0.1, 0.03, (XS, PY, 0.095), Cu, seg=8)
flow = K.Flow('Flow', lanes, spacing=0.15, size=0.05, speed=0.03)
flow.key(FRAMES)

# ---- drips: slow, steady, staggered (a plink each); a tiny pressure puff escapes at each let-go
Mist = LP.mat('PressurePuff', '#e8f4ff', floor=0.85)
for i, (dr, x) in enumerate(zip(mk['drips'], TX)):
    pf = LP.ball(f'Puff{i}', 0.045, dr.location, Mist, ico=True); pf.scale = (0.01,) * 3
    K.drip_cycle(dr, 1, FRAMES, period=14, offset=i * 3.5, fall=0.15, puff=(pf, dr.location.copy() + Vector((0, -0.02, 0.06))))
    # handles stay turned a quarter (opened in shot 5)
    mk['taps'][i].rotation_euler = (0, 0, rad(-25))

# ---- the goose asleep on the counter beside tap 4
g = W.goose()
K.goose_asleep(g, Vector((O.x + 1.85, 2.05, 0.98)), 35, FRAMES)

# ---- camera: slow orbit around the dripping taps, then slide down to the cut-open pipe
C = Vector((O.x - 0.35, 2.12, 1.15))
cam = LP.camera(C + Vector((-1.6, -2.0, 0.6)), C, 22)
for f in range(1, FRAMES + 1, 2):
    if f <= 31:
        u = T.ease((f - 1) / 30); a = rad(-56 + 16 * u); Rr = 2.9 - 0.2 * u
        loc = C + Vector((Rr * math.sin(a), -Rr * math.cos(a), 0.3 + 0.06 * u)); look = C + Vector((0.05, 0, 0.0 - 0.05 * u))
    else:
        u = T.ease((f - 31) / 22)
        a = rad(-40); loc0 = C + Vector((2.7 * math.sin(a), -2.7 * math.cos(a), 0.36)); look0 = C + Vector((0.05, 0, -0.05))
        loc1 = Vector((O.x - 2.25, -0.95, 1.3)); look1 = Vector((O.x - 0.05, 2.25, 0.8))
        loc = loc0.lerp(loc1, u) + Vector((0.08 * max(0, (f - 53) / 6), 0, 0)); look = look0.lerp(look1, u)
    LP.cam_key(cam, f, loc, look, lens=20 + 4 * (T.ease((f - 31) / 22) if f > 31 else 0))
LP.cam_key(cam, FRAMES, Vector((O.x - 2.17, -0.95, 1.3)), Vector((O.x - 0.02, 2.25, 0.8)), lens=24)

LP.finish()

if mode == 'proj':
    K.report(cam, dict(tap1=Vector((TX[0], 2.3, 1.3)), tap4=Vector((TX[3], 2.3, 1.3)), goose=g.root.location.copy() + Vector((0, 0, 0.4)),
                       manL=Vector((XS, PY, PZ)), manR=Vector((TX[3], PY, PZ))), [1, 15, 30, 40, 50, FRAMES])
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
