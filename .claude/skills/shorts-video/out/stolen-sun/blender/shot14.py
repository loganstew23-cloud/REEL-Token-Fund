"""SHOT 14 (F46): By@4 morning,@6 the sun@15 was back,@20 and the whole@31 town@34 cheered.@39
I ride the Sun down out of the clouds like a pony: red sled on top, rope for reins, glasses on, scarf flying. Light sweeps down the towers, ice lets go of the walls, colours come back; the lunch crew on the beam and the whole street throw their arms up, confetti.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 46; KEYF = dict(a=8, b=22, c=43); rad = math.radians; R = 8.5; YS = 24.0; ZG = .02
W.SUN = Vector((-700, -500, 420)); dy = list(W.DAY); dy[0], dy[1], dy[2], dy[3] = '#2a86e6', '#59b4f7', '#b4e2ff', '#cfeeff'; W.DAY = tuple(dy)      # the Sun is HERE, so no second sun glow in the sky: clean blue morning
s = W.setup('city', spp, pct); T.anim_setup(F); W.city(F, i=(-3, 2), j=(-1, 7), seed=5, cars=False)
for f, n in ((1, 1), (4, .97), (10, .72), (17, .32), (24, .04), (28, 0), (50, 0)): W.state(f, night=n)
for f, v in ((1, 1), (12, 1), (34, 0), (50, 0)): W.state(f, frost=v)
for f, v in ((1, 1), (12, 1), (30, 0), (50, 0)): W.state(f, lit=v)
W.aurora(F)
# ---- the Sun comes down, the camera stays in front of it: one slow pull back and down
def sz(f): t = max(0, min(1, (f - 1) / 39)); return 60 + (12.6 - 60) * (T.ease(t) * .7 + t * .3) + .25 * math.sin(f * .35)
def path(f):
    t = max(0, min(1, (f - 1) / (F - 1))); t = T.ease(t) * .65 + t * .35; z = sz(f); c0 = Vector((1.6, YS - 12.5, 60 + R + 1.7)); c1 = Vector((1.7, -8.5, 24.0)); k = t
    up = 2.1 + 1.0 * k; return Vector((c0.x + (c1.x - c0.x) * k, c0.y + (c1.y - c0.y) * k, z + R + up)), Vector((.2 * k, YS, z + R + .5 - 5.6 * k)), 25
su = W.sun((0, YS, sz(1)), R, path(24)[0], 2.6); hd = (path(24)[0] - Vector((0, YS, sz(24)))).normalized(); W.H['halo'].location = -hd * R * 1.35      # glow stays behind the rider
g = W.light('SunIn', (0, YS, 0), 1, '#ffc65a', 3.5).data; go = bpy.data.objects['SunIn']
ride = B.empty('Ride', (0, YS, 0)); RS = 1.75; ride.scale = (RS,) * 3; Rp = W.two('Rope', '#e8c07a', '#b98a48', 5, .9)
for f in range(1, F + 5, 2):
    z = sz(f); su.location = (0, YS, z); go.location = su.location; ride.location = (0, YS, z + R); w = 3.2 * math.sin(f * .42); ride.rotation_euler = (rad(1.5 * math.sin(f * .6)), rad(w), 0); W.H['sunball'].rotation_euler = (rad(-(f - 1) * .8), rad(w), 0); [o.keyframe_insert('location', frame=f) for o in (su, go, ride)]; [o.keyframe_insert('rotation_euler', frame=f) for o in (ride, W.H['sunball'])]
for f, v in ((1, 1.0), (10, 1.25), (22, 1.0), (30, .80), (50, .75)): g.energy = 62000 * v; g.keyframe_insert('energy', frame=f)
# harness: a rope collar round the top of the Sun + a girth over it
PH = rad(33); Rp = B.mat('RopeR', '#b5561f', .9, emit=.10); ring = T.tube('ring', [(math.cos(k * math.tau / 40) * R * 1.012 * math.sin(PH), math.sin(k * math.tau / 40) * R * 1.012 * math.sin(PH), R * 1.012 * math.cos(PH)) for k in range(42)], .13, Rp, su); T.tube('ring2', [(0, math.cos(k * math.tau / 60) * R * 1.01, math.sin(k * math.tau / 60) * R * 1.01) for k in range(62)], .13, Rp, su)
# ---- me on the sled
sl = Q.sled(); sl.parent = ride; sl.location = (0, .10, -.02); m = W.me(lamp=False); m.root.parent = ride; U = m.U; sh = Q.shades(m, up=False); Q.flying_scarf(m, F); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith(('mesct', 'mescs'))]
SEAT = (0, .12, .262); HR_ = dict(la=(62, -6), ra=(62, -6), le=34, re=34); LG = dict(ll=(84, 9), rl=(84, 9), lk=14, rk=14)
def P(f, ex=None, **k): m.sit_at(SEAT, 0, 'sit', f, ex, **{**LG, **k})
P(1, 'smile', **HR_, head=(-4, 0, 0), body=(-10, 0, 0)); P(5, None, la=(70, -6), ra=(54, -6), le=24, re=48, head=(-2, 0, 5), body=(-14, 5, 3)); P(10, 'grin', la=(54, -6), ra=(70, -6), le=48, re=24, head=(-2, 0, -5), body=(-14, -5, -3)); P(15, None, la=(70, -6), ra=(54, -6), le=24, re=48, head=(2, 0, 5), body=(-12, 5, 3)); P(20, 'smile', **HR_, head=(4, -10, 0), body=(-8, 0, 0))
P(25, None, la=(58, -6), ra=(30, 60), le=38, re=30, head=(6, 12, 0), body=(-6, 0, 2)); P(29, 'grin', la=(58, -6), ra=(14, 158), le=38, re=12, head=(4, 0, -4), body=(-4, 0, -4))
for k, f in enumerate(range(32, 51, 3)): P(f, None, la=(58, -6), ra=(14, 150 if k % 2 else 118), le=38, re=12 if k % 2 else 44, head=(8, (8, -8)[k % 2], (5, -5)[k % 2]), body=(-3, 0, (4, -4)[k % 2]))
rn = [T.cyl(f'rein{k}', .055, .055, 1, (0, 0, 0), Rp, seg=8) for k in range(2)]; sc = bpy.context.scene
for f in range(1, F + 4):                                               # reins: hands -> the harness ring; when the right hand waves, both reins go to the left hand
    sc.frame_set(f); bpy.context.view_layer.update(); hl, hr = m.hand_world('L'), m.hand_world('R'); t = T.ease((f - 21) / 2.5)
    for o, h, x in ((rn[0], hl, 1.9), (rn[1], hr.lerp(hl, t), -1.9)): th = rad(-90 + 9 * x); q = su.matrix_world @ Vector((math.cos(th) * R * 1.012 * math.sin(PH), math.sin(th) * R * 1.012 * math.sin(PH), R * 1.012 * math.cos(PH))); Q.link_line(o, h, q, f)
# ---- clouds that part as the Sun sinks through them
for k, (x, y, z, sz_, dx) in enumerate(((-13, YS + 4, 60, 9, -9), (13, YS + 2, 55, 9, 8), (-9, YS - 4, 49, 6.5, -9), (11, YS + 9, 64, 8, 6), (1, YS + 16, 46, 9, 3), (-30, 120, 96, 26, -4), (24, 170, 112, 30, 5), (-6, 300, 150, 44, 4))):
    c = B.cloud(f'cl{k}', (x, y, z), sz_, 60 + k, 11)
    for f, t in ((1, 0), (12, .7), (26, 1.0), (50, 1.15)): c.location = (x + dx * t, y, z + (3 if k < 5 else 0) * t); c.keyframe_insert('location', frame=f)
bl = W.blimp((-14, 150, 62), '#ff5d8f', .8, 60)
for f in (1, 50): bl.location = (-10 + f * .22, 170, 62); bl.keyframe_insert('location', frame=f)
# ---- ice and snow let go of the walls
r = random.Random(8); fl = []
for k in range(54): sx = (-1, 1)[k % 2]; z = r.uniform(5, 58); fl.append((sx * r.uniform(15.0, 16.0), r.uniform(6, 62), z, r.uniform(.5, 1.25), max(7, 34 - z * .42 + r.uniform(-3, 3)), 'ice' if k % 3 else 'snow'))
Q.ice_falls(fl, F)
# ---- crew on the beam, faces to us, hard hats
ZB = 16.2; W.beam((4.7, 9, ZB), (17, 9, ZB), .5); W.beam((13, 9, 0), (13, 9, 34), .55); W.beam((-17, 13, ZB + .2), (-5.2, 13, ZB + .2), .5); W.beam((-13, 13, 0), (-13, 13, 34), .55); hats = ['#ff7a2f', '#ffd23f', '#3f8fe8', '#ffffff']; cs = [('#ffb02e', '#4a3a72', '#8d5a3a'), ('#ff5a5f', '#2f4a8f', '#f2c9a0'), ('#3f8fe8', '#5a4030', '#c98d5e'), ('#ff7ac8', '#2f6f6a', '#f5d3b0')]
for k, (x, y, zb) in enumerate(((5.7, 9, ZB), (7.3, 9, ZB), (-6.3, 13, ZB + .2), (-7.9, 13, ZB + .2))):
    c = B.Blocky(f'crew{k}', (1.70, 1.78, 1.84, 1.68)[k] * 1.1, shirt=cs[k][0], sleeves=cs[k][0], pants=cs[k][1], skin=cs[k][2], hat='hardhat', shoes='#6a4a30', hair='#3a2418', hair_style=('long', 'short', 'short', 'bun')[k]); bpy.data.materials[f'crew{k}_hat'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*B.lin(hats[k]), 1); V_ = c.U
    for sx in (-1, 1): B.rbox(f'v{k}{sx}', (.2 * V_, 1.06 * V_, 1.96 * V_), (sx * .55 * V_, 0, 1.0 * V_), B.mat('Vest', '#ff8a1f', .7), c.pelvis, .02)
    B.rbox(f'vb{k}', (2.06 * V_, 1.08 * V_, .2 * V_), (0, 0, .75 * V_), B.mat('VestS', '#eaff6a', .5), c.pelvis, .02); q = (x, y - .12, zb + .25); d = 1 if x > 0 else -1
    S = lambda f, ex=None, **kk: c.sit_at(q, 0, 'sit', f, ex, **{**dict(ll=(82, 6), rl=(82, 6), lk=84, rk=84), **kk}); S(1, 'worried', la=(20, 30), ra=(20, 30), le=70, re=70); S(20, 'open', head=(-14, 40 * d, 0), la=(20, 30), ra=(20, 30), le=70, re=70); S(27 + k, 'open', head=(-16, 40 * d, 0), la=(40, 30), ra=(40, 30), le=60, re=60)
    for j, f in enumerate(range(31 + k % 2, 51, 3)): S(f, ('happy', 'grin')[j // 2 % 2] if j % 2 == 0 else None, la=(14, (166, 140)[j % 2]), ra=(14, (140, 166)[j % 2]), le=10, re=10, head=(-8, 0, (6, -6)[j % 2]), body=(-3, 0, (4, -4)[(j + k) % 2]), lk=(70, 98)[j % 2], rk=(98, 70)[j % 2])
# ---- the street: acted people near the lens, a jumping crowd behind
SP = ((-3.4, 7.0, -14), (-1.0, 6.2, 20), (1.6, 7.4, 196), (4.0, 6.6, -30), (-5.6, 8.6, 24), (.4, 9.6, -8), (6.2, 9.0, -24), (-2.4, 10.8, 160), (3.0, 10.4, 16), (-6.8, 12.0, 30), (-.4, 12.8, 8), (5.2, 12.4, -20))
for k, (x, y, rz) in enumerate(SP):
    c = W.folk(k, f'nf{k}', warm=True, h=(1.8, 1.7, 1.25, 1.74, 1.66, 1.86)[k % 6]); f0 = 28 + (k * 5) % 6; fc = abs((rz + 180) % 360 - 180) < 90
    A.plant(c, 1, (x, y, ZG), rz, 'idle', 'worried', head=(8, 0, 0)); A.plant(c, 18, (x, y, ZG), rz, 'idle', 'open', head=(-20, 0, 0)); A.plant(c, f0, (x, y, ZG), rz, 'idle', None, la=(30, 24), ra=(30, 24), le=60, re=60, lk=30, rk=30, ll=(20, 0), rl=(20, 0), head=(-20, 0, 0)); f = f0; j = 0
    while f < F + 4:
        f += 2; c.at(f, (x, y, ZG + (.42, .30)[j % 2]), rz + (6, -6)[j % 2], 'cheer', ('happy', 'grin')[j // 2 % 2] if j % 2 == 0 else None, la=(14, (168, 150)[j % 2]), ra=(14, (150, 168)[(j + k) % 2]), ll=(12, 6), rl=(-8, 6), lk=36, rk=30, head=(-22 if not fc else -10, 0, (6, -6)[j % 2]), lift=0); f += 2.2; j += 1; A.plant(c, f, (x, y, ZG), rz, 'cheer', None, la=(20, 140), ra=(20, 140), le=30, re=30, ll=(16, 4), rl=(16, 4), lk=26, rk=26, head=(-16 if not fc else -6, 0, 0))
sp = []
while len(sp) < 190:
    x, y = r.uniform(-14, 14), 5 + 60 * r.random() ** 1.25
    if not (abs(x) < 7.5 and y < 14) and all((x - p[0]) ** 2 + (y - p[1]) ** 2 > 1.45 for p in sp): sp.append((x, y, .18 if abs(x) > 10 else ZG, r.uniform(-40, 40) + (0 if y > YS - 2 or r.random() < .6 else 180)))
Q.cheer_crowd(sp, 29, F)
Q.confetti((-9, 9, -6, 22, 17, 34), 28, F, 170)
for k, (x, y, rz) in enumerate(((-6.4, 86, 0), (6.4, 92, 180), (-2.8, 104, 0), (2.8, 116, 180), (-6.4, 122, 0))): W.car(x, y, rz, k * 3)
W.light('MeK', (0, 0, 0), 1, '#ffe6c8', .8); mk_ = bpy.data.objects['MeK']
for f in range(1, F + 5, 3): p = path(f)[0]; mk_.location = p + Vector((-2.5, .5, 2.0)); mk_.keyframe_insert('location', frame=f)
for f, v in ((1, 1700), (14, 1500), (30, 1500), (50, 2200)): mk_.data.energy = v; mk_.data.keyframe_insert('energy', frame=f)
fr = W.light('Front', (4, -16, 34), 1, '#fff0dc', 7).data                       # day fills the street from our side
for f, v in ((1, 0), (12, 0), (28, 26000), (50, 34000)): fr.energy = v; fr.keyframe_insert('energy', frame=f)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(noFrost=('Rope',)); A.render_block(s, mode, KEYF, __file__)
