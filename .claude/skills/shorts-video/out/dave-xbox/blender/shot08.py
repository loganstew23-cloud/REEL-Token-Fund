"""SHOT 08 (23.72-28.70 s): "So he guts the TV remote, the wall clock, and a singing fucking fish for batteries."
usage: /opt/bpy/bin/python shot08.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q3 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
C1, C2 = 20, 30                                          # cuts: remote | clock 25.3 | fish 26.15
GUT, REM = round(at(24.2)), round(at(24.92)); RIP = round(at(25.56)); IN, OUT = round(at(27.0)), round(at(27.9))

R = room(hide=('tv',), eyes=('open', 'wide', 'left', 'right', 'down', 'half', 'shut')); L = dusk(); hide_tv(); piz = table_top(); clock_scar()
d = dave(); turf, tey, worm = turf_hat(d); cat = Cat(); key_l = LP.area('Key', (0, -1, 2), (0, 1, 1), 20, (1, .62, .42), .6); cool = LP.area('Cool', (0, -1, 2), (0, 1, 1), 10, (.35, .95, .85), .5)
def lamp(o, f, loc, look, e): o.location = loc; T.aim(o, V(look)); o.data.energy = e; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.data.keyframe_insert('energy', frame=f)
# ---- props of cut 1
cr = crab_remote(); bats = [battery(f'Ba{i}') for i in range(2)]; CW = ['#ff3b30', '#ffd21f', '#3aa0ff', '#3ddc5c', '#ff4fb0']
wires = [rod(f'Wi{i}', .0042, mat('Wi' + c, c, rough=.4)) for i, c in enumerate(CW)]; crumbs = [ball(f'Cru{i}', .016, (0, 0, 0), mat('Meat', '#f08a84'), ico=True) for i in range(9)]
# ---- props of cut 2
ck = R['clock']; blood = mat('ClkBlood', '#a01220', rough=.15, spec=.7); gears = [gear(f'Ge{i}', [.055, .035, .075, .045][i % 4], [8, 7, 10, 8][i % 4], mat('Copper', '#e0803a', rough=.3, metal=.4) if i % 3 == 0 else None) for i in range(16)]
springs = [spring(f'Sp{i}', .024, 8, .0055) for i in range(3)]; loose = [spring(f'Sl{i}', .025, 5, .006) for i in range(4)]; drops = [ball(f'Dr{i}', .021, (0, 0, 0), blood, scale=(.8, .8, 1.5), seg=6, ring=5) for i in range(18)]; gush = rod('Gush', .022, blood, 7)
crack = empty('Crack', (0, -.040, -.09), ck['root']); ball('CrackB', .085, (0, 0, 0), mat('MouthD', '#3a0c12', floor=.1), crack, (1, .12, .8), 9, 6); ball('CrackT', .045, (0, -.008, -.03), blood, crack, (1.1, .2, .7), 8, 5)
ceye = []
for sx in (1, -1): g_ = empty(f'CkE{sx}', (sx * .075, -.045, .075), ck['root']); ball(f'CkEw{sx}', .042, (0, 0, 0), mat('CkEye', '#ff8a2a', floor=.25), g_, (1, .6, 1.1), 9, 7); ball(f'CkEr{sx}', .049, (0, .006, 0), mat('Ink', '#2a1210'), g_, (1, .5, 1.1), 9, 7); ball(f'CkEp{sx}', .016, (0, -.022, -.008), mat('Ink', '#2a1210'), g_, (1, .5, 1), 7, 5); ceye.append(g_)
# ---- props of cut 3
fd = R['fish']; flid = human_teeth(fd); FT = bpy.data.objects['FTong']; notes = [note(f'No{i}', c) for i, c in enumerate(['#ffd21f', '#ff4fb0', '#19e0ff', '#ff7a2e', '#8dff4a', '#ffd21f', '#ff4fb0', '#8f9ab0'])]; fb = [battery(f'Fb{i}') for i in range(2)]
slime = [rod(f'Sli{i}', .0045, mat('Slime', '#9fe07a', rough=.15, spec=.7), 5) for i in range(3)]
allp = {1: tree(cr['root']) + wires + crumbs + [x for b in bats for x in tree(b)], 2: gears + springs + loose + drops + [gush] + [x for g in gears for x in g.children], 3: [x for n in notes + fb for x in tree(n)] + slime}
for g in gears:
    for x in g.children: allp[2].remove(x) if x in allp[2] else None

T.anim_setup(F)
def vis(objs, f, on):
    for o in objs:
        if o.type != 'EMPTY': o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
for f, on in ((1, 1), (C1, 0)): vis(allp[1], f, on)
def hat(f):
    t = f / 12; K(turf, f, rot=(4 + 5 * math.sin(t * 9), -7 + 5 * math.sin(t * 6), 0))
    for i, j in enumerate(worm): K(j, f, rot=(14 * math.sin(t * 7 - i * .8), 10 + 13 * math.cos(t * 5 - i * .7), 0))
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 6); cat.place((.74, 1.16, .5) if f < C1 else (-1.2, .2, 0), -12); cat.pose(lid=.25, turn=-30, nod=4, look=(-.5, 0), tail=26 + 16 * math.sin(t * 5)); hat(f)
    # ============================================================ 1: the remote, opened like a crab
    if f < C1:
        pull = ease(f, 1, GUT - 1) * (1 - ease(f, GUT - 1, GUT + 1)); op = back((f - GUT + .6) / 3.0); dead = ease(f, REM + .5, REM + 3); sh = math.sin(f * 2.9) * (.010 + .012 * pull) * (1 - dead)
        root = V((.0 + sh, .34, 1.02 + .02 * pull - .02 * op * (1 - dead) - .02 * dead)); K(cr['root'], f, root, (24 - 4 * dead, 4 * sh * 40, 5 * math.sin(f * 1.7) * (1 - dead)), 1.2)
        crab_pose(cr, f, 9 * pull + 104 * op, 1 - dead, dead)
        d.pose(lean=26 + 6 * pull - 5 * op, nod=0 - 6 * op + 8 * dead, turn=5 * sh * 60 * (1 - dead) * .4, tilt=-7 + 14 * op); d.stretch(.02 + .02 * op); d.sit((0, 1.16), seat=.5, feet=.42, spread=.24)
        bpy.context.view_layer.update(); M = cr['root'].matrix_world; ML = cr['lid'].matrix_world
        d.reach('L', M @ V((.215, .015, -.01)), pole=(1, .3, -.5)); d.reach('R', (M @ V((-.215, .015, -.01))).lerp(ML @ V((-.19, -.09, .05)), op if op < 1 else 1), pole=(-1, .3, -.3))
        d.expr('grit' if f < GUT else 'teeth', .22 * (1 - op) if f not in (REM + 1,) else 1, -.9 + .2 * op, (0, -.55), .2 + .5 * op)
        for i, w in enumerate(wires):
            x = -.13 + .065 * i; a = M @ V((x, .02, .022)); b = ML @ V((x + .02 * math.sin(i * 2), -.085 + .02 * (i % 2), -.004)); span(w, f, a, b)
        for i, b in enumerate(bats):
            f0 = GUT + .5 + 1.2 * i; p0 = root + V((-.05 + .12 * i, -.02, .04)); q = max(0, (f - f0) / 12)
            if f < f0: K(b, f, M @ V((-.10 + .11 * i, .0, .030)), (24, 90, 0), 1.5)
            else: v = V(((-.16, .30)[i], (-.95, -.55)[i], (2.0, 2.25)[i])); K(b, f, p0 + v * q + V((0, 0, -3.4 * q * q)), (24 - 700 * q, 90 + 420 * q, 60 * q), 1.5)
        for i, c in enumerate(crumbs): throw(c, f, GUT, root + V((.03 * (i - 4), -.02, .04)), (.22 * (i - 4) * .5, -.35 - .1 * (i % 3), 1.1 + .25 * (i % 4)), g=6)
        lamp(key_l, f, (-.75, -.55, 1.75), (0, .5, 1.0), 13); lamp(cool, f, (.9, -.2, .8), (0, .6, 1.0), 6)
    else:
        for o in crumbs: K(o, f, hide=True)
    # ============================================================ 2: the clock
    if C1 <= f < C2:
        u = f - RIP; st = ease(f, C1 - 2, RIP); off = back((u + .6) / 3.2, 1.2) if u > -.6 else 0; tug = .012 * math.sin(f * 2.6)
        pos = CLOCK + V((tug, -.05 * st, tug)); goal = V((1.36, .98, 1.93)); pos = pos.lerp(goal, off) + V((.012, 0, .012)) * math.sin(f * 2.1) * off
        K(ck['root'], f, pos, (-10 * off, 8 * tug * 40 + 10 * off * math.sin(f * 1.4), 22 * off)); K(ck['h'], f, rot=(0, 200 + 47 * (f - C1) ** 1.3, 0)); K(ck['m'], f, rot=(0, 240 - 95 * (f - C1), 0))
        K(crack, f, sc=max(.001, .25 * st + (.95 + .12 * math.sin(f * 2)) * off))
        for g_, sx in zip(ceye, (1, -1)): K(g_, f, rot=(20 * math.sin(f * 2.3), 0, 30 * math.sin(f * 1.7 + 1)), sc=.8 + .55 * off + .1 * math.sin(f * 3 + sx))
        d.pose(lean=12 + 8 * st - 22 * off, side=0, nod=2 - 6 * off, turn=-34 - 8 * off, tilt=-6 - 8 * off); d.stretch(.02 + .05 * off); d.place((.78 - .04 * off, 1.32 - .10 * off, .49), 82 - 10 * off); d.hips.location.z = .46
        bpy.context.view_layer.update(); M = d.root.matrix_world
        for sd, sx in (('L', 1), ('R', -1)): d.step(sd, M @ V((sx * .15, .02, .07)))
        bpy.context.view_layer.update(); M = ck['root'].matrix_world; d.reach('L', M @ V((-.12, -.01, .215 - .02)), pole=(-.3, .3, 1)); d.reach('R', M @ V((-.17, -.035, -.17)), pole=(-.2, -.6, -1))
        d.expr('grit' if u < 0 else 'teeth', .12 if u < 0 else .02, -1 + .2 * off, (.25, -.15), .3 + .5 * off)
        bpy.context.view_layer.update(); M = ck['root'].matrix_world; mouth = M @ V((0, -.06, -.10)); hole = V((CLOCK.x, 1.985, CLOCK.z))
        for i, o in enumerate(springs): span(o, f, hole + V((.05 * (i - 1), 0, .04 * (i % 2))), M @ V((.07 * (i - 1), .03, .05 * (i % 2) - .02)))
        ln = min(1, max(0, (u + .2) / 3)); span(gush, f, mouth, mouth + V((.02 * math.sin(f), -.06, -.95 * ln - .01)))
        for i, g_ in enumerate(gears): f0 = RIP - .3 + .42 * i; throw(g_, f, f0, mouth, (.75 * math.sin(i * 2.4), -.55 - .45 * abs(math.cos(i * 1.7)), .55 + .7 * (i % 3) / 2), (320 + 40 * i, 260, 90 * i), 5.5, size=1.0)
        for i, o in enumerate(loose): throw(o, f, RIP + 1.2 * i, mouth, (.5 * math.cos(i * 2), -.7, .8), (400, 220, 0), 5.0, size=.16)
        for i, o in enumerate(drops): throw(o, f, RIP - 1 + .5 * i, mouth, (.6 * math.sin(i * 1.9), -.25 - .3 * (i % 2), .35 * (i % 3)), (0, 0, 0), 7)
        lamp(key_l, f, (2.05, -.1, 2.35), (1.1, 1.3, 2.05), 15); lamp(cool, f, (.3, .2, 1.5), (1.2, 1.4, 2.0), 8)
    else:
        for o in gears + drops + loose + springs + [gush]: K(o, f, hide=True)
        K(ck['root'], f, CLOCK if f < C1 else V((1.4, .3, -1)))
    # ============================================================ 3: the fish
    if f >= C2:
        beat = (f - C2) / 12; ph = 2 * math.pi * 2.5 * beat if f < IN else 2 * math.pi * (2.5 * (IN - C2) / 12 + (2.5 * (f - IN) - 1.05 * (f - IN) ** 2 / (OUT - IN)) / 12); sing = 1 - ease(f, IN + 1, OUT + 1) * .55; die = ease(f, OUT, OUT + 5); sing *= 1 - die
        cur = back((f - C2 + 2) / 3) * (1 - .0 * die); jw = (8 + 46 * abs(math.sin(ph / 2 * 1.0))) * sing + (30 if IN + 1 < f < OUT else 0) * .45 + 56 * die
        K(fd['head'], f, rot=(10 * math.sin(ph / 2) * sing, -26 * die + 5 * math.sin(ph) * sing + 5 * die * math.sin(f * 2) * (1 - ease(f, OUT + 4, F)), (66 + 12 * math.sin(ph / 2) * sing) * cur - 14 * die))
        K(fd['tail'], f, rot=(0, 26 * die, -(34 + 26 * math.sin(ph / 2)) * sing * cur - 6 * die)); K(fd['jaw'], f, rot=(0, -jw, 0)); K(fd['mid'], f, (0, -.1, .012 * math.sin(ph) * sing - .01 * die)); K(fd['root'], f, V((.82, 1.95, 2.10)), (0, 3 * math.sin(ph / 2) * sing + 7 * die, 0), 1.75); [(K(o, f, sc=1.35 + .15 * math.sin(ph) * sing), K(o.children[-1], f, sc=max(.001, 1.0 * ease(f, OUT + 1, OUT + 4)))) for o in flid]
        reach_ = ease(f, IN - 4, IN + 1); out = back((f - OUT + 1) / 3) if f > OUT - 1 else 0; dig = .02 * math.sin(f * 2.7) * reach_ * (1 - (1 if out > 0 else 0)); tug = ease(f, IN + 3, OUT - 1) * (1 - min(1, out))
        d.pose(lean=12 + 3 * reach_ * (1 - out) - 6 * tug - 4 * out, nod=2 + 2 * wob + 8 * out, turn=-40 - 6 * math.sin(f * 2.7) * reach_ * (1 - out) - 20 * out, tilt=-8 - 10 * tug - 8 * out + 2 * wob); d.stretch(.0 + .06 * out); d.place((-.08 + .05 * out, 1.40, .49), 74); d.hips.location.z = .42
        bpy.context.view_layer.update(); M = d.root.matrix_world
        for sd, sx in (('L', 1), ('R', -1)): d.step(sd, M @ V((sx * .15, .02, .07)))
        bpy.context.view_layer.update(); H = fd['head'].matrix_world; mth = H @ V((-.27, 0, -.06)); mth0 = V((.50, 1.42, 2.02)); deep = H @ V((-.17, 0, -.06)); wait = V((.26, 1.0, 1.50)); show = V((.35, 1.02, 1.78))
        tgt = wait.lerp(mth, min(1, reach_ * 1.6)).lerp(deep, max(0, reach_ * 1.6 - 1) / .6 if reach_ > .625 else 0) + V((dig, dig, 0)); tgt = tgt.lerp(show, out); ar = 1 + .34 * reach_ * (1 - min(1, out)); K(d.arm['R'][0], f, sc=ar); S0 = d.arm['R'][0].matrix_world.translation.copy(); d.reach('R', S0 + (tgt - S0) / ar, pole=(-.3, -.6, -1)); d.reach('L', (.26, 1.80, 1.90), pole=(-.5, .2, -1))
        d.expr('line' if f < IN - 3 else 'grit' if f < OUT else 'teeth', .42 if f < IN - 3 else .15 if f < OUT else (1 if f == OUT + 5 else .12), -.2 if f < IN - 3 else -1 if f < OUT else .1, (.75, .0) if f < OUT else (.15, -.25), .1 + .6 * out)
        bpy.context.view_layer.update(); fist = d.arm['R'][2].matrix_world @ V((0, 0, -.06)); K(FT, f, (-.045 - .07 * die, 0, .018 + .008 * die), (0, -14 * die, 0), 1 + .35 * die)
        for i, b in enumerate(fb):
            if f < OUT - 1: K(b, f, deep, (0, 0, 0), 1.25); vis(tree(b), f, False)
            else: vis(tree(b), f, True); K(b, f, fist + V((-.026 + .040 * i, -.045, -.055)), (12, -10 + 20 * i, 0), 1.7)
        for i, o in enumerate(slime): q = min(1, max(0, (f - OUT - i) / 4)); a = fist + V((.02 * (i - 1), 0, .05)); span(o, f, a, H @ V((-.16, 0, -.06)) + V((.02 * (i - 1), 0, -.02 - .03 * i)), hide=not (OUT - 1 <= f < OUT + 3 + i))
        for i, n in enumerate(notes):
            f0 = C2 + [-1, 2, 5, 8, 11, 15, 18, 21][i]; q = (f - f0) / 12; ln = [.7, .7, .7, .7, .8, 1.0, .45, 9][i]
            if q < 0 or q > ln: K(n, f, mth, sc=.001); vis(tree(n), f, False)
            else:
                vis(tree(n), f, True); a = -.9 + 1.7 * ((i * .37) % 1); up = .55 * q if i < 6 else (.35 * q - .5 * q * q if i == 6 else .14 * q - 2.6 * max(0, q - .18) ** 2)
                K(n, f, mth0 + V((a * .42 * q + .05 * math.sin(q * 9), -.38 * q * (1 if i < 7 else .6), up)), (0, 18 * math.sin(q * 9 + i) + (150 * max(0, q - .2) if i == 7 else 0), 0), 1.0 * min(1, .3 + q * 6) * (1 if q < ln - .1 else .5))
        lamp(key_l, f, (-.1, -.2, 2.4), (.35, 1.6, 2.05), 18); lamp(cool, f, (1.2, .5, 1.6), (.35, 1.7, 2.1), 9); cat.place((1.0, .2, 0), 160)
    else:
        for o in allp[3]:
            if o.type != 'EMPTY': K(o, f, hide=True)
        beat = f / 12 * 9; K(fd['jaw'], f, rot=(0, -5, 0)); K(fd['head'], f, rot=(0, 0, 0)); K(fd['tail'], f, rot=(0, 0, 0)); K(fd['mid'], f, (0, -.1, 0)); K(fd['root'], f, FISH, (0, 0, 0), 1); [(K(o, f, sc=.95), K(o.children[-1], f, sc=.001)) for o in flid]
    d.key(f); cat.key(f)
gaze(1, 'open'); gaze(GUT, 'wide'); gaze(C1, 'right'); gaze(RIP, 'wide'); gaze(C2, 'left'); gaze(C2 + 5, 'right'); gaze(C2 + 9, 'open'); gaze(OUT, 'wide'); gaze(OUT + 4, 'half'); gaze(OUT + 6, 'down')
# ---- cameras
A = camera((.06, -.36, 1.22), (0, .6, 1.08), 23, (0, .42, .95), 4.0); B = camera((2.0, .0, 1.95), (1.15, 1.4, 2.1), 23, (1.3, 1.1, 2.0), 4.0); D_ = camera((.2, .5, 2.0), (.3, 1.7, 2.1), 23, (.3, 1.6, 2.1), 4.0)
seg = lambda f0, f1: (lambda u: ease(max(0, min(1, (1 + u * F - f0) / (f1 - f0)))))
q1, q2, q3 = seg(1, C1), seg(C1, C2), seg(C2, F)
cam_path(A, F, lambda u: (lerp((.10, -.56, 1.34), (.02, -.46, 1.42), q1(u)), lerp((0, .6, 1.20), (0, .6, 1.27), q1(u)), 7 - 4 * q1(u)))
cam_path(B, F, lambda u: (lerp((1.92, -.10, 1.98), (1.82, -.22, 1.92), q2(u)), lerp((1.06, 1.5, 2.02), (1.03, 1.3, 1.86), q2(u)), -8 + 5 * q2(u)))
cam_path(D_, F, lambda u: (lerp((.54, .10, 1.98), (.44, .04, 2.03), q3(u)), lerp((.43, 1.6, 2.02), (.36, 1.6, 2.00), q3(u)), 5 + 4 * q3(u)))
cuts((1, A), (C1, B), (C2, D_))
W.run(__file__, F, (GUT + 2, RIP + 3, OUT + 3))
