import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B
which = sys.argv[sys.argv.index('--') + 1]; pct = int(sys.argv[-1])
s = B.reset(spp=12, pct=pct); W.lava_sky(); T.anim_setup(24)
W.lava(1, 24); W.giant(); H = W.hand(crowd_n=300 if which != 'wide' else 400); W.smoke_clouds(centre=(0, -400, 0))
W.bubbles('bub', (60, -120), n=10, f0=1, f1=24, r=80)
if which == 'wide':
    cam = B.cam((130, 560, 190), (0, -150, 80), lens=22)
elif which == 'wrist':
    t = W.toby(); t.place((H['shack'].x - 3, H['shack'].y - 4, 0.4), 0); t.root.parent = H['root']; t.at(1, None, None, 'wave_a', 'grin')
    for i in range(4):
        f = W.folk(i); f.place((H['shack'].x - 8 + i * 4, H['shack'].y - 9, 0.4), 180 + i * 10); f.root.parent = H['root']
    cam = B.cam(tuple(H['root'].matrix_world @ Vector((-4, -44, 2.6))), tuple(H['root'].matrix_world @ Vector((3, -34, 1.4))), lens=32)
    cam.data.dof.use_dof = False
else:
    m = W.mayor(); m.root.parent = H['root']; m.place(tuple(H['balcony']), 0); m.at(1, None, None, 'cheer', 'grin')
    for i in range(3):
        rch = W.rich(i); rch.root.parent = H['root']; rch.place((H['balcony'].x - 6 + i * 3, H['balcony'].y + 12, 0.4), 30 * i); rch.at(1, None, None, 'cheer', 'grin')
    cam = B.cam(tuple(H['root'].matrix_world @ Vector((36, 262, 9))), tuple(H['root'].matrix_world @ Vector((22, 281, 14))), lens=24)
    cam.data.dof.use_dof = False
cam.data.clip_end = 30000
B.finish(); s.frame_set(1)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', f'{which}.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True)
T.render(out); print('wrote', out)
