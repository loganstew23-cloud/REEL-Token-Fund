"""SHOT 14 (44.08-46.86 s): So I crawl into the coal chute, and find what's jamming it.  usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
Dark boiler room (dead furnace, dim moon-blue). Louis, up on two crates with a flashlight, yanks the chute hatch open (f2-7),
dives through it (f8-12) and crawls up the steep sloped duct (f13-26); the camera follows him inside; his beam finds a gold
glint jammed across the duct ahead (f24-33, on "find what's jamming it")."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy, bmesh
from mathutils import Vector, Euler
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 33; KEYF = dict(a=1, b=14, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=False)
T.anim_setup(FRAMES)
LT = K.BoilerLights(H); LT.key(1, 0.0)                     # furnace dead (same state as the end of shot 11)
s.view_settings.exposure = 0.1
C = K.hollow_chute(H); P = C['P']; ang = C['ang']; FL = C['floor']
hp = H['chute_mouth']                                       # outside face of the hatch opening (x ~5.0)

# ---- two crates under the hatch (his step up)
Mc = B.mat('Crate', '#8a6038', rough=0.8); Mcd = B.mat('CrateDark', '#5e3f24', rough=0.8)
for nm, sz, z in (('CrateA', 1.15, 0.0), ('CrateB', 1.0, 1.15)):
    B.rbox(nm, (sz, sz, 1.15 if nm == 'CrateA' else 1.05), (4.25, hp.y, z + (0.575 if nm == 'CrateA' else 0.525)), Mc, None, 0.04)
    T.box(nm + '_band', (sz + 0.02, sz + 0.02, 0.1), (4.25, hp.y, z + 0.55), Mcd)
TOP = 2.2

# ---- Louis + flashlight (left hand); right hand works the hatch
L = W.louis(); TR = K.flashlight(L, 'L', energy=160, spot_deg=38); K.beam_cone(TR, 3.4, 0.9, 0.9)
S0 = Vector((4.3, hp.y, TOP))
L.at(1, S0, 90, 'stand', 'determined', la=(80, 10), le=10, ra=(20, 10), re=20, head=(-10, 0, 0))
L.at(3, S0, 90, 'stand', None, la=(75, 10), le=10, ra=(100, -5), re=10, head=(-12, 0, 0), body=(6, 0, 0))     # reach the handle
L.at(5, S0 + Vector((-0.1, -0.05, 0)), 75, 'pull_b', None, la=(70, 10), le=10, ra=(60, 30), re=30, head=(-8, 10, 0))  # yank it open
L.at(7, S0, 90, 'stand', None, la=(85, 5), le=5, ra=(30, 10), re=40, head=(-15, 0, 0), lk=35, rk=35, lift=-0.18)   # crouch
# dive through the opening (f8-12): pitch forward into crawl, root slides onto the duct floor at the hatch
e0 = P(0.74, -0.35, FL)
L.at(9, S0 + Vector((0.35, 0, 0.25)), 90, 'crawl_a', None, la=(150, 0), le=10, lift=-0.2)
L.at(11, e0 + Vector((-0.2, 0, 0)), 90, 'crawl_b', None, la=(150, 0), le=10)
L.root.rotation_euler = (ang * 0.4, 0, rad(45)); L.at(13, P(0.73, 0.0, FL), None, 'crawl_a', None, la=(150, 0), le=10)
# crawl up the slope (facing up-slope = root rotation (ang, 0, 0))
t = 0.725
for i, f in enumerate(range(15, 27, 3)):
    t -= 0.035; L.root.rotation_euler = (ang, 0, 0)
    L.at(f, P(t, 0.0, FL), None, 'crawl_b' if i % 2 == 0 else 'crawl_a', 'determined' if i == 0 else None, la=(152, 0), le=10)
L.root.rotation_euler = (ang, 0, 0); L.at(28, P(t - 0.012, 0.0, FL), None, 'crawl_a', 'open', la=(160, 0), le=5, head=(-82, 0, 0))   # freezes: what is that?
L.root.rotation_euler = (ang, 0, 0); L.at(33, P(t - 0.015, 0.0, FL), None, 'crawl_a', None, la=(162, 0), le=5, head=(-84, 0, 0))

# ---- the hatch swings open (hinge rot z), overshoot, settle
hg = H['hatch']
for f, a in ((1, 0), (4, 0), (6, 118), (7, 128), (9, 112), (33, 114)):
    hg.rotation_euler = (0, 0, rad(a)); hg.keyframe_insert('rotation_euler', frame=f)

# ---- what's jamming it: a GOLD pool lounger wedged diagonally across the duct (t~0.3), coal heaped behind it
jam = W.lounger('JamLounger', (0, -C['L'] / 2 + 0.31 * C['L'], FL + 0.55), 0, gold=True, parent=C['duct'])
jam.rotation_euler = (rad(-38), rad(12), rad(62))
rr = random.Random(11)
for i in range(30):
    tt = rr.uniform(0.12, 0.27); x = rr.uniform(-0.75, 0.75); z = FL + rr.uniform(0.05, 0.9) * (0.27 - tt) / 0.15
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.12, 0.22))
    o = T.mesh_obj(f'JamCoal{i}', bm, B.mat('CoalLump', '#1c1b1d', rough=0.85)); o.parent = C['duct']
    o.location = (x, -C['L'] / 2 + tt * C['L'], z); o.rotation_euler = (rr.random() * 3, rr.random() * 3, rr.random() * 3)

# ---- camera: low behind him outside -> through the hatch -> inside the duct, following him up towards the glint
cam = B.cam((2.2, hp.y - 2.6, 1.6), (5.0, hp.y, 3.3), lens=20)
cam.data.clip_start = 0.02
cf = bpy.data.lights.new('CamFill', 'POINT'); cf.energy = 0.0; cf.color = (0.7, 0.75, 1.0); cf.shadow_soft_size = 0.3    # soft fill that rides with the
cfo = bpy.data.objects.new('CamFill', cf); T.link(cfo); cfo.parent = cam; cfo.location = (0.15, 0.25, 0.1)             # camera inside the dark duct
for f, e in ((1, 0.0), (11, 0.0), (14, 45.0), (33, 45.0)):
    cf.energy = e; cf.keyframe_insert('energy', frame=f)
T.cam_key(cam, 1, Vector((2.3, hp.y - 3.3, 2.7)), Vector((4.95, hp.y + 0.3, 3.0)), lens=20, focus=3.9, fstop=4)
T.cam_key(cam, 7, Vector((2.8, hp.y - 2.5, 3.1)), Vector((5.0, hp.y + 0.1, 3.25)), lens=21, focus=3.0)
T.cam_key(cam, 11, Vector((4.0, hp.y - 0.25, 3.45)), Vector((5.6, hp.y - 0.4, 3.45)), lens=20, focus=1.6)
T.cam_key(cam, 15, P(0.84, -0.05, 0.42), P(0.45, 0.0, -0.3), lens=19, focus=1.8)
T.cam_key(cam, 24, P(0.76, 0.0, 0.42), P(0.36, 0.0, -0.25), lens=21, focus=2.4)
T.cam_key(cam, FRAMES, P(0.69, 0.05, 0.4), P(0.31, 0.0, -0.1), lens=25, focus=3.6)

# glint on the gold frame, caught by the beam on "find what's jamming it"
bpy.context.view_layer.update()
gp = jam.matrix_world @ Vector((0.4, -0.95, 0.45))
gl = T.flare('Glint', 0.32, gp, (1.0, 0.86, 0.45), strength=14, star=1.0, cam=cam)
for f, sc in ((1, 0.001), (23, 0.001), (25, 1.15), (27, 0.65), (30, 1.0), (33, 0.8)):
    gl.scale = (sc,) * 3; gl.keyframe_insert('scale', frame=f)
B.finish()
B.shake(cam, 5, 8, amp=0.006, freq=7)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
