"""SHOT 05 (16.13-20.57 s): Mervin just winks, and his goose turns all 4 kitchen taps to a slow drip.
Mervin's kitchen at night. Camera starts close on Mervin's face (he leans into frame, one slow exaggerated wink at camera),
then slides left to right along the counter: the goose waddles along the counter and twists tap handles 1, 2, 3, 4 in
order with its beak; a slow drip starts from each tap into the sink and keeps dripping.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 53; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
k = W.mervin_kitchen(); K.kitchen_fix(k)
O = k['origin']; TAPX = [O.x + x for x in (-1.2, -0.4, 0.4, 1.2)]
SINK_Z = 1.0215                       # top of the (fixed) sink basin
T.anim_setup(FRAMES)

# ---------------------------------------------------------------------------------------------- Mervin: lean in + slow wink
mv = W.mervin()
MF = Vector((O.x - 2.05, 0.75, 0.0))
def MP(f, lean=0, side=0, nod=0, turn=0, tilt=0, expr='smile', wink=None, look=(0, 0), arms=None):
    mv.place(MF, 16); mv.pose(lean=lean, side=side, nod=nod, turn=turn, tilt=tilt,
                               arms=arms or {'L': (8, 10, 30), 'R': (8, 10, 30)}, legs={'L': (0, 4, 0), 'R': (0, 4, 0)})
    mv.expr(expr, wink=wink); mv.look_at(*look); mv.key(f)
MP(1, lean=-4, side=-14, turn=-10, tilt=-8, expr='neutral', look=(0.6, 0))         # leaning out of frame left
MP(3, lean=-8, side=-18, turn=-12, tilt=-10, expr='neutral', look=(0.6, 0))        # anticipation
MP(6, lean=-14, side=5, turn=4, tilt=6, nod=-4, expr='smile', look=(0, 0))          # leans in, overshoot
MP(8, lean=-12, side=2, turn=-6, tilt=2, nod=-2, expr='smile')
MP(10, lean=-13, side=3, turn=-10, tilt=8, nod=-6, expr='smile', wink='L')            # slow, exaggerated wink: head tips into it
MP(15, lean=-14, side=3, turn=-12, tilt=10, nod=-8, expr='smile', wink='L', look=(-0.3, 0))
MP(17, lean=-12, side=2, turn=2, tilt=3, nod=-3, expr='smile', look=(0.4, 0))
MP(22, lean=-10, side=0, turn=20, tilt=2, nod=-2, expr='smile', look=(0.8, 0))       # glances right at the goose
MP(FRAMES, lean=-8, side=0, turn=22, tilt=0, nod=-2, expr='smile', look=(0.8, 0))
for i, f in enumerate((1, 3, 6, 8, 10, 15, 17, 22, 30, 40, FRAMES)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * (1.4 if f in (6, 8) else 0.6), phase=i * 0.8)

# ---------------------------------------------------------------------------------------------- goose: waddle + twist taps
g = W.goose()
GZ = SINK_Z - 0.004
def gz(x): return GZ if O.x - 1.65 < x < O.x + 1.65 else 0.98      # sink slab vs. counter top
def GK(f, x, y=None, rz=90, roll=0.0, **kw):
    y = GY if y is None else y
    g.place(Vector((x, y, gz(x))), rz); g.pose(**kw); g.body.rotation_euler[1] = rad(roll); g.key(f)

def twist_tap(i, ang):
    hv = k['taps'][i]; hv.rotation_euler.z = rad(ang); bpy.context.view_layer.update()
    return hv.matrix_world @ Vector((-0.09, -0.035, 0.02))

def waddle(f0, f1, x0, x1, roll=8):
    n = max(1, round((f1 - f0) / 2))
    for j in range(n + 1):
        f = round(f0 + (f1 - f0) * j / n); ph = 0 if j in (0, n) else (1 if j % 2 else -1)
        GK(f, x0 + (x1 - x0) * j / n, rz=90, neck=8, head=-6, step=22 * ph, roll=roll * ph, lean=4)

GR, TW, GX = 160, 35, -0.36             # goose body angle at a tap (faces the wall, a bit towards the tap), handle twist, x offset
TAP_F = [15, 24, 33, 42]               # frame the beak grabs each handle (twist 2 frames later)
GY = 1.78                              # walking line along the sink (clear of the spouts at y >= 2.02)
x_prev = O.x - 3.0                     # comes in along the counter from the left
GK(1, x_prev + 0.3, neck=10, head=-5)
waddle(2, TAP_F[0] - 3, x_prev + 0.3, TAPX[0] + GX)
for i, (tx, f) in enumerate(zip(TAPX, TAP_F)):
    gx = tx + GX
    for j in range(4): twist_tap(j, 0 if j >= i else TW)          # earlier taps stay open
    # turn to the tap + reach (anticipation: neck up), grab, twist + yank back, let go
    GK(f - 2, gx, rz=GR - 30, neck=25, head=-20, beak=25, lean=-6)
    g.place(Vector((gx, GY, gz(gx))), GR); kw, e = K.goose_reach(g, twist_tap(i, 0), {'beak': 10}, turn_rng=(-45, 45))
    GK(f, gx, rz=GR, **kw)
    k['taps'][i].rotation_euler.z = 0; k['taps'][i].keyframe_insert('rotation_euler', frame=f)
    g.place(Vector((gx, GY, gz(gx))), GR); kw2, e2 = K.goose_reach(g, twist_tap(i, TW), {'beak': 4}, turn_rng=(-45, 45))
    GK(f + 2, gx, rz=GR, **kw2)
    k['taps'][i].rotation_euler.z = rad(TW + 7); k['taps'][i].keyframe_insert('rotation_euler', frame=f + 2)    # twist (overshoot)
    k['taps'][i].rotation_euler.z = rad(TW); k['taps'][i].keyframe_insert('rotation_euler', frame=f + 3)
    GK(f + 3, gx, rz=GR - 40, neck=25, head=-20, beak=30, lean=-6, wings=25)        # lets go, little honk + wing flick
    print(f'tap {i + 1}: grab err {e:.3f} twist err {e2:.3f}  {kw}')
    if i < 3:
        waddle(f + 4, TAP_F[i + 1] - 3, gx, TAPX[i + 1] + GX)
    else:
        GK(f + 6, gx, rz=110, neck=18, head=-10, beak=0, wings=0)
        GK(FRAMES, gx + 0.05, rz=100, neck=20, head=-12, beak=0)
for j in range(4): k['taps'][j].rotation_euler.z = 0
for j, f in enumerate(TAP_F):
    k['taps'][j].rotation_euler.z = 0; k['taps'][j].keyframe_insert('rotation_euler', frame=1)

# ---------------------------------------------------------------------------------------------- slow drips, repeating
for i, (tx, f) in enumerate(zip(TAPX, TAP_F)):
    d = k['drips'][i]
    K.drip_cycle(f'Drip{i + 1}', d, d.location.copy(), SINK_Z, f + 4, FRAMES, period=8 + (i % 2), seed=i)

# ---------------------------------------------------------------------------------------------- camera: face close-up -> slide right
face = MF + Vector((0.12, 0.0, 2.1))
C0 = face + Vector((0.1, -1.3, -0.1)); L0 = face + Vector((-0.02, 0, 0.12))
C1 = face + Vector((0.2, -1.35, -0.1)); L1 = face + Vector((0.08, 0, 0.1))
cam = LP.camera(C0, L0, 30)
LP.cam_key(cam, 1, C0, L0, lens=30)
LP.cam_key(cam, 12, C1, L1, lens=30)
# slide right along the counter, looking a little back to the left so the goose reads in profile at each tap
for f, x in ((20, TAPX[0]), (29, TAPX[1]), (38, TAPX[2]), (46, TAPX[3])):
    LP.cam_key(cam, f, Vector((x + 0.8, 0.2, 2.05)), Vector((x - 0.35, 2.05, 1.42)), lens=23)
LP.cam_key(cam, FRAMES, Vector((TAPX[3] + 1.05, -0.05, 2.15)), Vector((TAPX[2] - 0.2, 2.05, 1.25)), lens=24)   # ease back: all 4 dripping

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
