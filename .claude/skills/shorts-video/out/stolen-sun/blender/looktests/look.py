"""Look tests: look.py -- cloud|giants|baby [pct]"""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
k = sys.argv[sys.argv.index('--') + 1]; pct = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 45
if k == 'cloud':
    s = W.setup('cloud', 8, pct); T.anim_setup(10); W.cloudland(); m = W.me(); m.at(1, (0, 2, W.cz(0, 2)), 25, 'idle', 'open'); m.at(10, (0, 2, W.cz(0, 2)), 25, 'idle'); cam = T.camera((1.2, -4.2, 1.7), (0, 12, 4.2), 25); W.light('k', (-2, -2, 3), 60, '#ffd9a8', .5)
elif k == 'giants':
    s = W.setup('castle', 8, pct); T.anim_setup(10); W.cloudland(); g = W.giant('g0', 34, 'guard', 0); g.at(1, (-13, 40, 0), 12, 'stand', 'sleep'); g2 = W.giant('g1', 32, 'guard', 1); g2.at(1, (13, 42, 0), -12, 'stand', 'sleep'); m = W.me(); m.at(1, (0, 0, W.cz(0, 0)), 180, 'idle', 'open'); cam = T.camera((2.4, -8, 1.9), (0, 34, 15), 25)
elif k == 'street':
    s = W.setup('city', 8, pct); T.anim_setup(10); W.city(10, i=(-3, 2), j=(-1, 7), seed=5, folk_=40); W.state(None, 1, 1, 1); m = W.me(); m.at(1, (.6, -26, 0), 15, 'idle', 'flat'); cam = T.camera((2.2, -34, 1.7), (0, 20, 9), 25); W.warm_lights([(-9, -20, 5), (9, -8, 5), (-9, 12, 5)])
elif k == 'harbour':
    s = W.setup('city', 8, pct); T.anim_setup(10); W.city(10, i=(-5, 4), j=(-1, 6)); W.state(None, 1, 1, 1); cam = T.camera((-60, -190, 6), (10, 0, 46), 25)
else:
    s = W.setup('nursery', 8, pct); T.anim_setup(10); W.cloudland(); b = W.giant('b', 60, 'baby'); b.sit_at((0, 46, 1), 0, 'sit', 1, 'worried', la=(62, 20), ra=(62, 20), le=50, re=50); su = W.sun((0, 22, 17), 9, (0, -40, 12), 3.0); W.light('sl', (0, 12, 17), 60000, '#ffc24a', 6); m = W.me(); m.at(1, (0, -28, W.cz(0, -28)), 180, 'idle', 'open'); cam = T.camera((3, -38, 3), (0, 30, 26), 25)
s.frame_set(1); W.finish(); A.lean_paths(s); os.makedirs(os.path.join(W.HERE, '..', 'renders', 'look'), exist_ok=True); T.render(os.path.join(W.HERE, '..', 'renders', 'look', k + '.jpg'))
