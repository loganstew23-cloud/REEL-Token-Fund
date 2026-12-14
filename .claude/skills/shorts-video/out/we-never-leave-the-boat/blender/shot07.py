"""SHOT 07 (24.52-27.86 s): We drink what drips off the pipes. It tastes like rust.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
fr 1-14  Louis, up on a crate by the bunks, holds a tin cup high under the leaky rusty pipe joint; brown drops plip into it.
fr 14-25 he brings it down and drinks it in one gulp (head back).
fr 26-40 'It tastes like rust': he gags - eyes squeezed shut, tongue out, whole body shudders, cup shaking. Camera pushes in."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 40; KEYF = dict(a=1, b=19, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=True)
K.fix_boiler(H, gauge_light=False); K.door_wide(H); K.furnace_bunk(H)
# a second rusty, leaking joint on the same LeakPipe, clear of the bunk tower (W's joint at y -2.4 is boxed in by the bunks)
JY = -0.3
T.cyl('LeakJoint2', 0.37, 0.37, 0.4, (-14.6, JY, 3.2), B.mat('Rusty', '#8a4a2f', rough=0.8), seg=12, rot=(rad(90), 0, 0)).parent = H['root']
for k, dy in enumerate((-0.16, 0.16)):
    T.cyl(f'LeakBolt{k}', 0.41, 0.41, 0.06, (-14.6, JY + dy, 3.2), B.mat('Rivet', '#4a2a1f'), seg=12, rot=(rad(90), 0, 0)).parent = H['root']
T.sphere('RustDrip', 0.06, (-14.6, JY, 2.86), B.mat('RustWater', '#8a5a2a', rough=0.15), (1, 1, 1.5), seg=10, ring=6).parent = H['root']
DRIP = Vector((-14.6, JY, 2.8))
# rust: brown stain running down the wall under the joint + a rusty puddle on the floor
for k, (dy, w, ln) in enumerate(((-0.12, 0.09, 1.9), (0.02, 0.14, 2.6), (0.15, 0.07, 1.4), (0.27, 0.05, 0.9))):
    T.box(f'RustStain{k}', (0.04, w, ln), (-14.97, JY + dy, 2.95 - ln / 2), B.mat('RustStain', '#4e2618', rough=0.9)).parent = H['root']
T.cyl('RustPuddle', 0.5, 0.5, 0.02, (-13.9, JY - 0.9, 0.01), B.mat('RustWater', '#8a5a2a', rough=0.15), seg=18).parent = H['root']
CR = (-14.45, JY + 0.47, 0.0); K.crate('Crate', CR, (0.75, 0.62, 0.5), H['root'])
TOP = Vector((CR[0], CR[1], 0.5))

L = W.louis(); cup, water = K.big_cup(L)
water.location.z = 0.07
T.anim_setup(FRAMES)
RZ = 90
REACH = dict(la=(20, 25), le=30, ra=(172, 8, 0), re=8, head=(-34, -10, 0), body=(-4, 0, 6), ll=(0, 3), rl=(0, 3))
L.at(1, TOP, RZ, 'stand', 'worried', **REACH)
L.at(5, TOP, RZ, 'stand', None, **dict(REACH, ra=(176, 6, 0), head=(-38, -8, 0)))
L.at(9, TOP, RZ, 'stand', None, **dict(REACH, ra=(172, 9, 0)))
L.at(13, TOP, RZ, 'stand', None, **dict(REACH, ra=(175, 7, 0), head=(-36, -6, 0)))
L.face(8, 'flat')
# bring it down -> gulp (head back) -> lower
DRINK = dict(la=(10, 12), le=20, ra=(80, -48, 0), re=112, head=(-30, 0, 0), body=(-6, 0, 0))
L.at(16, TOP, RZ, 'stand', 'flat', **dict(DRINK, ra=(110, -5, 0), re=60, head=(-6, 0, 0)))
L.at(18, TOP, RZ, 'stand', None, **DRINK)
L.at(21, TOP, RZ, 'stand', None, **dict(DRINK, ra=(92, -48, 0), head=(-44, 0, 0), body=(-12, 0, 0)))
L.set_face('open', 'eyes_shut', None, f=18)
L.at(24, TOP, RZ, 'stand', None, **dict(DRINK, ra=(94, -48, 0), head=(-46, 0, 0), body=(-13, 0, 0)))
# 'tastes like rust': yank the cup away, gag, tongue out, shudder
GAG = dict(la=(30, 30), le=70, ra=(40, 35, 0), re=40, head=(14, 0, 0), body=(16, 0, 0), ll=(0, 6), rl=(0, 6), lk=12, rk=12, lift=-0.05)
L.at(26, TOP, RZ, 'stand', None, **dict(GAG, head=(-10, 0, 0), body=(-4, 0, 0)))
L.set_face('scream', 'eyes_shut', 'brow_worried', f=26)
tg = K.tongue(L); K.show_tongue(tg, 1, False); K.show_tongue(tg, 27, True)
for j, f in enumerate(range(28, FRAMES + 1, 1)):
    sgn = 1 if j % 2 else -1; damp = max(0.35, 1 - j / 16)
    L.at(f, TOP, RZ + sgn * 3 * damp, 'stand', None, **dict(GAG, body=(16, sgn * 6 * damp, sgn * 7 * damp), head=(14, sgn * 10 * damp, -sgn * 9 * damp),
                                                          ra=(40 + sgn * 8 * damp, 35, 0), la=(30, 30 + sgn * 10 * damp)))
K.sweat(L, 30, 40, every=3, seed=9, beads=2)

# drops fall from the rusty joint into the cup (only while it is held up), then a few drip onto the floor
bpy.context.view_layer.update()
s.frame_set(5); cup_top = (cup.matrix_world @ Vector((0, 0, 0.14)))
drops = W.drip('Drop', tuple(DRIP), tuple(cup_top), 2, 14, every=3, r=0.05)
drops += W.drip('DropB', tuple(DRIP), (DRIP.x, DRIP.y, 0.05), 17, FRAMES - 2, every=5, r=0.05)
water.scale = (0.001, 0.001, 1); water.keyframe_insert('scale', frame=1)
water.scale = (0.75, 0.75, 1); water.keyframe_insert('scale', frame=8)
water.scale = (1, 1, 1); water.keyframe_insert('scale', frame=14)
water.keyframe_insert('scale', frame=19)
water.scale = (0.001, 0.001, 1); water.keyframe_insert('scale', frame=22)
K.flame_flicker(H, 1, FRAMES, base=2600)
bpy.data.objects['BoilerFill'].data.energy *= 1.2
# a cool rim light from the hatch side so Louis's face reads against the dark wall
rl = bpy.data.lights.new('LouisKey', 'AREA'); rl.energy = 140; rl.size = 1.5; rl.color = (1.0, 0.82, 0.62)
ro = bpy.data.objects.new('LouisKey', rl); T.link(ro); ro.location = (-12.0, -1.6, 3.0); T.aim(ro, Vector((-14.4, 0.15, 1.9)))

# ---- camera: low under the dripping joint -> face level for the gulp -> push in on the gag (with a shudder shake)
cam = B.cam((-11.2, -1.5, 1.0), (-14.5, 0.0, 2.5), lens=24)
T.cam_key(cam, 1, Vector((-11.2, -1.55, 0.95)), Vector((-14.5, -0.1, 2.45)), lens=24, focus=3.7, fstop=4.0)
T.cam_key(cam, 13, Vector((-11.3, -1.35, 1.35)), Vector((-14.45, -0.05, 2.3)), lens=26, focus=3.4, fstop=4.0)
T.cam_key(cam, 24, Vector((-11.65, -1.15, 1.85)), Vector((-14.4, 0.1, 1.95)), lens=28, focus=2.9, fstop=4.0)
T.cam_key(cam, FRAMES, Vector((-12.55, -0.85, 2.05)), Vector((-14.4, 0.15, 1.95)), lens=32, focus=2.0, fstop=4.0)
B.finish()
B.shake(cam, 27, FRAMES, amp=0.01, freq=8)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
