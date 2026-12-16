"""Beat 2 (3.75-7.50): 7:30, day.
LEFT: living room, he does a calm dumbbell workout (curls, then an overhead press held at ~2.2 s with the health meter);
the kid copies him from the couch, a beat behind. The partner sits in the kitchen with her coffee, watching them.
RIGHT: office, typing; a 2nd cup is on the desk now: he sips, sets it down, rubs his stiff neck (~2.2 s, health drops),
back to typing. Downstairs the kid sits alone on the couch in the dim living room."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q1 as K
Z, S, M, HS = K.Z, K.S, K.M, K.HS
P = K.pose
D = Z.DUR

# workout poses (side view): arms down / curled / pressed overhead
DOWN = P('stand', sa=4, ea=12, sb=8, eb=12, lean=-2)
CURL = P('stand', sa=4, ea=128, sb=8, eb=132, lean=-3, head=-2)
RACK = P('stand', sa=30, ea=118, sb=36, eb=112, lean=-3, head=-4)       # dumbbells at the shoulders
PRESS = P('stand', sa=150, ea=8, sb=156, eb=4, lean=-4, head=-6)       # straight up overhead
KD_DOWN = P('sit', sa=20, ea=30, sb=24, eb=30, lean=4, head=10)
KD_CURL = P('sit', sa=20, ea=120, sb=24, eb=124, lean=2, head=4)
KD_RACK = P('sit', sa=30, ea=116, sb=36, eb=110, lean=0, head=0)
KD_PRESS = P('sit', sa=150, ea=8, sb=156, eb=4, lean=-2, head=-6)
TYPE = P('sit', sb=72, eb=40, sa=64, ea=44, head=16, lean=12)


def dumbbells(stage, fig, s):
    for hand in ('a', 'b'):
        K.held(stage, fig, lambda c, x, y, t: M.dumbbell(c, x, y, s=s), hand=hand)


def build():
    sc = S.Scene(D)
    # ------------------------------------------------------------------------------------------------ LEFT (balanced)
    HL = Z.house(sc.L, 'L', sky=M.SKY_DAY, sun=0.75, hour=7.5)
    K.rooms(HL, 0, 1.0)
    K.windows(HL, 0, sun=0.72); K.windows(HL, D, sun=0.8)
    HL.clock.key(0, hour=7.5).key(D, hour=7.58, e='linear')
    HL.props['laptop'].key(0, open_=0.0, glow=0.0)
    dn = HL.down
    b = dn.add(Z.balanced(522)); b.key(0, dir=1, pose=DOWN)
    dumbbells(dn, b, 0.75)
    kd = dn.add(Z.kid(708)); kd.key(0, dir=-1, y=M.seat_y(kd, HS.COUCH_TOP), pose=KD_DOWN)
    dumbbells(dn, kd, 0.42)
    # his set: two slow curls, rack, press up and hold (health), lower to the shoulders, press again, down
    seq = [(0.15, DOWN), (0.5, CURL), (0.68, CURL), (1.0, DOWN), (1.12, DOWN), (1.45, CURL), (1.6, RACK),
           (1.95, PRESS), (2.55, PRESS), (2.85, RACK), (3.0, RACK), (3.3, PRESS), (3.5, PRESS), (3.75, P('stand', sa=120, ea=30, sb=126, eb=26, lean=-3, head=-5))]
    for t, p in seq: b.key(t, pose=p)
    # the kid copies, about 0.2 s behind, a little smaller
    kseq = [(0.35, KD_DOWN), (0.72, KD_CURL), (0.88, KD_CURL), (1.2, KD_DOWN), (1.32, KD_DOWN), (1.66, KD_CURL), (1.82, KD_RACK),
            (2.18, KD_PRESS), (2.7, KD_PRESS), (3.0, KD_RACK), (3.2, KD_RACK), (3.52, KD_PRESS), (3.75, KD_PRESS)]
    for t, p in kseq: kd.key(t, pose=p)
    # kitchen: the partner sits with her coffee and watches them
    dn.add(S.Prop(M.plate, x=395, food=0.0), z=-5)
    p = dn.add(Z.partner(270))
    SITMUG = P('sit', sa=52, ea=96, sb=30, eb=50, lean=4, head=8)
    SITSIP = P('sit', sa=36, ea=140, sb=30, eb=50, lean=2, head=-8)
    p.key(0, y=M.seat_y(p), dir=1, pose=SITMUG)
    K.held(dn, p, K.mug(0.5), hand='a')
    p.key(0.5, pose=SITMUG).key(0.85, pose=SITSIP).key(1.2, pose=SITSIP).key(1.5, pose=SITMUG)
    p.key(2.0, pose=SITMUG).key(2.4, pose=P('sit', sa=52, ea=96, sb=30, eb=50, lean=-6, head=-2))   # leans back, watching
    p.key(3.75, pose=P('sit', sa=52, ea=96, sb=30, eb=50, lean=-6, head=-4))

    # ------------------------------------------------------------------------------------------------ RIGHT (one-track)
    dv = Z.dim(2)
    HR = Z.house(sc.R, 'R', sky=M.SKY_DAY, sun=0.75, hour=7.5, light=dict(bedroom=dv, kitchen=dv, living=dv), cups=1)
    K.rooms(HR, 0, dict(bedroom=dv, office=1.0, kitchen=dv, living=dv))
    K.windows(HR, 0, sun=0.72); K.windows(HR, D, sun=0.8)
    HR.clock.key(0, hour=7.5).key(D, hour=7.58, e='linear')
    up = HR.up
    g = up.add(Z.grinder(585)); g.key(0, y=M.seat_y(g), dir=1, pose=TYPE)
    K.typing(g, 0, 0.5, TYPE)
    REACH = P('sit', sa=64, ea=44, sb=10, eb=130, head=14, lean=10)
    SIP = P('sit', sa=64, ea=44, sb=60, eb=125, head=-4, lean=4)
    g.key(0.78, pose=REACH).key(1.08, pose=SIP).key(1.42, pose=SIP).key(1.72, pose=REACH)
    cx = None
    t_pick, t_put = 0.78, 1.72
    hx = g.hand(t_pick, 'b')[0]
    def cup_on_desk(c, t):
        if not (t_pick <= t < t_put): M.coffee_cups(c, hx + 14, M.DESK_TOP, n=1)
    up.add(S.Fn(cup_on_desk), z=-5)
    K.held(up, g, lambda c, x, y, t: M.coffee_cups(c, x + 14, y + 18, n=1), t0=t_pick, t1=t_put)
    # stiff neck: hand to the back of the neck, head rolls slowly
    RUB = lambda sb, eb, head, lean: P('sit', sa=64, ea=44, sb=sb, eb=eb, head=head, lean=lean)
    g.key(1.85, pose=P('sit', sa=64, ea=44, sb=40, eb=40, head=16, lean=8))
    g.key(2.12, pose=RUB(-110, -148, 28, 2)).key(2.38, pose=RUB(-104, -150, 10, 0)).key(2.62, pose=RUB(-112, -146, 28, 2)).key(2.85, pose=RUB(-106, -150, 14, 1))
    g.key(3.0, pose=P('sit', sa=64, ea=44, sb=4, eb=30, head=16, lean=8)).key(3.2, pose=TYPE)
    K.typing(g, 3.2, D, TYPE, seed=1)
    # downstairs: the kid alone on the couch, small and still; looks up toward the stairs, then back down
    k2 = HR.down.add(Z.kid(700))
    KS = lambda head, lean=10, kl=88: P('sit', sa=4, ea=80, sb=8, eb=84, head=head, lean=lean, kl=kl, kr=kl + 2)
    k2.key(0, dir=-1, y=M.seat_y(k2, HS.COUCH_TOP), pose=KS(24))
    k2.key(0.9, pose=KS(24, kl=78)).key(1.3, pose=KS(24, kl=92)).key(1.6, pose=KS(-22, 2, 88))     # a small leg swing, then looks up
    k2.key(2.6, pose=KS(-22, 2, 88)).key(3.1, pose=KS(28, 14, 88)).key(D, pose=KS(30, 14, 88))
    K.table_cup(HR.down, 352, s=0.5, steam=False)                                           # his cup from breakfast, still there
    return sc
