"""SHOT 03 (11.40-14.62 s, F39): So when my wall broke, I grabbed a lantern and went in.
I lean out of the hole, the last brick drops past my nose, I take the lantern off its hook, it lights up, I step over the bricks and come at us. Behind me the bulb dies.
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 39; KEYF = dict(a=6, b=26, c=37)
s = W.setup('shaft', spp, pct); W.basement(); W.ledge(); w = W.brick_wall(); T.anim_setup(F)
# ---- bricks: all fallen already, one is still stuck in the top edge and drops at f7
top = min(w['loose'], key=lambda q: (q[1] - Vector((.52, 0, 2.55))).length); w['loose'].remove(top)
Q.burst_done(w, hit=(.35, 1.25), floor=.05)
for k, (x, y) in enumerate(((1.55, .50), (-.35, .62), (-.72, .45), (-.55, .50), (2.0, 1.2), (-1.35, 1.6))): w['loose'].insert(0, (W.put(W.brick(k), (x, y, .165), name=f'rub{k}'), None))
Q.settle(w, avoid=[(.80, .75, .85), (.85, 1.7, .85), (-.10, .90, .42), (-.4, 3.6, 1.5)]);
for o, _ in w['loose']:                                   # my way out stays free
    if .12 < o.location.x < 1.48 and .28 < o.location.y < 2.9 and o.scale.x > .2: o.location.z = -9
cw = Q.cliff_above()
for k, (x, y, z, rz) in enumerate(((.98, .02, .158, 4), (.46, .04, .158, -9), (.72, .03, .373, 24))): W.put(W.brick(k), (x, y, z), (0, 0, math.radians(rz)), name=f'sill{k}')
o, p = top; A.key_obj(o, 1, p, (0, 12, 0)); A.key_obj(o, 4, p, (6, 16, 0))
A.key_obj(o, 7, p + Vector((0, .05, -.05)), (24, 22, 6))
for f, y, z, r in ((9, .22, p.z - .75, 80), (11, .38, .20, 170), (12.5, .52, .42, 240), (14, .66, .17, 340), (15.5, .74, .19, 356), (17, .76, .165, 360)): A.key_obj(o, f, (p.x + (-.12 - p.x) * (f - 7) / 10, y + .10 * (f - 7) / 10, z), (r, 22 * (17 - f) / 10, 6 + f))
# ---- lantern on a chain hook inside, then in my left hand
m = W.me(); X = .78; G = .055; GR = dict(body=(4, 50, 4), head=(-6, 34, 0), ra=(16, 16), re=26, la=(14, 112), le=12, ll=(4, 0), rl=(4, 0))
m.root.location = (X, -.62, 0); m.root.rotation_euler = (0, 0, math.pi); m.P('stand', **GR); m.pelvis.location.z -= A.sole_z(m); HK = m.hand_world('L') - Vector((0, 0, .06)); print('hook', HK)
e = W.lantern(None, power=260, name='HandLan'); ch = B.empty('Hook', (HK.x, HK.y, 3.05)); L = 3.05 - HK.z
W.T.cyl('hk1', .012, .012, L - .08, (0, 0, -(L - .08) / 2), W.Ir(), seg=6).parent = ch; T.tube('hk2', [(math.sin(t) * .05, 0, -L + .03 - math.cos(t) * .05) for t in [math.pi * (-.1 + j * .16) for j in range(9)]], .012, W.Ir()).parent = ch
# ---- me
def P(f, y, z, ry=180, expr=None, x=X, **k):
    k.setdefault('ll', (k.get('body', (0,))[0], 0)); k.setdefault('rl', (k.get('body', (0,))[0], 0)); A.plant(m, f, (x, y, z), ry, 'stand', expr, None, **k)
P(1, -.55, 0, expr='shock', body=(22, 0, 0), head=(-8, -20, 0), la=(30, 26), le=50, ra=(40, 34), re=30)
P(4, -.50, 0, body=(27, 6, 0), head=(-14, 26, 0), la=(30, 26), le=50, ra=(42, 34), re=30)
P(7, -.50, 0, body=(27, 2, 0), head=(-34, 4, 0), la=(34, 28), le=56, ra=(46, 34), re=34)
P(9.5, -.68, 0, expr='scream', body=(-7, 0, 0), head=(-4, 0, 0), la=(96, 34), le=80, ra=(96, 34), re=80)
P(13, -.66, 0, expr='worried', body=(4, 0, 0), head=(18, -6, 0), la=(70, 26), le=70, ra=(70, 26), re=70)
P(16, -.64, 0, expr='open', body=(2, 34, 0), head=(-4, 40, 0), la=(40, 34), le=40, ra=(20, 14), re=30)
P(19.5, -.62, 0, **dict(GR, la=(20, 100), le=26)); P(21, -.62, 0, **GR); P(22, -.62, 0, **dict(GR, la=(20, 116), le=22))
P(24.5, -.60, 0, body=(3, 6, 0), head=(12, 16, 0), la=(60, 34), le=40, ra=(18, 14), re=30)
P(27, -.60, 0, expr='smile', body=(0, 0, 0), head=(-2, 8, 0), la=(78, 40), le=42, ra=(14, 14), re=24)
P(30, -.58, 0, expr='determined', body=(6, 0, 0), head=(6, 0, 0), la=(72, 38), le=40, ra=(12, 14), re=26, lk=8, rk=8, ll=(12, 0), rl=(12, 0))
hold = dict(la=(74, 38), le=40, head=(0, 0, 0))
P(33, -.22, .0, body=(4, -4, 0), rl=(66, 0), rk=78, ll=(0, 0), lk=6, ra=(-18, 12), re=24, **hold)
P(35, .26, .03, body=(8, 4, 0), rl=(34, 0), rk=14, ll=(-22, 0), lk=26, ra=(-26, 12), re=20, **hold)
P(37, .80, G, body=(4, 0, 0), ll=(52, 0), lk=74, rl=(-2, 0), rk=4, ra=(4, 12), re=24, **hold)
P(39, 1.34, G, body=(6, -4, 0), ll=(30, 0), lk=8, rl=(-24, 0), rk=26, ra=(28, 12), re=22, **hold)
P(41, 1.88, G, body=(4, 0, 0), rl=(52, 0), rk=70, ll=(-2, 0), lk=4, ra=(4, 12), re=22, **hold)
Q.carry(e, m, 'L', 21, F + 2, rest=HK, blend=1.0)
for f, x, y in ((1, 0, 0), (20.5, 0, 0), (22.5, 5, -5), (26, -4, 4), (29.5, 3, -3), (33, -2, 2), (37, 1, -1), (41, 0, 0)): A.key_obj(ch, f, rot=(x, y, 0))
on = [(1, 0), (23.6, 0), (24.2, .9), (24.8, .25), (25.4, 1.25), (27, 1), (31, .92), (35, 1.05), (41, 1)]; Q.key_light(W.H['lan'], on); Q.key_glow('LanG', [(f, max(.03, k)) for f, k in on])
# ---- the bulb flickers and dies behind me; only the furnace eye and the door window stay
die = [(1, 1), (28, 1), (28.6, .25), (29.4, 1.05), (31, 1), (31.6, .15), (32.2, .8), (32.8, .1), (34, .7), (34.6, .05), (35.2, .3), (36, 0), (41, 0)]; Q.key_light(W.H['bulb'], die); Q.key_glow('BulbG', [(f, max(k, .02)) for f, k in die])
Q.key_light(bpy.data.objects['DoorL'], [(1, 1), (31, 1), (36, .35), (41, .35)])
for f, x in ((1, 3), (6, -3), (11, 2), (16, -1), (24, 0)): A.key_obj(W.H['bulb_e'], f, rot=(x, x * .6, 0))
c0 = tuple(cw[2].color); cw[2].color = (.02, .03, .05, 1); cw[2].keyframe_insert('color', frame=1); cw[2].keyframe_insert('color', frame=32); cw[2].color = c0; cw[2].keyframe_insert('color', frame=33)      # a window above the hole goes ON as he walks in
# ---- light: city glow from behind the camera (cool, teal + pink), warm ledge lamps
W.light('CityC', (-3.6, 5.6, 3.6), 900, '#58b8ff', 1.4); W.light('CityP', (4.2, 5.0, 1.2), 260, '#ff6fa8', 1.0)
Q.key_light(W.light('FaceF', (-.3, 1.9, 1.95), 60, '#ffcf9a', .5), [(1, .75), (23.5, .75), (25.5, 1.3), (41, 1.0)])
Q.cam_path([(1, (-.42, 2.55, 1.42), (.42, -.6, 1.36), 24), (14, (-.40, 2.85, 1.42), (.40, -.6, 1.34), 24), (28, (-.36, 3.40, 1.42), (.42, -.4, 1.36), 24), (41, (-.30, 4.15, 1.46), (.55, .3, 1.42), 23.4)], F)
W.finish(); A.render_block(s, mode, KEYF, __file__)
