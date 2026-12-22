"""SHOT 13 (F42): So@7 I made a trade@13, my@23 nightlight@26 for theirs.@36
I stand on a tower of toy blocks at the baby's chin and hold my tiny star lamp up in both hands. One HUGE finger comes and touches it; star shapes of light bloom over the walls, the wet eyes shine with stars, the pout becomes a small smile @34 and the Sun rolls free.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 42; KEYF = dict(a=16, b=30, c=40); rad = math.radians; ZT = 26.0; ME = Vector((-.75, 12.2, ZT + .066))
s = W.setup('nursery', spp, pct); T.anim_setup(F); Q.nursery(F, front=False)
# ---- camera: slow push with a small arc round me, toward the baby's face
C0, C1 = Vector((1.05, 5.4, ZT + 1.25)), Vector((-.15, 6.9, ZT + 1.6)); L0, L1 = Vector((.0, 45, ZT + 7.2)), Vector((.7, 45, ZT + 8.6))
def path(f): t = T.ease((f - 1) / (F - 1)) * .7 + (f - 1) / (F - 1) * .3; return C0.lerp(C1, t), L0.lerp(L1, t), 25
# ---- Sun + baby
S0 = Vector((-1.5, 41.5, 16.0)); su = W.sun(S0, Q.SR, C1, 3.0); b = Q.Baby(); b.hug_hands(); ph = Q.FingerHand(.60 * b.U); [bpy.data.objects.remove(o) for o in list(b.hh['L'].children_recursive)]
# finger path: tip, rz, ry
TIP = Vector((ME.x + 1.0, ME.y + .15, ZT + 1.98))
FP = {1: ((13, 28, 9), 42, 10), 15: ((12, 27, 11), 42, 12), 21: ((6.0, 18.5, 22.0), 46, 20), 26: ((2.0, 13.8, TIP.z - .75), 49, 20), 30: ((TIP.x + .22, TIP.y + .15, TIP.z - .48), 50, 21), 32: ((TIP.x + .16, TIP.y + .10, TIP.z - .46), 50, 21), 36: ((TIP.x - .20, TIP.y + .0, TIP.z - 1.02), 50, 20), 40: ((TIP.x - .16, TIP.y + .1, TIP.z - .92), 50, 20), 45: ((TIP.x - .14, TIP.y + .1, TIP.z - .90), 50, 20)}
def lerp_fp(f):
    ks = sorted(FP); f = max(ks[0], min(ks[-1], f))
    for p, q in zip(ks, ks[1:]):
        if p <= f <= q: t = T.ease((f - p) / (q - p)); return Vector(FP[p][0]).lerp(Vector(FP[q][0]), t), FP[p][1] + (FP[q][1] - FP[p][1]) * t, FP[p][2] + (FP[q][2] - FP[p][2]) * t
SUNK = ((1, (0, 0, 0), 0), (14, (0, 0, 0), 0), (26, (-3.6, -1.0, 2.8), -24), (34, (-9.2, -3.4, 6.0), -58), (37.5, (-10.2, -4.0, 5.6), -66), (46, (-10.0, -4.0, 5.7), -65))
BK = ((1, dict(nod=14, tilt=6)), (5, dict(nod=10, tilt=4, lift=.4)), (8, dict(nod=13, tilt=3)), (14, dict(nod=12, tilt=1, lean=13)), (20, dict(nod=9, turn=-3, tilt=2, lean=13, side=-1)), (27, dict(nod=5, turn=-4, tilt=3, lean=13, side=-2, twist=-6)), (31, dict(nod=5, turn=-3, tilt=4, lean=13, side=-2, twist=-6)), (36, dict(nod=0, turn=-2, tilt=7, lean=12, side=-2, twist=-6, lift=.5)), (39, dict(nod=2, turn=-2, tilt=8, lean=12, side=-2, twist=-6)), (46, dict(nod=1, turn=-2, tilt=9, lean=12, side=-2, twist=-6)))
def at_(tab, f):
    for p, q in zip(tab, tab[1:]):
        if p[0] <= f <= q[0]: t = T.ease((f - p[0]) / (q[0] - p[0])); return p, q, t
    return tab[-1], tab[-1], 0
for f in range(1, F + 4, 2):
    p, q, t = at_(SUNK, f); sp = S0 + Vector(p[1]).lerp(Vector(q[1]), t); su.location = sp; su.keyframe_insert('location', frame=f); ro = p[2] + (q[2] - p[2]) * t; W.H['sunball'].rotation_euler = (0, rad(ro), 0); W.H['sunball'].keyframe_insert('rotation_euler', frame=f)
    p, q, t = at_(BK, f); D = dict(lean=12, nod=10, turn=0, tilt=0, lift=0, side=0, twist=0); k = {n: {**D, **p[1]}[n] * (1 - t) + {**D, **q[1]}[n] * t for n in D}; b.body(f, **k)
    e = b.hh['R']; az = 66 - 14 * T.ease((f - 16) / 14); el = 30 - 26 * T.ease((f - 16) / 14); e.location = sp; e.rotation_euler = (rad(el), 0, rad(-az)); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
    an = rad(az + 36); w = sp + Vector((-math.sin(an) * math.cos(rad(el)), -math.cos(an) * math.cos(rad(el)), -math.sin(rad(el)))) * (Q.SR + .2 * b.U); b.arm(f, 'R', w, (-1, .2, -.55))
    tip, rz, ry = lerp_fp(f); wr = ph.at(f, tip, rz, ry); b.arm(f, 'L', wr, (1, .1, -.7), 1.34)
for f, a_ in ((1, -14), (5, -34), (8, -30), (10, 56), (11.5, -40), (14, -62), (22, -66), (30, -68), (33, -56), (36, -50), (46, -48)): b.lids(f, a_, 15 if f < 30 else 15 - min(9, (f - 30) * 1.4), 1.0 if f < 34 else .8)
for f, u, g in ((1, .02, 24), (9, .03, 25), (15, .08, 27), (30, .10, 24), (36, .06, 9), (46, .07, 8)): b.brow(f, u, g)
for f, k in ((1, dict(wob=1)), (3, dict(wob=0)), (5, dict(wob=1)), (7, dict(wob=.1)), (12, dict(flat=.5)), (18, dict(op=.35, w=.62)), (29, dict(op=.42, w=.66)), (32, dict(op=.2, w=.7)), (33, dict(flat=.6, smile=.2)), (36, dict(smile=1.08)), (46, dict(smile=1.15))): b.mouth(f, **k)
for f, k in ((1, 0), (24, 0), (29, .5), (33, 1.15), (36, 1.0), (46, 1.05)): b.eyes_star(f, k)
for sx in (-1, 1):
    q = bpy.data.objects[f'bcheek{sx}']; z = q.location.z
    for f, d, sc in ((1, 0, 1), (31, 0, 1), (36, .035, 1.25), (46, .035, 1.25)): q.location.z = z + d * b.U; q.scale = (sc,) * 3; q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f)
Q.tears(b, [('R', 2, 9), ('L', 9, 12), ('R', 30, 16)], F=F + 2)
# ---- block tower under my feet
Q.block((-1.0, 13.0, ZT - 2.75), 5.5, 0, 14); Q.block((-.5, 13.4, ZT - 8.75), 6.5, 3, -16); Q.block((-1.0, 14, ZT - 15.7), 7.4, 2, 8)
# ---- me
m = W.me(lamp=False); U = m.U; Q.shades(m); Q.rope(m)
UP = dict(la=(128, -26), ra=(128, -26), le=20, re=20); HOLD = dict(la=(58, -24), ra=(58, -24), le=64, re=64)
for f, r_, ex, k in ((1, 66, 'frown', dict(HOLD, head=(8, 0, 0))), (5, 72, None, dict(HOLD, head=(6, 0, -3), body=(4, 0, 0))), (8, 92, 'flat', dict(HOLD, head=(-10, 8, 0))), (11, 104, 'open', dict(la=(84, -26), ra=(84, -26), le=48, re=48, head=(-20, 6, 0), body=(-3, 0, 0))), (15, 108, 'smile', dict(UP, head=(-26, 0, 0), body=(-5, 0, 0), lift=.02)), (22, 108, None, dict(UP, head=(-24, 4, 3), body=(-4, 0, 0))), (26, 106, 'open', dict(la=(122, -26), ra=(122, -26), le=26, re=26, head=(-18, 0, 0), body=(-7, 0, 0))), (30, 104, None, dict(UP, head=(-20, -6, 0), body=(-5, 0, 0))), (33, 102, 'smile', dict(UP, head=(-20, -10, 0), body=(-3, 0, 0))), (36, 98, None, dict(la=(104, 14), ra=(104, 14), le=36, re=36, head=(-16, -16, 0), body=(-6, 0, 0))), (40, 88, 'smile', dict(la=(26, 26), ra=(26, 26), le=44, re=44, head=(-14, -20, 5), body=(-3, 0, 0))), (46, 86, None, dict(la=(22, 24), ra=(22, 24), le=40, re=40, head=(-14, -22, 6), body=(-3, 0, 0)))):
    A.plant(m, f, ME, r_, 'stand', ex, **k)
# ---- the lamp: in both hands to f35, then on the baby's fingertip
lp = W.star_lamp(None, None, 1.0, s=2.1); L = W.H['lamp'].data; L.shadow_soft_size = .25; sc = bpy.context.scene
for f in range(1, F + 4):
    sc.frame_set(f); bpy.context.view_layer.update(); h = (m.hand_world('L') + m.hand_world('R')) / 2 + Vector((0, 0, .20)); o = ph.root.matrix_world @ Vector((.30 * ph.hs * .55, 0, .15 * ph.hs * .82 + .30)); t = T.ease((f - 32) / 4.5); lp.location = h.lerp(o, t) + Vector((0, 0, .10 * math.sin(math.pi * t))); lp.rotation_euler = (0, rad(4 * math.sin(f * .7)), rad(-6)); lp.keyframe_insert('location', frame=f); lp.keyframe_insert('rotation_euler', frame=f)
for f, v in ((1, 60), (9, 70), (16, 130), (28, 140), (31, 300), (36, 230), (46, 250)): L.energy = v; L.keyframe_insert('energy', frame=f)
# ---- star light over the walls, the wallpaper wakes up, little stars drift out of the lamp
r = random.Random(9); Q.light_stars([((x, Q.WALLY - 2.5, z), sz) for x, z, sz in ((-58, 96, 11), (-44, 142, 9), (-24, 168, 12), (6, 150, 8), (30, 176, 10), (52, 140, 12), (62, 104, 8), (-66, 60, 8), (44, 90, 7), (-34, 118, 7), (12, 190, 9), (-50, 186, 8), (64, 178, 8))], 28, F)
e = B._M['StarWall'].node_tree.nodes; e = next(n for n in e if n.type == 'EMISSION')
for f, v in ((1, .85), (27, .85), (36, 1.7), (46, 1.8)): e.inputs['Strength'].default_value = v * T.gain(); e.inputs['Strength'].keyframe_insert('default_value', frame=f)
for k in range(16):
    d = Vector((r.gauss(.1, .8), r.gauss(1.2, .8), r.gauss(.7, .7))).normalized() * r.uniform(1.4, 5.5); q = W.star((0, 0, 0), .1, W.STAR_C[k % 3 * 2 % 6] if k % 4 else '#ffe9a0'); sz = r.uniform(.07, .16); f0 = 30 + r.uniform(0, 4)
    for f, t in ((1, 0), (f0, 0), (f0 + 3, .45), (f0 + 7, .8), (F + 4, 1.0)): q.location = TIP + d * t; q.rotation_euler = (0, rad(f * 9 + k * 40), rad(20)); z = max(.001, sz * min(1, t * 2.4)); q.scale = (z,) * 3; [q.keyframe_insert(n, frame=f) for n in ('location', 'rotation_euler', 'scale')]
# ---- light
g = W.light('SunIn', S0, 1, '#ffbe4a', 5); g.data.energy = 42000
for f in range(1, F + 4, 3): sc.frame_set(f); g.location = su.location; g.keyframe_insert('location', frame=f)
fl = W.light('Face', (6, 12, 52), 42000, '#ffd6c8', 6).data
for f, v in ((1, 40000), (28, 44000), (34, 60000), (46, 62000)): fl.energy = v; fl.keyframe_insert('energy', frame=f)
W.light('WinL', (-46, 150, 66), 5.0e5, '#6fb0ff', 14); W.light('Back', (-6, 104, 78), 1.1e5, '#c08aff', 10); W.light('MeK', (2.6, 8.8, ZT + 3.7), 105, '#ffe0c0', .8)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
