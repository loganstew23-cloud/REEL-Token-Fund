"""SHOT 08 (29.19-32.85 s, F44): Then this spring, the wind blew in from the next town over.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
HILLS. Drone over the town's north edge (the flower town sits 34 m up on the plateau, so a tower-height camera only grazed it),\nlooking NORTH up the green hills and the flower town
on the far hilltop (pastel houses, flower fields, the windmill turning). Wind: hillside trees lean and sway, a flag on the hillside\nripples, petals and leaves blow past the lens. On "wind blew" (f20-23) a HUGE yellow POLLEN CLOUD swells up over the hilltop behind
the flower town and rolls toward us, growing, pollen dots drifting ahead of it; by the end it fills the top of the frame and the
first pollen dots slide past the lens ("next town over", f32-38). Camera: slow drone push forward + slight rise, 36 -> 30 mm (24 mm made the flower town a speck), haze."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 44; KEYF = dict(a=8, b=24, c=42)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=40, azim=-20)
W.town(street_on=False, next_town_on=True, statue_on=False)
K.flower_patches([(-10, 195, 50, 26), (45, 190, 46, 30), (15, 172, 40, 22), (70, 178, 30, 30), (-40, 182, 34, 24), (30, 160, 26, 14)])
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- wind: hillside trees lean + sway, a flag, the windmill turns
trees = []
for k, (x, y) in enumerate([(6, 98), (19, 104), (34, 95), (44, 110), (-6, 112), (27, 124), (12, 132), (40, 140), (-14, 128), (52, 122)]):
    t = BT.tree(f'hill_tree{k}', (x, y, W.hill_z(x, y) - 0.1), h=6.5 + (k % 3), seed=k + 5)
    t.rotation_euler = (rad(5), 0, 0); K.sway(t, 1, FRAMES, per=7 + k % 3, amp=4.0 + (k % 2) * 2, axis=0, seed=k); trees.append(t)
fl, segs = K.flag('hill_flag', (30.0, 150.0, W.hill_z(30, 150) - 0.1), h=8.0, w=3.6, ht=2.1, c='#2e86de')
K.flutter(segs, 1, FRAMES, per=4, amp=16, yaw=-35)          # blows toward the camera side (-Y), face still readable
hub = W.H['windmill']
for f, a in ((1, 0), (FRAMES, 200)):
    hub.rotation_euler = (0, rad(a), 0); hub.keyframe_insert('rotation_euler', frame=f)

# petals + leaves blowing past the lens all shot; pollen dots from f30
cols = ['#ff6fa5', '#ffd23f', '#ffffff', '#b57bff', '#5cbf45']
for i, c in enumerate(cols):
    K.drifters(f'petal{i}_', 5, 1, FRAMES, ((12, 108, 34), (36, 124, 50)), ((16, 62, 38), (34, 70, 47)), K.petal_mat(c),
               size=(0.07, 0.14), seed=10 + i, shape='petal')
K.drifters('pdot', 40, 28, FRAMES, ((8, 112, 32), (42, 150, 54)), ((17, 66, 39), (33, 74, 48)), W.pollen_mat(), size=(0.04, 0.1), seed=7)

# ---------------------------------------------------------------- the POLLEN CLOUD: swells over the hilltop, rolls toward us
pc = W.pollen_cloud('pollen', (10, 340, 14), size=70.0, n=18, seed=4, dots=140)
for f, loc, sc in ((1, (10, 345, 6), 0.35), (14, (10, 340, 18), 0.5), (21, (10, 325, 30), 0.75), (30, (10, 285, 34), 1.0),
                   (38, (14, 235, 34), 1.2), (44, (16, 205, 34), 1.45)):
    A.key_obj(pc, f, loc=loc, scale=sc)
K.sway(pc, 1, FRAMES, per=10, amp=2.0, axis=2, seed=3)          # billowing

# ---------------------------------------------------------------- camera: slow drone push forward + slight rise
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1,  Vector((24.5, 58.0, 40.0)), Vector((32.0, 250.0, 34.0)), lens=36)
T.cam_key(cam, 22, Vector((24.2, 64.0, 42.0)), Vector((31.0, 250.0, 38.0)), lens=34)
T.cam_key(cam, FRAMES, Vector((23.9, 71.0, 44.5)), Vector((28.0, 250.0, 48.0)), lens=30)

B.finish()
A.linear([pc, hub])
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
