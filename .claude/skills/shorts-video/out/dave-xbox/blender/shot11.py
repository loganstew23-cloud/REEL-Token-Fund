"""SHOT 11 (36.24-40.80 s): "Then the cat looks him dead in the eye and sits on the goddamn router."
A f1 table: the cat looks at us, Dave begs behind, her head turns round like an owl's. B f16 his view: three eyes, slow push.
C f32 the router: she floats down, melts over it, the lights go red, the bar runs back.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q4 as K
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__); W.sky('night')
CB, CC = 16, 32

# ---- set
R = room(clock_on=False, eyes=('open', 'left', 'right', 'half', 'wide', 'shut')); L = lights('night', tv_e=13); K.clock_patch(); K.dead_fish(R['fish'])
bar, spin = update_screen(R['tv'], '97', .76); num = bpy.data.objects['UpdN']; RL = K.split_lights(); ant = K.Bendy(R['router'])
z, _ = pizza(slices=6, open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186))
cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10)
d = dave(); K.wide_grits(d); c = K.DoughCat()
KL = LP.area('KeyL', (0, 0, 2), (0, 0, 1), 10, (1, .62, .36), .5); FL = LP.area('FillL', (0, 0, 2), (0, 0, 1), 10, (.45, .8, 1), .5); GL = spot('RouterGlow', (1.02, -1.50, .60), (1.02, -1.9, .85), 9, (.3, 1, .5), 95)

def light(o, f, loc, look, e, rgb=None):
    o.location = loc; T.aim(o, V(look)); o.data.energy = e; K.key(o, f); o.data.keyframe_insert('energy', frame=f)
    if rgb: o.data.color = rgb; o.data.keyframe_insert('color', frame=f)

# ---- acting
T.anim_setup(F); LK, DEAD, EYE, SIT, ROU = (at(t) for t in (37.06, 37.62, 38.12, 39.02, 40.22))
RED = [40.5, 42.5, 44.6, 46.7, round(ROU)]; ROOT = V((1.02, -1.92, .63))
for f in range(1, F + 3):
    t = (f - 1) / 12; w1 = math.sin(t * 6)
    if f < CC:                                                              # ---- on the pizza
        own = ease(f, LK - .5, LK + 4); lk = ease(f, 5, 8); c.place((-.2, -.05, .475), 6)
        c.pose(lean=0, nod=2 * w1 * .3 + 5 * own, turn=181 * own - 8 * math.sin(math.pi * own), tilt=-7 + 9 * own, tail=26 + 20 * math.sin(t * 5), look=(0, 0))
        c.dough(f, wob=.08 * math.sin(t * 5), lift=.05 * own + (.07 * ease(f, CB, CC) if f >= CB else 0))
        n2 = .66 if f < CB else 1; c.nk2.scale = (n2, n2, .7 if f < CB else 1); K.key(c.nk2, f, 'scale')      # thin inside the bib in cut A
        o3 = [ease(f, a, a + 2) for a in (DEAD, at(37.86), EYE)]            # the eyes open one after the other: one, two, THREE
        for k, sx in enumerate((-1, 1, 0)):
            bl = max(0, 1 - abs(f - (27 + k * 1.0)) / 1.1) if f > 25 else 0
            lid = (.42 if sx else .62) if f < CB else .62 - .62 * o3[k]; lid += (1 - lid) * bl
            c.lid[sx].rotation_euler.x = rad(-60 + 120 * lid)
            pop = 1 + (.30 * o3[k] + .16 * math.exp(-max(0, f - (DEAD, at(37.86), EYE)[k] - 2) * .5) * o3[k] if f >= CB else 0); c.eye[sx].scale = (pop,) * 3; c.lid[sx].scale = (pop,) * 3
        d.pose(lean=20 - 2 * w1, nod=-16, turn=6, tilt=8 * math.sin(t * 9) * (1 - own)); d.stretch(.02 + .10 * own); d.sit((.10, 1.08), seat=.5, feet=.40, spread=.2)
        h = V((.08, .62, 1.12 + .035 * math.sin(t * 16))); d.reach('L', h + V((.035, 0, 0))); d.reach('R', h + V((-.035, 0, 0)))
        if f >= CB: d.place((0, 6, 0), 0)                                    # cut B is his own view
        for sx in (1, -1, 0): c.eye[sx].rotation_euler.z -= rad(sx * (6 if f < CB else 16) + (0 if f < CB else 9))        # dead into the lens
        d.expr('gritA' if f % 6 < 3 else 'open', .22 - .2 * own, 1.0, (-.3, -.35), .6)
    else:                                                                   # ---- the landing
        g = f - CC; fall = ease(f, CC - 3, 42); fl = ease(f, CC, CC + 5); sp = ease(f, 39.5, 49); sq = math.exp(-max(0, f - 49) * .5) * math.sin(max(0, f - 49) * 1.5) * .07
        c.place(ROOT + V((-.05 * (1 - fall), .16 * (1 - fall), .60 * (1 - fall) + .006 * math.sin(t * 5))), 180 - 22 * (1 - fall))
        smug = ease(f, 48, 51)
        c.pose(lean=0, nod=3 - 5 * smug, turn=-12 * fall - 4 + 4 * smug, tilt=-10 + 14 * fall + 3 * smug, lid=0, look=(0, .05), tail=8 + 26 * sp + 10 * math.sin(t * 4))
        for k, sx in enumerate((-1, 1, 0)): lid = .10 + (.72 * smug if sx else 0); c.lid[sx].rotation_euler.x = rad(-60 + 120 * lid); c.eye[sx].scale = c.lid[sx].scale = (1.15,) * 3; c.eye[sx].rotation_euler.z -= rad(sx * 13)
        c.dough(f, air=.55 + .45 * fl, spread=sp * (1 + sq), wob=.3 * math.sin(t * 7) * (1 - sp) + .08 * math.sin(t * 5))
        up = ease(f, CC, 37); dn = ease(f, ROU, ROU + 3); d.pose(lean=6); d.place((.50, -.72, -.34), 18)       # his hand comes in, too late
        hd = V((.90 + .010 * math.sin(f * 2.2), -1.02 - .12 * up, .60 + .12 * up - .13 * dn)); d.reach('L', hd, hand=(-40 + 80 * dn, 0, 8 * math.sin(f * 1.7))); d.reach('R', (.3, -.5, .6)); d.expr('yell', 0, 1)
    c.key(f); d.key(f)
    for sx in (1, -1, 0): K.key(c.eye[sx], f, 'scale'); K.key(c.lid[sx], f, 'scale')
    # router: lights die one by one, antennas fold out
    n = 0
    for i, m in enumerate(RL):
        r = f - RED[i]; dead = r >= 0; n += dead; flick = -2.2 < r < 0 and f % 2 == 0
        K.light_col(m, f, '#ff2a1a' if dead else '#38ff7a', (5 + 9 * math.exp(-max(0, r) * .8)) if dead else .3 if flick else 4.5)
    ant.bend(f, ease(f, 38.5, 47) * (1 + .12 * math.exp(-max(0, f - 47) * .4) * math.sin(max(0, f - 47) * 1.8)), 1.5 if f > 38 else 0)
    u = n / 5; light(GL, f, (1.02, -1.50, .60), (1.02, -1.9, .85), 9 - 3 * u, (.3 + .7 * u, 1 - .9 * u, .5 - .45 * u))
    # screen: 76 %, then cruelly back to 0
    b = ease(f, ROU + .5, F - 1.5); bar.scale.x = max(.004, .76 * (1 - b)); K.key(bar, f, 'scale'); spin.rotation_euler.y = rad(28 * f if f < ROU else 28 * ROU - 60 * (f - ROU)); K.key(spin, f, 'rotation_euler')
    sk = 1 if f >= ROU else 0; num.location = ((.21 if f >= CC else 0) + .012 * sk * math.sin(f * 2.6), 0, .06 - .01 * sk * math.cos(f * 3.1)); num.rotation_euler.y = rad(5 * sk * math.sin(f * 2.2)); K.key(num, f)
    # key lights follow the cuts
    if f < CB: light(KL, f, (-.75, -.7, 1.45), (-.2, 0, 1.0), 7, (1, .66, .42)); light(FL, f, (.75, -.1, 1.9), (.08, 1.0, 1.5), 13, (.55, .85, 1))
    elif f < CC: light(KL, f, (.55, .75, 1.6), (-.2, 0, 1.1), 10, (1, .62, .38)); light(FL, f, (-.9, .6, 1.0), (-.2, 0, 1.05), 6, (.4, .7, 1))
    else: light(KL, f, (1.9, -.7, 1.9), (1.0, -1.9, .95), 26, (1, .6, .3)); light(FL, f, (.2, -.9, 1.7), (.9, -1.9, 1.0), 6, (.6, .75, 1))
gaze(1, 'open'); gaze(round(LK), 'half'); gaze(CB, 'open'); gaze(round(DEAD), 'right'); gaze(CC, 'left'); gaze(38, 'wide'); gaze(round(ROU), 'half'); gaze(F - 2, 'shut')
# the couch side is behind the camera from cut B on
# ---- cameras
def path_on(cam, a, b, fn, foc):
    for f in range(a, b + 1):
        u = (f - a) / (b - a); loc, look, roll = fn(u); cam.location = V(loc); T.aim(cam, V(look)); e = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler('XYZ', cam.rotation_euler); cam.rotation_euler = e; K.key(cam, f)
        cam.data.dof.focus_distance = (V(foc) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
A = camera((.02, -1.0, 1.0), (0, .5, 1.15), 24, (-.2, -.1, 1.05), 7); path_on(A, 1, CB, lambda u: (lerp((.10, -1.12, .98), (.06, -.95, 1.03), u), lerp((-.07, .4, 1.12), (-.07, .4, 1.15), u), 7 - 2 * u), (-.2, -.1, 1.05))
B = camera((-.15, .9, 1.2), (-.18, 0, 1.1), 30, (-.2, .02, 1.1), 3.0); path_on(B, CB, CC, lambda u: (lerp((-.10, .98, 1.12), (-.17, .60, 1.17), ease(u, 0, 1)), lerp((-.17, 0, 1.03), (-.19, 0, 1.135), ease(u, 0, .8)), -7 + 5 * u), (-.2, .05, 1.1))
C = camera((1.25, -.7, 1.0), (.7, -1.9, 1.05), 21.5, (1.0, -1.75, .95), 5); path_on(C, CC, F + 2, lambda u: (lerp((1.28, -.52, 1.16), (1.24, -.72, 1.12), ease(u, .1, .8)), lerp((.84, -1.95, 1.22), (.76, -1.95, .79), ease(u, .05, .65)), 8 - 4 * u), (1.0, -1.75, .9))
cuts((1, A), (CB, B), (CC, C))
W.run(__file__, F, (8, 26, F - 3))
