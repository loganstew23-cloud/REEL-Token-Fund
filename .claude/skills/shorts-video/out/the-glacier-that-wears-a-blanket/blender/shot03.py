"""SHOT 3 (9.83-14.52 s, 56 frames): The rival owner laughs from his balcony, "Careful, your glacier might catch a cold."
His wooden hotel balcony, late morning; the white-blanketed half of the glacier behind. Camera low on the meadow (east-south-east
of the balcony, so the view runs past the hotel's west corner to her white glacier), looking up, slow push-in.
Acting (snappy, 12 fps keys; anticipation, overshoot, hold): leans on the rail with a grin -> jabs a thumb-point back over his
shoulder at the blanketed glacier -> throws his head back and laughs, belly shaking, hand on belly -> wags his finger ("careful")
while talking -> wipes a tear from his eye with a knuckle, still chuckling.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q1 as K
import bpy
from mathutils import Vector, Matrix
T = W.T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 56; KEYF = dict(a=1, b=28, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(caves=False)
T.anim_setup(FRAMES)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- where the balcony really is (evaluated meshes)
hx, hy = W.HIS_HOTEL
deck = K.ray_hit((hx - 3.0, hy - 6.9, 60.0), (0, 0, -1), ('his_hotel_deck',))
rail = K.ray_hit((hx - 3.0, hy - 7.6, 60.0), (0, 0, -1), ('his_hotel_rail',))
DECK_Z, RAIL_Z = deck.z, rail.z
RAIL_Y = hy - 7.6 + 0.07                                   # inner face of the rail
print('deck', DECK_Z, 'rail', RAIL_Z)

rv = W.rival(); T.neck_rig(rv)
FACE = Vector((0.78, -0.62, 0)).normalized()               # 3/4 to the camera, belly towards the rail
RZ = T.rot_to(FACE)
P = Vector((hx - 3.75, RAIL_Y + 0.42, DECK_Z))
GLACIER = Vector((-35.0, 25.0, 14.0))                      # middle of her white half, behind him over his left shoulder
tear = K.tear(rv, 'rival_tear', side='L')

def loc_of(world_pt):
    """World point -> rival root space (he never leans, so a plain rotation)."""
    return Matrix.Rotation(-RZ, 3, 'Z') @ (Vector(world_pt) - P)

h = rv.h; sh = T.shoulders(rv); tt = rv.torso_top; td = rv.td
RAIL_L = loc_of((P.x + 0.3, RAIL_Y - 0.03, RAIL_Z + 0.03)); RAIL_R = loc_of((P.x - 0.22, RAIL_Y - 0.03, RAIL_Z + 0.03))
POINT_GL = Vector((-0.85, 0.3, 0.55)).normalized()       # right arm out and up over the rail, at her white glacier (screen left)
POINT_WAG = Vector((-0.3, -0.85, 0.48)).normalized()      # index finger raised at the camera ("careful...")
eye_L = rv.surf(0.42, 0.02, 0.05)
UP = Vector((0, 0, 0.16))

def lean_arm(side, hand):
    sx = 1 if side == 'L' else -1
    return T.arm_to(rv, side, hand, bend=(sx * 1.0, 0.2, -0.6))

def point(side, d, reach=1.0):
    e, hd = T.point_arm(rv, side, d, reach); return (e + Vector((0, 0, -0.03)), hd)

# Track: R = pointing / rail-pounding / finger-wag arm, L = rail / tear-wiping arm.
# Beats in 12 fps keys (snappy: 1-2 key anticipation, overshoot, hold); the camera alone moves slowly.
A = T.Track()
A.add(1, L=lean_arm('L', RAIL_L), R=lean_arm('R', RAIL_R), back=-4.0, turn=6.0, du=0.0)
A.add(3, R=lean_arm('R', RAIL_R + Vector((0.03, 0.04, -0.05))), back=-7.0, turn=2.0)        # anticipation: dips onto the rail
A.add(5, R=point('R', (POINT_GL + Vector((-0.1, 0.05, 0.15))).normalized(), 1.06), turn=-16.0, back=2.0, du=-0.18)  # jab, overshoot
A.add(6, R=point('R', POINT_GL, 1.0), turn=-12.0)
A.add(8, turn=-12.0, du=-0.18)
A.add(10, R=point('R', POINT_GL, 1.0), turn=4.0, back=-2.0, du=0.0)                          # looks back at us: get it?
A.add(11, back=-9.0, turn=2.0)                                                                # anticipation: chin tucks
A.add(13, back=19.0, turn=-2.0, R=lean_arm('R', RAIL_R + UP * 1.6))                           # head thrown back (overshoot)
A.add(15, back=14.0)
A.add(26, back=13.0)
A.add(28, back=-5.0, turn=-6.0, R=point('R', (POINT_WAG + Vector((-0.2, 0, 0))).normalized(), 0.85))   # snaps forward to the camera
A.add(29, back=-2.0, turn=-4.0)
A.add(41, back=-1.0, R=point('R', POINT_WAG, 0.85), L=lean_arm('L', RAIL_L))
A.add(43, R=lean_arm('R', RAIL_R), L=lean_arm('L', RAIL_L + Vector((0.02, 0.03, -0.04))), back=2.0)  # anticipation
A.add(45, L=(Vector((0.34, -td * 0.9 - 0.06, tt + 0.02 * h)), eye_L + Vector((0.05, -0.07, -0.03))), back=5.0, turn=8.0)
A.add(48, L=(Vector((0.3, -td * 0.9 - 0.05, tt + 0.03 * h)), eye_L + Vector((-0.07, -0.08, 0.03))))   # wipes across the eye
A.add(51, L=lean_arm('L', RAIL_L), back=6.0, turn=4.0)
A.add(56, back=5.0, turn=2.0)

def mouth(f):
    if f < 11: return 'grin'
    if f < 28: return 'laugh' if (f // 2) % 2 == 0 or f < 16 else 'grin'
    if f < 42: return ['laugh', 'grin', 'smile', 'grin'][(f // 2) % 4]          # talking: "Careful, your glacier..."
    return 'grin' if f % 4 < 2 else 'smile'

for f in range(1, FRAMES + 1):
    g = A.get(f)
    laughing = 13 <= f <= 27; chuckle = f >= 44
    rv.place(P, RZ)
    armL = g['L']; armR = g['R']
    if 28 <= f <= 41:                                     # finger wag left-right every 2 keys
        wag = 0.18 if (f // 2) % 2 == 0 else -0.18
        armR = point('R', (POINT_WAG + Vector((wag, 0, 0))).normalized(), 0.85)
    if 14 <= f <= 26:                                     # pounds the rail with his fist while he laughs
        armR = lean_arm('R', RAIL_R + (UP * 1.6 if f % 2 == 0 else Vector((0, 0, 0.02))))
    legL, legR = T.stand_legs_spread(rv, 0.04, 0.02 if laughing else 0.0)
    T.pose_true(rv, armL=armL, armR=armR, legL=legL, legR=legR)
    m = mouth(f)
    if m == 'laugh': T.happy_laugh(rv)
    else: rv.expr(m)
    if laughing:                                          # laughing eyes: squeezed shut to happy slits
        for sd in 'LR': rv.face['eye' + sd].scale = (1.4, 0.45, 0.25)
    T.look(rv, g['du'], 0.05 if 5 <= f <= 9 else 0.0)
    rv.key(f)
    # laugh: shoulders + belly bounce on every key (on/off), head bobbing with them
    bz = (0.035 if f % 2 == 0 else -0.01) if laughing else ((0.015 if f % 2 == 0 else 0.0) if chuckle or 28 <= f <= 41 else 0.0)
    bs = (1.07 if f % 2 == 0 else 0.97) if laughing else 1.0
    K.key_extra(rv.torso, f, loc=Vector((0, 0, tt - 0.27 * h / 2 + bz)), scale=(bs, 1.0 + (bs - 1) * 1.3, 2.0 - bs))
    K.key_extra(rv.neck, f, loc=Vector((0, 0, tt + bz * 1.2)))
    T.key_head(rv, f, back=g['back'] + (2.5 if laughing and f % 2 == 0 else 0.0), turn=g['turn'], side=-3.0 if laughing else 0.0)
    # the tear: wells up while he laughs, gone after the wipe
    ts = 0.0 if f < 20 else (min(1.0, (f - 20) / 3.0) if f < 48 else 0.0)
    K.key_extra(tear, f, scale=(0.8 * ts, 0.6 * ts, 1.25 * ts))

# ---------------------------------------------------------------- light + camera (low on the meadow, looking up, slow push-in)
CHEST = P + Vector((0, 0, 1.45))
kl = T.key_light(CHEST, (0.85, -0.55, 0.45), dist=16, size=10, energy=1800); kl.visible_glossy = False
# The glacier is north of the hotel, so from the south the facade would fill the background. From east-south-east, in
# line with the hotel's west corner, the view runs past the corner: her far-west white fleece sits right behind him
# (long lens compresses it up to his size). Low camera, looking up, slow push-in with a little drift.
BACK = Vector((0.92, -0.39, 0)).normalized()
C0 = P + BACK * 17.0 + Vector((-0.3, -0.5, 0)); C1 = P + BACK * 12.5 + Vector((0.3, 0.2, 0))
cam, tgt, fo = T.cam_rig(C0, CHEST, lens=85, fstop=4.0)
for f in range(1, FRAMES + 1):
    l = (f - 1) / (FRAMES - 1); u = 0.3 * l + 0.7 * T.ease(l)
    c = C0.lerp(C1, u); c.z = K.floor_z(c.x, c.y) + 3.9
    look = CHEST + Vector((0, 0, 0.15))
    T.cam_key_rig(cam, tgt, f, c, look, lens=85 + 7 * u, fo=fo, focus=CHEST)
T.smooth_keys()

D = os.path.dirname(HERE); NN = '03'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
