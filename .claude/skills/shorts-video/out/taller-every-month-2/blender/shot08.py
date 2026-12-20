"""SHOT 08 (23.17-27.36 s): Quick, guess how tall I am right now. Closest guess in the comments gets pinned.   COMMENT BAIT
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]
FRONT LAWN, DAY. I (12 m) stand beside the WEST gable end of our house. TYLER stands on the very end of the roof ridge on tiptoe,
leaning out over the edge, both arms straight up holding the hook of the tape measure; JAY crouches on the lawn below holding the
case. The yellow tape (numbers 10 and 20 on it) runs straight up beside me and ends only at my CHEST. Tyler wobbles and strains.
Fr 1-14: camera starts tight on the tape numbers and pulls back to the full gag. Fr 3 "Quick": my head snaps to the LENS, brows up.
Fr 9 "guess": big shrug. Fr 16-20 I glance at the end of the tape, fr 22 "now" back to the lens. Fr 29-36 "Closest guess": I lean
down toward the camera (it pushes in to a close-up). Fr 37 "comments": I point my finger straight at the lens, grin.
Fr 45 "pinned": a little finger jab at the lens, smirk."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world2 as W2
W = W2.W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # Part 1's folder (added by world2) has its own kit_q2
import kit_q2 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=4, b=11, c=39)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-45, x1=25)
K.fix_lamps()
K.hide(['hh_tree'])                    # the front-yard tree would stand right in front of me
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- camera path (data first: I look into the lens)
CK = [(1, (-6.85, 19.3, 6.7), (-7.55, 22.0, 6.95), 30),
      (4, (-6.9, 19.1, 6.6), (-7.6, 22.0, 6.9), 29),
      (14, (-9.2, 10.2, 3.1), (-10.8, 22.0, 6.3), 18),
      (27, (-9.8, 10.7, 3.9), (-11.5, 21.0, 6.6), 19),
      (35, (-12.4, 12.0, 6.6), (-13.5, 18.6, 8.4), 24),
      (41, (-12.7, 11.8, 7.9), (-13.6, 18.2, 9.0), 24),
      (50, (-12.8, 12.0, 8.2), (-13.6, 18.2, 9.1), 25)]
def cam_at(f):
    for (f0, p0, _, _), (f1, p1, _, _) in zip(CK, CK[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / (f1 - f0); t = t * t * (3 - 2 * t); return Vector(p0).lerp(Vector(p1), t)
    return Vector(CK[-1][1])

# ---------------------------------------------------------------- Tyler on the ridge end, Jay below
RIDGE_Z = 5.4 + 0.18; RIDGE_Y = 22.0
ty = W.friend(0); jy = W.friend(1)
TPOS = (-7.18, RIDGE_Y, RIDGE_Z)
def tk(f, side=0, expr=None, up=0.0, head=(-10, 0, 0)):
    K.plant(ty, f, TPOS, 0, 'stand', expr, ground=RIDGE_Z + up, la=(176, -6), ra=(172, 4), le=4, re=4,
            body=(0, 0, -9 + side), ll=(0, 3 + (9 - side)), rl=(0, 3 - (9 - side) * 0.2), head=head)
tk(1, 0, 'tired', 0.06)
for i, f in enumerate(range(4, FRAMES + 1, 3)):
    w = (1 if i % 2 else -1)
    tk(f, 3 * w, ('worried' if i % 3 == 0 else 'tired') if i % 2 == 0 else None, 0.04 + 0.03 * (i % 2), head=(-8, 0, 6 * w))
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
HOOK = (ty.hand_world('L') + ty.hand_world('R')) / 2
TAPE_X, TAPE_Y = HOOK.x - 0.2, HOOK.y - 0.42     # in front of Tyler: the 20 reads over his chest
tape = K.big_tape('tape', HOOK.z - 0.05, ft_per_m=2.8)            # cartoon feet: 20 sits just under his chest
tape.location = (TAPE_X, TAPE_Y, 0.0)
JPOS = (TAPE_X - 0.5, TAPE_Y - 0.35, 0.0)
JZ = dict(la=(25, -10), ra=(25, -10), le=30, re=30, ll=(70, 6), rl=(70, 6), lk=95, rk=95, body=(28, 0, 0))
K.plant(jy, 1, JPOS, -30, 'stand', 'worried', **dict(JZ, head=(-45, 0, 0)))
K.plant(jy, 18, JPOS, -30, 'stand', None, **dict(JZ, head=(-50, 10, 0)))
K.plant(jy, 24, JPOS, -30, 'stand', 'open', **dict(JZ, head=(-30, -40, 0)))       # looks over at me leaning in
K.plant(jy, 36, JPOS, -30, 'stand', 'shock', **dict(JZ, head=(-25, -45, 0)))
K.plant(jy, 50, JPOS, -30, 'stand', None, **dict(JZ, head=(-25, -48, 0)))

# ---------------------------------------------------------------- me
GX, GY = -14.0, 22.3
me = W2.giant(12); K.giant_fingers(me, 'R'); K.brow_up(me)
def gk(f, lean=0, look=None, expr=None, face=None, pose='stand', aim=None, nod=0, **kw):
    d = dict(body=(lean, 0, 0), ll=(lean, 4), rl=(lean, 4)); d.update(kw)
    def post(c):
        if aim is not None: K.aim_arm(c, 'R', aim)
        if look is not None:
            h = K.look_at(c, look); c.neck.rotation_euler = (rad(h[0] + nod), rad(h[2]), rad(h[1]))
    K.plant(me, f, (GX, GY, 0), 0, pose, expr, post=post, **d)
    if face: me.set_face(*face, f=f)
TOP = Vector((TAPE_X, TAPE_Y, HOOK.z))
gk(1, 0, TOP, face=('flat', 'eyes_chill', None))
gk(3, 5, cam_at(3), face=('smirk', 'eyes', 'brow_up'))                               # "Quick": snap to the lens
gk(7, 6, cam_at(7), la=(0, 3), ra=(0, 3), le=4, re=4)                                 # anticipation: shoulders drop
gk(9, 6, cam_at(9), pose='shrug', face=('smirk', 'eyes', 'brow_up'), la=(6, 28, 70), ra=(6, 28, 70), le=95, re=95, head=(0, 0, 12))   # "guess"
gk(11, 6, cam_at(11), pose='shrug', la=(6, 24, 66), ra=(6, 24, 66), le=90, re=90)
gk(15, 5, cam_at(15), pose='shrug', la=(6, 22, 62), ra=(6, 22, 62), le=86, re=86)
gk(18, 3, TOP + Vector((0, 0, 0.5)), face=('flat', 'eyes_chill', None), la=(4, 8), ra=(4, 8), le=14, re=14)   # glance at the tape end
gk(20, 3, TOP + Vector((0, 0, 0.4)), la=(4, 8), ra=(4, 8), le=14, re=14)
gk(22, 4, cam_at(22), face=('smirk', 'eyes_chill', 'brow_up'), la=(4, 8), ra=(4, 8), le=14, re=14)              # "now"
gk(27, -4, cam_at(27), la=(4, 8), ra=(4, 8), le=14, re=14)                            # anticipation: lean back
gk(32, 30, cam_at(32), face=('smirk', 'eyes', 'brow_up'), la=(-6, 10), ra=(10, 10), le=20, re=30)   # "Closest guess": lean in
gk(35, 33, cam_at(35), la=(-6, 10), ra=(40, 0), le=20, re=60)
gk(37, 34, cam_at(37), face=('grin', 'eyes', 'brow_up'), la=(-6, 10), le=20, aim=cam_at(37) + Vector((2.8, 0, -0.2)))  # "comments": POINT
gk(40, 34, cam_at(40), la=(-6, 10), le=20, aim=cam_at(40) + Vector((2.8, 0, 0.0)))
gk(43, 33, cam_at(43), face=('smirk', 'eyes', 'brow_up'), la=(-6, 10), le=20, aim=cam_at(43) + Vector((3.0, 0, -1.4)))   # wind-up
gk(45, 37, cam_at(45), la=(-6, 10), le=20, aim=cam_at(45) + Vector((2.5, 0, 0.3)))    # "pinned": jab
gk(47, 35, cam_at(47), face=('smirk', 'eyes_chill', 'brow_up'), la=(-6, 10), le=20, aim=cam_at(47) + Vector((2.8, 0, 0.0)))
gk(50, 35, cam_at(50), la=(-6, 10), le=20, aim=cam_at(50) + Vector((2.8, 0, 0.0)))
# finger: curled into the fist until the point, then straight; thumb tucked
for f, cu in ((1, 100), (33, 100), (36, 0), (50, 0)): K.key_index(f, cu)
K.key_thumb(1, False); K.key_thumb(50, False)

# ---------------------------------------------------------------- camera
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
for f, loc, look, lens in CK:
    fo = Vector((TAPE_X, TAPE_Y, 7.0)) if f == 1 else (Vector((GX + 1.5, GY, 6.5)) if f < 30 else Vector((GX, GY - 4.0, 9.3)))
    T.cam_key(cam, f, Vector(loc), Vector(look), lens=lens, focus=fo, fstop=8.0 if f < 30 else 9.0)

B.finish()
B.shake(cam, 44, 48, amp=0.006, freq=10)
K.render_block(s, mode, KEYF, __file__)
