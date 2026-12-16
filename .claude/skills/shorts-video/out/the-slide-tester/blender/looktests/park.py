import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
pct = int(sys.argv[-2]) if len(sys.argv) > 2 else 40; spp = int(sys.argv[-1]) if len(sys.argv) > 2 else 12
s = B.reset(spp=spp, pct=pct, blur=False)
W.sky()
H = W.park()
h = W.hero(); h.at(1, (0.8, 13.2, 0), 175, 'stand', 'open', head=(-28, 0, 0), la=(10, 10), ra=(10, 10))
g = W.greg(); g.at(1, (2.4, 12.4, 0), 200, 'point', 'grin', ra=(120, 10), head=(-25, 0, 0)); cb = W.clipboard('cb'); W.hold(g, cb, 'L', (0, -0.3, -0.85), (1.2, 0, 0))
lg = W.lifeguard(); lg.sit_at(Vector((12.6, 6.0, 2.11)), 90, 'sit', f=1, expr='flat')
for i in range(6):
    k = W.kid(i); k.at(1, (10.4 + (i % 2) * 2, 31 + i * 1.3, 0), 160, 'stand' if i % 2 else 'idle', 'smile')
cam = B.cam((3.2, 4.0, 1.2), (0.2, 22.0, 10.5), lens=20)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'park.jpg'))
