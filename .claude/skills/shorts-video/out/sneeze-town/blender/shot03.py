"""SHOT 03 (9.41-13.47 s, F49): My dad sneezed at a pizza once. We ate it for a month.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]
KITCHEN. Family at the table: dad (seat 0, facing +Y) with a normal pizza in front of him, mom (seat 2), sis (seat 3), me (seat 5,
east end). Dad leans in, 'ah' f4-9, ACHOO on "sneezed" (f10): the pizza GROWS 10x (r 1.5 m, 4x thicker) over the whole table and
beyond and SHOVES everyone back on their sliding chairs (sis ducks, hands over her head; I stay 'meh'). "We ate it for a month"
(f30-49): everyone chewing a giant slice, tired faces; the calendar pages flip (f30 / 34 / 38 / 42) and the pizza shrinks in three
bites to about half. Camera: swoosh in from the window side onto dad, then swings over the table to the calendar + pizza, 22 mm."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 49; KEYF = dict(a=8, b=16, c=42)
rad = math.radians
F_SNZ, F_EAT = 10, 30

s = B.reset(spp=spp, pct=pct)
W.sky(clouds=False)
W.kitchen()
H = W.H; ox, oy = 0.0, 300.0

# ---------------------------------------------------------------- the pizza (grows 10x across, 4x thick; origin at its bottom centre)
PZ = Vector((-0.3, oy + 0.1, H['table_top'][2]))
pz = W.pizza('pizza', 0.15); pz.location = PZ
for k in range(11): bpy.data.objects[f'pizza_pep{k}'].location.z += 0.0012 * (k + 1)    # coplanar pepperoni z-fought at 10x
for k in range(4): bpy.data.objects[f'pizza_cut{k}'].location.z -= 0.0015 + 0.0004 * k
for f, k, kz in ((F_SNZ - 1, 1.0, 1.0), (F_SNZ, 0.9, 0.9), (F_SNZ + 1.5, 10.8, 4.4), (F_SNZ + 4, 9.6, 3.8), (F_SNZ + 7, 10.0, 4.0),
                 (F_EAT + 3, 10.0, 4.0), (F_EAT + 4, 8.6, 4.0), (F_EAT + 9, 8.6, 4.0), (F_EAT + 10, 7.2, 4.0), (F_EAT + 15, 7.2, 4.0),
                 (F_EAT + 16, 5.6, 4.0)):
    pz.scale = (k, k, kz); pz.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- family + sliding chairs
seats = H['seats']
dad, mom, sis, me = W.dad(), W.mom(), W.sis(), W.me()
SHOVE = {0: (0, -1.05), 2: (0, 0.72), 3: (0, 0.72), 5: (0.66, 0)}
cast = [(dad, 0), (mom, 2), (sis, 3), (me, 5)]
def seat_at(i, f_shove, t):
    x, y, z, rz = seats[i]; dx, dy = SHOVE[i]; return (x + dx * t, y + dy * t, z)
for i, (ci) in enumerate((0, 2, 3, 5)):
    ch = bpy.data.objects[f'k_chair{ci}']; x, y, z, rz = seats[ci]
    for f, t in ((1, 0), (F_SNZ, 0), (F_SNZ + 1.5, 0.9), (F_SNZ + 3, 1.05), (F_SNZ + 5, 1.0)):
        dx, dy = SHOVE[ci]; ch.location = (x + dx * t, y + dy * t, 0); ch.keyframe_insert('location', frame=f)

def sk(c, i, f, t, d, expr=None):
    K.sitk(c, f, seat_at(i, f, t), seats[i][3], d, expr)
SIT = K.pd('sit', la=(40, 10), ra=(40, 10), le=60, re=60)
# dad: leans in, sneezes on "sneezed"
DB = K.pd('sit', la=(45, 12), ra=(45, 12), le=70, re=70, body=(16, 0, 0), head=(10, 0, 0))
sk(dad, 0, 1, 0, K.add(DB, (-6, 0, 0), (-8, 0, 0)), 'smile')
sk(dad, 0, 4, 0, DB, 'flat')
sk(dad, 0, 6, 0, K.add(DB, (-20, 0, 0), (-9, 0, 0)), 'ah')
sk(dad, 0, F_SNZ - 1, 0, K.add(DB, (-32, 0, 0), (-16, 0, 0)), 'ah')
sk(dad, 0, F_SNZ, 0, K.add(DB, (28, 0, 0), (12, 0, 0)), 'achoo')
s.frame_set(F_SNZ); bpy.context.view_layer.update(); o = B.mouth_world(dad, F_SNZ); tgt = PZ + Vector((0, 0, 0.03))
B.puff('dad_puff', o, (tgt - o).normalized(), F_SNZ, reach=(tgt - o).length * 1.15, size=0.09, n=16, seed=2)
SHOCK = K.pd('sit', la=(60, 30), ra=(60, 30), le=90, re=90, body=(-22, 0, 0), head=(-14, 0, 0))
sk(dad, 0, F_SNZ + 1.5, 0.9, SHOCK, 'shock')
sk(dad, 0, F_SNZ + 5, 1.0, dict(SHOCK, body=(-14, 0, 0)), None)
sk(dad, 0, 22, 1.0, dict(SHOCK, body=(-10, 0, 0), head=(-6, 0, 0), la=(30, 20), ra=(30, 20)), 'open')
# mom / sis / me: before -> shoved -> react
sk(mom, 2, 1, 0, dict(SIT, head=(4, 0, 0)), 'smile'); sk(mom, 2, F_SNZ, 0, dict(SIT, head=(10, 0, 0)), 'flat')
sk(mom, 2, F_SNZ + 1.5, 0.9, dict(SHOCK), 'shock'); sk(mom, 2, F_SNZ + 5, 1.0, dict(SHOCK, body=(-12, 0, 0)), None)
sk(sis, 3, 1, 0, dict(SIT, head=(-6, -10, 0)), 'smile'); sk(sis, 3, F_SNZ, 0, dict(SIT, head=(4, 0, 0)), 'open')
DUCK = K.pd('sit', la=(150, -20), ra=(150, -20), le=110, re=110, body=(30, 0, 0), head=(30, 0, 0))
sk(sis, 3, F_SNZ + 1.5, 0.9, DUCK, 'scream'); sk(sis, 3, F_SNZ + 5, 1.0, dict(DUCK, body=(26, 0, 0)), None)
sk(sis, 3, 20, 1.0, dict(DUCK, body=(20, 0, 0), head=(10, 0, 0)), 'worried')
sk(me, 5, 1, 0, dict(SIT, head=(0, 8, 0)), 'meh'); sk(me, 5, F_SNZ, 0, dict(SIT, head=(4, 20, 0)), 'meh')
sk(me, 5, F_SNZ + 1.5, 0.9, dict(SIT, body=(-10, 0, 0), head=(-6, 0, 0)), 'flat'); sk(me, 5, F_SNZ + 5, 1.0, dict(SIT, head=(0, 0, 0)), 'meh')

# ---------------------------------------------------------------- "We ate it for a month": giant slices in hand, chewing, tired
EAT = K.pd('sit', la=(30, 10), le=50, ra=(66, -12, 0), re=80, body=(4, 0, 0))
CH = [(dad, 0, 'tired'), (mom, 2, 'meh'), (sis, 3, 'tired'), (me, 5, 'meh')]
slices = []
for k, (c, i, ex) in enumerate(CH):
    sk(c, i, F_EAT - 4, 1.0, dict(EAT, head=(-4, 0, 0)), None)
    sl = K.slice_prop(f'slice_{c.name}', 0.34 if c is not sis else 0.26)
    K.hold_world(c, sl, 'R', F_EAT - 4, (0, 0, 0.02), (rad(0), 0, 0))
    sl.matrix_basis = sl.matrix_basis    # keep
    A.pop([sl], F_EAT - 5, over=1.15, n=(1, 2)); slices.append(sl)
    for j, f in enumerate(range(F_EAT - 2, FRAMES + 1, 3)):
        nod = (6 if (j + k) % 2 else -4)
        sk(c, i, f, 1.0, dict(EAT, head=(nod, 0, 0)), ex if j % 2 == 0 else ('flat' if ex == 'meh' else 'sleep'))

# slice orientation: point the tip at the mouth (rotate about the hand so it reads as being eaten)
for sl, (c, i, ex) in zip(slices, CH):
    s.frame_set(F_EAT); bpy.context.view_layer.update()
    m = B.mouth_world(c, F_EAT); h = c.hand_world('R'); v = (m - h); v.z = 0
    if v.length > 1e-4:
        L = 0.34 if c is not sis else 0.26; u = v.normalized()
        ang = math.atan2(u.x, -u.y)              # slice tip runs along local -Y from the origin (crust)
        from mathutils import Matrix, Euler
        base_p = m - u * (L - 0.02) - Vector((0, 0, 0.03))     # tip just at the lips, crust end near the hand
        W_ = Matrix.Translation(base_p) @ Euler((0, 0, ang)).to_matrix().to_4x4()
        sl.matrix_basis = c.el['R'].matrix_world.inverted() @ W_

# calendar: 4 pages flip
for k, f in enumerate((F_EAT, F_EAT + 4, F_EAT + 8, F_EAT + 12)):
    pg = H['cal_pages'][k]
    pg.rotation_euler = (0, 0, 0); pg.keyframe_insert('rotation_euler', frame=f)
    pg.rotation_euler = (rad(-120), 0, 0); pg.keyframe_insert('rotation_euler', frame=f + 1.5)
    pg.rotation_euler = (rad(-172), 0, 0); pg.keyframe_insert('rotation_euler', frame=f + 3)

T.anim_setup(FRAMES)
cam = B.cam((0.9, oy + 2.2, 2.0), (-0.4, oy - 0.4, 0.9), lens=22)
T.cam_key(cam, 1,  Vector((1.35, oy + 2.2, 2.5)), Vector((-0.45, oy - 0.4, 0.9)), lens=22, focus=3.3, fstop=4)
T.cam_key(cam, 8,  Vector((1.0, oy + 1.95, 2.4)), Vector((-0.45, oy - 0.5, 0.95)), lens=22, focus=2.9, fstop=4)
T.cam_key(cam, 12, Vector((0.7, oy + 2.15, 2.4)), Vector((-0.35, oy - 0.2, 0.7)), lens=20, focus=2.9, fstop=5)
T.cam_key(cam, 20, Vector((1.6, oy + 1.4, 2.5)), Vector((-0.6, oy + 0.2, 0.8)), lens=20, focus=2.6, fstop=5)
T.cam_key(cam, 27, Vector((1.2, oy - 1.6, 2.15)), Vector((-1.0, oy + 1.6, 1.15)), lens=22, focus=3.6, fstop=5)
T.cam_key(cam, FRAMES, Vector((0.55, oy - 1.3, 1.85)), Vector((-1.3, oy + 1.9, 1.25)), lens=22, focus=3.7, fstop=5)

B.finish()
B.shake(cam, F_SNZ, F_SNZ + 4, amp=0.025, freq=8, seed=3)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
