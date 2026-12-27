"""SHOT 02 (F40): I@4 never@5 look@8 for@10 stuff.@12 I@21 just@22 say,@24 "It'll@31 turn@34 up."@37
Morning, living room. I lie back on the sofa, feet on the table. My sock foot nudges the keys off the edge @8-12: only my eyes follow. Then a slow, smug shrug.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 40; KEYF = dict(a=4, b=11, c=36); sm = W.sm
s = W.setup('morning', spp, pct); T.anim_setup(F)
W.living(); next(o for o in bpy.data.objects if o.name == 'wb').location.y -= .004   # crossing bars shared one face: black square
bpy.data.materials['LivBulb'].node_tree.nodes['Emission'].inputs['Strength'].default_value *= .35; bpy.data.materials['LampSh'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0   # daytime: lamp off
bpy.data.objects['LivA'].data.color = (1, .95, .85); bpy.data.objects['LivA'].data.energy = 90
sun = BT.area('SunIn', (-2.0, -1.4, 2.6), 135, 1.0, (1, .86, .58)); sun.rotation_euler = (Vector((.2, 1.2, .8)) - sun.location).to_track_quat('-Z', 'Y').to_euler()
TX, TY = .06, .20; TOP = .45                                              # table closer to the sofa, so the feet reach it
for o in [o for o in bpy.data.objects if o.name.split('.')[0] in ('tt', 'tl')]: o.location.x += TX - .25; o.location.y += TY + .25
m = W.me(); U = m.U; SEAT = (0, .99, .62)
base = {q: tuple(m.sh[q].location) for q in 'LR'}
BELLY = ((.15, .79, .99), (.6, .2, -.6)); SHRUG = ((.82, 1.00, 1.42), (-.1, .1, -1))    # left hand + elbow direction, mirrored for the right
def pose(f, arms=BELLY, dz=0, body=-32, ll=42, rl=44, lo=3, ro=3, head=(20, 0, 0), sh=0, expr=None):
    m.sit_at(SEAT, 0, 'sit', None, None, body=(body, 0, 0), ll=(ll, lo), rl=(rl, ro), lk=4, rk=4, head=head)
    for q, x in (('L', 1), ('R', -1)):
        b = base[q]; m.sh[q].location = (b[0], b[1], b[2] + sh * U); m.sh[q].keyframe_insert('location', frame=f); h, p = arms; e = Q.ik(m, q, (h[0] * x, h[1], h[2] + dz), (p[0] * x, p[1], p[2]))
    m.key(f)
    if expr: m.face(f, expr)
pose(-3, expr='chill'); pose(4); pose(6, lo=1); pose(9, lo=13); pose(12, lo=15); pose(17, lo=12); pose(23, lo=10, dz=-.03)
pose(26, ((.62, .92, 1.14), (.5, .2, -1)), lo=10, sh=.05, head=(20, 0, 3)); pose(31, SHRUG, 0, lo=10, sh=.24, head=(17, 0, 9)); pose(35, SHRUG, .05, lo=10, sh=.30, head=(15, 0, 12)); pose(44, SHRUG, .03, lo=10, sh=.27, head=(15, 0, 11))
for f, x, z in ((1, 0, 0), (6.5, 0, 0), (8, .7, -.5), (10.5, 1.2, -.9), (13, 1.3, -1.4), (18, 1.3, -1.4), (20, 0, 0), (44, 0, 0)): m.gaze(f, x, z)
keys = Q.keyring((0, 0, 0), 1.55); K0 = Vector((.34, .14, TOP))
for f, p, r in ((1, (0, 0, 0), (0, 0, 20)), (7, (0, 0, 0), (0, 0, 20)), (8.5, (.07, -.02, 0), (0, 0, 8)), (9.5, (.17, -.04, -.01), (0, 38, 0)), (10.5, (.24, -.05, -.16), (20, 95, -10)), (11.8, (.27, -.06, -.36), (10, 170, -30)), (12.8, (.29, -.08, -.27), (0, 185, -45)), (14, (.30, -.10, -.362), (0, 180, -60)), (44, (.30, -.10, -.362), (0, 180, -60))): Q.k(keys, f, K0 + Vector(p), r)
# the mess of a man who never looks for anything
Q.pizza((-.36, -.50, .03), 24); W.item('mug', (-.28, .10, TOP), (0, 0, 200), 1.3, 1); W.item('remote', (.93, 1.15, .74), (0, 0, 25), 1.2)
W.item('book', (.98, -.62, .03), (0, 0, 30), 1.4, 5); W.item('book', (1.0, -.6, .10), (0, 0, -8), 1.3, 0); W.item('cap', (-1.16, .95, .73), (0, 0, 40), 1.35, 4); W.item('sock', (1.2, .82, .735), (0, 0, 160), 1.4, 2); W.item('ball', (1.55, .35, 0), (0, 20, 0), 1.3, 0); W.item('dice', (.30, -.62, .03), (0, 0, 20), 1.4); W.item('sock', (.0, -1.05, .03), (0, 0, 60), 1.5, 5); W.item('guitar', (-1.62, 1.55, 1.02), (68, 0, 8), 1.0, 1)
def path(f): t = sm(-4, 46, f); return Vector((.40, -3.2, 1.22)).lerp(Vector((.12, -2.1, 1.16)), t), Vector((.04, .7, 1.12)).lerp(Vector((.0, .8, 1.10)), t), 30
W.face_light((.5, -1.2, 1.9), 22, '#fff0d8')
cam = T.camera(*path(1)[:2], 30)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.block(s, mode, KEYF, __file__)
