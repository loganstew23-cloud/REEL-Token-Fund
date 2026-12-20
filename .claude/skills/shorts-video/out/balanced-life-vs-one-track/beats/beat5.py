"""Beat 5 (15.00-18.75 s): WORK, 10:00, day. Both work; the charts tell the story.
LEFT  (balanced): calm, focused typing; his green wall chart climbs steadily. He looks up at it, closes the laptop with
      one hand, and stands up tall: a good day's work, done.
RIGHT (one-track): hunched in, typing hard and fast; his chart climbs steeper and higher. He stops, looks up at it,
      and leans back in his chair, hands behind his head, proud. For now he is winning."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S, M = Z.S, Z.M
B = Z.BEAT

DX = 330; LX = DX + 40                  # desk + laptop (Z.workdesk layout)
FX = 185                                # hips over the chair (chair at DX - 150)
KEY_Y = M.DESK_TOP - 22                 # hand centre resting on the keyboard
CHART = dict(x=244, y=1000, s=1.05)     # wall chart, bottom-left; clear of the clock, lamp and standing head


def office(P, side, light):
    Z.home(P, side, sky=M.SKY_DAY, sun=1.0, hour=10.0, light=light)
    Z.find(P, M.clock).key(0, hour=10.0).key(Z.DUR, hour=11.0, e='linear')
    chair = P.add(S.Prop(M.chair, x=DX - 150, back=-1), z=-7)                        # own chair Prop so it can be pushed back
    return Z.workdesk(P, x=DX, glow=1.0, cups=0, chair_x=False), chair


def seated(fig, **tw):
    return dict(S.POSES['sit'], **tw)


def typing(fig, y, t0, t1, period, base, near=(318, 350), lift=11):
    """Hands on the keyboard, one lifting at a time (IK keeps them exactly on the keys)."""
    n = max(1, int(round((t1 - t0) / period)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; up = i % 2
        p = K.arm_to(fig, base, near[1], KEY_Y - (lift if up == 0 and i < n else 0), 'b', FX, y)
        p = K.arm_to(fig, p, near[0], KEY_Y - (lift if up == 1 and i < n else 0), 'a', FX, y)
        fig.key(t, pose=p)


def build():
    sc = S.Scene(Z.DUR)
    # ---------------------------------------------------------------- LEFT: steady, focused, then done
    L = sc.L; lp, chair = office(L, 'L', 1.2)
    L.add(S.Prop(M.cup, x=448, y=M.DESK_TOP, s=0.62), z=-5)                           # warm coffee, still steaming
    ch = L.add(S.Prop(K.wall_chart, vals=(0.06, 0.14, 0.22, 0.30, 0.38, 0.46, 0.54), p=0.0, color=M.GREEN, **CHART), z=-8)
    ch.key(0, p=0.1).key(2.2, p=1.0, e='linear')                                    # steady climb, done as the meter rings
    b = L.add(Z.balanced(FX)); ys = M.seat_y(b)
    focus = seated(b, lean=12, head=18)
    b.key(0, x=FX, y=ys, dir=1)
    typing(b, ys, 0.0, 1.7, 0.3, focus)                                                 # calm rhythm
    look = seated(b, lean=5, head=-16)                                                  # sits back a little, looks up at the chart
    look = K.arm_to(b, K.arm_to(b, look, 352, KEY_Y, 'b', FX, ys), 320, KEY_Y, 'a', FX, ys)
    b.key(1.95, pose=look).key(2.2, pose=look)                                         # holds as his meter rings
    # closes the laptop: front hand rides the lid down, back hand rests on the thigh
    t_open, t_shut = 2.45, 2.85
    lp.key(0, open_=1.0, glow=1.0).key(t_open, open_=1.0, glow=1.0).key(t_shut, open_=0.0, glow=0.0)
    reach = seated(b, lean=16, head=-2)
    for k in range(6):
        f = k / 5; tt = t_open + (t_shut - t_open) * f
        o = 1 - S.ease(f); hx, hy = K.lid_tip(LX, o)
        p = K.arm_to(b, reach if k else reach, hx - 3, hy - 9, 'b', FX, ys)
        p = K.arm_to(b, p, 284, M.DESK_TOP - 12, 'a', FX, ys)                          # back hand rests on the desk edge
        b.key(tt, pose=p)
    b.key(t_open - 0.06, pose=K.arm_to(b, K.arm_to(b, reach, 402, 1146, 'b', FX, ys), 284, M.DESK_TOP - 12, 'a', FX, ys))
    # stands up, tall and calm
    chair.key(2.9, x=DX - 150).key(3.3, x=DX - 262, e='out')                          # pushes the chair back as he rises
    b.key(2.95, x=FX, y=ys).key(3.35, x=FX - 36, y=S.FLOOR, pose=('tall', dict(head=-6)), e='out')
    b.key(Z.DUR, pose=('tall', dict(head=-9)))

    # ---------------------------------------------------------------- RIGHT: fast, hard, winning
    R = sc.R; office(R, 'R', 0.3)
    R.camera(0, **Z.CAM).camera(Z.DUR, **Z.CAM_PUSH, e='inout')                       # slow push in on the winner
    R.add(S.Fn(lambda c, t: K.desk_cups(c, (213, 245, 446))), z=-5)                   # 3 cups already
    ch2 = R.add(S.Prop(K.wall_chart, vals=(0.06, 0.12, 0.22, 0.36, 0.55, 0.76, 0.98), p=0.0, color=M.GREEN, **CHART), z=-8)
    ch2.key(0, p=0.1).key(2.05, p=1.0, e='in')                                        # accelerates: steeper, higher
    g = R.add(Z.grinder(FX)); yg = M.seat_y(g)
    hard = seated(g, lean=22, head=26)
    g.key(0, x=FX, y=yg, dir=1)
    typing(g, yg, 0.0, 1.85, 0.13, hard, near=(322, 356), lift=9)                      # fast
    up = seated(g, lean=6, head=-18)                                                    # stops, looks up at his chart
    up = K.arm_to(g, K.arm_to(g, up, 356, KEY_Y, 'b', FX, yg), 322, KEY_Y, 'a', FX, yg)
    g.key(2.05, pose=up).key(2.3, pose=up)
    off = K.arm_to(g, K.arm_to(g, seated(g, lean=0, head=-16), 300, 1236, 'b', FX, yg), 280, 1244, 'a', FX, yg)
    g.key(2.48, pose=off)                                                               # hands come off the keys
    proud = K.hands_behind_head(g, seated(g, lean=-14, head=-12), FX, yg)             # leans back, hands behind his head
    g.key(2.85, pose=proud, e='out')
    g.key(Z.DUR, pose=K.hands_behind_head(g, seated(g, lean=-16, head=-18), FX, yg))   # chin keeps rising: proud
    return sc
