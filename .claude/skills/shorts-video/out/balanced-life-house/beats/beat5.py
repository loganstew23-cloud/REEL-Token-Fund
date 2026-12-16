"""Beat 5 (15.00-18.75 s): WORK, 10:00, day. Both men work in the upstairs office; the wall charts tell the story.
LEFT  (balanced, warm house): calm focused typing, his green wall chart climbs steadily. He looks up at it as the work
      meter rings, closes the laptop with one hand, stands and walks out through the open door into the bedroom
      (on his way to the family: partner and kid sit together on the couch downstairs).
RIGHT (one-track): hunched in, typing hard and fast; his chart climbs steeper and higher. He glances up at it (winning,
      for now), sits a little taller, then dives straight back in, faster. The house around him is empty and dark."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S, M, HS = Z.S, Z.M, Z.HS

FX = 600                                  # hips on the office chair seat (chair 585, seat 540..630)
CHART = dict(x=706, y=1132, w=150, h=262, s=0.8)   # office wall, right of the window, under the clock, above the laptop lid


def sit(**tw): return dict(S.POSES['sit'], **tw)


def build():
    sc = S.Scene(Z.DUR); D = Z.DUR
    # ================================================================ LEFT: steady, focused, then done; goes to the family
    HL = Z.house(sc.L, 'L', sky=M.SKY_DAY, sun=0.95, hour=10)
    HL.clock.key(0, hour=10.0).key(D, hour=10.4, e='linear')
    for r in ('bedroom', 'office', 'kitchen', 'living'): HL.light(r, 0, 1.0)
    lp = HL.props['laptop']; LPX = 722                                                 # pulled a little nearer him this morning
    lp.key(0, x=LPX)
    HL.up.add(S.Prop(M.cup, x=842, y=M.DESK_TOP, s=0.55, steam=True), z=-5)               # warm coffee, still steaming
    ch = HL.up.add(S.Prop(K.wall_chart, vals=(0.06, 0.14, 0.22, 0.30, 0.38, 0.46, 0.55), p=0.08, color=M.GREEN, **CHART), z=-8)
    ch.key(0, p=0.08).key(2.15, p=1.0, e='linear')                                          # a steady climb, done as the meter rings
    b = HL.up.add(Z.balanced(FX)); ys = M.seat_y(b)
    b.key(0, x=FX, y=ys, dir=1)
    focus = sit(lean=14, head=16)
    kb = K.auto_keys(b, focus, FX, ys, cap=LPX + 6)
    K.typing(b, FX, ys, 0.0, 1.6, 0.3, focus, keys=kb)                                               # calm rhythm
    look = K.on_keys(b, sit(lean=6, head=-14), FX, ys, keys=(kb[0] - 14, kb[1] - 14))                                      # sits back a little, looks up at the chart
    b.key(1.82, pose=look).key(2.08, pose=look)
    # closes the laptop: the front hand meets the lid and rides it down, the back hand rests on the desk edge
    t0, t1 = 2.28, 2.6
    lp.key(0, open_=1.0, glow=0.45).key(t0, open_=1.0, glow=0.45).key(t1, open_=0.0, glow=0.0)
    reach = sit(lean=24, head=-24)
    rest = lambda p: K.arm_to(b, p, FX + 78, ys - 112, 'a', FX, ys)                     # back hand on his thigh
    b.key(t0 - 0.03, pose=rest(K.arm_to(b, reach, *K.lid_tip(LPX, 1.0, f=0.8), 'b', FX, ys)))
    for k in range(5):
        f = k / 4; o = 1 - S.ease(f); hx, hy = K.lid_tip(LPX, o, f=0.8)
        rf = sit(lean=24 - 22 * f, head=-24 + 34 * f)                                       # sits back as the lid comes down to him
        b.key(t0 + (t1 - t0) * f, pose=rest(K.arm_to(b, rf, hx - 4, hy - 6, 'b', FX, ys)))
    # stands up (a calm push off the desk), turns and walks out through the open door
    b.key(2.66, x=FX, y=ys, pose=rest(K.arm_to(b, sit(lean=20, head=0), 690, 1262, 'b', FX, ys)))
    b.key(2.92, x=FX - 18, y=S.FLOOR, pose=('tall', dict(head=-4)), e='out')
    b.key(2.94, dir=1)
    b.walk(2.96, D, 366, step=0.27)
    # downstairs: partner and kid together on the couch (calm, small breathing), waiting for him
    PX, KX, UP = 708, 572, 400                                                               # UP: lift trick, no shadow on the couch
    p = HL.down.add(Z.partner(PX)); yp = M.seat_y(p, HS.COUCH_TOP)
    kd = HL.down.add(Z.kid(KX)); yk = M.seat_y(kd, HS.COUCH_TOP)
    arm = lambda q, dy=0: K.arm_to(p, q, KX + 14, 1318 + dy, 'b', PX, yp, d=-1)              # her hand on the kid's shoulder
    pp = dict(S.POSES['sit'], lean=-4, head=12, sa=24, ea=56)
    p.key(0, x=PX, y=yp, dir=-1, pose=arm(pp))
    kp = dict(S.POSES['sit'], lean=-8, head=-16, sa=28, ea=62, sb=34, eb=56)                 # leans back into her
    kd.key(0, x=KX, y=yk + UP, lift=UP, dir=-1, pose=kp)
    for i, tt in enumerate((0.0, 1.25, 2.5, D)):                                             # slow breathing, a small head tilt
        kd.key(tt, pose=dict(kp, head=-16 - (4 if i % 2 else 0)))
        p.key(tt, pose=arm(dict(pp, head=12 + (4 if i % 2 else 0)), 2 if i % 2 else 0))

    # ================================================================ RIGHT: fast, hard, winning. Empty, dark house
    dv = Z.dim(5)
    HR = Z.house(sc.R, 'R', sky=M.SKY_DAY, sun=0.95, hour=10, light=dict(bedroom=dv, kitchen=dv, living=dv), cups=2)
    HR.clock.key(0, hour=10.0).key(D, hour=10.4, e='linear')
    for r in ('bedroom', 'kitchen', 'living'): HR.light(r, 0, dv)
    HR.light('office', 0, 1.0)
    ch2 = HR.up.add(S.Prop(K.wall_chart, vals=(0.04, 0.09, 0.18, 0.32, 0.52, 0.76, 0.99), p=0.08, color=M.GREEN, **CHART), z=-8)
    ch2.key(0, p=0.08).key(2.1, p=1.0, e='in')                                              # accelerating: steeper, higher
    g = HR.up.add(Z.grinder(FX)); yg = M.seat_y(g)
    g.key(0, x=FX, y=yg, dir=1)
    hard = sit(lean=24, head=24)
    K.typing(g, FX, yg, 0.0, 1.9, 0.125, hard, lift=9)                     # fast
    up = K.on_keys(g, sit(lean=10, head=-16), FX, yg)                     # glances up: winning
    g.key(2.08, pose=up)
    g.key(2.55, pose=K.on_keys(g, sit(lean=4, head=-20), FX, yg))         # sits taller, a beat of pride
    g.key(2.75, pose=K.on_keys(g, hard, FX, yg))
    K.typing(g, FX, yg, 2.8, D, 0.11, sit(lean=26, head=26), lift=9)       # straight back in, faster
    return sc
