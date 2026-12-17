"""Approval look frame: Maple Street, tiny me (month 0) on the sidewalk, the friends and the town laughing and pointing."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
import toolkit as T, blocky as B
s = B.reset(spp=16, pct=50, blur=False)
W.sky()
W.town(detail=1.0, downtown_on=True, school_on=False, x0=-80, x1=160)
y = 6.2; z = 0.12
h = W.hero(0); h.at(1, (2.0, y, z), -10, 'pockets', 'meh', head=(8, 0, 0))
for i, (x, rz, p, e) in enumerate([(0.7, -35, 'point', 'grin'), (3.3, 30, 'clap_a', 'happy'), (4.3, 35, 'point', 'grin')]):
    W.friend(i).at(1, (x, y + 0.5, z), rz, p, e)
W.extras([('townie', 1, (-0.6, y + 1.3, z), -25, 'point', 'grin'), ('townie', 4, (6.4, y - 0.2, z), 60, 'clap_a', 'happy'),
          ('townie', 2, (-3.6, 8.8, 0), -20, 'point', 'grin'), ('girl', 1, (7.6, y + 0.8, z), 50, 'facepalm', 'happy')], 1, 1)
B.cam((2.3, 1.4, 1.25), (2.2, 8, 1.45), lens=24, focus=5.0, fstop=4)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'street.jpg'))
