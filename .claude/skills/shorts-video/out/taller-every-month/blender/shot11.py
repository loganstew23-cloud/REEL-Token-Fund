"""SHOT 11 (35.29-39.36 s): Month eight, eight four. My mom moves my bed into the garage.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
GARAGE, seen from inside, low, looking out down the driveway. The sectional garage door rolls up (fr 2-14) and reveals daylight:
MOM at the foot of my little bed (on casters), grinning, and me (m8, 2.80 m; ankles + wrists showing) hugging my pillow - taller
than the 2.6 m opening. "Eight four" (fr 15): I stand there, then shrug. On "mom moves my bed" (fr 22-40) she pushes it in toward
the camera, beaming; I follow and on "into the garage" (fr 36-44) duck under the opening, then straighten up inside, head just under
the ceiling ('meh'). Camera: slow pull back as the bed rolls in."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 49; KEYF = dict(a=16, b=31, c=46)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
if os.environ.get("NOBLUR"): s.render.use_motion_blur = False
W.sky()
H = W.town(detail=0.5, downtown_on=False, school_on=False, x0=-14, x1=38)
K.fix_lamps()
DRIVE, GFLOOR = 0.05, 0.06

# ---- bed on casters, no pillow (I carry it); fill light inside the garage so faces coming in read against the bright day
bed = W.bed('mybed', (9.2, 13.4, DRIVE), 180, 1.5, blanket='#3b6fd8'); K.casters(bed, 'mybed')
bpy.data.objects['mybed_pillow'].hide_render = True
W.area('gg_fill', (10.2, 20.0, 2.75), 32, 2.4, (1.0, 0.95, 0.88), rot=(rad(-60), 0, 0))
bpy.data.lights['gg_light'].energy *= 0.5
# garage clutter in the foreground (depth; the floor isn't an empty void)
Mbx = B.mat('Cardboard', '#c49a6c', rough=0.8); Mtp = B.mat('Tape', '#e8d9b0', rough=0.6)
for k, (x, y, z, sx, sy, sz, rz) in enumerate([(8.45, 22.9, 0.06, 0.7, 0.6, 0.5, 8), (8.5, 22.85, 0.56, 0.55, 0.5, 0.4, -6),
                                               (7.9, 23.6, 0.06, 0.6, 0.6, 0.45, 20)]):
    b = B.rbox(f'gbox{k}', (sx, sy, sz), (x, y, z + sz / 2), Mbx, None, 0.02, rot=(0, 0, rad(rz)))
    T.box(f'gbox{k}_t', (sx + 0.01, 0.08, 0.01), (0, 0, sz / 2), Mtp).parent = b
tc = B.rbox('toolchest', (0.6, 0.45, 0.9), (12.2, 22.9, 0.51), B.mat('ToolRed', '#d63031', rough=0.35), None, 0.03)
for k in range(4): T.box(f'tc_dr{k}', (0.5, 0.02, 0.012), (0, -0.23, -0.3 + k * 0.2), B.mat('Chrome', '#dfe6ea', rough=0.2, metal=0.9)).parent = tc
mom = W.mom(); me = W.hero(8)
pil = K.pillow('my_pillow', 1.3); pil.parent = me.pelvis; pil.location = (0, -0.58 * me.U - 0.13, 1.3 * me.U); pil.rotation_euler = (0, rad(10), 0)
T.anim_setup(FRAMES)
K.garage_roll(H, 2, 14, z_top=2.86)      # track high under the 3.0 m ceiling

# ---------------------------------------------------------------- MOM: at the bed foot, grinning, then pushes it in
BY0, BY1 = 13.2, 20.0               # bed centre y (start -> parked in the garage)
def bed_at(f, y):
    bed.location = (9.2, y, DRIVE if y < 17.0 else GFLOOR); bed.keyframe_insert('location', frame=f)
for f, y in ((1, BY0), (22, BY0), (24, BY0 + 0.15), (40, BY1 - 0.1), (43, BY1)):
    bed_at(f, y)
def my(y): return y - 0.85 - 0.36  # mom root behind the headboard (bed turned: head end toward her)
MX = 9.2
K.act(mom, 1, (MX, my(BY0), DRIVE), 180, 'stand', 'grin', ground=DRIVE, la=(40, 4), ra=(40, 4), le=50, re=50, head=(-4, 0, 0))
K.act(mom, 14, (MX, my(BY0), DRIVE), 180, 'stand', None, ground=DRIVE, la=(40, 4), ra=(130, 10), le=50, re=20, head=(-4, 0, 8))   # 'ta-da'
K.act(mom, 18, (MX, my(BY0), DRIVE), 180, 'stand', 'happy', ground=DRIVE, la=(40, 4), ra=(120, 12), le=50, re=30, head=(-2, 0, -6))
K.act(mom, 21, (MX, my(BY0) - 0.1, DRIVE), 180, 'push', 'grin', ground=DRIVE, body=(6, 0, 0), le=40, re=40)   # anticipation (sit back)
K.walk(mom, 23, 40, (MX, my(BY0 + 0.15), DRIVE), (MX, my(BY1 - 0.1), GFLOOR), period=8, rot_z=180, sw=22,
       over=lambda f: dict(la=(78, 4), ra=(78, 4), le=12, re=12, body=(20, 0, 0), head=(-14, 0, 0)))
K.act(mom, 43, (MX, my(BY1), GFLOOR), 180, 'stand', 'happy', ground=GFLOOR, la=(60, -15), ra=(60, -15), le=70, re=70, head=(-6, 0, 6))
K.act(mom, FRAMES, (MX, my(BY1), GFLOOR), 180, 'stand', None, ground=GFLOOR, la=(65, -18), ra=(65, -18), le=75, re=75, head=(-6, 0, -4))

# ---------------------------------------------------------------- ME (m8): hug the pillow, shrug, follow, duck under the opening
HUG = dict(la=(42, -22), ra=(42, -22), le=78, re=78)
HX, HY = 11.25, 16.45                # right at the opening: my head is hidden behind the 2.6 m header from in here
K.act(me, 1, (HX, HY, DRIVE), 180, 'stand', 'meh', ground=DRIVE, head=(-2, 0, 4), **HUG)
K.act(me, 14, (HX, HY, DRIVE), 180, 'stand', None, ground=DRIVE, head=(-2, 0, 4), **HUG)
# "eight four": bend down and peek in under the header (fr 16-20), hold, shrug
PEEK = dict(HUG, body=(34, 0, 0), head=(-30, 0, 0), ll=(30, 0), rl=(30, 0), lk=20, rk=20)
K.act(me, 16, (HX, HY - 0.1, DRIVE), 180, 'stand', None, ground=DRIVE, **dict(PEEK, body=(20, 0, 0), head=(-14, 0, 0)))
K.act(me, 18, (HX, HY - 0.2, DRIVE), 180, 'stand', None, ground=DRIVE, **dict(PEEK, body=(38, 0, 0), head=(-34, 0, 0)))
K.act(me, 20, (HX, HY - 0.2, DRIVE), 180, 'stand', None, ground=DRIVE, **PEEK)
K.act(me, 24, (HX, HY - 0.2, DRIVE), 180, 'stand', None, ground=DRIVE, **dict(PEEK, head=(-30, 0, 12), lift=0.05))   # little shrug
K.act(me, 27, (HX, HY - 0.2, DRIVE), 180, 'stand', None, ground=DRIVE, **PEEK)
# wait for the bed to pass, then duck through and straighten up inside (ceiling 3.0)
DUCK = dict(PEEK, body=(36, 0, 0), head=(-32, 0, 0))
K.act(me, 33, (HX, HY - 0.15, DRIVE), 180, 'stand', None, ground=DRIVE, **DUCK)
K.act(me, 35, (HX, HY + 0.3, DRIVE), 180, 'stand', None, ground=DRIVE, **dict(DUCK, ll=(32, 0), rl=(-8, 0), rk=30))
K.act(me, 37, (HX, HY + 1.0, GFLOOR), 180, 'stand', None, ground=GFLOOR, **dict(DUCK, ll=(-8, 0), rl=(32, 0), lk=30))
K.act(me, 39, (HX, HY + 1.75, GFLOOR), 180, 'stand', None, ground=GFLOOR, **dict(DUCK, ll=(30, 0), rl=(-6, 0), rk=30))
K.act(me, 41, (HX, HY + 2.6, GFLOOR), 180, 'stand', None, ground=GFLOOR, **dict(DUCK, ll=(-6, 0), rl=(30, 0), lk=30))
K.act(me, 42, (HX, HY + 3.1, GFLOOR), 180, 'stand', None, ground=GFLOOR, **dict(DUCK, body=(20, 0, 0), head=(-18, 0, 0)))
K.act(me, 44, (HX, HY + 3.45, GFLOOR), 180, 'stand', None, ground=GFLOOR, head=(-26, 0, 0), **HUG)     # look up at the ceiling
K.act(me, 46, (HX, HY + 3.45, GFLOOR), 180, 'stand', None, ground=GFLOOR, head=(-22, 0, 0), **HUG)
K.act(me, FRAMES, (HX, HY + 3.45, GFLOOR), 180, 'stand', None, ground=GFLOOR, head=(-4, 0, 6), **HUG)
me.face(16, 'meh'); me.face(43, 'flat'); me.face(47, 'meh')

# ---------------------------------------------------------------- camera: inside, low, looking out; pulls back as the bed comes in
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
T.cam_key(cam, 1, Vector((9.9, 23.9, 1.1)), Vector((10.4, 15.0, 1.75)), lens=26, focus=7.4, fstop=5.6)
T.cam_key(cam, 14, Vector((9.9, 24.0, 1.12)), Vector((10.4, 15.0, 1.75)), lens=26, focus=7.5, fstop=5.6)
T.cam_key(cam, 30, Vector((9.95, 24.4, 1.18)), Vector((10.5, 15.5, 1.8)), lens=25, focus=6.5, fstop=5.6)
T.cam_key(cam, FRAMES, Vector((10.2, 24.7, 1.3)), Vector((10.75, 16.0, 1.95)), lens=24, focus=5.4, fstop=5.6)

B.finish()
# render cost: a closed interior makes every path bounce to the limit; 1 diffuse bounce is plenty under the fill light
s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 1; s.cycles.max_bounces = 3
K.render_block(s, mode, KEYF, __file__)
