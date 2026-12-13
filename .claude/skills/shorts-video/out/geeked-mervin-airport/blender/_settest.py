"""Lead test: build one set + cast and render a still. usage: _settest.py -- hall|sec|kit|gate|xray [pct] [spp]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W, bpy, toolkit as T, lowpoly as LP
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; pct = int(a[1]) if len(a) > 1 else 50; spp = int(a[2]) if len(a) > 2 else 8
s = W.setup_inside(spp, pct); T.anim_setup(10)
cam = LP.camera((0, 0, 0), (0, 0, 0), 24)
if which == 'hall':
    h = W.hall(); m = W.mervin(); m.place((0.6, 6.0, 0), 200); y = W.you(); y.place((-0.9, 7.2, 0), 190)
    tw = W.luggage_tower('Lug', (1.9, 7.0, 0), 20); g = W.goose(); g.place((-0.4, 5.4, 0), 160)
    LP.cam_key(cam, 1, Vector((0.2, -2.5, 1.3)), Vector((0.4, 7.5, 2.0)), lens=20)
elif which == 'sec':
    sc = W.security(); W.alarm_on(sc, 1, True); m = W.mervin(); m.place((W.SEC.x - 2.5, W.SEC.y + 2.0, 0), 270)
    g0 = W.guard(0); g0.place((W.SEC.x - 1.2, W.SEC.y + 0.8, 0), 200); g1 = W.guard(1); g1.place((W.SEC.x - 3.6, W.SEC.y + 0.9, 0), 160)
    sw = W.sword('Sword', (W.SEC.x - 1.6, W.SEC.y + 1.6, 1.0), None, (0, math.radians(-60), 0))
    for i in range(3): n = W.neighbour(i); n.place((W.SEC.x - 7 + i * 1.3, W.SEC.y - 2.4, 0), 180)
    LP.cam_key(cam, 1, Vector((W.SEC.x - 0.5, W.SEC.y - 7.5, 1.7)), Vector((W.SEC.x - 0.3, W.SEC.y + 2.0, 1.4)), lens=20)
elif which == 'xray':
    sc = W.security(); W.xray_skeleton(sc['screen'])
    LP.cam_key(cam, 1, sc['screen'].location + Vector((0, -1.5, 0.05)), sc['screen'].location, lens=30)
elif which == 'kit':
    k = W.kitchen(); k['door'].rotation_euler.z = math.radians(100); y = W.you(); y.place(k['origin'] + Vector((-1.4, 0.6, 0)), 150)
    m = W.mervin(); m.place(k['origin'] + Vector((0.2, 1.0, 0)), 190)
    LP.cam_key(cam, 1, k['origin'] + Vector((-1.2, -3.2, 1.5)), k['origin'] + Vector((-1.7, 1.2, 1.4)), lens=22)
elif which == 'gate':
    gt = W.gate(); gt['plane'].bend(1, 12); m = W.mervin(); m.place(W.GATE + Vector((0.5, 5.8, 0)), 0)
    LP.cam_key(cam, 1, W.GATE + Vector((-1.5, -4.5, 1.8)), W.GATE + Vector((2.0, 14.0, 3.0)), lens=20)
elif which == 'plane':
    gt = W.gate(); gt['plane'].bend(1, 18)
    LP.cam_key(cam, 1, W.GATE + Vector((4, 4, 2.0)), W.GATE + Vector((4, 24, 3.0)), lens=18)
LP.finish(); s.frame_set(1)
out = os.path.join(os.path.dirname(HERE), 'renders', f'test_{which}.jpg'); T.render(out); print('wrote', out)
