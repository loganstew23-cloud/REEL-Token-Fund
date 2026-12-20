"""Beat 4 (11.30-15.06 s): payday for the worker.
LEFT: the grateful owner lifts a gift off the counter, turns and gives it to his worker with both hands; the worker
hugs it, then throws it up over his head and hops for joy; two hearts pop; the owner claps for him.
RIGHT: the rude rich owner keeps growing his coin stack; the worker waits for his pay; the owner takes ONE coin, turns
and flicks it onto the floor at the worker's feet, then goes back to his stack. The worker looks down at it and slumps."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets as Z
import kit_q2 as K
S = Z.S
B = Z.BEAT

def build():
    sc = S.Scene(Z.DUR)
    # ---------------- LEFT: grateful
    L = sc.L; Z.good_shop(L, warmth=1.3)
    o = L.add(Z.good_owner(300)); o.key(0, dir=1, pose='stand')
    w = L.add(Z.staff(120)); w.key(0, dir=1, pose='q2_wait')
    o.key(0.2, pose='stand').key(0.45, pose='q2_pick')                                   # lifts the gift off the counter
    o.key(0.7, pose='q2_hold_cup_big'); K.turn(o, 0.82, -1)                              # turns round to his worker
    w.key(0.8, pose='q2_wait').key(1.0, pose=('stand', dict(head=-6)))                   # looks up: for me?
    o.key(1.0, pose='q2_hold_cup_big').key(2 * B, pose='q2_offer', e='back')               # gives it with both hands (beat 2)
    w.key(1.05, pose=('stand', dict(head=-6))).key(2 * B, pose='q2_staff_take', e='back')
    w.key(1.35, x=120).key(1.5, pose='q2_staff_hold').key(1.6, x=160)                             # hugs it, steps into the light
    o.key(1.45, pose='q2_offer', x=300).key(1.8, pose=('stand', dict(head=6)), x=330)   # steps back to give him room
    hop = ('q2_gift_up', dict(hl=24, kl=52, hr=34, kr=58))                               # gift over his head, knees tucked
    w.key(3 * B - 0.2, pose='q2_gift_up', lift=0)
    for tp, ht in ((3 * B, 70), (4 * B, 56), (5 * B, 40)):                            # hops for joy on the beats
        w.key(tp - 0.18, lift=0, pose='q2_gift_up').key(tp, lift=ht, pose=hop, e='out').key(tp + 0.18, lift=0, pose='q2_gift_up', e='in')
    w.key(Z.DUR, pose=('q2_gift_up', dict(head=-10)))
    o.key(2.0, pose=('stand', dict(head=6)))
    o.bob(2.05, 3.45, ('q2_clap_in_a', 'q2_clap_in_b'), period=0.2)                               # claps for him
    o.key(3.6, pose=('stand', dict(head=4)))
    giftdraw = lambda c, t, x, y: Z.gift(c, x, y, s=0.75)
    L.add(K.carried(giftdraw, [(0.0, (388, 1160)),
                               (0.45, lambda t: (o.hand(t, 'b')[0] - 4, o.hand(t, 'b')[1] + 34)),
                               (0.72, lambda t: K.mid_hands(o, t, 30)),
                               (1.32, lambda t: K.mid_hands(w, t, 30)),
                               (3 * B - 0.25, lambda t: K.mid_hands(w, t, -2))], blend=0.15, z=3))
    K.pop(L, 150, 880, 3 * B, s=1.2)                                                  # two hearts
    K.pop(L, 270, 800, 4 * B, s=1.0)
    # ---------------- RIGHT: rude
    R = sc.R; Z.rude_shop(R, chill=0.8, coins_n=0)
    st = R.add(S.Prop(Z.coins, x=K.STACK_X, y=1160, n=12, s=0.9), z=-4)
    r = R.add(Z.rude_owner(K.STACK_X - 145)); r.key(0, dir=1, pose='q2_stack_dn')
    K.stacking(R, r, st, [0.4, B * 1.6], 12)                                          # stack keeps growing
    wr = R.add(Z.staff(122)); wr.key(0, dir=1, pose='q2_wait')
    wr.key(0.9, pose='q2_wait').key(1.15, pose=('q2_wait', dict(head=-5)))                   # waits for his pay, looking up
    r.key(1.3, pose='q2_stack_dn').key(1.5, pose=('q2_stack_up', dict(sb=112, eb=18)))      # takes ONE coin off the top
    st.key(1.49, n=14, e='step').key(1.5, n=13, e='step')
    K.turn(r, 1.62, -1); r.key(1.66, pose='q2_flick_a')                                  # turns, coin cocked
    t_rel, t_land = 3 * B, 2.38
    r.key(t_rel, pose='q2_flick_b', e='back').key(2.15, pose=('stand', dict(head=-16, lean=-6)))   # flicks it, drops his hand, chin up
    p0 = r.hand(t_rel, 'b'); p1 = (198, 1492)                                        # from his fingertips to the worker's feet
    def coin_held(c, t):
        if 1.5 <= t < t_rel:
            x, y = r.hand(t, 'b'); K.flat_coin(c, x - 4, y - 4, sq=0.95, s=0.9)
    R.add(S.Fn(coin_held, z=2))
    R.add(K.flicked_coin(t_rel, p0, t_land, p1, peak=90, spin=5.0, s=1.0))
    wr.key(t_rel, pose=('q2_wait', dict(head=-9)))                                       # eyes follow the coin up...
    wr.key(t_land, pose='q2_look_down', e='out')                                          # ...and down to his feet
    wr.key(4 * B, pose='q2_look_down').key(4 * B + 0.3, pose='q2_droop').key(Z.DUR, pose=('q2_droop', dict(head=50, lean=4, kl=20, kr=20, hl=-6, hr=8)))
    r.key(2.45, pose='stand'); K.turn(r, 2.55, 1)                 # ...and back to his coins
    r.key(2.65, pose='q2_stack_dn')
    K.stacking(R, r, st, [5 * B + 0.05], 13)
    for P_ in (L, R): P_.camera(0, **Z.CAM).camera(Z.DUR, zoom=1.24)                 # slow push-in, like beat 1
    return sc
