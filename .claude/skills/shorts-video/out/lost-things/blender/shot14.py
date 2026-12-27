"""SHOT 14 (F82): It@4 was@5 a@7 girl,@10 taller@19 than@23 the@25 clouds,@26 holding@38 a@41 toy@43 box@46 with@50 two@52 empty@55 spots.@59 One@70 was@72 dog-shaped.@74
Sunrise on the hilltop. Biscuit and I from behind, small, looking up at a colossal kneeling girl with clouds at her shoulders. She blinks, smiles, leans down and sets her toy box on the edge in front of us: two empty slots. Biscuit trots over and sits down in front of the one that has his shape.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, kit_q6 as Q, kit_q5 as Q5
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 82; KEYF = dict(a=6, b=26, c=79); sm = W.sm
s = Q.setup(spp, pct); T.anim_setup(F); _, fill = Q.lights()
Q.hilltop(ledge=9.6, keep=lambda x, y: abs(x) > (3.4 if y > 3 else 2.3 if y > -2 else 1.6)); g = Q.girl(); bx = Q.box((0, 9, -2)); Q.halo((0, 400, 330), 260, .9)
low = Q.halo((0, 460, 60), 460, 1.0, 'HaloLow', ('#ffe08a', '#ff9a6a', '#ff5f9a')); low.scale.y = 330; Q.dawn(3, 30, F, fill, low)
# clouds at her shoulders, drifting
for k, (x, y, z, sz) in enumerate(((-30, 31, 29, 13), (31, 33, 27, 13), (-20, 22, 17, 8.5), (21, 23, 19, 8.5), (-70, 95, 34, 18), (68, 100, 30, 18), (-34, 130, 42, 17), (40, 140, 46, 18), (-120, 190, 58, 30), (125, 200, 60, 30), (-60, 260, 70, 28), (75, 270, 66, 28))):
    e = Q.cloud((x, y, z), sz, k); d = (1 if x < 0 else -1) * .03 * sz
    for f in (-2, F + 6): e.location.x = x - d * f / 40; e.keyframe_insert('location', frame=f)
# she: upright and far -> leans down -> the box comes up from behind the edge and is set down
def box_at(f): t = sm(37, 50, f); return Vector((0, 24.4 - 15.4 * t, -1.2 * (1 - sm(34, 44, f)) + 9.0 * math.sin(math.pi * sm(34.5, 51.5, f))))
xh = Q.BW / 2 + .43 * g.U
for f in [1, 8, 14, 20, 25] + list(range(27, 54, 2)) + [58, 64, 72, F + 4]:
    t = sm(23, 34, f); p = box_at(f); y = 37 - 7 * sm(37, 50, f); P = 11 - 15 * t + .3 * math.sin(f * .16)
    u = sm(25, 33, f); L = Vector((18.6, y - 7, P + 2.6)).lerp(Vector((xh, p.y + 1.6, p.z + 2.6)), u)
    m = Q.hands_to(g, f, L, (-L.x, L.y, L.z), y, P, 2 + 6 * t + 10 * sm(38, 50, f), (24 + 0 * t + 1.5 * math.sin(f * .2), 6 * math.sin(f * .09), 5 * sm(8, 20, f)))
    if max(m) > .1: print('miss', f, m)
for f in range(-1, F + 5):
    bx['root'].location = box_at(f); bx['root'].keyframe_insert('location', frame=f)
g.face(1, 'smile'); g.face(20, 'sleep'); g.face(21.5, 'smile'); g.face(30, 'grin'); g.gaze(1, 0, -.9)
# me + Biscuit
m = W.me(); X, Y = -1.15, 2.6; look = lambda f: -30 * sm(3, 14, f) + 34 * sm(40, 52, f)
A.walk(m, 1, 8, (X, Y - 1.4, 0), (X, Y, 0), 9, 180, over=lambda f: dict(head=(look(f), 0, 0)))
for f in (10, 16, 26, 38, 48, 52): A.plant(m, f, (X, Y, 0), 180, 'stand', None, head=(look(f), 0, 0), la=(8, 12 + 6 * sm(8, 16, f)), ra=(8, 12 + 6 * sm(8, 16, f)), body=(-6 * sm(4, 14, f) * sm(52, 42, f), 0, 0))
m.face(1, 'open'); m.face(60, 'smile')
A.walk(m, 53, 68, (X, Y, 0), (-1.42, 7.8, 0), 8, 184, over=lambda f: dict(head=(2, -8, 0)))
for f, k in ((70, 0), (74, 1), (86, 1)): A.plant(m, f, (-1.42, 7.8, 0), 186 - 40 * k, 'stand', None, head=(4, -20, 5 * k), la=(6, 8), ra=(6, 8))
d = W.Dog('biscuit', (.75, 2, 0), 180)
Q5.gallop(d, 1, 8, (.75, Y - 1.5, 0), (.75, Y - .2, 0), 5, .03, 26, 8)
for f in (10, 40, 51): d.sit(f, (.75, Y - .2, 0), 180, head=(8 + 22 * sm(9, 15, f) * sm(51, 42, f), 0, 0)); Q5.paws(d, f)
Q5.gallop(d, 53, 66, (.75, Y - .2, 0), (1.33, 7.75, 0), 5, .07, 36, 14); r0 = d.rz
d.sit(71, (1.38, 7.95, 0), r0 + (270 - r0 + 180) % 360 - 180); Q5.paws(d, 71); d.sit(75, (1.38, 7.95, 0), d.rz, head=(2, 0, 0)); Q5.paws(d, 75); d.sit(86, (1.38, 7.95, 0), d.rz, head=(8, 0, 6)); Q5.paws(d, 86); d.wag(1, F + 4)
W.face_light((.3, 5.6, 2.9), 90, '#ffe2c0', .8)
def path(f):
    up = sm(2, 24, f); dn = sm(36, 66, f); go = .12 * f / F + .88 * sm(42, 81, f)
    loc = Vector((-.1, -4.3, 1.25)).lerp(Vector((.06, 4.35, 1.6)), go); loc.z += 1.5 * math.sin(math.pi * sm(10, 78, f))
    el = 5 + 39 * up - 37.6 * dn; return loc, loc + Vector((0, 10 * math.cos(math.radians(el)), 10 * math.sin(math.radians(el)))), 19
cam = T.camera(*path(1)[:2], 19); [T.cam_key(cam, f, path(f)[0], path(f)[1], lens=19) for f in range(1, F + 3, 2)]
W.finish(); A.render_block(s, mode, KEYF, __file__)
