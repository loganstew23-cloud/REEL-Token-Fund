"""SHOT 11 (F61): I@4 had a rope,@8 a sled,@18 and really@28 good@31 sunglasses.@34 Then@48 I@50 heard@51 crying.@54
Front view of me in the gold light from under the door, the whole hall of stolen sky behind. @8 I yank the rope over my shoulder tight, @15 stomp on the sled so it flips up into my hand @18, @31 push mirror-gold shades on, chin up.
@48 I freeze, tilt my head, slide the shades down with one finger; a tear as big as a bathtub rolls in and stops at my shoes.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q3 as Q, bpy
from mathutils import Matrix, Quaternion
W, T, B, BT, A, Vector = Q.W, Q.T, Q.B, Q.BT, Q.A, Q.Vector
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 61; KEYF = dict(a=10, b=38, c=58); rad = math.radians; Z = .05; Y0 = 65.4
s = Q.start(spp, pct, F, azim=165, elev=35, e=.8, c=(1.0, .84, .66), amb=.46); Q.hall(-1, 5, F, gaps={(-1, 1)})
C0, C1 = Vector((.10, Y0 + 4.5, 1.15)), Vector((-.10, Y0 + 3.15, 1.34))
def path(f): t = (f - 1) / (F - 1); t = .5 * t + .5 * T.ease(max(0, min(1, t))); p = C0.lerp(C1, t); return p, p + Vector((-.02 - .02 * t, -1, .12 - .075 * t)) * 10, 27
# ---- treasures behind me
Q.Rainbow((-4.2, 21, 0), 216.87); Q.aurora_rail((5.0, 52.5, 0), F, 6.5, 5.2); Q.jar_far((-4.3, 57.0, 0), .80, 5, F); Q.jar_far((4.6, 45.5, 0), 1.0, 1, F); Q.cloud_leash((-3.6, 47.5, 0), F, 1.0, 180); Q.planet((-4.9, 51.0, 0), 1.6, 2, F); Q.block((4.9, 59.4, 0), 1.6, 1, 24); Q.block((-5.6, 61.6, 0), 1.9, 0, -20); Q.planet((4.8, 38, 0), 1.7, 0, F)
for x, y, z, c, sd in ((4.4, 48, 10.2, 1, 1), (-4.4, 48, 10.8, 0, -1), (4.6, 36, 10.6, 2, 1), (-4.6, 36, 11.0, 1, -1), (-4.4, 60, 11.4, 2, -1), (4.4, 60, 11.8, 0, 1)): Q.comet((x, y, z), F, c, .95, sd)
Q.zap(F); Q.dust(F, (-5, 5, 45, 69, .2, 9), 300, 5, lambda q: any((q - path(f)[0]).length < 2.4 for f in (1, 20, 40, 60)), ('#ffd86a', '#ffd0ec', '#bff0ff'), (.010, .026))
DK = ((-1, 1.0), (12, .88), (24, 1.05), (36, 1.15), (47, 1.0), (50, .62), (54, .80), (58, 1.1), (64, 1.05)); Q.door_light(F, 2700, DK, 9, x=1.2, reach=34)
[Q.V.key_val(B._M[n], 'Power', f, .35 * v) for n in ('GapRay', 'GapHaze') for f, v in DK]      # softer rays: the lens looks down on them here
# ---- me
m = W.me(); U = m.U; S = (0, Y0, Z); RL = Q.rope_loops(m); SH = Q.shades(U, m.hr); SL = Q.sled(); SX, SY = -.70, Y0 + .30
def P(f, ex=None, r=180, **k): A.plant(m, f, S, r, 'stand', ex, Z, **k)
def best(side, tgt, **k): return A.reach_grid(m, side, tgt, range(-20, 121, 10), range(-10, 91, 10), (0, 20, 40, 60, 80), **k)
m.root.location = S; m.root.rotation_euler = (0, 0, math.pi); ms, fw, ou, bd = best('L', (SX + .02, SY - .10, 1.12 + Z + .10)); HL = dict(la=(fw, ou), le=bd); print('sled hand miss', round(ms, 3), fw, ou, bd)
def shade_hand(z, **k):
    """Right arm angles that put my fist at the edge of the shades (z in U above the neck)."""
    m.root.location = S; m.root.rotation_euler = (0, 0, math.pi); m.pose(**k); bpy.context.view_layer.update(); t = m.neck.matrix_world @ Vector((-1.02 * U, -.62 * U, z * U)); q = A.reach_grid(m, 'R', t, range(30, 131, 10), range(-50, 31, 10), (70, 90, 110, 130, 150), **k); print('shade hand miss', round(q[0], 3), q[1:]); return dict(ra=q[1:3], re=q[3])
R1 = shade_hand(.70, head=(-2, 0, 0), body=(-2, 0, 2)); R2 = shade_hand(.72, head=(2, 10, -8), body=(4, 0, 0)); R3 = shade_hand(.40, head=(4, 4, -4), body=(5, 0, 0))
st = dict(la=(6, 12), le=16)
P(1, 'smirk', ra=(46, -22), re=92, head=(-2, -6, 0), **st); P(5, None, ra=(50, -26), re=100, head=(4, -10, 0), body=(3, -4, 0), **st); P(8, 'determined', ra=(66, 34), re=70, head=(-4, 8, 4), body=(-4, 10, -4), **st); P(9.5, None, ra=(68, 40), re=64, head=(-6, 8, 5), body=(-6, 12, -5), **st); P(12, 'smirk', ra=(30, 6), re=50, head=(-2, -16, 0), la=(-10, 24), le=20)
P(13.5, None, ra=(16, 14), re=34, la=(-6, 40), le=20, head=(10, -26, 0), ll=(30, 22), lk=50, body=(0, 0, 5)); P(15, 'grin', ra=(10, 20), re=30, la=(20, 60), le=20, head=(12, -28, 0), ll=(16, 20), lk=16, body=(2, 0, 2)); P(16.5, None, ra=(6, 14), re=24, la=(fw + 6, ou + 14), le=bd, head=(4, -24, 0), ll=(4, 8)); P(18, 'grin', ra=(4, 10), re=16, head=(-4, -14, -4), body=(-1, 0, 3), **HL)
P(20, None, ra=(4, 10), re=16, head=(-4, -10, -3), body=(-1, 0, 3), la=(fw + 4, ou + 10), le=bd); P(21.5, 'smirk', ra=(6, 8), re=20, head=(0, 0, 0), body=(0, 0, 2), **HL)
P(24, None, ra=(24, -14), re=62, head=(12, 8, 0), body=(1, 0, 2), **HL); P(26, None, ra=(26, -14), re=66, head=(8, 6, 0), body=(1, 0, 2), **HL)
gz_ = dict(body=(-2, 0, 2), **HL); P(29, 'smirk', ra=(70, -10), re=100, head=(4, 2, 0), **gz_); P(31.5, 'flat', **R1, head=(-2, 0, 0), **gz_); P(33, None, **R1, head=(-9, 0, 0), **gz_)
P(36, 'smirk', ra=(20, 10), re=30, head=(-14, 8, 7), body=(-4, 0, 3), **HL); P(38, None, ra=(-4, 6), re=10, head=(-4, 10, 8), body=(-4, 0, 3), **HL); P(40, None, ra=(-6, 5), re=8, head=(-15, 12, 9), body=(-5, 0, 3), rl=(-4, 7), rk=4, **HL); P(46.5, None, ra=(-6, 5), re=8, head=(-16, 13, 9), body=(-5, 0, 3), rl=(-4, 7), rk=4, **HL)
P(48.5, 'flat', ra=(2, 10), re=20, head=(-3, 24, -16), body=(1, 0, 0), **HL); P(51, None, ra=(56, -4), re=98, head=(0, 26, -17), body=(3, 0, 0), **HL); P(52.5, None, **R2, head=(2, 10, -8), body=(4, 0, 0), **HL); P(54.5, None, **R3, head=(4, 4, -4), body=(5, 0, 0), **HL); P(56.5, None, ra=(66, 2), re=104, head=(20, 2, -3), body=(4, 0, 0), **HL); P(58.5, None, ra=(50, 12), re=96, head=(2, 0, -6), body=(-4, 0, 0), **HL); P(64, None, ra=(48, 13), re=94, head=(0, 0, -7), body=(-5, 0, 0), **HL)
m.set_face('flat', 'eyes_wide', None, f=54)            # big round eyes over the shades
for f, k in ((1, 1.10), (6, 1.10), (8, 1.0), (9, .975), (11, 1.0), (62, 1.0)): A.key_obj(RL, f, scale=(k, k, k))
for f, q in ((1, 0), (14.8, 0), (15.3, -6), (17.6, 84), (18.4, 76), (19.5, 80), (62, 80)): A.key_obj(SL, f, (SX, SY - .03, Z + .002), (-q, 0, 0))
B.finish()
# ---- baked props: rope strand to my hand, shades hand -> nose, down the nose
sc = bpy.context.scene; strand = T.cyl('strand', .082 * U, .082 * U, 1.0, (0, 0, 0), Q.rope_mat(), seg=12); knot = T.sphere('knot', .15 * U, (0, 0, 0), Q.rope_mat(), seg=14, ring=10); SH.rotation_mode = 'QUATERNION'
for i in range(-2, 2 * F + 8):
    f = i / 2; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update()
    if f <= 13:
        an = m.pelvis.matrix_world @ Vector((-.08 * U, -.68 * U, 1.40 * U)); hd = m.el['R'].matrix_world @ Vector((0, -.10 * U, -1.10 * U)); k = W.sm(3.5, 5, f) * W.sm(12.5, 11, f); hd = an.lerp(hd, k); d = hd - an; L = max(d.length, .001); strand.location = (an + hd) / 2; strand.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); strand.scale = (max(k, .001), max(k, .001), L); knot.location = hd; knot.scale = (max(k, .001),) * 3
        for o in (strand, knot): [o.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
    H = m.neck.matrix_world; q = H.to_quaternion(); dn = W.sm(52.3, 54.8, f); hp = H @ Vector((0, -.05 * U * dn, (.82 - .34 * dn) * U)); hand = m.el['R'].matrix_world @ Vector((.0, -.42 * U, -1.0 * U)); w = W.sm(29.5, 31.6, f); SH.location = (hand + q @ Vector((.33 * U, m.hr + .13 * U, 0))).lerp(hp, w); SH.rotation_quaternion = q @ Quaternion((1, 0, 0), rad(16) * dn); sc_ = max(.001, W.sm(24.2, 26.0, f)); SH.scale = (sc_,) * 3; [SH.keyframe_insert(p, frame=f) for p in ('location', 'rotation_quaternion', 'scale')]
[Q.V.key_val(Q.lens_mat(), 'Glint', f, v) for f, v in ((1, -.6), (33, -.6), (39, 2.0), (41, 2.0), (41.5, -.6), (62, -.6))]
# ---- the tear rolls in from under the door
TE = Q.tear(F)
for f, y, k in ((1, 72.5, (1, 1, 1)), (46, 71.0, (1, 1, 1)), (50, 69.6, (.94, 1.08, .96)), (54, Y0 + 1.05, (.96, 1.06, .97)), (55.5, Y0 + .70, (1.12, .90, .86)), (57, Y0 + .76, (.96, 1.05, .96)), (59, Y0 + .73, (1.02, .98, 1.02)), (64, Y0 + .73, (1, 1, 1))): TE.location = (.37 + .30 * W.sm(56, 48, f), y, Z + .004); TE.scale = k; TE.keyframe_insert('location', frame=f); TE.keyframe_insert('scale', frame=f)
# ---- lights: gold on my face from the door side, colours behind
W.light('FaceGold', (1.3, Y0 + 3.2, 2.1), 62, '#ffd08a', .5); W.light('LowGold', (-.9, Y0 + 3.6, .5), 16, '#ff9a3a', .4); W.light('RimPink', (2.6, Y0 - 3.0, 3.6), 260, '#ff6ac0', .7); W.light('RimBlue', (-2.8, Y0 - 3.2, 3.6), 260, '#4fc0ff', .7)
cam = T.camera(*path(1)[:2], 27)
for f in range(-1, F + 4, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.dim(.8); W.finish(); A.render_block(s, mode, KEYF, __file__)
