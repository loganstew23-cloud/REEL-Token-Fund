"""SHOT 05 (19.35-23.61 s, F51): This year, the shaking started at breakfast. And it didn't stop.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
KITCHEN at dusk. f1-12 calm breakfast: me spooning cereal (2 scoops), mom sips cocoa, dad holds his mug. "shaking" f14: the bowl
RATTLES, cereal hops, milk ripples; camera SNAP-ZOOMS into the bowl (22 -> 85 mm, f14-20). f20 the jolt: the whole kitchen shakes
(KitRoot), mugs slide, the cereal box topples, the fridge door swings open, the wall clock + pendant lamp swing, dad grabs the
table, mom grabs after her sliding mug, everyone looks up 'worried'. "didn't stop" f37-40: WHIP-PAN 180 deg to the window;
f40-51 push to the window: outside the tied-down houses hop on their ropes, snow streaks sideways."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 51; KEYF = dict(a=1, b=20, c=46)
rad = math.radians
F_SHAKE, F_JOLT, F_WHIP = 14, 20, 37
OX = 300.0

s = W.setup('globe', spp=spp, pct=pct)
W.kitchen()
bpy.data.objects['Kit_light'].data.energy *= 0.7
# darker dusk outside
mo = B._M['KitOut']; p = next(n for n in mo.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for k in ('Base Color', 'Emission Color'): p.inputs[k].default_value = (*B.lin('#3f4a78'), 1)
p.inputs['Emission Strength'].default_value = 0.55 * T.gain()

# ---------------------------------------------------------------- re-dress the kitchen (counter shorter, fridge to the SE corner)
O = bpy.data.objects
cnt = O['Kit_counter']; cnt.scale.x = 4.3 / 6.0; cnt.location.x = 297.0 + 2.15
fr = O['Kit_fridge']; fr.location = (302.45, -2.05, 1.0)
Mfd = M = B.mat
door_p = B.empty('FridgeHinge', (302.9, -1.62, 1.0))
B.rbox('FridgeDoor', (0.88, 0.06, 1.94), (-0.45, 0.03, 0), M('Fridge', '#dfe6e9', rough=0.3), door_p, 0.04)
B.rbox('FridgeHandle', (0.05, 0.06, 0.5), (-0.8, 0.08, 0.2), M('Steel', '#c9ced6', rough=0.2, metal=0.9), door_p, 0.02)
T.box('FridgeIn', (0.8, 0.02, 1.82), (302.45, -1.64, 1.0), M('FridgeGlow', '#eaf4ff', emit=1.2, haze=False))
for k, (z, c) in enumerate([(0.55, '#e74c3c'), (1.0, '#f1c40f'), (1.45, '#2ecc71')]):
    T.box(f'FridgeShelf{k}', (0.76, 0.03, 0.03), (302.45, -1.62, z), M('Shelf', '#b8c4cc', rough=0.3))
    B.rbox(f'FridgeItem{k}', (0.14, 0.05, 0.2), (302.3 + 0.12 * k, -1.615, z + 0.12), M(f'Item{c}', c, rough=0.4), None, 0.02)
W.light('FridgeL', (302.45, -1.4, 1.2), 25, (0.8, 0.9, 1.0), 0.3)
fl = O['FridgeL']; fl.data.energy = 0.0
# window frame + Christmas dressing (hole x 300.0-301.6, z 1.0-2.2 in the north wall at y 2.5..2.65)
Mf = M('WinFrameK', '#f3efe6', rough=0.5)
for nm, sz, loc in (('Kit_wf0', (1.75, 0.2, 0.08), (300.8, 2.52, 2.22)), ('Kit_wf1', (1.75, 0.2, 0.08), (300.8, 2.52, 0.98)),
                    ('Kit_wf2', (0.08, 0.2, 1.3), (299.98, 2.52, 1.6)), ('Kit_wf3', (0.08, 0.2, 1.3), (301.62, 2.52, 1.6)),
                    ('Kit_sill', (1.95, 0.3, 0.06), (300.8, 2.4, 0.95))):
    B.rbox(nm, sz, loc, Mf, None, 0.01)
for sx, x in ((-1, 299.75), (1, 301.85)):
    B.rbox(f'Kit_curtain{sx}', (0.32, 0.08, 1.5), (x, 2.38, 1.55), M('Curtain', '#b32a35', rough=0.8), None, 0.04)
W.bulbs('Kit_xl', W.line_pts((299.6, 2.36, 2.32), (302.0, 2.36, 2.32), 14, sag=0.05), 0.03, None)
W.wreath('Kit_wreath', (299.2, -2.42, 1.75), None, R=0.2, rot_z=180)
clock = K.wall_clock('Kit_clock', (300.6, -2.44, 2.45), 180)
# table set: stools, my spoon, the family's mugs; bowl moved in front of me
bowl = W.H['bowl']; bowl.location = (300.0, -0.02, 0.825)
import bmesh
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.075, radius2=0.13, depth=0.09)   # world.py's bowl is upside down
bm.to_mesh(bowl.data); bm.free()
for f in bowl.data.polygons: f.use_smooth = abs(f.normal.z) < 0.9
O['Kit_spoon'].hide_render = True
SEATS = dict(me=(300.0, -0.52, 0.46), mom=(298.82, 0.3, 0.46), dad=(301.18, 0.3, 0.46))
for n, (x, y, z) in SEATS.items(): K.stool('Stool_' + n, (x, y, 0.0))
mug_m = K.mug('MugMom', (299.38, 0.42, 0.78), '#3498db')
mug_d = K.mug('MugDad', (300.62, 0.22, 0.78), '#e74c3c')
cbox = O['Kit_box']; cbox.location = (300.3, 0.62, 0.93)
pend = K.pendant('Kit_pendant', (300.0, 0.3, 2.8), 0.85, energy=45)
# outside: the two houses (warm windows, snow roofs, lights, tie-down ropes)
HOUSES = {'Kit_h0': (297.4, 11.5), 'Kit_h1': (304.6, 13.2)}
for n, (x, y) in HOUSES.items():
    h = O[n]; h.location = (x, y, -0.2)
    for o in h.children_recursive:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'WinGlass':
            o.data.materials[0] = W.win_warm()
    BT.gable(n + '_snow', -4 + 0.05, 4 - 0.05, 0.05, 5 - 0.05, 3.16, 2.0, W.snow_white(), over=0.5).parent = h
    W.house_lights(n, h, 8, 5, 3)
    for k, (sx, sy) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1)]):
        top = B.empty(f'{n}_rt{k}', (sx * 4.2, sy * 5 + (-0.2 if sy == 0 else 0.2), 3.05), h)
        st = B.empty(f'{n}_rs{k}', (x + sx * 6.2, y + sy * 5 + (-2.2 if sy == 0 else 2.2), 0.0))
        T.cyl(f'{n}_stake{k}', 0.09, 0.06, 0.6, (0, 0, -0.05), M('Stake', '#4a3426', rough=0.9), seg=6).parent = st
        W.rope_between(f'{n}_rope{k}', st, top)
    b = O.get(n + '_b1')
    if b: b.location = (x + 3.5, y - 1.2, -0.2)
W.light('Kit_outL', (300.8, 6.5, 3.2), 260, (1.0, 0.78, 0.5), 0.8)          # porch-light glow on the houses

# ---------------------------------------------------------------- cast
me = W.me(); mom = W.mom(); dad = W.dad()
spoon = B.empty('MySpoon')
B.rbox('MySpoon_h', (0.022, 0.16, 0.012), (0, -0.08, 0), M('Steel', '#c9ced6'), spoon, 0.005)
T.sphere('MySpoon_b', 1.0, (0, -0.17, 0.0), M('Steel', '#c9ced6'), (0.03, 0.04, 0.01), seg=12, ring=8).parent = spoon
BT.hold(me, spoon, 'R', (0, -0.15, -0.95), (rad(-60), 0, 0))
BT.hold(dad, mug_d, 'R', (0, -0.05, -1.05), (0, 0, rad(90)))

def seat(c, n, rz, f, expr=None, lean=0, **over):
    x, y, z = SEATS[n]; d = dict(over); b = list(d.pop('body', (0, 0, 0))) + [0, 0, 0]; b[0] += lean
    ll = d.pop('ll', (90 - lean, 6)); rl = d.pop('rl', (90 - lean, 6))
    c.sit_at((x, y, z), rz, 'sit', f, expr, body=tuple(b[:3]), ll=ll, rl=rl, **d)

BOWL = Vector((300.0, -0.02, 0.9))
def me_scoop(f, at_mouth, expr=None, head=(14, 0, 0), lean=14):
    if at_mouth:
        seat(me, 'me', 180, None, None, lean=lean - 6, head=(-4, 0, 0), la=(30, 10), le=40)
        tgt = K.mouth_now(me) + Vector((0, 0.07, -0.06))
    else:
        seat(me, 'me', 180, None, None, lean=lean, head=head, la=(30, 10), le=40); tgt = BOWL
    m, fw, o, b = A.reach_grid(me, 'R', tgt, fwds=range(20, 141, 8), outs=range(-40, 31, 10), bends=(20, 50, 80, 110, 130),
                               **dict(B.POSES['sit'], body=(lean if not at_mouth else lean - 6, 0, 0), ll=(90 - lean, 6), rl=(90 - lean, 6),
                                      head=head if not at_mouth else (-4, 0, 0), la=(30, 10), le=40))
    seat(me, 'me', 180, f, expr, lean=(lean if not at_mouth else lean - 6), head=head if not at_mouth else (-4, 0, 0),
         la=(30, 10), le=40, ra=(fw, o), re=b)
    return m

# me: two scoops, then frozen over the rattling bowl, then the jolt
s.frame_set(1)
me_scoop(1, False, 'smile'); me_scoop(4, True, 'flat'); me_scoop(7, False, 'smile'); me_scoop(10, True, 'flat')
me_scoop(13, False, None, head=(10, 0, 0)); me_scoop(F_SHAKE, False, 'worried', head=(22, 0, 0))
me_scoop(18, False, None, head=(26, 4, 0), lean=18)
seat(me, 'me', 180, F_JOLT, 'shock', lean=-4, head=(-20, 0, 0), la=(70, 10), le=50, ra=(50, 10), re=60)
seat(me, 'me', 180, 23, 'open', lean=-8, head=(-26, -14, 0), la=(60, 6), le=40, ra=(60, 6), re=40)
seat(me, 'me', 180, 28, 'worried', lean=-6, head=(-22, 16, 0), la=(60, 6), le=40, ra=(60, 6), re=40)
seat(me, 'me', 180, 33, None, lean=-4, head=(-30, 0, 0), la=(60, 6), le=40, ra=(60, 6), re=40)
seat(me, 'me', 180, 38, 'shock', lean=-2, head=(-16, 0, 0), la=(60, 6), le=40, ra=(60, 6), re=40)
seat(me, 'me', 180, FRAMES, None, lean=-2, head=(-16, 4, 0), la=(60, 6), le=40, ra=(60, 6), re=40)

# mom: sip, put down, then her mug slides off and she reaches after it
seat(mom, 'mom', 90, 1, 'smile', la=(40, 0), le=60, ra=(40, -10), re=70)
seat(mom, 'mom', 90, 6, None, la=(30, 6), le=50, ra=(45, -12), re=75, head=(4, 8, 0))
seat(mom, 'mom', 90, 12, 'smile', la=(30, 6), le=50, ra=(40, -10), re=70, head=(0, 10, 0))
seat(mom, 'mom', 90, F_SHAKE + 1, 'worried', la=(30, 6), le=50, ra=(40, -10), re=70, head=(10, 0, 0))
seat(mom, 'mom', 90, F_JOLT + 1, 'shock', la=(80, -10), le=10, ra=(85, -20), re=10, lean=14, head=(-6, 0, 0))
seat(mom, 'mom', 90, 26, 'worried', la=(70, 10), le=30, ra=(75, -5), re=20, lean=6, head=(-28, -10, 0))
seat(mom, 'mom', 90, 33, 'open', la=(60, 10), le=40, ra=(60, 0), re=40, lean=0, head=(-30, 12, 0))
seat(mom, 'mom', 90, FRAMES, None, la=(60, 10), le=40, ra=(60, 0), re=40, lean=0, head=(-26, 8, 0))
# dad: holds his mug, sips, then grabs the table edge with his free hand + looks up
seat(dad, 'dad', -90, 1, 'flat', ra=(55, -15), re=100, la=(30, 10), le=50)
seat(dad, 'dad', -90, 5, None, ra=(60, -15), re=125, la=(30, 10), le=50, head=(-8, 0, 0))
seat(dad, 'dad', -90, 9, 'smile', ra=(55, -15), re=100, la=(30, 10), le=50, head=(0, -10, 0))
seat(dad, 'dad', -90, F_SHAKE + 1, 'flat', ra=(55, -15), re=100, la=(30, 10), le=50, head=(14, -20, 0))
s.frame_set(1)
edge = Vector((300.93, 0.02, 0.8))
seat(dad, 'dad', -90, None, None, lean=12, head=(-10, 0, 0), ra=(55, -15), re=100)
m, fw, o, b = A.reach_grid(dad, 'L', edge, fwds=range(20, 121, 8), outs=range(-30, 41, 10), bends=(0, 20, 40, 60),
                           **dict(B.POSES['sit'], body=(12, 0, 0), ll=(78, 6), rl=(78, 6), ra=(55, -15), re=100, head=(-10, 0, 0)))
print('dad grab miss', round(m, 3))
seat(dad, 'dad', -90, F_JOLT + 1, 'shock', lean=12, head=(-10, 0, 0), ra=(55, -15), re=100, la=(fw, o), le=b)
seat(dad, 'dad', -90, 26, 'worried', lean=10, head=(-30, 14, 0), ra=(60, -10), re=90, la=(fw, o), le=b)
seat(dad, 'dad', -90, 33, None, lean=10, head=(-34, -6, 0), ra=(60, -10), re=90, la=(fw, o), le=b)
seat(dad, 'dad', -90, FRAMES, 'open', lean=10, head=(-30, 0, 0), ra=(60, -10), re=90, la=(fw, o), le=b)

T.anim_setup(FRAMES)
# ---------------------------------------------------------------- the rattle (bowl, milk, cereal) + the jolt (props)
rr = random.Random(7)
A.key_obj(bowl, 1, loc=tuple(bowl.location), rot=(0, 0, 0)); A.key_obj(bowl, F_SHAKE - 1, loc=tuple(bowl.location), rot=(0, 0, 0))
for f in range(F_SHAKE, FRAMES + 1):
    a = 0.006 if f < F_JOLT else 0.016
    A.key_obj(bowl, f, loc=(300.0 + rr.uniform(-a, a) + (0.0 if f < F_JOLT else 0.012 * (f - F_JOLT)), -0.02 + rr.uniform(-a, a), 0.825 + abs(rr.uniform(0, a))),
              rot=(rr.uniform(-2, 2), rr.uniform(-2, 2), rr.uniform(-4, 4)))
milk = O['Kit_milk']
for f in range(1, FRAMES + 1):
    k = 0 if f < F_SHAKE else (0.25 if f < F_JOLT else 0.6)
    milk.location = (0, 0, 0.048 + k * 0.01 * math.sin(f * 2.3)); milk.rotation_euler = (rad(k * 6 * math.sin(f * 1.7)), rad(k * 6 * math.cos(f * 2.1)), 0)
    milk.keyframe_insert('location', frame=f); milk.keyframe_insert('rotation_euler', frame=f)
for k in range(14):
    o = O[f'Kit_cereal{k}']; o.location.z = 0.058; p0 = o.location.copy(); r = random.Random(100 + k)
    o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1)
    o.keyframe_insert('location', frame=F_SHAKE); o.keyframe_insert('rotation_euler', frame=F_SHAKE)
    t0 = F_SHAKE + r.randint(0, 5); hop = r.uniform(0.03, 0.08) if k % 3 else r.uniform(0.14, 0.24)
    out = 0.0 if k % 3 else r.uniform(0.18, 0.3)
    ang = r.uniform(0, 6.28); dx, dy = math.cos(ang) * out, math.sin(ang) * out
    for j, (ff, z, frac) in enumerate(((t0 + 2, p0.z + hop, 0.5), (t0 + 4, p0.z + 0.005 if not out else -0.035, 1.0))):
        o.location = (p0.x + dx * frac, p0.y + dy * frac, z); o.rotation_euler = (r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-3, 3))
        o.keyframe_insert('location', frame=ff); o.keyframe_insert('rotation_euler', frame=ff)
    for ff in range(t0 + 6, FRAMES + 1, 4):            # keep hopping on the shake
        o.location.z = (p0.z + r.uniform(0.0, 0.05)) if not out else -0.035 + abs(r.uniform(0, 0.02)); o.keyframe_insert('location', frame=ff)
# mugs slide, cereal box topples, fridge door swings open, clock + pendant swing
A.key_obj(mug_m, 1, loc=(299.38, 0.42, 0.78), rot=(0, 0, 0)); A.key_obj(mug_m, F_JOLT, loc=(299.38, 0.42, 0.78), rot=(0, 0, 0))
A.key_obj(mug_m, 26, loc=(299.62, 0.62, 0.78), rot=(0, 0, 40)); A.key_obj(mug_m, 32, loc=(299.7, 0.7, 0.78), rot=(0, 0, 70))
A.key_obj(mug_m, FRAMES, loc=(299.82, 0.74, 0.78), rot=(0, 0, 110))
A.key_obj(cbox, 1, loc=(300.3, 0.62, 0.93), rot=(0, 0, 8)); A.key_obj(cbox, F_JOLT, loc=(300.3, 0.62, 0.93), rot=(0, 0, 8))
A.key_obj(cbox, F_JOLT + 2, loc=(300.31, 0.64, 0.95), rot=(-14, 0, 10)); A.key_obj(cbox, F_JOLT + 5, loc=(300.33, 0.72, 0.83), rot=(-90, 0, 14))
A.key_obj(cbox, F_JOLT + 7, loc=(300.34, 0.73, 0.83), rot=(-86, 0, 16)); A.key_obj(cbox, FRAMES, loc=(300.4, 0.74, 0.83), rot=(-90, 0, 24))
for k in range(4):
    mg = O[f'Kit_mug{k}']; p0 = mg.location.copy(); r = random.Random(30 + k)
    A.key_obj(mg, F_JOLT, loc=tuple(p0)); A.key_obj(mg, FRAMES, loc=(p0.x + r.uniform(-0.25, 0.25), p0.y + r.uniform(0.0, 0.2), p0.z))
door_p.rotation_euler = (0, 0, 0); door_p.keyframe_insert('rotation_euler', frame=1); door_p.keyframe_insert('rotation_euler', frame=F_JOLT + 2)
for f, a in ((F_JOLT + 6, -118), (F_JOLT + 10, -96), (F_JOLT + 14, -108), (31, -100), (FRAMES, -104)):
    door_p.rotation_euler = (0, 0, rad(a)); door_p.keyframe_insert('rotation_euler', frame=f)
fl.data.keyframe_insert('energy', frame=F_JOLT + 2); fl.data.energy = 25 * T.gain(); fl.data.keyframe_insert('energy', frame=F_JOLT + 6)
for f in range(1, FRAMES + 1):
    k = 0.0 if f < F_SHAKE else (0.25 if f < F_JOLT else 1.0)
    clock.rotation_euler = (0, rad(k * 16 * math.sin((f - F_JOLT) * 0.9)), rad(180)); clock.keyframe_insert('rotation_euler', frame=f)
    pend.rotation_euler = (rad(k * 11 * math.sin((f - F_JOLT) * 0.75)), rad(k * 7 * math.cos((f - F_JOLT) * 0.6)), 0); pend.keyframe_insert('rotation_euler', frame=f)

# the whole kitchen shakes (everything inside parented to KitRoot; outside stays)
root = B.empty('KitRoot', (OX, 0, 1.0)); bpy.context.view_layer.update(); inv = root.matrix_world.inverted()
OUT = ('Kit_out', 'Kit_outsnow', 'Kit_h0', 'Kit_h1', 'Kit_outL', 'KitRoot', 'Cam')
for o in list(bpy.data.objects):
    if o.parent is None and o.type in ('MESH', 'EMPTY', 'LIGHT', 'CURVE', 'FONT') and not o.name.startswith(OUT) and '_rs' not in o.name \
            and not o.name.startswith(('Sun', 'MoonFill', 'KitSnow', 'SnowE')):
        o.parent = root; o.matrix_parent_inverse = inv
rr = random.Random(11)
for f in range(1, FRAMES + 1):
    a = 0.0 if f < F_SHAKE else (0.004 if f < F_JOLT else (0.035 if f < F_JOLT + 4 else (0.018 if f < F_WHIP else 0.004)))
    root.location = (OX + rr.uniform(-a, a), rr.uniform(-a, a), 1.0 + rr.uniform(-a, a) * 0.6)
    root.rotation_euler = (rad(rr.uniform(-1, 1) * a * 30), rad(rr.uniform(-1, 1) * a * 30), rad(rr.uniform(-1, 1) * a * 20))
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)

# outside: houses hop on their ropes (staggered), snow streaks sideways
for n, ph in (('Kit_h0', 0), ('Kit_h1', 2)):
    h = O[n]; x, y = HOUSES[n]
    for f in range(1, FRAMES + 1):
        t = (f - 30 - ph) % 5
        z = -0.2 if f < 30 + ph else -0.2 + 1.5 * math.sin(math.pi * t / 5) * (0.8 + 0.2 * math.sin(f))
        h.location = (x + (0.15 * math.sin(f * 1.3) if f >= 30 else 0), y, z)
        h.rotation_euler = (rad(3 * math.sin(f * 1.1)) if f >= 30 else 0, rad(4 * math.cos(f * 0.9)) if f >= 30 else 0, 0)
        sq = 1.0 if (f < 30 + ph or t > 0.5) else 0.86
        h.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        h.keyframe_insert('location', frame=f); h.keyframe_insert('rotation_euler', frame=f); h.keyframe_insert('scale', frame=f)
E = B.empty('SnowE', (300.8, 10.5, 0.0)); W.H['globe'] = E
W.snow('KitSnow', n=4200, size=(0.06, 0.12), half=7.5, clip_r=1e4, floor=-0.3, parent=E, centre=(0, 0, 4.0), seed=5)
W.snow_fall(1, FRAMES, speed=lambda f: 1.0 if f < F_JOLT else 2.5, swirl=lambda f: 1.0 if f < F_JOLT else 2.5,
            gust=lambda f: (0.0 if f < F_JOLT else min(1.0, (f - F_JOLT) / 10) * 10.0, 0, 0))

# ---------------------------------------------------------------- camera: calm push -> snap-zoom into the bowl -> snap out on the jolt
# -> drift to see the fridge -> WHIP-PAN 180 deg to the window -> push to the glass
cam = B.cam((300.12, 2.12, 1.42), (300.0, -0.45, 0.98), lens=22, focus=2.6, fstop=2.8)
cam.data.clip_end = 200
def ck(f, loc, look, lens, focus, fstop=2.8): T.cam_key(cam, f, Vector(loc), Vector(look), lens=lens, focus=focus, fstop=fstop)
ck(1, (300.12, 2.15, 1.55), (300.0, -0.45, 0.9), 16, (300.0, -0.5, 1.1))
ck(12, (300.08, 1.95, 1.5), (300.0, -0.4, 0.92), 17, (300.0, -0.5, 1.1))
ck(F_SHAKE, (300.07, 1.9, 1.48), (300.0, -0.25, 0.92), 19, BOWL)
ck(17, (300.05, 1.7, 1.36), (300.0, -0.04, 0.88), 58, BOWL, 2.4)
ck(F_JOLT, (300.04, 1.6, 1.35), (300.0, -0.02, 0.87), 85, BOWL, 2.2)
ck(F_JOLT + 1, (300.1, 1.75, 1.4), (300.05, -0.1, 0.9), 50, BOWL, 2.4)
ck(F_JOLT + 3, (300.05, 2.15, 1.62), (299.55, -0.5, 1.0), 16, (299.5, -0.3, 1.0), 4.0)
ck(28, (300.2, 2.15, 1.58), (299.9, -0.55, 1.02), 16, (300.0, -0.4, 1.0), 4.0)
ck(F_WHIP, (300.55, 2.05, 1.5), (300.75, -0.6, 1.08), 16, (300.6, -0.3, 1.0), 4.0)
ck(38, (300.6, 1.85, 1.48), (303.6, 0.5, 1.4), 18, 3.0, 4.0)                 # whip (through the fridge side)
ck(39, (300.75, 1.0, 1.47), (303.0, 3.5, 1.8), 17, 3.0, 4.0)
ck(40, (300.8, 0.55, 1.45), (300.82, 8.0, 2.45), 16, 10.0, 9.0)
ck(44, (300.8, 0.75, 1.47), (300.84, 9.0, 2.55), 16.5, 10.5, 9.0)
ck(FRAMES, (300.8, 1.3, 1.5), (300.86, 10.0, 2.7), 18, 11.0, 9.0)
B.finish()
B.shake(cam, F_SHAKE, F_JOLT - 1, amp=0.006, freq=8, seed=1)
B.shake(cam, F_JOLT, F_WHIP - 1, amp=0.03, freq=6, seed=2)
B.shake(cam, 41, FRAMES, amp=0.008, freq=6, seed=3)
s.frame_set(1)
K.visible(s, cam, [('me head', me.neck.matrix_world.translation), ('mom', mom.neck.matrix_world.translation), ('dad', dad.neck.matrix_world.translation), ('bowl', BOWL)])
K.haze_not_lights()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
