"""SHOT 02 (F42): Not@4 me.@8 I@16 don't@17 even@19 bend@22 down@25 to@28 tie@29 my@32 shoes.@35
Same street, same morning. Low at my long green laces; I bend for them (22), look at you, think better of it, straighten, step out of one shoe (29-34) and leave it standing; smug face, king above. A kneeling neighbour peeks at the shoe.
usage: /opt/bpy/bin/python shot02.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, shot01 as S1, kit_q1 as Q1
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
F = 42; KEYF = dict(a=4, b=22, c=41); sm, lerp = W.sm, W.lerp; V = Vector
def path(f):
    """Starts low at the shoes, glides back and lets the view rise with me."""
    t = sm(-2, 36, f); return V((.30, .40, .27)).lerp(V((.50, -.66, .40)), t), V((-.02, 1.25, .30)).lerp(V((.03, 1.60, 1.24)), t), 22
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
    s = W.setup('day', spp, pct); T.anim_setup(F); k = S1.street(F)
    k.head_to(-2, -1, 0, -3); k.head_to(20, 2, 0, -3); k.head_to(36, 17, -2, 5); k.head_to(F + 4, 17, -2, 5); k.look(1, .1, -.75); k.look(28, .1, -.75); k.look(34, -.1, -.95); k.look(F + 4, -.1, -.95)
    # ---- the kneeling street (as at the end of shot 1); the near right one peeks
    for n, (x, y, i) in enumerate(S1.BOW):
        c = W.folk(i, f'fk{n}'); rz = 180 + (n % 3 - 1) * 6
        if n == 1:
            p = (1.06, 2.50, 0); W.bow(c, -2, p, 188, 1.0, 'flat'); W.bow(c, 28, p, 188, 1.0)
            for f, d, tw, hd, nod in ((32, .45, 20, 40, 0), (35, .30, 34, 66, 12), (39, .27, 36, 70, 14), (F + 4, .27, 36, 68, 12)): W.bow(c, f, p, 188, d); c.pelvis.rotation_euler[2] = math.radians(tw); c.neck.rotation_euler = (math.radians(nod - 8), 0, math.radians(hd)); c.sh['L'].rotation_euler[0] = c.sh['R'].rotation_euler[0] = math.radians(-14 if f > 33 else -40); c.key(f)
            c.face(31, 'open'); c.gaze(30, 0, 0); c.gaze(34, .7, -.5); c.gaze(F + 2, .7, -.5); continue
        for f in range(-2, F + 8, 9): W.bow(c, f + n % 5, (x, y, 0), rz, 1.0 - .035 * ((f // 9 + n) % 2), 'flat' if f < 0 else None)
    # ---- me
    m = W.me(); U = m.U; P0, P1, R0 = V((-.14, 1.35, 0)), V((-.60, 1.72, 0)), 12; H = W.FOLD; SK = Q1.sock(m, 'L')
    side = lambda p, sd, rz: V(p) + V((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0)) * (.5 * U * (1 if sd == 'L' else -1))
    tap = lambda f, h: (m.root.__setattr__('location', P0), m.root.__setattr__('rotation_euler', (0, 0, math.radians(R0))), m.P('stand', head=(8, 0, 4), **H), Q1.legs(m, dict(L=side(P0, 'L', R0) + V((0, 0, h)), R=side(P0, 'R', R0)), 'R'), m.key(f))
    tap(-2, 0)
    for f in (4, 8): tap(f - 2, 0); tap(f - .8, .045); tap(f, 0)                     # impatient foot, laces jump
    tap(13, 0); m.face(-2, 'smirk'); m.gaze(-2, 0, 0); m.gaze(13, 0, 0); m.gaze(15, 0, -1)
    A.plant(m, 16.5, P0, R0, 'stand', 'flat', head=(24, 0, 0), la=(16, 12), ra=(12, 12), le=22, re=22)
    T0 = side(P0, 'L', R0) + V((.05, -.24, .27)); BD = lambda b, k: dict(body=(b, 0, 0), ll=(b + k, 0), rl=(b + k, 0), lk=2 * k, rk=2 * k)
    Q1.key(m, 19.5, P0, R0, 'stand', None, dict(L=(T0 + V((.10, -.06, .34)), (40, 6, 0, 10)), R=(P0 + V((-.24, -.28, .52)), (30, 14, 0, 40))), head=(16, 0, 0), **BD(36, 5))
    Q1.key(m, 22, P0, R0, 'stand', None, dict(L=(T0, (74, 0, 0, 6)), R=(P0 + V((-.22, -.28, .44)), (40, 14, 0, 50))), head=(-6, 4, 0), **BD(64, 11))
    Q1.key(m, 24.2, P0, R0, 'stand', None, dict(L=(T0 + V((0, 0, .03)), (74, 0, 0, 6)), R=(P0 + V((-.22, -.28, .44)), (40, 14, 0, 50))), head=(-34, 2, 7), **BD(64, 11))
    m.gaze(22.5, 0, -1); m.gaze(24, 0, .1); m.face(24.5, 'chill')
    A.plant(m, 28, P0, R0, 'stand', 'smirk', head=(2, 0, 0), la=(4, 9), ra=(2, 9), le=14, re=12)
    L0, R_0, L1, R1 = side(P0, 'L', R0), side(P0, 'R', R0), side(P1, 'L', R0), side(P1, 'R', R0); f = 28.5
    L_ = L0 + V((.02, .40, 0)); arc = lambda f, a, b, h: V((0, 0, h * math.sin(math.pi * max(0, min(1, (f - a) / (b - a))))))
    while f <= 36:                                                                   # out of the shoe, foot down behind it, two small side steps
        u = .35 * sm(30.4, 32, f) + .65 * sm(32, 35, f); m.root.location = V((lerp(P0.x, P1.x, sm(31.6, 35, f)) - .05 * sm(28, 30, f) * (1 - sm(30.6, 32, f)), lerp(P0.y, P1.y, u), 0)); m.root.rotation_euler = (0, 0, math.radians(R0))
        l = L0.lerp(L_, sm(30.2, 31.6, f)).lerp(L1, sm(33.4, 35, f)) + arc(f, 33.4, 35, .10); l.x += .13 * sm(29, 30.4, f) * (1 - sm(30.6, 31.6, f)); l.z += .36 * sm(28.5, 30.2, f) * (1 - sm(30.5, 31.8, f)); r = R_0.lerp(R1, sm(31.8, 33.4, f)) + arc(f, 31.8, 33.4, .09)
        k_ = sm(28.5, 31, f) * (1 - sm(33, 36, f)); m.P('stand', head=(2 + 16 * k_, 8 * k_, 0), body=(0, 0, 0), la=(4 + 6 * k_, 9 + 16 * k_), ra=(2 + 6 * k_, 9 + 14 * k_), le=14 + 8 * k_, re=12 + 8 * k_)
        Q1.legs(m, dict(L=l, R=r), 'R' if f <= 31.5 or f > 33.5 else 'L'); m.key(f); f += .5
    m.gaze(28, 0, 0); m.gaze(29.5, .3, -1); m.gaze(34, .3, -1); m.gaze(36.5, .1, -.4)
    A.plant(m, 38.5, P1, R0 + 3, 'stand', 'smirk', head=(-12, 5, 8), **H); A.plant(m, F + 4, P1, R0 + 3, 'stand', None, head=(-10, 5, 7), **H)
    # ---- the empty shoe stays behind
    e = W.shoe('Left', U); g = next(o for o in m.kn['L'].children if '.sole' in o.name).copy(); T.link(g); g.parent = e; g.location.z += U; W.fkey(e, 1, location=tuple(L0), rotation_euler=(0, 0, math.radians(R0)))
    for f, x, z in ((28.5, 0, 0), (29.7, -13, .035), (31, 7, .02), (32.2, -3, .008), (33.4, 0, 0)): W.fkey(e, f, location=(L0.x, L0.y, z), rotation_euler=(math.radians(x), 0, math.radians(R0)))
    Q1.vis([o for o in m.kn['L'].children if '.sole' in o.name or o in m.shoes['L']], 28.5, False); Q1.vis([o for o in e.children_recursive if o.type != 'EMPTY'], 28.5, True)
    W.face_light((.55, -.2, 1.5), 22); W.face_light((.5, .9, .8), 7)
    cam = T.camera(*path(1)[:2], 22)
    for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, __file__)
