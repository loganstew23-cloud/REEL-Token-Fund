"""SHOT 08 (24.01-27.17 s): I cross my arms, and the floor just drops.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
In the launch capsule on top of the tower. Me steps in onto the red trapdoor, turns to face the open side (-Y), crosses his arms
on his chest ("cross my arms"), glances down at his feet (worried), looks back up. On "drops" (~f30) both trapdoor halves swing
DOWN and me, arms still crossed, hangs a beat then drops straight down out of frame in 2 frames. Camera: close, slightly low,
outside the capsule; at the end it cranes up and looks down the empty hole."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 38; KEYF = dict(a=11, b=21, c=29)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
# render cost (close-up through the glass capsule, glossy chute): fewer light bounces, same look outdoors
s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 4; s.cycles.transmission_bounces = 2
W.sky()
H = W.park(detail=0.5, kiddie=False, twisty=False, props=True)
T.anim_setup(FRAMES)
CAP = H['capsule']                                   # feet point on the trapdoor (-1.5, 41.5, 27.4)
gl = bpy.data.objects['Capsule']; gl.visible_diffuse = False; gl.visible_glossy = False   # glass: camera + direct only (render cost)
for o in bpy.data.objects:                                                               # far ground objects: no bounce light needed
    if o.name.startswith(('tree', 'hill', 'car', 'gate_', 'fS', 'fE', 'fN', 'fW', 'Parking')): o.visible_diffuse = False; o.visible_glossy = False

# ---- me: step in -> turn to the open side -> cross arms -> glance down -> look up -> DROP (arms still crossed)
h = W.hero(); X = dict(la=(16, 0, -74), ra=(22, 0, -70), le=96, re=104)          # arms crossed on the chest
h.at(1, CAP + Vector((1.25, 0.0, 0)), -90, 'stand', 'flat', la=(-20, 6), ra=(22, 6), le=15, re=15, ll=(-18, 0), rl=(22, 0), rk=20, lift=-0.02)
h.at(3, CAP + Vector((0.55, 0.0, 0)), -90, 'stand', None, la=(22, 6), ra=(-20, 6), le=15, re=15, ll=(22, 0), rl=(-18, 0), lk=20, lift=0.03)
h.at(5, CAP + Vector((0.02, 0.0, 0)), -30, 'stand', None, la=(0, 8), ra=(0, 8), le=10, re=10, head=(0, 8, 0))   # onto the trapdoor, turning
h.at(6, CAP, 6, 'stand', None, la=(-12, 20), ra=(-12, 20), le=20, re=20, head=(-6, 0, 0), lift=-0.02)           # facing -Y; arms wind out
h.at(8, CAP, 0, 'stand', 'determined', **{k: (v if isinstance(v, (int, float)) else (v[0] + 6, v[1] - 6, v[2])) for k, v in X.items()},
     head=(-10, 0, 0), body=(-3, 0, 0))                                                                           # CROSS (overshoot)
h.at(10, CAP, 0, 'stand', None, **X, head=(-6, 0, 0), body=(-2, 0, 0))
h.at(14, CAP, 0, 'stand', None, **X, head=(-8, 0, 3), body=(-2, 0, 0), lift=0.01)                                # brave hold
h.at(17, CAP, 0, 'stand', None, **X, head=(-4, 0, 2))
h.at(19, CAP, 0, 'stand', 'worried', **X, head=(38, 0, 0), body=(6, 0, 0))                                      # glance down at his feet
h.at(22, CAP, 0, 'stand', None, **X, head=(34, -6, 0), body=(6, 0, 0))
h.at(24, CAP, 0, 'stand', None, **X, head=(-4, 0, -3), body=(0, 0, 0))                                          # ... looks back up
h.at(27, CAP, 0, 'stand', None, **X, head=(-2, 4, -5))
h.at(29, CAP, 0, 'stand', 'shock', **X, head=(10, 0, 0), lift=0.03)                                             # floor gone: hangs a beat
h.at(30, CAP + Vector((0, 0, -1.6)), 0, 'stand', None, **X, head=(-6, 0, 0), lift=0.06)
h.at(31, CAP + Vector((0, -0.05, -6.5)), 0, 'stand', 'scream', **X, head=(-12, 0, 0), lift=0.06)                # gone (out of frame)
h.at(33, CAP + Vector((0, -0.6, -11.0)), 0, 'stand', None, **X, head=(-12, 0, 0))

# ---- trapdoor halves swing DOWN on "drops"
L, Rr = H['trap']
for o, sg in ((L, 1), (Rr, -1)):
    for f, a in ((1, 0), (28, 0), (29, 55), (30, 98), (31, 88), (33, 95), (FRAMES, 93)):
        o.rotation_euler.y = sg * rad(a); o.keyframe_insert('rotation_euler', frame=f)

# ---- camera: close + slightly low outside the capsule, slow push; then cranes up and looks down the hole
cam = B.cam((0.85, 38.65, 27.85), CAP + Vector((0, 0, 0.95)), lens=32, focus=3.3, fstop=4)
T.cam_key(cam, 1, Vector((0.95, 38.6, 27.85)), CAP + Vector((0.45, 0, 0.9)), lens=30, focus=3.4, fstop=4)
T.cam_key(cam, 6, Vector((0.8, 38.7, 27.85)), CAP + Vector((0.1, 0, 0.95)), lens=31, focus=3.3, fstop=4)
T.cam_key(cam, 18, Vector((0.55, 38.9, 27.9)), CAP + Vector((0, 0, 0.95)), lens=34, focus=3.1, fstop=4)
T.cam_key(cam, 27, Vector((0.42, 39.05, 27.92)), CAP + Vector((0, 0, 1.0)), lens=37, focus=3.0, fstop=4)
T.cam_key(cam, 29, Vector((0.38, 39.1, 27.95)), CAP + Vector((0, 0, 0.9)), lens=37, focus=3.0, fstop=4)
T.cam_key(cam, 31, Vector((0.36, 39.12, 27.98)), CAP + Vector((0, 0, 0.75)), lens=37, focus=3.0, fstop=4)   # steady on the drop
T.cam_key(cam, 34, Vector((0.75, 37.95, 28.05)), CAP + Vector((0, -0.6, -1.2)), lens=32, focus=4.0, fstop=4.5)   # backs out past the rail ...
T.cam_key(cam, FRAMES, Vector((1.15, 37.85, 26.8)), Vector((-1.3, 40.6, 21.5)), lens=28, focus=5.5, fstop=5.6)    # ... dips under the deck: down the empty chute
B.show(h.root, 1, True); B.show(h.root, 33, False)                  # he is far down the drop (shot 09 picks him up); keep him out of the trough walls

B.finish()
B.shake(cam, 29, 32, amp=0.004, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
