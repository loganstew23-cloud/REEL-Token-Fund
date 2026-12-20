"""SHOT 06 (20.62-24.79 s, F50): My neighbor sneezed at his cat. Now the cat owns the house.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
NEIGHBOUR HOUSE (24, -42). Mr. Gruber on his front lawn holds his normal tabby up at face height, cooing ('smile'); 'ah' f6-12;
ACHOO on "sneezed" (f13) -> the cat GROWS 10x out of his hands (from its nose, feet landing on the lawn by f14.5) and he falls flat
on his back. The giant cat crouches, bounds onto the roof in one arc (f22-31, "cat" f21 / "Now" f31), lands on the ridge and settles
in a loaf (root (24, -46.5, 4.4), rot 200 like the look still; 10x of s 1), tail flicking, licks a paw on "owns" (f39), slow blink on
"house" (f44). Gruber rolls over, crawls into the DOGHOUSE (f33-42) and pokes his head out of the hole, 'frown' (f44-50).
Camera: low push on Gruber, pull back on the growth, crane up with the jump, end wide (24 mm) on cat on roof + Gruber in doghouse."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=10, b=17, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky(elev=44, azim=-60)
W.ground(fields=False)
W.south_street(x0=-30, x1=80)
K.ground_mailboxes(); K.fix_bus_stop()
T.anim_setup(FRAMES)

G = Vector((22.9, -37.25, 0.0))                 # Gruber on the lawn, facing +X (east), the cat held up in front of his face
gr = W.neighbour()
cat = W.cat('cat', 1.0)
piv = B.empty('cat_piv', (0, 0, 0))             # the cat's NOSE: it grows from here (stays in front of his face, feet land)
cat['root'].parent = piv; cat['root'].location = (0, 0.417, -0.4)     # nose (0, -1.29u, 1.33u) of an s=1 cat -> pivot origin

def pk(f, loc, rz, sc=None):
    piv.location = loc; piv.rotation_euler = (0, 0, rad(rz)); piv.keyframe_insert('location', frame=f); piv.keyframe_insert('rotation_euler', frame=f)
    if sc is not None: piv.scale = (sc,) * 3; piv.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- cat in his hands -> sneeze -> 10x
NZ = 1.47
pk(1, (G.x + 0.3, G.y, NZ), -90)
pk(4, (G.x + 0.27, G.y, NZ + 0.03), -86)        # nuzzles in
pk(8, (G.x + 0.3, G.y, NZ), -92)
pk(12, (G.x + 0.3, G.y, NZ), -90)
B.grow(piv, 13, 10.0)
pk(13, (G.x + 0.32, G.y, NZ), -90)
pk(14.5, (G.x + 0.5, G.y, 4.72), -90)            # 11.8x overshoot: feet (nose z - 0.4 * scale) on the lawn
pk(17, (G.x + 0.55, G.y, 3.72), -90)
pk(20, (G.x + 0.55, G.y, 4.0), -90)
K.cat_body(cat, 1); K.cat_body(cat, 12)
cat['head'].rotation_euler = (0, 0, 0); cat['head'].keyframe_insert('rotation_euler', frame=1)
cat['head'].rotation_euler = (rad(-6), 0, rad(10)); cat['head'].keyframe_insert('rotation_euler', frame=5)
cat['head'].rotation_euler = (rad(4), 0, 0); cat['head'].keyframe_insert('rotation_euler', frame=12)
cat['head'].rotation_euler = (rad(-14), 0, 0); cat['head'].keyframe_insert('rotation_euler', frame=17)   # giant: looks around, blinks
K.cat_legs(cat, 1, 10, -10); K.cat_legs(cat, 12, 10, -10); K.cat_legs(cat, 14, 0, 0)
K.cat_blink(cat, 18, 1)
# crouch + turn to the house, then ONE arc onto the roof ridge
pk(22, (G.x + 0.7, G.y - 0.3, 3.2), -110)
K.cat_body(cat, 20); K.cat_body(cat, 22, 0.62 * cat['u'], (8, 0, 0)); K.cat_legs(cat, 22, 20, -25)
cat['head'].rotation_euler = (rad(-22), 0, 0); cat['head'].keyframe_insert('rotation_euler', frame=22)
pk(26, (G.x + 0.2, -39.6, 10.6), -140)          # peak, over the front wall
K.cat_body(cat, 24, None, (-18, 0, 0)); K.cat_legs(cat, 24, 60, -60)
K.cat_body(cat, 28, None, (10, 0, 0)); K.cat_legs(cat, 28, 40, -40)
pk(31, (22.574, -42.58, 9.0), -160)             # lands on the ridge ("Now")
K.cat_legs(cat, 31, 5, -5); K.cat_body(cat, 31)
pk(34, (22.574, -42.58, 8.4), -160)             # root (24, -46.5, 4.4): settles in a loaf
K.cat_body(cat, 34, 0.36 * cat['u']); K.cat_legs(cat, 34, lie=True)
cat['head'].rotation_euler = (rad(-6), 0, 0); cat['head'].keyframe_insert('rotation_euler', frame=31)
cat['head'].rotation_euler = (rad(-4), 0, rad(-8)); cat['head'].keyframe_insert('rotation_euler', frame=35)
# lick a paw on "owns" (f39): front paw up, head tips down to it, twice
L0 = cat['legs'][0]
for f, a in ((36, -80), (38, -150), (42, -150), (44, -80)):
    L0.rotation_euler = (rad(a), 0, 0); L0.keyframe_insert('rotation_euler', frame=f)
for f, h in ((36, (-4, 0, -8)), (38, (24, 0, 18)), (40, (30, 0, 22)), (41, (22, 0, 18)), (42, (28, 0, 20)), (44, (-6, 0, 0)), (50, (-8, 0, 4))):
    cat['head'].rotation_euler = tuple(rad(x) for x in h); cat['head'].keyframe_insert('rotation_euler', frame=f)
K.cat_blink(cat, 45, 3)                         # slow blink on "house"
K.tail_flick(cat, 1, 12, per=10, amp=15); K.tail_flick(cat, 30, 50, per=8, amp=30)

# ---------------------------------------------------------------- Gruber
HOLD = dict(la=(86, -6), ra=(86, -6), le=18, re=18)
A.plant(gr, 1, (G.x, G.y, 0), 90, 'stand', 'smile', 0.0, head=(4, 0, 8), **HOLD)
A.plant(gr, 4, (G.x, G.y, 0), 90, 'stand', None, 0.0, head=(8, 0, -10), body=(4, 0, 0), **HOLD)        # cooing, nuzzle
A.plant(gr, 6, (G.x, G.y, 0), 90, 'stand', 'flat', 0.0, head=(0, 0, 4), **HOLD)
A.plant(gr, 9, (G.x, G.y, 0), 90, 'stand', 'ah', 0.0, head=(-24, 0, 0), body=(-10, 0, 0), lift=0.02, **HOLD)
A.plant(gr, 12, (G.x, G.y, 0), 90, 'stand', 'ah', 0.0, head=(-32, 0, 0), body=(-14, 0, 0), lift=0.02, **HOLD)
A.plant(gr, 13, (G.x, G.y, 0), 90, 'stand', 'achoo', 0.0, head=(22, 0, 0), body=(8, 0, 0), lk=10, rk=10, **HOLD)
o, d = B.mouth_world(gr, 13), B.facing(gr, 13)
B.puff('gr_puff', o, d, 13, reach=0.9, size=0.11, n=16, life=6, seed=3)
A.plant(gr, 14, (G.x - 0.15, G.y, 0), 90, 'stand', 'shock', 0.0, la=(160, 30), ra=(160, 30), le=10, re=10,
        head=(-20, 0, 0), body=(-20, 0, 0), ll=(25, 0), rl=(-5, 0))                       # blown back, arms up
# falls flat on his back (feet stay, tips back like a plank), head toward -X
K.plant_low(gr, 16, (G.x - 0.2, G.y, 0), 90, 'lie', 'shock', 0.0, rot_x=-90, la=(150, 20), ra=(150, 20), le=10, re=10)
K.plant_low(gr, 18, (G.x - 0.2, G.y, 0), 90, 'lie', None, 0.0, rot_x=-86, la=(60, 30), ra=(60, 30), le=20, re=20, head=(10, 0, 0))
K.plant_low(gr, 23, (G.x - 0.2, G.y, 0), 90, 'lie', 'worried', 0.0, rot_x=-75, la=(10, 25), ra=(10, 25), le=30, re=30, head=(30, -20, 0))   # props up, watches
K.plant_low(gr, 28, (G.x - 0.2, G.y, 0), 90, 'lie', None, 0.0, rot_x=-72, la=(10, 25), ra=(10, 25), le=30, re=30, head=(10, -50, 0))
# rolls onto all fours, crawls into the doghouse (hole faces +Y at y -38.1, x 21)
K.plant_low(gr, 32, (21.0, -36.75, 0), 0, 'crawl_a', 'frown', 0.0, head=(-60, 0, 0))
K.plant_low(gr, 35, (21.0, -37.25, 0), 0, 'crawl_b', None, 0.0, head=(-60, 0, 0))
K.plant_low(gr, 38, (21.0, -37.85, 0), 0, 'crawl_a', None, 0.0, head=(-60, 0, 0))
K.plant_low(gr, 41, (21.0, -38.5, 0), 0, 'crawl_b', None, 0.0, head=(-60, 0, 0))
K.plant_low(gr, 42, (21.0, -38.75, 0), 0, 'crawl_a', None, 0.0, head=(-60, 0, 0))
# (inside, out of sight: turned round) -> prone, head poking out of the hole, chin on the floor
PRONE = dict(la=(150, 25), ra=(150, 25), le=40, re=40, ll=(0, 3), rl=(0, 3), body=(88, 0, 0), head=(-78, 0, 0))
K.plant_low(gr, 43, (21.0, -39.1, 0.02), 180, 'stand', None, 0.02, **PRONE)
K.plant_low(gr, 45, (21.0, -38.9, 0.02), 180, 'stand', 'frown', 0.02, **PRONE)
K.plant_low(gr, 50, (21.0, -38.9, 0.02), 180, 'stand', None, 0.02, **dict(PRONE, head=(-74, 12, 6)))

# ---------------------------------------------------------------- camera
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1,  Vector((24.5, -34.3, 1.75)), Vector((23.1, -37.3, 1.35)), lens=30, focus=3.4, fstop=3.5)
T.cam_key(cam, 12, Vector((24.2, -34.8, 1.8)), Vector((23.1, -37.3, 1.4)), lens=31, focus=2.8, fstop=3.5)
T.cam_key(cam, 13, Vector((24.15, -34.9, 1.8)), Vector((23.15, -37.3, 1.45)), lens=31, focus=2.7, fstop=3.5)
T.cam_key(cam, 17, Vector((22.6, -29.6, 1.8)), Vector((24.5, -37.6, 2.2)), lens=24, focus=8.0, fstop=8)
T.cam_key(cam, 21, Vector((22.2, -29.0, 2.8)), Vector((24.9, -38.6, 3.2)), lens=24, focus=9.0, fstop=8)
T.cam_key(cam, 27, Vector((20.6, -29.6, 5.0)), Vector((23.4, -40.6, 6.5)), lens=24, focus=11.0, fstop=8)
T.cam_key(cam, 33, Vector((20.8, -29.2, 5.6)), Vector((23.0, -41.5, 4.6)), lens=24, focus=12.0, fstop=8)
T.cam_key(cam, FRAMES, Vector((21.3, -29.9, 5.0)), Vector((22.9, -41.5, 3.9)), lens=24, focus=10.5, fstop=8)

B.finish()
K.constant_at([gr.root, gr.pelvis, gr.neck] + list(gr.sh.values()) + list(gr.el.values()) + list(gr.hip.values()) + list(gr.kn.values()), 42)
B.shake(cam, 13, 17, amp=0.02, freq=7, seed=2)
B.shake(cam, 31, 34, amp=0.025, freq=7, seed=4)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
