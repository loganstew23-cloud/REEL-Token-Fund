"""SHOT NN (t0-t1 s): <the narration sentence>.  usage: /opt/bpy/bin/python shotNN.py -- a|b|c|anim|<frame> [pct] [spp]
Copy to out/<slug>/blender/shotNN.py; FRAMES = round(shot length * 12)."""
import sys, os, math
SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')   # out/<slug>/blender -> skill/blender
sys.path.insert(0, SKILL); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import toolkit as T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 48
FRAMES = 48; KEYF = dict(a=1, b=24, c=FRAMES)

s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct
T.set_ground(T.rolling_hills())                       # the video's world (put the shared world in out/<slug>/blender/world.py)
T.sky(elev=34, azim=0, strength=0.45); sun = T.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
ter = T.terrain(size_x=800, y0=-400, y1=400, step=4)
hero = T.character('hero', h=1.6, body=(0.2, 0.4, 0.8), hat=(0.8, 0.2, 0.2))
T.anim_setup(FRAMES)
for f, x in [(1, 0.0), (FRAMES, 2.0)]:                # act out the sentence: every verb visibly animated
    hero.place((x, 0, T.height(x, 0)), rot_z=0); hero.expr('smile'); hero.key(f)
T.key_light(Vector((0, 0, 1)), (0.6, -1.0, 0.8), dist=20, size=12, energy=9000)
cam = T.camera(Vector((1.0, -7.0, 1.6)), Vector((1.0, 0, 1.0)), lens=28)
T.smooth_keys()

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
