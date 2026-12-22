"""SHOT 06 (F39): The footprints@6 led@13 up to a castle@20 made of storm@29 clouds.@33
Bare giant footprints, pressed deep into the frozen cloud with glowing rims, lead up the lane. I walk beside them, hop down into one, climb out; the lens cranes up from the prints: a castle of dark storm cloud, one gold window, lightning inside its walls. I turn round: did you see THAT?
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, kit_q2 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=7, b=21, c=34); rad = math.radians
s = W.setup('castle', spp, pct); T.anim_setup(F)
# ---- footprints first (they push the ground down), then the ground
SZ = 4.6; OY = .8; PR = [(-1.8, -3.5, 5, SZ, True), (1.75, 1.3, -4, SZ, False)] + [((-1.75, 1.75)[k % 2], 6.3 + 5.2 * k, (4, -4)[k % 2], SZ, k % 2 == 0) for k in range(15)]
Q.set_prints(PR); W.cloudland(near=(-3.4, 3.4, -4.5, 66), fine=.15, seed=4); W.aurora(F)
# ---- camera path (needed by the window glow)
C0, C1 = Vector((.35, -5.7, 4.7)), Vector((-.4, -8.7, 6.3)); P0, P1 = rad(-33), rad(8.2)
def path(f):
    t = (f - 1) / (F - 1); t = min(1.0, t * 1.12); e = .75 * T.ease(t) + .25 * t; c = C0.lerp(C1, e); p = P0 + (P1 - P0) * e; y = rad(2.0) * (1 - e); return c, c + Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))) * 30, 25
Q.castle(F, C1)
for sx, y, z0, sd in ((-1, 80, -5, 3), (1, 82, -5, 8)): W.cloud_tower((sx * 21, y, z0), 12.5, sd, n=7, tall=1.0)        # heaps left and right of the gate
# ---- lightning inside the walls
SL = Q.fill('StormL', (0, Q.CY - 16, 40), 0, '#cdb8ff', 6)
for k0, f0, v in ((0, 13.5, .55), (1, 20, 1.0), (0, 24, .5), (2, 29, 1.25), (1, 30.2, .8), (0, 33, 1.2), (2, 34.2, .8), (1, 36.5, .7)):
    for df, q in ((-.6, 0), (0, 1), (.7, .25), (1.3, .85), (2.2, .30), (3.6, 0)): Q.flash(f0 + df, k0, v * q)
for k in range(3): Q.flash(-1, k, 0)
for f0, v in ((20, 1), (29, 1.3), (33, 1.1), (36.5, .6)):
    for df, q in ((-.6, 0), (0, 1), (.7, .25), (1.3, .8), (3.2, 0)): SL.data.energy = 90000 * v * q; SL.data.keyframe_insert('energy', frame=f0 + df)
# ---- toys the baby lost on the way
for x, y, sz, k, rot in ((-8.2, 13.5, 4.2, 0, (0, 0, 24)), (-11.5, 17.6, 4.6, 3, (0, 0, -12)), (-9.6, 15.4, 4.0, 1, (0, 0, 50)), (10.4, 25, 5.4, 4, (28, 0, 38))): Q.toy_block((x, y, (W.cz(x, y) + sz * .42) if k != 1 else W.cz(-8.2, 13.5) + 4.2 * .92 + 2.0), sz, k, rot)
Q.ball((8.0, 15.5, W.cz(8.0, 15.5) + 1.7), 2.1)
# ---- me
m = Q.me(); X = 1.75; H0 = W.cz0(X, .2)
g = lambda x, y: W.cz0(x, y) + .02
def step(f, x, y, sg, z=None, rz=180, ex=None, head=(8, 0, 0), wv=(6, 0, 6), **k): Q.act(m, f, (x, y + OY, g(x, y + OY) if z is None else z), rz - (360 if f > 18 else 0), ex, 'stand', **{**dict(la=(-sg * 28, 10), ra=(sg * 28, 10), le=24, re=24, ll=(sg * 26, 0), rl=(-sg * 26, 0), lk=12 if sg > 0 else 46 if sg < 0 else 34, rk=12 if sg < 0 else 46 if sg > 0 else 34, body=(4, sg * 5, 0), head=head), **k}); Q.wave(m, f, wv[0], wv[1], wv[2], f)
step(1, 1.35, -1.85, 1, ex='open', head=(20, 52, 0)); step(3, 1.45, -1.25, 0, head=(22, 60, 0)); step(5, 1.60, -.65, -1, head=(20, 44, 0)); step(7, X, -.10, 0, head=(28, 0, 0), rk=24, lk=24)
D_ = -.79; Y1, Y2 = 1.55, 2.75
step(8.6, X, .05, 0, ll=(38, 0), rl=(38, 0), lk=72, rk=72, la=(-46, 10), ra=(-46, 10), body=(26, 0, 0), head=(4, 0, 0))                                                      # crouch
Q.act(m, 10.3, (X, .85 + OY, g(X, .8) + .42), 180, None, free=True, la=(120, 40), ra=(120, 40), le=20, re=20, ll=(40, 6), rl=(20, 6), lk=60, rk=50, body=(2, 0, 0), head=(6, 0, 0)); Q.wave(m, 10.3, 60, 0, 10)       # hop
step(11.8, X, Y1, 0, D_, ll=(44, 4), rl=(44, 4), lk=84, rk=84, la=(50, 40), ra=(50, 40), body=(22, 0, 0), head=(0, 0, 0), wv=(90, 0, 8))                                         # land
step(13.3, X, Y1 + .1, 0, D_, rz=110, la=(20, 40), ra=(20, 40), ll=(4, 0), rl=(4, 0), lk=8, rk=8, body=(0, 0, 0), head=(4, -20, 0)); step(14.8, X - .05, 2.0, 0, D_, rz=34, ex='shock', la=(24, 84), ra=(24, 84), le=20, re=20, ll=(2, 3), rl=(2, 3), lk=5, rk=5, body=(-4, 0, 0), head=(-8, -8, 0), wv=(24, 0, 10))      # it is as big as my bedroom!
step(16.2, X - .12, 2.35, 0, D_, rz=20, la=(18, 92), ra=(18, 92), le=10, re=10, ll=(2, 3), rl=(2, 3), lk=5, rk=5, body=(-5, 0, 3), head=(-9, -4, 4)); step(17.3, X - .3, Y2, -1, D_, head=(-6, 0, 0), rz=-50)
XE = X - 1.02; HR = lambda dy: (XE - .02, Y2 + .2 + dy + OY, .10)                 # rim on the left side of the print
step(18.4, X - .52, Y2 + .2, 0, D_ + .06, rz=-90 + 360, L=HR(-.42), R=HR(.42), body=(14, 0, 0), head=(-10, 0, 0), ll=(12, 0), rl=(12, 0), lk=24, rk=24)
Q.act(m, 20.2, (X - .72, Y2 + .2 + OY, D_ + .33), -90, 'strain', free=True, L=HR(-.42), R=HR(.42), body=(30, 0, 0), head=(-14, 0, 0), ll=(96, 6), rl=(10, 0), lk=100, rk=30); Q.wave(m, 20.2, 40, 0, 8)
step(22, X - 1.35, Y2 + .25, 0, rz=266, ex='flat', ll=(70, 4), rl=(30, 4), lk=96, rk=70, la=(50, 14), ra=(50, 14), le=30, re=30, body=(34, 0, 0), head=(-20, 0, 0))
step(23.8, X - 1.75, Y2 + .5, 1, rz=222, ex='open', head=(-16, 0, 0)); step(25.4, .02, Y2 + 1.1, 0, rz=186, head=(-24, 0, 0)); step(27, .0, Y2 + 1.75, -1, rz=180, head=(-28, 0, 0)); YE = Y2 + 2.15
step(28.4, .0, YE, 0, rz=180, la=(4, 12), ra=(4, 12), ll=(0, 0), rl=(0, 0), lk=2, rk=2, body=(-6, 0, 0), head=(-34, 0, 0))
step(29.8, .0, YE - .22, 0, rz=180, ex='shock', la=(120, 30), ra=(120, 30), le=70, re=70, ll=(20, 4), rl=(20, 4), lk=44, rk=44, body=(-10, 0, 0), head=(-26, 0, 0), wv=(40, 0, 14))                      # flash: I duck
step(31.6, .0, YE - .30, 0, rz=176, la=(60, 30), ra=(60, 30), le=70, re=70, ll=(4, 3), rl=(4, 3), lk=10, rk=10, body=(-8, 0, 0), head=(-30, 10, 0))
PT = dict(ll=(2, 4), rl=(2, 4), lk=5, rk=5)                              # to the lens, arm back at the castle: see THAT?
step(34, .02, YE - .34, 0, rz=62, ex='shock', la=(6, 122), le=4, ra=(26, 20), re=60, body=(-3, 0, 0), head=(-6, -46, 0), wv=(20, 20, 12), **PT)
step(36.4, .02, YE - .34, 0, rz=58, la=(2, 112), le=2, ra=(30, 24), re=74, body=(-5, 0, 3), head=(-8, -48, 5), wv=(10, 0, 10), **PT); step(38, .02, YE - .34, 0, rz=58, la=(4, 126), le=2, ra=(30, 24), re=74, body=(-3, 0, 2), head=(-6, -48, 5), wv=(6, 0, 10), **PT); step(41, .02, YE - .34, 0, rz=58, la=(2, 114), le=2, ra=(30, 24), re=76, body=(-5, 0, 3), head=(-8, -48, 6), wv=(6, 0, 10), **PT)
K_ = Q.fill('KeyWarm', (-2.6, -4.0, 4.4), 210, '#ffd2a0', 1.0); Q.fill('PrintBlue', (2.2, 2.4, 2.2), 60, '#6fc8ff', .8)
for f, y, e in ((1, -5, 210), (20, -2.5, 230), (30, -1.0, 380), (40, -1.0, 420)): K_.location.y = y; K_.keyframe_insert('location', frame=f); K_.data.energy = e; K_.data.keyframe_insert('energy', frame=f)
r = random.Random(6)
for k in range(3):                                                       # ice glitter in the air
    o = W.put(W.join([T.sphere('fl', r.uniform(.010, .026), (r.uniform(-9, 9), r.uniform(-1.5, 24), r.uniform(.2, 11)), B.glow('SnowDot', '#dff2ff', 1.0), seg=6, ring=4) for _ in range(120)], f'Glit{k}'), (0, 0, 0)); o.visible_shadow = False
    for f in (1, F + 3): o.location = (math.sin(k * 2 + f * .05) * .6, .3 * k, 1.0 - f * .04 - .3 * k); o.keyframe_insert('location', frame=f)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
