"""SHOT 01 (0.00-3.56 s): "All Dave wants to do is play some fucking Xbox."  Pattern for every shot.
usage: /opt/bpy/bin/python shot01.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)

# ---- set
R = room(hide=('tv',), eyes=('open', 'wide', 'left', 'right')); L = lights('evening')
for o in bpy.data.objects:
    if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True       # they stand between camera and Dave
d = dave(); p = controller(); c = Cat()
z, _ = pizza(open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186))
cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10)
holy = LP.point('Holy', (0, .5, 1.3), 0, (1, .85, .4), .06)

# ---- acting
T.anim_setup(F); FK, XB = at(2.08), at(2.62)          # frames of "fucking" and "Xbox"
c.place((.72, 1.14, .5), -12)
for f in range(1, F + 3):
    t = (f - 1) / 12; up = ease(f, 1, at(1.42)); hit = ease(f, FK - 1, FK + 3); xb = ease(f, XB - 1, XB + 3); wob = math.sin(t * 5.2)
    d.pose(lean=2 + 5 * hit, nod=-10 * up + 14 * hit, tilt=9 - 16 * up + 12 * hit + 1.5 * wob, turn=3 * wob * (1 - hit)); d.stretch(.10 * up + .34 * hit + .03 * xb * wob)
    d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
    pz = 1.02 + .40 * up - .30 * hit + .008 * wob; py = .62 - .05 * hit
    p.location = (0, py, pz); p.rotation_euler = (rad(38 + 30 * up - 28 * hit), 0, rad(4 * wob)); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    d.reach('L', (.105, py + .06, pz - .05)); d.reach('R', (-.105, py + .06, pz - .05))
    blink = f in (int(at(1.0)), int(at(1.0)) + 1)
    d.expr('teeth', 1 if blink else .30 - .3 * hit, .5 - .7 * hit, (0, (.35 * up) * (1 - hit)), .4 + .6 * hit); d.key(f)
    cb = ease(f, XB, XB + 3); c.pose(lid=.55 - .25 * hit + .3 * cb, turn=-8 - 30 * hit * (1 - cb), nod=-4 * cb, look=(-.5 * (1 - cb), .9 * cb), tail=28 + 14 * math.sin(t * 4), squash=1 + .015 * wob); c.key(f)
    holy.location = (0, py - .12, pz + .16); holy.keyframe_insert('location', frame=f); holy.data.energy = 5 * up; holy.data.keyframe_insert('energy', frame=f)
gaze(1, 'open'); gaze(FK, 'wide')
# ---- camera: slow push with a tilting house
cam = camera((.12, -1.0, 1.25), (.04, 1.1, 1.22), 19, (0, .8, 1.2), 4.0)
cam_path(cam, F, lambda u: (lerp((.16, -1.12, 1.22), (.05, -.62, 1.42), ease(u)), lerp((.05, 1.1, 1.24), (.03, 1.1, 1.50), ease(u)), 6 - 13 * ease(u)), lambda u: (0, .85, 1.4))
W.run(__file__, F, (1, 20, F - 6))
