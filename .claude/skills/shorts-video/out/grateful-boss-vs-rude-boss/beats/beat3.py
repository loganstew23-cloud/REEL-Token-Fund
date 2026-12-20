"""Beat 3 (7.53-11.30 s): a customer walks in.
LEFT: the grateful owner lifts a steaming cup off the counter, turns and holds it out with both hands; the customer
takes it, hops for joy twice, a heart pops up.
RIGHT: the rude rich owner keeps stacking coins with his back turned; the customer taps his back, waits; the owner
spins round and shoos him out ("out!"); the customer's head drops and he walks out, head down."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets as Z
import kit_q2 as K
S = Z.S
B = Z.BEAT

def build():
    sc = S.Scene(Z.DUR)
    # ---------------- LEFT: grateful
    L = sc.L; Z.good_shop(L, warmth=1.15)
    o = L.add(Z.good_owner(300)); o.key(0, dir=1, pose='stand')
    cu = L.add(Z.customer(-70)); cu.key(0, pose='stand')
    cu.walk(0.0, 2 * B, 125, step=0.25); cu.key(2 * B, dir=1, pose='stand').key(2 * B + 0.25, pose=('stand', dict(head=-6)))
    o.key(0.2, pose='stand').key(0.5, pose='q2_pick')                                   # lifts the cup off the counter
    o.key(0.8, pose='q2_hold_cup_big'); K.turn(o, 0.95, -1)                             # turns round to the customer
    o.key(1.5, pose='q2_hold_cup_big').key(3 * B, pose='q2_offer', e='back')               # holds it out with both hands (beat 3)
    cu.key(1.55, pose=('stand', dict(head=-6))).key(3 * B, pose='q2_take', e='back')
    o.key(2.15, pose='q2_offer', x=300).key(2.45, pose=('stand', dict(head=6)), x=322)       # steps back, lets him enjoy it
    o.key(4 * B, pose=('stand', dict(lean=5, head=16))).key(3.0, pose=('stand', dict(head=4)))   # warm little nod
    cu.key(2.2, pose='q2_hold_cup')
    hop = ('q2_hold_cup', dict(head=-14, hl=24, kl=52, hr=34, kr=58))                   # knees tucked in the air
    for tp, ht in ((4 * B, 62), (5 * B, 46)):                                        # two happy hops on the beat
        cu.key(tp - 0.2, lift=0, pose='q2_hold_cup').key(tp, lift=ht, pose=hop, e='out').key(tp + 0.2, lift=0, pose='q2_hold_cup', e='in')
    cu.key(Z.DUR, pose=('q2_hold_cup', dict(head=-8)))
    cupdraw = lambda c, t, x, y: Z.cup(c, x, y, s=0.9, t=t)
    L.add(K.carried(cupdraw, [(0.0, (400, 1160)),
                              (0.5, lambda t: (o.hand(t, 'b')[0] - 4, o.hand(t, 'b')[1] + 30)),
                              (0.85, lambda t: K.mid_hands(o, t, 24)),
                              (1.98, lambda t: K.mid_hands(cu, t, 22))], blend=0.15, z=3))
    K.pop(L, 170, 860, 4 * B, s=1.3)
    # ---------------- RIGHT: rude
    R = sc.R; Z.rude_shop(R, chill=0.9, coins_n=0)
    st = R.add(S.Prop(Z.coins, x=K.STACK_X, y=1160, n=8, s=0.9), z=-4)
    r = R.add(Z.rude_owner(K.STACK_X - 145)); r.key(0, dir=1, pose='q2_stack_dn')
    adds = [B, 2 * B, 3 * B, 3.65]                                                    # a coin lands on the stack on each beat
    K.stacking(R, r, st, adds, 8)
    cr = R.add(Z.customer(-70)); cr.key(0, pose='stand')
    cr.walk(0.0, 2 * B, 150, step=0.25); cr.key(2 * B, dir=1, pose='stand')
    cr.key(1.3, pose='q2_wait').key(1.5, pose='q2_tap').key(1.63, pose='q2_tap2').key(1.76, pose='q2_tap').key(1.89, pose='q2_tap2').key(2.1, pose='q2_wait')   # tap tap: "excuse me?"
    r.key(2.05, pose='q2_stack_dn').key(2.18, pose=('stand', dict(head=-6)))           # ...still ignores him, drops his hands
    K.turn(r, 2.22, -1); r.key(2.32, pose=('stand', dict(head=-12, lean=-4)))         # spins round, chin up
    r.key(2.4, pose=('q2_shoo', dict(sb=172, eb=-6)))                                 # arm whips up...
    r.key(4 * B, pose='q2_shoo', e='back').key(2.75, pose=('q2_shoo', dict(sb=138))).key(2.95, pose='q2_shoo')   # "OUT!"
    R.add(S.Prop(Z.anger, x=295, y=930, s=0.0, a=0.0), z=5).key(2.45, s=0, a=0).key(2.65, s=1.2, a=1, e='back').key(3.2, s=1.1, a=1).key(3.45, s=0.6, a=0)
    cr.key(2.4, pose='q2_wait', x=150).key(2.6, pose=('stand', dict(lean=-5, head=-6)), x=150, e='out')         # flinches back
    cr.key(2.82, pose=('sad', dict(head=30)))                                         # head drops
    K.turn(cr, 2.88, -1)
    K.walk_mood(cr, 2.98, 3.62, -80, step=0.21, head=30, lean=12)                    # ...and walks out, head down
    r.key(3.2, pose='q2_shoo'); K.turn(r, 3.22, 1)                                       # back to his coins
    for P_ in (L, R): P_.camera(0, **Z.CAM).camera(Z.DUR, zoom=1.24)                 # slow push-in, like beat 1
    return sc
