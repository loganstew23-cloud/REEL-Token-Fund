"""Proof that the toolkit builds a NEW world from scratch: a sunny seaside cliff town (no snow), a lighthouse made from
primitives, two new characters, a car and a cat. Nothing here comes from the reference video's story.
usage: /opt/bpy/bin/python new_world_demo.py -- [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
import toolkit as T

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pct = int(argv[0]) if argv else 30; spp = int(argv[1]) if len(argv) > 1 else 8
s = T.reset(samples=spp, exposure=-1.0); s.render.resolution_percentage = pct

# 1) world = a height field
T.set_ground(T.coast(cliff_h=12.0, shore_y=-30.0, slope=0.06))
T.sky(elev=38, azim=35, strength=0.5); T.sun(elev=38, azim=35, energy=5.0, color=(1.0, 0.9, 0.75))
grass = T.pbr('grass', rgb=(0.3, 0.52, 0.22), rough=0.95)
ter = T.terrain(size_x=700, y0=-120, y1=420, step=3, mat=grass)
sea = T.box('sea', (2400, 1400, 0.2), (0, -730, 0.0), T.water_mat())

# 2) a town = pastel houses round a centre on the ground
T.sunny_town(center=(10.0, 40.0), n=26, seed=4)
T.forest(ter, count=6000, zmin=6, zmax=200, keep_out=[((10.0, 40.0), 80), ((-22.0, -12.0), 25)])

# 3) an item from primitives: a striped lighthouse on the cliff
lx, ly = -22.0, -16.0; lz = T.height(lx, ly)
red, white = T.toon('lh_red', (0.85, 0.12, 0.1)), T.toon('lh_white', (0.96, 0.96, 0.94))
for k in range(6):
    c = T.cyl(f'lh{k}', 2.2 - k * 0.12, 2.2 - (k + 1) * 0.12, 2.6, (lx, ly, lz + 1.3 + k * 2.6), red if k % 2 == 0 else white, seg=32)
    T.outline(c, 0.06)
T.cyl('lh_gallery', 1.9, 1.9, 0.35, (lx, ly, lz + 15.9), T.toon('lh_dark', (0.1, 0.1, 0.12)), seg=32)
T.sphere('lh_lamp', 0.9, (lx, ly, lz + 17.0), T.glow('lamp_glow', (1.0, 0.85, 0.5), 6.0))
cap = T.cyl('lh_cap', 1.3, 0.0, 1.6, (lx, ly, lz + 18.4), red, seg=32); T.outline(cap, 0.05)

# 4) new characters
P = Vector((-6.0, -14.0, 0)); P.z = T.height(P.x, P.y)
fisher = T.character('fisher', h=1.62, body=(0.98, 0.78, 0.12), belly=1.15, beard=(0.85, 0.85, 0.85), hat=(0.12, 0.22, 0.5))
fisher.place((P.x, P.y, P.z), rot_z=math.radians(15)); fisher.expr('smile')
fisher.pose(armR=((-0.2, -0.05, 1.15), (-0.28, -0.05, 1.45)))                 # waving
girl = T.character('girl', h=1.12, body=(0.85, 0.22, 0.45), hair=(0.35, 0.18, 0.08), scarf=(0.2, 0.6, 0.9))
girl.place((P.x + 1.3, P.y + 0.3, T.height(P.x + 1.3, P.y + 0.3)), rot_z=math.radians(-10)); girl.expr('laugh')

# 5) props from the kit
car = T.car('car', (0.15, 0.55, 0.8)); car['root'].location = (P.x + 5.5, P.y + 4.0, T.height(P.x + 5.5, P.y + 4.0)); car['root'].rotation_euler = (0, 0, math.radians(70))
cat = T.cat('cat'); cat['root'].location = (P.x - 1.2, P.y - 0.4, T.height(P.x - 1.2, P.y - 0.4))

# 6) light + camera + render
T.key_light(P + Vector((0, 0, 1)), (0.6, -1.0, 0.8), dist=20, size=12, energy=9000)
cam = T.camera(P + Vector((2.5, -9.5, 2.0)), P + Vector((-3.0, 8.0, 3.5)), lens=24)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'new_world_demo.jpg'); T.render(out); print('wrote', out)
