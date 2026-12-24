"""SHOT 15 (F76): This@3 morning,@6 a@10 chicken@12 knocked@16 with@22 a@23 clipboard@25 and@31 a@33 chocolate@34 cake.@40 The@47 pen@49 was@52 already@55 in@60 my@62 hand.@64
My coral door. A hen in a tie knocks (16), I come out; she holds out the clipboard (25) and lifts the dome off a huge chocolate cake (34-40). I look at the cake, the paper, the king; my hand comes from behind my back: pen already out (55), click, tiny smile (64).
The camera ends on exactly the direction and lens of shot 1's first frame (moved left to my door), the street gathers and looks up as in shot 1: the video loops.
usage: /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, shot01 as S1, kit_q1 as Q1
from mathutils import Vector, Euler
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 76; KEYF = dict(a=16, b=40, c=75); sm, lerp, rad = W.sm, W.lerp, math.radians; V = Vector
def path(f):
    """One calm pull-back from my door that opens up to the king; last frame looks the same way as shot 1 frame 1."""
    p1, t1, l1 = S1.path(1); d1 = (t1 - p1).normalized(); y1, e1 = math.atan2(d1.x, d1.y), math.asin(d1.z); t = sm(-4, F - 1, f)
    p = V((-2.05, 2.35, 1.50)).lerp(V((-2.81, 1.62, p1.z + .05)), t); y, e = lerp(rad(-25), y1, t), lerp(rad(1), e1, t); d = V((math.sin(y) * math.cos(e), math.cos(y) * math.cos(e), math.sin(e))); return p, p + d * 20, l1
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); k = S1.street(F); leaf = Q1.open_house(); [W.sun(f, 44, 30) for f in (-2, F + 4)]; key = Q1.key
    k.head_to(-2, 12, -6, 0); k.head_to(40, 12, -6, 0); k.head_to(50, 17, -4, 0); k.head_to(60, 17, -4, 0); k.head_to(72, 14, 4, 0); k.head_to(F + 4, 14, 4, 0); k.look(1, -.3, -.5); k.look(60, -.3, -.6); k.look(68, 0, -.2); k.look(F + 4, 0, -.2)
    for o in list(bpy.data.objects):                                                 # the near flower pot is small here: it would hide me
        if o.type == 'MESH' and abs(o.location.x + 3.75) < .06 and abs(o.location.y - 3.9) < .06: o.location.z = .14 + (o.location.z - .14) * .55; o.scale = tuple(v * .55 for v in o.scale); o.location.x -= .16; o.location.y -= .1
    for f, v in ((-2, 0), (17.5, 0), (20, -101), (22, -96), (F + 4, -97)): W.fkey(leaf, f, rotation_euler=(0, 0, rad(v)))
    # ---- the street gathers and looks up, as at the start of shot 1
    for n, (x, y, i) in enumerate(S1.BOW):
        if n in (0, 2, 4): continue
        c = W.folk(i, f'fk{n}'); f1 = 38 + (n * 7) % 24; q = -1 if n % 3 else 1; p0 = (x + .25 * q, y + 3.4 * q, 0); rz = 180 + (n % 3 - 1) * 6
        A.walk(c, -2, f1, p0, (x, y, 0), 11, expr='smile'); r0 = 180 if q < 0 else 0
        A.plant(c, f1 + 5, (x, y, 0), rz, 'stand', 'open', head=(-16, 0, 0)); A.plant(c, F + 4, (x, y, 0), rz, 'stand', None, head=(-24, 0, 0))
    B.rbox('StepB', (.98, 1.88, .20), (W.MYX + .5, 5.2, .10), W.two('Porch', '#d8b48a', '#c49c70', 2, .7), None, .02)      # the step hangs over the kerb: fill under it
    # ---- hen
    h = W.chicken(); C0, C1 = V((-3.55, 5.25, .34)), V((-2.14, 5.30, 0)); KN = lambda x: (V((-4.02 + x, 4.92, 1.66)), (95, 0, 0, 30)); tail = lambda c0: (c0 + V((.26, .40, .62)), (-30, 6, 0, 30)); wing = dict(la=(4, 8), le=14)
    key(h, -2, C0, -90, 'stand', 'smile', dict(R=tail(C0)), head=(0, 6, 0), **wing); key(h, 4, C0, -90, 'stand', None, dict(L=(C0 + V((-.34, -.12, 1.02)), (50, -10, 0, 90)), R=tail(C0)), head=(10, 0, 0)); key(h, 8, C0, -90, 'stand', None, dict(L=(C0 + V((-.34, -.12, 1.06)), (50, -10, 0, 90)), R=tail(C0)), head=(-4, 0, 4))
    for f, x in ((11.5, .20), (13, 0), (13.8, .15), (14.6, 0), (15.3, .15), (16, 0), (17.2, .22)): key(h, f, C0, -90, 'stand', None, dict(L=KN(x), R=tail(C0)), body=(5, 0, 0), ll=(5, 0), rl=(5, 0), head=(-4 + (3 if x == 0 else 0), 8, 0))
    A.walk(h, 18, 23.5, C0, C1, 7, rot_z=-90, over=dict(la=(10, 10), ra=(-34, 8), le=20, re=30)); BRD = V((-2.60, 5.18, .98)); bk = V((.12, .06, .03))
    DK = V((-2.16, 4.36, 1.24)); L1 = dict(la=(6, 10), le=16); rc = -78
    key(h, 24, C1, rc, 'stand', 'open', dict(R=(C1 + V((-.2, .55, .85)), (30, 8, 0, 50))), head=(-4, 4, 0), **L1); key(h, 26, C1, rc, 'stand', None, dict(R=(BRD + bk, (70, 0, 0, 20))), body=(5, 0, 0), ll=(5, 0), rl=(5, 0), head=(-8, 0, 0), **L1); key(h, 30, C1, rc, 'stand', 'smile', dict(R=(BRD + bk, (70, 0, 0, 20))), head=(-4, 4, 5), **L1)
    G = lambda d: (DK + V(d) + V((.0, .10, .06)), (20, 50, 0, 10)); R_ = (BRD + bk, (70, 0, 0, 20))
    ld = lambda f: rad(82 * sm(34.3, 38.6, f) + 5 * math.sin(max(0, min(1, (f - 38) / 3)) * math.pi)); lid = lambda f: V((.47 - .47 * math.cos(ld(f)) + .83 * math.sin(ld(f)), 0, .47 * math.sin(ld(f)) + .83 * math.cos(ld(f)) - .83))      # the dome opens like a lid on its right rim
    for f in (33, 34, 35, 35.5, 36): key(h, f, C1, rc, 'stand', None, dict(L=G(lid(f)), R=R_), head=(10, 30, 0))
    for f, z in ((39.5, .06), (43, 0), (58, .03), (F + 4, 0)): key(h, f, C1, rc, 'stand', None, dict(L=(V((-2.12, 4.52, 1.26 + z)), (40, 45, 0, 0)), R=R_), head=((-6, 6, 6) if f < 58 else (-3, 2, 8)))
    h.face(35, 'open'); h.face(44, 'smile'); h.face(56, 'open'); h.face(66, 'smile')
    for f, x, z in ((-2, 0, 0), (31, 0, 0), (33, .5, -.6), (36, .3, -.2), (40, 0, .1), (F + 4, 0, .1)): h.gaze(f, x, z)
    clip = W.clipboard(); W.H['Clipink'].hide_render = True; clip.scale = (1.4,) * 3; TL = (-10, 0, -22); Q1.follow(clip, h, 'R', 1, 25.5, tilt=lambda f: (lerp(-172, TL[0], sm(22, 25.5, f)), 0, -90 + 68 * sm(22, 25.5, f)), add=V((0, 0, 0)))
    for f in (26.5, F + 4): W.fkey(clip, f, location=tuple(BRD), rotation_euler=tuple(rad(v) for v in TL))
    # ---- the cake on its pink drum, dome over it
    Pk, Wh = W.two('DrumP', '#ff8ab8', '#ff9cc4', 2, .7), W.M('TrimW', '#fffaf0', .55); X, Y = DK.x, DK.y; T.cyl('drum', .36, .36, .36, (X, Y, .18), Pk, seg=48); [T.cyl('drb', .375, .375, .035, (X, Y, z), Wh, seg=48) for z in (.02, .345)]; [T.sphere('drd', .035, (X + .36 * math.cos(q), Y + .36 * math.sin(q), .18), W.M('CrownG', '#ffb41c', .28, .8), seg=12, ring=8) for q in [j * math.tau / 14 for j in range(14)]]
    ck = W.cake(s=1.18); W.fkey(ck, 1, location=(X, Y, .365)); dm = Q1.dome()
    for f in [-2, 34] + [34.5 + .5 * i for i in range(15)] + [F + 4]: W.fkey(dm, f, location=tuple(DK + lid(f)), rotation_euler=(0, ld(f), 0))
    # ---- me
    m = W.me(); U = m.U; M0, M1 = V((-5.75, 5.22, .34)), V((-3.74, 5.14, .34)); rz = 36; bh = (V((-4.05, 5.20, 1.18)), (-40, -4, 0, 60)); la = dict(la=(3, 8), le=14)
    A.walk(m, 17.5, 26, M0, M1, 8, over=dict(ra=(-38, -4), re=55)); m.face(-2, 'smile'); A.plant(m, -2, M0, 90); A.plant(m, 16, M0, 90)
    B_ = lambda f, e, hd, r=rz, **o: key(m, f, M1, r, 'stand', e, dict(R=bh), head=hd, **{**la, **o})
    B_(28.5, 'flat', (4, 34, 0), 40); B_(33, None, (4, 34, 3)); B_(37, 'open', (12, 30, 0)); B_(41, None, (14, 28, -4)); B_(43.5, 'flat', (0, 40, 0)); B_(46, None, (-4, 40, 3)); B_(48.5, None, (-24, 62, 0)); B_(50.5, None, (-24, 62, 0)); B_(52.5, 'flat', (0, 34, 0), body=(0, -6, 0))
    PH = lambda dz=0: (V((-3.76, 4.61, 1.32 + dz)), (60, 6, -20, 95)); f = 53
    key(m, 53.6, M1, rz, 'stand', None, dict(R=(V((-4.16, 4.72, 1.10)), (0, 24, 0, 60))), head=(0, 32, 0), **la); key(m, 55.5, M1, rz - 4, 'stand', None, dict(R=PH(.03)), head=(-2, 22, 3), **la); key(m, 58, M1, rz - 4, 'stand', None, dict(R=PH()), head=(-2, 22, 4), **la)
    key(m, 62.5, M1, rz - 4, 'stand', None, dict(R=PH(.02)), head=(-3, 6, 5), **la); key(m, 64, M1, rz - 4, 'stand', 'smirk', dict(R=PH(-.025)), head=(2, 2, 6), **la); key(m, 66, M1, rz - 4, 'stand', None, dict(R=PH(.01)), head=(-3, -4, 8), **la); key(m, F + 4, M1, rz - 4, 'stand', None, dict(R=PH(0)), head=(-4, -5, 9), **la)
    for f, x, z in ((-2, 0, 0), (28, .4, 0), (35, .6, -.7), (41, .6, -.7), (43, .5, .2), (46, .5, .2), (47.5, .6, 1), (50.5, .6, 1), (52, .3, 0), (60, .2, 0), (62, 0, 0), (F + 4, 0, 0)): m.gaze(f, x, z)
    pen = W.pen(); pen.scale = (1.7,) * 3; Q1.follow(pen, m, 'R', 50, F + 3, tilt=lambda f: (188 + 4 * math.sin(f * .3), -14, 0), add=(0, 0, .16)); Q1.vis([pen], 53.2, True)
    W.face_light((-2.6, 3.2, 2.1), 32)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
