"""SHOT 4 (13.43-17.42 s, 48 frames @ 12 fps): The rival laughs, "A mirror? Next he'll hang a lamp on the moon."
On his café terrace in full sun the rival throws his head back laughing and slaps the table, lifts the little table lamp up
at the pale daytime moon, then points across the valley at the EMPTY steel A-frame on the shadowed ledge; the townspeople at
the next table burst out laughing and clap. Camera: low, orbiting the table left to right and craning up to see the ledge.
usage: /opt/bpy/bin/python shot04.py -- <a|b|c|anim> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q2 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 48; KEYF = dict(a=4, b=24, c=44)
rad = math.radians

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
Q.airy(150.0, 1800.0, 0.7)   # shot 4 looks straight at the shadowed wall 700 m away: lift it towards the haze blue
L.sky(elev=34, azim=0, strength=0.7)   # extra sky fill: the shadowed south wall fills frame c
sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = L.terrain(); L.peaks()
L.village(); L.sunny_town()
L.village_shadow(sunl)
L.ledge()
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(26))
Q.bare_frame(pivot)                                   # continuity: the frame stands empty until shot 7
C = Q.cafe()
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26), (Q.CAFE_LOC, 40)])
# (lib.forest now renders whole upright trees: Q.fix_forest() not needed)
W = C['world']; z0 = C['z']
T0 = C['table'][0]; T1 = C['table'][1]; T2 = C['table'][2]

# the rival stood up from his chair: push it aside
ch = bpy.data.objects['cchair01']; ch.location = (0.2, -3.35, 0); ch.rotation_euler = (0, 0, rad(-40))

# ---- cast
R = L.rival(); Q.neck_rig(R)          # lib hair cap now covers the crown
RPOS = W((-1.0, -2.98, 0))
lampo = C['lamp']; LAMP0 = W((-1.0 - 0.2, -2.2 - 0.16, 0.76)); lampo.location = LAMP0
towns = []
for k, (p, rz) in enumerate(C['seats'][1]):
    t = Q.townsperson(k); Q.neck_rig(t); towns.append((t, p, rz))
for k, (p, rz) in enumerate(C['seats'][2][:2]):
    t = Q.townsperson(k + 3); Q.neck_rig(t); towns.append((t, p, rz))

# ---- rival acting (root space: -Y = forward, +X = his left)
def legs(): return Q.stand_legs(R, 1.1)
def R_key(f, armL, armR, expr, head=(0, 0), rot=0.0, lean=0.0, hop=0.0):
    R.place(RPOS + Vector((0, 0, hop)), math.pi + rad(rot)); R.root.rotation_euler.x = rad(lean)
    lL, lR = legs(); R.pose(armL=armL, armR=armR, legL=lL, legR=lR); R.expr(expr); R.key(f)
    Q.key_head(R, f, back=head[0], turn=head[1])

BELLY = ((0.3, -0.14, 0.92), (0.1, -0.2, 0.86))          # left hand clutching his belly while laughing
SLAP_UP = ((-0.34, -0.24, 1.2), (-0.26, -0.42, 1.4))
SLAP_DN = ((-0.3, -0.34, 0.98), (-0.16, -0.56, 0.79))     # right palm flat on the marble table top (0.76)
def lamp_hand_local():
    return Q.to_local(R, LAMP0 + Vector((0, 0, 0.14)))

for f, arm, back, lean, hop in [(1, SLAP_UP, 24, -8, 0.0), (3, SLAP_DN, 30, -6, 0.04), (5, SLAP_UP, 38, -14, 0.0),
                                (7, SLAP_DN, 30, -6, 0.04), (9, SLAP_UP, 38, -14, 0.0), (11, SLAP_DN, 24, -4, 0.03)]:
    R_key(f, BELLY, arm, 'laugh', head=(back, 0), lean=lean, hop=hop)
# reach for the lamp with the left hand
R_key(13, ((0.3, -0.2, 1.0), (0.2, -0.35, 1.0)), ((-0.3, -0.1, 0.85), (-0.3, -0.12, 0.6)), 'grin', head=(-8, 10), lean=3)
R.place(RPOS, math.pi); bpy.context.view_layer.update()
g = lamp_hand_local()
R_key(15, ((0.3, -0.32, 0.98), tuple(g)), ((-0.3, -0.1, 0.85), (-0.3, -0.12, 0.6)), 'grin', head=(-12, 8), lean=6)
# lift it high at the moon (his left = screen right) and waggle it mockingly
UP1 = ((0.42, -0.12, 1.75), (0.62, -0.2, 2.3)); UP2 = ((0.44, -0.1, 1.8), (0.66, -0.16, 2.38))
HIP = ((-0.34, 0.02, 0.95), (-0.17, 0.08, 0.78))           # right fist on his hip
R_key(19, UP1, HIP, 'grin', head=(14, -14), lean=-3)
R_key(22, UP2, HIP, 'laugh', head=(18, -16), lean=-4, hop=0.02)
R_key(25, UP1, HIP, 'grin', head=(16, -14), lean=-3)
R_key(28, UP2, HIP, 'laugh', head=(20, -16), lean=-5, hop=0.02)
# put it back down
R_key(32, ((0.3, -0.32, 0.98), tuple(g)), HIP, 'grin', head=(0, 0), lean=4)
# turn to his right and point back across the valley at the empty frame on the ledge, grinning over his shoulder at the camera
HIPL = ((0.34, 0.02, 0.95), (0.17, 0.08, 0.78))           # left fist on his hip
POINT = ((-0.16, -0.42, 1.34), (-0.1, -0.84, 1.56))       # right arm straight forward and up: on screen it aims at the ledge
POINT2 = ((-0.16, -0.42, 1.36), (-0.1, -0.84, 1.62))
R_key(36, HIPL, ((-0.3, -0.25, 1.15), (-0.2, -0.55, 1.3)), 'grin', head=(0, 30), rot=-60)
R_key(40, HIPL, POINT, 'laugh', head=(10, 55), rot=-90, lean=-4)
R_key(44, HIPL, POINT2, 'laugh', head=(18, 56), rot=-90, lean=-7, hop=0.03)
R_key(48, HIPL, POINT, 'laugh', head=(12, 55), rot=-90, lean=-4)

# the lamp: on the table, in his left hand 15-32, back on the table
def key_lamp(f, p): lampo.location = p; lampo.keyframe_insert('location', frame=f)
key_lamp(1, LAMP0); key_lamp(15, LAMP0)
for f, arm in ((19, UP1), (22, UP2), (25, UP1), (28, UP2)):
    s.frame_set(f); bpy.context.view_layer.update()
    hw = R.root.matrix_world @ Vector(arm[1])
    key_lamp(f, hw - Vector((0, 0, 0.13)))
key_lamp(32, LAMP0); key_lamp(48, LAMP0)

# ---- townspeople: chuckle, then burst out laughing and clap (hands meet every 2 frames)
for j, (t, p, rz) in enumerate(towns):
    lL, lR = Q.seated_legs(t)
    tt = t.torso_top; rest = ((0.2, -0.14, tt - 0.25), (0.1, -0.3, tt - 0.32))
    for f in (1, 12, 26):
        Q.sit_place(t, p, rz); t.pose(armL=rest, armR=((-0.2, -0.14, tt - 0.25), (-0.1, -0.3, tt - 0.32)), legL=lL, legR=lR)
        t.expr('smile' if f < 26 else 'grin'); t.key(f); Q.key_head(t, f, back=4 if f < 26 else 0, turn=(-1) ** j * 8)
    for f in range(29 + (j % 2), FRAMES + 1, 2):
        shut = ((f - 29 - (j % 2)) // 2) % 2 == 0
        Q.sit_place(t, p, rz)
        dx = 0.02 if shut else 0.16
        t.pose(armL=((0.2, -0.2, tt - 0.12), (dx, -0.34, tt - 0.05)), armR=((-0.2, -0.2, tt - 0.12), (-dx, -0.34, tt - 0.05)), legL=lL, legR=lR)
        Q.happy_laugh(t); t.key(f); Q.key_head(t, f, back=22 if shut else 14, turn=(-1) ** j * 6)

# ---- light
L.key_light(W((-1.0, -3.0, 1.2)), (0.25, 0.6, 0.75), dist=18, size=10, energy=9000)
L.key_light(W((-1.0, -3.0, 1.2)), (-0.3, -0.9, 0.35), dist=14, size=6, energy=2500, color=(1.0, 0.75, 0.5))   # sun rim

# ---- the moon, placed so the raised lamp sits right beside it in frame b
ORB_C = RPOS + Vector((0, 0, 1.2))
def cam_at(f):
    u = Q.ease((f - 1) / (FRAMES - 1)); v = Q.ease((f - 27) / 21)
    az = rad(38 - 23 * u)                                     # orbit NE -> N of the rival: the camera moves to its right
    r = 3.0 + 1.8 * v
    h = 0.95 + 2.05 * v                                       # low 'hero' angle, then crane up over the balustrade
    loc = ORB_C + Vector((math.sin(az) * r, math.cos(az) * r, h - 1.2))
    far = loc + Vector((math.sin(rad(-8)), -math.cos(rad(-8)), -math.tan(rad(7)))) * 10     # end: the valley, ledge right of centre
    look = (ORB_C + Vector((0, 0, 0.45))).lerp(far, v)
    lens = 26 + 12 * Q.ease((f - 28) / 20)
    return loc, look, lens
def horizon(o, azd):
    a = rad(azd); best = -90
    for k in range(1, 400):
        dd = k * 15.0; x = o.x + math.sin(a) * dd; y = o.y - math.cos(a) * dd
        best = max(best, math.degrees(math.atan2(L.height(x, y) - o.z, dd)))
    return best
s.frame_set(KEYF['b']); bpy.context.view_layer.update()
lb = lampo.matrix_world.translation + Vector((0, 0, 0.25)); cb, _, _ = cam_at(KEYF['b'])
d = (lb - cb).normalized(); az = math.atan2(d.x, -d.y); el = math.asin(d.z)
maz = math.degrees(az) - 3.0; mel = max(math.degrees(el) + 4.0, horizon(cb, maz) + 3.5)
moon = Q.moon_from(cb, maz, mel, dist=9000, size_deg=4.2, strength=1.7, alpha=0.97)
print('moon az/el', round(maz, 1), round(mel, 1), 'lamp el', round(math.degrees(el), 1), 'horizon', round(horizon(cb, maz), 1))

cam = L.camera((0, 0, 0), (0, 1, 0), lens=22)
for f in range(1, FRAMES + 1):
    loc, look, lens = cam_at(f)
    Q.cam_key(cam, f, loc, look, lens=lens, focus=RPOS + Vector((0, 0, 1.3)), fstop=4.0 if f < 30 else 5.6)
L.smooth_keys()
L.anim_setup(FRAMES)

out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(out_dir, 'tmp', 'shot04'), 'shot04')
else:
    s.frame_set(KEYF[mode] if mode in KEYF else int(mode))
    out = os.path.join(out_dir, f'shot04-{mode}.jpg') if mode in KEYF else os.path.join(out_dir, 'tmp', f'shot04-f{int(mode):02d}.jpg')
    L.render(out); print('wrote', out)
