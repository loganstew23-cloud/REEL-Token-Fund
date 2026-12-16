"""Beat 1 (0.00-3.75): 7:00, dawn.
LEFT: he wakes in bed, sits up on the bed edge, stands, a slow stretch (peak ~2.2 s with the health meter), walks through
the open door into the office. Downstairs the partner and kid have breakfast (warm).
RIGHT: 7:00, he is already at the office desk typing; the bed is untouched. Downstairs the partner and kid eat in the dim
kitchen; the partner glances up toward his office, then back down."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q1 as K
Z, S, M, HS = K.Z, K.S, K.M, K.HS
P = K.pose
D = Z.DUR

LIE = P('stand', lean=12, head=24, hl=72, kl=144, hr=76, kr=150, sa=8, ea=6, sb=14, eb=10)     # on his back, knees up
SIT_WAKE = P('sit', lean=16, head=26, sa=20, ea=8, sb=24, eb=6)          # hunched, hands on the knees
SIT_UP = P('sit', lean=6, head=2, sa=24, ea=10, sb=28, eb=8)
SIT_PUSH = P('sit', lean=36, head=6, hl=60, kl=70, hr=62, kr=72, sa=8, ea=6, sb=12, eb=6)
STRETCH = P('stretch', lean=-6, head=-16, sb=140, eb=-12, sa=-136, ea=12, hl=-4, hr=4)
TYPE = P('sit', sb=72, eb=40, sa=64, ea=44, head=16, lean=12)
MUG = P('stand', sa=52, ea=96, sb=6, eb=8)                                 # mug held at the chest (back hand)
SIP = P('stand', sa=34, ea=140, sb=6, eb=8, head=-10)


def kitchen(H, warm, mug_until=99):
    """Kid eats at chair 425 (facing left); the partner stands by the stairs with her coffee."""
    dn = H.down
    dn.add(S.Prop(M.plate, x=395, food=0.6), z=-5); dn.add(S.Prop(M.plate, x=292, food=0.0), z=-5)
    kd = dn.add(Z.kid(425)); kd.key(0, y=M.seat_y(kd), dir=-1)
    eat_dn = P('sit', lean=8, head=14 if warm else 22, sa=55, ea=40, sb=62, eb=40)
    eat_up = P('sit', lean=4, head=4 if warm else 12, sa=55, ea=40, sb=40, eb=128)
    kd.key(0, pose=eat_dn)
    for t0 in ((0.3, 1.4) if warm else (0.6, 2.4)):
        kd.key(t0, pose=eat_dn).key(t0 + 0.35, pose=eat_up).key(t0 + 0.75, pose=eat_up).key(t0 + 1.05, pose=eat_dn)
    p = dn.add(Z.partner(205)); p.key(0, dir=1, pose=MUG)
    K.held(dn, p, K.mug(0.5, steam=warm), hand='a', t1=mug_until)
    return p, kd


def build():
    sc = S.Scene(D)
    # ------------------------------------------------------------------------------------------------ LEFT (balanced)
    HL = Z.house(sc.L, 'L', sky=M.SKY_DAWN, sun=0.25, hour=7.0)
    K.rooms(HL, 0, 1.0)
    K.windows(HL, 0, sun=0.22); K.windows(HL, D, sun=0.5)
    HL.clock.key(0, hour=7.0).key(D, hour=7.08, e='linear')
    HL.props['laptop'].key(0, open_=0.0, glow=0.0)                          # work waits until later
    up = HL.up
    b = up.add(Z.balanced(290))
    K.shadow_keys(b, (0, 0), (1.8, 1))                                       # no floor shadow while on the bed
    b.key(0, pose=LIE, rot=-90.0, dir=1).key(0.25, pose=LIE, rot=-90.0)
    b.key(0.9, pose=SIT_WAKE, rot=0.0)                                       # sits up, legs swing over the bed end
    K.pin(b, 0, 0.9, 'hip', K.lerp2((292, 1381), (290, 1385), 0.25, 0.9))
    b.key(1.3, pose=SIT_WAKE).key(1.55, pose=SIT_UP)                          # a breath, then he lifts his head
    K.pin(b, 0.9, 1.55, 'hip', (290, 1385))
    b.key(1.72, pose=SIT_PUSH).key(1.97, pose=P('tall'))                      # leans forward, pushes up to standing
    K.pin(b, 1.55, 1.97, 'fr', K.lerp2((389, 1487), (389, 1500), 1.55, 1.97))
    xs = b.T['x'].at(1.97)
    b.key(1.97, x=xs, y=1500.0)
    b.key(2.27, pose=STRETCH).key(2.62, pose=P('stretch', lean=-9, head=-20, sb=146, eb=-14, sa=-142, ea=14, hl=-4, hr=4))   # slow stretch, held
    b.key(2.88, pose=P('tall'))
    K.walk(b, 2.9, D, 585, period=0.3)
    p, kd = kitchen(HL, True, mug_until=2.08); dn_l = HL.down
    p.key(0.35, pose=MUG).key(0.7, pose=SIP).key(1.05, pose=SIP).key(1.35, pose=MUG)       # a sip
    K.walk(p, 1.4, 1.78, 240, period=0.38, end=MUG, arms=dict(sa=52, ea=96))
    PUT = P('stand', sa=30, ea=10, sb=6, eb=8, lean=14, head=18)
    p.key(1.82, pose=MUG).key(2.08, pose=PUT)                                               # sets the mug on the table
    mx = p.hand(2.08, 'a')[0]
    K.table_cup(dn_l, mx, s=0.5, steam=True, t0=2.08)
    p.key(2.18, pose=PUT)
    K.walk(p, 2.2, 2.5, 285, period=0.3, end=P('stand', sa=6, ea=10, sb=20, eb=20, lean=4, head=10))
    PAT = P('stand', sa=6, ea=10, sb=60, eb=40, lean=8, head=16)
    p.key(2.78, pose=PAT).key(3.45, pose=PAT).key(3.75, pose=P('stand', sa=6, ea=10, sb=56, eb=46, lean=6, head=12))   # hand on the kid's head
    kd.key(2.6, pose=P('sit', lean=4, head=12, sa=55, ea=40, sb=62, eb=40)).key(2.85, pose=P('sit', lean=0, head=-14, sa=55, ea=40, sb=62, eb=40))
    kd.key(3.75, pose=P('sit', lean=0, head=-12, sa=55, ea=40, sb=62, eb=40))

    # ------------------------------------------------------------------------------------------------ RIGHT (one-track)
    dv = Z.dim(1)
    HR = Z.house(sc.R, 'R', sky=M.SKY_DAWN, sun=0.25, hour=7.0, light=dict(bedroom=dv, kitchen=dv, living=dv), cups=1)
    K.rooms(HR, 0, dict(bedroom=dv, office=1.0, kitchen=dv, living=dv))
    K.windows(HR, 0, sun=0.22); K.windows(HR, D, sun=0.5)
    HR.clock.key(0, hour=7.0).key(D, hour=7.08, e='linear')
    g = HR.up.add(Z.grinder(585))
    g.key(0, y=M.seat_y(g), dir=1, pose=TYPE)
    K.typing(g, 0, 1.9, TYPE)
    g.key(2.25, pose=P('sit', sb=76, eb=36, sa=68, ea=40, head=22, lean=18))                 # leans in to the screen
    K.typing(g, 2.25, D, P('sit', sb=76, eb=36, sa=68, ea=40, head=22, lean=18), seed=1)
    p2, kd2 = kitchen(HR, False)
    K.table_cup(HR.down, 352, s=0.5, steam=False)                                           # his cup, untouched
    p2.key(0.4, pose=MUG).key(0.75, pose=SIP).key(1.1, pose=SIP).key(1.4, pose=MUG)
    p2.key(1.75, pose=P('stand', sa=52, ea=96, sb=6, eb=8, head=-34, lean=-4))               # looks up toward his office
    p2.key(2.6, pose=P('stand', sa=52, ea=96, sb=6, eb=8, head=-34, lean=-4))
    p2.key(3.1, pose=P('stand', sa=50, ea=92, sb=4, eb=6, head=22, lean=6))                  # ...and lets it go
    return sc
