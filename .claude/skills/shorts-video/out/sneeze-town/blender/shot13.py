"""SHOT 13 (45.05-47.01 s, F24): Nobody goes outside anymore.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]
Aerial over the empty SOUTH STREET the day after the town-wide sneeze: the giant (10x) mailboxes tower in front of every house,
the giant cat lies in a loaf on the neighbour roof (its head follows the pigeon, slow blink, tail flick), a giant pigeon struts
down the middle of the road toward the giant donut lying in the street, the giant bee buzzes between two houses, and not a
single person is outside: one window's curtain twitches open, a resident peeks out ("outside", f10) and it snaps shut.
Camera: slow drone drift (forward + down + a slight yaw), 22 mm.
Words: Nobody f3, goes f7, outside f10, anymore f16."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 24; KEYF = dict(a=3, b=11, c=20)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.ground(fields=False)
W.south_street()
SQUARE = os.environ.get('SQ', '0') == '1'
if SQUARE: W.square(statue_on=True)
# back row (south of the street houses) so the aerial's upper frame isn't an empty field
for k, x in enumerate((-30, -10, 10, 30, 50)):
    wc, rc = BT.HOUSE_COLS[(k + 3) % len(BT.HOUSE_COLS)]; BT.house(f'q4_back{k}', (x, -66, 0), 0, wc, rc, w=11, seed=k + 7)
    BT.tree(f'q4_btree{k}', (x + 9, -63, 0), h=6.5, seed=k + 11)

# ---- the giants (continuity: grown things stay grown)
K.giant_mailboxes(10.0)
cat = K.roof_cat('gcat', 10.0, rot=160, dy=0.2, z=4.85)
pig = W.pigeon('gpigeon', 10.0)
bee = W.bee('gbee', 10.0)
don = K.giant_donut('gdonut', (11.0, -28.3, 0.03), 1.1, rot_z=15)
gn = W.gnome('ggnome', 4.5); gn.location = (36.5, -39.2, 0.0); gn.rotation_euler = (0, 0, rad(200))
# one house (x 8) keeps watch from behind its curtains: window local x -3.6 -> world x 11.6 (house rotated 180, front y -42)
cw = K.curtain_window('cw', (6.8, -41.92, 1.6), 1.3, 1.1, '#f4d03f', f_open=9, f_close=18)

T.anim_setup(FRAMES)

# ---- pigeon struts east down the road toward the donut (and the camera)
K.pigeon_walk(pig, 1, FRAMES, (19.5, -29.3, 0.03), (15.0, -29.8, 0.03), step=4)

# ---- bee buzzes in the gap between house x 8 and the neighbour house (x 13.5 .. 18.5), lazy loop + bob
br = bee['root']
for f in range(1, FRAMES + 2, 2):
    t = (f - 1) / FRAMES
    br.location = (16.0 + 1.3 * math.sin(t * 2 * math.pi * 0.9), -43.5 + 1.0 * math.cos(t * 2 * math.pi * 0.9), 7.9 + 0.45 * math.sin(t * 2 * math.pi * 2.2))
    br.rotation_euler = (rad(6 * math.sin(f)), rad(8 * math.sin(f * 0.7)), rad(135 + 25 * math.sin(t * 2 * math.pi * 0.9)))
    br.keyframe_insert('location', frame=f); br.keyframe_insert('rotation_euler', frame=f)
W.flap(bee, 1, FRAMES + 1, per=1, amp=55)

# ---- cat: head tracks the pigeon, slow blink on "anymore", tail flick
ch, tail = cat['head'], cat['tail']
for f, yaw, nod in ((1, 58, 8), (8, 54, 10), (14, 50, 12), (FRAMES, 45, 12)):
    ch.rotation_euler = (rad(nod), 0, rad(yaw)); ch.keyframe_insert('rotation_euler', frame=f)
K.cat_blink(cat, 15, 19)
for f, a in ((1, 0), (5, 25), (9, -10), (13, 28), (18, -5), (FRAMES, 18)):
    tail.rotation_euler = (0, rad(a), rad(a * 0.4)); tail.keyframe_insert('rotation_euler', frame=f)

# ---- camera: slow drone drift (forward + down + slight yaw to the right)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=22)
T.cam_key(cam, 1,      Vector((4.2, -17.0, 17.5)), Vector((17.0, -42.0, 0.5)), lens=22)
T.cam_key(cam, 12,     Vector((5.3, -18.0, 16.8)), Vector((17.4, -42.4, 0.5)), lens=22)
T.cam_key(cam, FRAMES, Vector((6.4, -19.0, 16.1)), Vector((17.8, -42.8, 0.5)), lens=22)

B.finish()
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
