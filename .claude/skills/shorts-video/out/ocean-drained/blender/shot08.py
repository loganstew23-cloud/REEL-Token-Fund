"""SHOT 08 (F32): Two miles down, we built a new town.   Two@4 miles@7 down@11 built@20 new@24 town@26
Pieces drop into place round the ring street, then every light comes on in a wave (@24) and the lighthouse beam (@26).
Camera: one slow rise with an arc; the canyon narrows to a thin slit of far sky. (Prints are left out here: they are the reveal of shot 10.)
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import world as W, deep as D, kit_q2 as K
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
from kit_q2 import E, M, rad, put, sm, n2
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 36; spp = int(a[2]) if len(a) > 2 else 8
FRAMES = 32; KEYF = dict(a=1, b=18, c=32)
s = D.setup('deep', spp, pct); K.threads(s); D.PRINTS[:] = []; gz = D.gz
before = set(bpy.data.objects); D.town(); new = [o for o in bpy.data.objects if o not in before and o.parent is None]
def T_(pre): return [o for o in new if o.name.startswith(pre)]
D.ground(y=(-560, 1650)); K.canyon()
CAR = Vector((-8.0, -63.2)); PARK = [('house', '#ff8a3d', 0, (9.5, -58.5), 118), ('palm', '#ffc53d', 1, (22, -53), 140), ('load', '#f28fb8', 5, (-24, -56), -118), ('guard', '#3f7fe0', 0, (33, -47), 150)]
def path(f):
    t = (f - 1) / 31; u = .35 * t + .65 * T.ease(t); az = rad(-100 + 27 * u); R = 72.5 + 25 * u; loc = Vector((math.cos(az) * R, math.sin(az) * R, 4.3 + 37 * u ** 1.25)); tgt = Vector((0, 0, 25 - 7 * u)); return loc, tgt, 18.5
LANE = [(p.x, p.y, 5.5) for p in (path(1 + k)[0] for k in range(16))]
CL = LANE + [(*CAR, 4), (1.8, -62.5, 2), (5.7, -66.2, 3)] + [(*q[3], 7) for q in PARK]
D.flora(620, (-60, 75), (-112, -50), 4, 56, (.45, 1.3), .36, CL); D.flora(210, (-190, 200), (-140, 260), 2, 60, (1.4, 4.2), .45, CL); D.flora(90, (-200, 200), (90, 520), 7, 60, (4, 8), .3)

T.anim_setup(FRAMES)
# ---- building the town: storeys drop on each other, ring by ring
homes = D.H['homes']; hs = sorted(homes, key=lambda h: (math.atan2(h.location.y, h.location.x) + math.pi * .62) % math.tau); N = len(hs)
for i, h in enumerate(hs):
    if i % 4 == 0: continue                                                                  # a few stand already: the first frame is never empty
    f0 = 1.5 + 13.0 * i / N; st = sorted([c for c in h.children if c.name.startswith(h.name + 'g')], key=lambda c: c.location.z)
    for j, g in enumerate(st): K.drop_in(g, f0 + 2.4 * j, 15)
    A.pop([c for c in h.children if c not in st], f0 + 2.4 * len(st) + 2.0)
lh = T_('LH')[0]; parts = [c for c in lh.children if c.type == 'MESH']; seg = sorted([c for c in parts if c.name[2:].isdigit()], key=lambda c: c.location.z)
for k, c in enumerate(seg[2:]): K.drop_in(c, 2 + 2.2 * k, 16, 4)
for c in parts:
    if c not in seg and c.name != 'LHd': K.drop_in(c, 11.5 if c.name != 'LHr' else 13.5, 12, 4)
for k, o in enumerate(T_('TWheel')): A.pop([o], 7)
for o in T_('tb'): A.pop([o], 5 if '3' in o.name else 9)
for k, o in enumerate(T_('pt') + T_('tp')): A.pop([o], 10 + (k % 10) * .6)
for k in range(12): A.pop([o for o in new if o.name in (f'lp{k}', f'lpb{k}')], 13 + k * .35)
for o in T_('ss') + T_('st') + T_('su'): A.pop([o], 18)
for k, o in enumerate(T_('tu') + T_('tt')): A.pop([o], 12 + k % 4)
for o in T_('tc'):                                                                        # cars drive round the ring street
    a0 = math.atan2(o.location.y, o.location.x); R = 27.2
    for f in range(1, FRAMES + 2, 3): q = a0 + .0125 * (f - 1); K.key(o, 'location', f, (math.cos(q) * R, math.sin(q) * R, .1)); K.key(o, 'rotation_euler', f, (0, 0, q + math.pi))
# ---- lights: dusk falls a little, then the wave
sun = D.H['sun'].data
for f, e in ((1, 4.4), (14, 4.2), (22, 2.9), (32, 2.9)): sun.energy = e; sun.keyframe_insert('energy', frame=f)
K.light_wave([m for m in bpy.data.materials if m.name.startswith(('WinWarm', 'LampWarm', 'Str#', 'LhGlow'))], 22.5, 27.5, 66, 5)
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.name.startswith(('lpl', 'LHL')):
        e = o.data.energy * (1.5 if o.name.startswith('lpl') else 1.0); f0 = 25 if o.name.startswith('lpl') else 23.5
        for f, x in ((1, 0), (f0, 0), (f0 + 1.5, e * 1.25), (f0 + 3, e)): o.data.energy = x; o.data.keyframe_insert('energy', frame=f)
bm = K.light_beam(lh)
for f, k, r in ((1, .001, -28), (25.4, .001, -28), (27, 1.05, -22), (28, 1, -18), (32, 1, -4)): K.key(bm, 'scale', f, (k, k if k > .01 else .001, k if k > .01 else .001)); K.key(bm, 'rotation_euler', f, (0, 0, rad(r)))
# ---- cast in front: me shows how far up the sky is, then we watch and cheer
def act(c, p, rz, keys): return K.act(c, p[0], p[1], rz, keys, gz)
w = K.wagon(); w.location = (*CAR, gz(*CAR)); w.rotation_euler = (0, 0, rad(-62)); K.luggage('wl', K.H['wagon_g'], 2.18, 1.7, .55, 1.95, 4, 2)
for k, (kd, c, sd, q, rz) in enumerate(PARK): v = K.loaded_truck(f'pk{k}', kd, c, sd); v.location = (*q, gz(*q)); v.rotation_euler = (0, 0, rad(rz))
me = K.me(); fw = Vector((math.sin(rad(-62)), -math.cos(rad(-62)))); ME = CAR + fw * .55; roof = lambda x, y: gz(*CAR) + 1.98
K.act(me, ME.x, ME.y, 0, [(1, 'stand', 'open', dict(rz=-20, ra=(20, 120), re=10, head=(-20, 0, 4), body=(-4, 0, 0))), (5, 'stand', None, dict(rz=-20, ra=(20, 158), re=4, head=(-32, 6, 6), body=(-7, 0, 0))), (10, 'stand', None, dict(rz=-20, ra=(20, 150), re=8, head=(-28, 0, 4), body=(-6, 0, 0))), (13, 'stand', 'smile', dict(rz=40, head=(0, 20, 0), la=(20, 20), ra=(20, 20), le=30, re=30)), (16, 'stand', 'grin', dict(rz=112, la=(70, 10), ra=(70, 10), le=60, re=60, head=(-6, 0, 0))), (22, 'stand', None, dict(rz=112, la=(60, 10), ra=(60, 10), le=70, re=70, head=(-6, -10, 0))), (25, 'cheer', 'grin', dict(rz=100, lift=.0)), (28, 'cheer', None, dict(rz=90, la=(20, 135), ra=(20, 135), le=30, re=30)), (32, 'cheer', None, dict(rz=80))], roof)
kid = W.beach_folk(2, 'kidT'); act(kid, CAR + Vector((-3.6, .2)), 20, [(1, 'stand', 'open', dict(head=(-26, -10, 0), la=(10, 30), ra=(10, 30))), (8, 'point', None, dict(ra=(150, 10), head=(-30, 0, 0))), (14, 'stand', 'grin', dict(rz=120, head=(-4, 10, 0))), (20, 'cheer', None, dict(rz=140)), (23, 'stand', None, dict(rz=140, la=(20, 100), ra=(20, 100), le=40, re=40)), (26, 'cheer', None, dict(rz=140)), (29, 'stand', None, dict(rz=140, la=(20, 100), ra=(20, 100), le=40, re=40)), (32, 'cheer', None, dict(rz=140))])
lady = W.beach_folk(1, 'ladyT'); act(lady, Vector((1.8, -62.5)), 190, [(1, 'stand', 'smile', dict(la=(95, 60), ra=(95, 60))), (5, 'stand', None, dict(la=(120, 90), ra=(120, 90), le=30, re=30)), (9, 'stand', None, dict(la=(95, 60), ra=(95, 60))), (13, 'stand', None, dict(la=(120, 90), ra=(120, 90), le=30, re=30)), (18, 'shrug', None, {}), (25, 'cheer', None, {}), (32, 'cheer', None, {})])
bo = W.beach_folk(0, 'boT'); gl = W.beach_folk(4, 'glT')                                   # stay in frame to the end: watch, then jump for joy when the lights come on
act(bo, Vector((4.6, -65.6)), 172, [(1, 'stand', 'open', dict(head=(-20, 0, 0), ra=(20, 120))), (9, 'point', 'smile', dict(ra=(95, 10))), (18, 'shrug', None, {}), (24, 'stand', None, dict(la=(40, 20), ra=(40, 20))), (26, 'cheer', 'grin', {}), (29, 'stand', None, dict(la=(20, 100), ra=(20, 100), le=40, re=40)), (32, 'cheer', None, {})])
act(gl, Vector((6.9, -66.8)), 150, [(1, 'stand', 'smile', dict(la=(40, 20), ra=(40, 20), le=60, re=60)), (12, 'stand', None, dict(la=(60, 10), ra=(60, 10), le=80, re=80)), (24, 'stand', None, dict(la=(60, 10), ra=(60, 10), le=80, re=80)), (26, 'cheer', 'grin', {}), (28, 'stand', None, dict(la=(20, 110), ra=(20, 110), le=40, re=40)), (30, 'cheer', None, {}), (32, 'stand', None, dict(la=(20, 110), ra=(20, 110), le=40, re=40))])
r = random.Random(6); sp = []
for k in range(46):
    an, R = r.uniform(0, math.tau), r.choice((11.5, 23.2, 31.8, 45.5, 48.5)); x, y = math.cos(an) * R, math.sin(an) * R
    if any((x - h.location.x) ** 2 + (y - h.location.y) ** 2 < 20 for h in homes) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 3 for q in sp): continue
    sp.append((x, y, .08, r.uniform(-60, 60) + (0 if y < 0 else 180)))
W.crowd(sp, 5)
cam = T.camera((0, 0, 0), (0, 1, 0), 18.5)
for f in range(1, FRAMES + 1, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
l, t, le = path(FRAMES); T.cam_key(cam, FRAMES, l, t, lens=le)
K.lean(); B.finish()
A.render_block(s, mode, KEYF, __file__)
