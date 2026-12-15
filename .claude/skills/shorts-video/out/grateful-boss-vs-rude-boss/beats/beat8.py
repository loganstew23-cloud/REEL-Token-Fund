"""Beat 8 (26.36-30.12 s): THE ENDING, full width.
0.3-1.1 s: the split opens (left half slides off left, right half off right) on the end state of beat 7, revealing one
warm 1080-wide shop (panel F): the grateful owner, his two workers and the customer, two warm lamps.
The rude owner walks in slowly from the right, head down, stops and holds a beg pose (asking for a job). The grateful
owner walks over, pauses, then holds out his hand; the rude owner looks up and takes it; they shake; a heart rises.
Slow push-in. The music fades over the last 1.7 s, so the final pose holds calmly from ~3.0 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q4 as K
S = Z.S
D = Z.DUR

def build():
    sc = S.Scene(D)
    # ---------------- the split part: beat 7's last frame, still alive (the team keeps clapping while it slides away)
    K.left7(sc.L, o=-D, until=1.2)
    K.right7(sc.R, o=-D)
    sc.split.set(0.3, 1.0).set(1.1, 0.0, 'inout')

    # ---------------- panel F: one warm shop
    F = sc.F; K.warm_shop_full(F)
    F.camera(0, **K.cam_for(1.0, cx=540)).camera(1.1, **K.cam_for(1.0, cx=540)).camera(D, **K.cam_for(1.045, cx=548), e='inout')
    X = K.FX
    sa = F.add(Z.staff(X['staff_a']), z=2); sb = F.add(Z.staff(X['staff_b']), z=2); cu = F.add(Z.customer(X['cust']), z=2)
    team = (sa, sb, cu)
    for f in team: f.key(0, dir=1, pose='stand')
    # calm now: they watch the door side as he comes in, lean in a little, then relax when the hands meet
    for k, f in enumerate(team):
        f.key(1.3 + 0.08 * k, pose=K.pose('stand', head=4)).key(1.9 + 0.08 * k, pose=K.pose('stand', head=12))
        f.key(2.95 + 0.06 * k, pose=K.pose('stand', lean=2, head=2)).key(D, pose=K.pose('stand', lean=0, head=-4))

    g = F.add(Z.good_owner(X['good']), z=3)
    hh = K.hand_on_heart(g.h, K.pose('heart_hand', head=-4))
    g.key(0, dir=-1, pose=hh)                                                     # still thanking his team
    g.key(0.95, dir=-1, pose=hh).key(1.12, dir=1, pose=K.pose('stand', head=6))   # turns: someone is coming in
    g.walk(1.55, 2.0, X['good_to'], step=0.22); g.key(2.0, dir=1, pose=K.pose('stand', head=10))
    g.key(2.25, pose=K.pose('stand', head=12))                                     # pause: looks at him

    r = F.add(Z.rude_owner(X['rude_from']), z=3)
    K.walk_sad(r, 0.3, 1.55, X['rude'], step=0.31)                                # slow, head down
    H = r.h; r.key(1.55, dir=-1, pose=K.pose('stand', lean=12, head=28))
    r.key(1.85, pose=K.beg(H), e='out').key(2.4, pose=K.beg(H, head=26))     # asks for a job, eyes down

    # handshake: hands meet between them (IK so they really touch)
    mid = ((X['good_to'] + X['rude']) / 2, 1205)
    offer = K.reach(g, K.pose('offer', head=8), mid, X['good_to'], 1)
    g.key(2.3, pose=K.pose('stand', head=12)).key(2.5, pose=offer, e='out')       # holds out his hand
    r.key(2.45, pose=K.beg(H, head=26)).key(2.62, pose=K.beg(H, up=True), e='out')   # looks up at it
    def two_hands(base, m):                                                       # both his hands round the offered one
        return K.reach(r, K.reach(r, base, (m[0] + 8, m[1] - 14), X['rude'], -1, arm='a'), m, X['rude'], -1)
    take = two_hands(K.beg(H, up=True, lean=10, head=0), mid)
    r.key(2.82, pose=take, e='out')                                               # takes it
    for k, tt in enumerate((2.95, 3.1, 3.25)):                                    # shake, shake, settle
        dy = 14 if k % 2 == 0 else -6
        g.key(tt, pose=K.reach(g, K.pose('offer', head=8), (mid[0], mid[1] + dy), X['good_to'], 1))
        r.key(tt, pose=two_hands(K.beg(H, up=True, lean=8, head=-2), (mid[0], mid[1] + dy)))
    g.key(D, pose=K.reach(g, K.pose('offer', head=6, lean=2), (mid[0], mid[1] + 4), X['good_to'], 1))
    r.key(D, pose=two_hands(K.beg(H, up=True, lean=6, head=-4), (mid[0], mid[1] + 4)))
    h = F.add(S.Prop(Z.heart, x=mid[0], y=1150, s=0.0, a=0.0), z=5)                 # pops at the hands, rises
    h.key(2.85, s=0.0, a=0.0).key(3.05, y=1130, s=0.55, a=1.0, e='back')               # up between their heads
    h.key(3.45, y=965, s=0.62).key(D, y=870, s=1.25, e='out')                           # and blooms above them
    return sc
