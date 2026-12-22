"""SHOT 05 (F39): Then@4 I found@7 a sock.@11 It@20 was the size@25 of a bus.@32
f1-13 I walk along a red-and-white knitted wall, my hand sliding over it; the lens pulls back: it is a SOCK. f14-26 I stop, look up at it, show with both arms how big; behind it a frozen yellow bus appears, exactly as long. f27-39 I heave up the cuff, sniff, and the smell hits me.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, kit_q2 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=6, b=24, c=37); rad = math.radians
s = W.setup('cloud', spp, pct); T.anim_setup(F); W.cloudland(); W.aurora(F)
# ---- the sock (cuff left, foot standing up right), the bus behind it
O, RZ = Vector((-2.7, 6.2, -.22)), 22.0; Q.sock(O, RZ, F); D = Vector((math.cos(rad(RZ)), math.sin(rad(RZ)), 0)); N = Vector((D.y, -D.x, 0)); at = lambda u, v, z=0.0: Vector((O.x, O.y, 0)) + D * u + N * v + Vector((0, 0, z))
Q.bus((.6, 15.2, -.35), 16, (3, -4)); C = W.cloud_ice(); r = random.Random(5)
for k, (u, v, sz) in enumerate(((1.6, -2.1, .55), (3.4, 1.75, .34), (5.2, 1.85, .50), (6.7, 1.9, .62), (8.3, .9, .7), (8.5, -.6, .8), (4.6, -2.0, .6))): q = W.put(W.puff(k, C), at(u, v, .02), (0, 0, k)); q.scale = (sz * 1.3, sz, sz * .62)          # it lies half sunk
for k, (x, y, sz) in enumerate(((-6.4, 11.6, 1.0), (5.4, 13.0, 1.2), (6.3, 16.5, 1.5), (-5.6, 14.5, 1.3), (-2.35, 2.45, .46), (-1.45, 2.0, .30), (-1.9, 3.0, .22), (-5.9, 3.0, .5), (-4.9, 12.2, .8), (-2.6, 12.0, .55))): q = W.put(W.puff(k + 2, C), (x, y, W.cz(x, y) + .05), (0, 0, k * 1.7)); q.scale = (sz * 1.3, sz, sz * .75)
# ---- me
m = Q.me(); LAT = 2.12; side = math.degrees(math.atan2(-D.x, D.y))      # walking toward the cuff
def wall(u, z=1.02): return at(u, 1.60, z)                               # a point on the knitted side
f, U0, U1 = 1.0, 2.75, .50; i = 0
while f <= 12.6:                                                         # walk, right hand sliding along the wool
    t = (f - 1) / 11.6; u = U0 + (U1 - U0) * t; sg = [1, 0, -1, 0][i % 4]; look = 8 - 22 * T.ease(t * 1.2)
    Q.act(m, f, at(u, LAT), side, {0: 'open', 2: 'open'}.get(i), 'stand', la=(-sg * 26, 8), le=22, ll=(sg * 25, 0), rl=(-sg * 25, 0), lk=(12 if sg > 0 else 46 if sg < 0 else 32), rk=(12 if sg < 0 else 46 if sg > 0 else 32), body=(3, sg * 5, 0), head=(-6, look, 0), R=wall(u + .10 - .22 * (i % 2)), Rs=((30, 60, 0), 20)); Q.wave(m, f, 14, 10, 14, i * 1.4); f += 2.32; i += 1
P0 = at(.35, 2.35); face_ = A.face_to(P0, (-1.2, -7)); sock_ = A.unwrap(A.face_to(P0, at(5, 0)), face_)
Q.act(m, 14.3, at(.38, 2.28), side + (sock_ - side) * .48, 'open', 'stand', la=(16, 18), ra=(16, 18), le=30, re=30, head=(-8, 20, 0), ll=(14, 0), rl=(-10, 0), lk=20, rk=24); Q.wave(m, 14.3, 16, 20, 8)
Q.act(m, 16.2, P0, sock_ + 6, 'shock', 'stand', la=(20, 24), ra=(20, 24), le=40, re=40, body=(-9, 0, 0), head=(-20, 0, 0)); Q.wave(m, 16.2, 10, 0, 6)                  # wow: head back
Q.act(m, 18.6, P0, sock_ + 4, None, 'stand', la=(24, 28), ra=(24, 28), le=44, re=44, body=(-10, 0, 0), head=(-24, 10, 0)); Q.wave(m, 18.6, 6, 0, 8, 1)
Q.act(m, 21, P0, face_, 'open', 'stand', la=(40, 20), ra=(40, 20), le=60, re=60, body=(5, 0, 0), head=(4, 0, 0)); Q.wave(m, 21, 20, 20, 8, 2)                      # 'it was THIS big'
Q.act(m, 23.5, P0, face_, 'grin', 'stand', la=(14, 104), ra=(14, 104), le=2, re=2, body=(-6, 0, 0), head=(-8, 0, 0)); Q.wave(m, 23.5, 34, -12, 10, 3)
Q.act(m, 26, P0, face_, None, 'stand', la=(14, 96), ra=(14, 96), le=6, re=6, body=(-3, 0, 3), head=(-5, 10, 4)); Q.wave(m, 26, 8, 6, 8, 4)
P1 = at(-.62, .30); into = A.unwrap(A.face_to(P1, at(4, .30)), face_); LIP = lambda l, v: at(-.10 - .05 * l, v, 1.05 + Q.LIFT * l * .96); lift = Q.S['lift']
for f, v in ((1, 0), (28.6, 0), (30, .10), (32, .82), (33.5, .86), (35, .90), (36.2, .50), (37.5, .05), (39, .12), (41, .06)): lift.value = v; lift.keyframe_insert('value', frame=f)
Q.act(m, 28.6, at(-.62, .55), into, 'determined', 'stand', L=LIP(0, .02), R=LIP(0, .92), body=(20, 0, 0), head=(-4, 0, 0), ll=(16, 0), rl=(16, 0), lk=30, rk=30); Q.wave(m, 28.6, 26, 0, 6, 5)
Q.act(m, 30, P1, into, None, 'stand', L=LIP(.10, -.10), R=LIP(.10, .72), body=(16, 0, 0), head=(-6, 0, 0), ll=(20, 0), rl=(20, 0), lk=38, rk=38); Q.wave(m, 30, 22, 0, 4, 6)
UPA = ((150, 5, 0), 20); Q.act(m, 32, P1, into, 'flat', 'stand', L=LIP(.80, -.10), R=LIP(.80, .72), Ls=UPA, Rs=UPA, body=(0, 0, 0), head=(6, 0, 0)); Q.wave(m, 32, 4, 0, 6, 7)
Q.act(m, 33.5, at(-.42, .30), into, 'ah', 'stand', L=LIP(.86, -.10), R=LIP(.86, .72), Ls=UPA, Rs=UPA, body=(10, 0, 0), head=(12, 0, 0)); Q.wave(m, 33.5, 14, 0, 4, 8)      # sniff
Q.act(m, 35, at(-.46, .30), into, None, 'stand', L=LIP(.90, -.10), R=LIP(.90, .72), Ls=UPA, Rs=UPA, body=(4, 0, 0), head=(-12, 0, 0)); Q.wave(m, 35, 8, 0, 4, 9)
P2 = at(-1.12, .66); rec = 62; NOSE = dict(la=(84, -34, 0), le=138)
Q.act(m, 36.4, P2, rec + 20, 'scream', 'stand', la=(80, 20), le=110, ra=(70, 60), re=40, body=(-18, 0, 0), head=(-14, -46, 0), ll=(24, 4), rl=(-16, 4), lk=20, rk=26); Q.wave(m, 36.4, 70, 0, 16, 2)
Q.act(m, 38, at(-1.30, .86), rec, None, 'stand', ra=(74, 50), re=70, body=(-22, 0, 0), head=(-4, -44, 6), ll=(28, 4), rl=(-20, 4), lk=22, rk=30, **NOSE); Q.wave(m, 38, 44, 0, 12, 4)
Q.act(m, 39.4, at(-1.31, .87), rec, None, 'stand', ra=(74, 22), re=30, body=(-20, 0, 0), head=(-4, -46, 9), ll=(28, 4), rl=(-20, 4), lk=22, rk=30, **NOSE); Q.wave(m, 39.4, 34, 0, 12, 6)
Q.act(m, 41, at(-1.32, .88), rec, None, 'stand', ra=(74, 50), re=70, body=(-20, 0, 0), head=(-4, -44, 6), ll=(28, 4), rl=(-20, 4), lk=22, rk=30, **NOSE); Q.wave(m, 41, 30, 0, 12, 7)
# ---- the smell: small green curls puff out of the dark mouth
g = W.mk('StinkPuff_'); g.p.inputs['Base Color'].default_value = (*B.lin('#b6ff5a'), 1); g.p.inputs['Roughness'].default_value = 1; g.p.inputs['Emission Color'].default_value = (*B.lin('#9be83a'), 1); g.p.inputs['Emission Strength'].default_value = .45 * T.gain()
for k in range(8):
    q = W.put(W.puff(k, g.m), (0, 0, 0), (0, 0, k)); q.visible_shadow = False; f0 = 33.2 + (k % 6) * .55; v = r.uniform(-1.3, -.5); up = r.uniform(.7, 1.9); sz = r.uniform(.10, .20)
    for f, t, z in ((1, 0, .001), (f0, 0, .001), (f0 + 1.2, .45, .8), (f0 + 3.4, .8, 1.1), (f0 + 8, 1.15, .9)): q.location = at(.35 - 1.7 * t, .25 + v * (.3 + .9 * t), .75 + up * t); q.scale = (sz * z,) * 3; q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f)
# ---- light: warm on the wool and my face, cool rim from the sky; tiny snow glitter
K_ = Q.fill('KeyWarm', (-1.5, -1.5, 4.6), 620, '#ffd2a0', 1.4); Q.fill('Foot', (3.2, 3.6, 5.0), 420, '#ffc890', 1.2); Q.fill('BusL', (-2.6, 12.2, 4.6), 520, '#ffd9a0', 1.0); Q.fill('Rim', (7.5, 9, 6), 500, '#5fe8d8', 1.5)
fl = [W.put(W.join([T.sphere('fl', r.uniform(.010, .024), (r.uniform(-7, 7), r.uniform(3.2, 15), r.uniform(.2, 7)), B.glow('SnowDot', '#dff2ff', 1.0), seg=6, ring=4) for _ in range(110)], f'Glit{k}'), (0, 0, 0)) for k in range(3)]
for k, o in enumerate(fl):
    o.visible_shadow = False
    for f in (1, F + 3): o.location = (math.sin(k * 2 + f * .05) * .5, .3 * k, 1.0 - f * .035 - .3 * k); o.keyframe_insert('location', frame=f)
# ---- camera: starts close on me, one slow pull back + rise that shows the whole thing
C0, C1 = Vector((-1.75, 1.45, 1.45)), Vector((-5.0, -1.75, 2.9)); L0, L1 = Vector((1.75, 8.3, 2.0)), Vector((.35, 9.6, 3.15))
def path(f): t = (f - 1) / (F - 1); t = .55 * T.ease(t) + .45 * t; return C0.lerp(C1, t), L0.lerp(L1, T.ease(min(1, t * 1.15))), 25
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
