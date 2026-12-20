import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
s = B.reset(spp=12, pct=50, blur=False); s.render.resolution_x = 1600; s.render.resolution_y = 1000
W.sky(clouds=False)
T.box('floor', (40, 40, 0.2), (0, 0, -0.1), W.deck_mat())
h = W.hero(); h.at(1, (0, 0, 0), 0, 'wave_a', 'grin')
g = W.greg(); g.at(1, (1.6, 0, 0), 0, 'stand', 'smile'); cb = W.clipboard('cb'); W.hold(g, cb, 'L', (0, -0.3, -0.85), (1.2, 0, 0))
g.pose(la=(50, 5), le=70); g.key(1)
lg = W.lifeguard(); lg.at(1, (-1.6, 0, 0), 0, 'stand', 'flat'); rt = W.rescue_tube('rt'); W.hold(lg, rt, 'R', (0, 0, -0.85), (0, 0, 0))
for i in range(4):
    k = W.kid(i); k.at(1, (3.2 + i * 1.1, 0, 0), 0, 'cheer' if i % 2 else 'stand', 'smile')
gu = W.guest(1); gu.at(1, (-3.2, 0, 0), 0, 'idle', 'smile')
ff = W.flipflop('ff'); ff.location = (-1.0, -1.0, 0.02)
n = W.nachos('nach', (0.8, -1.2, 0))
B.cam((1.0, -8.5, 1.5), (1.0, 0, 1.0), lens=35)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'lineup.jpg'))
