"""SHOT 16 (49.34-53.68 s): I rip it out, the fire roars back, and a jaw snaps shut right behind us.
usage: /opt/bpy/bin/python shot16.py -- a|b|c|anim|<frame> [pct] [spp]
Three places, cut with timeline markers bound to three cameras (K.cuts; K.markers_for_anim keeps them in step at 24 fps):
 f1-12  CHUTE (set at x=-5000): Louis grips the jammed gold lounger, braces, RIPS it free on "rip" (f4); the coal plug avalanches down
        the duct and sweeps him and the chair away.
 f13-25 BOILER ROOM (set at x=+5000, dark): Louis and the chair shoot out of the chute hatch with the coal; the furnace ROARS back to
        life with a white-orange flash on "roars" (f19-20), flames blast out of the mouth, Louis flinches, then grins.
 f26-52 NIGHT EXTERIOR (ship at the origin, camera rides the stern deck): the stacks glow and belch smoke, wheels churn, the ship lurches
        forward; whip-pan down to the wake: a megalodon rises with jaws wide and SNAPS SHUT right behind the stern on "shut" (f38),
        impact shake + splash; the ship pulls away.
Voice (local s): rip 0.30, out 0.75, fire 1.3, roars 1.6, back 1.85, jaw 2.45, snaps 2.85, shut 3.15, right behind us 3.55-4.05."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, bmesh, random
from mathutils import Vector, Euler
import toolkit as T, blocky as B
import kit_q3 as K3
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 52; KEYF = dict(a=4, b=20, c=38)
rad = math.radians
FIRE_F = 19; SNAP_F = 38

s = B.reset(spp=spp, pct=pct)
moon = B.night(moon_energy=2.4); night_world = s.world; night_haze = list(T.HAZE)

# =========================================================================== EXTERIOR: ship, sea, shark
H = W.ship_city(detail=0.6, night=True)
ship = H['root']
W.ship_crowd(H, n_deck=600, n_sun=160)
oc = W.ocean(1, FRAMES, flow=1.2, rep=10, res=8)
for f, y in ((1, 0.0), (29, 0.0), (36, 6.0), (44, 16.0), (52, 24.0)):     # the lurch forward when the fire is back
    ship.location.y = y; ship.keyframe_insert('location', index=1, frame=f)
W.spin(H['wheels'], 26, FRAMES + 8, 0.9)
smk = []
for i, p in enumerate(H['stacks']):
    smk += W.smoke(f'sm{i}', p, 24, FRAMES + 6, n=6, rise=55, size=9, rgb='#3b3b44', seed=i)
for o in smk: o.parent = ship
for i, p in enumerate(H['stacks']):                                     # stack mouths glow + throw light on the smoke
    K.point(f'StackGlow{i}', p + Vector((0, 0, 2)), 0.0, (1.0, 0.5, 0.2), 4.0, ship)
    sg = bpy.data.objects[f'StackGlow{i}']
    for f, e in ((24, 0.0), (27, 90000.0), (32, 50000.0), (52, 40000.0)): sg.data.energy = e; sg.data.keyframe_insert('energy', frame=f)
    T.cyl(f'StackFire{i}', 6.3, 6.3, 0.3, p + Vector((0, 0, -1.0)), B.glow('StackFire', '#ff7a1f', 6.0), seg=16).parent = ship
K.area('MoonFill', (90, -300, 60), (-4, -255, 10), 3.0e5, size=40, color=(0.55, 0.68, 1.0))
# searchlight on the stern rail lighting the wake (motivates the shark's light)
sl = bpy.data.lights.new('Searchlight', 'SPOT'); sl.energy = 9e5; sl.spot_size = rad(40); sl.spot_blend = 0.4; sl.color = (0.85, 0.92, 1.0)
slo = bpy.data.objects.new('Searchlight', sl); T.link(slo); slo.parent = ship; slo.location = (-14, -236, 46); T.aim(slo, Vector((-4, -275, 2)))
T.cyl('SearchlightBody', 1.0, 1.2, 1.6, (-14, -236.5, 46), B.glow('SearchLens', '#eef6ff', 6.0), seg=16, rot=(rad(60), 0, 0)).parent = ship

sh = W.shark('mega', 150, (-4, -300, -6), rot_z=180)
W.swim(sh, 1, FRAMES, period=20, amp=8)
sr = sh['root']
#            f    nose position          pitch (neg = nose up)
for f, p, pitch in ((24, (-4, -302, -8), 0), (30, (-4, -284, 4), -12), (34, (-4, -268, 18), -20), (SNAP_F - 1, (-4, -259, 24), -23),
                    (SNAP_F, (-4, -257, 22), -20), (SNAP_F + 3, (-4, -262, 14), -14), (46, (-4, -276, 0), -4), (52, (-4, -292, -10), 4)):
    sr.location = p; sr.rotation_euler = (rad(pitch), 0, rad(180)); sr.keyframe_insert('location', frame=f); sr.keyframe_insert('rotation_euler', frame=f)
j = sh['jaw']
for f, a in ((26, 0), (31, 30), (SNAP_F - 2, 44), (SNAP_F - 1, 46), (SNAP_F, -2), (SNAP_F + 2, 0)):   # +x opens
    j.rotation_euler = (rad(a), 0, 0); j.keyframe_insert('rotation_euler', frame=f)
# splash: foam blobs burst around the jaws on the snap
rr = random.Random(4); Mf = B.mat('SplashFoam', '#f2f8ff', rough=0.6)
for i in range(16):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    o = T.mesh_obj(f'splash{i}', bm, Mf); o.visible_shadow = False
    a = rr.uniform(0, 6.28); c0 = Vector((-4 + math.cos(a) * 9, -266 + math.sin(a) * 7, 1)); up = rr.uniform(6, 16)
    for f, loc, sc in ((SNAP_F - 1, c0, 0.01), (SNAP_F + 1, c0 + Vector((math.cos(a) * 6, math.sin(a) * 6, up)), rr.uniform(2.5, 4.5)),
                       (SNAP_F + 5, c0 + Vector((math.cos(a) * 11, math.sin(a) * 11, up * 0.5)), rr.uniform(2, 3)), (SNAP_F + 8, c0 + Vector((math.cos(a) * 13, math.sin(a) * 13, -2)), 0.01)):
        o.location = loc; o.scale = (sc, sc, sc * 0.8); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

# =========================================================================== BOILER ROOM (far east)
P = Vector((5000, 0, 100))
HB = W.boiler_room(lit=False); HB['root'].location = P
s.world = night_world; T.HAZE[:] = night_haze                         # boiler_room() swaps the world: restore the night
bpy.data.objects['BoilerFill'].data.energy = 900
HB['hatch'].rotation_euler = (0, 0, rad(-105))                         # left open by Louis in shot 14
mouth = Vector(HB['chute_mouth'])
Mfire = B._M['Fire']; Mhot = B._M['FireHot']
for f, a, b in ((1, 0.0, 0.0), (FIRE_F - 2, 0.0, 0.0), (FIRE_F - 1, 4.0, 6.0), (FIRE_F, 60.0, 80.0), (FIRE_F + 2, 22.0, 30.0), (FRAMES, 12.0, 16.0)):
    K.key_glow(Mfire, f, a); K.key_glow(Mhot, f, b)
fire = HB['fire']
for f, e in ((1, 0.0), (FIRE_F - 2, 0.0), (FIRE_F - 1, 1500.0), (FIRE_F, 26000.0), (FIRE_F + 2, 9000.0), (25, 5200.0), (FRAMES, 4500.0)):
    fire.data.energy = e; fire.data.keyframe_insert('energy', frame=f)
flash = K.point('FireFlash', P + Vector((0, 1.2, 1.9)), 0.0, (1.0, 0.75, 0.45), 1.0)
for f, e in ((1, 0.0), (FIRE_F - 1, 0.0), (FIRE_F, 50000.0), (FIRE_F + 1, 18000.0), (FIRE_F + 3, 0.0)):
    flash.data.energy = e; flash.data.keyframe_insert('energy', frame=f)
for i, fl in enumerate(HB['flames']):
    for f, sc in ((1, (0.2, 0.2, 0.08)), (FIRE_F - 2, (0.2, 0.2, 0.08)), (FIRE_F - 1, (0.7, 0.7, 0.6)), (FIRE_F, (2.0, 2.0, 2.6)),
                  (FIRE_F + 2, (1.5, 1.5, 1.8)), (25, (1.15, 1.15, 1.3)), (FRAMES, (1.1, 1.1, 1.2))):
        fl.scale = sc; fl.keyframe_insert('scale', frame=f)
rb = random.Random(2)
for i in range(7):                                       # flame tongues blasting out of the mouth towards the camera
    t = T.cyl(f'Blast{i}', 0.55, 0.0, 2.4, (0, 0, 0), Mhot if i % 2 else Mfire, seg=7); t.parent = HB['root']
    base = Vector((rb.uniform(-0.8, 0.8), 3.4, 1.9 + rb.uniform(-0.6, 0.6)))
    t.rotation_euler = (rad(90 + rb.uniform(-15, 15)), 0, rad(rb.uniform(-20, 20)))
    for f, sc, dy in ((FIRE_F - 1, 0.01, 0.0), (FIRE_F, 1.0, -1.2), (FIRE_F + 2, 0.7, -1.6), (FIRE_F + 4, 0.01, -1.8)):
        t.location = base + Vector((0, dy, 0)); t.scale = (sc, sc, sc); t.keyframe_insert('location', frame=f); t.keyframe_insert('scale', frame=f)
for i in range(22):                                      # sparks
    e = T.sphere(f'Spark{i}', 0.05, (0, 0, 0), B.glow('Spark', '#ffd36a', 20.0), seg=6, ring=4); e.parent = HB['root']
    a = rb.uniform(-1.2, 1.2); v = Vector((math.sin(a) * rb.uniform(2, 5), -rb.uniform(3, 6), rb.uniform(0.5, 3.0)))
    p0 = Vector((rb.uniform(-0.6, 0.6), 3.5, 1.9))
    for f, p, sc in ((FIRE_F - 1, p0, 0.01), (FIRE_F, p0 + v * 0.25, 1.0), (FIRE_F + 3, p0 + v + Vector((0, 0, -0.5)), 0.8), (FIRE_F + 5, p0 + v * 1.3 + Vector((0, 0, -1.5)), 0.01)):
        e.location = p; e.scale = (sc,) * 3; e.keyframe_insert('location', frame=f); e.keyframe_insert('scale', frame=f)
# Louis and the gold chair shoot out of the hatch with a spill of coal
L2 = W.louis('louis2'); L2.root.parent = HB['root']
L2.at(12, (mouth.x - 0.2, mouth.y, mouth.z - 0.9), -90, 'scream', 'scream', body=(-20, 0, 0))
L2.at(13, (mouth.x - 0.9, mouth.y - 0.2, mouth.z - 1.0), -80, 'scream', 'scream', body=(-35, 0, 10))
L2.at(15, (3.2, 1.2, 1.0), -60, 'panic_a', None, body=(-55, 0, 15))
SITF = dict(ll=(88, 12), rl=(80, 10), lk=12, rk=20, la=(20, 30), ra=(20, 30), le=20, re=20, body=(-12, 0, 0))
K.gkey(L2, 16, (2.4, 0.9, 0), -35, 'stand', 'shock', **dict(SITF, body=(-30, 0, 0), la=(60, 50), ra=(60, 50)))
K.gkey(L2, 17, (2.3, 0.85, 0), -35, 'stand', None, **SITF)
K.gkey(L2, FIRE_F, (2.3, 0.85, 0), -35, 'stand', 'shock', **dict(SITF, la=(120, 20), ra=(125, 25), le=95, re=95, body=(-22, 0, 0), head=(-6, -25, 0)))
K.gkey(L2, 21, (2.3, 0.85, 0), -35, 'stand', None, **dict(SITF, la=(118, 20), ra=(122, 25), le=92, re=92, body=(-18, 0, 0), head=(-4, -30, 0)))
K.gkey(L2, 23, (2.3, 0.85, 0), -35, 'stand', 'grin', **dict(SITF, la=(20, 30), ra=(165, 10), re=20, body=(-6, 0, 0), head=(-10, -15, 0)))
K.gkey(L2, 25, (2.3, 0.85, 0), -35, 'stand', None, **dict(SITF, la=(20, 30), ra=(150, 15), re=60, body=(-4, 0, 0), head=(-8, -12, 0)))
chair2 = W.lounger('GoldChair2', (0, 0, 0), 0, gold=True, parent=HB['root'])
for f, loc, rot in ((12, mouth + Vector((0.4, 0, -0.3)), (0.4, 0.3, 1.2)), (14, mouth + Vector((-1.2, -0.3, -0.8)), (1.2, 0.9, 1.8)),
                    (16, Vector((3.3, 0.0, 0.9)), (2.4, 1.5, 2.6)), (17, Vector((3.4, -0.3, 0.0)), (0, 0, rad(140))),
                    (18, Vector((3.45, -0.35, 0.12)), (rad(-6), rad(4), rad(144))), (19, Vector((3.45, -0.4, 0.0)), (0, 0, rad(146)))):
    chair2.location = loc; chair2.rotation_euler = rot; chair2.keyframe_insert('location', frame=f); chair2.keyframe_insert('rotation_euler', frame=f)
spill = K.coal_plug(HB['root'], 0, 1, n=26, seed=12, name='spill')
for i, o in enumerate(spill):
    f0 = 12 + i % 5; dst = Vector((rb.uniform(1.2, 4.6), rb.uniform(-0.6, 2.4), 0.18))
    o.location = mouth + Vector((0.2, rb.uniform(-0.4, 0.4), rb.uniform(-0.4, 0.3))); o.keyframe_insert('location', frame=f0)
    o.location = (mouth + dst) / 2 + Vector((-0.5, 0, 0.4)); o.keyframe_insert('location', frame=f0 + 2)
    o.location = dst; o.keyframe_insert('location', frame=f0 + 4)
    o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=f0); o.rotation_euler = (rb.uniform(-6, 6), rb.uniform(-6, 6), 0); o.keyframe_insert('rotation_euler', frame=f0 + 4)
K.glint('chairGlint2', P + Vector((3.3, -0.7, 0.75)), 23, size=0.4)

# =========================================================================== CHUTE: the boiler room's own hollow duct (kit_q3, as shots 14-15)
bpy.context.view_layer.update()
C = K3.hollow_chute(HB); duct = C['duct']; FL = C['floor']; LC = C['L']
yt = lambda t: -LC / 2 + t * LC                          # duct-local y at axis fraction t; up-slope = -Y
def dw(p): return duct.matrix_world @ Vector(p)
chair1 = W.lounger('JamLounger', (0, yt(0.31), FL + 0.55), 0, gold=True, parent=duct)
JL = Vector((0, yt(0.31), FL + 0.55)); JR = Vector((rad(-38), rad(12), rad(62)))
for f, loc, rot in ((1, JL, JR), (3, JL + Vector((0, 0.05, 0.02)), JR + Vector((0.05, 0, 0))),
                    (4, Vector((0.05, yt(0.37), FL + 0.8)), JR + Vector((0.5, -0.3, 0.4))),
                    (6, Vector((-0.1, yt(0.45), FL + 0.65)), JR + Vector((1.2, -0.6, 0.9))),
                    (8, Vector((0.0, yt(0.56), FL + 0.55)), JR + Vector((2.0, -0.9, 1.4))),
                    (12, Vector((0.0, yt(0.72), FL + 0.5)), JR + Vector((3.4, -1.4, 2.0)))):
    chair1.location = loc; chair1.rotation_euler = rot; chair1.keyframe_insert('location', frame=f); chair1.keyframe_insert('rotation_euler', frame=f)
coal = []
for seed, n, rng, hz, nm in ((11, 30, (0.12, 0.27), None, 'JamCoal'), (5, 70, (0.04, 0.27), 1.7, 'JamCoalB')):   # same heap as shot 15
    rr = random.Random(seed)
    for i in range(n):
        tt = rr.uniform(*rng); x = rr.uniform(-0.75, 0.75) if hz is None else rr.uniform(-0.8, 0.8)
        z = FL + (rr.uniform(0.05, 0.9) * (0.27 - tt) / 0.15 if hz is None else rr.uniform(0.05, hz) * min(1.0, (0.29 - tt) / 0.12))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.12, 0.22) if hz is None else rr.uniform(0.14, 0.24))
        o = T.mesh_obj(f'{nm}{i}', bm, B.mat('CoalLump', '#1c1b1d', rough=0.85)); o.parent = duct
        o.location = (x, yt(tt), z); o.rotation_euler = (rr.random() * 3, rr.random() * 3, rr.random() * 3); coal.append((o, tt))
rc = random.Random(8)
for o, tt in coal:                                 # the avalanche: lumps nearest the jam go first and tumble down the duct
    f0 = 4 + int((0.27 - tt) * 22); dur = rc.randint(5, 8)
    o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0)
    o.location = (o.location.x * 0.8, yt(min(0.97, tt + rc.uniform(0.42, 0.62))), FL + rc.uniform(0.15, 0.45))
    o.rotation_euler = Vector(o.rotation_euler) + Vector((rc.uniform(-9, 9), rc.uniform(-9, 9), rc.uniform(-4, 4)))
    o.keyframe_insert('location', frame=f0 + dur); o.keyframe_insert('rotation_euler', frame=f0 + dur)
coal = [o for o, _ in coal]
L1 = W.louis('louis'); L1.root.parent = duct
TR1 = K3.flashlight(L1, 'L', energy=160, spot_deg=38, name='Torch1'); K3.beam_cone(TR1, 3.4, 0.9, 0.9, name='TorchBeam1')
K.gkey(L1, 1, (-0.2, yt(0.405), FL), 0, 'pull_a', 'determined', la=(75, 0), ra=(75, 0), le=15, re=15, body=(18, 0, 0), head=(-10, 0, 0))
K.gkey(L1, 3, (-0.2, yt(0.40), FL), 0, 'pull_a', 'angry', la=(80, 0), ra=(80, 0), le=10, re=10, body=(26, 0, 0), head=(-14, 0, 0))
K.gkey(L1, 4, (-0.2, yt(0.415), FL), 0, 'pull_b', 'yell', la=(55, 0), ra=(55, 0), le=60, re=60, body=(-32, 0, 0), head=(-18, 0, 0))
K.gkey(L1, 6, (-0.2, yt(0.47), FL), 0, 'stand', 'scream', la=(150, 30), ra=(150, 30), le=40, re=40, ll=(70, 8), rl=(50, 8), lk=20, rk=40, body=(-70, 0, 0), head=(-10, 0, 0))
K.gkey(L1, 8, (-0.15, yt(0.58), FL), 0, 'stand', None, la=(165, 35), ra=(140, 30), le=30, re=50, ll=(80, 10), rl=(60, 10), lk=30, rk=10, body=(-78, 0, 0), head=(-14, 0, 6))
K.gkey(L1, 12, (-0.1, yt(0.76), FL), 0, 'stand', None, la=(160, 40), ra=(160, 20), le=50, re=20, ll=(60, 10), rl=(85, 10), lk=40, rk=10, body=(-82, 0, 0), head=(-8, 0, -6))
K.point('DuctBounce', dw((0.3, yt(0.36), 0.4)), 26.0, (1.0, 0.78, 0.4), 0.5)
K.glint('ripGlint', dw((0.2, yt(0.33), FL + 0.9)), 4, size=0.4)

# =========================================================================== CAMERAS + CUTS
T.anim_setup(FRAMES)
camA = B.cam(dw((0.5, yt(0.62), 0.6)), dw((0.1, yt(0.31), -0.3)), lens=26); camA.name = 'CamChute'; camA.data.clip_start = 0.02
camA.parent = duct                                     # keyed in duct space: up = the duct's up
for f, cp, lk, lens, fo in ((1, (0.5, yt(0.6), 0.6), (0.05, yt(0.31), -0.3), 26, 2.9), (4, (0.5, yt(0.585), 0.62), (0.05, yt(0.32), -0.3), 27, 2.6),
                            (6, (0.5, yt(0.68), 0.6), (0.0, yt(0.45), -0.45), 23, 2.6), (8, (0.45, yt(0.8), 0.55), (0.0, yt(0.58), -0.55), 21, 2.4),
                            (12, (0.4, yt(0.93), 0.5), (0.0, yt(0.74), -0.6), 20, 2.0)):
    T.cam_key(camA, f, Vector(cp), Vector(lk), lens=lens, focus=fo, fstop=3.5)
cl = K.point('CamFill', (0, 0.25, 0.1), 0.0, (1.0, 0.82, 0.6), 0.4, camA)       # soft fill riding with the chute camera
for f, e in ((1, 6.0), (4, 10.0), (6, 45.0), (12, 45.0)): cl.data.energy = e; cl.data.keyframe_insert('energy', frame=f)
camB = B.cam(P + Vector((-2.2, -4.4, 1.3)), P + Vector((1.0, 2.6, 2.0)), lens=19, focus=6.0, fstop=4); camB.name = 'CamBoiler'
T.cam_key(camB, 13, P + Vector((-2.4, -4.8, 1.6)), P + Vector((1.6, 2.4, 2.4)), lens=18, focus=7.0, fstop=4)
T.cam_key(camB, 17, P + Vector((-2.2, -4.3, 1.25)), P + Vector((1.0, 2.2, 1.5)), lens=19, focus=6.0)
T.cam_key(camB, FIRE_F, P + Vector((-2.05, -4.1, 1.2)), P + Vector((0.8, 2.4, 1.5)), lens=19, focus=5.6)
T.cam_key(camB, 25, P + Vector((-0.6, -2.6, 0.95)), P + Vector((1.5, 1.6, 1.1)), lens=22, focus=3.6)
camC = B.cam((45, -266, 5), (0, -205, 85), lens=20); camC.name = 'CamStern'
T.cam_key(camC, 26, Vector((50, -270, 4)), Vector((0, -205, 92)), lens=19)
T.cam_key(camC, 29, Vector((48, -268, 5)), Vector((-2, -218, 70)), lens=19)
T.cam_key(camC, 33, Vector((44, -265, 6)), Vector((-4, -252, 20)), lens=20)
T.cam_key(camC, SNAP_F, Vector((41, -262, 7)), Vector((-4, -256, 19)), lens=21)
T.cam_key(camC, 46, Vector((39, -259, 7)), Vector((-4, -246, 14)), lens=22)
T.cam_key(camC, FRAMES, Vector((38, -256, 7)), Vector((-4, -242, 13)), lens=23)
K.cuts([(1, camA), (13, camB), (26, camC)])
for f, e in ((1, 0.1), (13, -1.0)):
    s.view_settings.exposure = e; s.keyframe_insert('view_settings.exposure', frame=f)
for fc in B._fcurves(s.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
B.finish()
for o in coal + [chair1]: K.linear(o)
B.shake(camA, 4, 12, amp=0.02, freq=7)
B.shake(camB, FIRE_F, 24, amp=0.025, freq=8, seed=3)
B.shake(camC, SNAP_F, SNAP_F + 7, amp=0.035, freq=8, seed=5)
W.embiggen()                                           # way bigger ship + shark outside (boiler/chute sets are 5 km away)

DD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode.startswith('dbg'):
    f = int(mode[3:]); s.frame_set(f); bpy.context.view_layer.update()
    print('NOSE', sh['segs'][0].matrix_world.translation, 'JAW', sh['jaw'].matrix_world.translation, 'TAIL', sh['segs'][3].matrix_world.translation)
    print('L2', L2.root.matrix_world.translation, 'L1', L1.root.matrix_world.translation)
    sys.exit(0)
if mode == 'anim':
    K.markers_for_anim(); T.render_anim(os.path.join(DD, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f); K.cam_at(s, f)
    out = os.path.join(DD, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
