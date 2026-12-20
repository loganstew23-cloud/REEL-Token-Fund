"""SHOT 08 (24.45-27.06 s): I don't really say much. Tall guys don't have to.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
SCHOOL HALLWAY, at my locker. Close: me (m3) lean a shoulder on the blue lockers ('cool'), a girl (girl 0) in front of me talks
fast (head bobbing, hands going, mouth snapping). I say nothing: 'meh', one slow nod on "say much" (fr 9-15); on "Tall guys
don't have to" a slow smirk ('chill', fr 19) and I look away down the hall, chin up; she trails off and melts ('happy').
Camera: low-angle hero shot over her shoulder, slow push-in on my face, 50 mm, shallow DOF."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 31; KEYF = dict(a=6, b=13, c=27)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
K.lean_interior(s)
W.sky(clouds=False)
W.hallway()
K.hallway_lights(k=0.55, near=(-305, -290)); K.sealed_room()
bpy.context.view_layer.update(); K.cull_hall(lambda y: y > -302.5)   # behind the camera: not rendered
T.anim_setup(FRAMES)

# ---- me: right shoulder on the W lockers (face x -1.9), facing down the hall (-Y)
HY = -298.7                            # lockers behind me (classroom doors at y -301.3 / -296.0)
ME = (-1.07, HY, 0)
me = W.hero(3)
LEAN = dict(la=(-4, 4), ra=(-4, 3), le=8, re=6, body=(-3, 0, -9), rl=(-4, -2), rk=4, ll=(6, 6), lk=8)
def m(f, head, expr=None, **o):
    d = dict(LEAN); d.update(o); me.at(f, ME, 6, 'stand', expr, head=head, **d)
m(1, (8, 20, 4), 'meh')
m(6, (8, 22, 5))
m(9, (6, 22, 5))                       # "say much": one slow nod
m(12, (20, 20, 6))
m(15, (6, 21, 5))
m(18, (7, 20, 5))
m(20, (4, 10, 6), 'chill')             # the smirk...
m(24, (-9, -30, 8))                    # ...and I look away down the hall, chin up
m(26, (-8, -27, 7))
m(FRAMES, (-8, -28, 7))

# ---- the girl talking fast in front of me
g = W.girl(0)
GL = (-0.3, HY - 0.78, 0)
gz = K.face_to(GL, (ME[0], ME[1])) + 62     # body half turned to the camera, head turned to me: we see her chatter
# (her LEFT arm is the one nearer the camera: small moves only, so it never crosses my body; the far right arm does the big talk)
GEST = [dict(la=(8, 5), le=20, ra=(30, 45), re=120), dict(la=(5, 4), le=15, ra=(15, 70), re=90),     # hands UP by her face, never
        dict(la=(10, 6), le=25, ra=(40, 30), re=130), dict(la=(5, 4), le=15, ra=(20, 60), re=100)]    # reaching across my body
for k, f in enumerate(range(1, 22, 2)):
    gst = GEST[k % 4]
    g.at(f, GL, gz + 3 * math.sin(k), 'stand', None, head=(-14 + (5 if k % 2 else -3), -48, 6 * math.sin(k * 1.7)), body=(3, 0, 0), **gst)
K.talk(g, 1, 21, step=2, a='open', b='grin')
g.at(23, GL, gz, 'stand', 'open', head=(-16, -50, 0), la=(10, 6), le=30, ra=(40, 20), re=70)          # trails off as I look away
g.at(26, GL, gz, 'stand', 'happy', head=(-12, -46, -14), la=(6, 6), le=20, ra=(62, -18), re=128)     # melts: hand to her cheek, head tilt
g.at(FRAMES, GL, gz + 4, 'stand', None, head=(-12, -44, -17), la=(6, 6), le=20, ra=(64, -20), re=132, body=(0, 0, -3))

# ---- camera: low angle over her shoulder, slow push-in on my face
cam = B.cam((0, 0, 0), (0, 0, -1), lens=50)
HEAD = Vector((ME[0] - 0.08, HY, 1.72))
for f, d, z, lens in [(1, 3.4, 0.9, 36), (16, 3.05, 0.93, 40), (FRAMES, 2.6, 0.98, 46)]:
    a = rad(-22); c = Vector((HEAD.x + d * 0.3, HY - d * 0.95, z))
    LOOK = HEAD + Vector((0.32 - 0.004 * f, -0.25, -0.1))    # frame both: my face left of centre, her chatter on the right
    T.cam_key(cam, f, c, LOOK, lens=lens, focus=(c - HEAD).length, fstop=2.8)

B.finish()
K.render_block(s, mode, KEYF, __file__)
