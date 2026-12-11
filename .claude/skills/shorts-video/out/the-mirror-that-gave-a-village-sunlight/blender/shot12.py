"""SHOT 12 (42.75-47.40 s, 4.65 s, 56 frames @12 fps): "So the rival squints in the sunlit square and puts on his own joke sunglasses."
The square in a warm golden patch of reflected sun, the rest of the village in blue shadow. Camera pushes in on the rival:
he squints hard and shields his face, sighs, pulls his own joke sunglasses from his pocket and puts them on. Next to him the mayor
smiles and tips his hat. Villagers dance with their faces up to the light, children run round the fountain, the townspeople
pull their own sunglasses down.
usage: /opt/bpy/bin/python shot12.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L, kit_q4 as Q, kit_q2 as Q2

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FR = 56; NN = '12'; rad = math.radians; V = Vector

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; Q.threads1(s)
Q.world_base(ledge=True)
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(12.8))          # where shot 11 leaves it (far away on the mountain)
patch = Q.patch_light(); film = Q.gold_film()
L.anim_setup(FR)

cast = Q.square_cast()
rv, my = cast['rival'], cast['mayor']
R0 = rv.root.location.copy()
kl = L.key_light(R0 + V((0, 0, 1.3)), (0.08, -1.0, 0.7), energy=6000); kl.visible_glossy = False

# ---------------------------------------------------------------- the rival
h = rv.h
SHIELD = ((-0.56, -0.36, 1.44), (-0.07, -0.5, 1.69))                # forearm flat over the brows like a visor (eyes stay visible)
SHIELD2 = ((-0.55, -0.37, 1.42), (-0.09, -0.5, 1.67))
HIP_L = ((0.33, 0.02, 0.98), (0.19, -0.11, 0.78))
POCKET = ((-0.31, -0.06, 0.93), (-0.17, -0.17, 0.76))
G = Q.glasses_on_face(rv)                                       # bridge over the eyes (root space)
HOLD = V((0.21, 0, 0))                                          # hand holds the right lens edge
hands = {28: V((-0.30, -0.36, 1.00)), 34: V((-0.30, -0.50, 1.36)), 40: G - HOLD + V((-0.03, 0.02, 0)), 44: G - HOLD + V((-0.03, 0.03, 0))}
flat = (1.9, 1.0, 0.5)

def rkey(f, armL=None, armR=None, face='squint', slump=0.0, visor=False):
    Q.pose_true(rv, armL=armL, armR=armR); rv.expr(face)
    rv.root.rotation_euler = (rad(slump), 0, rad(4)); rv.root.location = R0 + V((0, 0, -0.012 * slump / 6))
    rv.limb['handR'].scale = flat if visor else (1, 1, 1)
    rv.key(f)

rkey(1, HIP_L, SHIELD, visor=True)
rkey(6, HIP_L, SHIELD2, visor=True)
rkey(10, HIP_L, SHIELD, visor=True)
rkey(14, None, ((-0.3, -0.12, 0.95), (-0.22, -0.16, 0.7)), slump=6)        # sigh: shoulders and arm drop, body sags
rkey(19, None, None, slump=7)
rkey(24, None, POCKET, slump=2)                                              # hand into the pocket
rkey(28, None, ((-0.42, -0.2, 0.95), tuple(hands[28])))                      # ... and out with the shades
rkey(34, ((0.36, -0.12, 1.02), (0.3, -0.3, 1.2)), ((-0.44, -0.28, 1.2), tuple(hands[34])))
rkey(40, ((0.5, -0.26, 1.3), tuple(G + HOLD + V((0.03, 0.02, 0)))), ((-0.5, -0.26, 1.3), tuple(hands[40])))
rkey(44, ((0.5, -0.26, 1.3), tuple(G + HOLD + V((0.03, 0.03, 0)))), ((-0.5, -0.26, 1.3), tuple(hands[44])), face='neutral')
rkey(49, HIP_L, ((-0.33, 0.02, 0.98), (-0.19, -0.11, 0.78)), face='neutral')  # hands on hips: too cool for the sun
rkey(FR, HIP_L, ((-0.33, 0.02, 0.98), (-0.19, -0.11, 0.78)), face='smile')
Q2.key_head(rv, 1, back=-10); Q2.key_head(rv, 12, back=-12); Q2.key_head(rv, 19, back=-4, side=4); Q2.key_head(rv, 24, back=0)
Q2.key_head(rv, FR, back=0)

sh = Q.sunglasses('rival_shades', s=1.0); sh.parent = rv.root
def gkey(f, loc, rot=(0, 0, 0), sc=1.0):
    sh.location = loc; sh.rotation_euler = tuple(rad(a) for a in rot); sh.scale = (sc,) * 3
    for p in ('location', 'rotation_euler', 'scale'): sh.keyframe_insert(p, frame=f)
gkey(1, V((-0.1, -0.04, 0.8)), (90, 0, 0), 0.0)
gkey(24, V((-0.1, -0.04, 0.8)), (90, 0, 0), 0.0)
gkey(25, V((-0.1, -0.04, 0.8)), (90, 0, 0), 0.35)               # still inside the coat
gkey(28, hands[28] + HOLD, (25, 0, -15))
gkey(34, hands[34] + HOLD, (10, 0, -6))
gkey(40, G + V((0, -0.06, 0.0)), (0, 0, 0))
gkey(44, G, (0, 0, 0))
gkey(FR, G, (0, 0, 0))

# ---------------------------------------------------------------- the mayor: smiles, then tips his hat
hat = Q2.hat('mayor_hat'); hat.parent = my.root
HAT = Q2.hat_on_head(my)
my.expr('smile')
def mkey(f, armR=None, hat_loc=HAT, hat_rot=(0, 0, 0), face='smile'):
    Q.pose_true(my, armR=armR); my.expr(face); my.key(f)
    hat.location = hat_loc; hat.rotation_euler = tuple(rad(a) for a in hat_rot)
    hat.keyframe_insert('location', frame=f); hat.keyframe_insert('rotation_euler', frame=f)
mkey(1); mkey(26)
mkey(32, ((-0.42, -0.14, 1.2), (-0.17, -0.13, HAT.z + 0.02)))
mkey(38, ((-0.46, -0.18, 1.3), (-0.2, -0.17, HAT.z + 0.15)), HAT + V((-0.03, -0.06, 0.13)), (-24, 0, 8), face='proud')
mkey(44, ((-0.42, -0.14, 1.2), (-0.17, -0.13, HAT.z + 0.02)))
mkey(50); mkey(FR)

# ---------------------------------------------------------------- villagers dance, faces up to the light; children run
for i, t in enumerate(cast['dancers']):
    t.expr(['laugh', 'smile', 'laugh'][i % 3])
    Q.dance_keys(t, 1 + i % 3, FR, t.root.location.copy(), rot=t.root.rotation_euler.z, step=3, phase=i, style=i % 3)
    if i % 3 == 2: Q2.key_head(t, 1, back=20)
    elif i % 3 == 0: Q2.key_head(t, 1, back=8)
for i, t in enumerate(cast['kids']):
    t.expr('laugh'); Q.run_keys(t, 1, FR, Q.kid_path(i), step=2, phase=i)

# ---------------------------------------------------------------- townspeople: shading their eyes, then pull their shades down
for k, (t, g) in enumerate(zip(cast['towns'], cast['town_shades'])):
    f0 = 26 + 3 * k; up, rot_up = g.location.copy(), g.rotation_euler.copy()
    t.expr('squint'); Q.pose_true(t, armL=Q.arms_folded(t)['armL'], armR=Q.shade_eyes(t, -1)); t.key(1); t.key(f0 - 4)
    gh = Q.glasses_on_head(t); hand_up = V((-0.1 * t.h, gh.y - 0.02, gh.z))
    Q.pose_true(t, armL=Q.arms_folded(t)['armL'], armR=(V((-(t.r + 0.15 * t.h), -0.14 * t.h, t.head_z + 0.05 * t.h)), hand_up)); t.key(f0)
    gf = Q.glasses_on_face(t)
    Q.pose_true(t, armL=Q.arms_folded(t)['armL'], armR=(V((-(t.r + 0.15 * t.h), -0.16 * t.h, t.head_z - 0.02 * t.h)), V((-0.13 * t.h, gf.y - 0.03, gf.z)))); t.expr('neutral'); t.key(f0 + 6)
    Q.pose_true(t, **Q.arms_folded(t)); t.expr('worried'); t.key(f0 + 12); t.key(FR)
    for f, loc, rot in ((1, up, rot_up), (f0, up, rot_up), (f0 + 6, gf, (0, 0, 0)), (FR, gf, (0, 0, 0))):
        g.location = loc; g.rotation_euler = rot
        g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- snow sparkles twinkling in the light
cam, tgt, fo = Q.cam_rig(R0 + V((1.3, -5.6, 1.45)), R0 + V((-0.5, 0, 1.25)), lens=36, fstop=2.8, focus=R0 + V((0, -0.3, 1.55)))
spm = Q.flare_mat('Sparkle', (1.0, 0.93, 0.75), strength=9, star=1.0)
rnd = random.Random(12)
for k in range(70):
    p = R0 + V((rnd.uniform(-5, 6), rnd.uniform(-1.2, 9), 0))      # never right under the lens; p.z = Q.sq_z() + 0.03
    if (p.xy - V((0, -30))).length < 3.0: continue                 # not on the fountain
    sp = Q.flare(f'sparkle{k}', 0.05, p, cam=cam, mat=spm)
    ph = rnd.randrange(0, 8)
    for f in range(1 + ph, FR + 1, 8):
        for df, sc in ((0, 0.0), (2, rnd.uniform(0.05, 0.11)), (4, 0.0)):
            if f + df <= FR: sp.scale = (sc,) * 3; sp.keyframe_insert('scale', frame=f + df)

# ---------------------------------------------------------------- camera: slow push in on the rival (and the mayor beside him)
Q.cam_key(cam, tgt, 1, R0 + V((1.3, -5.6, 1.45)), R0 + V((-0.55, 0, 1.2)), lens=36)
Q.cam_key(cam, tgt, 30, R0 + V((0.85, -4.1, 1.5)), R0 + V((-0.6, 0, 1.3)), lens=33)
Q.cam_key(cam, tgt, FR, R0 + V((0.45, -3.0, 1.55)), R0 + V((-0.68, 0, 1.36)), lens=31)

L.smooth_keys()

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(R, 'tmp', 'shot' + NN), 'shot' + NN)
else:
    f = int(mode) if mode.isdigit() else Q.frame_for(mode, FR, b=30)
    s.frame_set(f)
    out = os.path.join(R, f'shot{NN}-{mode}.jpg') if not mode.isdigit() else os.path.join(R, 'tmp', f'shot{NN}-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
