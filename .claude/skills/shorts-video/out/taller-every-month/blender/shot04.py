"""SHOT 04 (11.11-13.67 s, F31): Even the barber still sat me on the booster seat.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]
BARBER SHOP. The BARBER holds me (month 0) up by the armpits from behind, I dangle (legs straight, arms up, 'flat' face to camera);
on "barber"/"still" he swings me over and PLOPS me onto the blue booster seat on the red chair ("sat", f15), tiny bounce;
he pulls his scissors (two chrome blades, kit) from the smock pocket and snips above my hair, grinning ("booster seat").
Camera: from the side (east), sliding toward the mirror and round to the front so my sulky face and his grin read together."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q1 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 31; KEYF = dict(a=6, b=16, c=27)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.barber_shop()
BT = K.move_barber_chair(-0.5)               # booster top (80, 300.65, 0.80)
T.anim_setup(FRAMES)

me = W.hero(0); bb = W.barber()
sc, bA, bB = K.scissors('scissors'); W.hold(bb, sc, 'R', (0, -0.3, -0.95), (0, 0, 0))
for o in sc.children: o.scale = (1.6, 1.6, 1.6)          # big cartoon barber shears so they read over my hair
K.key_obj(sc, 1, scale=0.001); K.key_obj(sc, 18, scale=0.001); K.key_obj(sc, 19, scale=1.0)
B.FACE.add(sc.name)                          # snaps (constant keys)

U = me.U
DANG = dict(la=(14, 62), ra=(14, 62), le=12, re=12, ll=(2, 2), rl=(-2, 2), head=(4, 0, 0))     # dangling: arms up, legs straight
# ---- me: held up from behind at the chair's front-left corner, facing the camera (front-right); swung onto the booster
R0 = 90                                       # facing the camera (east), clear of the chair
D0 = Vector((79.62, 301.45, 0.18))
me.at(1, D0, R0, 'stand', 'flat', **DANG)
me.at(4, D0 + Vector((0, 0, 0.02)), R0, 'stand', None, **dict(DANG, ll=(-6, 2), rl=(6, 2)))
me.at(7, D0 + Vector((0, 0, -0.01)), R0, 'stand', None, **dict(DANG, ll=(6, 2), rl=(-6, 2)))
me.at(10, D0 + Vector((-0.04, 0.03, 0.12)), R0 + 5, 'stand', None, **dict(DANG, ll=(10, 2), rl=(10, 2)))             # anticipation: up
me.at(12, Vector((79.85, 301.08, 0.62)), 140, 'stand', 'open', **dict(DANG, ll=(55, 4), rl=(55, 4), lk=40, rk=40))  # swing over
me.at(14, Vector((79.98, 300.68, 0.52)), 178, 'sit', None, la=(10, 40), ra=(10, 40), le=20, re=20, lk=70, rk=70)
me.sit_at(BT, 180, 'sit', f=15, expr='meh', la=(18, 14), ra=(18, 14), le=34, re=34)                                  # "sat" PLOP
me.sit_at(BT, 180, 'sit', f=16, la=(18, 14), ra=(18, 14), le=34, re=34, lift=0.05, head=(-4, 0, 0))
me.sit_at(BT, 180, 'sit', f=17, la=(18, 10), ra=(18, 10), le=30, re=30, head=(6, 0, 0))
me.sit_at(BT, 180, 'sit', f=18, la=(18, 10), ra=(18, 10), le=30, re=30, lift=0.012)
me.sit_at(BT, 180, 'sit', f=19, la=(20, 8), ra=(20, 8), le=30, re=30, head=(4, 0, 0))
me.sit_at(BT, 180, 'sit', f=24, expr='frown', la=(22, 8), ra=(22, 8), le=40, re=40, head=(8, 0, -3))
me.sit_at(BT, 180, 'sit', f=FRAMES, la=(22, 8), ra=(22, 8), le=40, re=40, head=(10, 0, -4))

# ---- the barber: behind me, hands under my arms; swings me over, lets go, pocket -> scissors, snips at my hair
def armpits(f):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    return {sd: me.sh[sd].matrix_world @ Vector((0, 0, -0.42 * U)) for sd in ('R', 'L')}
def hold_key(f, rot, expr=None, lean=6, out=-16, side=-16, head=(-10, -12, -22)):
    a = armpits(f); mid = (a['R'] + a['L']) / 2
    fw = Vector((math.sin(rad(rot)), -math.cos(rad(rot)), 0))            # we both face the same way
    rt = Vector((-fw.y, fw.x, 0)) * -1                                      # his right = my right
    bb.root.location = (mid.x - fw.x * 0.5, mid.y - fw.y * 0.5, 0.0); bb.root.rotation_euler = (0, 0, rad(rot))
    # slide him along his facing axis so his right hand reaches under my right arm
    best = None
    for k in range(30):
        bb.root.location = Vector((mid.x, mid.y, 0)) - fw * (0.25 + k * 0.02)
        fwd = K.reach(bb, 'R', a['R'], None, lock_x=True, lock_y=True, fwd_range=(30, 170), ra=(90, out), re=8,
                      la=(90, out), le=8, body=(lean, 0, side), head=head)
        err = (bb.hand_world('R') - a['R']).length
        if best is None or err < best[0]: best = (err, bb.root.location.copy(), fwd)
    err, loc, fwd = best
    K.plant(bb, f, loc, rot, 'stand', expr, 0.0, ra=(fwd, out), re=8, la=(fwd, out), le=8, body=(lean, 0, side), head=head)
    return loc, err
for f, rot in ((1, R0), (4, R0), (7, R0), (10, R0 + 5), (12, 125)):
    loc, err = hold_key(f, rot, 'grin' if f == 1 else None, lean=6 if f < 10 else -4)
    print('barber hold f', f, 'at', tuple(round(v, 2) for v in loc), 'hand miss', round(err, 3))
# landing: hands on my shoulders, then let go (hands spread, proud), hand to the smock pocket
BL = Vector((79.2, 300.98, 0.0))
K.plant(bb, 14, BL, 150, 'stand', None, 0.0, ra=(80, -14), re=20, la=(80, -14), le=20, body=(16, 0, 0), head=(4, 0, 0))
K.plant(bb, 15, BL, 150, 'stand', None, 0.0, ra=(72, -10), re=26, la=(72, -10), le=26, body=(20, 0, 0), head=(8, 0, 0))
K.plant(bb, 17, BL, 145, 'stand', 'happy', 0.0, ra=(55, 30), re=20, la=(55, 30), le=20, body=(-2, 0, 0), head=(-8, 0, 0))
K.plant(bb, 18, BL, 140, 'stand', None, 0.0, ra=(22, -40), re=118, la=(30, 18), le=30, body=(0, 0, 0), head=(4, 0, 0))   # hand to pocket
# snip: west of the chair facing the mirror like me, right arm up over my head, blades aimed down at my hair (damped track)
HT = K.head_top(me, 24, 1.36)
aim = B.empty('snip_aim', HT + Vector((0.28, 0.12, 0.34)))      # blades flourish up over my hair, toward the camera
con = sc.constraints.new('DAMPED_TRACK'); con.target = aim; con.track_axis = 'TRACK_NEGATIVE_Z'
SN = HT + Vector((-0.07, 0.0, 0.13))
# (a wide grid search over stance + arm found the stance (79.24, 300.62) and an arm near (180, -25, 0): refine only around it)
bx, by = 79.24, 300.62
bb.root.location = (bx, by, 0.0); bb.root.rotation_euler = (0, 0, rad(180))
miss, sfwd, sout, sbend = K.reach_grid(bb, 'R', SN, fwds=range(160, 181, 4), outs=range(-40, -9, 5), bends=(0, 12),
                                       la=(30, 10), le=50, body=(4, 0, 6), head=(-8, 0, 0))
SL = bb.root.location.copy(); print('barber snips from', SL, 'fwd', sfwd, 'out', sout, 'bend', sbend, 'miss', round(miss, 3))
for k, f in enumerate((20, 22, 24, 26, 28, FRAMES)):
    w = (1 if k % 2 else -1)
    K.plant(bb, f, SL, 180 + 3 * w, 'stand', 'happy' if k % 2 else 'grin', 0.0, ra=(sfwd + 2 * w, sout + 3 * w), re=sbend,
            la=(30, 10), le=50, body=(4, 0, 6 + 2 * w), head=(-8, 10 + 6 * w, 4 * w))
K.snip((bA, bB), [(19, False), (20, True), (21, False), (22, True), (23, False), (24, True), (25, False), (26, True), (27, False),
                  (28, True), (29, False), (30, True), (31, False)], open_deg=24)

# ---- camera: front-right on the dangling, round the side for the plop, then behind-right toward the mirror (sulky reflection)
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
T.cam_key(cam, 1,  Vector((82.15, 301.62, 1.22)), Vector((79.60, 301.40, 1.05)), lens=30, focus=2.5, fstop=3.5)
T.cam_key(cam, 9,  Vector((82.05, 301.72, 1.24)), Vector((79.65, 301.30, 1.05)), lens=30, focus=2.4, fstop=3.5)
T.cam_key(cam, 15, Vector((81.90, 301.85, 1.28)), Vector((79.85, 300.95, 1.02)), lens=28, focus=2.2, fstop=4)
T.cam_key(cam, 22, Vector((81.60, 301.98, 1.32)), Vector((79.80, 300.85, 1.15)), lens=27, focus=2.1, fstop=4)
T.cam_key(cam, FRAMES, Vector((81.35, 302.05, 1.36)), Vector((79.75, 300.80, 1.22)), lens=26, focus=2.0, fstop=4)

B.finish()
K.lean_paths(s)
K.render_block(s, mode, KEYF, __file__)
