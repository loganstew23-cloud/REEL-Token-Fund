"""SHOT 12 (40.80-45.42 s): "Three in the morning. No Gary, no mom, no fucking cat."  Four quiet pictures; the wall falls asleep.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q5 as K
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
B, C, D = 15, 28, 40                                  # cut frames: hat | phone | cat
THREE, MORN, GARY, MOM, CAT = at(41.0), at(41.4), at(42.44), at(43.44), at(44.88)

# ---- set
R = room(clock_on=False, eyes=('open', 'q3', 'half', 'q1', 'shut')); L = lights('night'); W.sky('night')
k = K.broken_clock(); tab = K.table_3am(); key = LP.area('Key', (0, 0, 2), (0, 1, 2), 0, (1, .7, .4), .5)
fi = R['fish']; fi['root'].rotation_euler = (0, rad(7), 0); fi['tail'].rotation_euler = (0, 0, rad(28)); fi['head'].rotation_euler = (0, rad(-16), 0); fi['jaw'].rotation_euler = (0, rad(-26), 0)
# the door side: lawn, street, moon, hat
R['door'].rotation_euler = (0, 0, rad(82)); gm = mat('LawnN', '#5f9a3a', LP.pix_noise('og', 16, .7, 1), 1.5)
box('Lawn', (30, 40, .1), (17.8, 0, -.14), gm); box('Step', (.62, 1.5, .1), (3.06, -.95, -.055), mat('ConcN', '#7f7a90', LP.pix_noise('cc', 16, .85, 1), 3))
for i, y in enumerate((-8.5, -2.2, 4.4)):
    box(f'H{i}', (4, 5, 3), (17, y, 1.4), mat(f'HH{i}', ['#c8a878', '#a8685a', '#7a98a8'][i])); LP.prism(f'HR{i}', 4, 5, 1.8, (17, y, 2.9), mat('OutRoof', '#7a3a34'), ridge='y', over=.3)
    if i == 1: box('HW', (.05, .8, .8), (14.97, y + .9, 1.7), glow('HWin', '#ffb84a', 1.6)); box('HWx', (.06, .06, .8), (14.95, y + .9, 1.7), mat('OutRoof', '#7a3a34')); box('HWy', (.06, .8, .06), (14.95, y + .9, 1.7), mat('OutRoof', '#7a3a34'))
rg = random.Random(8); bl = mat('BladeN', '#8fd05a', floor=.1)
for i in range(120):
    x, y = rg.uniform(3.40, 5.6), rg.uniform(-2.0, .1); cyl(f'Bl{i}', .016, .001, rg.uniform(.10, .2), (x, y, -.10), bl, 4, rot=(rg.uniform(-.35, .35), rg.uniform(-.35, .35), 0), base=True)
fly = [ball(f'Fly{i}', .016, (0, 0, 0), glow('FlyG', '#ffe25a', 5), seg=6, ring=4) for i in range(6)]
hat = K.hat_thing(); hat['root'].rotation_euler = (0, 0, rad(-90 - 8)); moon = bpy.data.objects['Moon']
# phone
p, tape, curl = K.taped_phone(); p.rotation_euler = (rad(10), 0, rad(180 + 7)); PX = V((.20, .20, .430 + .1045))
upd, spin = update_screen(R['tv'], '99', .985); tvo = [o for o in K.kids(bpy.data.objects['Upd'])]
gold = empty('Gold', (0, .012, 0), R['tv']); LP.number('GN', '100', .46, (0, .004, .06), glow('GoldN', '#ffe9a0', 3.0), gold, (rad(90), 0, math.pi)); box('GB', (1.1, .008, .08), (0, 0, -.25), glow('GoldB', '#ffb52e', 3.0), gold); box('GBg', (1.42, .002, .82), (0, .008, 0), glow('GoldBg', '#9a5a12', 1.0), R['tv'])
# cat's bed
bed = empty('Bed', (-.06, .80, 2.70)); loft('BedC', [(-.13, .24, .22), (-.09, .33, .31), (-.03, .33, .31), (0, .25, .23)], mat('CouchA', ''), bed, seg=4)
c = Cat(); bub = ball('Bub', .05, (0, -.168, .085), mat('Bubble', '#a8e8ff', rough=.1, spec=.8, floor=.35), c.head, seg=10, ring=8)

# ---- acting
T.anim_setup(F)
K.show(tvo, 1, int(MOM), F); K.show(K.kids(gold) + [bpy.data.objects['GBg']], int(MOM), F + 9, F); K.show([k['lid']], int(MORN) + 2, F + 9, F); K.show([bpy.data.objects['GearP']], 1, int(MORN) + 2, F)
K.show(K.kids(R['lamp']) if 'lamp' in R else [], 1, F + 9, F)
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 5.2)
    # clock: the hand clunks onto 12, the plaster gives a little on "morning", the guts bounce
    cl = ease(f, THREE - 1, THREE); ring = math.exp(-max(0, f - THREE) * .45) * math.sin(max(0, f - THREE) * 2.2); sl = ease(f, MORN - 1, MORN + 1); rs = math.exp(-max(0, f - MORN - 1) * .35) * math.sin(max(0, f - MORN - 1) * 1.7)
    K.key(k['root'], f, CLOCK + V((0, 0, -.022 * sl)), (0, 7 + 8 * sl + 5 * rs + 1.5 * ring, 0))
    K.key(k['m'], f, rot=(0, -24 + 24 * cl + 9 * ring - 3 * (f < THREE - 1) * (f % 2), 0)); K.key(k['h'], f, rot=(0, 86 + 4 * cl + 3 * ring, 0))
    bo = .07 * math.sin(t * 9) + .30 * ring + .42 * rs; K.key(k['spring'], f, rot=(0, -(7 + 8 * sl) + 10 * math.sin(t * 4.2) + 14 * rs, 0), scale=(1, 1, 1 + bo)); K.key(k['gear'], f, rot=(0, 60 * t, 0))
    # the hat: creeps along on the moustache, stops at "Gary", peeks, hides again
    u = min(1, max(0, (f - B) / (GARY - B - .5))); hump = abs(math.sin(u * math.pi * 3)); pk = ease(f, GARY - .5, GARY + 1.5) * (1 - ease(f, GARY + 5, GARY + 6.4)); y = -.78 - .20 * u; dip = math.sin(math.pi * ease(f, GARY - 1.5, GARY + .5))
    K.key(hat['root'], f, (3.08, y, -.004)); K.key(hat['hat'], f, (0, .04 * pk, .10 + .045 * hump + .11 * pk - .03 * dip), (-24 * pk + 5 * math.sin(u * math.pi * 6), 6 * math.sin(u * math.pi * 3), 0))
    for i, g in enumerate(hat['eyes']): K.key(g, f, rot=(0, 0, -20 * ease(f, GARY + 1, GARY + 2) + 42 * ease(f, GARY + 2.6, GARY + 3.4)))
    for i, q in enumerate(hat['st']): sg = 1 - 2 * i; K.key(q, f, rot=(0, sg * (4 - 26 * hump + 12 * pk * math.sin(t * 16)), 0))
    for i, o in enumerate(fly): a = t * (1.3 + .3 * i) + i * 2; K.key(o, f, (3.9 + .5 * i + .2 * math.cos(a), -1.35 + .19 * i + .16 * math.sin(a * 1.3), .55 + .16 * (i * 7 % 5) + .10 * math.sin(a * 2)))
    # phone: one last muffled buzz, then the curl goes limp
    bz = (1 if MOM - 3 <= f < MOM - .5 else 0) * (1 if f % 2 else -1); K.key(p, f, PX + V((.003 * bz, 0, .002 * abs(bz))), (10, 2.2 * bz, 187 + 3 * bz))
    for i, q in enumerate(curl): K.key(q, f, rot=(-26 * (1 - ease(f, MOM - 1, MOM + 1)) + 8 * bz, 0, 10 * math.sin(t * 6 + i)))
    K.key(upd, f, scale=(.985, 1, 1)); g_ = 1 + .12 * math.exp(-max(0, f - int(MOM)) * .5) * math.cos(max(0, f - int(MOM)) * 1.6); K.key(gold, f, scale=(g_, 1, g_))
    # cat on the ceiling
    br = math.sin((f - D) / 12 * 4.6); wk = ease(f, CAT - .6, CAT + .6)
    c.place((-.06, .80, 2.60)); c.root.rotation_euler = (math.pi, 0, rad(180 + 8)); c.pose(lean=-4, nod=16 - 14 * wk + 2 * br, turn=10 - 6 * wk, tilt=10 - 8 * wk, lid=1, look=(.05, -.25), tail=14 + 9 * math.sin(t * 3.0), squash=1 + .05 * br)
    c.lid[0].rotation_euler = (rad(60 - 128 * wk), 0, 0); c.key(f)
    K.key(bub, f, scale=max(.02, (.95 + .65 * br) * (1 - ease(f, CAT - 1, CAT - .5))))
    K.key(bed, f, scale=(1, 1, 1 + .06 * br))
for f, st in ((1, 'open'), (int(MORN) + 1, 'q3'), (B, 'half'), (C, 'q1'), (int(MOM) + 1, 'shut')): gaze(f, st)
K.key(moon, 1, (-7.5, 30, 9.5), (0, 0, 0)); K.key(moon, B - 1, (-7.5, 30, 9.5), (0, 0, 0)); K.key(moon, B, (33, 1.7, 10.2), (0, 0, -90)); K.key(moon, C - 1, (33, 1.7, 10.2), (0, 0, -90)); K.key(moon, C, (-7.5, 30, 9.5), (0, 0, 0))
# ---- light per picture (energies jump at the cuts)
GR, GO, WA = LP.lin('#59ff8a'), LP.lin('#ffc23c'), (1.0, .62, .3)
def lit(a, b, kloc, klook, ke, krgb, tv0, tv1, c0, c1, fill, rim, kr=None):
    for f, e, col in ((a, tv0, c0), (b, tv1, c1)): K.key_light(L['tv'], f, e, rgb=col); K.key_light(key, f, ke, kloc, klook, krgb); K.key_light(L['fill'], f, fill); K.key_light(L['rim'], f, rim)
lit(1, B - 1, (.75, .75, 1.55), CLOCK, 4.5, WA, 22, 22, GR, GR, 16, 34)
lit(B, C - 1, (2.2, -.1, 1.7), (3.1, -.9, .1), 14, WA, 40, 40, GR, GR, 26, 0)
lit(C, D - 1, (.55, .95, 1.1), (.2, .2, .52), 4, (.75, .8, 1), 40, 40, GR, GR, 8, 14)
for f, e, col in ((int(MOM) - 1, 40, GR), (int(MOM) + 1, 110, GO), (D - 1, 80, GO)): K.key_light(L['tv'], f, e, rgb=col)
lit(D, F + 2, (-.9, -.35, 1.35), (.02, .75, 2.3), 8, WA, 45, 100, GO, GO, 14, 26)
porch = LP.area('MoonDoor', (6.5, 1.6, 4.2), (3.4, -.9, 0), 0, (.5, .65, 1), 1.2)
for f, e in ((1, 0), (B - 1, 0), (B, 170), (C - 1, 170), (C, 0)): K.key_light(porch, f, e)
# ---- cameras
def move(cam, a, b, p0, p1, l0, l1, r0, r1, foc):
    cam.data.dof.use_dof = True; pe = None
    for f in range(a, b + 1):
        u = ease(f, a, b) * .6 + .4 * (f - a) / (b - a); loc = V(lerp(p0, p1, u)); cam.location = loc; T.aim(cam, V(lerp(l0, l1, u)))
        e = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(lerp(r0, r1, u)), 3, 'Z')).to_euler('XYZ', pe) if pe else (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(lerp(r0, r1, u)), 3, 'Z')).to_euler()
        cam.rotation_euler = e; pe = e.copy(); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.dof.focus_distance = (V(foc) - loc).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
cA = camera((1.2, .7, 1.95), CLOCK, 30, CLOCK, 5.0); cB = camera((1.2, -.8, .6), (3.1, -.9, .5), 20, (3, -.9, .1), 5.0); cC = camera((.1, .75, .6), (0, -2, 1), 28, PX, 6.0); cD = camera((0, -.5, 1.5), (.2, .8, 2.3), 24, (.24, .7, 2.2), 5.0)
move(cA, 1, B - 1, (1.10, .72, 1.95), (1.26, .92, 1.98), (1.45, 1.95, 2.02), (1.45, 1.95, 2.00), 5, -4, CLOCK)
move(cB, B, C - 1, (1.02, -.72, .70), (1.30, -.80, .62), (3.1, -.90, .36), (3.1, -.93, .30), -6, -3, (2.8, -.85, .15))
move(cC, C, D - 1, (.27, .73, .61), (.23, .66, .61), (.10, -2.0, .15), (.10, -2.0, .20), 6, 3, PX)
move(cD, D, F + 2, (-.20, -.38, 1.66), (-.06, -.16, 1.74), (-.04, .8, 2.06), (-.04, .8, 2.04), -8, -3, (.02, .62, 2.1))
cuts((1, cA), (B, cB), (C, cC), (D, cD))
W.run(__file__, F, (6, int(GARY) + 3, F - 2))
