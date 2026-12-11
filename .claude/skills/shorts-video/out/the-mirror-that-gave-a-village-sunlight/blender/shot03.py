"""SHOT 3 (9.26-13.43 s, 50 frames @12 fps): each winter, his village sits in shadow for 83 straight days.
Camera starts on the sunlit peaks above the church and cranes down over the frozen fountain into the cold blue square:
villagers shiver, rub their hands and puff white breath, one stamps her feet; by the church tower door the mayor chalks one
more line on the little board that shows 83, steps back and looks up at the sunlit peaks, the sun never reaching him.
usage: /opt/bpy/bin/python shot03.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import lib as L
import kit_q1 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FR = 50
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; Q.cpu_share()
L.sky(elev=34, azim=0, strength=0.45)
sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = L.terrain(); L.peaks()
L.village(); L.sunny_town()
L.village_shadow(sunl)
L.ledge()          # no mirror yet in this shot (it goes up from shot 7)
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)])

CH = (14.0, -64.0)
gz0 = Q.ground_z(ter, 14.0, -51.5)
fy, door_parts = Q.tower_door(CH, z=gz0 - 0.05)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def gz(x, y):
    """Top of whatever is underfoot (cobbled square, door step or terrain)."""
    ok, loc, n, i, ob, m = s.ray_cast(dg, Vector((x, y, 60)), Vector((0, 0, -1)))
    return loc.z if ok else Q.ground_z(ter, x, y)

# the tally board on the tower's north face, right of the door (seen from the square)
BX, BZ = 15.6, 1.62
board, newpiv = Q.chalk_board()
board.location = (BX, fy + 0.036, gz0 + BZ); board.rotation_euler = (0, 0, math.pi)
bpy.context.view_layer.update()
PW = newpiv.matrix_world.translation.copy(); SD = (newpiv.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
newpiv.scale = (0.0, 1, 1)
chalk = Q.chalk_stick()
# a cold blue fill so the shadowed square keeps detail (no warm key: the sun never reaches here)
fill = L.key_light((8, -42, 1.0), (-0.3, 1.0, 0.9), dist=26, size=16, energy=2600, color=(0.62, 0.74, 1.0)); fill.visible_glossy = False

# ---------------------------------------------------------------- cast
may = L.mayor()
v0 = L.villager(0)          # red knit hat: stamps her feet
v2 = L.villager(2)          # mustard scarf: rubs his hands
v4 = L.villager(4)          # blue hat + red scarf: hugs himself and shivers
vill = [(v0, (5.8, -35.0), -0.9), (v2, (7.4, -39.2), -2.3), (v4, (2.4, -40.8), 0.35)]
roots = {}                  # per-toon list of (loc, rot_z) by frame for the breath puffs

def M(loc, rz): return Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rz, 4, 'Z')
def to_local(loc, rz, w): return M(loc, rz).inverted() @ Vector(w)

for f in range(1, FR + 1):
    # ---------------- villagers: shiver (quick jitter), rub hands, stamp feet, breath
    for k, (t, (x, y), rz) in enumerate(vill):
        jit = 0.012 * (1 if (f + k) % 2 else -1)
        loc = (x + jit * math.cos(rz), y + jit * math.sin(rz), gz(x, y))
        rzz = rz + 0.03 * math.sin(f * 1.9 + k)
        t.place(loc, rot_z=rzz); roots.setdefault(t.name, []).append((loc, rzz))
        sh = Q.shoulders(t); h = t.h
        if t is v2:   # rubs his hands together in front of his chest
            r = math.sin(f * 1.6) * 0.035 * h
            hl = Vector((0.03 * h, -0.16 * h, sh['L'].z - 0.11 * h + r)); hr = Vector((-0.03 * h, -0.16 * h, sh['R'].z - 0.11 * h - r))
            t.pose(armL=Q.arm_to(t, 'L', hl, bend=(1, 0.2, -0.6)), armR=Q.arm_to(t, 'R', hr, bend=(-1, 0.2, -0.6)), legL=Q.stand_legs(t, 0.02)[0], legR=Q.stand_legs(t, 0.02)[1])
            t.expr('worried')
        elif t is v0:   # stamps her feet, arms hugged
            hl = Vector((-0.07 * h, -0.13 * h, sh['L'].z - 0.07 * h)); hr = Vector((0.07 * h, -0.13 * h, sh['R'].z - 0.09 * h))
            lL, lR = Q.stand_legs(t, 0.035)
            ph = (f % 6) / 6.0; up = max(0.0, math.sin(2 * math.pi * ph)) * 0.09 * h
            if (f // 6) % 2 == 0:
                lL = (lL[0] + Vector((0, -0.04 * h, up * 0.8)), lL[1] + Vector((0, -0.02 * h, up)))
            else:
                lR = (lR[0] + Vector((0, -0.04 * h, up * 0.8)), lR[1] + Vector((0, -0.02 * h, up)))
            t.pose(armL=Q.arm_to(t, 'L', hl, bend=(1, 0, -0.5)), armR=Q.arm_to(t, 'R', hr, bend=(-1, 0, -0.5)), legL=lL, legR=lR)
            t.expr('worried' if (f // 10) % 2 else 'sad')
        else:           # hugs himself, shoulders up, shivering
            hl = Vector((-0.09 * h, -0.12 * h, sh['L'].z - 0.05 * h)); hr = Vector((0.09 * h, -0.12 * h, sh['R'].z - 0.06 * h))
            hl.z += 0.01 * h * (1 if f % 2 else -1)
            t.pose(armL=Q.arm_to(t, 'L', hl, bend=(1, 0, -0.4)), armR=Q.arm_to(t, 'R', hr, bend=(-1, 0, -0.4)), legL=Q.stand_legs(t, 0.015)[0], legR=Q.stand_legs(t, 0.015)[1])
            t.expr('worried')
        Q.look(t, 0.0, 0.08 if t is v4 else 0.0)
        t.key(f)

    # ---------------- the mayor: chalks one more line (f 8-28), steps back (30-38), turns and looks up at the peaks (36-50)
    pw, sd = PW, SD
    chalk_u = Q.ease((f - 14) / 12.0)                       # stroke progress
    newpiv.scale = (max(chalk_u, 0.0), 1, 1); newpiv.keyframe_insert('scale', frame=f)
    back = Q.ease((f - 30) / 8.0); turn = Q.ease((f - 34) / 9.0); up = Q.ease((f - 38) / 7.0)
    p0 = Vector((BX + 0.62, fy + 0.5)); p1 = Vector((BX + 1.3, fy + 1.3))
    pxy = p0.lerp(p1, back)
    loc = (pxy.x, pxy.y, gz(pxy.x, pxy.y)); rz = Q.lerp(-0.45, -2.55, turn)
    may.place(loc, rot_z=rz); roots.setdefault('mayor', []).append((loc, rz))
    sh = Q.shoulders(may); h = may.h
    if f < 30:
        # right hand: rises to the board (f 4-12), draws the stroke (14-26), holds
        lift = Q.ease((f - 4) / 8.0)
        tip = pw + sd * 0.13 * chalk_u + Vector((0, -0.012, 0))
        rest = M(loc, rz) @ (sh['R'] + Vector((-0.05 * h, -0.04, -0.29 * h)))
        hand_w = rest.lerp(tip + Vector((0.03, -0.04, -0.03)), lift)
        hr = to_local(loc, rz, hand_w)
        armR = Q.arm_to(may, 'R', hr, bend=(-0.5, 0.3, -1))
    else:
        hr = sh['R'] + Vector((-0.06 * h, -0.02, -0.29 * h)); armR = Q.arm_to(may, 'R', hr, bend=(-0.4, 0.2, -1))
    hl = sh['L'] + Vector((0.07 * h, -0.02, -0.28 * h))
    if back > 0 and back < 1:
        lL, lR = Q.walk_legs(may, (f - 30) / 8.0, 0.08)
    else:
        lL, lR = Q.stand_legs(may)
    may.pose(armR=armR, armL=Q.arm_to(may, 'L', hl, bend=(0.4, 0.2, -1)), legL=lL, legR=lR)
    may.expr('neutral' if f < 30 else ('sad' if f < 44 else 'worried'))
    Q.look(may, 0.0, 0.22 * up)
    may.key(f)
    # chalk stick in his right hand
    chalk.location = M(loc, rz) @ hr + Vector((0, 0, 0.0)); chalk.rotation_euler = (0.6, 0, rz)
    chalk.keyframe_insert('location', frame=f); chalk.keyframe_insert('rotation_euler', frame=f)
    chalk.hide_render = f >= 31; chalk.keyframe_insert('hide_render', frame=f)

# breath: a puff every ~10 frames from every mouth, staggered
def mouth_w(t, f, rec):
    loc, rz = rec[min(f, len(rec)) - 1]
    return M(loc, rz) @ t.surf(0, -0.33, t.r * 0.15)
for k, t in enumerate([v0, v2, v4, may]):
    rec = roots[t.name if t is not may else 'mayor']
    times = [3 + 3 * k + 11 * j for j in range(5) if 3 + 3 * k + 11 * j < FR]
    for grp, tt in Q.breath_puffs(t.name + '_puff', times, size=0.05 * t.h / 1.6):
        loc, rz = rec[tt - 1]
        fwd = Matrix.Rotation(rz, 3, 'Z') @ Vector((0, -1, 0.15))
        Q.key_puff(grp, tt, mouth_w(t, tt, rec), fwd, life=9, last=FR)

# ---------------------------------------------------------------- camera: from the sunlit peaks, crane down into the dark square
cam = L.camera((-3.5, -24.5, 12.0), (30, -150, 70), lens=30, focus=300.0, fstop=8)
Q.key_cam(cam, 1, (-4.5, -23.0, 13.5), (40.0, 60.0, 34.0), focus=(250, 250, 150), lens=30)
Q.key_cam(cam, 8, (-4.4, -23.4, 12.0), (50.0, 40.0, 27.0), focus=(250, 200, 120), lens=30)
Q.key_cam(cam, 24, (-4.2, -25.5, 4.7), (12.0, -50.0, 2.2), focus=(5.5, -38.5, 1.0), lens=30)
Q.key_cam(cam, 50, (10.6, -45.6, 1.85), (15.4, -52.3, 1.45), focus=(BX + 0.6, fy - 0.8, 1.2), lens=35)
cam.data.dof.aperture_fstop = 5.6
L.smooth_keys()
L.anim_setup(FR)

out_dir = os.path.join(D, 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(out_dir, 'tmp', 'shot03'), 'shot03')
else:
    fr = {'a': 1, 'b': 26, 'c': FR}.get(mode) or int(mode)
    s.frame_set(fr)
    path = os.path.join(out_dir, f'shot03-{mode}.jpg') if mode in ('a', 'b', 'c') else os.path.join(os.environ.get('TESTDIR', os.path.join(out_dir, 'test')), f'shot03-f{fr:03d}-{pct}.jpg')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    L.render(path); print('wrote', path)
