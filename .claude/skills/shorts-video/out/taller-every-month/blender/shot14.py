"""SHOT 14 (46.55-50.45 s): Month eighteen, twelve six, and I don't fit in my house anymore.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]
Hero house front. Me (m18, 4.55 m) on my knees at the open front door: my right arm squeezed in through the doorway, my face
squished on the wall beside it (the head is wider than the door). On "twelve six" I pull back out and stand up: my head pokes
up against the roof line. I turn round and on "don't fit in my house" sit down on the front lawn, legs out, and sigh ('tired').
MOM by the porch looks up at me, hands on her cheeks ('worried'). Camera: close on the squeeze, then pulls far back and up."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q4 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 47; KEYF = dict(a=6, b=22, c=42)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-60, x1=40)
for n in ('hh_b3',):                                # bush right of the porch would sit inside Mom
    o = bpy.data.objects.get(n)
    if o:
        for x in [o] + list(o.children_recursive): x.hide_render = True
me = W.hero(18); U = me.U
mom = W.mom()
T.anim_setup(FRAMES)

# front door wide open (inward) the whole shot: my arm is in it
H['door'].rotation_euler.z = rad(-100)

PX, PY = -3.3, 14.75                                 # pelvis spot while kneeling (right shoulder lines up with the door x -2.0)
KL = -0.38 * U                                       # kneel: knees on the lawn
# kneeling, torso leaned 45 deg, right arm reaching down-forward in through the doorway, left palm on the wall,
# cheek squished on the wall beside the door (my head is wider than the door), face turned to camera
SQ = dict(K.KNEEL, ll=(45, 4), rl=(45, 4), body=(45, 0, 0), ra=(95, -6), re=4, la=(125, 22), le=40, head=(-14, -62, 16), lift=KL)
# 1-12 squeezing: wiggle the arm in, face squished
me.at(1, (PX, PY, 0), 180, 'stand', 'tired', **SQ)
me.at(4, (PX, PY + 0.05, 0), 180, 'stand', None, **dict(SQ, body=(47, 0, -3), ll=(47, 4), rl=(47, 4), ra=(98, -9), head=(-6, -58, 20)))
me.at(7, (PX, PY, 0), 180, 'stand', 'worried', **dict(SQ, body=(44, 0, 3), ll=(44, 4), rl=(44, 4), ra=(92, -3), head=(-2, -66, 12)))
me.at(10, (PX, PY + 0.05, 0), 180, 'stand', None, **dict(SQ, body=(47, 0, -3), ll=(47, 4), rl=(47, 4), ra=(98, -9), head=(-6, -58, 20)))
me.at(12, (PX, PY + 0.04, 0), 180, 'stand', None, **SQ)
# 13-17 pull back out (anticipation forward, then yank back)
me.at(14, (PX, PY - 0.15, 0), 180, 'stand', 'meh', **dict(K.KNEEL, ll=(25, 4), rl=(25, 4), body=(25, 0, 0), ra=(60, 6), re=30, la=(50, 10), le=40, head=(-12, -20, 0), lift=KL))
me.at(17, (PX, PY - 0.2, 0), 180, 'stand', None, **dict(K.KNEEL, ll=(-4, 4), rl=(-4, 4), body=(-4, 0, 0), ra=(5, 8), re=15, la=(5, 8), le=15, head=(-4, -10, 0), lift=KL))
# 18-23 stand up (one knee first), head up by the roof line
me.at(20, (PX, PY - 0.2, 0), 180, 'stand', None, la=(20, 10), ra=(20, 10), le=30, re=30, ll=(63, 0), rl=(18, 0), lk=70, rk=60, body=(18, 0, 0), lift=-0.2 * U, head=(-6, 0, 0))
me.at(23, (PX, PY - 0.2, 0), 180, 'pockets', None, head=(-12, 0, 0), lift=0.02)
me.at(25, (PX, PY - 0.2, 0), 180, 'pockets', 'meh', head=(-4, -20, 0))
# 25-29 turn round (through facing the camera)
me.at(29, (PX, PY - 0.3, 0), 0, 'pockets', None, head=(4, 0, 0))
# 30-37 sit down on the lawn, knees up, forearms on the knees
SEAT = (PX, PY - 0.3, 0.0)
me.at(32, (PX, PY - 0.3, -0.45 * U), 0, 'stand', None, la=(30, 12), ra=(30, 12), le=30, re=30, ll=(84, 4), rl=(84, 4), lk=80, rk=80, body=(14, 0, 0), head=(8, 0, 0))
def SIT(b, la=45, le=45, **kw):
    d = dict(la=(la, 12), ra=(la, 12), le=le, re=le, ll=(118 + b, 6), rl=(118 + b, 6), lk=108, rk=108, body=(b, 0, 0)); d.update(kw); return d
me.sit_at(SEAT, 0, 'sit', f=35, **SIT(-10, 40, 40, head=(-6, 0, 0)))
me.sit_at(SEAT, 0, 'sit', f=37, **SIT(-12, 38, 40, head=(-10, 0, 0)))
# 38-47 the sigh: shoulders drop, head hangs, tired
me.sit_at(SEAT, 0, 'sit', f=40, expr='tired', **SIT(6, 50, 55, head=(18, 0, 6)))
me.sit_at(SEAT, 0, 'sit', f=43, **SIT(8, 52, 58, head=(22, 0, 8)))
me.sit_at(SEAT, 0, 'sit', f=FRAMES, **SIT(7, 52, 58, head=(20, 0, 8)))
me.face(44, 'meh')

# MOM by the porch: hands on her cheeks, looking up at me
MO = (-0.95, 16.25, 0.2)                             # on the porch, right of the door
CHEEKS = dict(la=(62, -28), ra=(62, -28), le=128, re=128)
mom.at(1, MO, -20, 'stand', 'worried', head=(-38, -26, 0), body=(-6, 0, 0), **CHEEKS)
mom.at(8, MO, -20, 'stand', None, head=(-42, -30, 6), body=(-8, 0, 0), **CHEEKS)
mom.at(14, MO, -20, 'stand', None, head=(-30, -22, -4), body=(-6, 0, 0), **CHEEKS)
mom.at(22, MO, -20, 'stand', 'shock', head=(-58, -24, 0), body=(-12, 0, 0), lift=0.03, **CHEEKS)     # he stands up: way up
mom.at(30, MO, -20, 'stand', None, head=(-50, -30, 4), body=(-10, 0, 0), **CHEEKS)
mom.at(37, MO, -20, 'stand', 'worried', head=(-22, -40, 6), body=(-4, 0, 0), **CHEEKS)
mom.at(FRAMES, MO, -20, 'stand', None, head=(-20, -38, 10), body=(-4, 0, 0), **CHEEKS)

# ---- camera: close on the squeeze -> far back and up (the house is small next to me)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=28)
T.cam_key(cam, 1, Vector((0.7, 10.4, 2.7)), Vector((-2.5, 16.3, 1.8)), lens=27, focus=7.0, fstop=4)
T.cam_key(cam, 12, Vector((0.5, 10.8, 2.8)), Vector((-2.5, 16.3, 1.9)), lens=28, focus=6.6, fstop=4)
T.cam_key(cam, 24, Vector((3.4, 6.4, 3.0)), Vector((-2.4, 15.4, 3.2)), lens=25, focus=11.0, fstop=6)
T.cam_key(cam, 36, Vector((3.7, 4.0, 4.0)), Vector((-1.8, 15.0, 2.2)), lens=24, focus=12.5, fstop=8)
T.cam_key(cam, FRAMES, Vector((3.5, 3.6, 4.3)), Vector((-1.7, 15.0, 2.1)), lens=23, focus=12.8, fstop=8)

B.finish()
if os.environ.get('DBG'):
    for f in (1, 22, 40):
        s.frame_set(f); bpy.context.view_layer.update(); print('DBG', f, 'handR', tuple(round(v, 2) for v in me.hand_world('R')), 'head', tuple(round(v, 2) for v in me.head.matrix_world.translation), 'knee', tuple(round(v,2) for v in me.kn['L'].matrix_world.translation))
K.render_block(s, mode, KEYF, __file__)
