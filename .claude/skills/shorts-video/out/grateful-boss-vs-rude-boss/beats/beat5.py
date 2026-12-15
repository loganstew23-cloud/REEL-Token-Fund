"""Beat 5 (15.06-18.83 s): DAY 30.
LEFT: the grateful shop is busy (warmth 1.4). Three customers queue; the owner hands the first one a steaming cup with
both hands, she hops with joy and raises it; the other two look up and bounce as 5 gold stars pop in, one per music beat.
RIGHT: the rude shop is empty (chill 0.7). The owner sits on his counter next to his coins flicking a coin, bored; his
second star drains away (1 of 5 left); he glances up, yawns, then flops forward with his chin on his hand."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S = Z.S
B = Z.BEAT
HITS = [k * B for k in range(1, 6)]                  # 0.63 1.26 1.88 2.51 3.14: one star per music beat
STAR_X, STAR_Y = 215, 760
ZOOM = 0.93                                          # a touch wider than the default: the queue needs the room

def build():
    sc = S.Scene(Z.DUR)
    # ================================================================ LEFT: grateful, busy
    L = sc.L; Z.good_shop(L, day=30, warmth=1.4, cam=False)
    o = L.add(Z.good_owner(462)); o.key(0, dir=-1, pose=K.pose('stand'))
    c1 = L.add(Z.customer(306)); c2 = L.add(S.Fig(192, h=425, name='cust')); c3 = L.add(S.Fig(80, h=445, name='cust'))
    for c in (c1, c2, c3): c.key(0, dir=1, pose='stand')
    HAND = (385, 1200)                                                   # where the cup changes hands
    SERVE = K.ik(o, K.pose('serve', lean=10), a=(HAND[0] + 10, HAND[1]), b=(HAND[0] - 8, HAND[1] - 4))
    CHEST = K.ik(o, K.pose('hold_cup'), a=(416, 1160), b=(406, 1156))
    TAKE = K.ik(c1, K.pose('take', lean=2), a=(HAND[0] - 12, HAND[1] + 4), b=(HAND[0] + 6, HAND[1]))
    HOLD = K.ik(c1, K.pose('hold_cup'), a=(348, 1226), b=(356, 1220))
    # owner: cup at his chest -> both hands out to her (on the beat) -> lets go -> waves the next one up -> claps along
    o.key(0, pose=CHEST); K.to(o, 0.58, SERVE, tr=0.34, e='back'); K.to(o, 1.08, K.pose('stand', head=4), tr=0.2); o.key(0.95, x=462).key(1.3, x=474)   # half a step back: room for her raised cup
    K.to(o, 1.5, K.pose('wave_next'), tr=0.2)
    for i, tt in enumerate((1.7, 1.9, 2.1)): o.key(tt, pose=K.pose('wave_next2' if i % 2 == 0 else 'wave_next'))
    K.to(o, 2.5, K.pose('stand', lean=7, head=24), tr=0.22); K.to(o, 2.95, K.pose('stand'), tr=0.2)   # warm little nod
    OC = (K.ik_rel(o, K.pose('stand', head=-4), a=(0.075, 0.1), b=(0.08, 0.085)), K.ik_rel(o, K.pose('stand', head=-4), a=(0.045, 0.13), b=(0.11, 0.05)))
    for i in range(4): o.key(HITS[4] + i * B / 3, pose=OC[i % 2])                # claps along, hands close to his chest
    # c1: hands up to take it -> pulls it in -> hop + raise it -> sip -> cheers with the cup at the last star
    K.to(c1, 0.6, TAKE, tr=0.28, e='out'); K.to(c1, 1.0, HOLD, tr=0.18)
    K.hop(c1, 1.08, h=46); K.to(c1, 1.24, K.pose('toast'), tr=0.16, e='out'); c1.key(1.6, pose=K.pose('toast', head=-8))
    SIP = K.ik(c1, K.pose('sip'), b=(360, 1150))
    K.to(c1, 1.95, SIP, tr=0.25); c1.key(2.45, pose=K.ik(c1, K.pose('sip', head=-20), b=(358, 1142)))
    K.to(c1, 2.75, HOLD, tr=0.2)
    K.hop(c1, 3.0, h=36); K.to(c1, 3.14, K.pose('toast'), tr=0.14, e='back'); c1.key(Z.DUR, pose=K.pose('toast', head=-10))
    L.add(K.Held(Z.cup, [(0, o, 'both', 0, 26), (0.82, c1, 'both', 0, 26), (1.1, c1, 'b', 4, 26)], z=3))
    # c2 / c3: look up at the stars, hop + clap on the beats they fill, everybody claps at the 5th
    def claps(c, t0, n, head=-16):
        base = K.pose('look_up', head=head)
        A = K.ik_rel(c, base, a=(0.085, 0.1), b=(0.09, 0.085)); Bp = K.ik_rel(c, base, a=(0.05, 0.13), b=(0.12, 0.05))
        K.to(c, t0, A, tr=0.1)
        for i in range(1, n): c.key(t0 + i * B / 3, pose=A if i % 2 == 0 else Bp)
        K.to(c, t0 + n * B / 3 + 0.12, base, tr=0.12)
    K.to(c2, 0.45, 'look_up', tr=0.3); K.to(c3, 0.55, K.pose('look_up', head=-20), tr=0.3)
    K.hop(c2, HITS[2] - 0.12, h=26); claps(c2, HITS[2], 4)
    K.hop(c3, HITS[3] - 0.12, h=26); claps(c3, HITS[3], 3, head=-20)
    for c, dl, hd in ((c2, 0.0, -16), (c3, 0.07, -20)):
        K.hop(c, HITS[4] - 0.12 + dl, h=30)
        base = K.pose('look_up', head=hd)
        A = K.ik_rel(c, base, a=(0.085, 0.1), b=(0.09, 0.085)); Bp = K.ik_rel(c, base, a=(0.05, 0.13), b=(0.12, 0.05))
        K.to(c, HITS[4] + dl, A, tr=0.1)
        for i in range(1, 4): c.key(HITS[4] + dl + i * B / 3, pose=A if i % 2 == 0 else Bp)
    L.add(K.StarRow(STAR_X, STAR_Y, 0.95, fill_at=HITS), z=-8)
    for (tt, x0, keep) in ((1.3, 292, False), (3.2, 175, True)):
        h = L.add(S.Prop(Z.heart, x=x0, y=960, s=0.0, a=0.0), z=5)
        h.key(tt, s=0.0, a=0.0).key(tt + 0.25, s=1.0, a=1.0, e='back')
        h.key(min(Z.DUR, tt + 1.3), y=880, s=0.9, a=1.0 if keep else 0.0)

    # ================================================================ RIGHT: rude, empty and bored
    R = sc.R; Z.rude_shop(R, day=30, chill=0.7, coins_n=8, cam=False)
    r = R.add(Z.rude_owner(405), z=-5.5); r.key(0, dir=-1)            # sits ON the counter, behind his coin stack
    TOP = 1160
    def lg(k): return dict(kl=84 + 14 * k, kr=92 - 14 * k)              # lazy swing of the dangling shins
    K.perch(r, 0.0, K.pose('perch', **lg(0)), TOP)
    K.perch_to(r, 0.12, K.pose('perch_flick', **lg(0.5)), TOP, tr=0.1, e='out')   # flick ...
    K.perch_to(r, 0.34, K.pose('perch', **lg(1)), TOP, tr=0.2)
    K.perch_to(r, 0.62, K.pose('perch', sb=50, **lg(0)), TOP, tr=0.12)             # ... catch (hand dips)
    K.perch_to(r, 0.8, K.pose('perch_flick', **lg(-1)), TOP, tr=0.14, e='out')
    K.perch_to(r, 1.0, K.pose('perch', **lg(0)), TOP, tr=0.18)
    K.perch_to(r, 1.26, K.pose('perch', sb=50, head=18, **lg(1)), TOP, tr=0.12)    # catch ... sigh
    K.perch_to(r, 1.62, K.pose('perch', lean=22, head=24, sb=44, eb=56, **lg(0)), TOP, tr=0.3)
    K.perch_to(r, 2.05, K.pose('perch_look', **lg(-1)), TOP, tr=0.2)               # glances up as his star dims ... so what
    K.perch_to(r, 2.4, K.pose('perch_look', head=-18, **lg(0)), TOP, tr=0.2)
    K.perch_to(r, 2.7, K.pose('perch_yawn', **lg(1)), TOP, tr=0.25, e='out')      # big bored yawn-stretch
    K.perch_to(r, 3.0, K.pose('perch_yawn', head=-36, **lg(0.6)), TOP, tr=0.25)
    for tt, pd in ((3.35, K.pose('perch_chin', **lg(-0.4))), (Z.DUR, K.pose('perch_chin', head=14, lean=30, **lg(0.3)))):
        if tt < Z.DUR: K.perch_to(r, tt, pd, TOP, tr=0.3)                   # flops forward, chin on hand ...
        else: K.perch(r, tt, pd, TOP)
        kx, ky = K.knee_point(r, pd, tt)                                    # ... coin hand resting on his knee
        r.key(tt, pose=K.ik(r, pd, tt, b=(kx + 10, ky - 14)))
    R.add(K.Toss(r, [(0.13, 0.62, 95), (0.81, 1.26, 75)], which='b', s=0.75), z=3)
    R.add(K.StarRow(STAR_X, STAR_Y, 0.95, fill_at=(-1, -1, None, None, None), drain_at=(None, HITS[2], None, None, None)), z=-8)

    for P_ in (L, R): P_.camera(0, **K.cam(ZOOM, 276)).camera(Z.DUR, **K.cam(ZOOM + 0.008, 276))
    return sc
