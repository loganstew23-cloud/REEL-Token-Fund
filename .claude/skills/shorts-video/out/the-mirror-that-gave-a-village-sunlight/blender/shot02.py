"""SHOT 2 (4.19-9.26 s, 61 frames @12 fps): across the valley, the rival's sunny town steals the village's last young families.
A young family pushing a pram walks over the stone bridge out of the village's cold blue shadow into the golden sun, where the
rival waves them in like a showman; at the shadow end the mayor reaches after them, then lowers his hand. Drone glides right.
usage: /opt/bpy/bin/python shot02.py -- <a|b|c|anim|N> [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L
import kit_q1 as Q

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FR = 61
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

s = L.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct; Q.cpu_share()
L.sky(elev=34, azim=0, strength=0.45)
sunl = L.sun(elev=34, azim=0, energy=7.5, color=(1.0, 0.86, 0.68))   # contract sun; brighter here (no key light) so the sunny bank reads golden
ter = L.terrain()
RX, RY = 62.0, 56.0
Q.carve_river(ter, y_c=RY)
pk = L.peaks()
L.village(); L.sunny_town()
# The wall's shadow is drawn by lib.village_shadow (moved south) + a shadow-only ridge whose edge crosses the bridge's middle,
# so the family walks from blue shadow into sun on screen. Terrain itself casts no shadow here (it would cover the whole floor).
ter.visible_shadow = False
for o in pk: o.visible_shadow = False
L.village_shadow(sunl, centre=(0.0, -365.0))
Q.shadow_ridge(y_w=39.0, top=12.0)
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26), ((RX, RY), 30)])
# no pines on the south wall in this north-looking shot: with terrain shadows off, their trunks would block the sun where
# its rays dive into the mountain (they are behind the camera the whole shot)
_vg = ter.vertex_groups['trees']; _vg.remove([v.index for v in ter.data.vertices if v.co.y < -60])
Q.river(y_c=RY, width=17.0, z=-1.0)
Q.bank_rocks(ter, RY, 6.2, RX - 60, RX + 50)
br = Q.Bridge(x=RX, y_c=RY)
Q.road(ter, [(57.0, 4.0), (59.5, 22.0), (RX, 36.5)], name='road_s')
Q.road(ter, [(RX, 75.5), (61.0, 84.0), (52.0, 90.0), (30.0, 92.5), (0.0, 93.5)], name='road_n')   # turns along the slope foot
# the village's last houses along the road down to the bridge (shadow side, lit windows)
stone = L.pbr('stone_a', 'old_stone_wall', scale=3, rough=0.85); plaster = L.pbr('plaster_a', 'plastered_wall_02', scale=3, rough=0.9, tint=(0.95, 0.9, 0.8))
slate = L.pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85))
for k, (x, y, w, d, h, rot, wall) in enumerate([(48.5, 40.0, 7.5, 6.5, 6.5, math.pi / 2 + 0.08, stone), (46.0, 28.0, 8.0, 7.0, 9.0, math.pi / 2 - 0.05, plaster),
                                                 (68.5, 22.0, 7.0, 6.5, 6.0, -math.pi / 2 + 0.1, plaster)]):
    zmin = min(Q.ground_z(ter, x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
    L.house(f'lasthouse{k}', w, d, h, (x, y, zmin - 0.4), rot, wall, slate)

# the sunny bank: the rival's town starts here (pastel houses, terracotta roofs), pines, a fence along the road
terra = L.pbr('terracotta', 'clay_roof_tiles', scale=2.5, rough=0.7, tint=(1.0, 0.75, 0.6))
pastel = [(1.0, 0.78, 0.45), (1.0, 0.6, 0.5), (0.98, 0.92, 0.6), (0.7, 0.9, 0.75), (1.0, 0.72, 0.75), (0.75, 0.85, 1.0)]
for k, (x, y, w, d, h, rot) in enumerate([(80.0, 85.0, 8.0, 7.5, 8.0, 0.1), (92.5, 83.0, 8.5, 7.5, 9.5, -0.15), (37.0, 86.0, 9.0, 7.5, 8.0, 0.05),
                                          (71.0, 93.5, 9.0, 7.0, 9.5, 0.0), (45.0, 95.0, 8.5, 7.0, 9.5, 0.12)]):
    zmin = min(Q.ground_z(ter, x + dx, y + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
    L.house(f'edgehouse{k}', w, d, h, (x, y, zmin - 0.4), rot, L.pbr(f'pastel{k % 6}', 'plastered_wall_02', scale=3, rough=0.9, tint=pastel[k % 6]),
            terra, snowy=False, windows_lit=False)
Q.bank_trees(ter, [(49.0, 80.0, 0.42), (54.0, 84.0, 0.33), (74.0, 78.5, 0.38), (86.0, 77.0, 0.3), (30.0, 80.0, 0.4), (44.0, 75.0, 0.3), (99.0, 77.0, 0.45)])
Q.fence(ter, [(65.0, 76.5), (64.0, 84.5), (56.0, 89.0)], offset=2.8)
Q.fence(ter, [(59.0, 76.5), (58.5, 82.0), (52.0, 86.5)], offset=-0.0)

# ---------------------------------------------------------------- cast
mom = L.villager(1)                      # round glasses, grey coat: pushes the pram
dad = L.villager(3)                      # beard, warm brown coat
pr, wheels, baby = Q.pram()
riv = L.rival()
may = L.mayor()

V = 1.1 / 12                              # metres per frame (cartoon stroll)
CYC = 10                                  # frames per stride cycle
def deck_z(y): return br.deck(y)

for f in range(1, FR + 1):
    # --- the family walks north (+Y) across the bridge
    y_m = 50.2 + V * (f - 1); y_d = y_m + 0.35
    ph = ((f - 1) / CYC) % 1.0
    Lh = V * CYC / 4
    mom.place((RX + 0.75, y_m, deck_z(y_m)), rot_z=math.pi)
    yp = y_m + 1.04                       # pram root (its handle meets her hands)
    hz = 0.98 + deck_z(yp) - deck_z(y_m)
    lL, lR = Q.walk_legs(mom, ph, Lh)
    mom.pose(armL=Q.arm_to(mom, 'L', (0.12, -0.42, hz), bend=(0.3, 0, -1)), armR=Q.arm_to(mom, 'R', (-0.12, -0.42, hz), bend=(-0.3, 0, -1)), legL=lL, legR=lR)
    mom.expr('worried' if f < 36 else 'smile'); Q.look(mom, 0, 0.02)
    mom.key(f)
    dad.place((RX - 0.85, y_d, deck_z(y_d)), rot_z=math.pi - 0.06)
    lL, lR = Q.walk_legs(dad, (ph + 0.25) % 1, Lh)
    sw = math.sin(2 * math.pi * ((ph + 0.25) % 1)) * 0.14 * dad.h
    sh = Q.shoulders(dad)
    dad.pose(armL=Q.arm_to(dad, 'L', sh['L'] + Vector((0.05 * dad.h, sw, -0.28 * dad.h)), bend=(0, 0.3, -1)),
             armR=Q.arm_to(dad, 'R', sh['R'] + Vector((-0.05 * dad.h, -sw, -0.28 * dad.h)), bend=(0, 0.3, -1)), legL=lL, legR=lR)
    dad.expr('worried' if f < 40 else 'smile'); Q.look(dad, 0.12 if f < 20 else 0.0, 0.0)   # glances back at the village, then ahead
    dad.key(f)
    # pram rolls ahead of her, tilted with the deck, wheels turning
    slope = math.atan2(deck_z(yp + 0.3) - deck_z(yp - 0.3), 0.6)
    pr.location = (RX + 0.75, yp, deck_z(yp)); pr.rotation_euler = (-slope, 0, math.pi)
    pr.keyframe_insert('location', frame=f); pr.keyframe_insert('rotation_euler', frame=f)
    for w in wheels:
        w.rotation_euler = (V * (f - 1) / 0.21, math.radians(90), 0); w.keyframe_insert('rotation_euler', frame=f)
    baby.location.z = 0.86 + 0.012 * math.sin(f * 1.3); baby.keyframe_insert('location', frame=f)

    # --- the rival, in the sun at the far end, sweeps both arms like a showman: "this way, come in!"
    yr = 69.8; riv.place((RX + 0.2, yr, deck_z(yr)), rot_z=0.25 * math.sin(2 * math.pi * f / 22))
    a = 2 * math.pi * f / 11.0
    shr = Q.shoulders(riv); R = 0.3 * riv.h * 0.97
    def sweep(sx, a):
        # a big arc: low in front -> high out to the side -> back towards the town behind him
        u = 0.5 - 0.5 * math.cos(a)
        ang = math.radians(-60 + 230 * u)                       # angle of the arm in the side plane
        return Vector((sx * R * math.sin(math.radians(25 + 60 * u)) * 0.95, -R * math.cos(ang) * 0.55 + 0.12 * u, R * math.sin(ang) * 0.75))
    hR = shr['R'] + sweep(-1, a); hL = shr['L'] + sweep(1, a + 0.9)
    lL, lR = Q.stand_legs(riv, spread=0.05, knee_bend=0.02 + 0.02 * math.sin(a))
    riv.pose(armR=Q.arm_to(riv, 'R', hR, bend=(-0.5, 0.4, -0.6)), armL=Q.arm_to(riv, 'L', hL, bend=(0.5, 0.4, -0.6)), legL=lL, legR=lR)
    riv.expr('laugh' if (f // 9) % 3 == 1 else 'grin')
    riv.key(f)

    # --- the mayor, at the shadow end, reaches after them (f 8-30), holds, then lowers his hand and slumps (f 34-50)
    reach = Q.ease((f - 8) / 16.0) * (1 - Q.ease((f - 34) / 16.0))
    slump = Q.ease((f - 36) / 14.0)
    ym = 42.6 + 0.35 * Q.ease((f - 6) / 14.0)           # one small step after them
    may.place((RX - 1.25, ym, deck_z(ym) - 0.03 * slump), rot_z=math.pi - 0.38)
    shm = Q.shoulders(may)
    hand_rest = shm['R'] + Vector((-0.06 * may.h, -0.02, -0.29 * may.h))
    hand_reach = shm['R'] + Vector((-0.04 * may.h, -0.27 * may.h, 0.07 * may.h))
    hand = hand_rest.lerp(hand_reach, reach)
    lhand = shm['L'] + Vector((0.06 * may.h, 0.0, -0.29 * may.h + 0.0 * slump))
    st = Q.ease((f - 6) / 14.0)
    lL = ((Q.hips(may)['L'] + Vector((0.02 * may.h, -0.02 - 0.06 * may.h * st, -may.hip_z / 2))), Vector((Q.hips(may)['L'].x + 0.03 * may.h, -0.12 * st, 0.012 * may.h)))
    lR = Q.stand_legs(may)[1]
    may.pose(armR=Q.arm_to(may, 'R', hand, bend=(-0.4, 0.2, -1)), armL=Q.arm_to(may, 'L', lhand, bend=(0.4, 0.2, -1)), legL=lL, legR=lR)
    may.expr('worried' if f < 30 else 'sad'); Q.look(may, 0, 0.05 - 0.14 * slump)
    may.key(f)

# ---------------------------------------------------------------- camera: high drone gliding right from the shadow side to the sunny side
cam = L.camera((70, 14, 15), (59, 50, 0), lens=26, focus=(RX, 52, 1.5), fstop=6.5)
fam = lambda f: Vector((RX, 50.2 + V * (f - 1) + 0.5, deck_z(50.2 + V * (f - 1)) + 0.9))
Q.key_cam(cam, 1, (57.0, 33.5, 8.8), (61.8, 55.0, 0.0), focus=fam(1), lens=24)
Q.key_cam(cam, 31, (61.2, 40.5, 6.6), (61.6, 63.0, 4.0), focus=fam(31), lens=24)
Q.key_cam(cam, 61, (63.7, 46.6, 5.0), (60.5, 72.0, 11.0), focus=fam(61), lens=23)
L.smooth_keys()
L.anim_setup(FR)

out_dir = os.path.join(D, 'renders')
if mode == 'anim':
    L.render_anim(os.path.join(out_dir, 'tmp', 'shot02'), 'shot02')
else:
    fr = {'a': 1, 'b': 31, 'c': FR}.get(mode) or int(mode)
    s.frame_set(fr)
    path = os.path.join(out_dir, f'shot02-{mode}.jpg') if mode in ('a', 'b', 'c') else os.path.join(os.environ.get('TESTDIR', os.path.join(out_dir, 'test')), f'shot02-f{fr:03d}-{pct}.jpg'); os.makedirs(os.path.dirname(path), exist_ok=True)
    L.render(path); print('wrote', path)
