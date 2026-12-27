"""SHOT 09 (F32): 20@2 years@5 late,@9 and@16 he@18 still@20 had@22 my@25 shoe.@27
Late afternoon, the lane under the mountain of lost things. Biscuit trots up with something red in his mouth; I go down on one knee and hold out my hand,
he lets it drop into my palm and sits: it is the tiny shoe I had when I was eight. usage: /opt/bpy/bin/python shot09.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 32; KEYF = dict(a=6, b=21, c=30); sm = W.sm
s = W.setup('late', spp, pct); T.anim_setup(F)
W.lane(-8, 62, far=False, trees=False, lights=False, skip={(1, 0), (1, -1)}); W.pile((0, 112, 4), 52, 80, n=1500, s=6.5, face=-90)
def path(f): t = sm(-2, 33, f) * .8 + .2 * f / F; return Vector((.0, -4.3, .62)).lerp(Vector((-.45, -3.15, .80)), t), Vector((-.95, .2, 1.42)).lerp(Vector((-.95, .2, 1.16)), t), 26
W.scatter(34, (-3.9, 3.9, 2.2, 16), 11, keep=lambda x, y: abs(x + .7) > 1.1 or y > 5); W.scatter(9, (-3.9, -2.7, -1.5, 2.2), 5, s=.9); W.scatter(8, (1.5, 3.7, -.6, 2.2), 8, s=.9)
# --- me: stand, see him, down on one knee, take the shoe
m = W.me(); L = (-1.62, .05, 0); RZ = 46
A.plant(m, 1, L, RZ, 'stand', 'smile', head=(14, 2, 0), la=(6, 12), ra=(6, 10), le=14, re=14); A.plant(m, 6, L, RZ, 'stand', None, head=(20, 0, 0), la=(16, 20), ra=(16, 20), le=26, re=26, body=(5, 0, 0))
C = lambda f, k, lean, **kw: Q.crouch(m, f, L, RZ, k, lean, None, **kw); RT = dict(ra=(38, 10), re=40)
C(8, .10, 10, la=(20, 22), ra=(20, 22), le=30, re=30, head=(18, -2, 0)); C(11, .60, 20, la=(40, 22), ra=(24, 26), le=34, re=34, head=(6, -6, 0))
OFFER = dict(la=(12, 6, 0), le=66, **RT); C(14, 1, 12, **dict(OFFER, le=60), head=(4, -9, 0)); C(16, 1, 10, **OFFER, head=(6, -9, 0)); C(20, 1, 12, **OFFER, head=(12, -9, 0))
C(21.4, 1, 13, **dict(OFFER, la=(8, 6, 0)), head=(16, -9, 0)); C(23, 1, 12, **OFFER, head=(18, -9, 0))
UP = dict(la=(40, 0, 18), le=62, **RT); C(27, 1, 6, **UP, head=(16, -9, 4)); C(30, 1, 5, **dict(UP, la=(41, 0, 18)), head=(15, -9, 7)); C(34, 1, 5, **UP, head=(13, -9, 8))
m.face(13, 'grin'); m.face(17, 'smile'); m.face(21, 'open'); m.set_face('smirk', 'eyes_wide', 'brow_worried', f=25.5); m.set_face('smile', 'eyes', 'brow_worried', f=28)
m.gaze(1, .3, -.6); m.gaze(12, .7, -.4); m.gaze(20, .85, -.5); m.gaze(24, .85, -.6); m.gaze(27, .8, -.2)
# --- Biscuit: his jaw is solved to end right above my palm
sh = W.red_shoe((0, 0, 0), (0, 0, 0), .86); sc = bpy.context.scene; sh.rotation_mode = 'QUATERNION'; PZ = 0; vu = bpy.context.view_layer.update
PM = lambda: m.el['L'].matrix_world @ Matrix.Translation((0, -.455 * m.U, -.80 * m.U)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(PZ), 4, 'Z')
d = W.Dog(); JM = lambda: d.jaw.matrix_world @ Matrix.Translation((0, -.13, -.004)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
sc.frame_set(20); vu(); P = PM().translation.copy(); rz = -82; D1 = Vector((-.4, .3, 0)); best = None
for n in range(-60, 41, 2):
    d._at(D1, rz); d.pose(neck=(n, 0, 0), head=(-n * .5, 0, 0), jaw=16); vu(); q = JM().translation; best = min(best or (9, 0, q), (abs(q.z - P.z - .05), n, q.copy()), key=lambda v: v[0])
nk = best[1]; D1 += Vector((P.x - best[2].x, P.y - best[2].y, 0)); print('dog miss', best, 'palm', P)

sc.frame_set(30); vu(); PZ = max(range(-180, 180, 5), key=lambda a: (globals().__setitem__('PZ', a), (PM().to_3x3().normalized() @ Vector((0, -1, 0))).dot(Vector((.97, .2, 0))))[1]); print('PZ', PZ)   # side view of the shoe to the lens
D0 = D1 + Vector((1.6, .30, 0)); Q.trot(d, 1, 12, D0, D1); Q.grounded(d); GIVE = dict(neck=(nk, 0, 0), head=(-nk * .5, 0, 0))
d.stand(14, D1, rz, jaw=16, neck=(4, 0, 0), head=(12, 0, 0)); d.stand(17, None, None, jaw=16, neck=(4, 0, 0), head=(12, 0, 5)); d.stand(19.3, None, None, jaw=16, **GIVE); d.stand(20.5, None, None, jaw=32, **GIVE); d.stand(21.6, None, None, jaw=14, neck=(nk * .3, 0, 0), head=(8, 0, 0), ears=(10, 10))
S1 = D1 + Vector((.13, .02, 0)); d.stand(22.6, D1 + Vector((.1, .01, 0)), None, jaw=10, head=(14, 0, 0), dz=.01, ears=(18, 18)); d.sit(25, S1, -72, jaw=14, head=(16, 0, 0), ears=(24, 24)); d.sit(28, None, None, jaw=22, head=(20, 0, -7), ears=(12, 12)); d.sit(33, None, None, jaw=20, head=(20, 0, 8), ears=(16, 16))
for f in (12.5, 13, 13.5, 23, 23.5, 24, 24.5): sc.frame_set(int(f), subframe=f % 1); Q.Q5.paws(d, f)        # no sinking between the poses
d.wag(1, 34, 40, 2.4, 14); d.blink(9.3, 24.3)
# --- the shoe: jaw -> my palm
def jaw(f): sc.frame_set(int(f), subframe=f % 1); return JM()
def palm(f): sc.frame_set(int(f), subframe=f % 1); return PM()
prev = None
def setm(f, M_):
    global prev
    q = M_.to_3x3().normalized().to_quaternion(); q = -q if prev and q.dot(prev) < 0 else q; prev = q.copy(); sh.location = M_.translation; sh.rotation_quaternion = q; sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_quaternion', frame=f)
f = 1.0
while f <= F + 2:
    if f <= 20.5: M_ = jaw(f)
    elif f < 22: u = (f - 20.5) / 1.5; J, P_ = jaw(20.5), palm(f); M_ = J.lerp(P_, sm(0, 1, u)); M_.translation = J.translation.lerp(P_.translation, u); M_.translation.z = J.translation.z + (P_.translation.z - J.translation.z) * u * u
    else: M_ = palm(f)
    setm(f, M_); f += .5
# --- light + camera
[W.item(k_, (x, y, .01), (0, 0, r_), g_, c_) for k_, x, y, r_, g_, c_ in (('sock', -1.42, -1.55, 40, 1.0, 3), ('tennis', .12, -1.35, 0, 1.2, 0), ('key', -.75, -1.35, 60, .8, 2), ('mug', .38, -.75, 20, 1.2, 5), ('dice', -1.85, -1.2, 25, 1.2, 0), ('toycar', -.30, -1.42, 118, 1.15, 5), ('duck', -1.18, -1.05, 30, 1.0, 0), ('glove', -.52, -1.02, 200, 1.1, 6))]
W.face_light((-.55, -1.7, 1.7), 26, '#ffd4a0')
cam = T.camera(*path(1)[:2], 26)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.linear([sh]); Q.render(s, mode, KEYF, __file__)
