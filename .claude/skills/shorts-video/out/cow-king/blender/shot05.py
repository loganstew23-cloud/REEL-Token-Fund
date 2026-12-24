"""SHOT 05 (F50): By@4 lunch,@7 it's@12 raining@14 milk,@19 and@25 my@27 neighbor's@29 in@34 the@35 road@37 with@39 his@40 cereal.@43
Milk falls out of the king's meadow on my street. I hold a hand out from under my door hood; the camera glides down the street to my neighbour in his robe, who catches a bowlful with both arms up and eats a spoon.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
import kit_q2 as K2, shot04 as S4
F = 50; KEYF = dict(a=16, b=33, c=48); KING, KH = S4.KING, S4.KH
NB = Vector((.22, 5.0, 0)); ME = Vector((-3.52, 5.0, .34))
def path(f):
    """One glide down the street to the neighbour."""
    a, b = W.sm(5, 43, f), W.sm(17, 36, f); p = Vector((1.10, -2.6, 1.60)).lerp(Vector((.42, 2.38, 1.30)), a) + Vector((0, .010, 0)) * f
    yaw = W.rad(W.lerp(-14.6, 0.0, b)); el = W.rad(W.lerp(18.0, 11.0, b)); q = Vector((math.sin(yaw) * math.cos(el), math.cos(yaw) * math.cos(el), math.sin(el)))
    return p, p + q * 20, W.lerp(22, 23, a)
def dry(x, y):
    if x < -4.0 and 1 < y < 9.6: return True                                            # my house
    if x < -3.0 and 4.0 < y < 6.4: return True                                          # my hood
    if abs(x) > 5.6 and y > 3: return True                                              # verandahs
    if abs(x - .75) < 1.0 and y < 3.4: return True                                       # lane of the lens
    return (x - NB.x) ** 2 + (y - NB.y) ** 2 < .75 ** 2
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); W.town(F); K2.bright_clouds(); r = random.Random(5)
    # ---- sky as at the end of shot 04, now dripping
    for n, (yw, el, d, w, _) in enumerate(S4.SKY):
        m = W.meadow(S4.sky_pos(yw, el, d), d * math.tan(W.rad(w)), n + 2, 1.0); m.root.rotation_mode = 'YXZ'; m.root.rotation_euler = (W.rad(el + 7), random.Random(n).uniform(-.10, .10), W.rad(-yw)); q = m.root.location
        if n > 3: K2.streams(q, m.s, F, 9, n, zt=-.25 * m.s, z1=q.z - m.s * 3.2)
    big = W.meadow((KING.x, KING.y + KH * .06, KING.z + KH * .02), 104, 1, 1.0, n=13); big.root.rotation_euler = (W.rad(3), 0, 0); K2.streams(big.root.location, 104, F, 44, 9, zt=-34)
    k = W.cow(KH, KING); k.live(F, blinks=(9, 36), v=.76)
    for f, n, t in ((-2, 20, 7), (14, 23, 3), (30, 24, -4), (F + 4, 22, -5)): k.head_to(f, n, t, 0)
    for f, x, z in ((-2, .3, -.7), (22, .1, -.7), (30, -.15, -.75), (F + 4, -.15, -.75)): k.look(f, x, z)
    # ---- rain, puddles, gutters, drips from roof and hood
    mr = W.milk(F, (-7, 7, -1.5, 30), dry, n=1500, h=20, speed=.95, rings=110, z=.026); K2.fatten(mr, 1.5)
    for x, y, q, n in ((-1.35, 1.35, .62, 0), (1.75, 2.9, .55, 3), (-1.7, 5.6, .8, 1), (.35, 4.55, .95, 5), (1.9, 6.6, .75, 2), (-.9, 8.6, 1.0, 4), (1.3, 11.5, 1.2, 6), (-1.6, 14, 1.3, 7), (.9, 18, 1.5, 8), (.55, .75, .42, 9)): W.puddle((x, y, .002), q, n)
    K2.gutter(-3.32, -2, 40, .36, 1); K2.gutter(3.32, -2, 40, .36, 2)
    for n in range(26): K2.drip((-3.55, 1.2 + n * .31, 6.28), .15, F, .34, .20, .068, 0, 5, r.uniform(-20, 0), None, r)
    for n in range(13): K2.drip((-3.13, 4.30 + n * .15, 2.80), .02, F, .18, .17, .068, 0, 3, r.uniform(-12, 0), None, r)
    # ---- neighbours with umbrellas
    for n, (x, y, i, rz, cs, bob) in enumerate(((2.75, 9.4, 1, 215, ('#ff5a7a', '#fffaf0'), 0), (-2.3, 12.2, 3, 160, ('#28b8c0', '#ffd22e'), 1), (2.2, 15.5, 6, 190, ('#ff9a3c', '#fffaf0'), 2), (-1.2, 19.0, 9, 172, ('#5cc850', '#ffffff'), 3))):
        q = W.folk(i, f'fk{n}'); X = dict(ra=(62, 4), re=88, la=(4, 8))
        for f, hd, ry in ((-2, (-12, 10, 0), 0), (14, (-20, -6, 0), 4), (28, (-8, 14, 3), -3), (40, (-18, 0, 0), 3), (F + 3, (-14, 8, 0), 0)): A.plant(q, f, (x, y, 0), rz + ry, 'stand', 'open' if f == 14 else ('smile' if f < 0 else None), head=hd, **X)
        u = K2.brolly(cs, .66, f'Br{n}'); BT.hold(q, u, 'R', (0, -.05, -1.0), (W.rad(-150), 0, 0)); H_ = q.el['R']; bpy.context.view_layer.update(); mw = H_.matrix_world.to_3x3().normalized(); u.rotation_euler = mw.inverted().to_euler()
    # ---- me under the hood, one hand out in the milk
    m = W.me(); rm = 78; HX = dict(ra=(0, 6), re=8)
    A.plant(m, -2, ME, rm, 'stand', 'open', head=(-16, -10, 0), la=(4, 6), **HX); A.plant(m, 4, ME, rm, 'stand', None, head=(-20, 0, 0), la=(4, 6), **HX)
    A.plant(m, 9, ME, rm, 'stand', None, head=(-8, -10, 0), la=(78, 0, 90), le=6, body=(4, -6, 0), **HX); A.plant(m, 13.6, ME, rm, 'stand', None, head=(2, -14, 0), la=(80, 0, 90), le=4, body=(5, -7, 0), **HX)
    A.plant(m, 15, ME, rm, 'stand', 'open', head=(6, -14, 0), la=(72, 0, 90), le=10, body=(4, -6, 0), **HX); A.plant(m, 18, ME, rm, 'stand', None, head=(14, -12, 0), la=(84, -10, 90), le=42, body=(0, 0, 0), **HX)
    A.plant(m, 24, ME, rm, 'stand', 'flat', head=(16, -12, 0), la=(84, -12, 90), le=48, body=(0, 0, 0), **HX); A.plant(m, 29, ME, rm - 8, 'stand', None, head=(-4, -36, 4), la=(80, -8, 90), le=46, body=(0, 0, 0), **HX); A.plant(m, F + 3, ME, rm - 8, 'stand', None, head=(-4, -36, 4), la=(80, -8, 90), le=46, body=(0, 0, 0), **HX)
    for f, x, z in ((1, 0, .7), (6, 0, .7), (10, -.3, -.4), (26, -.3, -.8), (30, -.4, 0)): m.gaze(f, x, z)
    bpy.context.scene.frame_set(14); hp = m.hand_world('L'); K2.drip((hp.x, hp.y, 7.0), hp.z + .12, F, .30, .26, .068, .35, 60, 14 - 9.2, 14, r)
    # ---- the neighbour: bowl up, fills, down, one spoon
    n = W.neighbour(); U = n.U; bs = 1.45; rn = 3; hw = .215 * bs - .01
    P_ = NB + Vector((0, 0, 0)); fw = Vector((math.sin(W.rad(rn)), -math.cos(W.rad(rn)), 0)); sd = Vector((math.cos(W.rad(rn)), math.sin(W.rad(rn)), 0))
    LOW, UP, EAT = P_ + fw * .40 + Vector((0, 0, 1.00)), P_ + fw * .16 + Vector((0, 0, 1.92)), P_ + fw * .44 + sd * .10 + Vector((0, 0, 1.00))      # bowl foot
    n.at(-2, NB, rn, 'stand'); arm = lambda side, tgt, **kw: K2.reach(n, side, tgt, **kw)
    def both(c, dz, **kw):
        l, le = arm('L', c + sd * hw + Vector((0, 0, dz)), **kw); q, re = arm('R', c - sd * hw + Vector((0, 0, dz)), **dict(kw, la=l, le=le)); return dict(kw, la=l, le=le, ra=q, re=re)
    HL, HU = both(LOW, .13, head=(-24, 6, 0)), both(UP, -.05, head=(-26, 0, 0), body=(-3, 0, 0))
    MID = P_ + fw * .43 + Vector((0, 0, 1.50)); HM = both(MID, .04, head=(-14, 0, 0)); HD = both(P_ + fw * .43 + Vector((0, 0, 1.30)), .08, head=(4, 0, 0))
    n.neck.rotation_euler = (0, 0, 0); mouth = P_ + fw * (n.hr + .10) + Vector((0, 0, 1.44))
    l, le = arm('L', EAT + sd * .16 + Vector((0, 0, .02)), head=(6, 4, 0)); SC, sre = arm('R', EAT - sd * .26 + fw * .02 + Vector((0, 0, .36)), head=(6, 4, 0), la=l, le=le); MO, mre = arm('R', mouth - sd * .19 + fw * .13 + Vector((0, 0, -.07)), head=(-4, 4, 0), la=l, le=le)
    RS, rre = arm('R', P_ - sd * .44 + fw * .42 + Vector((0, 0, 1.20)), head=(-9, 0, 0), la=l, le=le)
    for f, d, e in ((-2, dict(HL), 'smile'), (8, dict(HL, head=(-26, -8, 0)), None), (20, dict(HL, head=(-22, 6, 0)), None), (22.5, dict(HL, head=(-12, 0, 0), body=(5, 0, 0)), None), (25.3, dict(HM), None), (28, dict(HU), 'grin'), (29.5, dict(HU, head=(-28, 0, 0), body=(-3, 0, 0)), None), (35, dict(HU, head=(-27, 5, 3), body=(-3, 0, 2)), None), (37, dict(HU, head=(-26, -3, -2), body=(-3, 0, -1)), None),
                    (38.2, dict(HM), None), (39.1, dict(HD), None), (40.4, dict(la=l, le=le, ra=SC, re=sre, head=(16, 4, 0)), 'smile'), (41.2, dict(la=l, le=le, ra=SC, re=sre, head=(16, 4, 0)), 'open'), (43, dict(la=l, le=le, ra=MO, re=mre, head=(-2, 2, 0)), None), (44.4, dict(la=l, le=le, ra=MO, re=mre, head=(-3, 2, 0)), 'smile'), (46.5, dict(la=l, le=le, ra=RS, re=rre, head=(-9, 0, 6), body=(-3, 0, 0)), 'happy'), (48.5, dict(la=l, le=le, ra=(RS[0] + 6, RS[1] + 3), re=rre, head=(-10, 0, -5), body=(-3, 0, 0)), None), (F + 3, dict(la=l, le=le, ra=RS, re=rre, head=(-9, 0, 5), body=(-3, 0, 0)), None)):
        A.plant(n, f, NB, rn, 'stand', e, **d)
    for f, x, z in ((1, 0, .8), (37, 0, .8), (39, .1, -.8), (42, .1, -.4), (45, 0, 0)): n.gaze(f, x, z)
    bw = W.bowl(s=bs); mk_ = W.H['Bowlmilk']; old = bpy.data.objects.get('Bowlsp'); sp = K2.spoon()
    for f, z, q in ((-2, .058, .62), (20, .062, .64), (27, .070, .68), (37, .148, 1.0), (40.5, .150, 1.0), (F + 3, .146, 1.0)): W.fkey(mk_, f, location=(0, 0, z), scale=(q, q, 1))
    for q in range(13): x, y = r.uniform(-.16, .16), r.uniform(-.14, .14); K2.drip((UP.x + x, UP.y + y, 3.9), UP.z + .20, F, .40, .34, .068, .35, .6, r.uniform(20, 26), 33, r)
    for q in range(12):                                                                    # small splashes out of the bowl
        t = r.uniform(0, 6.28); f0 = 27.5 + q * .75; o = W.put(K2._drop(), UP + Vector((0, 0, .22)), (0, 0, 0), .001); d = Vector((math.cos(t), math.sin(t), 0))
        for j in range(5): W.fkey(o, f0 + j, location=UP + Vector((0, 0, .22 + .13 * j - .036 * j * j)) + d * (.10 + .10 * j), scale=((.36, .36, .10) if 0 < j < 4 else (.001,) * 3))
    ms = T.tube('MilkM', [(-.27 * U, -n.hr - .05 * U, .36 * U), (0, -n.hr - .11 * U, .435 * U), (.27 * U, -n.hr - .05 * U, .36 * U)], .058 * U, B.mat('Milk', '#ffffff', .25, emit=.25), n.head)
    for f, v in ((-2, .001), (43.4, .001), (44.4, 1.0), (F + 3, 1.0)): W.fkey(ms, f, scale=(1, 1, 1) if v == 1 else (.001,) * 3)
    W.face_light((.95, 3.2, 1.55), 48); W.face_light((-1.9, 3.2, 2.3), 60)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): p, t, le_ = path(f); T.cam_key(cam, f, p, t, lens=le_)
    W.finish()
    # ---- bowl + spoon follow the real hands on every key frame
    sc = bpy.context.scene; hist = []
    for i in range(-2, 2 * (F + 3)):
        f = i / 2; sc.frame_set(math.floor(f), subframe=f % 1); hist.append((f, n.hand_world('L').copy(), n.hand_world('R').copy(), n.head.matrix_world @ Vector((0, -n.hr - .06 * U, .22 * U))))
    for f, L_, R_, mo in hist:
        w = W.sm(39.1, 40.4, f); c = ((L_ + R_) / 2 + Vector((0, 0, W.lerp(-.13, .05, W.sm(1.13, 1.85, (L_.z + R_.z) / 2))))).lerp(L_ - sd * .16 - Vector((0, 0, .02)), w); W.fkey(bw, f, location=c, rotation_euler=(0, 0, W.rad(rn)))
        g = W.sm(41.2, 42.6, f) * (1 - W.sm(44.4, 45.8, f)); t = (c + fw * .02 + Vector((0, 0, .20))).lerp(mo, g); z_ = W.sm(44.6, 46.2, f); q = (t - R_).normalized().lerp((fw * .20 + sd * .02 + Vector((0, 0, 1))).normalized(), z_); eu = q.to_track_quat('Z', 'Y').to_euler(); on = f >= 40
        W.fkey(sp, f, location=R_ + (Vector((0, 0, .15)) + fw * .06) * z_, rotation_euler=eu, scale=(1.15,) * 3 if on else (.001,) * 3); W.fkey(old, f, scale=(.001,) * 3 if on else (1, 1, 1))
    fd = sp.children[0]
    for f, v in ((-2, 1), (44.3, 1), (44.7, 0), (F + 3, 0)): W.fkey(fd, f, scale=(1, 1, 1) if v else (.001,) * 3)      # eaten
    A.linear([bw, sp, old]); A.render_block(s, mode, KEYF, __file__)
