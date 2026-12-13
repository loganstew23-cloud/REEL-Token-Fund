"""SHOT 01 (0.00-4.34 s): Your geeked neighbor Mervin jacks his house up onto 40 giant rubber balls.
Day. Mervin (red-eyed, giggly) pumps a giant red car jack: the house rises in steps; the 40 red balls boing into place
underneath row by row; the goose rolls the last ball in; the house drops onto the balls with a jelly bounce.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 52; KEYF = dict(a=1, b=26, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'day')
st = W.street()
M = W.MERVIN_HOUSE; H = st['mervin']; fl = H['float']; balls = H['balls']
T.anim_setup(FRAMES)

# ---- the house: down on the lawn, jacked up in 4 pumps, held high while balls pop in, dropped onto the balls with a bounce
PUMPS = [5, 10, 15, 20]
zk = [(1, 0.0), (4, 0.0)]
for i, f in enumerate(PUMPS):
    z = 1.32 * (i + 1) / 4
    zk += [(f + 1, z + 0.06), (f + 3, z)]
zk += [(38, 1.32), (41, 1.36), (43, 0.98), (45, 1.18), (47, 1.07), (49, 1.12), (FRAMES, 1.1)]
for f, z in zk:
    fl.location.z = z; fl.keyframe_insert('location', frame=f)
for f, a in [(1, 0), (20, 0), (21, 1.5), (23, -1), (25, 0), (42, 0), (43, -2.2), (45, 1.6), (47, -0.9), (49, 0.4), (FRAMES, 0)]:
    fl.rotation_euler = (0, rad(a), 0); fl.keyframe_insert('rotation_euler', frame=f)

# ---- balls: invisible until their row boings in (scale 0 -> 1.25 -> 0.92 -> 1), back rows first; the last one is rolled in by the goose
LAST = 3
rows = sorted([k for k in range(40) if k != LAST], key=lambda k: -balls[k].location.y)
for n, k in enumerate(rows):
    b = balls[k]; f0 = 22 + int(n * 14 / 39)
    for f, sc in ((1, 0.001), (f0, 0.001), (f0 + 1, 1.25), (f0 + 2, 0.9), (f0 + 3, 1.0)):
        b.scale = (sc, sc, sc * 0.92); b.keyframe_insert('scale', frame=f)
    for f, sc in ((42, 1.0), (43, 1.0), (44, 0.0), (46, 1.0)):     # squash under the drop
        z = 0.92 * (1 - 0.18 * (1 - sc)) if f in (43, 44, 46) else 0.92
        b.scale = (1 + 0.1 * (1 - sc), 1 + 0.1 * (1 - sc), z if f != 43 else 0.75); b.keyframe_insert('scale', frame=f)
last = balls[LAST]; home = last.location.copy(); start = home + Vector((0.9, -3.4, 0)); DIR = (home - start).normalized()
for f, t in ((1, 0.0), (26, 0.0), (40, 1.0), (FRAMES, 1.0)):
    p = start.lerp(home, t); last.location = p; last.keyframe_insert('location', frame=f)
    last.rotation_euler = (rad((1 - t) * 480), rad(-(1 - t) * 220), 0); last.keyframe_insert('rotation_euler', frame=f)
for st_ in H['steps']:
    for f, sc in ((1, 0.001), (46, 0.001), (47, 1.15), (49, 1.0)):
        st_.scale = (sc, sc, sc); st_.keyframe_insert('scale', frame=f)

# ---- giant red car jack at the front-left corner, its pad under the house corner; handle pumped by Mervin
JX, JY = M['x'] - 2.75, -3.35
Rj = LP.mat('JackRed', '#c8302a', LP.pix_noise('jk', 8, 0.85, 1.0), 2.0, rough=0.45, spec=0.5); Stl = LP.mat('NeedleSteel', '#c9ced6', metal=0.6, rough=0.3)
LP.box('JackBase', (1.2, 0.8, 0.2), (JX, JY, 0.1), Rj)
pad = LP.empty('JackPad', (JX + 0.3, JY + 0.55, 0.2))
LP.cyl('JackScrew', 0.09, 0.09, 1.6, (0, 0, -0.8), Stl, seg=6, parent=pad)
LP.box('JackPadTop', (0.7, 0.7, 0.12), (0, 0, 0.06), Rj, pad)
for f, z in zk:
    pad.location.z = 0.2 + z * 0.92; pad.keyframe_insert('location', frame=f)
piv = LP.empty('JackHandleP', (JX - 0.45, JY - 0.15, 0.28))
LP.cyl('JackHandle', 0.045, 0.045, 1.9, (0, 0, 0.95), Stl, seg=5, parent=piv)
LP.ball('JackGrip', 0.09, (0, 0, 1.9), LP.flat_black(), piv, seg=6, ring=4)

# ---- Mervin: geeked and floaty, pumps the handle (down on each pump), giggles, then watches the house drop, slow grin
mv = W.mervin(); MF = Vector((JX - 1.35, JY - 0.75, 0)); ROT = -25
def P(f, lean=0, nod=0, turn=0, tilt=0, arms=None, expr='smile', bob=0.0, eyes=None):
    mv.place(MF, ROT); mv.bob(bob); mv.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms, legs={'L': (4, 8, 6), 'R': (-4, 8, 6)})
    mv.expr(expr, eyes=eyes); mv.key(f)
up = {'L': (95, 60, 15, 0), 'R': (20, 25, 30, 0)}; dn = {'L': (45, 45, 10, 0), 'R': (15, 25, 30, 0)}
P(1, lean=-6, nod=2, arms=dn, tilt=4, expr='smile')
for f in PUMPS:
    P(f - 2, lean=6, nod=8, arms=up, tilt=7, bob=0.03)
    P(f, lean=-10, nod=-4, arms=dn, tilt=-3, bob=-0.06, expr='open')
P(24, lean=2, nod=10, turn=-10, tilt=8, arms={'L': (35, 25, 30, 0), 'R': (30, 25, 30, 0)}, expr='smile')
for i, f in enumerate((27, 30, 33, 36)):       # giggle: shoulders bounce, head tilts, eyes squeeze
    P(f, lean=-4 if i % 2 else 3, nod=12, turn=-14, tilt=12 if i % 2 else 4, bob=0.03 if i % 2 else -0.02,
      arms={'L': (40, 25, 50, 0), 'R': (35, 25, 50, 0)}, expr='laugh' if i % 2 else 'smile')
P(42, lean=4, nod=-6, turn=-22, tilt=6, arms={'L': (60, 40, 20, 0), 'R': (55, 40, 20, 0)}, expr='wide')
P(46, lean=-6, nod=-2, turn=-20, tilt=-4, arms={'L': (150, 50, 10, 0), 'R': (150, 50, 10, 0)}, expr='smile', bob=0.05)
P(FRAMES, lean=-3, nod=4, turn=-16, tilt=8, arms={'L': (140, 55, 20, 0), 'R': (145, 50, 20, 0)}, expr='smile')
# handle follows Mervin's left mitten while he pumps (f1-24), then drops and rests on the jack
fc = bpy.context.scene.fcurves if False else None
for f in [1, 3] + [x for p in PUMPS for x in (p - 2, p)] + [22]:
    s.frame_set(f); bpy.context.view_layer.update()
    hand = mv.arm['L'][2].matrix_world.translation; d = hand - piv.location
    piv.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); piv.scale = (1, 1, d.length / 1.9)
    piv.keyframe_insert('rotation_euler', frame=f); piv.keyframe_insert('scale', frame=f)
piv.rotation_euler = (rad(-62), 0, rad(-60)); piv.scale = (1, 1, 1)
for f in (25, FRAMES): piv.keyframe_insert('rotation_euler', frame=f); piv.keyframe_insert('scale', frame=f)
for i, f in enumerate((1, 5, 10, 15, 20, 27, 30, 33, 36, 43, 46, FRAMES)):
    W.duck_wobble(mv, f, amp=(1.0 if i % 2 else -1.0) * (1.5 if f in (43, 46) else 0.8), phase=i * 0.9)

# ---- goose rolls the last ball in with its beak, then honks at the drop
g = W.goose()
for f, t, kw in ((1, 0.0, dict(neck=-10, head=10)), (26, 0.0, dict(neck=-30, head=20, lean=20)), (30, 0.28, dict(neck=-35, head=25, lean=25, step=1)),
                 (34, 0.57, dict(neck=-30, head=20, lean=22, step=-1)), (38, 0.86, dict(neck=-34, head=24, lean=25, step=1)), (40, 1.0, dict(neck=-20, head=10)),
                 (44, 1.0, dict(neck=20, head=-15, wings=70, beak=35, lean=-6)), (48, 1.0, dict(neck=10, head=-5, wings=10, beak=5)), (FRAMES, 1.0, dict(neck=12, head=-8))):
    p = start.lerp(home, t) - DIR * 0.95 + Vector((0, 0, -home.z)); g.place(p, math.degrees(math.atan2(DIR.x, -DIR.y))); g.pose(**kw); g.key(f)

# ---- the 40 sign on the lawn
post = LP.box('SignPost', (0.1, 0.1, 1.2), (M['x'] + 0.9, -5.3, 0.6), LP.mat('Crate', '#a8784a', LP.pix_planks('crt', 8, 4), 1.0))
brd = LP.box('SignBoard', (0.9, 0.06, 0.6), (0, -0.06, 0.45), LP.mat('SignWhite', '#f1ead6', floor=0.4), post, rot=(0, 0, rad(15)))
LP.number('SignNum', '40', 0.42, (0, -0.04, 0), LP.mat('NumRed', '#c8302a', floor=0.4), brd)

# ---- light: warm key on Mervin's face + soft fill
LP.area('FaceKey', MF + Vector((-3.0, -4.5, 3.0)), MF + Vector((0, 0, 2.2)), energy=380, rgb=(1.0, 0.86, 0.66), size=3)

# ---- camera: low on the grass close to Mervin and the jack, rising and pulling back to the whole house on its balls
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
LP.cam_key(cam, 1, MF + Vector((-0.6, -3.3, 0.45)), MF + Vector((0.9, 0.6, 1.75)), lens=22)
LP.cam_key(cam, 24, MF + Vector((-0.2, -6.4, 0.9)), MF + Vector((1.8, 1.6, 2.4)), lens=22)
LP.cam_key(cam, FRAMES, Vector((M['x'] - 4.2, -13.6, 1.9)), Vector((M['x'] - 0.8, -1.0, 4.0)), lens=24)
import prev_k1 as K1
K1.fix_gables()
for o in bpy.data.objects:                      # clear the foreground: street lamp 0 and the leaf pile at Mervin's feet
    if o.name.startswith('lamp0') or o.name.startswith('MailMervin') or o.name == 'LeafPile2': o.hide_render = True

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
