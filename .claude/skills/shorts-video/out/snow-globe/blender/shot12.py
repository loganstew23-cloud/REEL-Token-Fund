"""SHOT 12 (45.82-48.73 s, F35): We landed on a carpet the size of a country.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]
ROOM mode, night bedroom, warm desk-lamp glow from above. f1-6: I drop out of the dark and land FACE-FIRST on the giant carpet
tufts (each tuft 7 m tall, taller than me), a poof of snow + glitter and a shock ring; f8 bounce; f16-30 I push myself up and look
around ('shock' -> 'open'). Townies crawl / get up beside me. DRONE PULL-UP REVEAL (f8-35, lens 22 -> 14): broken pieces of the
town scattered on the rug (houses on their sides, the clock tower snapped in two, the Christmas tree on its side still lit, a lamp
post), the rug going on forever, a giant SOCK lying like a mountain, a giant toy block with a 7, the desk + lamp glowing above."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q3 as K

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = argv[0] if argv else 'a'; pct = int(argv[1]) if len(argv) > 1 else 100; spp = int(argv[2]) if len(argv) > 2 else 16
FRAMES = 35; KEYF = dict(a=1, b=7, c=30)
rad = math.radians
F_LAND, F_CARPET, F_SIZE, F_COUNTRY = 6, 13, 21, 27

s = W.setup('room', spp=spp, pct=pct)
W.bedroom(); K.ceiling()
Z0 = W.FLOOR_Z + 0.01 * W.S_ROOM                    # rug top
TOP = Z0 + 6.6                                       # tuft tops (pile 7, scaled 0.7-1.25)
TOPM = TOP + 3.4                                     # where I lie: the two carpets overlap here, tufts reach Z0+13 (ray-cast), median 9.9
MX, MY = 0.0, -360.0
W.carpet((MX, MY), r=42.0, density=1.4, pile=7.0, name='CarpetNear', seed=4)
W.carpet((MX, MY), r=330.0, density=0.45, pile=7.0, name='CarpetFar', seed=8)
blk = bpy.data.objects['R_block0']; blk.location = (120.0, -235.0, Z0 + 0.03 * W.S_ROOM); blk.rotation_euler = (0, 0, rad(-25))

# ---------------------------------------------------------------- the broken town scattered on the rug
D = B.empty('Debris', (0, 0, 0))
def house(i, loc, rot, wc, rc, w=10.0, d=8.0, sink=-1.2):
    h = W.snow_house(f'dh{i}', (loc[0], loc[1], TOP), 0, wc, rc, w=w, d=d, seed=i, ropes=False)
    h.rotation_euler = tuple(rad(a) for a in rot); K.rest_on(h, TOP, sink); return h
house(0, (MX + 16, MY + 14), (0, 90, 35), '#e8b86a', '#7a2e2e')
house(1, (MX - 24, MY - 10), (-90, 0, -40), '#9cc3d5', '#2c3e50')
house(2, (MX + 38, MY - 24), (180, 0, 70), '#e9a7a0', '#4e342e', 9, 7)
house(3, (MX - 46, MY + 30), (0, -100, 10), '#b9d39b', '#24323f', 9, 7)
house(4, (MX + 6, MY + 52), (25, 80, -60), '#efe6d6', '#5b3a7a')
house(5, (MX - 70, MY - 40), (0, 90, 120), '#f2c49b', '#1f4e79', 9, 7)
house(6, (MX + 70, MY + 40), (-90, 10, 20), '#c9b7e0', '#3b2f4f', 9, 7)
tb_ = K.tower_piece('bottom'); tb_.location = (MX - 14, MY + 24, TOP - 2.0); tb_.rotation_euler = (rad(8), rad(-6), rad(20))
tt_ = K.tower_piece('top'); tt_.location = (MX - 4, MY + 30, TOP); tt_.rotation_euler = (rad(84), rad(4), rad(-70)); K.rest_on(tt_, TOP, -1.5)
xt = W.xmas_tree('XTreeFallen', (MX + 12, MY - 14, TOP), h=8.5); xt.rotation_euler = (rad(88), 0, rad(-120)); K.rest_on(xt, TOP, -1.0)
lp = W.street_lamp('lampFallen', (MX - 9, MY - 20, TOP), 0, D); lp.rotation_euler = (rad(-86), 0, rad(30)); K.rest_on(lp, TOP, -0.3)
for k, (x, y, sc) in enumerate([(MX + 4, MY + 4, 5.0), (MX - 8, MY + 8, 3.5), (MX + 22, MY - 4, 4.0)]):
    W.pine(f'pineF{k}', (x, y, TOP), sc, k).rotation_euler = (rad(85), 0, rad(k * 70))
    K.rest_on(bpy.data.objects[f'pineF{k}'], TOP, -0.4)
K.sock('Sock', (MX - 95, MY + 75, Z0), 35, s=1.1)
K.rest_on(bpy.data.objects['Sock'], Z0, 0.0)

# ---------------------------------------------------------------- me: land face-first, push up, look around
c = W.me()
LAND = Vector((MX, MY, TOP))
def lie(f, z, pose, expr=None, rx=90, **over):
    c.root.location = (LAND.x, LAND.y, z); c.root.rotation_euler = (rad(rx), 0, rad(150)); c.P(pose, **over); c.key(f)
    if expr: c.face(f, expr)
U = c.U
lie(1, TOPM + 14.0, 'lie', 'scream', rx=60, la=(150, 30), ra=(150, 30), ll=(10, 10), rl=(-10, 10), head=(-20, 0, 0))
lie(4, TOPM + 4.5, 'lie', None, rx=82, la=(170, 25), ra=(170, 25), ll=(15, 8), rl=(-5, 8))
lie(F_LAND, TOPM + 2.2 + 0.45 * U, 'lie', 'achoo', rx=92, la=(165, 35), ra=(165, 35), le=10, re=10, ll=(0, 12), rl=(0, 12))
lie(F_LAND + 2, TOPM + 2.2 + 0.8 * U, 'lie', None, rx=88, la=(160, 40), ra=(160, 40), ll=(10, 12), rl=(-8, 12), lk=20)
lie(F_LAND + 4, TOPM + 2.2 + 0.45 * U, 'lie', None, rx=91, la=(165, 38), ra=(165, 38), ll=(0, 12), rl=(0, 12))
lie(16, TOPM + 2.2 + 0.45 * U, 'lie', 'tired', rx=91, la=(160, 38), ra=(160, 38), ll=(0, 12), rl=(0, 12))
lie(21, TOPM + 2.2 + 0.9 * U, 'push', 'shock', rx=55, la=(60, 10), ra=(60, 10), le=20, re=20, head=(-40, 0, 0), lk=40, rk=40)
lie(27, TOPM + 2.2 + 1.0 * U, 'push', 'open', rx=40, la=(55, 10), ra=(55, 10), le=15, re=15, head=(-45, 30, 0), lk=60, rk=60)
lie(FRAMES, TOPM + 2.2 + 1.0 * U, 'push', None, rx=40, la=(55, 10), ra=(55, 10), le=15, re=15, head=(-45, -30, 0), lk=60, rk=60)
# small + short poof (lead review: the big one hid me): it clears by f10, so I read lying there f7-16
B.puff('landpuff', LAND + Vector((0, 0, 3.4 + 2.4)), (0, 0, 1), F_LAND, reach=1.1, size=0.13, n=8, life=5, seed=5, spread=1.6)
B.ring('landring', (LAND.x, LAND.y, TOPM + 1.6), F_LAND, r1=6.0, life=4, thick=0.12)
rg = bpy.data.objects['landring']                    # blocky.ring only thins z: at the end it stays a flat white ring of radius r1
rg.hide_render = False; rg.keyframe_insert('hide_render', frame=1); rg.hide_render = True; rg.keyframe_insert('hide_render', frame=F_LAND + 4)
for k, (dx, dy, rz, pa, pb, ex) in enumerate([(3.5, 2.0, 210, 'crawl_a', 'crawl_b', 'worried'), (-3.0, 4.0, 100, 'tired', 'stand', 'shock')]):
    x = W.townie(k + 2, f'tL{k}'); p0 = Vector((MX + dx, MY + dy, TOPM - 0.6))
    for j, f in enumerate(range(1, FRAMES + 1, 6)):
        if pa.startswith('crawl'):
            x.root.location = p0 + Vector((0.25 * j, -0.15 * j, 0.0)); x.root.rotation_euler = (0, 0, rad(rz)); x.P(pa if j % 2 else pb); x.key(f)
        else:
            A.plant(x, f, p0, rz, pa if f < 18 else pb, None, ground=TOPM - 0.6, head=(-20, 10 * (j % 2), 0))
    x.face(1, ex)

T.anim_setup(FRAMES)
# the rug sits in the desk's shadow (the lamp is ON the desk): a big soft warm spill from above = the lamp's glow off the ceiling,
# plus a cool moon fill from the window side
W.face_light(LAND + Vector((-20, 40, 0)), LAND + Vector((-120, 160, 820)), 2.2e6, 420, color=(1.0, 0.74, 0.48), name='LampSpill')
W.face_light(LAND + Vector((0, 60, 0)), LAND + Vector((500, 900, 500)), 8e5, 300, color=(0.55, 0.65, 1.0), name='MoonSpill')
def me_pt(f):
    bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()
    return c.pelvis.matrix_world.translation.lerp(c.neck.matrix_world.translation, 0.4)
M6, M12, M16 = me_pt(F_LAND + 1), me_pt(12), me_pt(16)
# me readable on the dark rug: a warm key from the camera side + a cool RIM from behind (light-linked to me only) so my blue
# puffer + red beanie pop off the blue tufts
W.face_light(M6, M6 + Vector((2.5, -3.0, 3.5)), 260, 2.5, color=(1.0, 0.82, 0.62), name='MeKey')
K.kid_light(M6 + Vector((-1.6, 2.4, 1.6)), 420, color=(0.75, 0.88, 1.0), name='MeRim', prefix='me.')

# ---------------------------------------------------------------- camera: CLOSE on the landing (I fill a third of the frame) ->
# hold while I lie there (f7-16) -> drone pull-up reveal (country-sized rug by 'country' f27)
LK = LAND + Vector((0, 0, 5.8))
cam = B.cam(LAND + Vector((2.5, -5.0, 9.0)), M6, lens=24, focus=4, fstop=4.0); cam.data.clip_end = 60000
K.cam_roll_key(cam, 1, LAND + Vector((2.6, -5.2, 10.9)), LAND + Vector((0, 0, 14.4)), roll=-6, lens=22, focus=6, fstop=4.0)
K.cam_roll_key(cam, F_LAND, M6 + Vector((1.3, -2.6, 2.3)), M6, roll=-3, lens=24, focus=3.7, fstop=4.0)
K.cam_roll_key(cam, 11, M12 + Vector((1.4, -2.8, 2.5)), M12, roll=-2, lens=24, focus=4.0, fstop=4.0)
K.cam_roll_key(cam, 16, M16 + Vector((1.7, -3.4, 3.2)), M16, roll=0, lens=23, focus=4.9, fstop=4.5)
K.cam_roll_key(cam, 21, LAND + Vector((6.0, -14.0, 17.0)), LK + Vector((0, 3, 0)), roll=3, lens=20, focus=22, fstop=6)
K.cam_roll_key(cam, F_COUNTRY, LAND + Vector((20.0, -58.0, 90.0)), LK + Vector((-3, 36, 0)), roll=6, lens=16, focus=105, fstop=8)
K.cam_roll_key(cam, FRAMES, LAND + Vector((34.0, -105.0, 170.0)), LK + Vector((-8, 60, 0)), roll=6, lens=14, focus=200, fstop=8)

B.finish()
B.shake(cam, F_LAND, F_LAND + 4, amp=0.03, freq=7, seed=5)
A.lean_paths(s)
A.render_block(s, mode, KEYF, __file__)
