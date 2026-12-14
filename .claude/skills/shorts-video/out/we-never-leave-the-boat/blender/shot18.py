"""SHOT 18 (56.58-60.50 s): But that chair didn't fall by accident. Somebody pushed it.
usage: /opt/bpy/bin/python shot18.py -- a|b|c|anim|<frame> [pct] [spp]
Night flashback on the EMPTY sun deck. A gold lounger is pushed, slowly, creepily, across the tiles towards an open coal-chute grate
in the deck floor by a dark figure seen from behind, back-lit by the glowing pool and the deck lamps: the head shape is the
CAPTAIN's hat, his face is never lit. Pause on the voice's pause; on "pushed" (f35) a hard SHOVE: the chair slides over the hole,
tips and drops into the dark chute. He straightens, and turns his head just slightly towards us - a glint off the gold tie. Slow
ominous push-in all shot long.  Voice: "But that chair didn't fall by accident" 0.16-2.0 s, "Somebody pushed it" 2.4-3.27 s."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, random
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 47; KEYF = dict(a=12, b=36, c=46)
rad = math.radians
PUSH_F = 35

s = B.reset(spp=spp, pct=pct)
moon = B.night(moon_energy=0.45)
oc = W.ocean(1, FRAMES, z=-80, wake_foam=False, rep=10, res=8)
H = W.sun_deck(night=True)
for i in range(4): bpy.data.objects[f'DeckLamp{i}'].data.energy = 260          # moodier deck lamps (practicals)
glowp = T.box('PoolGlowTop', (15.8, 7.8, 0.01), (0, 1.0, 0.178), B.glow('PoolGlowM', '#2fd0f0', 1.3))   # glowing pool = bright backdrop
glowp.visible_shadow = False
K.area('PoolBounce', (0, 1.0, 0.6), (0, 1.0, 4.0), 900, size=10, color=(0.3, 0.85, 1.0))

# ---- open chute grate in the deck floor
HC = (-2.0, -5.3); HS = (1.3, 1.9)
K.cut_hole(bpy.data.objects['DFloor0'], HC, HS, depth=6.0, name='Chute', shaft_mat=B.glow('ShaftVoid', '#000000', 0.0))   # bottomless black chute
K.frame_rim(HC, HS, B.mat('ChuteRim', '#4a4644', rough=0.5, metal=0.6), 'ChuteRim')
K.grate_lid(HC, HS, hinge_side=1, open_deg=180, name='ChuteGrate')

# ---- the chair: one of the deck's own gold loungers (Lounger3, x=-2)
ch = bpy.data.objects['Lounger3']
cap = W.captain()
PL = dict(la=(62, 6), ra=(62, 6), le=12, re=12, ll=(28, 0), rl=(-22, 0), lk=26, rk=6, body=(42, 0, 0), head=(-34, 0, 0))   # low push
def push_key(f, y, chair_dy=0.0, expr=None, **over):
    """Key the pusher at y with both hands on the chair's foot end; the chair is keyed to touch his hands."""
    d = dict(PL); d.update(over)
    K.gkey(cap, f, (-2.0, y, 0), 180, 'stand', expr, **d)
    hy = (cap.hand_world('R').y + cap.hand_world('L').y) / 2
    ch.location = (-2.0, hy + 1.03 + chair_dy, 0); ch.rotation_euler = (0, 0, 0)
    ch.keyframe_insert('location', frame=f); ch.keyframe_insert('rotation_euler', frame=f)
    return ch.location.y
# find the start y so the chair starts exactly at its own spot (y = -8.8)
K.gkey(cap, 1, (-2.0, 0, 0), 180, 'stand', None, **PL); reach = (cap.hand_world('R').y + cap.hand_world('L').y) / 2
Y0 = -8.8 - 1.03 - reach
# three slow, heavy pushes (step, lean, slide), then a held pause
seq = [(1, 0.00, {}), (4, 0.00, dict(body=(46, 0, 0))), (7, 0.32, dict(ll=(-10, 0), rl=(30, 0), lk=8, rk=28)),
       (9, 0.38, {}), (12, 0.40, dict(body=(46, 0, 0))), (15, 0.74, dict(ll=(30, 0), rl=(-20, 0))),
       (17, 0.80, {}), (20, 0.82, dict(body=(47, 0, 0))), (23, 1.14, dict(ll=(-10, 0), rl=(30, 0), lk=8, rk=28)), (26, 1.18, {}),
       (30, 1.18, dict(head=(-30, 0, 0)))]
for f, dy, ov in seq: push_key(f, Y0 + dy, **ov)
# "Somebody..." wind-up (sink back), "pushed" SHOVE: lunge, arms shoot out; the chair skates over the hole and tips in
push_key(33, Y0 + 1.06, body=(30, 0, 0), le=45, re=45, la=(50, 6), ra=(50, 6), lk=40, rk=20)
K.gkey(cap, PUSH_F, (-2.0, Y0 + 1.45, 0), 180, 'stand', None, **dict(PL, body=(55, 0, 0), la=(85, 4), ra=(85, 4), le=0, re=0, ll=(40, 0), rl=(-35, 0), lk=30, rk=0))
K.gkey(cap, 37, (-2.0, Y0 + 1.5, 0), 180, 'stand', None, **dict(PL, body=(50, 0, 0), la=(80, 4), ra=(80, 4), le=4, re=4, ll=(38, 0), rl=(-33, 0), lk=28, rk=0))
cy = Y0 + 1.18 + reach + 1.03
for f, loc, rx in ((33, (-2.0, cy - 0.12, 0), 0), (PUSH_F, (-2.0, cy + 0.55, 0), 0), (36, (-2.0, -5.7, 0.0), rad(-4)), (37, (-2.0, -5.4, -0.08), rad(-20)),
                   (38, (-2.0, -5.28, -0.35), rad(-42)), (39, (-2.0, -5.25, -0.8), rad(-64)), (40, (-2.0, -5.3, -1.5), rad(-80)), (42, (-2.0, -5.35, -3.6), rad(-88)), (44, (-2.0, -5.35, -5.6), rad(-90))):
    ch.location = loc; ch.rotation_euler = (rx, 0, 0); ch.keyframe_insert('location', frame=f); ch.keyframe_insert('rotation_euler', frame=f)
# he straightens up at the edge, looks down the hole... then turns his head slightly towards us
K.gkey(cap, 40, (-2.0, Y0 + 1.55, 0), 180, 'stand', None, la=(4, 6), ra=(4, 6), body=(14, 0, 0), head=(20, 0, 0))
K.gkey(cap, 42, (-2.0, Y0 + 1.55, 0), 180, 'stand', None, la=(0, 5), ra=(0, 5), body=(4, 0, 0), head=(8, 0, 0))
K.gkey(cap, 45, (-2.0, Y0 + 1.55, 0), 180, 'stand', None, la=(0, 5), ra=(0, 5), body=(2, -8, 0), head=(4, -30, 0))
K.gkey(cap, 47, (-2.0, Y0 + 1.55, 0), 180, 'stand', None, la=(0, 5), ra=(0, 5), body=(2, -9, 0), head=(4, -33, 0))
for f in (1, 47): cap.face(f, 'smirk')
# rim lights from in front (grazing): edges glow, his face (towards the camera side) stays dark
K.area('RimL', (-5.2, -4.0, 2.4), (-2.0, Y0 + 1.0, 1.4), 150, size=1.2, color=(0.55, 0.75, 1.0))
K.area('RimR', (1.4, -4.2, 2.6), (-2.0, Y0 + 1.0, 1.5), 120, size=1.2, color=(1.0, 0.8, 0.55))
bpy.context.view_layer.update(); s.frame_set(45)
tie = cap.pelvis.matrix_world @ Vector((0.12 * cap.U, -0.6 * cap.U, 1.4 * cap.U))
K.glint('tieGlint', tie, 44, size=0.22, hold=2)

# ---- camera: slow ominous push-in from behind him, low, the glowing pool behind his silhouette
T.anim_setup(FRAMES)
cam = B.cam((-1.0, -13.5, 0.75), (-2.0, -6.0, 1.2), lens=26, focus=3.0, fstop=3.2)
T.cam_key(cam, 1, Vector((-0.95, -13.7, 0.7)), Vector((-2.3, -6.0, 1.2)), lens=26, focus=Vector((-2.0, Y0, 1.3)), fstop=3.2)
T.cam_key(cam, 20, Vector((-0.8, -12.9, 0.78)), Vector((-2.25, -6.0, 1.15)), lens=28, focus=Vector((-2.0, Y0 + 0.8, 1.3)))
T.cam_key(cam, PUSH_F, Vector((-0.45, -12.1, 0.95)), Vector((-2.2, -5.4, 0.35)), lens=29, focus=Vector((-2.0, Y0 + 1.4, 1.2)))
T.cam_key(cam, 40, Vector((-0.75, -11.7, 0.95)), Vector((-2.1, -5.9, 0.85)), lens=30, focus=Vector((-2.0, Y0 + 1.5, 1.4)))
T.cam_key(cam, FRAMES, Vector((-1.5, -11.3, 0.8)), Vector((-2.15, -6.8, 1.75)), lens=32, focus=Vector((-2.0, Y0 + 1.55, 1.7)))
B.finish()
B.shake(cam, PUSH_F, PUSH_F + 3, amp=0.006, freq=6)

DD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(DD, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(DD, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
