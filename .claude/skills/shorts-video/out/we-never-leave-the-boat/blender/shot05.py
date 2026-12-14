"""SHOT 05 (16.69-19.87 s): I'm Louis, and I live in the poorest part. The boiler room.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
Boiler room, hot orange light. Louis, facing the roaring furnace, spins round to camera and waves with a tired grin ("I'm Louis"),
then wipes the sweat off his brow ("the poorest part") as the camera pushes in to a close-up. On "The boiler room" the camera
whips back and up to reveal the whole room: furnace roaring and sparking, two workers shovelling coal in rhythm, pipes, bunks
with a sleeper, Louis opening an arm to present it all."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 38; KEYF = dict(a=8, b=17, c=FRAMES)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
H = W.boiler_room(lit=True)                   # sets its own warm world
T.anim_setup(FRAMES)
K.fire_flicker(H, 1, FRAMES + 2, base=2600, amp=0.22, step=2)
K.sparks('spark', H['furnace_mouth'] + Vector((0, -0.1, 0.2)), 1, FRAMES, n=12)

# ---- Louis: turns from the furnace, waves, wipes his brow, presents the room
L = W.louis(); P0 = (1.7, -0.6, 0)
L.at(1, P0, 172, 'stand', 'flat', la=(30, 8), ra=(35, 8), le=40, re=40, head=(10, 0, 0))            # facing the fire
L.at(3, P0, 190, 'stand', None, la=(20, 8), ra=(25, 8), le=30, re=30, body=(4, -10, 0))            # anticipation
L.at(6, P0, -18, 'stand', 'grin', la=(0, 8), ra=(0, 14), le=10, re=10, body=(-3, 8, 0), head=(-4, 8, 0))   # spin round (overshoot)
L.at(8, P0, -8, 'wave_a', 'grin')                                                                   # "I'm Louis" - wave
L.at(10, P0, -8, 'wave_b', None); L.at(12, P0, -8, 'wave_a', None); L.at(14, P0, -8, 'wave_b', None)
L.at(16, P0, -8, 'stand', 'worried', la=(0, 6), ra=(130, 20, -30), re=0, head=(24, -8, -8), body=(6, 0, 0))   # hand on the brow, head bowed into it
L.at(19, P0, -8, 'stand', None, la=(0, 6), ra=(122, -2, -60), re=0, head=(20, 8, -2), body=(6, 0, 2))   # wipe across
L.at(22, P0, -8, 'tired', 'smile', ra=(10, 12, 0), re=20)                                          # flick the sweat, tired grin
L.at(26, P0, -8, 'tired', None, ra=(8, 10, 0), re=18, head=(20, 0, 10))
L.at(29, P0, -20, 'stand', 'grin', la=(0, 6), ra=(40, 70, 0), re=10, head=(-6, -15, 0), body=(0, -8, 0))   # "The boiler room": presents
L.at(FRAMES, P0, -22, 'stand', None, la=(0, 6), ra=(36, 74, 0), re=14, head=(-6, -18, 0), body=(0, -8, 0))
# drops of sweat flicked off on the wipe
Msw = B.mat('Sweat', '#bfe6ff', rough=0.05)
for i, (dx, dz) in enumerate(((0.25, 0.1), (0.35, 0.0), (0.18, -0.05))):
    d = T.sphere(f'sweat{i}', 0.035, (0, 0, 0), Msw, (1, 1, 1.3), seg=8, ring=6)
    for f, p, sc in ((18, (P0[0] + 0.1, P0[1] - 0.25, 1.52), 0.001), (21, (P0[0] + 0.1, P0[1] - 0.25, 1.52), 1.0),
                     (23, (P0[0] - 0.5 - dx, P0[1] - 0.3, 1.5 + dz), 1.0), (25, (P0[0] - 0.8 - dx, P0[1] - 0.35, 1.1 + dz), 0.001)):
        d.location = p; d.scale = (sc,) * 3; d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f)

# ---- workers shovelling coal in rhythm (dig at the pile -> swing -> throw into the furnace mouth)
def shoveller(i, loc, rot_dig, rot_throw, period=8, off=0, expr='tired'):
    w = W.worker(i)
    sh = W.shovel(f'wshovel{i}'); K.hold(w, sh, 'R', local=(0, -0.05, -0.85), rot=(rad(-15), 0, 0))
    f = 1 - off
    while f <= FRAMES + period:
        w.at(max(1, f), loc, rot_dig, 'shovel_dig', None)
        w.at(max(1, f + period // 2 - 1), loc, (rot_dig + rot_throw) / 2, 'shovel_dig', None, body=(10, 0, 0), lift=0.0)
        w.at(max(1, f + period // 2 + 1), loc, rot_throw, 'shovel_throw', None)
        f += period
    w.face(1, expr); w.face(18, 'frown'); return w
W1 = shoveller(0, (-3.0, 1.3, 0), 120, 215, 8, 0, 'tired')
W2 = shoveller(5, (-1.6, -0.6, 0), 95, 160, 8, 3, 'frown')
for k, f in enumerate(range(5, FRAMES, 4)):     # coal lumps flying from the shovels into the fire
    a = Vector((-2.2, 1.6, 1.4)) if k % 2 == 0 else Vector((-1.2, 0.3, 1.4))
    c = K.coal_lump(f'flycoal{k}', a, 0.13)
    for ff, p, sc in ((f - 1, a, 0.001), (f, a, 1), (f + 2, (a + H['furnace_mouth']) / 2 + Vector((0, 0, 0.8)), 1), (f + 3, H['furnace_mouth'] + Vector((0, 0.3, -0.2)), 0.001)):
        c.location = p; c.scale = (sc,) * 3; c.keyframe_insert('location', frame=max(1, ff)); c.keyframe_insert('scale', frame=max(1, ff))
# a sleeper in the bunks, another worker resting by the pipes
sl = W.worker(3, 'sleeper'); sl.place((-13.8, -6.2, H['bunks'][1].z + 0.35), 0); sl.root.rotation_euler = (rad(90), 0, rad(90)); sl.P('lie'); sl.face(1, 'sleep')
w3 = W.worker(2, 'rester'); w3.at(1, (-11.6, -0.6, 0), 70, 'tired', 'tired'); w3.at(20, (-11.6, -0.6, 0), 70, 'tired', None, head=(30, 0, 12))

# ---- camera: medium -> push in to a close-up of Louis -> whip back and up to reveal the room
W.extras(W.BOILER_CROWD[:4] + W.BOILER_CROWD[5:] + [('worker', 1, (-7.0, 3.3, 0), 110, 'stand', 'shovel_dig|shovel_throw', 'tired'),
         ('worker', 6, (-6.6, -2.7, 0), 30, 'stand', 'tired', 'tired'), ('worker', 2, (3.6, 2.1, 0), -30, 'stand', 'idle', 'tired')], 1, FRAMES)                  # more people (user 2026-12-14): the boiler room is packed
cam = B.cam((1.0, -4.4, 1.55), (1.7, -0.6, 1.25), lens=30, focus=3.8, fstop=4)
T.cam_key(cam, 1, Vector((0.9, -4.6, 1.5)), Vector((1.6, -0.6, 1.2)), lens=30, focus=4.0, fstop=4)
T.cam_key(cam, 12, Vector((1.35, -3.0, 1.45)), Vector((1.7, -0.6, 1.3)), lens=32, focus=2.4, fstop=4)
T.cam_key(cam, 25, Vector((1.55, -2.75, 1.42)), Vector((1.72, -0.6, 1.3)), lens=32, focus=2.15, fstop=4)   # close-up: head, shoulders, hand
T.cam_key(cam, 27, Vector((1.55, -2.95, 1.5)), Vector((1.6, -0.6, 1.25)), lens=31, focus=2.4, fstop=5)    # anticipation
T.cam_key(cam, 32, Vector((-3.0, -6.0, 3.0)), Vector((-1.4, 2.4, 1.4)), lens=18, focus=6.5, fstop=9)   # WHIP back: the room
T.cam_key(cam, FRAMES, Vector((-3.6, -6.4, 3.3)), Vector((-1.6, 2.4, 1.3)), lens=17, focus=7.0, fstop=9)

fl = bpy.data.lights.new('WideFill', 'AREA'); fl.energy = 1400; fl.size = 6; fl.color = (1.0, 0.66, 0.4)   # warm bounce for the wide reveal
fo = bpy.data.objects.new('WideFill', fl); T.link(fo); fo.location = (-6.5, -5.5, 6.5); T.aim(fo, Vector((-2.5, 1.5, 0.5)))

B.finish()
K.relinear()
B.shake(cam, 31, FRAMES, amp=0.005, freq=6)

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NN = os.path.basename(__file__)[4:6]
if mode == 'anim':
    T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
else:
    f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
    out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
