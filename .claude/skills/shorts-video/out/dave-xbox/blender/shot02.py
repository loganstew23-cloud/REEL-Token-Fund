"""SHOT 02 (3.56-7.78 s): "Work's done, pizza's hot, couch is fucking perfect."  Three cuts: worm tie + badge -> toothed bin / pizza eyes + ghosts / couch swallows Dave.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q1 as K
from kit_q1 import kf, show, fam, Curve
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__); CB, CC = 14, 26

# ---- set
R = room(hide=('tv',), eyes=('open', 'wide', 'left', 'right', 'half')); L = lights('evening'); K.hide_tv()
d = dave(); c = Cat(); z, _ = K.table_set(); T.anim_setup(F)
PZ = V((-.2, -.06, .48)); camB_loc = (-.16, -.60, .98)
bn = K.Bin((.86, -.16, 0), 8); tie, bad = K.tie(), K.badge(); gh = [K.ghost(i, h) for i, h in enumerate((.17, .14, .16, .13, .17, .13))]; pe = K.PepEyes(z, camB_loc)
lips = K.Lips(); cu = K.CushEyes()
steam = LP.point('Steam', (-.2, -.12, .78), 0, (.55, .9, 1), .08); hot = LP.point('Hot', (.18, -.42, .85), 0, (1, .72, .4), .06); bk = LP.area('BinKey', (1.35, -1.3, 1.25), (.75, -.1, .4), 9, (.75, .95, 1), .4)
fk = LP.area('FaceK', (.55, -.35, 1.75), (0, 1.1, .95), 0, (1, .86, .62), .5); own = {k: [] for k in 'abc'}

# ---- cut a paths: along the table top, over the edge, down the throat
tp = Curve([(-.35, -.17, .445), (0, -.19, .445), (.3, -.185, .445), (.52, -.17, .447), (.64, -.165, .470), (.75, -.16, .465), (.835, -.16, .385), (.85, -.16, .25), (.85, -.16, .1)])
bp = Curve([(-.3, -.20, .442), (.2, -.19, .442), (.58, -.17, .442)])
def tie_path(head, t):
    def p(q):
        u = head - .665 + q; v = tp.at(u).copy(); on = 1 - ease(v.x, .45, .66); v.z += on * .055 * max(0, math.sin(u * 24 - t * 9)) + .006; v.y += .018 * math.sin(u * 17 - t * 7) * on; return v
    return p
def badge_path(f):
    if f <= 8:
        x = .02 + .43 * ease(f, 0, 8); h = .055 * abs(math.sin(f * 1.35)); w = .19 - h * .5            # inchworm hump
        return lambda q: V((x + q / .19 * w, -.19, .445 + h * math.sin(math.pi * max(0, min(1, q / .19)))))
    u = ease(f, 8, 11); a = rad(lerp(35, -88, u)); c0 = V((lerp(.60, .86, u), -.165, .47 + .24 * math.sin(math.pi * min(1, u * 1.0) * .8) - .42 * u * u)); dr = V((math.cos(a), 0, math.sin(a)))
    return lambda q: c0 + dr * (q - .1) + V((0, 0, .012 * math.sin(q * 30)))

# ---- acting
LEGS = [j for sd in 'LR' for j in d.leg[sd]]; quat = {j: [] for j in LEGS}      # legs turn by quaternion: euler angles flip on half frames
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 6)
    if f < CB:                                                                # a: he waves his job goodbye
        cat_loc = (.80, 1.24, .5)
        d.pose(lean=71, nod=-50, turn=34, tilt=12 + 3 * wob); d.stretch(.04); d.sit((.17, 1.02), seat=.5, feet=.42, spread=.2)
        d.reach('L', (.70 + .05 * math.sin(t * 17), .50, 1.02), (1, .4, -.6)); d.reach('R', (-.09, .58, .52)); d.expr('teeth', .3, .5, (.4, -.9), .5)
        c.place(cat_loc, 6); c.pose(lid=.35, turn=4, nod=14, look=(.2, -.7), tail=20 + 10 * wob)
    elif f < CC:                                                              # b: leans in from behind and sniffs
        u = ease(f, CB, CC - 3); c.place((.72, 1.14, .5), -12); c.pose(lid=.45, turn=-20, look=(-.6, -.5), tail=28)
        d.pose(lean=76 + 3 * u, nod=-62 - 6 * u, tilt=-6 + 8 * u + 2 * wob, turn=0); d.stretch(0); d.sit((-.18, 1.12), seat=.5, feet=.34, spread=.24)
        d.reach('L', (.16, .60, .52)); d.reach('R', (-.52, .60, .52)); d.expr('teeth', .28 + .3 * u, .6, (0, -.8 + .3 * u), .6)
    else:                                                                     # c: three gulps on couch / fucking / perfect
        g1, g2, g3 = (K.pop(f, at(q), at(q) + 3) for q in (5.76, 6.48, 7.0)); g3 = K.pop(f, at(7.0) - 1, at(7.0) + 2)
        hz = .60 - .24 * g1 - .16 * g2 - .42 * g3 + .010 * math.sin(t * 9); done = f >= at(7.0) + 1
        d.pose(lean=-6 + 4 * g3, nod=4 - 14 * g2 + 4 * g3, turn=5 * math.sin(t * 5) * g2, tilt=8 * math.sin(t * 4.2) * min(1, g2 + .3)); d.stretch(.03 * (1 - g3))
        d.place((0, 1.18, 0), 0); d.hips.location.z = hz; bpy.context.view_layer.update()
        k = math.sin(t * 21) * .05 * (1 - min(1, g3))
        for sd, sg in (('L', 1), ('R', -1)):
            a = V((sg * .2, .74, .07)); b = V((sg * .27, .56, .80 + sg * k)); e = V((sg * .30, .74, 1.02 + sg * k)); h = V((sg * .10, 1.05, .35))
            q = a.lerp(b, min(1.05, g1)).lerp(e, min(1, g2)).lerp(h, min(1, g3)); d.step(sd, q, V((sg * .35, -1, .7)) if g1 > .1 else None, toe=-60 * min(1, g1))
        hu = min(1, g1); d.reach('L', V((.32, .82, .86)).lerp(V((.46, .95, 1.22 + k)), hu).lerp(V((.20, 1.02, .50)), min(1, g3))); d.reach('R', V((-.32, .82, .86)).lerp(V((-.46, .95, 1.22 - k)), hu).lerp(V((-.20, 1.02, .50)), min(1, g3)))
        roll = max(0, f - at(6.9)); an = roll * 1.15
        if f < at(6.3): d.expr('open' if f < at(6.1) else 'smile', .1, .9, (0, -.6), .9)
        elif roll <= 0: d.expr('teeth', .3, .7, (0, .3), .7)
        else: d.expr('teeth', .34 + .12 * math.sin(t * 8), .9, (.75 * math.sin(an), .35 + .75 * math.cos(an)) if roll < 5.5 else (0, 1.15), .9)
        c.place((.76, 1.16, .5), -22); c.pose(lean=-4 * min(1, g1), lid=.45 - .45 * min(1, g1) + .25 * min(1, g3), turn=-30 - 6 * wob, nod=6 * min(1, g3), look=(-.8, -.2), tail=24 + 8 * wob, squash=1 + .12 * (g1 * (1 - min(1, g1)) + .5 * math.sin(t * 9) * (1 - min(1, g3)) * .2))
    if f >= CC:
        gulp = sum(math.exp(-((f - at(q)) / 1.5) ** 2) for q in (5.9, 6.58, 7.1)); A = lerp(lerp(.30, .27, min(1, g2)), .115, min(1.08, g3)); B = lerp(lerp(.26, .24, min(1, g2)), .110, min(1.08, g3))
        lips.key(f, min(1.12, g1), (A * (1 + .14 * gulp * (1 - min(1, g3))), B), .6 * gulp + .25 + .3 * min(1, g3), fat=1 + .10 * min(1, g3))
        cu.key(f, .9 - .75 * ease(f, CC, CC + 3) + .30 * min(1, g2) + .40 * min(1, g3), .05 + .25 * min(1, g2) + .60 * min(1, g3), (0, -.7 * (1 - min(1, g3))), 10)
    for j in LEGS:
        q = j.rotation_euler.to_quaternion()
        if quat[j]: q.make_compatible(quat[j][-1][1])
        quat[j].append((f, q))
    d.key(f); c.key(f)
    # a props
    fa = min(f, CB + 1); ta = (fa - 1) / 12; head = lerp(1.16, 1.90, ease(fa, 0, 7.6)); tie.key(f, tie_path(head, ta), (0, 1, 0), 1.25); bad.key(f, badge_path(fa), (0, 1, 0), 1.15)
    sn = ease(fa, 10.2, 11.4); g = sum(math.exp(-((fa - q) / 1.0) ** 2) for q in (4, 7)); bn.key(f, lerp(62 + 9 * math.sin(fa * 1.6), 4, sn) + (5 * math.sin((fa - 11.4) * 3) if fa > 11.4 else 0), 1 + .07 * g - .14 * sn * math.exp(-max(0, fa - 11.4)) + .06 * (fa > 12), .9 + .15 * math.sin(fa * 2) - .85 * sn)
    # b props
    tb = (f - CB) / 12
    for i, gg in enumerate(gh):
        st = (-7, -4, -2, 0, 3, 5)[i]; x0, y0 = ((-.34, .02), (-.06, -.04), (-.37, -.12), (-.02, -.18), (-.16, .10), (-.30, -.02))[i]; q = max(0, f - CB - st); ri = .026 * q; ph = i * 1.7; gr = min(1, .15 + q / 4)
        zz = .475 + ri; sx = (x0 + .2) * .5 * min(1, q / 8)
        gg.key(f, (lambda q0: V((x0 + sx + .020 * math.sin(q0 * 22 - f * .9 + ph) * (1.3 - q0 * 3), y0, zz + q0 * gr - .05 * (1 - gr)))), (-1, 0, 0), max(.02, gr))
    for i in range(16):
        o = ease(f, at(5.0) + (i * 7 % 16) * .16, at(5.0) + (i * 7 % 16) * .16 + 1.5); o = o * (1.12 if f < at(5.3) else 1); bl = 1 if i in (3, 9) and f == 24 else 0
        sac = (.55, -.2) if f < at(5.22) and i % 2 else (-.55, .1) if f < at(5.22) else (0, .05); pe.key(f, i, .25 * o if bl else o, sac)
    for lt, e in ((steam, 1.6 if CB <= f < CC else 0), (hot, 5 if CB <= f < CC else 0), (bk, 9 if f < CB else 0), (fk, 16 if f >= CC else 0)): lt.data.energy = e; lt.data.keyframe_insert('energy', frame=f)
for j, ks in quat.items():
    j.rotation_mode = 'QUATERNION'
    for f, q in ks: j.rotation_quaternion = q; j.keyframe_insert('rotation_quaternion', frame=f)
    for (f0, a), (f1, b) in zip(ks, ks[1:]):
        if f0 >= CC and a.rotation_difference(b).angle > 1: print('TURN', j.name, f0, round(math.degrees(a.rotation_difference(b).angle)))
objs = dict(a=[tie.done(), bad.done()] + fam(bn.root), b=[g.done() for g in gh], c=[lips.done()] + [o for e in cu.e for o in fam(e[0])])
for f in (1, CB, CC):
    now = 'a' if f < CB else 'b' if f < CC else 'c'
    for k, l in objs.items(): show(l, f, k == now)
legs = [o for sd in 'LR' for j in (d.leg[sd][0], d.arm[sd][0]) for o in fam(j) if o.type == 'MESH']; show([tie.o], 9, False); show([bad.o], 12, False); show(legs, 1, True); show(legs, int(at(7.0)), False)
gaze(1, 'right'); gaze(CB, 'open'); gaze(int(at(5.08)), 'wide'); gaze(CC, 'open'); gaze(int(at(6.5)), 'wide'); gaze(int(at(7.0)) + 2, 'half')

# ---- cameras
def keycam(cam, a, b, path, foc):
    for f in range(a, b + 1):
        loc, look, roll = path((f - a) / (b - a)); cam.location = V(loc); T.aim(cam, V(look)); e = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler('XYZ', cam.rotation_euler)
        cam.rotation_euler = e; kf(cam, f, loc=loc); cam.keyframe_insert('rotation_euler', frame=f); cam.data.dof.focus_distance = (V(foc((f - a) / (b - a))) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
ca = camera((1.1, -1.1, 1.0), (.6, .1, .6), 22, (.8, -.1, .4), 4.0); keycam(ca, 1, CB, lambda u: (lerp((1.06, -.98, .98), (1.03, -.92, .93), u), lerp((.53, .1, .565), (.55, .1, .55), u), 7 - 2 * u), lambda u: (.78, -.16, .42))
cb = camera(camB_loc, PZ, 26, PZ, 5.0); keycam(cb, CB, CC, lambda u: (lerp((-.13, -.78, .98), (-.18, -.68, .95), u), lerp((-.19, .10, .70), (-.20, .08, .70), u), -6 + 3 * u), lambda u: (-.2, -.1, .5))
cc = camera((.1, -.7, 1.3), (0, 1.1, .9), 20, (0, 1, .9), 4.0); keycam(cc, CC, F + 1, lambda u: (lerp((.20, -.80, 1.34), (-.02, -.02, 1.10), ease(u)), lerp((.02, 1.1, .88), (0, 1.1, .80), ease(u)), 7 - 11 * ease(u)), lambda u: (0, .95, 1.0))
cuts((1, ca), (CB, cb), (CC, cc))
W.run(__file__, F, (4, 22, F - 2))
