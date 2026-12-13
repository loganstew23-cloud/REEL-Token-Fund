"""SHOT 11 (39.83-44.28 s): You see, rubber bearings let the ground shake, so the house above barely moves.
Cut-away diagram at night: the ground in front of Mervin's house is cut open (grass, topsoil, clay, rock, a buried bone,
worms) and a big yellow double arrow in the soil shows the shake. The 40 red balls pop once ('rubber bearings'), then the
ground, the street lamp, the trees and the 3 raccoons in the ball gaps shake hard left-right; the balls roll and squash
under the house, soaking it up, while the house barely moves: the cut-open front wall shows a lamp hanging perfectly
straight and a glass of water without a ripple. Two elephants bounce past behind. Camera locked side-on, slow push in.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame>|proj [pct] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector
import toolkit as T, lowpoly as LP
import kit_q4 as K
import prev_k1 as K1
import kit_q3 as K3        # fix_elephant: saddle cloth + numbers on it (matches shot 9)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 53; KEYF = dict(a=1, b=27, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
T.anim_setup(FRAMES)
M = W.MERVIN_HOUSE; HX = M['x']
H = W.mervin_house(lit=True)
fl = H['float']; balls = H['balls']; root = H['root']

# ---- cut-away: big opening in the lower-left of the front wall, with a little room inside
HOLE = (-2.75, -0.8, 0.35, 3.25)
K1.holed_walls('MervinHouse', M['w'], M['d'], M['h'], HOLE, skew=M['skew'])
for n in ('MervinWin0',):
    K.hide(n)
Wp = LP.mat('LRWallP', '#7b4aa6', LP.pix_stripes('lrwp', '#7f4eaa', '#6a3c92', 8, 0, 2), 2.0)
Flr = LP.mat('LRFloor', '#8a5a34', LP.pix_planks('lrf', 16, 4), 1.2)
LP.box('CutFloor', (5.7, 5.7, 0.1), (0, 0, 0.3), Flr, root)
LP.box('CutCeil', (5.7, 5.7, 0.12), (0, 0, 3.32), LP.mat('Ceiling', '#d9d4c8'), root)
LP.box('CutBack', (5.6, 0.06, 2.95), (0, 2.85, 1.82), Wp, root)
LP.box('CutSide', (0.06, 5.6, 2.95), (-2.88, 0, 1.82), Wp, root)
LP.box('CutInner', (0.06, 5.6, 2.95), (-0.65, 0, 1.82), Wp, root)          # partition behind the door (hides the empty right half)
lamp = K.lamp_hang('CutLamp', root, (-1.75, 0.2, 3.26), cord=1.05)
# little side table with a glass of water (water flat: no ripple), duck picture, potted plant, rug
Wd = LP.mat('TableWood', '#7a4a2a', LP.pix_planks('tbw', 8, 2), 1.0)
LP.box('CutTableTop', (0.8, 0.6, 0.06), (-1.75, 0.6, 1.05), Wd, root)
for k in range(4):
    LP.box(f'CutTableLeg{k}', (0.06, 0.06, 0.7), (-1.75 + (k % 2 - 0.5) * 0.65, 0.6 + (k // 2 - 0.5) * 0.45, 0.68), Wd, root)
Gl = LP.mat('GlassCup', '#bfe2ff', floor=0.5, spec=0.9, rough=0.05)
LP.cyl('CutGlass', 0.09, 0.075, 0.26, (-1.55, 0.55, 1.21), Gl, seg=8, parent=root)
LP.cyl('CutWater', 0.083, 0.083, 0.01, (-1.55, 0.55, 1.27), LP.glow_mat('Water', '#9fd0ff', 1.2), seg=8, parent=root)
pic = LP.box('CutPic', (0.7, 0.05, 0.55), (-1.85, 2.8, 2.25), LP.mat('PicFrame', '#5a3a22'), root)
LP.box('CutPicBg', (0.58, 0.02, 0.43), (0, -0.03, 0), LP.mat('PicBg', '#8ec5e8'), pic)
LP.duck('CutPicDuck', 0.26, pic, (0, -0.05, -0.14), 0).scale = (1, 0.15, 1)
LP.cyl('CutPot', 0.18, 0.14, 0.32, (-2.45, 1.6, 0.51), LP.mat('Pot', '#b8563a'), seg=6, parent=root)
LP.ball('CutPlant', 0.32, (-2.45, 1.6, 0.95), LP.mat('PineGreen', '#2a5a40', LP.pix_noise('pnp', 8, 0.75, 1.0), 0.6), root, (1, 1, 1.3), ico=True)
LP.box('CutRug', (1.6, 1.4, 0.02), (-1.75, 0.3, 0.36), LP.mat('Rug', '#ffffff', LP.pix_stripes('rugst', '#b8402a', '#e8c070', 8, 0, 2), 2.0), root)

# ---- the ground: one block cut open towards the camera; everything standing on it rides the quake
YC = -4.15
soil = K.soil_block('Quake', HX - 16, HX + 16, YC, 30.0, depth=7.0)
Q = soil['root']
arrow = K.dbl_arrow('ShakeArrow', Vector((HX - 1.45, YC - 0.12, -1.45)), length=3.3, r=0.17, parent=Q)
for st in H['steps']: K.parent_keep(st, Q)
lp = LP.lamp_post('CutLampPost', (HX - 3.9, -3.75, 0), light=True, energy=60)
lp_tilt = LP.empty('CutLampPostPiv', (HX - 3.9, -3.75, 0), Q); K.parent_keep(lp, lp_tilt)
K.parent_keep(bpy.data.objects['CutLampPost_L'], lp_tilt)
mb = LP.mailbox('CutMail', (HX + 4.2, -3.6, 0), 0, '#7a3fa0'); K.parent_keep(mb, Q)
proto = W.autumn_tree_proto('TreeProto', 6.5); proto.location = (0, 300, -50)
trees = []
for i, (x, y, sc) in enumerate(((HX - 7.0, 3.0, 1.0), (HX + 7.2, 4.5, 1.1), (HX - 9.5, 12.0, 0.9), (HX + 10.0, 14.0, 1.0), (HX + 1.0, 16.0, 1.2))):
    t = LP.copy(proto, f'CutTree{i}', (x, y, -0.05), (0, 0, i * 1.3), sc); K.parent_keep(t, Q); trees.append(t)
pp = W.pine_proto_bare('PineProto', 7.0); pp.location = (4, 300, -50)
rr = random.Random(9)
for i in range(16):
    x = HX + rr.uniform(-30, 30); y = rr.uniform(20, 45)
    K.parent_keep(LP.copy(pp, f'CutPine{i}', (x, y, -0.1), (0, 0, i * 1.7), 0.8 + (i % 3) * 0.2), Q)
cols = ['#6f8fa8', '#a8836f', '#7f9a72']
for i, x in enumerate((HX - 13, HX + 13)):
    hs = LP.gable_house(f'CutNb{i}', 7, 6, 3.6, 2.4, (x, 2.0, 0), 0, LP.mat(f'nbw{i}', cols[i], LP.pix_planks('pl', 16, 4), 1.0),
                        LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5), ridge='y', snow=False, ice=False)
    K.parent_keep(hs['root'], Q)
    for j, wx in enumerate((-1.6, 1.6)): LP.window(f'CutNb{i}w{j}', 0.9, 1.0, hs['root'], (wx, -3.05, 1.6), lit=True)
cl = ['#d9772b', '#e0a93a', '#b0482a']
leaves = []
for i in range(26):
    x = HX + rr.uniform(-9, 9)
    if abs(x - HX) < 3.9: continue
    l = LP.box(f'CutLeaf{i}', (0.18, 0.13, 0.012), (x, rr.uniform(-4.0, 2.0), 0.02), LP.mat(f'Leaf{i % 3}', cl[i % 3], floor=0.25), Q,
               rot=(0, 0, rr.uniform(0, 6.28)))
    leaves.append(l)

# ---- 3 raccoons in the front gaps of the ball bed (they ride the ground: shaken like maracas, eyes wide)
racc = []
for i, (x, rz) in enumerate(((-2.08, -70), (-1.04, -105), (1.04, -85))):
    r = W.raccoon(f'CutRacc{i}', (HX + x + 0.15, -3.0, 0.0), rz, 0.95)
    K.parent_keep(r['root'], Q); racc.append(r)

# ---- elephants bouncing past far behind (on the shaking street behind the houses)
eles = []
for i, (num, y, f0) in enumerate(((3, 9.0, 4), (6, 11.0, 24))):
    e = W.Elephant(f'CutEle{num}', num, 1.0, (0, 0, 0), 0); K3.fix_elephant(e); e.root.parent = Q; eles.append((e, y, f0, i))

# ---- keys -----------------------------------------------------------------------------------------------------------
# Keys on HALF frames too (render_anim doubles every key, so x.5 lands on a real 24 fps in-between).
POP = (3, 7)          # 'rubber bearings': every ball boings once
SHAKE0 = 8            # the quake starts
A = 0.5               # ground shake amplitude (m); period 4 key frames = 3 Hz
TT = [1 + 0.5 * i for i in range(2 * FRAMES - 1)]
def g_of(t):
    if t < SHAKE0: return 0.0
    k = min(1.0, (t - SHAKE0) / 2.5)
    return k * A * (0.85 + 0.15 * math.sin(t * 0.9)) * math.sin(2 * math.pi * (t - SHAKE0) / 4.0)
G = {t: g_of(t) for t in TT}
for t in TT:
    g = G[t]; Q.location = (g, 0, 0.025 * math.sin(2 * math.pi * (t - SHAKE0) / 2.0) * (t >= SHAKE0)); Q.keyframe_insert('location', frame=t)
rig = K.ball_rig(balls)
for (sq, rl, c) in rig:
    for t in TT:
        g = G[t]; a = abs(g) / A
        if t < SHAKE0:
            sc = {4: (1.18, 1.18, 0.8), 4.5: (1.1, 1.1, 0.9), 5: (0.9, 0.9, 1.12), 5.5: (0.96, 0.96, 1.05), 6: (1.04, 1.04, 0.97)}.get(t, (1.0, 1.0, 1.0))
        else:
            sc = (1.0 + 0.13 * a, 1.0 + 0.04 * a, 1.0 - 0.07 * a)
        sq.location = Vector((c.x + g / 2, c.y, c.z * sc[2])); sq.scale = sc
        rl.rotation_euler = (0, -g / (2 * W.BALL_R), 0)
        sq.keyframe_insert('location', frame=t); sq.keyframe_insert('scale', frame=t); rl.keyframe_insert('rotation_euler', frame=t)
# house: barely moves (a tiny lagging drift; the ball pop lifts it a hair)
for t in TT:
    if t % 1: continue
    dz = {4: -0.06, 5: 0.06, 6: 0.0}.get(t, 0.0)
    gl = G.get(t - 1.5, 0.0)
    fl.location = (HX + 0.035 * gl / A, 0, W.LIFT + dz); fl.rotation_euler = (0, rad(-0.3 * gl / A), 0)
    fl.keyframe_insert('location', frame=t); fl.keyframe_insert('rotation_euler', frame=t)
# inside lamp: hangs perfectly straight (a hair of sway)
for f in (1, 20, 40, FRAMES):
    lamp.rotation_euler = (0, rad(0.4 * math.sin(f * 0.2)), 0); lamp.keyframe_insert('rotation_euler', frame=f)
# outside lamp post whips about on the shaking ground (top lags); trees wobble; leaves hop
for t in TT:
    gl = G.get(t - 1.0, 0.0)
    lp_tilt.rotation_euler = (0, rad(11 * gl / A), 0); lp_tilt.keyframe_insert('rotation_euler', frame=t)
for i, tr in enumerate(trees):
    t0 = tr.rotation_euler.copy()
    for t in TT:
        gl = G.get(t - 1.0 - 0.5 * (i % 2), 0.0); tr.rotation_euler = (t0.x, rad(7 * gl / A), t0.z); tr.keyframe_insert('rotation_euler', frame=t)
for i, l in enumerate(leaves):
    z0 = l.location.z; r0 = l.rotation_euler.copy()
    for f in range(1, FRAMES + 1):
        hop = 0.0 if f < SHAKE0 + 1 else abs(math.sin(f * 0.8 + i * 1.3)) * 0.5
        l.location.z = z0 + hop; l.rotation_euler = (r0.x + hop * 3, r0.y + hop * 2, r0.z + f * 0.25 * (hop > 0))
        l.keyframe_insert('location', frame=f); l.keyframe_insert('rotation_euler', frame=f)
# raccoons: rattled like maracas, heads snapping, tails up, eyes wide
for i, r in enumerate(racc):
    r0 = r['root'].rotation_euler.copy(); t0 = r['tail'].rotation_euler.copy(); l0 = r['root'].location.copy()
    for t in TT:
        g = G.get(t - 0.5, 0.0) / A
        r['head'].rotation_euler = (rad(20 * g), rad(-8 * abs(g)), rad(25 * g)); r['root'].rotation_euler = (rad(10 * g), 0, r0.z)
        r['tail'].rotation_euler = (t0.x, rad(-150 + 40 * g), 0)
        r['root'].location = l0 + Vector((0, 0, 0.1 * abs(g)))
        for o in (r['head'], r['root'], r['tail']): o.keyframe_insert('rotation_euler', frame=t)
        r['root'].keyframe_insert('location', frame=t)
    for sy in (1, -1):
        e = bpy.data.objects[f"CutRacc{i}_eye{sy}"]; e.scale = (1.5, 1.5, 1.5)
# arrow: pops in with the shake and pulses
for f, sc in ((1, 0.001), (SHAKE0 - 1, 0.001), (SHAKE0, 1.25), (SHAKE0 + 1, 0.95), (SHAKE0 + 2, 1.0)):
    arrow.scale = (sc,) * 3; arrow.keyframe_insert('scale', frame=f)
for f in range(SHAKE0 + 4, FRAMES + 1, 4):
    arrow.scale = (1.0, 1.0, 1.0) if (f // 4) % 2 else (1.12, 1.12, 1.12); arrow.keyframe_insert('scale', frame=f)
# elephants trotting past far behind, bounced by the quake
for e, y, f0, i in eles:
    for f in range(1, FRAMES + 1):
        u = (f - f0) / 30.0
        e.root.location = (HX - 16 + 32 * u, y, 0.0); e.root.rotation_euler = (0, 0, 0)
        e.trot(f, (f - f0) / 6.0)
    LP.LINEAR.add(e.root.name)

# ---- smoke from Mervin's chimney (in view at the top of the wide frame)
K1.smoke_loop('smoke', H['smoke_base'], FRAMES)

# ---- light: diagram fill on the cut face, moon, warm lamp inside
LP.area('CutFill', Vector((HX - 2.0, -14.0, 3.0)), Vector((HX, YC, -0.8)), energy=900, rgb=(0.75, 0.8, 1.0), size=10)
LP.area('CutRoom', Vector((HX - 1.75, -5.5, W.LIFT + 2.2)),
        Vector((HX - 1.75, 1.0, W.LIFT + 1.2)), energy=60, rgb=(1.0, 0.85, 0.65), size=1.5)
LP.moon(Vector((HX, -20, 3)), Vector((-0.5, 1.0, 0.55)), dist=400, r=24)

# ---- camera: locked side-on in front of the cut (no shake), slow push in from the whole house to balls + window
cam = LP.camera((0, 0, 0), (0, 0, 0), 40)
LP.cam_key(cam, 1, Vector((HX - 0.3, -22.5, 3.6)), Vector((HX - 0.1, 0.0, 3.55)), lens=38)
LP.cam_key(cam, FRAMES, Vector((HX - 1.45, -15.0, 1.9)), Vector((HX - 1.35, 0.0, 1.55)), lens=40)

LP.finish()
K.set_interp([cam], 'LINEAR')

if mode == 'proj':
    K.report(cam, dict(roofTop=Vector((HX + 0.5, -3, 11.7)), soilBot=Vector((HX, YC, -3.0)), lampShade=lambda: lamp.matrix_world @ Vector((0, 0, -1.2)),
                       ballL=Vector((HX - 3.3, -3.3, 0.6)), ballR=Vector((HX + 3.9, -3.3, 0.6)), arrow=lambda: arrow.matrix_world.translation,
                       e1=lambda: eles[0][0].body.matrix_world.translation, e2=lambda: eles[1][0].body.matrix_world.translation), [1, 14, 27, 40, FRAMES])
    sys.exit(0)
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
