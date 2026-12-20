import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
which = sys.argv[-1]
s = B.reset(spp=12, pct=30, blur=False)
W.sky()
H = W.park(detail=0.5)
h = W.hero(); T.anim_setup(40)
S = W.SLIDE; m = S['marks']; print('MARKS', {k: round(v, 1) for k, v in m.items()}, 'L', round(S['L'], 1))
sx = {'drop': m['drop_end'] * 0.55, 'top': m['loop_top'], 'run': m['loop_end'] + 3}[which]
W.ride(h, 1, 2, sx, sx + 0.1)
p, t, n = W.at_s(sx)
cam = {'top': lambda: B.cam(Vector((1.2, 22.5, 9.5)), p, lens=30), 'drop': lambda: B.cam(p + Vector((3, -9, 1)), p, lens=40), 'run': lambda: B.cam(p + Vector((5, -6, 3)), p, lens=35)}[which]()
s.frame_set(1)
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', f'ride_{which}.jpg'))
