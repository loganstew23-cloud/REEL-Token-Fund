"""SHOT 05 (16.91-21.13 s, 4.22 s): The mayor laughs from his balcony, "Relax, kid, giants don't get tired."
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
Hand z -18, tilt 9 (CONTRACT). The Mayor on his gold balcony (H['balcony'], middle fingertip, facing down the hand) with rich
guests, gold tower 37 rising behind the house. Camera low on the fingertip street, looking up past the gold rail, pushing in
and drifting round. f1-8 smug lean on the rail, goblet in hand; f8-9 anticipation; f10-24 ("The mayor laughs from his balcony")
he throws his head back and LAUGHS, hand on his belly, belly bouncing, guests laughing with him; f25-36 ("Relax, kid") leans
over the rail and flicks a lazy dismissive hand down toward the wrist; f37-51 ("giants don't get tired") taps the gold rail,
shrugs it off, raises his goblet and laughs again with the guests."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as K
import bpy
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=14, b=30, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.lava_sky()
T.anim_setup(FRAMES)
W.lava(1, FRAMES); W.giant()
H = W.hand(crowd_n=200); R = H['root']
W.smoke_clouds(centre=(0, -400, 0))
K.dry_line(-2.6)                                            # same lava level as shots 04/06
R.location.z = -18; R.rotation_euler.x = rad(9)
R.keyframe_insert('location', frame=1); R.keyframe_insert('rotation_euler', frame=1)
bpy.context.view_layer.update(); MW = R.matrix_world.copy()
def HW(p): return MW @ Vector(p)
line = K.red_line(H, thin=False)                            # painted in shot 04 (far away, at the wrist)
for o in list(bpy.data.objects):                            # nobody from the static crowd under the camera / on the balcony steps
    if o.name.startswith('hcrowd') and 8 < o.location.x < 36 and 262 < o.location.y < 284: bpy.data.objects.remove(o, do_unlink=True)

BX, BY, BZ = H['balcony']; BY -= 1.4                       # step up to the rail (balcony y 278.2..283)
GZ = BZ                                                     # guests' floor
step = B.rbox('MayorStep', (2.6, 1.5, 0.45), (BX, BY + 0.15, BZ + 0.225), B.mat('Gold', '#e0b23a', rough=0.25, metal=0.9), R, 0.06)
BZ += 0.45                                                  # the Mayor stands on a gold step: the parapet comes to his waist
# ---------------------------------------------------------------- cast
may = W.mayor(); may.root.parent = R
gob = K.goblet('mayGob', s=1.5); K.hold(may, gob, 'L', local=(0, -0.05, -0.02))
G = []; GOBS = []
for i, (gi, x, y, rz) in enumerate(((1, BX - 1.45, BY + 1.5, 16), (4, BX + 1.5, BY + 1.6, -18), (2, BX - 4.6, BY + 1.0, 10), (0, BX + 4.4, BY + 1.1, -12))):
    c = W.rich(gi, f'guest{i}'); c.root.parent = R; c.place((x, y, GZ), rz); G.append((c, x, y, rz))
for k, (c, *_r) in enumerate(G):
    if k in (0, 3):
        g = K.goblet(f'gob{k}', s=1.3); K.hold(c, g, 'R', local=(0, -0.04, -0.02)); GOBS.append((c, g))

def M_(f, pose, expr=None, **o):
    may.at(f, (BX, BY, BZ), 0, pose, expr, **o)
SMUG = dict(la=(48, 8, 0), le=70, ra=(42, -6, 0), re=62, body=(8, 0, 0), head=(14, 0, 0))          # leaning on the rail
M_(1, 'stand', 'smirk', **SMUG)
M_(6, 'stand', None, **dict(SMUG, head=(10, -8, 4)))
M_(8, 'stand', 'open', la=(52, 12, 0), le=80, ra=(46, 0, 0), re=70, body=(14, 0, 0), head=(18, 0, 0), lift=-0.06)   # anticipation: hunch
# the LAUGH: head back, hand on belly, belly bouncing (f10-24)
for j, f in enumerate(range(10, 25, 2)):           # head back, goblet arm flung out, right hand POUNDING the rail, shoulders bouncing
    up = j % 2 == 0
    M_(f, 'stand', 'happy' if f == 10 else None, la=(60, 45, 0), le=50 + (14 if up else 0), ra=(62 if up else 46, 4, 0), re=40 if up else 20,
       body=(-9 + (4 if up else 0), 0, 3 if up else -3), head=(-14 + (5 if up else 0), 0, -5 if up else 5), lift=0.07 if up else -0.02)
# "Relax, kid": lean over the rail, lazy dismissive flicks down toward the wrist (f25-36)
M_(26, 'stand', 'smirk', la=(30, 10, 0), le=60, ra=(62, 8, 0), re=30, body=(16, 0, 0), head=(16, 0, -6))
for j, f in enumerate((28, 30, 32, 34)):
    M_(f, 'stand', None, la=(30, 10, 0), le=60, ra=(66 - 6 * (j % 2), 14 + 10 * (j % 2), 40), re=(10 if j % 2 == 0 else 62),
       body=(17, 0, -2), head=(17, 0, -6 + 3 * (j % 2)))
# "giants don't get tired": taps the gold rail twice, shrugs, toasts and laughs again (f37-51)
M_(37, 'stand', 'grin', la=(36, 10, 0), le=70, ra=(44, -4, 0), re=40, body=(10, 0, 0), head=(6, 0, 0))
M_(38, 'stand', None, la=(36, 10, 0), le=70, ra=(36, -4, 0), re=20, body=(12, 0, 0), head=(10, 0, 0))
M_(39, 'stand', None, la=(36, 10, 0), le=70, ra=(44, -4, 0), re=40, body=(10, 0, 0), head=(6, 0, 0))
M_(40, 'stand', None, la=(36, 10, 0), le=70, ra=(36, -4, 0), re=20, body=(12, 0, 0), head=(10, 0, 0))
M_(42, 'shrug', 'smirk', body=(-4, 0, 0), head=(0, 0, 14), lift=0.04)
M_(44, 'stand', None, la=(150, 20, 0), le=20, ra=(30, -10, 0), re=95, body=(-10, 0, 0), head=(-16, 0, 0), lift=0.05)    # goblet up
for j, f in enumerate(range(45, 52, 2)):
    up = j % 2 == 0
    M_(f, 'stand', 'happy' if f == 45 else None, la=(155, 18, 0), le=15, ra=(62 if up else 46, 4, 0), re=40 if up else 20,
       body=(-8 + (3 if up else 0), 0, 3 if up else -3), head=(-14, 0, -4 if up else 4), lift=0.06 if up else -0.01)

# guests: smug sips -> crack up with him -> point down at the wrist / clap / raise glasses
import random
rr = random.Random(5)
for k, (c, x, y, rz) in enumerate(G):
    c.at(1, (x, y, GZ), rz, 'stand', 'smirk', la=(0, 6), ra=(48, -10, 0) if k in (0, 3) else (0, 6), re=95 if k in (0, 3) else 8, head=(10, 0, 0))
    c.at(9, None, rz, 'stand', None, la=(0, 6), ra=(48, -10, 0) if k in (0, 3) else (0, 6), re=95 if k in (0, 3) else 8, head=(12, 4, 0))
    for j, f in enumerate(range(11 + k % 2, 50, 3)):
        up = j % 2 == 0
        if k == 0:   pose = dict(la=(40, 10, 0), le=120, ra=(150, 15, 0), re=20)               # goblet up, hand to mouth
        elif k == 1: pose = 'clap_a' if up else 'clap_b'
        elif k == 2: pose = dict(la=(0, 8), ra=(70, 10, 0), re=0) if 24 < f < 40 else dict(la=(30, -10, 0), le=100, ra=(30, -10, 0), re=100)
        else:        pose = dict(la=(25, 20, 0), le=40, ra=(140, 12, 0), re=25)
        kw = pose if isinstance(pose, dict) else {}
        c.at(f, None, rz, pose if isinstance(pose, str) else 'stand', 'happy' if j == 0 else None,
             body=(-12 + (4 if up else 0) if k != 2 or not 24 < f < 40 else 14, 0, 3 if up else -3),
             head=(-20 if not (k == 2 and 24 < f < 40) else 22, rr.uniform(-10, 10), 0), lift=0.05 if up else 0.0, **kw)

# goblets stay upright in the moving hands
def kframes(c):
    fc = [x for x in B._fcurves(c.el['L'].animation_data.action)][0]
    return sorted({int(round(k.co.x)) for k in fc.keyframe_points})
K.hang(may, gob, kframes(may), 'L', lag=0.3)
for c, g in GOBS: K.hang(c, g, kframes(c), 'R', lag=0.3)

# ---------------------------------------------------------------- set dressing: balcony wall + the street below (depth, gold)
K.balcony_dressing(H)
lo = W.BW.lounger('gLounger', (12.5, 268.0, 0.4), rot_z=200, gold=True, parent=R)
um = W.BW.umbrella('gUmb', (10.8, 266.6, 0.4), '#f2c14e', parent=R)

# ---------------------------------------------------------------- camera: low on the street, looking up past the gold rail; push in + drift
HEAD = HW((BX, BY - 0.1, BZ + 1.75))
cam = B.cam(tuple(HW((15.6, 270.8, 7.4))), tuple(HEAD), lens=34)
cam.data.clip_end = 30000; cam.data.clip_start = 0.1
T.cam_key(cam, 1, HW((17.5, 262.5, 11.2)), HW((BX - 0.2, BY, BZ + 6.5)), lens=32, focus=HEAD, fstop=4.0)
T.cam_key(cam, 9, HW((20.0, 271.4, 13.55)), HW((BX - 0.1, BY, BZ + 1.75)), lens=34, focus=HEAD)
T.cam_key(cam, 20, HW((20.5, 273.4, 13.8)), HW((BX, BY, BZ + 1.55)), lens=38, focus=HEAD)
T.cam_key(cam, 36, HW((20.9, 274.3, 13.95)), HW((BX + 0.1, BY, BZ + 1.5)), lens=40, focus=HEAD)
T.cam_key(cam, FRAMES, HW((21.3, 274.9, 14.05)), HW((BX + 0.2, BY, BZ + 1.6)), lens=42, focus=HEAD)
B.finish()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    s.render.motion_blur_shutter *= 0.5          # stills: the blur of one real 24 fps frame (keys are stretched x2 for the anim)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
