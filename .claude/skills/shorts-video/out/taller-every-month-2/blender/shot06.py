"""SHOT 06 (16.97-20.60 s): Then the old lady who used to pat my head asked me to get her cat down.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]
NEIGHBOUR LAWN (house x -24, north side), DAY. A very tall tree (14 m) with the orange cat on a branch near the top, tail flicking.
Me (12 m) stand beside it. The OLD LADY (pink top, grey bun) at the tree's foot tugs my loose shoelace like a bell-pull
(three tugs, fr 1-9, 'frown'). Fr 10-17 I bend way down to look at her ('chill', brows up). Fr 18-23 "pat my head": she wags a
finger up at my face (the old pat-on-the-head lady). Fr 27 "asked": she points straight up at the cat, talking ('open'/'frown').
Fr 28-38 the camera tilts up the trunk to the cat (35 "cat": cat looks down, tail flicks); fr 34-44 I straighten and my head
enters the top of frame looking up at the cat ('meh').
Camera: low behind the old lady (3/4 from her left), then tilts up the trunk to the cat."""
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
FRAMES = 44; KEYF = dict(a=6, b=21, c=40)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-50, x1=0)
K.fix_lamps()
K.hide(['vt3', 'vt1'])                 # verge trees that would sit inside the tall tree / my legs
T.anim_setup(FRAMES)

# ---------------------------------------------------------------- the tall tree + the cat
TREE = Vector((-24.3, 12.4, 0.0)); TH = 14.0
tr = W.tree('cat_tree', tuple(TREE), h=TH, seed=1)
for o in tr.children:                  # a slimmer crown so a branch can stick out of it
    if '_c' in o.name: o.scale = (0.8, 0.8, 0.85)
TIP = K.tree_branch('cat_branch', tr, TH, side=(0.62, -0.78), z=0.83, length=6.8, r=0.2)
CAMEND = Vector((-23.7, 5.9, 10.9))
cat = W2.cat('cat', tuple(TIP), rot_z=K.face_to(TIP, CAMEND) + 25)
K.tail_flick(K.H['cat_tail'], 1, FRAMES, step=4, amp=30)
nk = K.H.get('cat_neck') or bpy.data.objects['cat_neck']
K.key_obj(nk, 1, rot=(0, 0, 0)); K.key_obj(nk, 30, rot=(0, 0, 0)); K.key_obj(nk, 34, rot=(-25, 0, 20)); K.key_obj(nk, 40, rot=(-25, 0, -10)); K.key_obj(nk, 44, rot=(-20, 0, 5))

# ---------------------------------------------------------------- me
GX, GY, GR = -18.6, 11.6, -90           # facing -X (the tree), my left foot is the lady side
me = W2.giant(12)
LADY = Vector((-21.7, 9.8, 0.0))
def my(f, expr=None, lean=0, target=None, nod=0, **kw):
    d = dict(body=(lean, 0, 0), ll=(lean, 4), rl=(lean, 4), la=(4, 6), ra=(4, 6), le=12, re=12)
    d.update(kw)
    def post(c):
        if target is not None:
            h = K.look_at(c, target); c.neck.rotation_euler = (rad(h[0] + nod), rad(0), rad(h[1]))
    K.plant(me, f, (GX, GY, 0), GR, 'stand', expr, post=post, **d)
LH = LADY + Vector((0, 0, 1.5))
my(1, 'meh', 0, LH)
my(9, None, -3, LH, nod=-4)                                     # tiny anticipation
my(14, 'chill', 46, LH, la=(30, 10), ra=(30, 10), le=30, re=30)  # bend way down to her
my(17, None, 42, LH, la=(28, 10), ra=(28, 10), le=30, re=30)
my(26, None, 43, LH, nod=4, la=(28, 10), ra=(28, 10), le=30, re=30)
my(31, 'meh', 40, LH, la=(28, 10), ra=(28, 10), le=30, re=30)
my(38, None, 2, TIP + Vector((0, 0, 0.3)))                       # straighten up to the cat
my(44, None, 0, TIP + Vector((0, 0, 0.3)), nod=2)
me.set_face('flat', 'eyes_chill', None, f=40)
brow = K.brow_up(me); me.set_face('smirk', 'eyes_chill', None, f=1)
me.set_face('smirk', 'eyes', 'brow_up', f=14); me.set_face('smirk', 'eyes_chill', 'brow_up', f=22); me.set_face('flat', 'eyes_chill', None, f=36)

# shoelace on my LEFT sneaker (the side she stands on)
K.shoelace(me, 'L')

# ---------------------------------------------------------------- the old lady
ol = W.townie(1, 'oldlady')
RZ = 72                                  # faces me (+X), a touch toward the camera
def ld(f, pose='stand', expr=None, lean=0, **kw):
    d = dict(body=(lean, 0, 0), ll=(lean, 3), rl=(lean, 3)); d.update(kw)
    K.plant(ol, f, tuple(LADY), RZ, pose, expr, **d)
TUG_A = dict(la=(42, 4), ra=(46, -6), le=30, re=30, head=(-28, 0, 0))
TUG_B = dict(la=(14, 4), ra=(18, -6), le=50, re=50, head=(-30, 0, 4))
ld(1, 'stand', 'frown', -2, **TUG_A)
ld(2, 'stand', None, -14, **TUG_B)     # tug!
ld(4, 'stand', None, -2, **TUG_A)
ld(5, 'stand', None, -16, **TUG_B)     # tug!
ld(7, 'stand', None, -2, **TUG_A)
ld(8, 'stand', 'angry', -18, **TUG_B)  # TUG!
ld(11, 'stand', None, -4, la=(4, 6), ra=(10, 6), le=20, re=20, head=(-32, 0, 0))
ld(15, 'stand', 'worried', -6, la=(4, 6), ra=(10, 6), le=20, re=20, head=(-42, 0, 0))   # whoa, that face coming down
# "pat my head": wags a finger up at my face
for i, f in enumerate((18, 20, 22, 24)):
    ld(f, 'stand', 'frown' if i == 0 else None, -4, la=(-6, 30), le=110, ra=(150, 10 + (8 if i % 2 else -8), 0), re=10, head=(-40, 0, 6))
# "asked me to get her cat down": points straight up at the cat
ld(26, 'stand', None, -2, la=(-6, 30), le=110, ra=(120, 10), re=40, head=(-30, 0, 0))
ld(28, 'stand', 'open', -6, la=(-6, 30), le=110, ra=(172, 18), re=0, head=(-48, 0, 0))
ld(31, 'stand', 'frown', -5, la=(-6, 30), le=110, ra=(168, 18), re=0, head=(-50, 0, 0))
ld(35, 'stand', 'open', -6, la=(-6, 30), le=110, ra=(172, 16), re=0, head=(-52, 0, 0))
ld(39, 'stand', 'frown', -5, la=(-6, 30), le=110, ra=(170, 18), re=0, head=(-50, 0, 0))
ld(44, 'stand', None, -5, la=(-6, 30), le=110, ra=(170, 18), re=0, head=(-50, 0, 0))

# the loose lace: from my left sneaker's bow, along the lawn, up to her right hand (hooked) until she lets go at fr 16
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
bow = K.H['lace_end'].matrix_world.translation.copy()
hand = B.empty('lady_lacehand', (0, 0, -0.9 * ol.U), ol.el['R'])
bpy.context.view_layer.update(); hp = hand.matrix_world.translation.copy()
g1 = Vector((bow.x - 0.6, bow.y - 0.5, 0.03)); g2 = Vector((hp.x + 0.5, hp.y - 0.1, 0.03))
lace = T.tube('lace_loose', [tuple(bow), tuple(g1), tuple(g2), tuple(hp)], 0.045, B.mat('Lace', '#ffffff', rough=0.6))
hk = lace.modifiers.new('hook', 'HOOK'); hk.object = hand; hk.vertex_indices_set([3]); hk.matrix_inverse = hand.matrix_world.inverted()
hk.strength = 1.0; hk.keyframe_insert('strength', frame=15); hk.strength = 0.0; hk.keyframe_insert('strength', frame=17)   # she drops it

# ---------------------------------------------------------------- camera: low behind her, then up the trunk to the cat
cam = B.cam((0, 0, 0), (0, 0, -1), lens=22)
CATP = TIP + Vector((0, 0, 0.4))
for f, loc, look, lens in ((1, (-25.6, 6.6, 0.7), (-20.8, 10.4, 1.3), 22),
                           (10, (-25.5, 6.7, 0.75), (-20.9, 10.5, 2.4), 21),
                           (17, (-25.4, 6.8, 0.85), (-21.0, 10.4, 4.0), 19),      # my face comes down into frame
                           (26, (-25.3, 6.9, 0.95), (-21.2, 10.4, 4.3), 19),
                           (30, (-25.2, 7.0, 1.2), CATP + Vector((-2.0, 1.5, -7.0)), 19),
                           (35, (-24.6, 6.3, 6.0), CATP + Vector((-0.6, 0.4, -2.2)), 24),    # crane up the trunk
                           (40, CAMEND + Vector((0.1, 0.1, -0.2)), CATP + Vector((0.5, 0.4, -0.6)), 26),
                           (44, CAMEND, CATP + Vector((0.55, 0.4, -0.55)), 27)):
    T.cam_key(cam, f, Vector(loc), Vector(look), lens=lens, focus=(LADY if f < 30 else CATP), fstop=5.6)

B.finish()
K.render_block(s, mode, KEYF, __file__)
