"""Approval look frame (shot 01, f1): me in front of the donut shop on the town square, donut in hand, 'ah...' build-up."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
import toolkit as T, blocky as B, blocky_town as BT
from mathutils import Vector
pct = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 50
s = B.reset(spp=24, pct=pct, blur=False)
W.sky()
W.town(street_on=False, next_town_on=True)
c = W.me(); c.at(1, (-12.6, 14.2, 0.05), -6, 'ah', 'ah', ra=(80, 0, -42), re=12)
d = W.donut('donut', 0.11); BT.hold(c, d, 'R', (0, 0, -1.32), (math.pi, 0, 0))
# donuts in the shop window
for k in range(6): W.donut(f'disp{k}', 0.1, ['#ff7eb3', '#7b4a2a', '#ffffff'][k % 3]).location = (-17.0 + k * 0.45 + (k > 2) * 0.2, 19.8, 0.95 + (k > 2) * 0.5)
W.extras([(0, (-16.5, 17.0, 0.05), 20, 'stand', 'smile'), (2, (-9.2, 17.6, 0.05), -30, 'stand', 'smile'),
          (5, (-6.0, 10.0, 0.05), 60, 'stand', 'flat')], 1, 1)
B.cam((-12.0, 12.05, 1.32), (-12.5, 14.2, 1.45), lens=30, focus=2.2, fstop=3.2)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'hook.jpg'))
