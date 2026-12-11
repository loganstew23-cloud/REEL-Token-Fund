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
# (shot 9 continuity: his own joke shades are already pushed up on his head; he pulls them down over his eyes)
h = rv.h
SHIELD = ((-0.62, -0.25, 1.25), (-0.12, -0.5, 1.68))            # forearm flat over the brows like a visor (eyes stay visible)
SHIELD2 = ((-0.61, -0.26, 1.23), (-0.14, -0.5, 1.66))
HIP_L = ((0.33, 0.02, 0.98), (0.19, -0.11, 0.78))
HIP_R = ((-0.33, 0.02, 0.98), (-0.19, -0.11, 0.78))
G = Q.glasses_on_face(rv); GH = Q.glasses_on_head(rv)          # on the eyes / pushed up on the head (head space)
HOLD = V((0.24, 0.02, 0))                                       # a hand holds each outer lens edge
flat = (1.9, 1.0, 0.5)
Q2.neck_rig(rv)
sh = cast['rival_shades']; Q2.parent_keep(sh, rv.neck_off, GH); sh.rotation_euler = Q.HEAD_ROT

def rkey(f, armL=None, armR=None, face='squint', slump=0.0, visor=False):
    Q.pose_true(rv, armL=armL, armR=armR); rv.expr(face)
    rv.root.rotation_euler = (rad(slump), 0, Q.RIVAL_ROT); rv.root.location = R0 + V((0, 0, -0.012 * slump / 6))
    rv.limb['handR'].scale = flat if visor else (1, 1, 1)
    rv.key(f)

def gkey(f, loc, rot):
    sh.location = loc; sh.rotation_euler = rot
    sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_euler', frame=f)

up_l = GH + V((-0.03, -0.02, 0.02))                             # where the hand grabs the shades on his head
mid = G.lerp(GH, 0.45) + V((0, -0.1, 0.0)); mid_rot = (rad(-16), 0, 0)
rkey(1, HIP_L, SHIELD, visor=True)
rkey(6, HIP_L, SHIELD2, visor=True)
rkey(11, HIP_L, SHIELD, visor=True)
rkey(15, None, ((-0.34, -0.16, 0.95), (-0.24, -0.2, 0.72)), slump=6)       # sigh: arm drops, body sags
rkey(20, None, None, slump=7)
rkey(24, HIP_L, ((-0.62, -0.34, 1.62), tuple(up_l - HOLD)), slump=1)       # reaches up for the shades on his head
rkey(29, HIP_L, ((-0.6, -0.36, 1.5), tuple(mid - HOLD)))                     # pulls them down ...
rkey(33, ((0.58, -0.3, 1.32), tuple(G + V((0.24, 0.03, 0)))), ((-0.58, -0.3, 1.32), tuple(G - HOLD + V((0, 0.03, 0)))), face='neutral')
rkey(37, ((0.58, -0.3, 1.34), tuple(G + V((0.24, 0.02, 0.01)))), ((-0.58, -0.3, 1.34), tuple(G - HOLD + V((0, 0.02, 0.01)))), face='neutral')
rkey(43, HIP_L, HIP_R, face='neutral')                                       # ... and puts his hands on his hips: too cool
rkey(50, HIP_L, HIP_R, face='smile')
rkey(FR, HIP_L, HIP_R, face='smile')
Q2.key_head(rv, 1, back=-10); Q2.key_head(rv, 12, back=-12); Q2.key_head(rv, 20, back=-5, side=4); Q2.key_head(rv, 24, back=0)
Q2.key_head(rv, 43, back=0); Q2.key_head(rv, 50, back=6, side=-3); Q2.key_head(rv, FR, back=6, side=-3)
gkey(1, GH, Q.HEAD_ROT); gkey(24, GH, Q.HEAD_ROT); gkey(29, mid, mid_rot); gkey(33, G + V((0, -0.02, 0)), (0, 0, 0)); gkey(37, G, (0, 0, 0)); gkey(FR, G, (0, 0, 0))

# ---------------------------------------------------------------- the mayor: smiles, then tips his hat
hat = Q2.hat('mayor_hat'); hat.parent = my.root
HAT = Q2.hat_on_head(my)
my.expr('smile')
def mkey(f, armR=None, hat_loc=HAT, hat_rot=(0, 0, 0), face='smile'):
    Q.pose_true(my, armR=armR); my.expr(face); my.key(f)
    hat.location = hat_loc; hat.rotation_euler = tuple(rad(a) for a in hat_rot)
    hat.keyframe_insert('location', frame=f); hat.keyframe_insert('rotation_euler', frame=f)
mkey(1); mkey(26)
mkey(32, ((-0.42, -0.3, 1.18), (-0.13, -0.25, HAT.z + 0.02)))
mkey(38, ((-0.45, -0.34, 1.28), (-0.16, -0.29, HAT.z + 0.15)), HAT + V((-0.03, -0.06, 0.13)), (-24, 0, 8), face='proud')
mkey(44, ((-0.42, -0.3, 1.18), (-0.13, -0.25, HAT.z + 0.02)))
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
FW, RT = Q.VIEW_F, Q.VIEW_R
def cpos(d, l, z): return R0 - FW * d + RT * l + V((0, 0, z))
cam, tgt, fo = Q.cam_rig(cpos(5.7, 0.3, 1.45), R0 + RT * -0.55 + V((0, 0, 1.2)), lens=36, fstop=2.8, focus=R0 + V((0, 0, 1.55)) - FW * 0.3)
spm = Q.flare_mat('Sparkle', (1.0, 0.93, 0.75), strength=9, star=1.0)
rnd = random.Random(12)
for k in range(70):
    p = R0 + FW * rnd.uniform(-2.0, 9.0) + RT * rnd.uniform(-4.5, 4.5)      # in view, never right under the lens; p.z = Q.sq_z() + 0.03
    sp = Q.flare(f'sparkle{k}', 0.05, p, cam=cam, mat=spm)
    ph = rnd.randrange(0, 8)
    for f in range(1 + ph, FR + 1, 8):
        for df, sc in ((0, 0.0), (2, rnd.uniform(0.05, 0.11)), (4, 0.0)):
            if f + df <= FR: sp.scale = (sc,) * 3; sp.keyframe_insert('scale', frame=f + df)

# ---------------------------------------------------------------- camera: slow push in on the rival (and the mayor beside him)
Q.cam_key(cam, tgt, 1, cpos(5.7, 0.3, 1.45), R0 + RT * -0.55 + V((0, 0, 1.2)), lens=36)
Q.cam_key(cam, tgt, 30, cpos(4.2, 0.1, 1.5), R0 + RT * -0.6 + V((0, 0, 1.3)), lens=33)
Q.cam_key(cam, tgt, FR, cpos(3.0, -0.2, 1.55), R0 + RT * -0.68 + V((0, 0, 1.36)), lens=31)

L.smooth_keys()

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(R, 'tmp', 'shot' + NN), 'shot' + NN)
else:
    f = int(mode) if mode.isdigit() else Q.frame_for(mode, FR, b=30)
    s.frame_set(f)
    out = os.path.join(R, f'shot{NN}-{mode}.jpg') if not mode.isdigit() else os.path.join(R, 'tmp', f'shot{NN}-f{f:02d}.jpg')
    L.render(out); print('wrote', out)
