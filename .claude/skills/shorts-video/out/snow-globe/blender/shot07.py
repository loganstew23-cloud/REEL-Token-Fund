"""SHOT 07 (28.72-32.41 s, F44): On day three, we were upside down, and the snow fell up.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
The globe is UPSIDE DOWN (rot X 180, slow sway). The camera starts level with the WORLD (the town hangs overhead, roofs and the
tower pointing down) and ROLLS 180 deg over f1-30 so the town ends right-side-up on screen. The town hangs: me from a lamp arm,
a townie from the next lamp, a second townie dangling from her feet, legs toward the glass sky; houses hang off their tie-down
ropes; a gift drops away from the tree into the sky. "the snow fell up" f32-44: the snow streams from the ground up into the
sky; I look at it, then at the camera ('open')."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 44; KEYF = dict(a=1, b=18, c=40)
rad = math.radians
F_ROLL1, F_SNOW = 30, 32

s = W.setup('globe', spp=spp, pct=pct)
W.globe(); W.town()
t = W.H['town']; O = bpy.data.objects
def gstate(f): return ((0.1 * math.sin(f * 0.3), 0.15 * math.sin(f * 0.21), W.CZ), (180 + 2.5 * math.sin(f * 0.22), 1.6 * math.cos(f * 0.17), 0.8 * math.sin(f * 0.13)))
G = K.Globe(gstate)
for o in list(O):                                   # the ring pine right by the camera path -> out of the way
    if o.name.startswith('pine') and o.parent == t and (o.location.xy - Vector((8.5, -19.5))).length < 4.5:
        o.location.x, o.location.y = 21.0 * math.cos(rad(-86)), 21.0 * math.sin(rad(-86)); print('moved', o.name)
under = T.sun(elev=-32, azim=200, energy=2.4, color=(1.0, 0.72, 0.48), angle=4.0); under.name = 'UnderSun'   # lamp light from below
# houses hang off their ropes (stakes stay in the ground)
rr = random.Random(2)
for ho, inf in W.H['houses']:
    K.free_stakes(ho); p0 = ho.location.copy(); rz = ho.rotation_euler.z; d = rr.uniform(1.0, 1.8); ph = rr.uniform(0, 6)
    for f in range(1, FRAMES + 1, 4):
        ho.location = p0 + Vector((0, 0, d + 0.15 * math.sin(f * 0.35 + ph)))
        ho.rotation_euler = (rad(2 * math.sin(f * 0.3 + ph)), rad(2 * math.cos(f * 0.25 + ph)), rz)
        ho.keyframe_insert('location', frame=f); ho.keyframe_insert('rotation_euler', frame=f)
# a gift drops away from the tree, up into the sky; the tree sways
g = O['XTree_gift2']; p0 = g.location.copy()
A.key_obj(g, 1, loc=(p0.x, p0.y, p0.z + 0.3), rot=(0, 0, 20)); A.key_obj(g, 8, loc=(p0.x, p0.y, p0.z + 0.6), rot=(10, 0, 25))
A.key_obj(g, 30, loc=(p0.x + 0.8, p0.y - 0.6, p0.z + 9.0), rot=(220, 80, 60)); A.key_obj(g, FRAMES, loc=(p0.x + 1.2, p0.y - 1.0, p0.z + 19.0), rot=(400, 160, 90))
xt = W.H['xtree']
for f in range(1, FRAMES + 1, 5):
    xt.rotation_euler = (rad(2.5 * math.sin(f * 0.25)), rad(2 * math.cos(f * 0.2)), 0); xt.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- the hanging people (gravity is town +Z: heads toward the ground)
def lamp_grip(a):
    lp = Vector((13.6 * math.cos(rad(a)), 13.6 * math.sin(rad(a)), 0)); rz = rad(a - 90)
    return lp + Vector((math.sin(rz), -math.cos(rz), 0)) * 0.92 + Vector((0, 0, 4.95))
GM, GA = lamp_grip(-75), lamp_grip(-105)
UP = Vector((0, 0, -1))
CAMP = [(1, (10.6, -21.6, 5.4)), (F_ROLL1, (9.0, -17.8, 6.0)), (FRAMES, (8.4, -14.6, 6.3))]
def to_cam(p, f): c = Vector(K.interp(CAMP, f)); d = c - Vector(p); d.z = 0; return d.normalized()
me = W.me(); me.root.parent = t
ta = W.townie(1, 'tA'); ta.root.parent = t
tb = W.townie(6, 'tB'); tb.root.parent = t
s.frame_set(1)
HANG = dict(la=(176, 4), ra=(176, 4), le=6, re=6, ll=(4, 5), rl=(-4, 5), lk=6, rk=10)
for f in list(range(1, FRAMES + 1, 2)) + [FRAMES]:
    sw = math.sin(f * 0.45)
    if f < 12: hd, ex = (-6, 18 * math.sin(f * 0.9), 0), ('scream' if f < 6 else None)
    elif f < F_SNOW: hd, ex = (-10, -8, 0), ('open' if f == 13 else None)
    elif f < 38: hd, ex = (34, 20, 0), ('open' if f == F_SNOW + 1 else None)       # looks at the snow streaming toward his feet (the sky)
    else: hd, ex = (-4, 4, 0), ('shock' if f == 39 else None)                      # then at the camera
    pose = dict(HANG, ll=(6 + 12 * sw, 6), rl=(-4 - 12 * sw, 6), lk=8 + 10 * abs(sw), head=hd, body=(0, 0, 4 * sw))
    K.hang_key(me, f, GM, UP, to_cam(GM, f), pose, ex)
    pa = dict(HANG, ll=(8 - 10 * sw, 10), rl=(-8 + 10 * sw, 10), lk=12, rk=6, head=(-14, -10 * sw, 0), body=(0, 0, -5 * sw))
    K.hang_key(ta, f, GA, UP, to_cam(GA, f) + Vector((0.4, 0, 0)), pa, 'scream' if f == 1 else ('worried' if f == 25 else None))
    feet = K.feet_mid(ta)
    pb = dict(HANG, la=(178, 2), ra=(178, 2), ll=(10 * sw, 14), rl=(-10 * sw, 14), lk=20, rk=4, head=(-24, 14 * sw, 0))
    K.hang_key(tb, f, feet + Vector((0, 0, 0.05)), UP, to_cam(feet, f) + Vector((-0.3, 0, 0)), pb, 'scream' if f == 1 else ('open' if f == 21 else None))

T.anim_setup(FRAMES)
G.key(1, FRAMES)
W.snow(n=14000, size=(0.05, 0.11))
W.snow('SnowNear', n=800, size=(0.025, 0.055), half=7.0, centre=(5.0, -15.0, 14 + 5.5), seed=11)
W.snow_fall(1, FRAMES, speed=lambda f: 0.5 if f < 26 else (0.5 + 3.5 * min(1, (f - 26) / 8.0)), swirl=lambda f: 1.2 if f < 26 else 2.2)

# ---------------------------------------------------------------- camera: level with the world, then a 180 deg barrel roll so the town
# ends upright on screen; slow push toward me
LOOKP = [(1, (3.0, -12.2, 6.4)), (F_ROLL1, (3.2, -12.6, 6.2)), (FRAMES, (2.9, -12.4, 6.0))]
cam = B.cam((10, -20, 6), (3, -12, 6), lens=20, focus=10, fstop=4.0)
for f in list(range(1, FRAMES + 1, 2)) + [FRAMES]:
    roll = 180.0 * K.smooth((f - 2) / (F_ROLL1 - 2)) if f > 2 else 0.0
    pw, lw = G.w(f, K.interp(CAMP, f)), G.w(f, K.interp(LOOKP, f))
    lens = K.interp([(1, 18), (F_ROLL1, 22), (FRAMES, 27)], f)
    K.cam_key_up(cam, f, pw, lw, (0, 0, 1), roll, lens=lens, focus=(G.w(f, GM + Vector((0, 0, 1.0))) - pw).length, fstop=4.0)
W.face_light(GM + Vector((0, 0, 0.8)), GM + Vector((4.0, -5.0, 0.0)), 140, 2.0, (1.0, 0.85, 0.7), 'MeKey').parent = t
B.finish()
B.shake(cam, 1, FRAMES, amp=0.004, freq=4, seed=7)
for f in (1, 18, 40):
    s.frame_set(f); print('frame', f)
    K.visible(s, cam, [('me', me.pelvis.matrix_world.translation), ('tA', ta.pelvis.matrix_world.translation), ('tB', tb.pelvis.matrix_world.translation),
                       ('tree', G.w(f, (0, -7.2, 5))), ('tower top', G.w(f, (0, 0, 31)))])
roots = [h for h, _ in W.H['houses']] + [o for o in O if o.name.startswith('pine') and o.parent == t and '_' not in o.name]
roots += [o for o in O if o.name.startswith('lamp') and o.parent == t and '_' not in o.name]
K.hide_unseen(s, cam, roots, range(1, FRAMES + 1, 2))
K.haze_not_lights()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
