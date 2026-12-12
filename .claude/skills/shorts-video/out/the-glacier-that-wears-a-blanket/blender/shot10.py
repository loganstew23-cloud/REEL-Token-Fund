"""SHOT 10 (40.29-45.40 s, 61 frames): You see, the fleece reflects sunlight and blocks warm air, cutting melt by up to 70 percent.
A close cross-section of the glacier at the seam (the far wall of a crevasse), under the blazing sun. The camera tracks slowly
from the bare ice (right) to the fleece (left). Sun beams soak into the bare ice, which shrinks and drips into puddles; on the
fleece the same beams bounce back up to the sky and orange warm-air lines slide over the blanket without getting under it; the
ice under the fleece stays thick. A small wooden sign stuck in the fleece shows 70.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q4 as K
import bpy
from mathutils import Vector
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 61; KEYF = dict(a=1, b=31, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
YW = 30.0                                                  # the crevasse's far wall = the cross-section plane
H = W.build(sun_energy=5.2, forest=False, hotels=False, near_trees=False, caves=False, fleece_on=False)
H['sun'].data.color = (1.0, 0.93, 0.8)                    # heatwave: hotter, warmer light
fl = W.fleece()
_n = fl.data.materials[0].node_tree.nodes                  # a touch whiter than the shared fleece: it is the sunlit reflector here
for n in _n:
    if n.type == 'MAP_RANGE' and abs(n.inputs['To Min'].default_value - 0.52) < 1e-3: n.inputs['To Min'].default_value = 0.64; n.inputs['To Max'].default_value = 0.72
cutter, ZF = K.trench(YW, width=10.0, depth=4.6, objs=(H['glacier'], fl))
T.anim_setup(FRAMES)
bpy.context.view_layer.update()

_c = {}
def top(x, y, names):
    k = (round(x, 3), round(y, 3), names)
    if k not in _c: _c[k] = W.surf_z(x, y, names=names)
    return _c[k]
def ice(x, y): return top(x, y, ('Glacier',))
def flc(x, y): return top(x, y, ('Fleece',))

# the cross-section: strata wall, the melting bare-ice layer, protected ice filling up to the fleece (front + seam side)
K.section_wall(YW, ZF, top_fn=lambda x: ice(x, YW + 0.03))
H0 = 0.62
slab, SK, prof = K.melt_slab(YW, ice, h0=H0)
xs = [-16.0 + 0.25 * i for i in range(int((W.SEAM_X - 0.03 + 16.0) / 0.25) + 1)] + [W.SEAM_X - 0.03]
K.fill_strip('prot_front', [(x, YW + 0.012, ice(x, YW + 0.03) - 0.05) for x in xs], [(x, YW + 0.012, flc(x, YW + 0.03) - 0.04) for x in xs], W.ice_mat())
ys = [YW + 0.012 + 0.25 * j for j in range(int(40 / 0.25) + 1)]
K.fill_strip('prot_seam', [(W.SEAM_X - 0.03, y, ice(W.SEAM_X + 0.15, max(y, YW + 0.03)) - 0.05) for y in ys],
             [(W.SEAM_X - 0.03, y, flc(W.SEAM_X - 0.1, max(y, YW + 0.03)) - 0.04) for y in ys], W.ice_mat())
# sandbags on top of the fleece along the seam edge (world.sandbags() sinks them under the fleece; placed on its real top here)
sbm = T.pbr('sandbag', rgb=(0.55, 0.52, 0.46), rough=0.95)
for k, (x, y) in enumerate([(W.SEAM_X - 0.55, y) for y in (32.2, 39.0, 46.0, 56.0, 70.0, 86.0)] + [(-9.5, 31.0), (-13.2, 31.4)]):
    o = T.sphere(f'sbq{k}', 0.32, (x, y, flc(x, y) + 0.1), sbm, scale=(1.2, 0.8, 0.45)); o.rotation_euler = (0, 0, random.Random(k).uniform(0, 3))
# the 70 sign stuck in the fleece near the crevasse lip
SX, SY = -4.9, YW + 1.5
sign = W.num_sign('sign70', '70', (SX, SY, flc(SX, SY) - 0.18), rot_z=T.rot_to((1.6, -7.5)), size=0.72)

# ---------------------------------------------------------------- melt timeline
def melt(f):
    u = max(0.0, min(1.0, (f - 3) / (FRAMES - 3))); return 1 - (1 - u) ** 1.7
def bare_top(x, y, f): return ice(x, y) + 0.012 + prof(x, y) * (1 - melt(f)) + 0.04 * prof(x, y) / H0 * melt(f)
for f in range(1, FRAMES + 1):
    SK.value = melt(f); SK.keyframe_insert('value', frame=f)

# ---------------------------------------------------------------- camera (needed for the camera-facing beams/flares)
def cam_at(f):
    u = T.ease((f - 1) / (FRAMES - 1))
    x = 2.3 + (-3.3 - 2.3) * u
    return x
P1 = Vector((2.3, YW, ice(2.3, YW + 0.03)))
cam, tgt, fo = T.cam_rig(P1 + Vector((0, -7.0, 1.0)), P1 + Vector((0, 2.0, -0.3)), lens=24, fstop=4.5)
for f in (1, 31, FRAMES):
    x = cam_at(f); z0 = ice(x, YW + 0.03)
    rise = 0.25 * math.sin(math.pi * (f - 1) / (FRAMES - 1))
    T.cam_key_rig(cam, tgt, f, Vector((x + 0.2, YW - 8.4 + 0.4 * (f - 1) / (FRAMES - 1), z0 + 2.2 + rise)), Vector((x - 0.15, YW + 2.6, z0 + 0.6)),
                  lens=24, fo=fo, focus=Vector((x, YW + 0.6, z0 + 0.3)))

# ---------------------------------------------------------------- sun beams: soak into bare ice, bounce off the fleece
SUNV = Vector((-0.62, -0.4, 0.67)).normalized(); REFV = Vector((0.4, 0.3, 0.87)).normalized()   # bounce back up to the sky
inc = T.beam_mat('BeamIn', rgb=(1.0, 0.8, 0.42), strength=2.6, alpha=0.62)
ref = T.beam_mat('BeamOut', rgb=(1.0, 0.97, 0.88), strength=2.8, alpha=0.62)
BARE = [(0.9, YW + 1.6), (3.4, YW + 2.8)]
FLEECE = [(-2.6, YW + 2.2), (-5.6, YW + 3.4)]
glows, sparks, refl, incs = [], [], [], []
for k, (x, y) in enumerate(BARE + FLEECE):
    bare = k < len(BARE)
    hz = bare_top(x, y, FRAMES) if bare else flc(x, y) + 0.02
    end = Vector((x, y, hz)); start = end + SUNV * 26.0
    b = T.beam(start, end, w0=(0.4, 0), r1=0.26, name=f'beam_in{k}', mat=inc, cam=cam); incs.append(b)
    f0 = 1 + 2 * (k % 2)
    for f, sc in ((1, 0.0), (f0, 0.0), (f0 + 3, 1.1), (f0 + 5, 1.0)):      # strike: quick, a small overshoot, hold
        if f >= 1: K.key_scale(b, f, (1, 1, max(sc, 0.001)))
    if bare:
        g = T.flare(f'soak{k}', 0.55, (x, y, hz), rgb=(1.0, 0.45, 0.12), strength=3.0, star=0.0, cam=cam, core_pow=2.2); glows.append((g, x, y, f0 + 5))
    else:
        r = T.beam(end, end + REFV * 22.0, w0=(0.26, 0), r1=0.5, name=f'beam_out{k}', mat=ref, cam=cam); refl.append(r)
        fr = f0 + 6
        for f, sc in ((1, 0.001), (fr, 0.001), (fr + 4, 1.12), (fr + 6, 1.0)): K.key_scale(r, f, (1, 1, sc))   # bounce: snap up, overshoot, hold
        sp = T.flare(f'spark{k}', 0.5, end + Vector((0, 0, 0.06)), rgb=(1.0, 0.98, 0.9), strength=6.0, star=1.0, cam=cam, core_pow=3.0)
        sparks.append((sp, fr))
# soak glows ride down with the melting surface and pulse; sparks pop and twinkle
for g, x, y, fs in glows:
    for f in range(1, FRAMES + 1):
        on = 0.0 if f < fs else min(1.0, (f - fs + 1) / 4.0)
        g.location = (x, y, bare_top(x, y, f) + 0.03); g.keyframe_insert('location', frame=f)
        K.key_scale(g, f, max(0.001, on * (0.55 + 0.1 * math.sin(f * 0.9 + x))))
for sp, fs in sparks:
    for f in range(1, FRAMES + 1):
        on = 0.0 if f < fs else {0: 0.5, 1: 1.35, 2: 1.0}.get(f - fs, 1.0)      # pop with overshoot
        K.key_scale(sp, f, max(0.001, on * (0.5 + 0.12 * math.sin(f * 1.3 + fs))))
for f in range(1, FRAMES + 1, 2):                          # gentle shimmer in the beams
    K.key_amt(inc, f, 0.9 + 0.1 * math.sin(f * 0.7)); K.key_amt(ref, f, 0.9 + 0.1 * math.sin(f * 0.8 + 1))

# ---------------------------------------------------------------- drips off the melting edge, puddles below and on the ice
G = 9.8 / 144.0                                            # m per frame^2 at 12 fps
drops = []
for k, (x, ph) in enumerate([(-0.9, 0), (0.4, 5), (1.3, 2), (2.2, 8), (3.1, 4), (4.0, 10), (5.0, 1), (0.9, 7)]):
    x = W.SEAM_X + 0.35 + (x + 0.9) * 1.05
    d = K.drop(f'drip{k}', r=0.075)
    for f in range(1, FRAMES + 1):
        age = (f - 3 - ph) % 13
        ze = bare_top(x, YW + 0.03, f) - 0.02
        if f < 3 + ph:
            sc, z = 0.001, ze
        elif age < 3:
            sc, z = 0.4 + 0.2 * age, ze - 0.02 * age            # swells at the lip
        else:
            t = age - 2; z = ze - 0.06 - 0.5 * G * t * t; sc = 1.0
            if z < ZF + 0.05: sc, z = 0.001, ZF + 0.05
        d.location = (x, YW - 0.1, z); d.keyframe_insert('location', frame=f)
        K.key_scale(d, f, (sc * 0.85, sc * 0.85, sc * (1.25 if age >= 3 else 1.0)))
    drops.append(d)
pm = K.puddle_mat()
for k, (x, y, rx, ry) in enumerate([(0.2, YW - 0.8, 1.1, 0.6), (2.7, YW - 1.4, 1.2, 0.75), (4.9, YW - 0.7, 0.9, 0.5)]):
    p = T.cyl(f'puddle{k}', 1.0, 1.0, 0.02, (x, y, ZF + 0.012 + 0.003 * k), pm, seg=40)
    for f in (1, 6, FRAMES):
        g = 0.05 if f == 1 else (0.3 if f == 6 else 1.0); p.scale = (rx * g, ry * g, 1); p.keyframe_insert('scale', frame=f)
for k, (x, y, r) in enumerate([(1.6, YW + 1.6, 0.45), (3.6, YW + 3.6, 0.6), (0.2, YW + 4.6, 0.35), (5.2, YW + 2.6, 0.4)]):
    p = T.cyl(f'pool{k}', 1.0, 1.0, 0.012, (x, y, 0), pm, seg=32)
    for f in range(1, FRAMES + 1, 2):
        g = max(0.001, K.sstep(10, FRAMES, f)); p.location = (x, y, bare_top(x, y, f) + 0.008); p.keyframe_insert('location', frame=f)
        p.scale = (r * g, r * g * 0.8, 1); p.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- warm air: wavy orange lines slide right -> left; they hug the bare ice
# and ride up and over the fleece without getting under it
lines = []
for k in range(4):
    ln = K.wavy(f'heat{k}'); lines.append(ln)
    y = YW + 0.7 + 1.05 * k; f0 = 10 + 5 * k; xs0 = cam_at(f0) + 3.0
    for f in range(1, FRAMES + 1):
        lead = xs0 - 0.22 * max(0, f - f0)
        pts = []
        for i in range(22):
            x = lead + 0.1 * i
            over = K.sstep(W.SEAM_X + 0.5, W.SEAM_X - 0.6, x)
            zb = bare_top(x, y, f) if x > W.SEAM_X else flc(x, y)
            z = zb + 0.12 + 0.3 * over + 0.07 * math.sin(x / 0.55 * math.tau + f * 0.9 + k)
            pts.append((x, y, z))
        if f < f0: pts = [(xs0 + 0.1 * i, y, -50.0) for i in range(22)]     # parked under the ice until its turn
        K.key_wavy(ln, f, pts)

T.key_light(Vector((0, YW + 1.0, ice(0, YW) + 0.5)), (-0.3, -1.0, 0.7), dist=14, size=10, energy=1400)
T.smooth_keys()
K.step_jumps(drops + lines)                                # 24 fps in-betweens: respawning drips and parked lines jump, never slide

D = os.path.dirname(HERE); NN = '10'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
