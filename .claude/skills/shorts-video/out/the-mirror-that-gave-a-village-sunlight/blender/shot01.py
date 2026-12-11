"""SHOT 1 (0.0-4.2 s): the mayor bolts the giant mirror onto the mountain ledge; the mirror reflects the shadowed valley.
usage: /opt/bpy/bin/python shot01.py -- [frame a|b] [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
frame = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 96

s = L.reset(samples=spp, exposure=-1.0)
s.render.resolution_percentage = pct
L.sky(elev=25, azim=40, strength=0.35)
L.sun(elev=25, azim=40, energy=5.0)
ter = L.terrain()
L.peaks()
L.village(); L.sunny_town()
led = L.ledge(); z = L.ledge_z()
L.forest(ter, keep_out=[(L.VILLAGE_C, 260), (L.TOWN_C, 210), (L.LEDGE, 45)])
mroot, pivot = L.mirror(rot_z=math.pi, tilt=math.radians(12))
F = Vector((L.LEDGE[0], L.LEDGE[1] + 4 - 0.5, z))

# mayor kneels at the plate's north-east corner, turned three-quarters towards the camera, tightening a bolt
L.ledge_props(F)
m = L.mayor()
d = 0.15
m.place((F.x + 1.75, F.y + 1.55, z - d), rot_z=math.radians(200))
h = m.h
m.pose(armR=((-0.2, -0.16, 0.62), (-0.3, -0.34, 0.47)),
       armL=((0.24, -0.08, 0.66), (0.2, -0.2, 0.47)),
       legL=((0.09, -0.26, 0.47), (0.09, -0.24, 0.16)),
       legR=((-0.08, 0.02, 0.19), (-0.08, 0.3, 0.17)))
m.expr('proud')
bpy.context.view_layer.update()
hand = m.root.matrix_world @ Vector((-0.3, -0.34, 0.47))
# wrench lies from the hand to the bolt; bolt sits on the plate top (z+0.25)
bolt_xy = Vector((F.x + 1.1, F.y + 1.1))
wr = L.wrench(); wr.location = hand
dirv = Vector((bolt_xy.x - hand.x, bolt_xy.y - hand.y, (z + 0.31) - hand.z))
wr.rotation_euler = Vector((0, 0, 1)).rotation_difference(dirv.normalized()).to_euler()
wr.scale = (1, 1, max(0.5, dirv.length / 0.3))
L.cyl('bolt', 0.05, 0.05, 0.09, (bolt_xy.x, bolt_xy.y, z + 0.295), L.pbr('wrench', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0), seg=6, smooth=False)
for k, (dx, dy) in enumerate([(-1.1, 1.1), (1.1, -1.1), (-1.1, -1.1)]):
    L.cyl(f'bolt{k}', 0.05, 0.05, 0.09, (F.x + dx, F.y + dy, z + 0.295), L.pbr('wrench', rgb=(0.6, 0.62, 0.66)), seg=6, smooth=False)

if frame == 'a':   # close: the mayor at work, the mirror towering behind him
    cam = L.camera(F + Vector((4.4, 5.6, 1.5)), F + Vector((1.0, 0.9, 2.3)), lens=24, focus=m.root.location + Vector((0, 0, 0.8)), fstop=2.4)
else:              # wide: pull back and up, the mirror shows the deep valley
    cam = L.camera(F + Vector((7, 18, 4.5)), F + Vector((0.5, 0, 3.4)), lens=24, focus=m.root.location, fstop=4)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders', f'shot01-{frame}.jpg')
L.render(out); print('wrote', out)
