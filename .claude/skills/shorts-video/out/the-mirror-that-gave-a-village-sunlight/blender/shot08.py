"""SHOT 8 (27.76-31.85 s, 49 frames @ 12 fps): But at noon, a thin stripe of light flickers across the church bell tower.
Noon in the shadowed village. Worm's-eye camera at the foot of the square stone bell tower, pushing in and tilting up.
A grey cat dozes on the frosted sill of the little tower window; an old villager in a brown coat walks past with her cane.
A thin bright stripe of sunlight slides across the tower stones from right to left, flickers and is gone. She stops, looks
up and her eyes go wide; the cat lifts its head and follows the light.
usage: /opt/bpy/bin/python shot08.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q1 as Q1, kit_q2 as Q2, kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 49; KEYF = dict(a=6, b=27, c=44)
rad = math.radians

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; K.threads1(s)
W = K.world()

# ---- the tower (lib.church: tower centre (14, -54.5), 4.6 m square, top 21.8 m) + shot 3's door on its north face
TX, TY, TW = 14.0, -54.5, 4.6
NF, EF = TY + TW / 2, TX + TW / 2                         # north face y, east face x
fy, door_parts = Q1.tower_door()
for o in door_parts:                                      # kit_q1 bug: step, straps, ring and lamp sit INSIDE the wall; mirror them out
    if o.name.startswith(('tstep', 'tstrap', 'tring', 'tlamp')):
        o.location.y = 2 * fy - o.location.y
lo = bpy.data.objects['tlamp_light']; lo.location.y = 2 * fy - lo.location.y
# ---- staging line: camera NE of the tower looking SW up at it; a small stone cottage tucked beside the tower runs along
# the left of that line, its lit window and frosted sill (with the cat) right in front of the camera
C0 = Vector((22.0, -44.0, 0.0)); C0.z = K.ground(C0.x, C0.y)
FWD = Vector((TX - C0.x, TY - C0.y, 0)).normalized(); LEFT = Vector((-FWD.y, FWD.x, 0)); RIGHT = -LEFT
S = C0 + FWD * 2.9 + LEFT * 0.95                          # window centre on the cottage front
CW, CD, CH = 6.0, 5.0, 4.6
cc = S + LEFT * (CD / 2) - FWD * 1.5
gz = min(K.ground(cc.x + dx, cc.y + dy) for dx in (-3, 3) for dy in (-3, 3))
crot = math.atan2(-LEFT.x, LEFT.y)                        # local -Y (the front) faces -LEFT, towards the staging line
cot = L.house('cottage', CW, CD, CH, (cc.x, cc.y, gz - 0.4), crot, L.pbr('stone_a', 'old_stone_wall', scale=3, rough=0.85),
              L.pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85)), windows_lit=True)
for m in bpy.data.objects['cottage_snow'].modifiers:
    if m.type == 'SUBSURF': m.levels = 0; m.render_levels = 0
bpy.data.objects['cottage_w01'].data.materials[0] = L.glow('window_near', (1.0, 0.6, 0.25), 2.2)
bpy.context.view_layer.update()
sill = bpy.data.objects['cottage_ws01']; SILL_TOP = sill.matrix_world.translation.z + 0.06
SP = sill.matrix_world.translation.copy()
frost = L.pbr('frost', rgb=(0.9, 0.94, 1.0), rough=0.45)
fr = L.box('sill_frost', (1.16, 0.34, 0.03), (0, 0, 0), frost, bevel=0.01); fr.parent = sill; fr.location = (0, 0, 0.07)
for k in range(5):                                         # little icicles under the sill
    ic = L.cyl(f'sill_ice{k}', 0.016, 0.0, 0.09 + 0.05 * (k % 2), (0, 0, 0), L.pbr('ice', rgb=(0.75, 0.85, 0.95)), seg=6, rot=(math.pi, 0, 0))
    ic.parent = sill; ic.location = (-0.45 + k * 0.22, -0.12, -0.1)
# snow drifted against the walls
snowm = L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
for k, p in enumerate([S + FWD * 1.4 - LEFT * 0.1, S - FWD * 1.0 - LEFT * 0.05, Vector((EF + 0.3, NF + 0.3, 0)), Vector((TX + 1.6, NF + 0.25, 0)), Vector((TX - 1.9, NF + 0.25, 0))]):
    r = 0.42 + 0.08 * (k % 3)
    L.sphere(f'drift{k}', r, (p.x, p.y, K.ground(p.x, p.y, top=3.0) - r * 0.5), snowm, scale=(1.5, 1.2, 0.55))

# ---- the cat on the sill (front = -Y; turned to the camera)
CAM0 = C0 + Vector((0, 0, 0.42))
cat = K.cat('cat', fur=(0.15, 0.16, 0.2))
cpos = Vector((SP.x, SP.y, SILL_TOP)) - LEFT * 0.0
crot = K.rot_to((CAM0 - cpos).xy) + rad(25)
cat['root'].location = cpos; cat['root'].rotation_euler = (0, 0, crot); cat['root'].scale = (1.15, 1.15, 1.15)
K.cat_key(cat, 1, head_down=1.0, eyes=0.15)
K.cat_key(cat, 16, head_down=1.0, eyes=0.15)
K.cat_key(cat, 19, head_down=0.9, eyes=0.6, turn=0)          # an ear-flick wake-up
for e in cat['ears']:
    e.keyframe_insert('rotation_euler', frame=17)
    e.rotation_euler.y *= 1.3; e.keyframe_insert('rotation_euler', frame=19)
    e.rotation_euler.y /= 1.3; e.keyframe_insert('rotation_euler', frame=21)
K.cat_key(cat, 22, head_down=0.0, eyes=1.25, tilt=18, turn=-20)     # head up, staring up at the light
K.cat_key(cat, 28, head_down=0.0, eyes=1.45, tilt=30, turn=-30)     # follows it right to left
K.cat_key(cat, 34, head_down=0.0, eyes=1.45, tilt=32, turn=-40)
K.cat_key(cat, 40, head_down=0.0, eyes=1.5, tilt=26, turn=-48)
K.cat_key(cat, 49, head_down=0.0, eyes=1.4, tilt=22, turn=-44)

# ---- the old villager: walks slowly in with her cane, stops, looks up, eyes go wide
V = L.villager(0); Q2.neck_rig(V)
cane = K.cane('cane'); cane.parent = V.root
HZ = 0.56 * V.h                                           # hand height on the crook
cane.scale = (1, 1, HZ / 0.88)
CANE = Vector((-V.tw * 0.95, -0.13, 0.0))
P0 = C0 + FWD * 8.4 + RIGHT * 2.6; P1 = C0 + FWD * 5.9 + RIGHT * 1.05
face_to = lambda p: K.rot_to((CAM0 - p).xy)
WALK_END = 15
def v_key(f, p, rot, legs, armL, expr, head=(0, 0), lean=4.0, eyes=1.0, look_up=0.0):
    p = Vector((p.x, p.y, K.ground(p.x, p.y, top=3.0)))
    V.place(p, rot); V.root.rotation_euler.x = rad(lean)
    hand = CANE + Vector((0, -0.04, HZ * 1.0))
    armR = (Q1.shoulders(V)['R'] + Vector((-0.06 * V.h, -0.06, -0.12 * V.h)), hand)
    V.pose(armL=armL, armR=armR, legL=legs[0], legR=legs[1]); V.expr(expr)
    Q1.look(V, 0.0, look_up)
    for side in 'LR':
        e = V.face['eye' + side]; e.scale = (1.0 * eyes, 0.45, 1.25 * eyes)
    V.key(f); Q2.key_head(V, f, back=head[0], turn=head[1])
for f in range(1, WALK_END + 1):                          # slow shuffle: ~1.4 steps over 15 frames
    u = (f - 1) / (WALK_END - 1); e = u * (2 - u)          # decelerating to a stop
    p = P0.lerp(P1, e); d = (P1 - P0).xy
    ph = 0.75 * e * 1.9
    legs = Q1.walk_legs(V, ph, 0.07 * V.h * (1 - 0.6 * u), lift=0.035 * V.h)
    aL, _ = K.walk_arms(V, ph, 0.05)
    rot = K.rot_to(d) + ((face_to(P1) - K.rot_to(d) + math.pi) % math.tau - math.pi) * Q2.ease((u - 0.5) * 2)
    v_key(f, p, rot, legs, aL, 'neutral', head=(0, 8 * u))
stand = Q1.stand_legs(V, 0.03)
REST_L = (Q1.shoulders(V)['L'] + Vector((0.06 * V.h, -0.02, -0.14 * V.h)), Q1.shoulders(V)['L'] + Vector((0.07 * V.h, -0.06, -0.27 * V.h)))
HAND_HEART = (Q1.shoulders(V)['L'] + Vector((0.02 * V.h, -0.12, -0.1 * V.h)), Vector((0.02, -V.td * 0.75, V.torso_top - 0.07 * V.h)))
R1 = face_to(P1) - rad(14)
v_key(18, P1, R1, stand, REST_L, 'neutral', head=(10, -6), lean=2, look_up=0.1)       # glances up at the flash
v_key(22, P1, R1, stand, REST_L, 'worried', head=(24, -10), lean=-2, look_up=0.2, eyes=1.25)
v_key(25, P1, R1, stand, HAND_HEART, 'worried', head=(28, -10), lean=-4, look_up=0.24, eyes=1.6)   # eyes go wide
v_key(31, P1, R1, stand, HAND_HEART, 'worried', head=(30, -14), lean=-4, look_up=0.24, eyes=1.65)
v_key(37, P1, R1, stand, HAND_HEART, 'worried', head=(30, -22), lean=-4, look_up=0.24, eyes=1.65)  # follows it left
v_key(43, P1, R1, stand, HAND_HEART, 'smile', head=(28, -24), lean=-3, look_up=0.22, eyes=1.55)
v_key(49, P1, R1, stand, HAND_HEART, 'smile', head=(27, -22), lean=-3, look_up=0.22, eyes=1.5)

# ---- the stripe of reflected sunlight: sweeps right -> left across the tower, flickers and disappears
st = K.stripe_light('stripe', cone=float(os.environ.get('STRIPE_CONE', '0.45')), stretch=float(os.environ.get('STRIPE_STRETCH', '30')))
TGT = Vector((TX, NF, 14.0))
SRC = TGT + Vector((15.0, 13.0, 20.0))
beam = (TGT - SRC).normalized(); lat = beam.cross(Vector((0, 0, 1))).normalized()
SWEEP = [(14, -4.2, 0.0), (16, -3.6, 1.0), (19, -2.6, 0.85), (21, -1.9, 0.25), (23, -1.3, 1.0), (26, -0.4, 0.9),
         (28, 0.2, 0.15), (29, 0.5, 0.95), (32, 1.4, 1.0), (34, 2.0, 0.3), (36, 2.6, 0.9), (38, 3.2, 0.5), (40, 3.7, 0.0)]
E_MAX = float(os.environ.get('STRIPE_E', '650000'))
for f, off, e in [(1, -4.2, 0.0)] + SWEEP + [(FRAMES, 3.7, 0.0)]:
    off = -(off + 0.25) * 0.52                           # +2 (NW end of the north face, screen right) -> -2 (NE corner)
    K.aim_stripe(st, SRC + lat * off, TGT + lat * off)
    st.keyframe_insert('location', frame=f); st.keyframe_insert('rotation_euler', frame=f)
    st.data.energy = E_MAX * e; st.data.keyframe_insert('energy', frame=f)

# a cold sky fill so the shadow side keeps its stone detail
L.key_light(Vector((TX + 1, NF + 1, 3.0)), (0.6, 1.0, 0.4), dist=16, size=10, energy=900, color=(0.75, 0.85, 1.0))

# ---- camera: worm's-eye at the tower foot, slowly pushing in and tilting up
cam = L.camera((0, 0, 0), (0, 1, 0), lens=18)
for f in range(1, FRAMES + 1):
    u = Q2.ease((f - 1) / (FRAMES - 1)) * 0.75 + 0.25 * (f - 1) / (FRAMES - 1)
    loc = CAM0 + FWD * 0.7 * u + Vector((0, 0, 0.1 * u))
    look = Vector((TX + 0.6, TY + 1.4, 9.0)).lerp(Vector((TX + 0.3, TY + 1.0, 11.5)), u)
    Q2.cam_key(cam, f, loc, look, lens=18, focus=cpos + Vector((0, 0, 0.25)), fstop=2.8)
L.smooth_keys()
for fc in K.Q4.fcurves(st.data.animation_data.action) if st.data.animation_data else []:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
L.anim_setup(FRAMES)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if mode == 'anim':
    L.render_anim(os.path.join(D, 'renders', 'tmp', 'shot08'), 'f')
else:
    f = KEYF[mode] if mode in KEYF else int(mode)
    s.frame_set(f)
    if os.environ.get('DBG'):
        bpy.context.view_layer.update(); print('DBG stripe', st.matrix_world.translation, st.matrix_world.to_3x3() @ Vector((0, 0, -1)), st.data.energy, st.scale[:]); sys.exit()
    out = os.path.join(D, 'renders', f'shot08-{mode}.jpg') if mode in KEYF else os.path.join(D, 'renders', 'tmp', f'shot08-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
