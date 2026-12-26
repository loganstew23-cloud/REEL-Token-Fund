"""Look pictures: python looks.py -- <hook|gary|cat|cast> [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
a = sys.argv[sys.argv.index('--') + 1:]; nm = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
s = W.setup(spp, pct)
if nm == 'hook':
    R = room(hide=('tv',)); lights('evening'); 
    for o in bpy.data.objects:
        if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True
    d = dave(); d.pose(lean=2, nod=4, tilt=9); d.expr('teeth', .3, .5, (0, 0), .4); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
    p = controller(); p.location = (0, .62, 1.05); p.rotation_euler = (rad(38), 0, 0)
    d.reach('L', (.105, .68, 1.0)); d.reach('R', (-.105, .68, 1.0))
    c = Cat(); c.place((.72, 1.14, .5), -12); c.pose(lid=.55, turn=-8, look=(-.5, 0), tail=28)
    z, _ = pizza(open_=172); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186)); cyl('Can', .045, .045, .15, (.42, -.05, .505), mat('CanR', '#19b8c9', rough=.3, metal=.3), 10); cyl('CanT', .038, .038, .005, (.42, -.05, .582), mat('CanS', '#d5d8e0', rough=.3), 10)
    camera((.12, -1.0, 1.25), (.04, 1.1, 1.22), 19, (0, .8, 1.2), 3.5, 6)
elif nm == 'gary':
    R = room(hide=('left', 'ceil', 'tv')); lights('evening', tv_e=0); R['door'].rotation_euler = (0, 0, rad(82))
    box('Lawn', (30, 40, .1), (17.8, 0, -.12), mat('LawnG', '#6fae35', LP.pix_noise('og', 16, .75, 1), 1.5)); box('Step', (1.2, 1.6, .1), (3.35, -.95, -.05), mat('Conc', '#cfc3ac'))
    for i, y in enumerate((-9, -2, 5)): box(f'H{i}', (4, 5, 3), (17, y, 1.5), mat(f'HH{i}', ['#e8c890', '#d98a6a', '#9ab8c0'][i])); LP.prism(f'HR{i}', 4, 5, 1.6, (17, y, 3), mat('OutRoof', '#7a3a34'), ridge='y', over=.3)
    # Gary stands outside, his long neck comes in UNDER the frame and his head lifts again inside the room
    g = gary(); g.pose(lean=66, nod=-58, turn=0, tilt=14); g.place((3.40, -.95, 0), -90); g.hips.location.z = 1.02
    for sd, y in (('L', -1.12), ('R', -.78)): g.step(sd, (3.5, y, .07))
    g.expr('teeth', 0, .6, (0, 0), 1); g.reach('L', (2.62, -1.40, 1.35)); g.reach('R', (2.40, -.62, .98))
    t = ball('Turf', .14, (2.38, -.62, 1.09), mat('LawnG', '#6fae35'), scale=(1.1, 1, .5), ico=True); ball('Dirt', .12, (2.38, -.62, 1.03), mat('Dirt', '#6a4028'), ico=True, scale=(1, 1, .7))
    for i in range(26): r = random.Random(i); cyl(f'Bl{i}', .013, .001, .13, (2.38 + r.uniform(-.12, .12), -.62 + r.uniform(-.11, .11), 1.12), mat('Blade', '#8fd044'), 4, rot=(r.uniform(-.5, .5), r.uniform(-.5, .5), 0), base=True)
    d = dave(); d.place((1.62, -.28, 0), 118); d.pose(nod=4, turn=-14, tilt=-8, arms={'L': (0, 6, 8), 'R': (0, 6, 8)}); d.expr('line', .55, -.4, (.1, 0))
    LP.area('DoorSun', (2.4, -3.2, 2.6), (3.2, -.9, 1.1), 90, (1.0, .72, .45), 1.2); LP.area('GF', (1.0, 1.0, 1.9), (3.1, -.95, 1.2), 45, (.8, .9, 1), 1.0)
    camera((.35, -1.05, 1.45), (2.9, -.80, 1.32), 21, (2.5, -.95, 1.7), 4, -6)
elif nm == 'cat':
    R = room(hide=('back',), hour=(9, 0)); lights('night', tv_e=0); upd = update_screen(R['tv']); W.sky('night')
    c = Cat(s=1.05); c.place((1.02, -1.9, .63), 180 - 12); c.pose(lid=.2, nod=2, turn=6, look=(0, .05), tail=30, squash=.94)
    LP.area('ScrG', (.45, -1.55, 1.1), (1.0, -1.8, .9), 14, (.35, 1, .5), .5); LP.area('CatKey', (1.9, -.7, 1.9), (1.0, -1.9, .85), 26, (1.0, .6, .3), .5); spot('RL', (1.02, -1.55, .5), (1.02, -1.9, .85), 10, (.3, 1, .5), 90)
    camera((.62, -.5, 1.0), (.62, -1.9, 1.05), 20, (1.0, -1.75, .95), 3.0, 7)
elif nm == 'cast':
    box('Fl', (12, 8, .1), (0, 0, -.05), mat('Bk', '#f0a43c')); box('Bw', (12, .1, 6), (0, 1.6, 3), mat('Bk2', '#2c8c86'))
    for i, (fn, x, ex) in enumerate([(dave, -1.12, ('line', .5, -.2)), (gary, -.2, ('smile', .1, .4)), (mom, 1.12, ('smile', .12, .6)), (kid, 0.5, ('smile', .25, -.8))]):
        g = fn(); g.place((x, -.75 if fn is kid else 0, 0), 0); g.expr(*ex); g.pose(arms={'L': (4, 14, 16), 'R': (4, 14, 16)})
    c = Cat(); c.place((-.66, -.85, 0), 10)
    LP.area('K', (-2.5, -4, 4), (0, 0, .8), 420, (1, .6, .4), 2); LP.area('F', (3, -3, 2), (0, 0, .8), 120, (.6, .8, 1), 2)
    camera((0, -4.4, 1.2), (0, 0, 1.12), 27)
bpy.context.view_layer.update(); out = os.path.join(HERE, '..', 'renders', 'look', nm + '.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True); T.render(os.path.abspath(out))
