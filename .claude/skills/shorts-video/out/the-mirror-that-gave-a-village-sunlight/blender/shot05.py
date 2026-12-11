"""SHOT 5 (17.42-20.84 s, 41 frames @ 12 fps): The mayor says nothing and flies steel panels up by helicopter.
A snowy meadow at the edge of the shadowed village: the mayor stands silent, arms crossed, his back to the sunny town; the red
helicopter spins up, lifts off away from the camera, picks up a shining steel mirror panel on a cable and climbs towards the
ledge high on the mountain. The rotor wash whips the snow and the mayor clamps his hat on his head.
Camera: low, looking up past the mayor, tilting up to follow the helicopter.
usage: /opt/bpy/bin/python shot05.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
import lib as L, kit_q2 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 41; KEYF = dict(a=4, b=20, c=38)
rad = math.radians

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
Q.airy()
L.sky(elev=34, azim=0, strength=0.45)
sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = L.terrain(); L.peaks()
L.village(); L.sunny_town()
L.village_shadow(sunl)
L.ledge()
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(26))
Q.bare_frame(pivot)                                   # the panels are only now being flown up
M = Vector((35.0, -72.0, 0.0)); M.z = L.height(M.x, M.y)
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)])
# (lib.forest now renders whole upright trees: Q.fix_forest() not needed)
_r = random.Random(21)                                 # a few spruces round the meadow (the forest keeps out of the village)
Q.spruces([(M.x + _r.uniform(-60, 60), M.y - _r.uniform(14, 40)) for _ in range(30)], seed=3)
Q.clear_near(M, 16, ('house',))
gz = lambda x, y: L.height(x, y)

# ---- meadow set dressing: fence, stacked steel panels on a pallet, a windsock, snowy spruces, footprints
wood = L.pbr('fence_wood', 'coated_pine', scale=1, rgb=(0.4, 0.28, 0.18), tint=(0.7, 0.55, 0.4))
for k in range(16):
    x = M.x - 14 + k * 2.0; y = M.y + 7.5
    L.box(f'fpost{k}', (0.14, 0.14, 1.6), (x, y, gz(x, y) + 0.45), wood)
    if k < 15:
        for zz in (0.55, 1.0):
            L.box(f'frail{k}{zz}', (2.0, 0.06, 0.12), (x + 1.0, y, gz(x, y) + zz), wood)
steel = L.pbr('frame_steel', 'metal_plate', scale=1.5, rough=0.45, metal=0.9, tint=(0.55, 0.57, 0.6))
P = M + Vector((5.5, -4.5, 0)); P.z = gz(P.x, P.y)
L.box('pallet', (4.4, 2.8, 0.25), (P.x, P.y, P.z + 0.06), L.pbr('crate_wood', 'coated_pine', scale=1, tint=(0.9, 0.7, 0.5)))
for k in range(3):
    L.box(f'stack_back{k}', (4.2, 2.6, 0.1), (P.x, P.y, P.z + 0.26 + k * 0.16), steel, bevel=0.02)
    L.box(f'stack_face{k}', (4.0, 2.4, 0.02), (P.x, P.y, P.z + 0.32 + k * 0.16), L.steel_mirror())
L.box('stack_snow', (4.0, 2.3, 0.06), (P.x - 0.1, P.y + 0.05, P.z + 0.67), L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55), bevel=0.03)
for sx in (-1, 1):
    L.box(f'strapS{sx}', (0.06, 2.9, 0.55), (P.x + sx * 1.3, P.y, P.z + 0.42), L.pbr('strap', rgb=(0.95, 0.75, 0.05), rough=0.6))
W0 = M + Vector((-9.0, -6.0, 0)); W0.z = gz(W0.x, W0.y)
L.cyl('wsock_pole', 0.06, 0.05, 5.0, (W0.x, W0.y, W0.z + 2.5), L.pbr('pole_white', rgb=(0.9, 0.9, 0.88), rough=0.4), seg=10)
sock = Q.stripes('windsock', (1.0, 0.4, 0.05), (0.97, 0.95, 0.92), width=0.35, axis=2)
ws = bpy.data.objects.new('windsock', None); L.link(ws); ws.location = (W0.x, W0.y, W0.z + 4.8)
wsm = L.cyl('wsock', 0.28, 0.14, 1.6, (0, 0, -0.8), sock, seg=16); wsm.parent = ws
rnd = random.Random(5)
needles = L.pbr('pine', rgb=(0.07, 0.2, 0.12), rough=0.85); snowc = L.pbr('snowcap', rgb=(0.93, 0.95, 1.0), rough=0.6)
for k, (dx, dy, sc) in enumerate([(-16, -2, 1.0), (-19, -9, 1.3), (14, -14, 1.1), (18, -6, 0.9), (-13, -17, 1.2), (21, -18, 1.4)]):
    x, y = M.x + dx, M.y + dy; z = gz(x, y)
    L.cyl(f'tr{k}', 0.25 * sc, 0.18 * sc, 2 * sc, (x, y, z + sc), L.pbr('bark', rgb=(0.25, 0.16, 0.1)), seg=8)
    for j, (r, h) in enumerate([(2.4, 2.4), (1.9, 4.4), (1.3, 6.2), (0.7, 7.6)]):
        L.cyl(f'tc{k}{j}', r * sc, 0, 3.0 * sc, (x, y, z + (h + 1.2) * sc), needles, seg=9, smooth=False)
        L.cyl(f'ts{k}{j}', r * sc * 0.55, 0, 1.2 * sc, (x, y, z + (h + 2.1) * sc), snowc, seg=9, smooth=False)
for k in range(10):    # the mayor's footprints from the village, side by side
    x, y = M.x + 1.2 + k * 0.05 + (0.12 if k % 2 else -0.12), M.y + 0.9 + k * 0.7
    L.box(f'step{k}', (0.12, 0.26, 0.04), (x, y, gz(x, y) + 0.015), L.pbr('snow_print', rgb=(0.55, 0.6, 0.7), rough=0.9))

# ---- the helicopter and the panel on its cable
H = Q.helicopter('heli'); hroot = H['root']
H0 = M + Vector((-1.0, -11.0, 0)); H0.z = gz(H0.x, H0.y) + 0.02
panel = Q.steel_panel('panel', 4.0, 2.5)
LC = 7.0                                              # cable length, hook to sling apex
P0 = H0 + Vector((0.0, -3.4, 0.0)); P0.z = gz(P0.x, P0.y) + 0.17
cable = L.tube('cable', [tuple(H0), tuple(H0), tuple(H0)], 0.03, L.pbr('cable', rgb=(0.05, 0.05, 0.05), rough=0.5))

def heli_at(f):
    u = max(0.0, (f - 7) / (FRAMES - 7))
    pos = H0 + Vector((0.6 * u, -46.0 * u ** 1.7, 62.0 * u ** 1.45))
    pitch = rad(9) * Q.ease(u * 3) ; roll = rad(-3) * math.sin(u * 4)
    return pos, pitch, roll

lift_f = None; prev_sw = 0.0
for f in range(1, FRAMES + 1):
    pos, pitch, roll = heli_at(f)
    hroot.location = pos; hroot.rotation_euler = (pitch, roll, 0)
    hroot.keyframe_insert('location', frame=f); hroot.keyframe_insert('rotation_euler', frame=f)
    spin = sum(min(1.0, 0.25 + k / 8) for k in range(f)) * 0.95              # rotor spins up over the first frames
    H['rotor'].rotation_euler = (0, 0, spin); H['rotor'].keyframe_insert('rotation_euler', frame=f)
    H['tail_rotor'].rotation_euler = (spin * 2.3, 0, 0); H['tail_rotor'].keyframe_insert('rotation_euler', frame=f)
    hook = pos + (hroot.rotation_euler.to_matrix() @ H['hook'])
    d = (P0 - hook).length
    if d < LC and lift_f is None:                                             # cable slack: the panel still lies on the snow
        panel.location = P0; panel.rotation_euler = (rad(90), 0, math.pi)
        mid = hook.lerp(P0, 0.5) - Vector((0, 0, min(2.5, (LC - d) * 0.45))); mid.z = max(mid.z, gz(mid.x, mid.y) + 0.05)
        ends = (hook, mid, P0)
    else:
        if lift_f is None: lift_f = f
        k = Q.ease((f - lift_f) / 6)                                          # bottom edge drags, then it swings free
        sw = rad(14) * math.sin((f - lift_f) * 0.55) * math.exp(-(f - lift_f) / 22) + rad(8) * k   # pendulum + trailing lag
        rx = rad(90) * (1 - k) - sw * k
        apex = hook + Vector((0, LC * math.sin(sw), -LC * math.cos(sw)))
        if k < 1:
            apex = P0.lerp(apex, k)
        panel.location = apex; panel.rotation_euler = (rx, 0, math.pi)
        ends = (hook, hook.lerp(apex, 0.5), apex)
    panel.keyframe_insert('location', frame=f); panel.keyframe_insert('rotation_euler', frame=f)
    for i, p in enumerate(ends):
        cable.data.splines[0].points[i].co = (*p, 1); cable.data.keyframe_insert(f'splines[0].points[{i}].co', frame=f)
    # windsock: limp, then snaps out away from the rotor wash and flutters
    w = Q.ease((f - 6) / 6)
    ws.rotation_euler = (rad(-25 - 60 * w + 6 * math.sin(f * 1.7) * w), 0, rad(170 + 8 * math.sin(f * 1.1) * w))
    ws.keyframe_insert('rotation_euler', frame=f)
print('panel lifts at frame', lift_f)

# rotor wash: snow blasting out from under the helicopter (two waves) and drifting past the mayor
Q.snow_puffs('puffA', H0 + Vector((0, 0, 0.2)), n=80, seed=2, r0=2.0, r1=8.0, f0=4, f1=26, rise=1.0, size=(0.15, 0.45))
Q.snow_puffs('puffB', H0 + Vector((0, -2, 0.2)), n=60, seed=9, r0=3.0, r1=9.0, f0=12, f1=41, rise=1.6, size=(0.18, 0.5))
Q.snow_flakes('flk', H0 + Vector((0, 0, 0.3)), n=160, seed=3, r1=8.0, f0=6, f1=41)

# ---- the mayor: arms crossed, silent, facing the mountain (his back to the sunny town); clamps his hat in the wind
m = L.mayor(); Q.neck_rig(m)
hat = Q.hat('mayor_hat', size=m.r / 0.26)
Q.parent_keep(hat, m.neck_off, Q.hat_on_head(m))
ROT = rad(100)                                         # side-on to the camera, facing up the valley / the mountain: his back to the sunny town
tt = m.torso_top
CROSS_L = ((0.2, -0.2, tt - 0.2), (-0.12, -0.24, tt - 0.17))     # left forearm across the chest
CROSS_R = ((-0.2, -0.22, tt - 0.24), (0.12, -0.26, tt - 0.13))
HAT_TOP = Q.hat_on_head(m) + Vector((0.0, -0.03, 0.2))            # right hand pressing the hat crown down (arm behind his head)
def hold_r(look):
    """Right hand pressed on the hat crown, following the head tilt (the neck pivot is at the top of the torso)."""
    piv = Vector((0, 0, tt)); R = Euler((rad(-look[0]), 0, rad(look[1]))).to_matrix()
    hand = piv + R @ (HAT_TOP - piv)
    el = piv + R @ (Vector((-0.42, 0.06, tt + 0.52)) - piv)            # elbow out on the far side, high: the arm stays behind the head
    return (tuple(el), tuple(hand))
HOLD_R = 'hold'
def mkey(f, armL, armR, lean=0.0, look=(0, 0), expr='neutral', hat_lift=0.0, hat_tilt=0.0):
    if armR == 'hold': armR = hold_r(look)
    m.place(M, ROT); m.root.rotation_euler.x = rad(lean)
    lL, lR = Q.stand_legs(m, 1.15); m.pose(armL=armL, armR=armR, legL=lL, legR=lR); m.expr(expr); m.key(f)
    Q.key_head(m, f, back=look[0], turn=look[1])
    hat.location = Q.hat_on_head(m) + Vector((0, 0.02, hat_lift)); hat.rotation_euler = (rad(-8 + hat_tilt), 0, 0)
    hat.keyframe_insert('location', frame=f); hat.keyframe_insert('rotation_euler', frame=f)
mkey(1, CROSS_L, CROSS_R, look=(6, 12), expr='neutral')
mkey(6, CROSS_L, CROSS_R, look=(8, 12), expr='neutral')
mkey(9, CROSS_L, CROSS_R, lean=3, look=(4, 12), expr='squint', hat_lift=0.06, hat_tilt=-14)       # the wash hits: the hat lifts
mkey(12, CROSS_L, HOLD_R, lean=5, look=(6, 12), expr='squint', hat_lift=0.0, hat_tilt=-3)         # ... he clamps it down
for f in range(15, FRAMES + 1, 4):
    mkey(f, CROSS_L, HOLD_R, lean=5 + (f % 8 == 3) * 1.5, look=(10 + 18 * Q.ease((f - 12) / 26), 12), expr='squint' if f < 26 else 'neutral')
mkey(FRAMES, CROSS_L, HOLD_R, lean=4, look=(28, 12), expr='neutral')

# ---- light: cold blue shadow on the meadow, a soft cool key on the mayor (no direct sun down here)
L.key_light(M + Vector((0, 0, 1.0)), (0.6, 0.7, 0.5), dist=14, size=8, energy=2600, color=(0.8, 0.88, 1.0))
L.key_light(hroot.location + Vector((0, 0, 2)), (0.3, 0.9, 0.5), dist=25, size=12, energy=9000, color=(0.85, 0.9, 1.0))

# ---- camera: low by the mayor's feet, looking up; tilts up after the helicopter, drifting slowly in
cam = L.camera((0, 0, 0), (0, 1, 0), lens=24)
for f in range(1, FRAMES + 1):
    u = Q.ease((f - 1) / (FRAMES - 1))
    loc = M + Vector((1.5 - 0.5 * u, 2.9 - 0.7 * u, 0.36 + 0.2 * u))
    pos, _, _ = heli_at(f)
    tgt = (pos + Vector((0, 0, -1.0))) if f > 7 else H0 + Vector((0, 0, 1.6))
    look = (M + Vector((-1.5, -9.0, 2.6))).lerp(tgt, 0.25 + 0.45 * u) + Vector((-2.5 * u, 0, 0))
    d = look - loc; hz_ = Vector((d.x, d.y, 0)).length
    pitch = min(math.atan2(d.z, hz_), rad(34))
    look = loc + Vector((d.x, d.y, 0)).normalized() * 10 + Vector((0, 0, 10 * math.tan(pitch)))
    Q.cam_key(cam, f, loc, look, lens=24 - 3 * u, focus=pos if f > 16 else M + Vector((0, 0, 1.2)), fstop=4.0)
L.smooth_keys()
for fc in []: pass
L.anim_setup(FRAMES)

out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(out_dir, 'tmp', 'shot05'), 'shot05')
else:
    fr = KEYF[mode] if mode in KEYF else int(mode)
    s.frame_set(fr)
    out = os.path.join(out_dir, f'shot05-{mode}.jpg') if mode in KEYF else os.path.join(out_dir, 'tmp', f'shot05-f{fr:02d}.jpg')
    L.render(out); print('wrote', out)
