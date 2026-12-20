"""SHOT 05 (17.61-20.62 s, F36): But you learn fast where not to point your face.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]
BUS STOP (shelter fixed in kit_q2: glass at the back, seat y -37.62). ME on the bench facing the street (+Y), a pigeon on the bench
at my right (+X, screen left), a woman (townie 2) with a grocery bag at my left. Nose tickle while I look at the pigeon ('ah',
it flaps away to the bench end) -> on "learn" I whip my face AWAY to the woman (she leans away behind her bag) -> on "where" away to
the bus sign + mailbox (high right) -> panic -> on "point" I get up, step out from under the roof onto the sidewalk and on "face"
tilt my face straight UP to the empty sky, finger pressed under my nose: relieved 'meh'. Camera: slow push from the street side,
off-axis, slight handheld; follows me up at the end."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 36; KEYF = dict(a=6, b=18, c=32)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=44, azim=-60)
W.ground(fields=False)
W.south_street(x0=-40, x1=50)
K.ground_mailboxes(); SEAT = K.fix_bus_stop()
bpy.data.objects['s_mail3'].location = (8.42, -36.62, 0.12)      # the hazard by my right: a mailbox right there
for o in list(bpy.data.objects):            # cars: keep only the yellow one far left (nothing parks in front of the stop)
    if o.name.startswith('s_car') and o.parent is None and abs(o.location.x - 7) < 8:
        for x in [o] + list(o.children_recursive): x.hide_render = True
T.anim_setup(FRAMES)

SX, SY, SZ = SEAT
ME = (SX + 0.15, SY, SZ); WO = (SX - 1.08, SY, SZ)
me = W.me(); wo = W.townie(2, 'woman')
bag = K.shopping_bag('bag')
pig = W.pigeon('pigeon', 1.5)

# ---------------------------------------------------------------- the woman: sitting, bag on her lap -> leans away, bag up as a shield
BT.hold(wo, bag, 'L', (0, 0, -0.78), (0, 0, 0))
WG = (6.2, -36.75, 0.12)                                        # she stands at the front of the shelter, waiting, bag in her left hand
def wkey(f, x, expr=None, rot=160, **o):
    d = dict(la=(6, 12), le=8, ra=(-4, 6), re=10, head=(0, 0, 0)); d.update(o)
    A.plant(wo, f, (x, WG[1], WG[2]), rot, 'stand', expr, WG[2], **d)
    bag.rotation_euler = (rad(d['la'][0] + d['le']), 0, 0); bag.keyframe_insert('rotation_euler', frame=f)
wkey(1, WG[0], 'smile', head=(4, 20, 0))
wkey(6, WG[0], None, head=(2, 26, 2))
wkey(11, WG[0], None, head=(-2, 40, 0), rot=150)                # looks: his face is swinging her way
wkey(12, WG[0], 'shock', head=(-6, 40, 0), body=(-6, 0, 0), rot=150)
wkey(14, WG[0] - 0.15, None, la=(118, 40), le=55, ra=(30, 30), re=40, head=(-4, 24, 8), body=(-6, 10, 10), rot=150,
     ll=(0, 18), rl=(0, -5))                                    # side-steps away, bag up as a shield
wkey(17, WG[0] - 0.3, 'worried', la=(122, 42), le=60, ra=(30, 30), re=40, head=(-2, 28, 10), body=(-8, 14, 12), rot=152)
wkey(24, WG[0] - 0.32, None, la=(115, 40), le=58, ra=(25, 25), re=35, head=(0, 10, 8), body=(-6, 12, 10), rot=155)
wkey(28, WG[0] - 0.32, 'frown', head=(-8, 26, 4), body=(-4, 6, 4), rot=160)
wkey(36, WG[0] - 0.32, None, head=(-10, 30, 4), body=(-4, 6, 4), rot=160)

# ---------------------------------------------------------------- the pigeon: pecks on the bench at my right, flaps off to the end
PZ = SZ
P0 = (SX + 0.78, SY + 0.05, PZ); P1 = (SX + 1.3, SY - 0.02, PZ)
K.pigeon_key(pig, 1, P0, -100, head=(30, 0, 0))
K.pigeon_key(pig, 3, P0, -100, head=(-10, 0, 0))
K.pigeon_key(pig, 5, P0, -100, head=(35, 0, 0))
K.pigeon_key(pig, 7, P0, -95, head=(-25, 0, 0), body=(-10, 0, 0))     # looks up: a face is aimed at it
K.pigeon_key(pig, 9, (P0[0] + 0.2, P0[1], PZ + 0.25), -60, head=(-10, 0, 0), body=(-15, 0, 0))
K.pigeon_key(pig, 11, P1, 60, head=(0, 0, 0))                         # lands at the bench end, turns its back
K.pigeon_key(pig, 20, P1, 70, head=(0, -30, 0))
K.pigeon_key(pig, 28, P1, 75, head=(-10, 40, 0))
K.pigeon_key(pig, 36, P1, 75, head=(-6, 50, 0))
K.wings_rest(pig, 7); W.flap(pig, 8, 11, per=1.2, amp=70); K.wings_rest(pig, 12)

# ---------------------------------------------------------------- me
def sit(f, expr=None, **o):
    d = dict(la=(15, 4), ra=(15, 4), le=40, re=40); d.update(o)
    me.sit_at(ME, 180, 'sit', f, expr, **d)
sit(1, 'meh', head=(10, -24, 0))
sit(3, None, head=(12, -26, 2))
sit(4, 'ah', head=(-14, -24, 0), body=(-4, 0, 0))                  # nose tickle: head jerks back, toward the pigeon
sit(6, None, head=(-24, -22, 0), body=(-8, 0, 0), la=(5, 12), ra=(5, 12))
sit(8, 'shock', head=(-22, -20, 0), body=(-8, 0, 0), la=(5, 12), ra=(5, 12))   # realizes where it is pointing
sit(10, None, head=(-16, 62, 0), body=(-6, 14, 0), la=(5, 12), ra=(5, 12))      # WHIP away: to the woman ("learn")
sit(11, 'ah', head=(-22, 58, 0), body=(-8, 12, 0), la=(5, 12), ra=(5, 12))
sit(13, 'worried', head=(-20, 56, 0), body=(-8, 12, 0), la=(30, 20), ra=(30, 20), le=60, re=60)   # "fast": panic, she is in the line
sit(15, None, head=(-18, 50, 0), body=(-8, 10, 0), la=(32, 20), ra=(32, 20), le=60, re=60)
sit(17, 'ah', head=(-34, -70, 0), body=(-10, -16, 0), la=(10, 14), ra=(10, 14))  # WHIP away: up right, to the sign + mailbox ("where")
sit(19, 'shock', head=(-36, -66, 0), body=(-10, -14, 0), la=(20, 16), ra=(20, 16))
sit(21, 'worried', head=(-30, -60, 0), body=(-6, -12, 0), la=(40, 24), ra=(40, 24), le=70, re=70)   # "not": panic again
sit(22, None, head=(-10, 0, 0), body=(30, 0, 0), la=(40, 10), ra=(40, 10), le=30, re=30)        # up off the bench
# step out from under the roof onto the sidewalk (the roof ends at y -36.6)
A.plant(me, 24, (ME[0], SY + 0.65, 0.12), 180, 'stand', None, 0.12, ll=(35, 0), rl=(-10, 0), lk=40, rk=10,
        body=(18, 0, 0), head=(-12, 0, 0), la=(-20, 10), ra=(30, 10), le=20, re=20)
A.plant(me, 26, (ME[0], SY + 1.5, 0.12), 180, 'stand', None, 0.12, body=(2, 0, 0), head=(-30, 0, 0), la=(5, 10), ra=(5, 10))
K.hold_nose(me, 28, (ME[0], SY + 1.55, 0.12), 180, 0.12, 'ah', head=(-40, 0, 0), body=(-10, 0, 0), la=(0, 8), le=10, lift=0.0)
K.hold_nose(me, 30, (ME[0], SY + 1.55, 0.12), 180, 0.12, 'strain', head=(-50, 0, 0), body=(-16, 0, 0), la=(-6, 14), le=12)   # "face": straight up
K.hold_nose(me, 33, (ME[0], SY + 1.55, 0.12), 180, 0.12, 'meh', head=(-48, 0, 0), body=(-16, 0, 0), la=(-4, 10), le=10)
K.hold_nose(me, 36, (ME[0], SY + 1.55, 0.12), 180, 0.12, None, head=(-49, 0, 2), body=(-16, 0, 0), la=(-4, 10), le=10)

# ---------------------------------------------------------------- camera: street side, off-axis, slow push; pans with my glances
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1,  Vector((6.85, -33.15, 2.0)), Vector((6.85, -37.4, 0.98)), lens=24, focus=4.4, fstop=4.5)
T.cam_key(cam, 9, Vector((6.85, -33.3, 2.0)), Vector((6.85, -37.4, 0.99)), lens=24, focus=4.25, fstop=4.5)
T.cam_key(cam, 15, Vector((6.8, -33.42, 2.0)), Vector((6.65, -37.4, 1.0)), lens=24.5, focus=4.1, fstop=4.5)
T.cam_key(cam, 20, Vector((7.05, -33.55, 2.02)), Vector((7.25, -37.3, 1.02)), lens=25, focus=3.9, fstop=4.5)
T.cam_key(cam, 25, Vector((6.7, -34.25, 2.0)), Vector((7.2, -36.7, 1.2)), lens=29, focus=2.75, fstop=4)
T.cam_key(cam, 30, Vector((5.55, -34.75, 1.9)), Vector((7.15, -36.35, 1.4)), lens=31, focus=2.3, fstop=3.5)
T.cam_key(cam, FRAMES, Vector((5.35, -34.95, 1.88)), Vector((7.15, -36.35, 1.42)), lens=32, focus=2.25, fstop=3.5)

B.finish()
B.shake(cam, 1, FRAMES, amp=0.006, freq=3, seed=5)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
