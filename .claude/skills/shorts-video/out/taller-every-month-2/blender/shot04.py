"""SHOT 04 (10.10-14.02 s): School still makes me show up. I just watch class through the window.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
CLASSROOM (W2.classroom, day). Kids sit at their desks facing the board (east); the teacher stands in front of the class facing the
board, pointing at it and talking non-stop, her back to the window. My huge face (12 m giant sunk outside so only the head is at
window height) fills the north-west window, eyes half-lidded ('meh'). "show up" (f13-21): the kids slowly turn their heads to the
window, one by one; on "up" (f21) the front kid drops his pencil (it bounces on the desk and falls). "watch class": tiny head tilt.
"window" (f40-41): I blink (eyes shut 2 frames), then a tiny bored smirk ('chill'). The teacher never looks.
Camera: inside by the board, slow push toward the window."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
import bpy
from mathutils import Vector
W = W2.W; T, B = W2.T, W2.B
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # world2 puts Part 1's folder (its own kit_q1) first
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 47; KEYF = dict(a=8, b=23, c=43)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
OX, OY = 0.0, -400.0
H = W2.classroom((OX, OY, 0.0))
K.chairs_fix()
for o in bpy.data.objects:      # desks 0.2 m east: the seated kids' thighs went through the desk tops
    if o.name.startswith(('desk', 'dleg')) and o.name[4:5].isdigit() or o.name.startswith('dleg'): o.location.x += 0.2
WIN = Vector((OX - 4.6, OY + 1.6, 1.8))
me = W2.giant(12); U = me.U
teacher = H['teacher']; kids = H['kids']
pencil = B.empty('pencil')
T.cyl('pencil_body', 0.012, 0.012, 0.17, (0, 0, 0), B.mat('PencilYellow', '#f5c518', rough=0.5), seg=6).parent = pencil
T.cyl('pencil_tip', 0.012, 0.002, 0.03, (0, 0, -0.1), B.mat('PencilWood', '#e9c79a', rough=0.7), seg=6).parent = pencil
T.cyl('pencil_eraser', 0.0125, 0.0125, 0.025, (0, 0, 0.097), B.mat('Eraser', '#f28b9b', rough=0.7), seg=12).parent = pencil
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- me: face in the window, sunk into the lawn
NECK_Z = 0.32
ROOT = (OX - 4.5 - 1.86, OY + 1.6, NECK_Z - 4.0 * U)
def face(f, expr=None, head=(0, 0, 0)):
    me.at(f, ROOT, 90, 'stand', expr, head=head)
face(1, 'meh', head=(4, 0, 0))
face(12, None, head=(5, -2, 1))
face(22, None, head=(6, 3, -2))
face(31, None, head=(8, 5, -6))         # "watch class": tiny head tilt
face(39, None, head=(8, 5, -6))
me.face(40, 'sleep'); me.face(42, 'chill')       # "window": blink, then a tiny bored smirk
face(43, None, head=(6, 4, -4))
face(FRAMES, None, head=(6, 4, -4))

# ---------------------------------------------------------------- kids at their desks, heads turn to the window one by one
DESK = dict(la=(62, 4), ra=(62, 4), le=40, re=40)
order = [7, 4, 6, 1, 8, 3, 5, 0, 2]
for k, c in enumerate(kids):
    x, y = H['desks'][k]; seat = (x - 0.62, y, 0.475)
    rel = K.face_to(seat, WIN) - 90.0; rel = (rel + 180) % 360 - 180
    hd = max(-80, min(80, rel * 0.75)); tw = max(-22, min(22, rel - hd))
    t0 = 12 + 2 * order.index(k) // 2 + (order.index(k) % 3)
    c.sit_at(seat, 90, 'sit', 1, 'smile', **DESK, head=(4, 0, 0))
    c.sit_at(seat, 90, 'sit', t0, None, **DESK, head=(6, 0, 0))
    c.sit_at(seat, 90, 'sit', t0 + 4, 'open', **dict(DESK, la=(50, 10), le=30), head=(-6, hd * 0.85, 0), body=(0, tw * 0.8, 0))
    c.sit_at(seat, 90, 'sit', t0 + 6, None, **dict(DESK, la=(50, 10), le=30), head=(-8, hd, 0), body=(0, tw, 0))
    c.sit_at(seat, 90, 'sit', FRAMES, 'shock' if k % 3 == 1 else None, **dict(DESK, la=(50, 10), le=30), head=(-9, hd, 2), body=(0, tw, 0))

# the pencil: in kid 7's right hand on the desk, dropped on "up" (f21): bounces on the desk, falls to the floor
P0 = None
kid = kids[7]; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
hp = kid.hand_world('R')
dx, dy = H['desks'][7]
K.key_obj(pencil, 1, loc=(hp.x + 0.03, hp.y, 0.8), rot=(0, -70, 0))
K.key_obj(pencil, 20, loc=(hp.x + 0.03, hp.y, 0.8), rot=(0, -70, 0))
K.key_obj(pencil, 22, loc=(hp.x + 0.12, hp.y - 0.08, 0.785), rot=(0, -90, 30))
K.key_obj(pencil, 24, loc=(hp.x + 0.2, hp.y - 0.25, 0.86), rot=(40, -90, 60))
K.key_obj(pencil, 27, loc=(hp.x + 0.25, dy - 0.62, 0.02), rot=(90, -90, 110))
K.key_obj(pencil, 29, loc=(hp.x + 0.28, dy - 0.72, 0.05), rot=(90, -90, 140))
K.key_obj(pencil, 31, loc=(hp.x + 0.3, dy - 0.78, 0.015), rot=(90, -90, 150))

# ---------------------------------------------------------------- the teacher: facing the board, pointing, talking, never looks
TP = (OX + 1.95, OY - 0.4, 0.0)
for f, ra, hd, bd in ((1, (110, 6), (0, -14, 0), (0, 0, 0)), (8, (122, 10), (-4, -20, 4), (0, -6, 0)), (15, (104, 0), (2, -10, -3), (0, 4, 0)),
                      (22, (118, 14), (-2, -18, 2), (0, -4, 0)), (29, (100, -4), (0, -8, -4), (0, 6, 0)), (36, (120, 8), (-4, -16, 3), (0, -4, 0)),
                      (42, (108, 2), (0, -12, 0), (0, 2, 0)), (FRAMES, (112, 6), (-2, -14, 2), (0, 0, 0))):
    K.plant(teacher, f, TP, 90, 'point', None, ra=ra, re=4, la=(20, 30), le=80, head=hd, body=bd)
K.talk(teacher, 1, FRAMES, 'open', 'flat', 2)

# ---------------------------------------------------------------- camera: inside by the board, slow push toward the window
cam = B.cam((0, 0, 0), (0, 0, -1), lens=26)
T.cam_key(cam, 1, Vector((OX + 4.15, OY + 0.1, 1.62)), Vector((OX - 4.6, OY + 1.2, 1.55)), lens=30, focus=8.7, fstop=4)
T.cam_key(cam, FRAMES, Vector((OX + 3.75, OY + 0.25, 1.68)), Vector((OX - 4.6, OY + 1.4, 1.72)), lens=33, focus=8.4, fstop=4)

B.finish()
s.cycles.diffuse_bounces = 1; s.cycles.use_light_tree = False      # render cost: closed room, 3 lights (93 s -> under 90 s)
K.render_block(s, mode, KEYF, __file__)
