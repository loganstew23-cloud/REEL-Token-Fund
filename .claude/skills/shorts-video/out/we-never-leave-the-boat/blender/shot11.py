"""SHOT 11 (36.86-39.12 s): Then one night, the furnace goes dark.  usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
Night, boiler room. Louis throws a last shovel of coal into the roaring furnace; the fire coughs, sputters and dies, the room
fades from orange to dim moon-blue ("goes dark" lands f14-22); Louis spins round to us, shovel still in hand, shocked.
Camera pushes from a low wide behind him (fire silhouette) into his shocked face."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as K
import bpy, random
from mathutils import Vector
import toolkit as T, blocky as B

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 27; KEYF = dict(a=1, b=14, c=FRAMES)

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=True)
T.anim_setup(FRAMES)
LT = K.BoilerLights(H)

# ---- cast: Louis at the furnace mouth; two workers asleep in the bunks (night shift), one tired worker at the coal pile
L = W.louis()
sh = K.held_shovel(L, 'LouisShovel', 'R', along=0.95, tilt=(-30, 0, 18)); sh.scale = (1.5, 1.5, 1.0)
P0 = Vector((-0.45, 1.25, 0))
for i, bk in enumerate((H['bunks'][0], H['bunks'][4])):
    sl = W.worker(i + 2, f'sleeper{i}'); sl.lie_at(bk, rot_z=0, f=1, expr='sleep')
wk = W.worker(0, 'coalman'); wk.at(1, (-5.6, -0.6, 0), 60, 'tired', 'tired'); wk.at(14, None, None, 'tired', head=(10, 0, 8))
wk.at(19, None, 30, 'stand', 'shock', head=(-10, 20, 0)); wk.at(27, None, 25, 'stand', 'worried', head=(-8, 25, 0))

# coal lumps on the blade -> flung into the mouth
blade_coal = []
for i in range(4):
    o = T.sphere(f'BladeCoal{i}', 0.09, (0, 0, 0), B.mat('CoalLump', '#1c1b1d'), seg=6, ring=4); blade_coal.append(o)
    o.parent = sh; o.location = ((i - 1.5) * 0.07, -0.08, 0.05 + 0.03 * (i % 2))
for o in blade_coal: B.show(o, 1, True); B.show(o, 3, False)
rr = random.Random(2); mouth = H['furnace_mouth']
for i in range(6):
    o = T.sphere(f'FlyCoal{i}', 0.09 + 0.03 * rr.random(), (0, 0, 0), B.mat('CoalLump', '#1c1b1d'), seg=6, ring=4)
    p0 = P0 + Vector((0.15 * rr.uniform(-1, 1), 0.9, 1.05)); p1 = mouth + Vector((rr.uniform(-0.7, 0.7), 0.6, rr.uniform(-0.7, -0.2)))
    o.location = p0; o.keyframe_insert('location', frame=3); B.show(o, 2, False); B.show(o, 3, True)
    o.location = (p0 + p1) / 2 + Vector((0, 0, 0.35)); o.keyframe_insert('location', frame=4)
    o.location = p1; o.keyframe_insert('location', frame=5); B.show(o, 6, False)

# ---- Louis: throw (f1-4), watch (f5-9), lean in as it sputters (f9-14), recoil (f15-17), spin round (f17-21), shocked hold
L.at(1, P0, 180, 'shovel_dig', 'determined', ra=(55, 0, 0), re=40)
L.at(2, P0, 180, 'shovel_dig', None, ra=(40, 0, 0), re=50, body=(22, -10, 0))           # anticipation
L.at(3, P0 + Vector((0, 0.15, 0)), 180, 'shovel_throw', None, ra=(95, 0, 0), re=15, body=(-4, 15, 0))
L.at(4, P0 + Vector((0, 0.18, 0)), 180, 'shovel_throw', None, ra=(100, 0, 0), re=10, body=(-8, 20, 0))   # overshoot
L.at(6, P0 + Vector((0, 0.1, 0)), 180, 'stand', 'flat', ra=(35, 5, 0), re=30, head=(-4, 0, 0))
L.at(9, None, 180, 'stand', 'open', ra=(30, 5, 0), re=30, head=(8, 0, 10), body=(8, 0, 0))      # it coughs: head tilt, lean in
L.at(12, P0 + Vector((0, 0.22, 0)), 180, 'stand', None, ra=(25, 5, 0), re=30, head=(12, 0, -6), body=(14, 0, 0))
L.at(15, P0 + Vector((0, 0.2, 0)), 180, 'stand', 'worried', ra=(25, 8, 0), re=35, la=(20, 20), le=40, head=(-6, 0, 0), body=(-4, 0, 0))
L.at(17, P0 + Vector((0, -0.1, 0)), 200, 'stand', 'shock', ra=(30, 15, 0), re=30, la=(35, 30), le=45, head=(-6, -25, 0), body=(-10, 0, 0), lift=0.02)
L.at(19, P0 + Vector((0.05, -0.3, 0)), 340, 'stand', 'shock', ra=(22, 22, 0), re=20, la=(55, 40), le=40, head=(-12, 10, 0), body=(-6, 0, 0), lift=0.07)
L.at(21, P0 + Vector((0.05, -0.35, 0)), 372, 'stand', None, ra=(25, 24, 0), re=18, la=(60, 45), le=35, head=(-14, -6, 0), body=(-8, 0, 0))
L.at(23, P0 + Vector((0.05, -0.35, 0)), 362, 'stand', None, ra=(23, 22, 0), re=20, la=(58, 42), le=38, head=(-10, 4, 0), body=(-6, 0, 0))
L.at(27, P0 + Vector((0.05, -0.35, 0)), 360, 'stand', None, ra=(22, 22, 0), re=20, la=(55, 40), le=40, head=(-10, -12, 3), body=(-5, 0, 0))
for f, tl, al in ((1, (20, 0, 0), 0.95), (2, (20, 0, 0), 0.95), (3, (10, 0, 0), 0.95), (4, (10, 0, 0), 0.95), (6, (55, 0, 0), 0.7),
                  (15, (55, 0, 0), 0.7), (17, (50, 0, 0), 0.95), (19, (40, 0, -10), 1.15), (27, (40, 0, -10), 1.15)):
    K.grip(sh, L, f, tl, al)

# ---- the fire: roar (flare as the coal hits), cough, sputter, die. Room fades orange -> dim moon blue.
for f, k, fl in ((1, 1.0, 1.0), (4, 1.0, 1.0), (6, 1.15, 1.25), (8, 0.7, 0.75), (9, 0.85, 0.9), (11, 0.4, 0.45), (12, 0.6, 0.6),
                 (14, 0.22, 0.25), (15, 0.32, 0.35), (17, 0.08, 0.1), (19, 0.03, 0.02), (21, 0.0, 0.0), (27, 0.0, 0.0)):
    LT.key(f, k, fl)
ex = s.view_settings; ex.exposure = -1.0; ex.keyframe_insert('exposure', frame=15); ex.exposure = -0.4; ex.keyframe_insert('exposure', frame=22)
# a last wisp of smoke curls out of the dead mouth
for i in range(0):   # (wisps removed: they sat on Louis's head in the close-up)
    o = T.sphere(f'Wisp{i}', 0.25, mouth + Vector((0, -0.2, 0)), B.mat('WispSmoke', '#4a4d55', rough=1.0), seg=10, ring=6)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=16 + i)
    o.scale = (0.6, 0.6, 0.6); o.location = mouth + Vector((0.1 * i - 0.15, -0.15, 0.3)); o.keyframe_insert('scale', frame=18 + i); o.keyframe_insert('location', frame=18 + i)
    o.scale = (0.9, 0.9, 0.9); o.location = mouth + Vector((0.2 * i - 0.3, -0.25, 1.1)); o.keyframe_insert('scale', frame=26 + i); o.keyframe_insert('location', frame=26 + i)

# ---- camera: low wide behind Louis (fire silhouette) -> push past his shoulder -> his shocked face, dead furnace behind
W.extras(W.BOILER_CROWD, 1, FRAMES)                  # more people (user 2026-12-14): the boiler room is packed
for i, k in enumerate(k for k in (1, 2, 3, 5) if k < len(H['bunks'])):   # every bunk full
    W.worker(i + 4, f'bunkfull{i}').lie_at(H['bunks'][k], rot_z=0, f=1, expr='sleep')
cam = B.cam((-2.6, -5.0, 1.2), (0, 3, 1.7), lens=22)
T.cam_key(cam, 1, Vector((-2.9, 0.1, 0.8)), Vector((0.2, 2.7, 1.7)), lens=21, focus=2.9, fstop=5)
T.cam_key(cam, 8, Vector((-2.5, -0.7, 1.0)), Vector((0.1, 2.6, 1.6)), lens=22, focus=2.8)
T.cam_key(cam, 15, Vector((-1.6, -1.5, 1.25)), Vector((-0.2, 2.0, 1.5)), lens=24, focus=2.9)
T.cam_key(cam, 21, Vector((-1.0, -1.95, 1.5)), Vector((-0.35, 1.2, 1.25)), lens=25, focus=2.75, fstop=4)
T.cam_key(cam, FRAMES, Vector((-0.8, -1.55, 1.45)), Vector((-0.4, 1.2, 1.25)), lens=27, focus=2.4)
B.finish()
B.shake(cam, 17, 22, amp=0.006, freq=7)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
