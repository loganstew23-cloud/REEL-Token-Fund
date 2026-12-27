"""SHOT 10 (F64): But@4 people@6 lose@10 bigger@13 things@16 than@19 socks.@22 By@33 dark,@36 Atlantis@43 was@49 blocking@51 my@55 driveway.@57
Dusk -> night. I stand on my porch with a mug; up the lane a plane, a pirate ship and a lighthouse are parked under the mountain. I stroll down the steps; lamps and windows come on; the camera slides across the road and turns with me until
Atlantis fills the gap beside my house. I look up at it, look at you, press my car key: the tiny car stuck in its cave blinks.
usage: /opt/bpy/bin/python shot10.py -- a|b|c|anim|<frame,frame,10.5> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 64; KEYF = dict(a=12, b=47, c=61); sm, rad = W.sm, math.radians
s = W.setup('evening', spp, pct); T.anim_setup(F)
W.lane(-24, 62, skip={(1, -1), (1, 0), (1, -2)}, far=False, trees=False, lights=False)
for o in [o for o in list(W.bpy.data.objects) if o.name.startswith('P_rlamp') and (o.location - Vector((-4.5, -3.9, 0))).length < .3]: W.bpy.data.objects.remove(o)      # Atlantis took this lamp's place
T.box('skirt', (2.1, .07, .72), (-6.95, -3.52, .36), W.M('RowTrim', '#fffaf0', .5))
for k, ((x, y), q, z) in enumerate((((-9.5, -7.7), (5.0, 4.2), .04), ((-4.8, -7.8), (1.2, 3.6), .135), ((-2.6, -8.4), (2.2, 4.0), .014))): Q.spill((x, y, z), q, [(1, .02), (14 + 5 * k, .02), (44, .9), (66, 1)] if k else None, k)
W.pile((0, 112, 4), 52, 80, n=1100, s=6.5, face=-90)
bpy.data.objects['drive'].location.x -= .25      # its edge lay over the kerb
Q.plane((-1.1, 8.6, .0), -20, .85); Q.ship((.4, 23, W.lz(23) + .35), 38, 30); Q.lighthouse((2.6, 40, W.lz(40) - .2), 1.15)
W.scatter(46, (-3.8, 3.8, -3, 34), 7, keep=lambda x, y: abs(x + 1.1) > 1.9 or not 4.5 < y < 12.5); W.scatter(16, (-5.6, -4.2, 1.5, 30), 9)
Q.atlantis((-24.2, -7.75, 0), 90, 1.0); car = Q.car((-9.6, -7.5, .02), 84, .95); Q.blink(car, ((57, 58.4), (60, 61.4), (63, 65)))
# ---- light: dusk to dark
for f in range(1, F + 3, 3): W.state(f, sm(16, 42, f), None, sm(20, 40, f))
def fl(name, loc, p0, p1, c, r=.5):
    l = W.light(name, loc, p0, c, r)
    for f, k in ((1, 0), (20, 0), (34, .7), (42, 1)): l.data.energy = p0 + (p1 - p0) * k; l.data.keyframe_insert('energy', frame=f)
    return l
fl('Porch', (-6.6, .4, 3.2), 20, 130, '#ffc070', .3); fl('Lamp', (4.3, 3.9, 3.4), 0, 420, '#ffc070', .5); fl('City', (-9.5, -6.8, 13), 0, 2600, '#ffd890', 2); fl('Sea', (-8.5, -11, 4.5), 0, 420, '#a8d0ff', 1)
# ---- camera: one slide across the road while it turns to the city
def path(f):
    t = sm(6, 66, f) * .5 + sm(6, 58, f) * .5; yaw = -4 - 74 * t; pit = 7 + 18 * sm(24, 64, f); l = Vector((-3.9 + 6.7 * t, -8.7 - .1 * t, 1.75 - .45 * t)); d = Vector((math.sin(rad(yaw)) * math.cos(rad(pit)), math.cos(rad(yaw)) * math.cos(rad(pit)), math.sin(rad(pit)))); return l, l + d * 10, 25.5 - 4 * t
# ---- me
m = W.me(); Q.mug(m, 'L'); ky = Q.keys(m, 'R', 1.6); P0 = (-6.0, -1.65, .82); MUG = dict(la=(34, 4), le=66)
A.plant(m, 1, P0, 78, 'stand', 'meh', head=(-4, 26, 0), ra=(0, 8), **MUG); m.gaze(1, .6, .1)
A.plant(m, 6, P0, 78, 'stand', None, head=(-8, 26, 2), ra=(0, 8), la=(52, -8), le=104); A.plant(m, 10, P0, 78, 'stand', None, head=(-12, 24, 0), ra=(0, 8), la=(56, -10), le=112)      # a sip while looking up the lane
A.plant(m, 13, P0, 72, 'stand', 'flat', head=(-2, 20, 6), ra=(4, 8), **MUG); m.gaze(13, .6, .3); A.plant(m, 15.5, P0, 60, 'stand', None, head=(0, 0, 0), ra=(4, 8), **MUG)
ST = [(-5.70, -1.8, .74), (-5.34, -2.0, .54), (-4.98, -2.25, .34), (-4.6, -2.55, .13)]      # step by step down
for j, (x, y, z) in enumerate(ST):
    L_ = j % 2 == 0; A.plant(m, 17 + j * 2.4, (x, y, z), 50 - 8 * j, 'stand', None, head=(8, 0, 0), ll=(18, 0) if L_ else (-14, 0), lk=20 if L_ else 30, rl=(-14, 0) if L_ else (18, 0), rk=30 if L_ else 20, ra=(14 if L_ else -14, 8), **MUG)
E = (-2.5, -6.25, 0); B.LK.gait(m, 25, 39.5, (-4.45, -2.8, .12), E, 'walk', 10, 22, None, 1, 1, lambda f: dict(MUG, head=(-2 - 16 * sm(34, 41, f), -40 * sm(30, 41, f), 0)))
A.plant(m, 41.3, E, 16, 'stand', None, head=(-20, -50, 0), ra=(0, 8), **MUG); A.plant(m, 44, E, 6, 'stand', 'open', head=(-24, -62, 0), ra=(0, 8), **MUG); m.gaze(44, -.5, .6); A.plant(m, 49, E, 6, 'stand', None, head=(-28, -64, 0), ra=(0, 8), **MUG)
A.plant(m, 52, E, 28, 'stand', 'meh', head=(-2, 24, 0), ra=(20, 14), re=30, **MUG); m.gaze(51, -.5, .6); m.gaze(53, .3, .1)
for f, k in ((55, 0), (56.6, 1), (58, .2), (59.6, 1), (61, .2), (62.6, 1), (66, .2)): A.plant(m, f, E, 34, 'stand', None, head=(-3 + 3 * k, 26, 4), ra=(14 - 5 * k, 66), re=78 + 8 * k, **MUG)
fc = W.face_light((0, -8.2, 2.5), 0, '#ffd0a0')
for f, v in ((1, 40), (24, 40), (44, 125), (66, 125)): fc.data.energy = v; fc.data.keyframe_insert('energy', frame=f)
for f, p in ((1, (-4.2, -5.6, 3.4)), (18, (-4.0, -5.8, 3.2)), (42, (-.6, -8.4, 2.5))): fc.location = p; fc.keyframe_insert('location', frame=f)
cam = T.camera(*path(1)[:2], 24)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.render(s, mode, KEYF, __file__)
