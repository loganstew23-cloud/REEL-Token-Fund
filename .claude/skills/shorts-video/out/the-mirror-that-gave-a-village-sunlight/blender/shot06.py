"""SHOT 6 (20.84-24.15 s, 40 frames @ 12 fps): Meanwhile, two more families drive off to the sunny town.
A narrow lane in the shadowed village, the road out of the valley climbing to the sunny town in the distance. Over the
mayor's shoulder: the last family loads the rocking horse onto their roof rack and climbs in, the first car (crib on the
roof) is already pulling away; both small cars drive down the lane and turn the corner towards the sunny town, brake lights
glowing red. The mayor stands with his hat in his hands, shoulders dropping. Camera: over his shoulder, pushing slowly in.
usage: /opt/bpy/bin/python shot06.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Euler
import lib as L, kit_q2 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 40; KEYF = dict(a=5, b=20, c=36)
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
mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(26)); Q.bare_frame(pivot)
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26), ((25.0, 285.0), 70)])   # clear the sight line to the town

X0, Y0 = -12.0, -4.0
LN = Q.lane((X0, Y0), length=40.0, width=5.2, seed=8, bend=1, open_end=13.0)
z0 = LN['z']
# the road out: round the corner, east along the valley floor, then switchbacks up the sunny slope to the town
end = LN['end']
road_pts = [(X0, Y0 + 30), (end.x, end.y), (end.x + 6, end.y + 7), (end.x + 16, end.y + 10), (end.x + 40, end.y + 14),
            (60, 70), (95, 115), (70, 175), (115, 235), (80, 300), (60, 352)]
Q.road(road_pts, width=4.6)
# lane clutter: a bench, a lamp post, a woodpile, a parked handcart
wood = L.pbr('crate_wood', 'coated_pine', scale=1, tint=(0.9, 0.7, 0.5)); iron = L.pbr('iron', rgb=(0.05, 0.06, 0.06), rough=0.4, metal=0.8)
L.box('bench', (0.45, 1.6, 0.08), (X0 - 2.2, Y0 + 5.0, z0 + 0.45), wood); L.box('bench_back', (0.06, 1.6, 0.4), (X0 - 2.42, Y0 + 5.0, z0 + 0.72), wood)
for yy in (-0.7, 0.7): L.box(f'bench_leg{yy}', (0.4, 0.06, 0.45), (X0 - 2.2, Y0 + 5.0 + yy, z0 + 0.22), iron)
L.cyl('lamppost', 0.06, 0.05, 3.6, (X0 + 2.35, Y0 + 12.0, z0 + 1.8), iron, seg=10)
L.sphere('lamp_globe', 0.2, (X0 + 2.35, Y0 + 12.0, z0 + 3.7), L.glow('lamp_warm', (1.0, 0.75, 0.4), 6.0), seg=16, ring=10)
for k in range(12):
    L.cyl(f'log{k}', 0.13, 0.13, 1.0, (X0 + 2.3, Y0 + 2.4 + (k % 4) * 0.27, z0 + 0.14 + (k // 4) * 0.24), L.pbr('log', rgb=(0.45, 0.3, 0.18), rough=0.9), seg=10, rot=(0, rad(90), 0))
L.box('woodpile_snow', (1.05, 1.2, 0.08), (X0 + 2.3, Y0 + 2.8, z0 + 0.86), L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55), bevel=0.03)

# ---- cars (cartoon scale 1.25 so the big round heads fit inside), luggage on the roofs
CS = 1.25
A = Q.car('carA', (0.3, 0.52, 0.66)); B = Q.car('carB', (0.82, 0.6, 0.18))
for c in (A, B): c['root'].scale = (CS,) * 3
PATH = [Vector((X0, Y0 + 6, z0)), Vector((X0, end.y - 2, z0)), Vector((end.x + 2.2, end.y + 4.5, z0)), Vector((end.x + 7, end.y + 7.6, z0)),
        Vector((end.x + 16, end.y + 10, z0)), Vector((end.x + 40, end.y + 14, z0))]
PL = Q.path_len(PATH)
def dist_A(f):      # already rolling off; slows for the corner (brakes), then gone round it
    return 15.0 + 0.62 * max(0, f - 2) + 0.007 * max(0, f - 2) ** 2 - 0.3 * max(0, f - 22) ** 1.2
def dist_B(f):      # waits while the rocking horse goes up and the family gets in, then follows
    t = max(0, f - 15); return 3.4 + 0.02 * t * t + 0.25 * t
BRAKE_A = (21, 40); BRAKE_B = (30, 40)
def car_M(dist):
    p, h = Q.path_pose(PATH, dist / PL)
    p = Vector((p.x, p.y, L.height(p.x, p.y) + 0.12)); return p, h
def car_world(dist, local):
    p, h = car_M(dist)
    return Matrix.Translation(p) @ Euler((0, 0, h)).to_matrix().to_4x4() @ Matrix.Diagonal((CS, CS, CS, 1)) @ Vector(local), h

for c, dfn, br in ((A, dist_A, BRAKE_A), (B, dist_B, BRAKE_B)):
    prev = None
    for f in range(1, FRAMES + 1):
        d = dfn(f); p, h = car_M(d)
        c['root'].location = p; c['root'].rotation_euler = (0, 0, h)
        c['root'].keyframe_insert('location', frame=f); c['root'].keyframe_insert('rotation_euler', frame=f)
        spin = -d / (0.31 * CS)
        for w in c['wheels']: w.rotation_euler = (spin, 0, 0); w.keyframe_insert('rotation_euler', frame=f)
        Q.key_brake(c, f, br[0] <= f <= br[1])
# luggage parented to the cars
def on_car(obj, c, local, rot=(0, 0, 0)):
    obj.parent = c['root']; obj.matrix_parent_inverse = Matrix.Identity(4); obj.location = local; obj.rotation_euler = rot; obj.scale = (1 / 1.0,) * 3
cr = Q.crib('crib'); on_car(cr, A, (0, 0.25, 1.58), (0, 0, rad(90)))
s1 = Q.suitcase('caseA', (0.55, 0.2, 0.15)); on_car(s1, A, (0, -0.5, 1.58), (0, 0, 0))
for k, (col, y) in enumerate((((0.5, 0.12, 0.1), -0.45), ((0.2, 0.35, 0.5), 0.2), ((0.3, 0.45, 0.25), 0.85))):
    sc = Q.suitcase(f'caseB{k}', col); on_car(sc, B, (0.15 if k % 2 else -0.15, y, 1.58), (0, 0, rad(90)))
horse = Q.rocking_horse('rhorse')

# ---- people
mayor = L.mayor(); Q.neck_rig(mayor)
MP = Vector((X0 + 0.4, Y0 - 2.0, z0 + 0.0))
hat = Q.hat('mayor_hat', size=mayor.r / 0.26)
famA = [L.villager(5), L.villager(6), L.Toon('kidA', h=1.05, body=(0.55, 0.35, 0.3), hat=(0.85, 0.75, 0.2))]
dadB, momB = L.villager(7), L.villager(8)
kidB = L.Toon('kidB', h=1.0, body=(0.35, 0.42, 0.55), scarf=(0.8, 0.2, 0.2))
SEATS = [(-0.33, -0.12), (0.33, -0.12), (0.0, 0.82)]          # car-local (x, y) of driver, passenger, back seat
SEAT_Z = 0.6 * CS + 0.06

def seat_key(t, c, dfn, seat, f, look=0.0):
    sp, h = car_world(dfn(f), (seat[0], seat[1], 0))
    Q.sit_place(t, (sp.x, sp.y, c['root'].location.z * 0 + car_M(dfn(f))[0].z + SEAT_Z - 0.46), h)
    lL, lR = Q.seated_legs(t, 0.46)
    tt = t.torso_top
    t.pose(armL=((0.2, -0.2, tt - 0.15), (0.1, -0.4, tt - 0.1)), armR=((-0.2, -0.2, tt - 0.15), (-0.1, -0.4, tt - 0.1)), legL=lL, legR=lR)
    t.expr('sad' if t.h > 1.2 else 'worried'); t.key(f); Q.key_head(t, f, turn=look)

for f in range(1, FRAMES + 1):
    for t, seat in zip(famA, SEATS): seat_key(t, A, dist_A, seat, f, look=8 * math.sin(f * 0.3) if t.h < 1.2 else 0)

# family B: dad lifts the rocking horse onto the roof rack (1-9), then walks round to the driver's door and gets in (14-16);
# mum and the kid walk to the passenger side and get in; from 16 on they ride in car B
pB, hB = car_M(dist_B(1))
def bw(local): return car_world(dist_B(1), local)[0]
dad_path = [(1, bw((-1.0, 2.6, 0)), 'lift0'), (5, bw((-1.0, 2.5, 0)), 'lift1'), (9, bw((-0.9, 2.45, 0)), 'lift2'),
            (12, bw((-1.25, 0.9, 0)), 'walk'), (14, bw((-1.1, -0.1, 0)), 'walk')]
mom_path = [(1, bw((1.5, 3.4, 0)), 'stand'), (5, bw((1.5, 2.2, 0)), 'walk'), (9, bw((1.25, 1.2, 0)), 'walk'), (13, bw((1.1, 0.75, 0)), 'walk')]
kid_path = [(1, bw((2.1, 3.0, 0)), 'stand'), (5, bw((2.1, 1.9, 0)), 'walk'), (9, bw((1.75, 1.4, 0)), 'walk'), (13, bw((1.15, 0.95, 0)), 'walk')]
HROT = hB                                    # facing along the car (north)
def stand_key(t, f, p, kind, rot, arms=None):
    t.place(p, rot)
    if kind == 'walk': lL, lR = Q.walk_legs(t, (f % 6) / 6.0)
    else: lL, lR = Q.stand_legs(t)
    tt = t.torso_top
    if arms is None:
        sw = 0.12 * t.h * math.sin(f / 6.0 * math.tau) if kind == 'walk' else 0.0
        arms = (((0.2, -sw * 0.5, tt - 0.18), (0.24, -sw, tt - 0.4)), ((-0.2, sw * 0.5, tt - 0.18), (-0.24, sw, tt - 0.4)))
    t.pose(armL=arms[0], armR=arms[1], legL=lL, legR=lR); t.key(f)
# dad: arms up with the horse (it rises from his chest to over his head to the rack)
LIFT = {'lift0': (((0.22, -0.25, 0.95), (0.12, -0.42, 1.0)), ((-0.22, -0.25, 0.95), (-0.12, -0.42, 1.0))),
        'lift1': (((0.25, -0.2, 1.3), (0.14, -0.3, 1.6)), ((-0.25, -0.2, 1.3), (-0.14, -0.3, 1.6))),
        'lift2': (((0.27, -0.25, 1.4), (0.16, -0.5, 1.82)), ((-0.27, -0.25, 1.4), (-0.16, -0.5, 1.82)))}
for f, p, kind in dad_path:
    rot = HROT + (math.pi if kind.startswith('lift') else 0)       # faces the car's tail while loading
    dadB.expr('sad'); stand_key(dadB, f, p, 'stand' if kind.startswith('lift') else 'walk', rot, LIFT.get(kind))
    Q.key_head(dadB, f, back=10 if kind == 'lift2' else 0)
    if kind.startswith('lift'):
        bpy.context.view_layer.update()
        hw = Q.hand_world(dadB, LIFT[kind][0][1]).lerp(Q.hand_world(dadB, LIFT[kind][1][1]), 0.5)
        horse.location = hw - Vector((0, 0, 0.45 if kind != 'lift2' else 0.1)); horse.rotation_euler = (0, 0, HROT + rad(90))
        horse.keyframe_insert('location', frame=f); horse.keyframe_insert('rotation_euler', frame=f)
for f, p, kind in mom_path:
    momB.expr('sad'); stand_key(momB, f, p, kind, HROT + rad(25))
for f, p, kind in kid_path:
    kidB.expr('worried'); stand_key(kidB, f, p, kind, HROT + rad(40), arms=None)
    Q.key_head(kidB, f, turn=-30 if f > 4 else 0, back=8)        # looks back over his shoulder at the mayor
# from frame 11 the horse sits on car B's rack and rides with it
for f in range(11, FRAMES + 1):
    hp, hh = car_world(dist_B(f), (0, 0.15, 1.58))
    horse.location = hp + Vector((0, 0, 0.02)); horse.rotation_euler = (0, 0, hh + rad(90))
    horse.keyframe_insert('location', frame=f); horse.keyframe_insert('rotation_euler', frame=f)
for f in range(16, FRAMES + 1):
    for t, seat in ((dadB, SEATS[0]), (momB, SEATS[1]), (kidB, SEATS[2])):
        seat_key(t, B, dist_B, seat, f, look=-25 if t is kidB else 0)

# ---- the mayor: hat held in both hands in front of him, watching them go; shoulders drop, head sinks
tt = mayor.torso_top
HAT_LOCAL = Vector((0, -0.3, tt - 0.32))
def mkey(f, drop):
    mayor.place(MP + Vector((0, 0, -0.03 * drop)), math.pi)          # facing north, down the lane
    mayor.root.rotation_euler.x = rad(5 * drop)
    lL, lR = Q.stand_legs(mayor)
    hz = tt - 0.3 - 0.08 * drop
    mayor.pose(armL=((0.24, -0.12, tt - 0.15 - 0.07 * drop), (0.12, -0.3, hz)), armR=((-0.24, -0.12, tt - 0.15 - 0.07 * drop), (-0.12, -0.3, hz)), legL=lL, legR=lR)
    mayor.expr('sad' if drop > 0.3 else 'worried'); mayor.key(f)
    Q.key_head(mayor, f, back=-22 * drop, turn=4 * (1 - drop))
    bpy.context.view_layer.update()
    hat.location = mayor.root.matrix_world @ Vector((0, -0.34, hz + 0.02)); hat.rotation_euler = (rad(-70), 0, math.pi)
    hat.keyframe_insert('location', frame=f); hat.keyframe_insert('rotation_euler', frame=f)
for f, d in ((1, 0.0), (10, 0.05), (18, 0.25), (26, 0.65), (34, 0.9), (40, 1.0)):
    mkey(f, d)

# ---- light: blue shadow everywhere in the lane; soft cool key on the people, warm spill from the lit windows
L.key_light(MP + Vector((0, 8, 1)), (-0.4, -0.6, 0.6), dist=16, size=10, energy=3000, color=(0.8, 0.88, 1.0))
L.key_light(MP + Vector((0, 1, 1.3)), (0.6, -0.3, 0.3), dist=6, size=3, energy=300, color=(1.0, 0.7, 0.45))

# ---- camera: over the mayor's right shoulder, pushing slowly in, tilted up a touch so the sunny town shows at the end of the road
cam = L.camera((0, 0, 0), (0, 1, 0), lens=26)
for f in range(1, FRAMES + 1):
    u = Q.ease((f - 1) / (FRAMES - 1))
    loc = MP + Vector((0.95, -2.4 + 1.0 * u, 1.8 - 0.05 * u))
    look = Vector((X0 + 1.2, Y0 + 40.0, z0 + 9.0 + 1.0 * u))
    Q.cam_key(cam, f, loc, look, lens=24 + 1.5 * u, focus=(Vector((X0, Y0 + 16 + 10 * u, z0 + 1))), fstop=4.0)
L.smooth_keys()
L.anim_setup(FRAMES)

out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(out_dir, 'tmp', 'shot06'), 'shot06')
else:
    fr = KEYF[mode] if mode in KEYF else int(mode)
    s.frame_set(fr)
    out = os.path.join(out_dir, f'shot06-{mode}.jpg') if mode in KEYF else os.path.join(out_dir, 'tmp', f'shot06-f{fr:02d}.jpg')
    L.render(out); print('wrote', out)
