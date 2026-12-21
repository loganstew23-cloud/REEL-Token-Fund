"""SHOT 08 (32.41-36.13 s, F45): Then we heard it. A crack, right across the sky.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
The globe has just been slammed upright: f1-8 it bounces + settles, the snow still swirling. On the plaza the family is frozen
(knees still bent from the slam, 'worried'); on "heard" (f7) every head SNAPS UP ('open'). Camera: low + close on the faces, then
a fast TILT UP (f8-18) to the glass sky past the clock tower. On "crack" (f20) a jagged glowing CRACK appears high on the glass and
RACES across the sky both ways (f20-40) with side branches; cold light leaks through it (emission + lights rising) and a few
glass crumbs fall. Slight shake on the crack."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 45; KEYF = dict(a=1, b=14, c=38)
rad = math.radians
F_HEAR, F_CRACK = 7, 20

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']; O = bpy.data.objects
# darker as it goes: dim the fog (sky) so the crack's light pops
fm = W.fog_mat(); next(n for n in fm.node_tree.nodes if n.type == 'EMISSION').inputs['Strength'].default_value = 0.42 * T.gain()
BOUNCE = [(1, 0.55), (3, -0.3), (5, 0.12), (7, -0.04), (10, 0.0), (F_CRACK - 1, 0.0), (F_CRACK, -0.08), (F_CRACK + 2, 0.03), (F_CRACK + 4, 0.0), (FRAMES, 0.0)]
WOB = [(1, (3.0, -2.2)), (3, (-1.6, 1.2)), (5, (0.7, -0.5)), (8, (-0.2, 0.15)), (12, (0.0, 0.0)), (FRAMES, (0.0, 0.0))]
def gstate(f):
    w = K.interp(WOB, f, lambda x: x); return ((0, 0, W.CZ + K.interp(BOUNCE, f, lambda x: x)), (w[0], w[1], 0))
G = K.Globe(gstate)

# ---------------------------------------------------------------- the family on the plaza (feet on the cobbles z 0.06)
GZ = 0.06
CAST = [('me', W.me, (0.3, -12.2), 2), ('mom', W.mom, (-1.15, -11.9), 14), ('dad', W.dad, (1.85, -11.8), -12),
        ('grandpa', W.grandpa, (-0.65, -11.0), 8), ('tX', lambda n: W.townie(4, n), (1.05, -10.9), -16)]
cast = {}
for n, fn, (x, y), rz in CAST:
    c = fn(n); c.root.parent = t; cast[n] = c
    r = random.Random(len(n)); d = r.uniform(-1, 1)
    A.plant(c, 1, (x, y, GZ), rz, 'stand', 'shock', ground=GZ, lk=38, rk=30, ll=(22, 6), rl=(16, 6), la=(30, 35), ra=(30, 35), le=30, re=30,
            body=(14, 0, 4 * d), head=(12, 6 * d, 0))
    A.plant(c, 3, (x, y, GZ), rz, 'stand', 'worried', ground=GZ, lk=18, rk=14, ll=(10, 6), rl=(8, 6), la=(16, 25), ra=(16, 25), le=20, re=20,
            body=(6, 0, 2 * d), head=(6, -8 * d, 0))
    A.plant(c, F_HEAR - 1, (x, y, GZ), rz, 'stand', None, ground=GZ, la=(6, 12), ra=(6, 12), le=14, re=14, body=(2, 0, 0), head=(4, 10 * d, 0))
    A.plant(c, F_HEAR + 1, (x, y, GZ), rz, 'stand', 'open', ground=GZ, la=(10, 16), ra=(10, 16), le=20, re=20, body=(-8, 0, 0), head=(-42, 4 * d, 0))
    A.plant(c, F_HEAR + 3, (x, y, GZ), rz, 'stand', None, ground=GZ, la=(8, 14), ra=(8, 14), le=18, re=18, body=(-6, 0, 0), head=(-38, 3 * d, 0))
    A.plant(c, F_CRACK + 1, (x, y, GZ), rz, 'stand', 'shock' if n != 'me' else 'open', ground=GZ, la=(30, 30), ra=(30, 30), le=60, re=60,
            body=(-10, 0, 0), head=(-44, 0, 0))
    A.plant(c, FRAMES, (x, y, GZ), rz, 'stand', None, ground=GZ, la=(34, 30), ra=(34, 30), le=70, re=70, body=(-10, 0, 0), head=(-46, 2 * d, 0))

T.anim_setup(FRAMES)
G.key(1, FRAMES)
W.snow(n=22000, size=(0.05, 0.11))
W.snow('SnowNear', n=600, size=(0.025, 0.05), half=6.0, centre=(0.6, -13.0, 14 + 2.5), seed=13)
W.snow_fall(1, FRAMES, speed=0.9, swirl=lambda f: K.interp([(1, 7.0), (12, 3.0), (30, 1.6), (FRAMES, 1.4)], f))

# ---------------------------------------------------------------- camera: low + close on the faces, fast tilt up to the sky
CAM = [(1, (0.45, -15.35, 1.2)), (8, (0.6, -15.1, 1.15)), (18, (0.9, -15.6, 1.0)), (FRAMES, (1.0, -16.2, 1.0))]
LOOK = [(1, (0.25, -11.8, 1.55)), (F_HEAR + 1, (0.35, -11.8, 1.6)), (11, (0.9, -9.0, 7.0)), (14, (2.8, -4.0, 18.0)),
        (18, (5.5, 2.0, 36.0)), (F_CRACK, (5.6, 2.2, 36.5)), (FRAMES, (5.9, 2.6, 37.5))]
LENS = [(1, 27), (F_HEAR + 1, 26), (18, 17), (FRAMES, 19)]
cam = B.cam((0.45, -15.35, 1.2), (0.25, -11.8, 1.55), lens=27, focus=3.3, fstop=2.8)
for f in range(1, FRAMES + 1):
    if f > 20 and f % 2 and f != FRAMES: continue
    pw, lw = G.w(f, K.interp(CAM, f)), G.w(f, K.interp(LOOK, f))
    foc = 3.3 if f <= F_HEAR + 1 else K.interp([(F_HEAR + 1, 3.3), (16, 30.0), (FRAMES, 40.0)], f)
    K.cam_key_up(cam, f, pw, lw, (0, 0, 1), 0.0, lens=K.interp(LENS, f), focus=foc, fstop=K.interp([(1, 2.8), (14, 8.0)], f))

# ---------------------------------------------------------------- THE CRACK: starts where the camera looks, races both ways + branches
s.frame_set(F_CRACK); bpy.context.view_layer.update()
cw = cam.matrix_world.translation.copy(); dv = (cam.matrix_world.to_3x3() @ Vector((0, 0.18, -1))).normalized()   # a bit above centre
C0 = Vector((0, 0, W.CZ)); RC = 47.85
b = 2 * dv.dot(cw - C0); c = (cw - C0).length_squared - RC * RC; tt = (-b + math.sqrt(b * b - 4 * c)) / 2
hit = cw + dv * tt; d0 = (W.H['globe'].matrix_world.inverted() @ hit).normalized()
print('crack start (globe space)', tuple(round(x, 1) for x in d0 * RC))
core, glow = K.crack_mats()
gl = W.H['globe']; objs = []
SPEED = 2.6
upv = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0)))
mains = []
for k, hd in enumerate((upv, -upv)):
    pts = K.crack_path(d0, hd + Vector((0.25 if k else -0.2, 0, 0)), 52.0, step=1.5, jag=0.55, seed=3 + k, R=RC)
    K.crack_strips(f'Crack{k}', pts, 0.2, F_CRACK, SPEED, gl, core, glow, glow_w=8.0, objs=objs); mains.append(pts)
r = random.Random(8); n_br = 0
for k, pts in enumerate(mains):
    dist = 0.0
    for i in range(2, len(pts) - 3):
        dist += (pts[i] - pts[i - 1]).length
        if r.random() < 0.28:
            tang = (pts[i + 1] - pts[i]).normalized(); nrm = pts[i].normalized(); side = nrm.cross(tang) * (1 if r.random() < 0.5 else -1)
            bp = K.crack_path(pts[i], tang * 0.6 + side, r.uniform(4, 11), step=1.1, jag=0.6, seed=50 + n_br, R=RC)
            K.crack_strips(f'CrackB{n_br}', bp, 0.1, F_CRACK + dist / SPEED, SPEED * 0.8, gl, core, glow, glow_w=7.0, objs=objs); n_br += 1
for f, cs, gs in ((1, 0.0, 0.0), (F_CRACK - 1, 0.0, 0.0), (F_CRACK, 9.0, 0.6), (F_CRACK + 3, 6.0, 0.4), (30, 8.0, 0.5), (FRAMES, 11.0, 0.75)):
    K.key_crack_glow(f, cs, gs)
# light leaking in: cold lights just under the crack, switching on as the fronts pass
for k, pts in enumerate(mains):
    for j, i in enumerate((2, 12, 24)):
        if i >= len(pts): continue
        p = pts[i] * 0.95; L = W.light(f'Leak{k}{j}', tuple(p), 4500, (0.75, 0.88, 1.0), 1.5, gl); L.visible_camera = False; L.visible_glossy = False
        dist = sum((pts[q] - pts[q - 1]).length for q in range(1, i + 1)); fon = F_CRACK + dist / SPEED
        L.data.energy = 0.0; L.data.keyframe_insert('energy', frame=1); L.data.keyframe_insert('energy', frame=max(2, fon))
        L.data.energy = 4500 * T.gain(); L.data.keyframe_insert('energy', frame=fon + 3)
# glass crumbs fall from the crack
Mc = B.mat('Crumb', '#dff3ff', rough=0.05, emit=0.6, haze=False)
for k in range(22):
    pts = mains[k % 2]; i = r.randint(1, min(len(pts) - 1, 18)); p = pts[i] * 0.985
    dist = sum((pts[q] - pts[q - 1]).length for q in range(1, i + 1)); f0 = F_CRACK + dist / SPEED + r.uniform(0, 3)
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=0, radius=r.uniform(0.08, 0.22))
    o = T.mesh_obj(f'Crumb{k}', bm, Mc); o.parent = gl; o.scale = (1.0, 0.5, 1.3)
    g_end = p + Vector((r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), -min(26.0, (f0 > FRAMES - 4) * 0 + (FRAMES - f0) * 1.3)))
    B.show(o, 1, False); B.show(o, int(f0), True)
    A.key_obj(o, int(f0), loc=tuple(p), rot=(0, 0, 0)); A.key_obj(o, FRAMES, loc=tuple(g_end), rot=(r.uniform(200, 700), r.uniform(200, 700), 0))

B.finish()
for o in objs:                                  # crack reveal: linear growth per segment
    for fc in B._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
A.linear([O[f'Crumb{k}'] for k in range(22)])
B.shake(cam, 1, 6, amp=0.02, freq=7, seed=8)
B.shake(cam, F_CRACK, F_CRACK + 6, amp=0.012, freq=8, seed=9)
B.shake(cam, F_CRACK + 6, FRAMES, amp=0.003, freq=4, seed=10)
for f in (1, 14, 38):
    s.frame_set(f); print('frame', f)
    K.visible(s, cam, [(n, c.neck.matrix_world.translation) for n, c in cast.items()] + [('tower top', G.w(f, (0, 0, 31))), ('crack0', hit)])
roots = [h for h, _ in W.H['houses']] + [o for o in O if o.name.startswith('pine') and o.parent == t and '_' not in o.name]
roots += [o for o in O if o.name.startswith('lamp') and o.parent == t and '_' not in o.name]
K.hide_unseen(s, cam, roots, range(1, FRAMES + 1, 2))
K.haze_not_lights()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
