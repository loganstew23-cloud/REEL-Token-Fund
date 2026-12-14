"""Cast lineup for fit checks: python lineup.py -- front|side|back [pct] [names...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
view = argv[0] if argv else 'front'; pct = int(argv[1]) if len(argv) > 1 else 60
s = B.reset(spp=16, pct=pct, blur=False); B.sunny(elev=40, azim=-30, energy=3.2)
s.render.resolution_x, s.render.resolution_y = 2160, 1080
T.box('Floor', (60, 20, 0.2), (0, 0, -0.1), B.mat('Fl', '#d9d4ca')); T.box('Shelf', (60, 1.2, 0.2), (0, 0, 2.2), B.mat('Fl', '#d9d4ca'))
cast = [W.louis()] + [W.worker(i) for i in range(6)] + [W.rich(i) for i in range(6)] + [W.captain()]
exprs = ['smile', 'grin', 'open', 'scream', 'worried', 'angry', 'sleep', 'smirk', 'tired', 'shock', 'happy', 'frown', 'yell', 'determined']
for k, c in enumerate(cast):
    c.at(1, (-6.6 + (k % 7) * 2.2, 0, 2.3 if k >= 7 else 0), {'front': 0, 'side': 90, 'back': 180, 'q': 35}[view], 'stand', exprs[k % len(exprs)] if view != 'front' or k else 'smile')
zc = float(os.environ.get('ZC', 2.2)); band = os.environ.get('BAND')
cam = B.cam((0, -30, zc), (0, 0, zc), lens=50); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 15.6
s.render.resolution_x, s.render.resolution_y = (4000, 640) if band else (2400, 1000)
s.frame_set(1); out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'renders', 'look', f'lineup_{view}{"_" + band if band else ""}.jpg')
T.render(out); print('wrote', out)
