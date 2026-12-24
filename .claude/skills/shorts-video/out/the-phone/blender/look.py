"""Look frame: day 100. python look.py -- <out.jpg> <pct> <samples>"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world as W
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; s = W.scene(int(a[2]), int(a[1])); random.seed(4)
up, dn = W.flat(1), W.flat(0); D = W.DEP
# ---- top: the robot, half metal, half blueprint
W.robot(up, built=17); W.drawing(up)
W.model('hanging_industrial_lamp', (.55, 1.25, 2.38), size=.78, axis=2, p=up); W.lamp('warm', (.55, 1.25, 2.4), 150, (.88, .94, 1), .09, p=up); W.lamp('fill', (-.6, .15, 2.95), 42, (.72, .85, 1), 1.6, 'AREA', up, look=(0, 2.4, .8))
W.model('metal_toolbox', (-.75, 1.0, 0), rot=.3, p=up); W.model('modified_thermos', (-1.75, 1.2, 0), rot=1, p=up); W.model('wooden_stool_01', (-.55, 2.3, 0), p=up); W.model('classic_laptop', (-.55, 2.3, .44), rot=.35, size=.36, p=up)
cable = W.mat('cable', rgb=(.012, .016, .03), rough=.5)
for k, (c0, c1) in enumerate((((-.42, 2.35, .46), (.12, 2.02, 1.25)), ((-.42, 2.38, .46), (.2, 2.04, 1.2)))):
    c = W.line([Vector(c0).lerp(Vector(c1), t / 24) - Vector((0, 0, math.sin(math.pi * t / 24) * (.34 + .1 * k))) for t in range(25)], .007, 1.6, up, 'cable'); c.data.materials.clear(); c.data.materials.append(cable)
m = W.Stick('A', up); m.key(None, hip=(1.08, 1.45, .90), chest=(.93, 1.46, 1.35), head=(.84, 1.45, 1.60), lh=(.66, 1.68, 1.20), rh=(.50, 1.50, 1.33), lf=(1.26, 1.62, .045), rf=(.86, 1.30, .045), side=(0, -1, 0), face=(-1, 0, 0), lk=(-1, 0, 0), rk=(-1, 0, 0), le=(.4, 0, -1), re=(.4, -.2, -1))
W.cylinder('tool', (.52, 1.50, 1.33), (.42, 1.60, 1.36), .009, W.mat('joint'), up); W.mesh('spark', [(.41, 1.6, 1.36), (.425, 1.6, 1.36), (.417, 1.6, 1.375), (.417, 1.61, 1.365)], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)], W.mat('spark', rgb=(.6, .85, 1), emit=60), up); W.lamp('sparkl', (.40, 1.54, 1.37), 2.5, (.5, .8, 1), .02, p=up)
# ---- bottom: the couch, the phone, the mess
W.model('sofa_02', (-.35, 2.05, 0), size=2.15, p=dn); W.model('modern_ceiling_lamp_01', (-.25, 1.6, W.HGT - .95), p=dn)
W.model('modern_coffee_table_01', (1.25, 1.55, 0), rot=0, p=dn); W.model('television_02', (-1.7, 2.9, .0), rot=.5, p=dn)
for x, y, z, r in ((1.2, 1.15, .39, 0), (1.33, 1.4, .39, 1), (1.1, 1.7, .39, 2), (.75, .8, 0, 3), (.55, .95, 0, 4)): W.model('can_rusted', (x, y, z), rot=r, size=.075, axis=0, p=dn)
W.model('cardboard_box_01', (-1.6, .8, 0), rot=.5, p=dn); W.model('trashbag', (1.75, 2.8, 0), rot=.8, p=dn)
b = W.Stick('B', dn); hx = -.2
b.key(None, hip=(hx, 1.80, .47), chest=(hx, 1.97, .88), head=(hx, 1.75, 1.08), lh=(hx + .06, 1.50, .74), rh=(hx - .06, 1.50, .74), lf=(hx + .16, 1.22, .045), rf=(hx - .18, 1.30, .045), side=(1, 0, 0), face=(0, -1, 0), lk=(.1, -1, .8), rk=(-.1, -1, .8), le=(.5, .4, -1), re=(-.5, .4, -1))
ph = W.box('phone', (-.037, -.004, -.077), (.037, .004, .077), W.mat('black', rgb=(.01, .01, .012), rough=.15), dn, .003); scr = W.box('screen', (-.034, .0041, -.074), (.034, .0046, .074), W.mat('screen', rgb=(.55, .75, 1), emit=10), dn, 0)
for o in (ph, scr): o.location = (hx, 1.47, .79); o.rotation_euler = (math.radians(-50), 0, 0)
W.lamp('phone', (hx, 1.50, .82), 1.6, (.45, .68, 1), .07, 'AREA', dn, look=(hx, 1.8, 1.08)); W.lamp('cold', (-.4, .3, 2.95), 15, (.4, .58, 1), 1.4, 'AREA', dn, look=(-.2, 2.2, .3)); W.lamp('moon', (.85, D + 1.2, 2.6), 60, (.35, .52, 1), 1.0, 'AREA', dn, look=(.0, 1.6, .2))
W.render(a[0])
