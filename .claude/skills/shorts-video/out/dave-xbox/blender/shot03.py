"""SHOT 03 (7.78-9.30 s): "He hits the power button."  The metre-long finger crosses the room, presses on "button", the green ring opens like an eye.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q1 as K
from kit_q1 import kf, show, fam
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__); CB = 8; HIT = round(at(8.68))

# ---- set: Dave still sits in the couch's mouth (shot 2)
R = room(eyes=('open', 'wide', 'left', 'right', 'down')); L = lights('evening', tv_e=0); d = dave(); c = Cat(); K.table_set(); T.anim_setup(F)
lips, cu, fin, eye = K.Lips(), K.CushEyes(), K.Finger(), K.RingEye(R['console']); con = R['console']; c0 = con.location.copy()
flood = LP.point('Flood', (-.98, -1.30, .98), 0, (.2, 1, .42), .05); key = LP.area('ConKey', (-.35, -.8, 1.7), (-.9, -1.75, .8), 6, (1, .66, .38), .4); fk = LP.area('FaceK', (.45, -.4, 1.7), (0, 1.1, 1.1), 16, (1, .86, .62), .5)
R['tv'].data.materials[0] = mat('TVOff', '#a8c8b8', rough=.03, metal=1, floor=0)      # switched off: a dark mirror, Dave shows in it
gf = LP.area('GreenF', (-.1, -.2, 1.0), (-.05, .9, 1.2), 0, (.2, 1, .42), .5)
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.visible_glossy = False           # no lamp cards in the mirror
RING = V((-.92, -1.758, .80))
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 9); u = ease(f, 1, 7)
    d.pose(lean=6 + 12 * u, nod=6 - 6 * u, turn=-10 - 8 * u, tilt=-8 + 12 * u + 2 * wob); d.stretch(.06 + .16 * u); d.place((0, 1.18, 0)); d.hips.location.z = .36; bpy.context.view_layer.update()
    H = V((-.30, .66 - .06 * u, 1.10 + .10 * u + .01 * wob)); d.reach('R', H, (-1, .3, -.5)); d.reach('L', (.30, .80, .74)); d.expr('teeth', .22, .6, (-.45, -.35), .7); d.key(f)
    c.place((.76, 1.16, .5), -22); c.pose(lid=.3, turn=-22 - 10 * u, look=(-.6, -.1), tail=24 + 8 * wob); c.key(f); lips.key(f, 1.05, (.28, .25), .35); cu.key(f, .30, .20, (-.5, -.2), 10)
    # finger: shoots out in the first cut, coils like a snake, stabs on HIT, recoils
    if f < CB:
        g = [.12, .24, .75, 1.20, 1.58, 1.86, 2.04][f - 1]; P = [H + V((0, .10, -.02)), H, (-.46, .36, 1.08), (-.25, .12, .90 + .03 * wob), (.10, -.02, .92), (.22, -.27, 1.05), (.04, -.55, 1.10), (-.15, -.80, 1.0), (-.4, -1.1, .9)]; fin.lay(f, P, (0, -.5, 1), .10 + g)
    else:
        pr = [0, -.15, -.65, -.45, 1.0][min(4, max(0, f - HIT + 4))]; back = K.pop(f, HIT, HIT + 2.2) if f > HIT else 0; N = RING + V((0, .004, 0))
        poise = V((-.80 + .015 * math.sin(f * 2.2), -1.60, .83 + .015 * math.sin(f * 1.7))); tip = poise.lerp(N, pr) if back == 0 else N.lerp(V((-.725 + .006 * math.sin(f * 5), -1.58, .76)), back)
        app = tip + V((.10, .06, .05)).lerp(V((.11, .07, .015)), max(0, pr)) + V((.0, -.02, -.05)) * back; el = app + V((.15, .05, .03)) + V((.03, 0, .04)) * math.sin(f * 1.3) * .5
        fin.lay(f, [H, (-.35, .2, 1.2), (-.1, -.5, 1.05), (-.15, -1.1, .85), el, app, tip], (0, .5, 1))
    op = 0 if f < HIT + 1 else [.35, .95, .30, 1.0, 1.08, 1.0, 1.0, 1.0][min(7, f - HIT - 1)]; po = K.pop(f, HIT, HIT + 3)
    lk = (0, 0) if f < HIT + 2 else [(-.9, -.2), (-.9, -.2), (-.35, .25), (-.30, .28)][min(3, f - HIT - 2)]
    eye.key(f, op, lk, 1 + .55 * po + (.12 if f == HIT else 0), .003 if f == HIT else 0, .25 if f < HIT else 1.9 if f > HIT else 1.2)
    sq = .93 if f == HIT else 1 + .05 * po * math.cos(f * 2.4) if f > HIT else 1; kf(con, f, loc=c0, rot=(-5 if f == HIT else 0, 0, 0), scale=(1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
    flood.data.energy = 0 if f < HIT else 1.2 if f == HIT else 5.5 * (.55 + .45 * op); flood.data.keyframe_insert('energy', frame=f); gf.data.energy = 0 if f < HIT + 1 else 14; gf.data.keyframe_insert('energy', frame=f)
    key.data.energy = 20 if f < HIT else 9; key.data.keyframe_insert('energy', frame=f)
objs = [fin.done(), lips.done()]; show([o for sd in 'LR' for o in fam(d.leg[sd][0]) if o.type == 'MESH'], 1, False)
gaze(1, 'open'); gaze(4, 'wide'); gaze(CB, 'open'); gaze(HIT + 1, 'wide')
def keycam(cam, a, b, path, foc):
    for f in range(a, b + 1):
        loc, look, roll = path((f - a) / (b - a)); cam.location = V(loc); T.aim(cam, V(look)); e = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler('XYZ', cam.rotation_euler)
        cam.rotation_euler = e; kf(cam, f, loc=loc); cam.keyframe_insert('rotation_euler', frame=f); cam.data.dof.focus_distance = (V(foc((f - a) / (b - a))) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
ca = camera((-.30, -1.35, 1.0), (0, 1, 1), 20, (0, 1, 1), 5.0); keycam(ca, 1, CB, lambda u: (lerp((-.12, -.90, 1.16), (-.14, -1.14, 1.14), u), lerp((-.04, 1.0, .98), (-.06, 1.0, 1.0), u), -6 + 3 * u), lambda u: lerp((-.2, .7, 1.1), (-.3, -.2, 1.1), u))
cb = camera((-.8, -1.1, .95), RING, 28, RING, 9.0); keycam(cb, CB, F + 1, lambda u: (lerp((-.76, -1.02, .95), (-.80, -1.14, .93), ease(u)), lerp((-.81, -1.75, .83), (-.82, -1.75, .84), ease(u)), 7 - 4 * u), lambda u: RING)
cuts((1, ca), (CB, cb))
W.run(__file__, F, (6, HIT, F - 1))
