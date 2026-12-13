"""SHOT 08 (26.85-31.57 s): At 3 a.m., a 6.8 earthquake hits, and your chimney crashes onto your car.
Night. Close on the red alarm clock in your lit bedroom window: 3:00. The quake hits (hard camera shake): the clock rattles,
we whip down to the porch radio hopping about, showing 6.8, then fly out to the wide: your house and driveway. The chimney
wobbles, cracks, tips, flies over the roof and slams onto your small blue car (the car sees it coming: headlamp eyes go wide),
the cabin crumples, bricks bounce across the lawn, dust puffs. Mervin's house on its balls only sways gently.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|check|<frame> [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, lowpoly as LP
import kit_q3 as K
import prev_k1 as K1

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 57; KEYF = dict(a=1, b=18, c=FRAMES)
rad = math.radians

s = W.setup(spp, pct, 'night')
st = W.street()
K1.fix_gables()
T.anim_setup(FRAMES)

F_QUAKE = 13                       # "a 6.8 earthquake hits"
F_CRACK, F_TIP, F_FLY, F_HIT = 36, 39, 41, 46
amp = lambda f: 0.0 if f < F_QUAKE else (1.0 if f < F_QUAKE + 3 else (1.3 if F_HIT <= f < F_HIT + 3 else (0.75 if f < F_HIT + 8 else 0.5)))

# ---- 3:00 alarm clock in the lit bedroom window: still, then rattles, bells shiver, hops along the sill
ck = K.window_clock(st, 3, 0, 'L')               # reads 3:00 (kit works around LP.clock's mirrored hands)
K.ring_clock(ck, FRAMES, F_QUAKE, FRAMES)

# ---- radio on the porch (shows 6.8): hops and skitters with the quake, its antenna whips
rd = st['your']['radio']
K.jitter(rd, FRAMES, lambda f: 0.035 * amp(f), seed=11, rot=10)
ant = bpy.data.objects['RadioAnt']
for f in range(1, FRAMES + 1):
    ant.rotation_euler = (rad(12 * amp(f) * math.sin(f * 2.1)), rad(-25 + 20 * amp(f) * math.sin(f * 1.7)), 0); ant.keyframe_insert('rotation_euler', frame=f)

# ---- chimney: wobble, crack, tip, fly over the ridge onto the car; broken stub stays on the roof; chips at the crack
car = st['car']; ci = K.car_info(car)
TARGET, CAB_TOP = K.crash_target(car)
END_ROT = K.CHIM_END_ROT                         # lying across the car (long axis along X), slightly skewed
ch, base = K.chimney_crash(st, F_CRACK, F_TIP, F_FLY, F_HIT, TARGET, END_ROT, arc=1.8)
stub = K.roof_stub(st, base)
for f, sc in ((1, 0.001), (F_TIP - 1, 0.001), (F_TIP, 1.0)):
    K.key_tf(stub, f, sc=sc)
K.crack_bits('Chip', base + Vector((0, -0.2, 0.35)), F_CRACK, n=8, seed=4, size=0.12, spread=1.6, ground=4.6)

# ---- the car: rattles on its springs, sees it coming (headlamp eyes wide, nose lifts), gets crushed, bounces
K.car_eyes(car, F_FLY + 1, F_HIT)
drops = dict(K.crumple_car(car, F_HIT))
L0 = car.location.copy(); R0z = car.rotation_euler.z
import random
rr = random.Random(21); dz_hold = 0.0
for f in range(1, FRAMES + 1):
    if f in drops: dz_hold = drops[f]
    j = 0.03 * amp(f)
    pitch = {F_FLY + 1: -6, F_FLY + 3: -8, F_HIT - 1: -8, F_HIT: 4, F_HIT + 2: -1}.get(f, None)
    if pitch is None: pitch = 0 if (f < F_FLY or f > F_HIT + 2) else -7
    roll = rr.uniform(-2.5, 2.5) * amp(f)
    car.location = L0 + Vector((rr.uniform(-j, j), rr.uniform(-j, j), abs(rr.uniform(0, j)) + dz_hold))
    car.rotation_euler = (Matrix.Rotation(R0z, 3, 'Z') @ Matrix.Rotation(rad(-pitch), 3, 'Y') @ Matrix.Rotation(rad(roll), 3, 'X')).to_euler('XYZ')
    car.keyframe_insert('location', frame=f); car.keyframe_insert('rotation_euler', frame=f)
IMPACT = TARGET + Vector((0, 0, -0.2))
K.bricks_burst('Brick', IMPACT, F_HIT, n=20, seed=9, ground=0.0, spread=4.0, dir_bias=Vector((-0.5, -0.7, 0)), size=0.32)
K.dust_puff('Dust', IMPACT, F_HIT, n=12, r=0.55, spread=2.0, life=10, rgb='#6a6470')
for i, (dx, dy, rz) in enumerate(((-0.45, -0.75, 20), (0.5, -0.9, -35), (0.1, 0.65, 70))):   # a few bricks stay on the crushed roof
    b = LP.box(f'RoofBrick{i}', (0.26, 0.125, 0.08), CAB_TOP + Vector((dx, dy, 0.04)), LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0),
               rot=(0, 0, rad(rz)))
    for f, sc in ((1, 0.001), (F_HIT, 0.001), (F_HIT + 1, 1.0)): K.key_tf(b, f, sc=sc)

# ---- the street shakes: mailbox rocks, lamp post sways, Mervin's house just floats gently on its balls (base isolation)
K.jitter(bpy.data.objects['MailYou'], FRAMES, lambda f: 0.03 * amp(f), seed=3, rot=7, hop=False)
lp0 = bpy.data.objects['lamp0']
for f in range(1, FRAMES + 1):
    lp0.rotation_euler = (rad(3 * amp(f) * math.sin(f * 1.9)), rad(3 * amp(f) * math.cos(f * 1.3)), 0); lp0.keyframe_insert('rotation_euler', frame=f)
K.house_jelly(st, [(1, 0, 0, 0), (F_QUAKE, 0, 0, 0), (F_QUAKE + 4, 1.0, 0.2, 0), (F_QUAKE + 10, -1.0, -0.2, 0), (F_QUAKE + 16, 1.0, 0.2, 0),
                   (F_QUAKE + 22, -1.0, -0.2, 0), (F_QUAKE + 28, 1.0, 0.2, 0), (F_QUAKE + 34, -1.0, -0.2, 0), (FRAMES, 0.6, 0.1, 0)], balls_squash=False)
K1.smoke_loop('smoke', st['mervin']['smoke_base'], FRAMES)

# ---- lights: warm bedroom window spill on the clock, warm porch on the radio, a cool moon wash on the roof and car
LP.area('ClockKey', ck['root'].location + Vector((0.6, -1.4, 1.0)), ck['root'].location + Vector((0, 0, 0.35)), energy=40, rgb=(1.0, 0.82, 0.6), size=1.0)
RDW = rd.matrix_world.translation.copy()
LP.area('RadioKey', RDW + Vector((0.5, -0.9, 0.7)), RDW, energy=14, rgb=(1.0, 0.8, 0.55), size=0.8)
LP.area('CarMoon', ci['cab'] + Vector((-2.0, -6.0, 7.0)), ci['cab'] + Vector((-1.0, 0, 1.5)), energy=900, rgb=(0.6, 0.7, 1.0), size=6)

# ---- camera: close on the clock -> whip down to the radio -> up and out over the porch rail -> wide on house + car
bpy.context.view_layer.update()
CK = ck['root'].location + Vector((0, 0, 0.36)); RD = rd.matrix_world.translation + Vector((0, 0, 0.03))
WIDE_LOOK = Vector((-2.6, -2.2, 2.4))
keys = [(1, CK + Vector((0.25, -1.25, 0.12)), CK, 30), (11, CK + Vector((0.18, -0.98, 0.08)), CK, 30),
        (16, RD + Vector((0.08, -0.8, 0.2)), RD, 28), (25, RD + Vector((0.05, -0.68, 0.16)), RD, 28),
        (27, Vector((-7.3, -4.35, 1.75)), WIDE_LOOK, 24), (29, Vector((-6.5, -7.4, 2.9)), WIDE_LOOK, 25),
        (33, Vector((-5.7, -11.3, 4.3)), WIDE_LOOK, 23), (FRAMES, Vector((-5.3, -10.3, 3.8)), WIDE_LOOK + Vector((0.1, 0, -0.4)), 24.5)]
cam = LP.camera(keys[0][1], keys[0][2], keys[0][3])
for f, p, l, lens in keys:
    LP.cam_key(cam, f, p, l, lens=lens)
K.shake(cam, FRAMES, lambda f: (0.0, 0.0) if f < F_QUAKE else ((0.012, 1.6) if f < 25 else (0.06, 1.4 * amp(f))), seed=8)

LP.finish()
D = os.path.dirname(HERE); NN = os.path.basename(__file__)[4:6]
if mode == 'check':
    K.screen({'clock': CK, 'radio': RD, 'chimTop': base + Vector((0, 0, 2.2)), 'chimBase': base, 'car': ci['cab'], 'carFront': (-1.8, -1.7, 0.5),
              'carBack': (-1.8, -5.1, 0.5), 'merv': (4.0, -3, 2), 'ground': (-3, -4, 0), 'lamp': (-1.5, -6.6, 3), 'post': (-5.4, -4.67, 1.5), 'roofE': (-6, -4.97, 2.6)}, [1, 11, 16, 25, 35, F_HIT, FRAMES])
elif mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
