"""SHOT 07 (20.60-23.17 s): So I did. Then I patted her head.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]
Same spot as 06 (neighbour lawn, the tall tree). Camera medium at the OLD LADY's height, she faces it; I lean over her from behind.
Fr 1-7 "So I did": my huge hand comes down from the top of frame with the cat pinched by the scruff between finger and thumb and
lowers it into her arms; she hugs it ('happy'). Fr 8-13 the hand goes back up. Fr 15 "Then": it comes back down with ONE finger out
and hovers over her bun. Fr 21 "patted" + fr 25: two fingertip pats on her bun, she squashes a bit each time ('shock', cat too).
Fr 27-31 quick tilt up to my face leaning over: 'chill' smirk at the lens.
Camera: medium, her height, slight push; whip tilt up at the end."""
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
FRAMES = 31; KEYF = dict(a=5, b=21, c=31)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, cars=False, x0=-40, x1=-6)   # render cost: only what this camera sees
K.fix_lamps()
K.hide(['vt3', 'vt1'])
for o in list(bpy.data.objects):         # render cost: hero-house interior lights (never seen from this spot)
    if o.type == 'LIGHT' and o.data.type == 'AREA': bpy.data.objects.remove(o)
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- set (same tree as 06, cat now off the branch)
TREE = Vector((-24.3, 12.4, 0.0)); TH = 14.0
tr = W.tree('cat_tree', tuple(TREE), h=TH, seed=1)
for o in tr.children:
    if '_c' in o.name: o.scale = (0.8, 0.8, 0.85)
K.tree_branch('cat_branch', tr, TH, side=(0.62, -0.78), z=0.83, length=6.8, r=0.2)

LADY = Vector((-21.7, 9.8, 0.0))
CAM0 = Vector((-25.0, 7.3, 1.35))

# ---------------------------------------------------------------- the old lady (faces the camera)
ol = W.townie(1, 'oldlady')
RZ = K.face_to(LADY, CAM0)
HOLD = dict(la=(34, -10), ra=(34, -10), le=58, re=58)
def ld(f, expr=None, **kw):
    d = dict(head=(0, 0, 0)); d.update(kw); K.plant(ol, f, tuple(LADY), RZ, 'stand', expr, **d)
ld(1, 'open', la=(150, 20), ra=(150, 20), le=20, re=20, head=(-40, 0, 0))     # arms up for her cat
ld(4, None, la=(110, 14), ra=(110, 14), le=40, re=40, head=(-28, 0, 0))
ld(7, 'happy', **dict(HOLD, head=(10, 0, 8)))                                 # got it: hug
ld(10, None, **dict(HOLD, head=(12, 0, -8), body=(4, 0, 0), ll=(4, 3), rl=(4, 3)))
ld(13, 'smile', **dict(HOLD, head=(8, 0, 6)))
ld(17, None, **dict(HOLD, head=(-6, 0, 0)))
ld(20, None, **dict(HOLD, head=(-2, 0, 0)))
ld(21, 'shock', **dict(HOLD, head=(6, 0, 0)))       # pat 1
ld(23, None, **dict(HOLD, head=(-4, 0, 0)))
ld(25, None, **dict(HOLD, head=(8, 0, 0)))          # pat 2
ld(27, None, **dict(HOLD, head=(-8, 0, 0)))
ld(31, 'shock', **dict(HOLD, head=(-14, 0, 0)))
# squash on each pat (feet stay on the lawn: root at the soles)
for f, sz in ((1, 1.0), (20, 1.0), (21, 0.84), (22, 0.93), (23, 1.03), (24, 1.0), (25, 0.84), (26, 0.93), (27, 1.03), (28, 1.0)):
    sc = (1 + (1 - sz) * 0.5, 1 + (1 - sz) * 0.5, sz); K.key_obj(ol.root, f, scale=sc)

# ---------------------------------------------------------------- me: leaning over her from behind, right hand does the work
GX, GY = -19.0, 11.9
me = W2.giant(12); K.giant_fingers(me, 'R'); K.brow_up(me)
GR = K.face_to((GX, GY), (CAM0.x, CAM0.y)) + 12
bpy.context.scene.frame_set(1)
def head_top_lady():
    bpy.context.view_layer.update(); return ol.neck.matrix_world @ Vector((0, 0, 1.55 * ol.U))
def gk(f, tip, lean=38, look=None, expr=None, nod=0):
    """Key me reaching the fingertip to `tip`: lean deeper (in steps) until the fingertip gets there."""
    me.root.location = (GX, GY, 0); me.root.rotation_euler = (0, 0, rad(GR))
    for ln in [lean]:
        base = dict(body=(ln, 0, 0), ll=(ln, 5), rl=(ln, 5), lk=94, rk=94, la=(30, 12), le=40)   # kneeling on both knees
        me.pose(**base); base['lift'] = -K.knees_z(me)
        d = K.reach_tip(me, 'R', tip, warm=False, outs=range(-90, 91, 15), **base); miss = d.pop('_miss')
        if miss < 0.06: break
    print('MISS', f, ln, round(miss, 2))
    if look is not None:
        h = K.look_at(me, look); d['head'] = (h[0] + nod, h[1], 0)
    me.pose(**d); me.key(f)
    if expr: me.face(f, expr)
    return d
bpy.context.scene.frame_set(1); HT = head_top_lady()
CATOFF = Vector((0, 0, -0.42))      # the cat hangs this far under the fingertips (held by the scruff)
CHEST = LADY + Vector((0, 0, 1.12)) + (CAM0 - LADY).normalized() * 0.32
CHEST.z = LADY.z + 1.12
HL = HT + Vector((0, 0, 0))
gk(1, CHEST + Vector((0, 0, 2.2)) - CATOFF, 48, HL, 'chill')
gk(4, CHEST + Vector((0, 0, 0.9)) - CATOFF, 48, HL)
gk(7, CHEST - CATOFF + Vector((0, 0, 0.05)), 48, HL, 'smirk')
gk(9, CHEST - CATOFF + Vector((0, 0, 0.6)), 48, HL)
gk(13, HT + Vector((0.2, 0, 4.4)), 48, HL, 'chill')            # up and out of frame
gk(17, HT + Vector((0, 0, 1.6)), 48, HL)                        # back, one finger, hovering
gk(20, HT + Vector((0, 0, 0.55)), 48, HL)
gk(21, HT + Vector((0, 0, -0.08)), 48, HL, 'smirk')             # pat 1 (she squashes)
gk(23, HT + Vector((0, 0, 0.6)), 48, HL)
gk(25, HT + Vector((0, 0, -0.08)), 48, HL)                      # pat 2
gk(27, HT + Vector((0, 0, 0.9)), 48, HL)
gk(29, HT + Vector((0.1, 0, 1.3)), 48, CAM0 + Vector((0, 0, 1.5)), 'chill')   # smirk at the lens
gk(31, HT + Vector((0.1, 0, 1.35)), 48, CAM0 + Vector((0, 0, 1.6)))
me.set_face('smirk', 'eyes_chill', 'brow_up', f=29)
# thumb: out (pinch) while carrying, tucked from fr 9 (one finger only)
K.key_thumb(1, True); K.key_thumb(7, True); K.key_thumb(9, False); K.key_thumb(31, False)
K.key_index(1, 0); K.key_index(31, 0)

# ---------------------------------------------------------------- the cat: pinched (fr 1-7), then in her arms
cat = W2.cat('cat', (0, 0, 0), 0)
K.tail_flick(K.H['cat_tail'], 1, FRAMES, step=3, amp=35)

# ---------------------------------------------------------------- camera
cam = B.cam((0, 0, 0), (0, 0, -1), lens=30)
bpy.context.scene.frame_set(31); bpy.context.view_layer.update()
FACEW = me.neck.matrix_world @ Vector((0, 0, 0.75 * me.U))
for f, loc, look, lens in ((1, CAM0, LADY + Vector((0, 0, 1.55)), 28),
                           (14, CAM0 + Vector((0.4, 0.2, 0.0)), LADY + Vector((0, 0, 1.45)), 29),
                           (26, CAM0 + Vector((0.7, 0.35, 0.0)), LADY + Vector((0, 0, 1.45)), 30),
                           (29, CAM0 + Vector((0.6, 0.3, 0.1)), LADY.lerp(FACEW, 0.75), 22),       # whip tilt up
                           (31, CAM0 + Vector((0.55, 0.28, 0.12)), LADY.lerp(FACEW, 0.82), 21)):
    T.cam_key(cam, f, loc, look, lens=lens, focus=(LADY + Vector((0, 0, 1.3)) if f < 28 else FACEW), fstop=5.6)

B.finish()
# bake the cat after the easing: per key frame from the fingertips (1-7), then from her two hands
for f in range(1, FRAMES + 1):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    if f <= 7:
        p = K.fingertip(me, 'R') + CATOFF; rz = GR + 90; rx = 0
    else:
        p = (ol.hand_world('L') + ol.hand_world('R')) / 2 + Vector((0, 0, -0.3)) + (CAM0 - LADY).normalized() * 0.12; rz = RZ + 90; rx = 0
    cat.location = p; cat.rotation_euler = (rad(rx), 0, rad(rz))
    cat.keyframe_insert('location', frame=f); cat.keyframe_insert('rotation_euler', frame=f)
K.linear([cat])
B.shake(cam, 21, 27, amp=0.005, freq=10)
K.render_block(s, mode, KEYF, __file__)
