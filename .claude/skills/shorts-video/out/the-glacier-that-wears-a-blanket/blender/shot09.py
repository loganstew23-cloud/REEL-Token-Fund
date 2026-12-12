"""SHOT 9 (35.43-40.29 s, 58 frames): His cave's ceiling drips, sags, then crashes down into a muddy brown river.
Heatwave. Inside his bare-ice cave (wet, darker walls): fat drips fall from the ceiling onto the tourists ("drips"), the roof
sags lower in two lurches ("sags"), the tourists run out past the camera as it pulls back fast outside; the roof crashes down
in big chunks of ice, the ice face slumps over the mouth in a burst of ice dust ("crashes down"), and a muddy brown river gushes
out over his boardwalk ("into a muddy brown river"). The rival stands in the mud, turns to us, jaw dropped.
Camera note: it starts inside near the mouth looking INTO the cave (so the drips land on faces and the tourists can run out
past it), then pulls back outside, never cutting.
usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import kit_q3 as K
import bpy
from mathutils import Vector
T = W.T
rad = math.radians

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 58; KEYF = dict(a=1, b=22, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
s.render.threads_mode = 'FIXED'; s.render.threads = 1
H = W.build(sun_energy=5.6, near_trees=False)
K.heatwave(H, 5.6)
T.anim_setup(FRAMES)
CR = H['his_cave']; bpy.context.view_layer.update()
ZF = -0.92
def LW(x, y, z): return K.L2W(CR, (x, y, z))
def floor(x, y): return LW(x, y, ZF) + Vector((0, 0, 0.004))
def ground(x, y): return Vector((x, y, W.surf_z(x, y, names=('Terrain', 'his_walk')) + 0.004))
MOUTH = LW(0, -0.5, ZF)

# ---- his cave in the heat: wet darker walls, ice bench, sagging roof, lamps that drop and flicker
shell = bpy.data.objects['his_cave_shell']; shell.data.materials[0] = K.wet_cave_mat()
K.cave_trough(CR, 'his_trough', mat_name='cave_floor_wet', base=K.wet_cave_mat())
YC, WY, DEPTH = 5.0, 3.6, 2.0
sag = K.sag_shell(shell, yc=YC, wy=WY, depth=DEPTH)
SAG = [(1, 0.0), (14, 0.0), (15, -0.03), (17, 0.42), (18, 0.37), (21, 0.38), (22, 0.33), (24, 0.86), (25, 0.8), (27, 0.82), (30, 1.0)]
for f, v in SAG:
    sag.value = max(0.0, v); sag.keyframe_insert('value', frame=f)
def sag_v(f):
    for (fa, a), (fb, b) in zip(SAG[:-1], SAG[1:]):
        if fa <= f <= fb: return max(0.0, a + (b - a) * (f - fa) / (fb - fa))
    return SAG[-1][1]
for k in range(1, 6):
    lo = bpy.data.objects[f'his_cave_lamp{k}']; y = lo.location.y; z0 = lo.location.z - 0.5   # hung lower: no hot spot on the wet roof
    for f, v in SAG:
        lo.location.z = z0 - K.sag_at(y, YC, WY, DEPTH) * max(0.0, v) * 0.95; lo.keyframe_insert('location', frame=f)
    for f, e in [(1, 120), (23, 120), (24, 30), (25, 150), (27, 20), (28, 130), (30, 0), (FRAMES, 0)]:   # dimmer (wet glossy roof), flicker, die
        lo.data.energy = e; lo.data.keyframe_insert('energy', frame=f)

# ---- tourists inside (different i each; i=3's knit hat lifted above the brows)
TOUR = [(0, -0.7, 3.6, 0.35), (1, 0.6, 4.6, -0.45), (2, -0.25, 5.6, 0.1),
        (3, 0.75, 6.6, -0.25), (16, -0.75, 7.6, 0.3)]
tours = []
for i, x, y, rz in TOUR:
    t = W.tourist(i); K.fix_tourist_hat(t); T.neck_rig(t); tours.append((t, x, y, rz))
s.frame_set(1); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def roof_above(p):
    ok, loc, n, idx, ob, m = bpy.context.scene.ray_cast(dg, p + Vector((0, 0, 0.05)), Vector((0, 0, 1)))
    return loc if ok and ob.name.startswith('his_cave') else p + Vector((0, 0, 2.0))

# drips: (tourist index or None, local x, local y, start frame)
DRIPS = [(2, None, None, 1), (None, 0.15, 4.2, 2), (1, None, None, 4), (None, -0.6, 6.2, 5), (0, None, None, 7),
         (None, 0.35, 2.6, 8), (2, None, None, 10), (None, -0.2, 3.1, 12), (4, None, None, 6), (3, None, None, 9),
         (None, 0.8, 5.2, 14), (None, -0.9, 4.4, 16), (1, None, None, 13), (None, 0.1, 6.9, 18)]
hits = {}
for k, (ti, x, y, f0) in enumerate(DRIPS):
    if ti is not None:
        t, tx, ty, _ = tours[ti]; P = floor(tx, ty); land = P + Vector((0.03, -0.05, t.h + 0.01))
    else:
        land = floor(x, y) + Vector((0, 0, 0.02))
    top = roof_above(land) - Vector((0, 0, 0.08)); dz = top.z - land.z
    nf = max(3, int(math.ceil(math.sqrt(2 * dz / 9.8) * 12)))
    d = K.drip(f'drip{k}', r=0.06); K.key_arc(d, f0, f0 + nf, top, (0, 0, 0))
    fh = f0 + nf
    sp = K.splat(f'splat{k}', r=0.1); sp.location = land
    for f, sc in [(1, 0.01), (fh, 0.01), (fh + 1, 1.1), (fh + 3, 1.3), (fh + 4, 0.01)]:
        sp.scale = (sc, sc, sc); sp.keyframe_insert('scale', frame=f)
    if ti is not None: hits.setdefault(ti, []).append(fh)

# acting before the run: idle look-around, flinch on every hit (hands over the head), look up at the sagging roof
RUN0 = [19, 19, 20, 20, 21]                                   # run start per tourist (key frames)
def pose_tourist(t, f, kind, x, y, rz, j):
    P = floor(x, y); t.place(P, rot_z=rz); bpy.context.view_layer.update(); h = t.h
    if kind == 'idle':
        legL, legR = T.stand_legs_spread(t, 0.03); arms = (None, None); look = (0.08 * math.sin(j + f * 0.3), 0.04); head = dict(turn=12 * math.sin(j * 2 + f * 0.2)); ex = 'smile'
    elif kind == 'flinch':
        legL, legR = T.stand_legs_spread(t, 0.04, knee_bend=0.04)
        arms = tuple(T.arm_to(t, sd, Vector((sx * 0.12, -0.05, t.head_z + t.r * 0.95)), bend=(sx, 0.2, 0.3)) for sd, sx in (('L', 1), ('R', -1)))
        look = (0.0, 0.12); head = dict(back=-14, side=6 * (1 if j % 2 else -1)); ex = 'worried'
    elif kind == 'cover':
        legL, legR = T.stand_legs_spread(t, 0.04)
        arms = tuple(T.arm_to(t, sd, Vector((sx * 0.16, -0.02, t.head_z + t.r * 0.8)), bend=(sx, 0.2, 0.3)) for sd, sx in (('L', 1), ('R', -1)))
        look = (0.0, 0.16); head = dict(back=8); ex = 'worried'
    elif kind == 'lookup':
        legL, legR = T.stand_legs_spread(t, 0.035)
        arms = (T.arm_up(t, 1, 0.45, out=1.2), T.arm_up(t, -1, 0.45, out=1.2)); look = (0.0, 0.2); head = dict(back=18); ex = 'worried'
    else:                                                     # 'crouch': anticipation of the run
        legL, legR = T.stand_legs_spread(t, 0.05, knee_bend=0.08)
        arms = (T.arm_up(t, 1, 0.15, out=1.3), T.arm_up(t, -1, 0.15, out=1.3)); look = (0.0, -0.05); head = dict(back=-6); ex = 'laugh'
    T.pose_true(t, armL=arms[0], armR=arms[1], legL=legL, legR=legR)
    t.expr(ex); T.look(t, *look); t.key(f); T.key_head(t, f, **head)

for j, (t, x, y, rz) in enumerate(tours):
    beats = {1: 'idle', 6: 'idle', 11: 'idle'}
    for fh in hits.get(j, []):
        beats[fh] = 'idle' if fh - 1 not in beats else beats[fh - 1]; beats[fh + 1] = 'flinch'; beats[fh + 3] = 'cover'
    beats[16] = beats.get(16, 'cover'); beats[18] = 'lookup'; beats[RUN0[j] - 1] = 'crouch'
    for f in sorted(beats):
        if f < RUN0[j]: pose_tourist(t, f, beats[f], x, y, rz, j)

# the run: down the plank floor, out of the mouth past the camera, then off to both sides of the meadow
EXIT = [(5.0, -20.0), (31.0, -6.0), (4.0, -25.0), (33.0, -10.0), (9.0, -31.0)]     # far off, so nobody stops in frame
SPEED = 0.75                                                  # m per key frame (a panicked dash)
for j, (t, x, y, rz) in enumerate(tours):
    pts = [floor(x, y), floor(x * 0.8, 1.5), floor(x * 0.7, 0.05), ground(18.0 + x * 0.7, -4.0)]
    ex, ey = EXIT[j]; m = Vector(pts[-1].xy)
    for u in (0.35, 0.7, 1.0):
        q = m.lerp(Vector((ex, ey)), u); pts.append(ground(q.x, q.y))
    length = sum((b - a).length for a, b in zip(pts[:-1], pts[1:]))
    f1 = RUN0[j] + int(round(length / SPEED)); f1 += (f1 - RUN0[j]) % 2
    t.expr('worried'); T.look(t, 0.0, 0.04); T.run_keys(t, RUN0[j], f1, pts, step=2, phase=j)

# ---- the crash: roof chunks fall inside from deep to the mouth, then the ice face slumps over the mouth
rub = W.ice_mat(dirty=0.6, name='ice_rubble'); rnd = random.Random(9)
for k in range(16):
    y = 13.0 - k * 0.68 + rnd.uniform(-0.2, 0.2); x = rnd.uniform(-1.9, 1.9)
    fs = int(round(25 + (13.0 - y) * 0.75))
    c = K.chunk(f'roofchunk{k}', rnd.uniform(0.35, 0.75), 30 + k, rub)
    roof_z = math.sqrt(max(W.CAVE_R ** 2 - x * x, 0.5)) - K.sag_at(y, YC, WY, DEPTH) * 1.0 - 0.3
    p0 = LW(x, y, roof_z); p1 = floor(x * 0.9, y - 0.3) + Vector((0, 0, 0.25))
    K.hide_key(c, 1, True); K.hide_key(c, fs, False)
    nf = 4
    for i in range(nf + 1):
        u = i / nf; c.location = p0.lerp(p1, u * u); c.rotation_euler = (u * rnd.uniform(1, 3), u * rnd.uniform(-2, 2), u * 2)
        K.key_obj(c, fs + i)
    c.location = p1 + Vector((0, 0, 0.12)); K.key_obj(c, fs + nf + 1); c.location = p1; K.key_obj(c, fs + nf + 2)

blob = K.chunk('slump', 3.4, 77, rub); blob.scale = (1.35, 0.95, 0.95)
BEND = MOUTH + Vector((0.2, -1.2, 1.1)); BTOP = MOUTH + Vector((0, 0.6, 10.0))
K.hide_key(blob, 1, True); K.hide_key(blob, 33, False)
for f, p, sc, rx in [(33, BTOP, (1.35, 0.95, 0.95), 0.0), (35, BTOP.lerp(BEND, 0.45), (1.3, 0.95, 1.05), 0.05),
                     (37, BEND, (1.5, 1.05, 0.75), 0.1), (38, BEND + Vector((0, 0, 0.25)), (1.3, 0.95, 1.0), 0.1),
                     (40, BEND, (1.38, 0.98, 0.92), 0.1), (FRAMES, BEND, (1.38, 0.98, 0.92), 0.1)]:
    blob.location = p; blob.scale = sc; blob.rotation_euler = (rx, 0, 0.2); K.key_obj(blob, f, scale=True)
# the timber frame tumbles out in front of the slump
for nm, land, rot in [('his_cave_lintel', (18.6, -6.6), (0.1, 0.25, 0.5)), ('his_cave_jamb-1', (15.6, -5.9), (rad(85), 0.1, -0.35)),
                      ('his_cave_jamb1', (20.7, -5.5), (rad(80), -0.2, 0.4))]:
    o = bpy.data.objects[nm]; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    e0 = o.rotation_euler.copy(); p0 = o.location.copy(); K.key_obj(o, 1); K.key_obj(o, 35)
    g = ground(*land) + Vector((0, 0, 0.2))
    o.location = p0.lerp(g, 0.55) + Vector((0, 0, 0.6)); o.rotation_euler = (e0.x + rot[0] * 0.6, rot[1] * 0.6, rot[2] * 0.6); K.key_obj(o, 37)
    o.location = g; o.rotation_euler = (e0.x * 0 + rot[0], rot[1], rot[2]); K.key_obj(o, 39)
    o.location = g + Vector((0, 0, 0.12)); K.key_obj(o, 40); o.location = g; K.key_obj(o, 41)
# chunks spraying out onto the meadow
for k in range(10):
    a = rad(-150 + k * 13 + rnd.uniform(-5, 5)); v = Vector((math.cos(a) * rnd.uniform(3.5, 6), math.sin(a) * rnd.uniform(3.5, 6) - 1.5, rnd.uniform(2.5, 4.5)))
    c = K.chunk(f'spray{k}', rnd.uniform(0.25, 0.55), 60 + k, rub)
    p0 = MOUTH + Vector((rnd.uniform(-2, 2), -2.4, rnd.uniform(1.0, 2.5)))
    f0 = 37; tt = 0; fl = f0
    K.hide_key(c, 1, True); K.hide_key(c, f0, False)
    for f in range(f0, f0 + 12):
        tt = (f - f0) / 12; p = p0 + v * tt + Vector((0, 0, -4.9 * tt * tt)); gz = W.surf_z(p.x, p.y, names=('Terrain', 'his_walk')) + 0.15
        if p.z <= gz: p.z = gz; c.location = p; K.key_obj(c, f); break
        c.location = p; c.rotation_euler = (tt * 6, tt * 4, k); K.key_obj(c, f)
dust = T.snow_puffs('icedust', MOUTH + Vector((0, -2.8, 0.5)), n=26, seed=5, r0=1.5, r1=6.5, f0=36, f1=49, rise=2.5, size=(0.35, 0.9))
for n_ in bpy.data.materials['SnowPuff'].node_tree.nodes:                  # ice dust a little grey: no white glare blobs
    if n_.type == 'BSDF_DIFFUSE': n_.inputs['Color'].default_value = (0.55, 0.6, 0.66, 1)
dust_in = T.snow_puffs('icedust_in', LW(0, 7.0, ZF + 0.6), n=12, seed=6, r0=0.5, r1=2.2, f0=27, f1=36, rise=1.2, size=(0.3, 0.7))

# ---- the muddy brown river gushes out over his boardwalk
PATH = [(18.0, -2.2), (18.9, -5.0), (20.3, -7.6), (21.6, -9.4), (24.5, -13.4), (28.0, -18.2), (32.0, -23.6)]
WID = [3.0, 4.2, 5.0, 5.6, 6.5, 7.5, 8.5]
WALK_A, WALK_D = Vector((18.0, -4.5)), Vector((0.598, -0.802))
def mud_z(x, y, d):
    g = W.surf_z(x, y, names=('Terrain',)); q = Vector((x, y)) - WALK_A
    off = abs(q.x * -WALK_D.y + q.y * WALK_D.x)                 # distance to the boardwalk's centre line
    walk = W.surf_z(x, y, names=('his_walk',)) if off < 1.0 else g
    m = (Vector((x, y)) - Vector((18.0, -2.4))).length
    wave = 0.07 * math.sin(x * 2.3 + y * 1.7) * math.sin(y * 1.1 - x * 0.6)
    return max(g + 0.03 + 0.42 * math.exp(-(d / 2.0) ** 2) + wave, walk + 0.07) + 1.1 * math.exp(-m / 1.8)
river = K.mud_river('mud_river', PATH, WID, mud_z)
rev = T.sphere('river_reveal', 1.0, MOUTH + Vector((0, -0.6, 0)), None, seg=32, ring=16); rev.hide_render = True; rev.display_type = 'WIRE'
bo = river.modifiers.new('reveal', 'BOOLEAN'); bo.operation = 'INTERSECT'; bo.object = rev; bo.solver = 'EXACT'
for f, r in [(1, 0.01), (38, 0.01), (40, 3.2), (42, 6.0), (44, 8.6), (47, 11.5), (52, 15.5), (FRAMES, 22.0)]:
    rev.scale = (r, r, r); rev.keyframe_insert('scale', frame=f)
fl = bpy.data.materials['mud_water'].node_tree.nodes['FLOW']
for f, k in [(1, 0.0), (FRAMES, 7.0)]:
    fl.inputs['Location'].default_value = (-0.6 * k, 0.8 * k, 0); fl.inputs['Location'].keyframe_insert('default_value', frame=f)

# ---- the rival on his boardwalk: recoils at the crash, then turns to us, jaw dropped, standing in the mud
r = W.rival(); mo = K.jaw_drop_mouth(r); T.neck_rig(r)
RX, RY = 21.55, -9.3
rz_cave = T.rot_to(Vector((18.0, -2.0)) - Vector((RX, RY)))
CAM_END = Vector((19.5, -15.0, 2.3))
rz_cam = T.rot_to(CAM_END.xy - Vector((RX, RY)))
RZ = max(W.surf_z(RX + dx, RY + dy, names=('his_walk',)) for dx, dy in ((0, 0), (0.1, 0.1), (-0.1, -0.1)))
def riv(f, rz, lean, arms, legs, ex, look, head, jaw=False, dz=0.0):
    r.place((RX, RY, RZ + dz), rot_z=rz); r.root.rotation_euler.x = lean; bpy.context.view_layer.update()
    T.pose_true(r, armL=arms[0], armR=arms[1], legL=legs[0], legR=legs[1])
    r.expr(ex)
    if jaw: K.brows_up(r, 0.1)
    T.look(r, *look); r.key(f); T.key_head(r, f, **head)
    for ob, hid in ((mo, not jaw), (r.face['mouth'], jaw)):
        ob.hide_render = hid; ob.keyframe_insert('hide_render', frame=f)
hips = (T.hand_on_hip(r, 'L'), T.hand_on_hip(r, 'R')); stand = T.stand_legs_spread(r, 0.04)
up = (T.arm_up(r, 1, 0.85, out=1.3), T.arm_up(r, -1, 0.85, out=1.3)); half = (T.arm_up(r, 1, 0.45, out=1.4), T.arm_up(r, -1, 0.45, out=1.4))
limp = tuple((T.shoulders(r)[sd] + Vector((sx * 0.06, -0.05, -0.2)), T.shoulders(r)[sd] + Vector((sx * 0.05, -0.1, -0.5))) for sd, sx in (('L', 1), ('R', -1)))
crouch = T.stand_legs_spread(r, 0.05, knee_bend=0.06)
riv(1, rz_cave + 0.2, 0.0, hips, stand, 'proud', (0, 0), dict())
riv(30, rz_cave + 0.2, 0.0, hips, stand, 'proud', (0, 0), dict())
riv(32, rz_cave + 0.1, 0.0, hips, stand, 'neutral', (0.1, 0), dict(turn=20))          # tourists dash past him
riv(35, rz_cave, 0.0, hips, crouch, 'worried', (0, 0.05), dict(back=-4), dz=-0.02)   # anticipation
riv(37, rz_cave, 0.16, up, stand, 'worried', (0, 0.12), dict(back=14))               # recoil at the crash (overshoot)
riv(38, rz_cave, 0.11, up, stand, 'worried', (0, 0.1), dict(back=10))
riv(41, rz_cave, 0.08, half, stand, 'worried', (0, 0.08), dict(back=6))
riv(45, rz_cave, 0.06, half, stand, 'sad', (0, 0.0), dict(back=3))                   # the mud reaches his shoes: hold
riv(46, rz_cave - 0.12, 0.03, half, crouch, 'sad', (0, -0.08), dict(back=-6), dz=-0.02)  # anticipation, looks down
riv(48, rz_cam + 0.18, 0.0, limp, stand, 'neutral', (0, 0.02), dict(back=4, side=4), jaw=True)   # turns to us, jaw drops (overshoot)
riv(49, rz_cam, 0.0, limp, stand, 'neutral', (0, 0.0), dict(back=2, side=2), jaw=True)
for f in (52, 55, FRAMES):
    riv(f, rz_cam + 0.02 * math.sin(f), 0.0, limp, stand, 'neutral', (0.02 * math.sin(f * 2), 0.0), dict(back=2, side=2 + math.sin(f)), jaw=True)

# ---- camera: inside near the mouth looking in -> pulls back fast outside as it falls in -> settles on the rival
cam, tgt, fo = T.cam_rig(LW(0.15, 1.6, 0.55), LW(-0.1, 11.0, 0.3), lens=20, fstop=3.5)
for f, cl, tl, lens, foc in [(1, LW(0.15, 1.6, 0.5), LW(-0.1, 11.0, 0.35), 20, floor(-0.25, 5.6) + Vector((0, 0, 1.4))),
                             (14, LW(0.12, 1.7, 0.5), LW(-0.1, 11.0, 1.4), 19, floor(-0.25, 5.6) + Vector((0, 0, 1.5))),
                             (22, LW(0.1, 1.4, 0.55), LW(0.0, 11.0, 1.1), 19, floor(0, 3.0) + Vector((0, 0, 1.4))),
                             (31, LW(0.2, -2.6, 1.1), LW(0.0, 8.0, 0.8), 21, floor(0, 0.5) + Vector((0, 0, 1.4))),
                             (40, Vector((17.6, -14.5, 3.6)), MOUTH + Vector((0.6, 0.0, 2.2)), 22, Vector((RX, RY, RZ + 1.5))),
                             (FRAMES, CAM_END, Vector((20.7, -5.0, RZ + 1.9)), 25, Vector((RX, RY, RZ + 1.6)))]:
    T.cam_key_rig(cam, tgt, f, cl, tl, lens=lens, fo=fo, focus=foc)

T.key_light(floor(0, 4.5) + Vector((0, 0, 1.2)), (0.0, -1.0, 0.1), dist=2.6, size=1.2, energy=70)
T.key_light(Vector((RX, RY, RZ + 1.2)), (-0.2, -1.0, 0.45), dist=5.0, size=2.5, energy=220, color=(1.0, 0.9, 0.75))   # close + small: lights him, not the ice face
T.smooth_keys()
for ob in bpy.data.objects: K.const_keys(ob)

D = os.path.dirname(HERE); NN = '09'
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
elif mode == 'probe':
    for f in (1, 22, 31, 40, 50, 58):
        s.frame_set(f); print('PROBE', f, 'cam', tuple(round(v, 2) for v in cam.matrix_world.translation), 'rival', tuple(round(v, 2) for v in r.root.location),
                              [tuple(round(v, 1) for v in t.root.location) for t, *_ in tours])
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
