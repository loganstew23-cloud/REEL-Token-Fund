"""Beat 1 (0.00-3.77 s): DAY 1, a new worker arrives.
LEFT: the grateful owner waves, walks to the new worker and shakes hands; a heart floats up.
RIGHT: the rude rich owner stacks his coins; the new worker offers a hand; he turns his back. Worker's arm drops."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S = Z.S
B = Z.BEAT

def build():
    sc = S.Scene(Z.DUR)
    # ---------------- LEFT: grateful
    L = sc.L; Z.good_shop(L, day=1)
    o = L.add(Z.good_owner(380)); o.key(0, dir=-1, pose='stand')
    w = L.add(Z.staff(-60)); w.walk(0.0, 1.6, 105)
    w.key(1.6, pose='stand', dir=1)
    o.key(0.3, pose='wave').key(0.6, pose='wave2').key(0.9, pose='wave').key(1.2, pose='wave2').key(1.45, pose='stand')
    o.walk(1.5, 2.1, 300, step=0.2); o.key(2.1, dir=-1, pose='stand')
    o.key(2.25, pose='handshake'); w.key(2.25, pose='handshake')
    for k, tt in enumerate((2.45, 2.65, 2.85)):                         # shake, shake, shake
        o.key(tt, pose=('handshake', dict(eb=8 if k % 2 == 0 else 30))); w.key(tt, pose=('handshake', dict(eb=8 if k % 2 == 0 else 30)))
    o.key(3.05, pose=('handshake', dict(head=-6))); w.key(3.05, pose=('handshake', dict(head=-6)))
    h = L.add(S.Prop(Z.heart, x=205, y=860, s=0.0, a=0.0), z=5)
    h.key(2.5, s=0.0, a=0.0).key(2.8, s=1.3, a=1.0, e='back').key(Z.DUR, y=740, s=1.1, a=1.0)
    # ---------------- RIGHT: rude
    R = sc.R; Z.rude_shop(R, day=1, coins_n=8)
    r = R.add(Z.rude_owner(270));     r.key(0, pose='count_money')
    for k in range(5): r.key(0.15 + k * 0.3, pose=('count_money', dict(eb=55 if k % 2 == 0 else 85)))
    s = R.add(Z.staff(-60)); s.walk(0.0, 1.6, 95); s.key(1.6, pose='stand', dir=1)
    s.key(1.9, pose='handshake')
    r.key(2.0, pose='count_money', dir=1).key(2.15, pose=('arms_crossed', dict(head=-14)), dir=-1)   # turns, chin up at him
    r.key(2.6, dir=1, pose=('count_money', dict(head=10)))                                           # ...and back to his coins
    s.key(2.6, pose='handshake').key(3.0, pose='sad').key(Z.DUR, pose=('sad', dict(head=26)))
    for P_ in (L, R): P_.camera(0, zoom=1.2).camera(Z.DUR, zoom=1.24)    # slow push-in
    return sc
