"""Look test of every set: one scene, several cameras -> renders/look/set_*.jpg"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look')
pct = 30
s = B.reset(spp=10, pct=pct, blur=False)
W.sky()
W.town(detail=1.0)
W.bedroom(); W.barber_shop(); W.hallway()
W.truck('truck', (20, -2.2, 0), 90)
W.ladder('lad', (-136, 14, 0.05), 3.0)
h = W.hero(1, 'h_bed'); bf = W.H['bed_foot']; h.lie_at(Vector((bf.x, bf.y - 0.2, 0.55)), 0, f=1, expr='open')
b = W.hero(0, 'h_barb'); b.sit_at(W.H['booster_top'], 180, 'sit', f=1, expr='meh')
bb = W.barber(); bb.at(1, (80.7, 300.6, 0), 150, 'stand', 'grin')
cams = {
 'bedroom_marks': ((0.9, 301.6, 1.25), (0.35, 297.9, 1.9), 22),
 'bedroom_bed':   ((-1.2, 298.6, 1.7), (1.7, 300.5, 0.6), 24),
 'barber':        ((78.3, 298.2, 1.55), (80.0, 301.3, 1.0), 26),
 'hallway':       ((0.0, -313.0, 1.6), (0.0, -290, 1.3), 24),
 'house':         ((3.0, -3.0, 2.4), (2.0, 20, 2.4), 26),
 'downtown':      ((70.0, -3.0, 2.0), (95, 14, 3.0), 28),
 'school':        ((-118, -2.0, 2.2), (-133, 25, 3.0), 26),
}
for k, (loc, look, lens) in cams.items():
    c = B.cam(loc, look, lens=lens); bpy.context.scene.camera = c
    T.render(os.path.join(OUT, f'set_{k}.jpg'))
