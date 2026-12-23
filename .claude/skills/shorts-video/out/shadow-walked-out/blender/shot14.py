"""SHOT 14 (F41): Now@4 I@7 go@8 dancing@11 every@16 Tuesday,@19 and@28 I'm@30 awful.@35
The glowing dance floor from high up. I dance with my whole heart and terribly (chicken elbows, late clap, nearly fall over); my flat shadow on the tiles does the star moves of shot 7 at the same time.
@35 I end in the wrong pose, wobbling; the shadow hits its hero pose, the tiles flash out in rings, the crowd cheers, a granny copies me.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 41; KEYF = dict(a=11, b=23, c=40); HERO = 35
s = W.setup('club', spp, pct); T.anim_setup(F); W.hall(F)
# ---- camera: high, one slow crane down and a little round
def path(f): t = W.sm(1, 41, f) * .8 + .2 * (f - 1) / (F - 1); return Vector((1.5, -7.5, 8.0)).lerp(Vector((.35, -7.6, 6.7)), t), Vector((.42, -1.05, 0)).lerp(Vector((.48, -.95, .30)), t), 30 + 2 * t
# ---- the shadow: lies on the tiles from my feet up to the left, dances perfectly. Its steps to the side are made smaller and I take the same steps, so our feet stay together
RZ, SZ, TR = 30, 2.45, .30; P0 = Vector((1.45, -3.0, .014))
c = W.shade(hat=None, hair='#101011'); Q.dance(c, 1, HERO); W.rim(c, 1, 0); W.no_shadow(c); Q.joints(c)
for fc in B._fcurves(c.root.animation_data.action):
    if fc.data_path == 'location' and fc.array_index == 0:
        for k in fc.keyframe_points: k.co.y *= TR; k.handle_left.y *= TR; k.handle_right.y *= TR
for f in (1, F + 4): W.lay(c, f, P0, RZ, 90, .012, SZ)
def spot(f): s.frame_set(int(f), subframe=f % 1); x = c.root.location.x * SZ; return Vector((P0.x + x * math.cos(math.radians(RZ)), P0.y + x * math.sin(math.radians(RZ)) - .10, 0))
# ---- me: every beat wrong
m = W.me(); W.no_shadow(m); sk = bpy.data.objects['meskirt']; HD = -34
def d(f, rz=0, expr=None, flare=1.0, up=0, head=(0, 0, 0), **k):
    p = spot(f); p.z = up; A.plant(m, f, p, rz, 'stand', None, head=(HD + head[0], head[1], head[2]), **k); Q.ks(sk, f, (flare, flare * 1.1, 1))
    if expr: m.face(f, expr)
CH = dict(la=(8, 66), ra=(8, 66), le=118, re=118); CL = dict(la=(-22, 30), ra=(-22, 30), le=118, re=118)                    # chicken wings up / down
d(1, 8, 'smile', **CH); d(3, 10, ll=(46, 14), lk=70, body=(6, 0, -8), **CL); d(5, -6, ll=(4, 8), rl=(4, 8), lk=8, rk=8, body=(12, 0, 0), **CH); d(7, -10, rl=(50, 16), rk=78, body=(4, 0, 9), **CL); d(9, 6, 'happy', ll=(24, 22), rl=(24, 22), lk=46, rk=46, body=(16, 0, 0), head=(-6, 0, 12), **CH)
d(11, 20, 'open', ll=(4, 4), rl=(-34, 6), rk=44, la=(96, 34), ra=(96, 34), le=10, re=10, body=(8, 0, 6), flare=1.12); d(12.6, 16, 'happy', ll=(10, 6), rl=(4, 6), lk=16, la=(92, -22), ra=(92, -22), le=16, re=16, body=(4, 0, 0)); d(14, 10, la=(96, 26), ra=(96, 26), le=20, re=20, rl=(6, 6), ll=(-20, 6), lk=40, body=(6, 0, -5))      # the clap, late
d(16, -14, 'open', ll=(74, 6), lk=8, rl=(-4, 4), body=(-22, 0, 0), la=(60, 70), ra=(-30, 80), flare=1.2, head=(16, 0, 0)); d(18, -20, 'shock', ll=(40, 20), lk=50, rl=(12, 6), rk=26, body=(-30, 8, 10), la=(120, 64), ra=(20, 110), le=20, re=30, head=(18, 0, 10)); d(20, -8, ll=(30, 34), lk=52, rl=(18, 28), rk=40, body=(20, -10, -14), la=(20, 100), ra=(110, 70), le=30, re=10, head=(-12, 0, -8), flare=1.14)      # kick, nearly over
d(22, 6, 'smile', ll=(12, 16), rl=(12, 16), lk=30, rk=30, body=(14, 0, 0), la=(30, 44), ra=(30, 44), le=80, re=80); d(24, 14, 'happy', ll=(22, -8), rl=(22, -8), lk=60, rk=60, body=(20, 0, 10), la=(150, 14), ra=(6, 50), le=50, re=110, head=(-4, 0, 10)); d(26, -6, ll=(22, -8), rl=(22, -8), lk=60, rk=60, body=(20, 0, -10), la=(6, 50), ra=(150, 14), le=110, re=50, head=(-4, 0, -10)); d(28, 24, 'open', ll=(14, 12), rl=(14, 12), lk=34, rk=34, body=(10, 26, 0), la=(40, 60), ra=(50, 40), le=40, re=60)      # knock knees, wind up
for f, r, t in ((29.5, -60, 6), (31, -165, -7), (32.5, -270, 8), (34, -345, -5)): d(f, r, ll=(0, 6), rl=(38, 12), rk=66, la=(20, 88), ra=(20, 74), le=14, re=30, body=(8, 0, t), flare=1.34)
AW = dict(ll=(26, 30), rl=(8, 4), lk=58, rk=18)
UPL = lambda o, e, r: dict(la=(0, o), le=e, ra=(74, 18), re=r)
d(35, -352, 'shock', body=(10, 0, 18), head=(0, 0, 10), flare=1.25, **UPL(172, 12, 96), **AW); d(36.8, -366, 'happy', body=(2, 0, -14), head=(0, 0, -14), flare=1.08, **UPL(136, 34, 124), **AW); d(38.4, -350, body=(8, 0, 13), head=(0, 0, 12), **UPL(168, 12, 104), **AW); d(40, -358, body=(5, 0, -2), head=(0, 0, 8), **UPL(152, 20, 114), **AW); d(43, -356, body=(6, 0, 2), head=(0, 0, 9), **UPL(156, 18, 112), **AW)
# ---- granny next to me copies my chicken wings, always a bit late
g = B.Blocky('granny', 1.42, shirt='#ff8ac0', sleeves='#ff8ac0', pants='#7a4ad0', skin='#f2c9a0', shoes='#ffffff', hair='#e8e4f0', hair_style='bun', glasses='round', outfit='hoodie', accent='#ffe04a'); G = (2.75, -1.35, 0)
for i, f in enumerate(range(1, F + 6, 3)):
    f += .8; up_ = i % 2; A.plant(g, f, G, -38 + 8 * (1 if up_ else -1), 'stand', None, head=(-12, 0, 7 * (1 if up_ else -1)), body=(8, 0, -5 * (1 if up_ else -1)), ll=(20 * up_, 8), rl=(20 * (1 - up_), 8), lk=42 * up_, rk=42 * (1 - up_), **(CH if up_ else CL))
g.face(1, 'smile'); g.face(12, 'happy'); g.face(30, 'grin')
# ---- crowd: ring round the floor + stands, bouncing; arms up at the end
import random; R = random.Random(4); spots = []
for k in range(26):
    t = math.radians(-52 + k * 11.4); x, y = .1 + 4.55 * math.cos(t), .55 + 4.25 * math.sin(t)
    if math.hypot(x - 2.75, y + 1.35) > 1.2 and (y > -2.0 or x < 0): spots.append((x + R.uniform(-.12, .12), y + R.uniform(-.15, .15), 0, A.face_to((x, y), (.6, -.6))))
spots += [(-3.5 + i * 1.15, 5.9 + (i % 2) * .4, 0, 0) for i in range(7)] + [(sx * (6.6 + j), y * 1.15 - 3.4, .45 * (j + 1), -90 * sx) for sx in (-1, 1) for y in range(8) for j in range(2)] + [(-1.75, -5.0, 0, 165), (-.45, -5.62, 0, 178), (1.05, -5.75, 0, 184), (2.45, -5.3, 0, 200)]
P1 = W.crowd(spots, ('clap_b', 'idle', 'clap_a', 'wave_b', 'stand', 'clap_b', 'point', 'cheer'), ('grin', 'happy', 'smile'), 5); P2 = W.crowd(spots, ('cheer', 'cheer', 'wave_a', 'cheer'), ('happy', 'open', 'grin'), 5)
Q.bounce(P1, F, hits_on=11); Q.bounce(P2, F, hit=HERO, hits_on=11); Q.swap(P1, P2, HERO); Q.tile_rings(-.1, -.9, HERO, n=1); Q.confetti(.1, 0, 29, F, 70)
W.face_light((1.3, -5.6, 3.4), 190, '#ffe0c8', .6)
cam = T.camera(*path(1)[:2], 27)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
