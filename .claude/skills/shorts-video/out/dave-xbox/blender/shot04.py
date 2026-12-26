"""SHOT 04 (9.30-13.80 s): "Update required. 97 fucking gigabytes."  Cut A: the TV counts up, 97 falls out of the sky onto the progress bar. Cut B: his grin slides off his chin.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q2 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
HIT = 21; CUT = 28                                   # 97 lands (10.94 s); cut to his face (11.55 s)

R = room(eyes=('open', 'up', 'wide', 'left', 'right')); L = lights('evening', tv_e=40)
table_dressing(); d = dave(); nk = Neck(d); grin = Grin(d); p = controller(); c = Cat(); T.anim_setup(F)
for l in L.values(): l.visible_camera = False
wl = LP.area('WallFill', (-.9, .9, 2.3), (0, -2.2, 1.0), 26, (1.0, .62, .36), 1.0); wl.visible_camera = False
def snap(l, a, b): l.data.energy = a; l.data.keyframe_insert('energy', frame=CUT - 1); l.data.energy = b; l.data.keyframe_insert('energy', frame=CUT)
snap(wl, 34, 9); snap(L['tv'], 10, 17)
fl = LP.area('FaceWarm', (1.3, -.5, 2.0), (0, 1, 1.5), 20, (1.0, .72, .5), .8); fl.visible_camera = False; snap(fl, 0, 26)

# ---- TV on a rubber pivot
tv = empty('TvP', (0, -2.0, .56))
for n in ('TVBody', 'TVNeck', 'TVFoot', 'TVScreen'): o = bpy.data.objects[n]; o.parent = tv; o.location = o.location - tv.location
scr = R['tv']; pg = empty('Page', (0, .012, 0), scr); gr = glow('UpG', '#63ff96', 2.2)
sp = empty('Spin', (0, .01, .16), pg); dots = [cyl(f'SpD{i}', .02, .02, .012, (0.225 * math.cos(i * math.pi / 5), 0, 0.225 * math.sin(i * math.pi / 5)), glow(f'SpG{i}', '#63ff96', .35 + .3 * i), 7, sp, (rad(90), 0, 0)) for i in range(10)]
ey = eyeball('ScrEye', .15, pg, (0, .02, .16), iris='#2fd65a', lid='#1c6b3c'); ey['root'].rotation_euler = (0, 0, math.pi)
bar = empty('Bar', (0, .03, -.28), pg); hv = []
for i in range(9):                                   # bar in 9 links so that it can sag
    b = box(f'BarB{i}', (.146, .07, .085), ((i - 4) * .14, 0, 0), mat('BarK', '#1f8f4c', floor=.45), bar); hv.append(b)
fill = box('BarF', (.045, .084, .06), (.60, 0, 0), glow('BarG', '#63ff96', 3), bar)
cnt = []
for n, f0, f1, sz in (('3', 1, 8, .20), ('8', 8, 11, .24), ('19', 11, 14, .29), ('42', 14, 17, .35), ('76', 17, HIT, .42)):
    o = LP.number('Cn' + n, n, sz, (0, .02, -.125 if sz < .3 else -.09), glow('UpW', '#eaffef', 2.2), pg, (rad(90), 0, math.pi)); cnt.append((o, f0, f1))
big = empty('Big', (0, -1.86, .93)); num = LP.number('N97', '97', 1.13, (0, 0, .39), None, big, (rad(90), 0, math.pi), extrude=.075); num.data.offset = .03; num.data.bevel_depth = .012
num.data.materials.clear(); num.data.materials.append(mat('NumR', '#ff4a1c', floor=.55, rough=.4, spec=.4))
bpy.context.view_layer.update()
nf = LP.number('N97f', '97', 1.13, (0, .0885, .39), glow('NumF', '#fff1cf', 1.25), big, (rad(90), 0, math.pi)); nf.data.offset = .014
eyes97 = [eyeball(f'NE{i}', .078, big, (x, .10, z), iris='#d8301f', lid='#ff4a1c') for i, (x, z) in enumerate([(.33, .555)])]
for e in eyes97: e['root'].rotation_euler = (0, 0, math.pi)
dust = [ball(f'Du{i}', .05 + .02 * (i % 3), (0, 0, 0), mat('Dust', '#e9d6b0', floor=.2), ico=True) for i in range(14)]
ring = bpy.data.objects['ConRing']; ringi = bpy.data.objects['ConRingI']
strings = [cyl(f'Slime{i}', .006, .004, 1, (0, 0, 0), mat('Slime', '#f0a9a0', rough=.15, spec=.7, floor=.15), 5, base=True) for i in range(5)]

bpy.context.view_layer.update(); bb = [num.matrix_local @ V(c_) for c_ in num.bound_box]; dz = -min(b_.z for b_ in bb); num.location.z += dz; nf.location.z += dz; print('97 box', [min(b_[i] for b_ in bb) for i in (0, 2)], [max(b_[i] for b_ in bb) for i in (0, 2)], dz)
for e in eyes97: e['root'].location.z += dz
hideA = [o for o in bpy.data.objects if o.name.startswith(('Pizza', 'Can', 'TabTop', 'TabLeg'))]
for o in hideA:
    for f_, h_ in ((1, True), (CUT, False)): o.hide_render = h_; o.keyframe_insert('hide_render', frame=f_)
G = 9.8 / 144 * 1.25                                 # gravity per key frame squared
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 5.2); A = f < CUT
    # ---- A: TV
    pre = ease(f, HIT - 5, HIT - 1); h = f - HIT; ring_ = math.exp(-h * .42) * math.cos(h * 1.9) if h >= 0 else 0
    sq = 1 - .22 * ring_ + .05 * pre * (h < 0) + .012 * math.sin(f * 1.1) * (h < -5)
    tv.scale = (1 / math.sqrt(sq), 1, sq); tv.rotation_euler = (rad(-5 * ring_), rad(3.5 * ring_ + .8 * math.sin(f * .7)), 0); k_(tv, f, 'scale', 'rotation_euler')
    fall = 0 if h >= 0 else 1.6 * (1 - max(0, (h + 5) / 5) ** 2); big.location = (.07, -1.86, .865 - (.10 * ring_ + .035 if h >= 0 else 0) + fall); q = 1 - .30 * ring_ if h >= 0 else 1.18
    big.scale = (1 / math.sqrt(q), 1, q); big.rotation_euler = (0, rad(-4 - 3 * ring_ * (h >= 0)), 0); k_(big, f, 'location', 'scale', 'rotation_euler')
    for o in (num, nf): o.hide_render = f < HIT - 5; k_(o, f, 'hide_render')
    for e in eyes97:
        lid = -60 if h > 1 else 40; lid = 50 if h in (5,) else lid; e['lid'].rotation_euler = (rad(lid), 0, 0); k_(e['lid'], f, 'rotation_euler')
        e['eye'].rotation_euler = (rad(-4), 0, rad(-26 if h < 4 else 0 if h < 6 else 6)); k_(e['eye'], f, 'rotation_euler')
        for ch in e['root'].children_recursive: ch.hide_render = f < HIT - 5; k_(ch, f, 'hide_render')
    for i, b in enumerate(hv):
        x = (i - 4) / 4; sag = (.075 + .05 * ring_) * (1 - x * x) if h >= 0 else 0; b.location.z = -sag; b.rotation_euler = (0, rad(-28 * x * (sag > 0) * (1 + ring_) * .8), 0); k_(b, f, 'location', 'rotation_euler')
    fill.scale = (1, 1, 1 + .3 * wob); k_(fill, f, 'scale')
    for o, a, b in cnt: o.hide_render = not a <= f < b; g_ = f - a; o.scale = (1.35 - .35 * min(1, g_ / 1.5),) * 3; k_(o, f, 'hide_render', 'scale')
    sp.rotation_euler = (0, rad(24 * f), 0); k_(sp, f, 'rotation_euler'); up = ease(f, HIT - 7, HIT - 4)
    lk = (0, 0) if f < 4 else (-30, -6) if f < 8 else (30, -10) if f < 12 else (0, -20) if f < 15 else (0, 42 * up)
    ey['eye'].rotation_euler = (rad(-lk[1]), 0, rad(lk[0])); ey['lid'].rotation_euler = (rad(60 if f in (7, 11) else -10 - 60 * up), 0, 0); k_(ey['eye'], f, 'rotation_euler'); k_(ey['lid'], f, 'rotation_euler')
    ey['root'].scale = (1.05, 1, 1) if h < 0 else (1.5, 1, .12); k_(ey['root'], f, 'scale')
    for i, o in enumerate(dust):
        a = i * 2.4; u = max(0, h) / 6; r = 1 - (1 - min(1, u)) ** 2; sx = (-1) ** i; o.location = (sx * (.35 + .55 * r + .05 * (i % 4)), -1.72 + .25 * r * abs(math.sin(a)), .85 + .30 * r * (i % 5) / 4 - .02 * i * u)
        o.scale = (max(.001, math.sin(math.pi * min(1, .15 + .85 * u))) * 1.0,) * 3 if h >= 0 else (.001,) * 3; o.rotation_euler = (a + f * .3, a, 0); k_(o, f, 'location', 'scale', 'rotation_euler')
    es = 1 + (.5 * math.exp(-max(0, h) * .3) if h >= 0 else 0) + .06 * wob; ring.scale = (es, es, 1); k_(ring, f, 'scale')
    # ---- B: Dave
    u = f - CUT; sl = ease(f, 32, 33.5) * .035 + ease(f, 36, 42.5) * .165; go = ease(f, 41, 49); let = 44
    jerk = math.exp(-abs(f - 32.8) * 1.1); wilt = go * (1 + .10 * math.exp(-max(0, f - 49) * .5) * math.cos((f - 49) * 1.5)) if f > 41 else 0
    d.pose(lean=1 + 9 * wilt, side=3 * wilt, legs={}); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
    hp = V(lerp((.0, 1.06, 1.68 + .02 * wob + .03 * jerk), (.14, .80, 1.25), wilt)) + V((0, -.06, .13)) * math.sin(math.pi * wilt); hr = eul(4 * jerk + 27 * wilt - 6 * (1 - wilt), 5 - 3 * jerk + 20 * wilt + 1.2 * wob, -2 + 5 * wilt)
    nk.to(f, hp, hr, .22 + .28 * wilt, .16 + .14 * wilt)
    p.location = (0, .70, .77 - .03 * wilt); p.rotation_euler = (rad(30), rad(2 * wob), 0); k_(p, f, 'location', 'rotation_euler'); d.reach('L', (.11, .77, .73 - .03 * wilt)); d.reach('R', (-.11, .77, .73 - .03 * wilt))
    bl = f in (47, 48); look = (0, .0) if f < 32 else (0, -.75) if f < 46 else (0, .05)
    d.expr('frown' if f > 36 else 'line', .02 if f < 33 else .1 if f < 42 else 1 if bl else .42, .5 if f < 33 else 1.0, look, .9 if f < 42 else .3); d.key(f)
    # the grin
    roll = 13 * ease(f, 31.4, 32.6) - 24 * ease(f, 34.4, 36) + 9 * ease(f, 38, 42) + 2 * math.sin(f * 1.7) * (32 < f < 44)
    if f <= let: grin.stick(f, sl + .03 * ease(f, 42.5, 44), roll, .012 * ease(f, 40, 43)); P0 = grin.p.location.copy(); E0 = [math.degrees(x) for x in grin.p.rotation_euler]
    else:
        u = f - let; land = V((.0, .50, .865)); n = math.sqrt(2 * (P0.z - land.z) / G); q = min(1, u / n); b = (u - n)
        z = P0.z - .5 * G * u * u if u < n else land.z + max(0, .075 * math.sin(math.pi * b / 3.2)) * (b < 3.2)
        grin.free(f, (P0.x + (land.x - P0.x) * q, P0.y + (land.y - P0.y) * q, z), (E0[0] * (1 - q) - 14 * q + 5 * math.sin(b * 2.6) * (b > 3), E0[1] * (1 - q) - 7 * q + 4 * math.sin(f * 2.2) * (b > 3), 0))
    bpy.context.view_layer.update(); H = d.head.matrix_world; Gm = grin.p.matrix_world
    for i, o in enumerate(strings):
        x = (-.115, -.06, .0, .07, .12)[i]; a = H @ (d.surf(x / d.head_r * 52, -26 + abs(x) * 60)[0]); b = Gm @ V((x * .95, .01 + abs(x) * .45, .02 + abs(x) * .25)); v = b - a; snapf = let + (2, 3, 1, 3, 1)[i]
        o.hide_render = not (34 <= f <= snapf) or A; o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); th = max(.3, 1.2 - v.length * 1.6); o.scale = (th, th, max(.01, v.length)); k_(o, f, 'hide_render', 'location', 'rotation_euler', 'scale')
    cb = ease(f, 45, 47); c.place((.66, 1.12, .5), -14); c.pose(lid=.55 - .3 * cb, turn=-26, nod=10 * cb, look=(-.6, -.5 * cb), tail=26 + 14 * math.sin(t * 4)); c.key(f)
gaze(1, 'open'); gaze(HIT - 4, 'up'); gaze(HIT, 'wide'); gaze(CUT, 'open'); gaze(33, 'wide')
eul = {}      # angles of the key before: no camera flip on half frames
camA = camera((.0, .25, 1.25), (0, -2, 1.12), 25, (0, -1.9, 1.1), 5.6); camB = camera((.05, -.5, 1.4), (0, 1.1, 1.4), 24, (0, 1, 1.5), 4.0)
for f in range(1, CUT + 1):
    u = (f - 1) / CUT; h = f - HIT; sh = math.exp(-h * .6) * math.cos(h * 2.6) if h >= 0 else 0
    loc = V((.24 - .20 * ease(u), -.12 + .12 * ease(f, HIT - 7, HIT) + .08 * sh, 1.0 + .05 * u))
    camA.location = loc; T.aim(camA, V((0.0, -2, lerp(1.02, 1.12, ease(f, HIT - 7, HIT)) + .04 * sh))); camA.rotation_euler = (camA.rotation_euler.to_matrix() @ Matrix.Rotation(rad(-8 + 13 * ease(u) + 2 * sh), 3, 'Z')).to_euler('XYZ', eul.get('A', camA.rotation_euler)); eul['A'] = camA.rotation_euler.copy(); k_(camA, f, 'location', 'rotation_euler')
for f in range(CUT, F + 3):
    u = (f - CUT) / (F - CUT); q = ease(f, 41, 49); camB.location = lerp((.10, -.02, 1.55), (.02, -.62, 1.22), ease(f, 38, 47)); look = lerp((0, 1.0, 1.72 - .03 * u), (.085, .9, 1.30), ease(f, 39, 48)); T.aim(camB, V(look))
    camB.rotation_euler = (camB.rotation_euler.to_matrix() @ Matrix.Rotation(rad(6 - 11 * u), 3, 'Z')).to_euler('XYZ', eul.get('B', camB.rotation_euler)); eul['B'] = camB.rotation_euler.copy(); k_(camB, f, 'location', 'rotation_euler'); camB.data.dof.focus_distance = lerp(.95, 1.3, ease(f, 38, 47)); camB.data.dof.keyframe_insert('focus_distance', frame=f)
cuts((1, camA), (CUT, camB))
W.run(__file__, F, (HIT + 3, 41, F - 2))
