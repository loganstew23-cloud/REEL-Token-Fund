"""SHOT 11 (38.43-42.57 s, F50): Mailboxes the size of houses. Pigeons the size of planes.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]
SOUTH STREET after the town sneeze: every mailbox is 10x (13 m, over the 5 m house roofs), a 7 m garden gnome stands between two
houses, the giant cat still loafs on the neighbour roof. Fast 24 mm drone flythrough east down the street: on "Mailboxes" (f3) the
camera rushes past the giant mailboxes, their red flags flipping up as it passes; on "houses" (f19) mailbox + house side by side.
On "pigeons" (f29) a 14x pigeon (8 m wingspan) swoops over the roofs, flapping, its shadow sweeping the street, and passes low over
the camera on "planes" (f41) while the people on the sidewalks duck; the camera turns to follow it away over the square."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 50; KEYF = dict(a=5, b=19, c=40)
rad = math.radians

s = B.reset(spp=spp, pct=pct)
W.sky()
W.ground(fields=False); W.south_street(); W.square(statue_on=False)
T.anim_setup(FRAMES)
SW_N, SW_S = 0.12, 0.12

# ---- giant mailboxes (10x, from the ground: the 1x posts stood at z 0.12 on the grass, so re-base them at z 0)
mail = {}
for k in range(5):
    nm = f's_mail{k}'; o = bpy.data.objects[nm]
    o.location.z = -0.02; o.scale = (10, 10, 10); mail[k] = o
# flags: lying flat, flip up as the camera passes (x -23.5 / -7.5 / 8.5)
for k, f in ((1, 4), (2, 15), (3, 25)):
    pv = K.flag_pivot(mail[k], f's_mail{k}')
    A.key_obj(pv, 1, rot=(-90, 0, 0)); A.key_obj(pv, f, rot=(-90, 0, 0)); A.key_obj(pv, f + 2, rot=(12, 0, 0)); A.key_obj(pv, f + 4, rot=(0, 0, 0))

# ---- giant gnome between the houses x -24 and -8, giant cat on the neighbour roof (from shot 06)
gg = W.gnome('giant_gnome', 0.7); gg.location = (-16.0, -45.0, -0.02); gg.rotation_euler = (0, 0, rad(200)); gg.scale = (10, 10, 10)
cat = W.cat('cat', 15); W.cat_lie(cat); cat['root'].location = (24, -46.5, 4.2); cat['root'].rotation_euler = (0, 0, rad(200))
for f, a in ((1, 0), (20, 10), (34, -8), (44, -30), (FRAMES, -34)):      # it watches the pigeon go by
    cat['head'].rotation_euler = (0, 0, rad(a)); cat['head'].keyframe_insert('rotation_euler', frame=f)

# ---- the giant pigeon: swoops in over the roofs (SE), low over the street + camera, away over the square (NW)
P = W.pigeon('giant_pigeon', 14.0); pr = P['root']
path = [(20, Vector((24, -72, 3.5))), (27, Vector((17, -57, 13))), (32, Vector((11, -46, 12))), (37, Vector((6.5, -36.5, 9.5))),
        (41, Vector((3.8, -29.5, 8.6))), (46, Vector((1.2, -21, 10))), (FRAMES, Vector((-1, -14, 12)))]
for i, (f, p) in enumerate(path):
    nx = path[i + 1][1] if i + 1 < len(path) else p + (p - path[i - 1][1])
    A.key_obj(pr, f, loc=p, rot=(8 if f < 41 else -8, 8 if f < 37 else -6, A.face_to(p, nx)))
A.key_obj(pr, 1, loc=Vector((30, -86, 2.5)), rot=(0, 0, A.face_to(path[0][1], path[1][1])))
W.flap(P, 1, FRAMES, per=4, amp=55)

# ---- people on the sidewalks: look up, then duck as it passes over (f36-42)
def ducker(c, loc, rz, f_look, f_duck, walk_to=None):
    if walk_to:
        A.walk(c, 1, f_look - 2, loc, walk_to, period=8, expr='smile'); loc = walk_to
    else:
        A.plant(c, 1, loc, rz, 'idle', 'smile')
    up = A.face_to(loc, (8, -40))
    A.plant(c, f_look, loc, up, 'stand', 'shock', head=(-30, 0, 0), la=(10, 25), ra=(10, 25), le=40, re=40)
    A.plant(c, f_duck - 1, loc, up, 'stand', 'scream', head=(-20, 0, 0), la=(150, 25), ra=(150, 25), le=110, re=110)
    A.plant(c, f_duck + 1, loc, up, 'duck', None, la=(165, 20), ra=(165, 20), le=125, re=125, lift=-0.033 * c.h)
    A.plant(c, FRAMES, loc, up, 'duck', None, la=(165, 20), ra=(165, 20), le=125, re=125, lift=-0.04 * c.h, head=(-6, 0, 0))
ducker(W.townie(1, 'walker'), (-2.0, -24.9, SW_N), -90, 30, 37, walk_to=(3.0, -24.9, SW_N))
ducker(W.townie(7, 'looker'), (6.5, -25.2, SW_N), 0, 31, 38)
ducker(W.townie(3, 'busman'), (4.2, -35.0, SW_S), 180, 32, 39)

# ---- camera: fast drone flythrough east along the road, tilt up to the pigeon, turn to follow it away
cam = B.cam((0, 0, 0), (0, 0, -1), lens=24)
T.cam_key(cam, 1,  Vector((-44.0, -28.8, 3.0)), Vector((-27.0, -36.5, 7.0)), lens=24)
T.cam_key(cam, 8,  Vector((-33.0, -29.2, 3.4)), Vector((-15.0, -37.0, 7.5)), lens=24)
T.cam_key(cam, 19, Vector((-19.5, -29.4, 3.9)), Vector((-7.5, -38.0, 6.8)), lens=24)
T.cam_key(cam, 28, Vector((-11.0, -29.2, 4.3)), Vector((12.0, -50.0, 11.0)), lens=24)
T.cam_key(cam, 35, Vector((-7.5, -29.0, 4.4)), Vector((5.0, -37.0, 8.6)), lens=24)
T.cam_key(cam, 41, Vector((-6.0, -28.9, 4.4)), Vector((3.0, -31.0, 7.6)), lens=24)
T.cam_key(cam, FRAMES, Vector((-4.6, -28.7, 4.3)), Vector((4.0, -24.5, 9.6)), lens=24)

B.finish()

A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
