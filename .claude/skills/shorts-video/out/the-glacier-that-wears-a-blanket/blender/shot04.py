"""SHOT 4 (14.52-19.16 s, 56 frames): She says nothing and keeps stitching blanket after blanket across the ice above her cave.
The owner kneels on the white fleece right above her cave (seam x = -18, the cave axis) and stitches the seam where two strips
overlap: big needle pushed in, pulled up and out with thick white thread, stitch after stitch, shuffling uphill along the seam.
She never looks up. A fresh folded strip lies beside her; rolled strips wait uphill. A long line of finished stitches trails downhill.
Camera close at her side, low, sliding slowly uphill along the seam; at the end it looks back down the seam to the valley.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q2 as K
import bpy
from mathutils import Vector
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 56; KEYF = dict(a=1, b=28, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(near_trees=True)
T.anim_setup(FRAMES)

XS = -18.0                     # the seam she sews (shaded seam line of her fleece, right over her cave axis)
Y_S, SP, CYC = 9.0, 0.25, 8    # first stitch of the shot, stitch spacing (m), frames per stitch
NST = FRAMES // CYC            # 7 stitches in the shot

_c = {}
def top(x, y):
    k = (round(x, 3), round(y, 3))
    if k not in _c: _c[k] = W.surf_z(x, y, names=('Fleece',))
    return _c[k]

fl_mat = H['fleece'].data.materials[0]
flap = K.seam_flap('seamflap', XS, Y_S - 10.0, Y_S + 8.0, top, fl_mat)
FW = 0.42
def flap_top(x, y):
    u = (x - (XS - FW)) / FW
    if 0.0 <= u <= 1.0: return top(x, y) + 0.018 + 0.035 * math.exp(-((1 - u) / 0.18) ** 2)
    return top(x, y)

def entry(k):
    y = Y_S + k * SP; x = XS - 0.11; return Vector((x, y, flap_top(x, y) + 0.004))
def exitp(k):
    y = Y_S + k * SP + 0.1; x = XS + 0.11; return Vector((x, y, top(x, y) + 0.006))

# finished stitches trailing downhill (she has been at it for a while), then this shot's stitches appear one by one
for k in range(-34, 0):
    K.stitch(f'st{k + 40:03d}', exitp(k - 1), entry(k))
new_st = []
for k in range(NST + 1):
    o = K.stitch(f'stn{k}', exitp(k - 1), entry(k)); new_st.append(o)
    T.vis_key(o, 1, False); T.vis_key(o, 1 + k * CYC + 2, True)

# blanket after blanket: a fresh folded strip beside her, rolled strips waiting uphill
fx, fy = XS + 1.05, Y_S + 0.35
K.folded_strip('fold1', (fx, fy, top(fx, fy) - 0.02), rot_z=math.radians(8))
for k, (rx, ry) in enumerate([(-13.8, 16.6), (-13.2, 17.5)]):
    K.fleece_roll(f'roll{k}', (rx, ry, top(rx, ry) - 0.03), rot_z=math.radians(3 - 4 * k))

o = W.owner(); T.neck_rig(o)
ndl = K.needle('needle'); thr = K.thread('thread')
ROT = -math.pi / 2                          # facing -X, the seam in front of her; uphill (+Y) is her right
FRONT = Vector((-1, 0, 0)); SIDE = Vector((0, -1, 0))   # her left = downhill
UP = Vector((0, 0, 1))

def body_y(f): return Y_S - 0.12 + (f - 1) / CYC * SP

def sew(f):
    """Needle hand, needle direction (tip), thread anchor, for frame f. One stitch per CYC frames:
    push in at the entry (0-.25), comes up at the exit (.25-.4), pulled up and out (.4-.8), back over to the next entry (.8-1)."""
    k = (f - 1) // CYC; u = ((f - 1) % CYC) / CYC
    E, X, En = entry(k), exitp(k), entry(k + 1)
    d_in = ((X - E) * 0.5 + Vector((0, 0, -1))).normalized()
    if u < 0.25:
        w = T.ease(u / 0.25)
        tip = (E + UP * 0.02).lerp(E - d_in * 0.0 + d_in * 0.14, w)
        d = d_in; eye = tip - d * 0.22; hand = eye + d * 0.05; anchor = exitp(k - 1)
    elif u < 0.4:
        w = T.ease((u - 0.25) / 0.15)
        d = ((X - E) * 0.3 + UP).normalized()
        tip = X + d * (0.08 + 0.08 * w); eye = tip - d * 0.22; hand = tip - d * 0.03; anchor = exitp(k - 1)
    elif u < 0.8:
        w = T.ease((u - 0.4) / 0.4)
        hand = (X + UP * 0.2).lerp(X + UP * 0.92 + Vector((0.12, -0.6, 0)), w)
        d = (hand - X).normalized(); eye = hand - d * 0.15; anchor = X
    else:
        w = T.ease((u - 0.8) / 0.2)
        hi = X + UP * 0.92 + Vector((0.12, -0.6, 0)); lo = En + UP * 0.24 - d_in * 0.05
        hand = hi.lerp(lo, w) + UP * 0.06 * math.sin(math.pi * w)
        d = (hand - X).normalized().lerp(d_in, w).normalized(); eye = hand - d * 0.05; anchor = X
    return hand, d, eye, anchor, u

for f in range(1, FRAMES + 1):
    by = body_y(f); bx = XS + 0.36
    hand, d, eye, anchor, u = sew(f)
    pull = math.sin(math.pi * max(0.0, min(1.0, (u - 0.4) / 0.4)))
    lean = 26 - 12 * pull
    fr = K.kneel(o, (bx, by, top(bx, by)), ROT, lean, hip_h=0.27)
    bpy.context.view_layer.update()
    legL, legR = K.kneel_legs(o, FRONT, SIDE, top)
    # needle in her left hand (downhill side, pulls the thread back along the finished stitches);
    # right hand presses the overlap flat just ahead of the stitch, lifts and re-presses each stitch
    ry = Y_S + ((f - 1) // CYC) * SP + 0.3; lift = 0.05 * math.sin(math.pi * max(0.0, (u - 0.8) / 0.2))
    rhand = Vector((XS - 0.04, ry, flap_top(XS - 0.04, ry) + 0.035 + lift))
    shL, shR = T.shoulders(o)['L'], T.shoulders(o)['R']
    lh, rh = K.to_loc(o, hand), K.to_loc(o, rhand)
    armL = ((shL + lh) / 2 + Vector((0.1, 0.03, -0.03)), lh)
    armR = ((shR + rh) / 2 + Vector((-0.08, 0.02, -0.02)), rh)
    T.pose_true(o, armL=armL, armR=armR, legL=legL, legR=legR)
    o.expr('neutral'); T.look(o, 0.04 + 0.1 * pull, -0.3 + 0.08 * pull)
    o.key(f); T.key_head(o, f, back=-5 + 4 * pull, turn=4 + 8 * pull)
    # needle (origin = eye) and thread eye -> sag -> anchor
    ndl.location = eye; K.orient(ndl, d); K.key_obj(ndl, f)
    mid = (eye + anchor) / 2 - UP * (0.03 * (1 - pull))
    T.set_tube(thr, [eye, mid, anchor]); K.key_curve(thr, f)

# camera: low and close at her side, sliding slowly uphill along the seam, rising a little; ends looking back down the seam
y1, y2 = body_y(1), body_y(FRAMES)
P1 = Vector((XS + 0.3, y1, top(XS + 0.3, y1))); P2 = Vector((XS + 0.3, y2, top(XS + 0.3, y2)))
T.key_light(P1 + Vector((0, 1.0, 0.5)), (-0.9, -0.5, 0.6), dist=12, size=6, energy=900)
cam, tgt, fo = T.cam_rig(P1 + Vector((-2.2, -1.5, 0.8)), P1 + Vector((0.1, 0.25, 0.42)), lens=30, fstop=2.6)
keys = [(1, -2.8, -2.7, 0.95, 0.25), (20, -3.1, -1.9, 1.0, 0.2), (40, -3.25, -0.9, 1.1, 0.15), (FRAMES, -3.3, -0.2, 1.2, 0.1)]
for f, cx, cy, cz, ly in keys:
    by = body_y(f); P = Vector((XS + 0.3, by, top(XS + 0.3, by)))
    loc = Vector((XS + cx, by + cy, P.z + cz))
    T.cam_key_rig(cam, tgt, f, loc, P + Vector((0.05, ly, 0.3)), lens=35, fo=fo, focus=P + Vector((-0.1, 0.1, 0.45)))
T.smooth_keys()

D = os.path.dirname(HERE); NN = '04'
if mode == 'dbg':
    for f in (1, 22, 28):
        s.frame_set(f); bpy.context.view_layer.update()
        hw = o.limb['handL'].matrix_world.translation; print('DBG', f, 'root', tuple(round(v, 2) for v in o.root.matrix_world.translation),
              'rot', tuple(round(math.degrees(v), 1) for v in o.root.rotation_euler), 'handR', tuple(round(v, 2) for v in hw),
              'want', tuple(round(v, 2) for v in sew(f)[0]), 'head', tuple(round(v, 2) for v in o.head.matrix_world.translation), 'cam', tuple(round(v,2) for v in cam.matrix_world.translation))
    sys.exit(0)
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
