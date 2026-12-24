"""SHOT 03 (F63): Saturday,@3 a@12 goat@14 gave@17 me@20 free@23 ice@26 cream@28 for@31 signing@33 a@37 paper,@38 and@46 I@48 didn't@49 ask@52 questions.@55
Supermarket front. A goat in a tie hands me a huge ice cream (17-20), then holds out a clipboard with two tick boxes; I sign it (33-38) with my eyes on the ice cream. The goat's eyes slide to the lens (46), a tiny pleased nod (55).
usage: /opt/bpy/bin/python shot03.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q1
from mathutils import Vector, Euler, Matrix
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 63; KEYF = dict(a=19, b=40, c=62); sm, lerp, rad = W.sm, W.lerp, math.radians; V = Vector
def path(f):
    """Slow straight push-in, wide to two-shot."""
    t = sm(-6, F + 4, f); return V((.05, -6.4, 1.25)).lerp(V((.21, -3.74, 1.10)), t), V((.05, 0, 2.05)).lerp(V((.20, 0, 1.58)), t), 24
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); doors = W.shopfront(F); key = Q1.key
    for d in doors:                                                                  # kit bug: door bars share faces with the posts (black corners)
        for o in d.children:
            if o.dimensions.x > 1.28: o.scale.y *= 1.12; o.scale.x *= 1.012
    for kd, p, rz in (('mango', (-1.62, -1.55, .30), 14), ('lime', (1.72, -1.35, .30), -16)): W.crate(kd, p, rz, 16); W.box('cb', (.9, .6, .28), (p[0], p[1], .14), W.two('CrateW', '#d8a468', '#c08a50', 4, .8), (0, 0, rad(rz)))
    sh = W.folk(9, 'shopper'); A.walk(sh, -2, F + 4, (-4.6, 4.3, .05), (3.4, 4.3, .05), 12, expr='smile')
    # ---- a chalk hopscotch on the pavement (numbers only) fills the front
    for i, (x, y, n, c) in enumerate(((0, -4.75, '1', '#ff5a8a'), (0, -4.05, '2', '#1fa8b8'), (-.36, -3.35, '3', '#ff8a2a'), (.36, -3.35, '4', '#7a5ae0'), (0, -2.65, '5', '#2fae5a'), (-.36, -1.95, '6', '#ff5a8a'), (.36, -1.95, '7', '#1fa8b8'))):
        Ck = W.M('Chalk' + c, c, .95); [W.box('ck', (.70, .045, .004), (x, y + e * .33, .004), Ck) for e in (-1, 1)]; [W.box('ck', (.045, .70, .004), (x + e * .33, y, .0045), Ck) for e in (-1, 1)]; BT.text('ckn', n, (x, y, .006), (0, 0, 0), .46, Ck)
    # ---- goat
    g = W.goat(); G = V((-.62, -.55, 0)); C0 = V((-.08, -1.0, .88)); CL = V((-.02, -.88, .90)); BK = V((0, .15, .03))
    back = lambda: (V((-.52, -.12, .82)), (-35, 6, -20, 40)); down = lambda: (V((-1.10, -.62, .72)), (6, 10, 0, 16)); hold = lambda d=V((0, 0, 0)): (CL + BK + d, (40, 0, 0, 50))
    key(g, -2, G, 58, 'stand', 'smile', dict(R=(V((-.52, -1.12, .99)), (45, 0, 0, 60)), L=back()), head=(0, -10, 3)); key(g, 9, G, 58, 'stand', None, dict(R=(V((-.52, -1.12, 1.01)), (45, 0, 0, 60)), L=back()), head=(-2, 6, -4))
    key(g, 13, G, 62, 'stand', None, dict(R=(V((-.56, -1.10, .96)), (45, 0, 0, 60)), L=back()), head=(4, 6, 0)); key(g, 17.5, G, 70, 'stand', 'open', dict(R=(C0, (70, 0, 0, 20)), L=back()), body=(17, 0, 0), ll=(17, 0), rl=(17, 0), head=(-8, 4, 0)); key(g, 21, G, 70, 'stand', None, dict(R=(C0, (70, 0, 0, 20)), L=back()), body=(17, 0, 0), ll=(17, 0), rl=(17, 0), head=(-6, 4, 0))
    key(g, 24.5, G, 52, 'stand', 'smile', dict(R=(V((-.70, -1.10, .82)), (30, 6, 0, 40)), L=back()), head=(2, 4, 4))
    key(g, 28, G, 34, 'stand', None, dict(R=down(), L=(V((-.02, -.38, .80)), (10, 20, 0, 40))), head=(0, 8, 0)); key(g, 31, G, 26, 'stand', None, dict(R=down(), L=hold(V((0, -.02, .02)))), head=(6, 22, 3)); key(g, 33, G, 26, 'stand', None, dict(R=down(), L=hold()), head=(10, 26, 3)); key(g, 38, G, 26, 'stand', None, dict(R=down(), L=hold()), head=(12, 26, 4))
    key(g, 42, G, 26, 'stand', None, dict(R=down(), L=hold()), head=(0, 20, 2)); key(g, 47, G, 26, 'stand', None, dict(R=down(), L=hold()), head=(-2, 14, 0)); key(g, 51, G, 25, 'stand', None, dict(R=down(), L=hold()), head=(-3, -8, -4))
    key(g, 53.5, G, 25, 'stand', None, dict(R=down(), L=hold()), head=(-6, -10, -5)); key(g, 56, G, 25, 'stand', 'smile', dict(R=down(), L=hold()), head=(11, -10, -5)); key(g, 59, G, 25, 'stand', None, dict(R=down(), L=hold()), head=(-2, -10, -6)); key(g, F + 4, G, 25, 'stand', None, dict(R=down(), L=hold()), head=(0, -10, -7))
    for f, x, z in ((-2, 0, 0), (11, .2, -.2), (17, .2, .1), (26, .3, 0), (32, .5, -.5), (39, .5, -.5), (41, .6, 0), (45, .6, 0), (47, -.8, 0), (50, -.8, 0), (52, .05, -.02), (F + 4, .05, -.02)): g.gaze(f, x, z)
    # ---- me
    m = W.me(); U = m.U; E0, E1 = V((.42, -.70, 0)), V((.74, -.82, 0)); UP = V((0, 0, .20)); K = lambda d=V((0, 0, 0)): (V((1.15, -1.20, .95)) + d, (45, 0, 0, 70)); low = (V((.28, -.55, .66)), (4, 10, 0, 14))
    key(m, -2, E0, -66, 'stand', 'smile', None, head=(2, 0, 0), la=(6, 8), ra=(4, 8), le=20, re=16); key(m, 9, E0, -66, 'stand', None, None, head=(-2, 4, 4), la=(6, 8), ra=(4, 8), le=20, re=16); m.face(11, 'open')
    key(m, 13, E0, -66, 'stand', None, dict(L=(V((.34, -1.12, .98)), (30, 0, 0, 70))), head=(4, 6, 0), ra=(4, 8), re=16); lean = dict(body=(17, 0, 0), ll=(17, 0), rl=(17, 0), ra=(2, 10), re=20)
    key(m, 18.5, E0, -72, 'stand', None, dict(L=(C0 + UP, (70, 0, 0, 20))), head=(2, 8, 0), **lean); key(m, 20.5, E0, -72, 'stand', 'grin', dict(L=(C0 + UP, (70, 0, 0, 20))), head=(2, 8, 0), **lean)
    n0 = len(m._log); r1 = -24; H1 = K(); u_ = lambda f: sm(20.5, 26, f)
    Q1.steps(m, 20.5, 26, E0, -72, E1, r1, lambda f: dict(body=(17 * (1 - u_(f)), 0, 0), head=(2 + 4 * u_(f), 8 + 12 * u_(f), 0), ra=(2, 10), re=20), 'L'); f = 20.5
    sc = s
    while f <= 26:                                                                   # the arm brings the cone along while I step back
        sc.frame_set(int(f), subframe=f % 1); Q1.hand_to(m, 'L', (C0 + UP).lerp(H1[0], u_(f)) + V((0, -.05, -.02)) * math.sin(math.pi * u_(f)), (lerp(70, 45, u_(f)), 0, 0, lerp(20, 70, u_(f)))); [o.keyframe_insert('rotation_euler', frame=f) for o in (m.sh['L'], m.el['L'])]; f += .5
    clip = W.clipboard(); clip.scale = (1.4,) * 3; TL = (-14, 0, 7); CM = Matrix.Translation(CL) @ Euler([rad(v) for v in TL]).to_matrix().to_4x4() @ Matrix.Scale(1.4, 4); ink = W.H['Clipink']
    pen = W.pen(); pen.scale = (1.7,) * 3; D = V((.62, -.46, .52)).normalized(); tip = lambda f: CM @ V((-.10 + .198 * sm(33, 38, f), -.03, .025 + .020 * math.sin((f - 33) * 3.6) * (1 if 33 < f < 38 else 0))); PR = D.to_track_quat('Z', 'Y').to_euler(); hp = lambda t: t + D * .25
    pt = lambda t: t + D * .195                                                       # pen origin for a tip point
    head = lambda f: dict(head=(5 + 3 * math.sin(f * .9), 22, 7))
    key(m, 28, E1, r1, 'stand', None, dict(L=K(), R=low), head=(6, 20, 8)); key(m, 30.5, E1, r1, 'stand', None, dict(L=K(), R=(hp(tip(33) + V((.30, -.12, -.05))), (50, 0, 0, 50))), **head(30)); f = 33.0
    while f <= 38: key(m, f, E1, r1, 'stand', None, dict(L=K(), R=(hp(tip(f)), (60, 0, 0, 40))), **head(f)); f += .5
    key(m, 40.5, E1, r1, 'stand', None, dict(L=K(), R=(V((.34, -.98, .80)), (30, 8, 0, 40))), head=(4, 21, 6)); key(m, 43, E1, r1, 'stand', None, dict(L=K(), R=low), head=(4, 21, 6))
    for i, f in enumerate((47, 50, 53, 56, 59, F + 4)): key(m, f, E1, r1, 'stand', None, dict(L=K(V((-.05 * (i % 2), .02 * (i % 2), .02 * (i % 2)))), R=low), head=((9, 1)[i % 2], 22, (11, 6)[i % 2]))
    for f, e in ((25, 'happy'), (28, 'happy'), (32, 'smile'), (43, 'smile'), (46, 'happy'), (54.5, 'grin')): m.face(f, e)
    for f, x, z in ((-2, 0, 0), (12, 0, -.3), (20, .2, 0), (30, .9, -.1), (F + 4, .9, -.1)): m.gaze(f, x, z)
    tg = Q1.tongue(m); Q1.lick(tg, 26.5, 1, 4); Q1.lick(tg, 47, 2, 3.4)
    # ---- props in the hands
    ice = W.cone('Ice', s=1.12); Q1.follow(ice, g, 'R', 1, 19.5, tilt=(0, 0, 0)); Q1.follow(ice, m, 'L', 20, F + 3, add=-UP, tilt=lambda f: (0, -15 * sm(21, 27, f), 0)); W.fkey(ice, -2, location=tuple(ice.location))
    Q1.follow(clip, g, 'L', 1, 30.5, tilt=TL, add=-BK); [W.fkey(clip, f, location=tuple(CL), rotation_euler=tuple(rad(v) for v in TL)) for f in (31.5, F + 4)]
    for f in range(330, 385, 5): u = sm(33, 38, f / 10); W.fkey(ink, f / 10, scale=(max(.001, u), 1, 1), location=(-.10 * (1 - u), 0, 0))
    f = 1.0                                                                          # pen: on the board, then in my hand
    while f <= F + 3:
        sc.frame_set(int(f), subframe=f % 1); h = m.el['R'].matrix_world @ (Q1.HAND * U)
        p0, r0 = clip.matrix_world @ V((.20, -.03, .20)), Euler((rad(TL[0]), 0, rad(TL[2]))); v = sm(29.5, 31.5, f); p = p0.lerp(h - D * .055, v); r = r0.to_quaternion().slerp(PR.to_quaternion(), v).to_euler()
        W.fkey(pen, f, location=tuple(p), rotation_euler=tuple(r)); f += .5
    W.face_light((.1, -2.2, 1.9), 30)
    cam = T.camera(*path(1)[:2], 24)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
