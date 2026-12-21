"""Approval look frame (shot 01, the hook's peak): the whole globe shaking. Me mid-air on the plaza, houses jumping on their ropes,
snow blasting up, Christmas tree rocking, camera rolled. python look.py -- [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import world as W, blocky as B, toolkit as T, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pct = int(a[0]) if a else 40; spp = int(a[1]) if len(a) > 1 else 16
rad = math.radians
ME = (0.6, -19.6, 0.04); ROT = 18; LIFT = 5.4; CAM = (1.5, -22.9, 6.4); LOOK = (-2.0, 4.0, 11.0)
s = W.setup('globe', spp=spp, pct=pct, blur=False)
W.globe(); W.town()
t = W.H['town']
# the shake: houses hop (ropes go taut), tree rocks
for ho, inf in W.H['houses']:
    k = W.H['houses'].index((ho, inf)); ph = (k * 1.7) % 3.0
    ho.location.z = 1.2 + 2.0 * abs(math.sin(ph)); ho.rotation_euler.x = rad(4 * math.sin(ph * 2)); ho.rotation_euler.y = rad(5 * math.cos(ph * 3))
for k in range(7):
    g = bpy.data.objects.get(f'XTree_gift{k}'); g.location.z += 2.5 + k * 1.1; g.location.x += (k % 3 - 1) * 2.5; g.location.y += 2.0; g.rotation_euler = (k * 0.7, k * 0.4, k)
W.H['xtree'].rotation_euler = (rad(-7), rad(6), 0); W.H['xtree'].location.z = 0.35
# me, mid-air, flailing
c = W.me(); c.root.parent = t
c.at(1, ME, ROT, 'stand', 'open', lift=LIFT, la=(40, 120, 0), ra=(70, 135, 0), le=35, re=20, ll=(35, 20), rl=(-20, 10), lk=60, rk=25, head=(-4, -6, 10), body=(-16, 6, -14))
x1 = W.townie(1, 'tA'); x1.root.parent = t; x1.at(1, (3.5, -12.0, 0.04), 150, 'panic_b', 'scream', lift=7.5, body=(40, 0, 25))
x2 = W.townie(3, 'tB'); x2.root.parent = t; x2.at(1, (-9.0, -9.0, 0.04), 230, 'scream', 'scream', lift=2.4, body=(-15, 0, 10))
x3 = W.townie(6, 'tC'); x3.root.parent = t; x3.at(1, (-9.5, -2.0, 0.04), 200, 'panic_a', 'open', lift=8.5, body=(-30, 0, 40))
# snow: the whole globe's snow blasted up + a dense close layer round the camera
W.snow(n=26000, size=(0.05, 0.11))
W.snow('SnowNear', n=900, size=(0.025, 0.05), half=6.0, centre=(ME[0], ME[1], 14 + LIFT), seed=9)
for o in W.H['snows']: W.snow_set(o, 1, (0, 0, 0), 7.0, 0.3)
B.finish()
cam = B.cam(CAM, LOOK, lens=16, focus=(Vector(ME) + Vector((0, 0, LIFT + 1)) - Vector(CAM)).length, fstop=4.0)
W.face_light(Vector(ME) + Vector((0, 0, LIFT + 1.4)), Vector(CAM) + Vector((-1.0, 0.5, 1.0)), 120, 2.0)
cam.rotation_euler.rotate_axis('Z', rad(-24))     # barrel roll mid-dive
s.frame_set(1)
from bpy_extras.object_utils import world_to_camera_view as w2c
for n in ['me', 'tA', 'tB', 'tC', 'XTree', 'ClockTower'] + [f'lamp{k}' for k in range(12)] + [f'house{k}' for k in range(19)]:
    o = bpy.data.objects.get(n)
    if o:
        p = w2c(s, cam, (c.pelvis if n == 'me' else o).matrix_world.translation + Vector((0, 0, 0 if n == 'me' else 1.5)))
        if 0 < p.z and -0.1 < p.x < 1.1 and -0.1 < p.y < 1.1: print('VIS', n, round(p.x, 2), round(p.y, 2), 'd', round(p.z, 1))
print('ME pelvis', c.pelvis.matrix_world.translation, 'root', c.root.matrix_world.translation)
if os.environ.get('DRY'): sys.exit()
T.render(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'look', 'hook.jpg'))
