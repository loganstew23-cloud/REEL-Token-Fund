"""SHOT 04 (F78): Sunday,@3 I@8 step@10 outside@13 and@21 every@26 cloud@30 has@34 turned@36 to@39 grass@41 with@49 a@50 big@53 brown@56 cow@60 on@64 top@66 in@69 a@70 crown.@71
I come out of my coral door, stretch, look up: white clouds turn into meadows one after another (far first, near last); then the king comes down and sits on the biggest one, it sinks and bounces, and his crown lands last.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K2
F = 78; KEYF = dict(a=12, b=44, c=77); KING = Vector((4, 262, 84)); KH = 172
def path(f):
    """One move: back from my door and up to the sky, then a very slow rise."""
    a, b, c, d = W.sm(5, 40, f), W.sm(5, 29, f), W.sm(9, 38, f), W.sm(30, F + 8, f)
    p = Vector((-.75, 1.75, 1.15)).lerp(Vector((.45, -3.1, 1.15)), a) + Vector((0, -.7, .10)) * d
    yaw = W.rad(W.lerp(-43, -.6, b)); el = W.rad(W.lerp(1.5, 18.4, c) + 1.2 * d); q = Vector((math.sin(yaw) * math.cos(el), math.cos(yaw) * math.cos(el), math.sin(el)))
    return p, p + q * 20, W.lerp(23.5, 22, a)
# (yaw deg, elevation deg, distance, half width in deg, frame it turns): far first, near last
SKY = [(-10.5, 27, 1500, 4.0, 25), (12, 26, 1500, 4.2, 26.5), (19.5, 47, 1300, 5.2, 28), (-9, 52, 1200, 4.6, 29.5), (-19, 25, 1000, 7.0, 31), (21, 23, 900, 7.0, 32.5), (-17.5, 41, 760, 7.6, 34.5), (16.5, 35, 640, 8.2, 36.5)]
def sky_pos(yaw, el, d): y, e = W.rad(yaw), W.rad(el); return (math.sin(y) * math.cos(e) * d, math.cos(y) * math.cos(e) * d - 3, math.sin(e) * d)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); W.town(F); L = K2.open_house(); K2.bright_clouds()
    for f, v in ((-2, 20), (1, 34), (5, 92), (8, 97), (F + 4, 96)): K2.key_leaf(L, f, v)
    # ---- white clouds turn green
    for k, (yw, el, d, w, f0) in enumerate(SKY):
        m = W.meadow(sky_pos(yw, el, d), d * math.tan(W.rad(w)), k + 2, 0.0); f0 -= 1; K2.turn(m, f0, 6, el, .16, k); K2.shed(m, f0 + 4, 7, k, .07)
    big = W.meadow((KING.x, KING.y + KH * .06, KING.z + KH * .02), 104, 1, 0.0, n=13); e = big.root; b0 = e.location.copy()
    for f, v in ((-2, 0), (39, 0), (42, .5), (46, 1), (F + 4, 1)): W.grass(big, f, v)
    HIT = 60; dip = [(-2, 0, 0), (38, 0, 0), (41, 7, -2), (46, -9, 8), (50, 3, 4), (54, 0, 5), (HIT - .5, 0, 5), (HIT + 2, -30, 1), (HIT + 6.5, 9, 4), (HIT + 10.5, -4, 2), (HIT + 14, 0, 3), (F + 6, 0, 3)]
    for f, dz, rx in dip: W.fkey(e, f, location=b0 + Vector((0, 0, dz)), rotation_euler=(W.rad(rx), 0, 0))
    for f, q in ((-2, 1), (HIT - .5, 1), (HIT + 2, .80), (HIT + 6.5, 1.07), (HIT + 10.5, .98), (HIT + 14, 1), (F + 6, 1)): W.fkey(e, f, scale=(1 + (1 - q) * .35, 1 + (1 - q) * .35, q))
    K2.shed(big, 42, 10, 40, .03)
    # ---- the king comes down and sits
    k = W.cow(KH, KING); r_ = k.root; S0 = r_.scale.copy()
    for sd, sx in (('L', 1), ('R', -1)):
        up = KING + Vector((sx * 3.1, -3.0, 5.2)) * KH / 10
        k.arm(-2, sd, up); k.arm(HIT - 2, sd, up); k.arm(HIT + 1, sd, up + Vector((0, 0, 14))); k.rest(HIT + 6, sd); k.rest(F + 6, sd)
        k.ear(-2, sd, -22); k.ear(HIT, sd, -26); k.ear(HIT + 3, sd, 26); k.ear(HIT + 7, sd, -8); k.ear(HIT + 10, sd, 0); k.ear(71.5, sd, 0); k.ear(73, sd, 14); k.ear(76, sd, 0); k.ear(F + 5, sd, 0)
    for f, z in ((-2, 420), (47, 420), (51, 312), (54, 204), (57, 96), (HIT - .5, 0), (HIT + 2, -30), (HIT + 6.5, 9), (HIT + 10.5, -4), (HIT + 14, 0), (F + 6, 0)): W.fkey(r_, f, location=KING + Vector((0, 0, z)))
    for f, q in ((-2, 1.03), (HIT - .5, 1.03), (HIT + 2, .86), (HIT + 6.5, 1.05), (HIT + 10.5, .985), (HIT + 14, 1), (F + 6, 1)): W.fkey(r_, f, scale=Vector((S0.x * (1 + (1 - q) * .5), S0.y * (1 + (1 - q) * .5), S0.z * q)))
    k.live(F, blinks=(), breath=.008); [k.lids(f, v) for f, v in ((-2, .72), (HIT, .72), (HIT + 2, .12), (HIT + 6, .72), (68, .86), (70.5, .86), (71.5, .05), (72.5, .05), (75, .80), (F + 5, .80))]
    for f, n, t in ((-2, 8, 0), (HIT, 8, 0), (HIT + 3, 30, 0), (HIT + 8, 8, 2), (70, 8, 1), (71.8, 17, 1), (75.5, 23, -2), (F + 5, 24, -2)): k.head_to(f, n, t, 0)
    for f, x, z in ((-2, 0, -.3), (66, 0, -.3), (68.5, 0, .9), (71, 0, .9), (73.5, .05, -.6), (F + 5, .05, -.6)): k.look(f, x, z)
    c = k.crown; c0 = c.location.copy()
    for f, z, rx, rz in ((-2, 14, -10, -150), (61, 14, -10, -150), (64, 9.6, -8, -96), (67, 5.4, -6, -46), (69, 2.7, -4, -16), (71, 0, 4, 0), (72.4, .42, 9, 6), (74, 0, 4, 0), (F + 5, 0, 4, 0)): W.fkey(c, f, location=c0 + Vector((0, 0, z)), rotation_euler=(W.rad(rx), W.rad(rx * .6 - 2.4), W.rad(rz)))
    # ---- landing: cloud lumps, sods and blossoms; some rain down on the street
    K2.puff_ring(b0 + Vector((0, 0, -10)), 92, 175, HIT, 18, 17, 15, 3); r = random.Random(8)
    for n in range(46):
        t = r.uniform(3.3, 6.1); K2.fling(b0 + Vector((math.cos(t) * 92, math.sin(t) * 66, 6)), (math.cos(t) * r.uniform(2, 7), math.sin(t) * r.uniform(1, 4), r.uniform(6, 15)), 1.5, HIT + r.uniform(0, 1.5), F, r.uniform(3.2, 6.0), (6, 1, 0, 2, 6, 3)[n % 6], r)
    for n in range(54):
        y = r.uniform(.3, 13); x = r.uniform(-.36, .40) * (y + 4); z = r.uniform(5.0, 9.5); K2.fling((x, y, z), (r.uniform(-.02, .02), -.01, -.10), .10, 61.5 + r.uniform(0, 9), F, r.uniform(.15, .26), (0, 1, 2, 3, 4, 5)[n % 6], r, .16, .02 if abs(x) < 3.3 else .16, .35)
    for n in range(34):
        y = r.uniform(-.9, 4.2); K2.fling((r.uniform(-.40, .40) * (y + 3.6), y, r.uniform(2.6, 4.6)), (r.uniform(-.02, .02), -.01, -.12), .12, 61 + r.uniform(0, 5), F, r.uniform(.12, .19), (0, 1, 2, 3, 5, 1)[n % 6], r, .10, .02, .35)
    # ---- me: door, step, road, stretch, look up
    m = W.me(); G = (-.80, 2.2, 0); arms = dict(la=(6, 5), ra=(6, 5))
    A.walk(m, -3, 9, (-5.6, 5.2, .39), (-3.62, 5.05, .34), period=9, rot_z=88, expr='smile', over=dict(head=(-3, -14, 0)))
    A.plant(m, 11, (-3.25, 4.9, .25), 76, 'stand', None, head=(8, 0, 0), ll=(34, 0), lk=22, rl=(-6, 0), rk=24, la=(-14, 9), ra=(18, 9)); m.key(11)
    A.plant(m, 13, (-2.72, 4.55, 0), 62, 'stand', None, head=(2, 0, 0), ll=(20, 0), lk=16, rl=(-16, 0), rk=22, la=(-10, 12), ra=(16, 12))
    m._gait = (13, .1); A.walk(m, 14, 19, (-2.45, 4.3, 0), G, period=9, rot_z=36)
    A.plant(m, 20.5, G, 40, 'stand', None, head=(4, 0, 0), la=(20, 20), ra=(20, 20), le=40, re=40)
    A.plant(m, 23.5, G, 40, 'stand', 'sleep', head=(-14, 0, 4), la=(20, 158), ra=(20, 152), le=24, re=34, body=(-7, 0, 3)); A.plant(m, 26, G, 41, 'stand', None, head=(-18, 4, -5), la=(20, 162), ra=(20, 158), le=10, re=16, body=(-9, 0, -4))
    A.plant(m, 29, G, 50, 'stand', 'open', head=(-14, 16, 0), la=(20, 110), ra=(20, 120), le=30, re=40, body=(-3, 0, 0))
    A.plant(m, 32, G, 74, 'stand', None, head=(-22, 26, 0), la=(10, 30), ra=(10, 40), le=30, re=30); A.plant(m, 37, G, 88, 'stand', None, head=(-26, 34, 0), la=(6, 8), ra=(6, 8), body=(-4, 0, 0)); A.plant(m, 41, G, 92, 'stand', 'open', head=(-26, 20, 0), la=(6, 8), ra=(104, 16), re=6, body=(-4, 0, 0)); A.plant(m, 48, G, 96, 'stand', None, head=(-28, 24, 0), la=(6, 8), ra=(108, 14), re=4, body=(-4, 0, 0))
    A.plant(m, 52, G, 100, 'stand', 'scream', head=(-34, 26, 0), la=(12, 26), ra=(20, 30), le=40, re=40, body=(-8, 0, 0)); A.plant(m, HIT, G, 102, 'stand', None, head=(-24, 28, 0), la=(30, 34), ra=(30, 34), le=60, re=60, body=(-3, 0, 0))
    A.plant(m, HIT + 1.5, (G[0], G[1], .16), 102, 'stand', None, ground=.16, head=(-18, 26, 0), la=(30, 70), ra=(30, 70), le=50, re=50); A.plant(m, HIT + 3.2, G, 102, 'stand', None, head=(-14, 26, 0), la=(26, 46), ra=(26, 46), le=40, re=40, ll=(24, 4), rl=(24, 4), lk=48, rk=48, body=(14, 0, 0))
    A.plant(m, HIT + 7, G, 102, 'stand', 'open', head=(-24, 26, 0), la=(8, 12), ra=(8, 12)); A.plant(m, 70, G, 102, 'stand', None, head=(-28, 24, 0), la=(6, 8), ra=(6, 8), body=(-3, 0, 0))
    A.plant(m, 72.5, G, 96, 'stand', None, head=(-16, 0, 0), la=(6, 8), ra=(6, 8)); A.plant(m, 75, G, 78, 'stand', 'flat', head=(-2, -52, 0), la=(5, 7), ra=(5, 7)); A.plant(m, F + 3, G, 78, 'stand', None, head=(-2, -54, 3), la=(5, 7), ra=(5, 7))
    for f, x, z in ((1, 0, 0), (27, 0, .3), (30, .3, .8), (70, .3, .8), (73, -.5, 0), (75.5, 0, 0)): m.gaze(f, x, z)
    # ---- neighbours stop and stare
    FK = [(2.35, 7.6, 1, 205, 38), (-2.1, 9.6, 3, 165, 33), (1.1, 13.2, 6, 190, 42), (-.6, 16.8, 9, 178, 36), (2.6, 17.6, 12, 196, 40)]
    for n, (x, y, i, rz, f0) in enumerate(FK):
        q = W.folk(i, f'fk{n}'); p = (x, y, 0); r0 = rz - 180 + (30 if n % 2 else -30)
        A.plant(q, -2, p, r0, 'idle', 'smile'); A.plant(q, f0 - 6, p, r0, 'idle', None, head=(-8, 10, 0)); A.plant(q, f0, p, rz, 'stand', 'open', head=(-24, 0, 0), ra=((112 if n % 2 else 20), 14), la=(20, 14), re=10)
        A.plant(q, HIT, p, rz, 'stand', None, head=(-30, 0, 0), ra=(20, 14), la=(20, 14)); A.plant(q, HIT + 1.8 + n * .3, (x, y, .14), rz, 'stand', 'scream', ground=.14, head=(-22, 0, 0), la=(40, 90), ra=(40, 90), le=40, re=40); A.plant(q, HIT + 3.6 + n * .3, p, rz, 'stand', None, head=(-20, 0, 0), la=(60, 40), ra=(60, 40), le=60, re=60, ll=(20, 4), rl=(20, 4), lk=40, rk=40, body=(12, 0, 0)); A.plant(q, HIT + 9, p, rz, 'stand', 'open', head=(-28, 0, 0), la=(130, -14), ra=(130, -14), le=110, re=110); A.plant(q, F + 3, p, rz, 'stand', None, head=(-29, 0, 2), la=(130, -14), ra=(130, -14), le=110, re=110)
    W.face_light((.3, .4, 2.3), 45); W.face_light((-1.9, 3.6, 2.5), 60)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
