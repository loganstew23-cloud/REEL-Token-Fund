"""SHOT 10 (F53): and at the very@8 end,@12 one door@24 with sunlight@34 coming@40 out from under@47 it.@50
The end of the hall: a door as high as a house, gold stars nailed on, the handle far too high. Gold light pours out under it. I walk up small with a very long shadow; @40-45 something big walks past behind the door: two feet darken the light, I freeze.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q3 as Q
W, T, B, BT, A, Vector = Q.W, Q.T, Q.B, Q.BT, Q.A, Q.Vector
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 53; KEYF = dict(a=10, b=30, c=50); rad = math.radians
s = Q.start(spp, pct, F, azim=-20, elev=55, e=.30, c=(.60, .62, 1.0), amb=.30); Q.hall(3, 5, F); Q.door()
# ---- camera: slow push, low over the carpet behind me
C0, C1 = Vector((.55, 42.0, .9)), Vector((.05, 49.0, 1.15))
def path(f): t = (f - 1) / (F - 1); t = .55 * t + .45 * T.ease(max(0, min(1, t))); p = C0.lerp(C1, t); return p, p + Vector((-.01, 1, .235 - .015 * t)) * 10, 21
# ---- light under the door: breathes, then two giant feet walk past it
Q.door_light(F, 70000, ((-1, .85), (8, 1.0), (16, .88), (26, 1.05), (34, 1.25), (39, 1.2), (42, .72), (45, .80), (47, 1.25), (50, 1.32), (55, 1.2)), 11, x=-1.5)
for k in (0, 1):
    e = B.empty(f'Foot{k}', (12, 72.55, 0)); K_ = B.mat('GiantFootShade', '#3a1c4c', .8, haze=False); B.rbox(f'ft{k}', (3.3, .12, 1.8), (.1, 0, 1.15), K_, e, .05); [setattr(T.sphere(f'to{k}{j}', .50, (-1.35 + .62 * j, 0, .50), K_, (1, .14, 1), 16, 10), 'parent', e) for j in range(5)]
    st = ((36, 11, 0), (38.5, 11, .3), (40.5, 2.9, 0), (44.5, 2.9, 0), (47, -11, .5), (55, -11.5, .3)) if k == 0 else ((36, 12, 0), (40.5, 12, .3), (42.8, -4.1, 0), (47, -4.1, 0), (49, -12, .5), (55, -12.5, .3))
    for f, x, z in st: A.key_obj(e, f, (x, 72.55, z))
# ---- toys at the sides
Q.block((-6.4, 61.5, 0), 2.7, 0, 18); Q.block((-6.1, 61.6, 2.7), 2.0, 2, -14); Q.block((-6.0, 57.2, 0), 1.7, 1, 40); Q.crayon((5.7, 58.0, 0), 6.0, '#ff5a7a', 118, .55); Q.block((5.8, 64.5, 0), 2.4, 3, -25); Q.jar_far((-4.6, 51.5, 0), .62, 5, F); Q.jar_far((4.4, 54.2, 0), .72, 0, F); Q.crayon((-6.0, 66.5, 0), 5.0, '#3fb8ff', 60, .5)
for x, y, z, c, sd in ((-4.9, 60, 11.6, 0, -1), (4.9, 60, 12.0, 1, 1)): Q.comet((x, y, z), F, c, .95, sd)
Q.zap(F); Q.dust(F, (-6, 6, 45, 70, .2, 9), 330, 5, lambda q: any((q - path(f)[0]).length < 4.5 for f in (1, 14, 27, 40, 53)), ('#ffd86a', '#ffe9a8', '#ffb84a'))
# ---- me
m = W.me(); Z = .05; rz = 180
hd = lambda f: dict(head=(-14 - 14 * W.sm(6, 16, f), 6 * math.sin(f / 6), 0), body=(1, 0, 0))
A.walk(m, 1, 29, (-.25, 48.6, Z), (-.55, 54.2, Z), period=8, rot_z=rz, over=hd, sw=28, kn=46)
S = (-.56, 54.4, Z)
def P(f, ex=None, loc=S, r=rz, **k): A.plant(m, f, loc, r, 'stand', ex, Z, **k)
P(32, None, la=(4, 10), ra=(20, 12), re=30, head=(-24, 0, 0)); P(35, None, r=176, la=(6, 14), ra=(96, 4), re=82, head=(-10, 0, 5), body=(5, 0, 2)); P(39, None, r=176, la=(8, 14), ra=(98, 2), re=84, head=(-4, 0, 7), body=(9, 0, 4), lk=8, rk=4)
P(41, 'shock', la=(34, 40), le=50, ra=(40, 40), re=50, head=(-10, -10, 0), body=(-9, 0, 0), lift=.03); P(42.5, None, (-.55, 54.05, Z), la=(44, 46), le=60, ra=(44, 46), re=60, head=(-12, -24, 0), body=(-11, 0, 0), ll=(14, 4), rl=(-14, 4), lk=10, rk=12); P(45, None, (-.55, 53.95, Z), la=(40, 40), le=70, ra=(40, 40), re=70, head=(-10, 16, 0), body=(-9, 0, 0), ll=(12, 4), rl=(-12, 4), lk=10, rk=10); P(48, None, (-.55, 53.95, Z), la=(26, 28), le=56, ra=(26, 28), re=56, head=(-18, 30, 3), body=(-6, 0, 0), ll=(10, 4), rl=(-10, 4), lk=8, rk=8); P(55, None, (-.55, 53.95, Z), la=(20, 24), le=44, ra=(20, 24), re=44, head=(-26, 8, 0), body=(-5, 0, 0), ll=(10, 4), rl=(-10, 4), lk=8, rk=8)
# ---- cool fill on my back, coloured shelf light
b = W.light('BackFill', (0, 0, 0), 46, '#9fb4ff', 1.0); [(setattr(b, 'location', path(f)[0] + Vector((1.6, .6, 2.4))), b.keyframe_insert('location', frame=f)) for f in range(-1, F + 4, 6)]
W.light('SideL', (-5.4, 52, 4.0), 420, '#ff6ab8', 1.2); W.light('SideR', (5.6, 56, 4.5), 420, '#4fb8ff', 1.2); W.light('DoorTop', (0, 62, 17), 1900, '#8f9cff', 3.0)
cam = T.camera(*path(1)[:2], 21)
for f in range(-1, F + 4, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
Q.dim(.35); W.finish(); A.render_block(s, mode, KEYF, __file__)
