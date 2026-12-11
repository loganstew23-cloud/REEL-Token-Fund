"""SHOT 1 (0.0-4.2 s): the mayor bolts the giant mirror onto the mountain ledge; the mirror reflects the shadowed valley.
usage: /opt/bpy/bin/python shot01.py -- [frame a|b] [pct] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib as L

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
frame = argv[0] if argv else 'a'; TILT = float(argv[3]) if len(argv) > 3 else 20; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 96

s = L.reset(samples=spp, exposure=-1.0)
s.render.resolution_percentage = pct
L.sky(elev=34, azim=0, strength=0.45)
sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = L.terrain()
L.peaks()
L.village(); L.sunny_town()
L.village_shadow(sunl)
led = L.ledge(); z = L.ledge_z()
L.forest(ter, keep_out=[(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)])
mroot, pivot = L.mirror(rot_z=math.pi, tilt=math.radians(TILT))
F = Vector((L.LEDGE[0], L.MIRROR_Y, z))                       # mirror root (world); the slab's front edge is 1.4 m north
L.ledge_props(F + Vector((0, -8, 0)))
L.key_light(F + Vector((1.5, 1.5, 2.0)), (0.9, 0.8, 0.9))

# the mayor kneels at the plate's east edge, facing west, tightening the last anchor bolt with a wrench
m = L.mayor(); d = 0.2
m.place((F.x + 2.3, F.y + 0.42, z - d), rot_z=math.radians(180))
m.pose(armR=((-0.16, -0.2, 0.66), (-0.12, -0.42, 0.56)),
       armL=((0.22, -0.12, 0.62), (0.12, -0.3, 0.5)),
       legL=((0.09, -0.26, 0.5), (0.09, -0.3, 0.2)),
       legR=((-0.09, -0.04, 0.22), (-0.09, 0.28, 0.22)))
m.expr('proud')
bpy.context.view_layer.update()
hand = m.root.matrix_world @ Vector((-0.12, -0.42, 0.56))
fwd = (m.root.matrix_world.to_quaternion() @ Vector((0, -1, 0))).normalized()
bolt = Vector((F.x + 2.3, F.y + 1.1, z + 0.25))                 # the slab's front-right anchor bolt
wr = L.wrench(); wr.location = hand
dv = Vector((bolt.x, bolt.y, z + 0.32)) - hand
wr.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler()
wr.scale = (1, 1, dv.length / 0.3)

if frame == 'a':   # close: the mayor at work, the tilted mirror holding the valley
    cam = L.camera(F + Vector((3.1, 4.3, 1.15)), F + Vector((1.3, 0, 3.4)), lens=18, focus=m.root.location + Vector((0, 0, 0.7)), fstop=7)
else:              # wide: pulled back and up
    cam = L.camera(F + Vector((-6, 16, 4.0)), F + Vector((0.5, 0, 3.2)), lens=22, focus=m.root.location, fstop=5)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders', f'shot01-{frame}.jpg')
L.render(out); print('wrote', out)
