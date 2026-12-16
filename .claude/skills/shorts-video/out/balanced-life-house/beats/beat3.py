"""Beat 3 (7.50 s), 18:30 dusk.
LEFT: family dinner in the warm kitchen. The kid sits on his lap; mid-meal the kid leans back into his chest, he wraps an
arm around them and bows his head to them; the partner stops eating and watches; a small heart rises (family meter up).
RIGHT: the partner knocks on his shut office door. He keeps typing, never turns. She rests her palm on the door, waits,
lowers her hand, bows her head and walks slowly away. Downstairs the kid sits alone at the table next to an untouched
plate; at the knocks the kid looks up at the ceiling, then lowers their head again."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sets as Z
import kit_q2 as K
S, M, HS = Z.S, Z.M, Z.HS
P = K.P

def left(sc):
    H = Z.house(sc.L, 'L', sky=K.DUSK, sun=0.12, hour=18.5)
    H.props['laptop'].key(0, open_=0.0, glow=0.0)                       # work is done for the day: laptop shut
    dn = H.down
    K.find(dn, M.chair, 270).key(0, x=230)                              # his chair a little back: room for the kid on his lap
    dn.add(S.Prop(M.plate, x=350, food=0.7), z=-4); dn.add(S.Prop(M.plate, x=410, food=0.6), z=-4)
    TT = M.TABLE_TOP

    # him: seated, feet on the floor; back arm rests on his knee, front arm around the kid on his lap
    BX = 222
    b = dn.add(Z.balanced(BX)); base, y = K.sit_fit(b)
    sit0 = dict(base, lean=-3, head=10)
    sit0 = K.reach(b, sit0, BX, y, (BX + 92, 1392), 'a')                 # hand on his knee
    sit = K.reach(b, sit0, BX, y, (BX + 70, 1352), 'b')                  # arm loosely round the kid's waist
    hold = K.reach(b, dict(sit0, head=30, lean=1), BX, y, (BX + 92, 1322), 'b')   # draws them in, head bowed to them
    b.key(0, y=y, dir=1, pose=sit).key(0.8, pose=dict(sit, head=13)).key(1.5, pose=dict(sit, head=10))
    b.key(2.05, pose=hold).key(2.9, pose=dict(hold, head=33)).key(3.75, pose=dict(hold, head=31))

    # kid on his lap (hips on his thigh), eating, then leans back against his chest
    KX = 300
    k = dn.add(Z.kid(KX), z=1)
    kp, ky = K.sit_fit(k, seat=1388)
    kp = dict(kp, sa=18, ea=40)
    eat = K.reach(k, dict(kp, head=12, lean=6), KX, ky, (346, TT - 8), 'b')
    bite = K.reach(k, dict(kp, head=4, lean=4), KX, ky, (KX + 24, 1262), 'b', elbow=(60, 160))
    k.key(0, y=ky, dir=1, pose=eat).key(0.5, pose=bite).key(0.95, pose=eat)
    lean = dict(kp, sb=12, eb=95, sa=6, ea=90, lean=-3, head=-13)   # hands fold over his arm
    k.key(1.45, pose=eat).key(1.95, pose=lean).key(2.9, pose=dict(lean, head=-19)).key(3.75, pose=dict(lean, head=-17))

    # partner across the table: eating, then stops and watches them warmly
    PX = 462
    p = dn.add(Z.partner(PX)); pp, py = K.sit_fit(p)
    pp = K.reach(p, dict(pp, lean=4), PX, py, (424, 1356), 'a', d=-1)       # back hand resting in her lap
    pe = K.reach(p, dict(pp, head=12, lean=6), PX, py, (412, TT - 8), 'b', d=-1)
    pm = K.reach(p, dict(pp, head=4, lean=4), PX, py, (PX - 28, 1178), 'b', elbow=(60, 160), d=-1)
    p.key(0, y=py, dir=-1, pose=pe).key(0.45, pose=pm).key(0.95, pose=pe).key(1.6, pose=pe)
    watch = K.reach(p, dict(pp, head=18, lean=2), PX, py, (420, TT - 6), 'b', d=-1)   # hand rests by the plate
    p.key(2.15, pose=watch).key(3.75, pose=dict(watch, head=21))

    K.heart_up(dn, 292, 1150, 2.05, rise=120, dur=1.5, s=1.0)
    return H

def right(sc):
    d = Z.dim(3)
    H = Z.house(sc.R, 'R', sky=K.DUSK, sun=0.12, hour=18.5, light=dict(bedroom=d, kitchen=d, living=d), cups=2)
    up, dn = H.up, H.down

    # him: typing, never turns; when the knocks stop he leans a little closer to the screen
    g = up.add(Z.grinder(585)); gp, gy = K.sit_fit(g)
    g.key(0, y=gy, dir=1)
    T0 = dict(gp, sb=72, eb=40, sa=64, ea=44, head=16, lean=12)
    K.typing(g, 0.0, Z.DUR, lambda t: dict(T0, lean=12 + 4 * S.ease((t - 1.3) / 0.8), head=16 + 3 * S.ease((t - 1.3) / 0.8)))

    # partner at his door (bedroom side): knock, palm on the door, wait, hand down, head down, walk away
    w = up.add(Z.partner(252))
    calm = P('stand', head=2)
    ready = K.reach(w, P('stand', sa=-4, ea=8, head=0, lean=2), 252, S.FLOOR, (352, 1160), elbow=(20, 150))          # fist up near the door
    hit = K.reach(w, P('stand', sa=-4, ea=8, head=0, lean=3), 252, S.FLOOR, (369, 1168), elbow=(20, 150))            # knuckles on the door
    w.key(0, dir=1, pose=calm).key(0.12, pose=calm).key(0.42, pose=ready)
    K.knock(w, 0.45, 1.35, ready, hit)
    H.door.key(0, knock=0.0).key(0.44, knock=0.0).key(0.5, knock=1.0).key(1.3, knock=1.0).key(1.45, knock=0.0)
    palm = K.reach(w, P('stand', sa=-4, ea=8, head=10, lean=5), 252, S.FLOOR, (370, 1185), elbow=(20, 150))         # palm flat on the door, listening
    w.key(1.65, pose=palm).key(2.05, pose=dict(palm, head=12))
    down = P('sad', head=20, lean=8)
    w.key(2.55, pose=down, e='inout').key(2.85, pose=dict(down, head=24))
    w.key(2.85, x=252)
    K.walk(w, 2.9, 3.6, 150, step=0.35, amp=0.55, tw=dict(head=20, lean=9, sa=-6, ea=6, sb=6, eb=6), end=dict(down, head=26))
    w.key(3.75, pose=dict(down, head=27))

    # kid alone at the kitchen table, chin on hand, an untouched plate across from them
    dn.add(S.Prop(M.plate, x=338, food=0.5), z=-4); dn.add(S.Prop(M.plate, x=405, food=1.0), z=-4)
    KX = 268
    k = dn.add(Z.kid(KX)); kp, ky = K.sit_fit(k)
    kp = dict(kp, sa=40, ea=60)
    c0 = dict(kp, head=14, lean=8, sa=20, ea=35)
    f = S.Fig(KX, ky, h=k.h); f.key(0, lift=k.T['lift'].at(0), pose=c0); hx, hy = f.world(0, f.joints(0)['head'])
    chin = K.reach(k, c0, KX, ky, (hx + 12, hy + 32), 'b', elbow=(70, 170))          # chin resting on a hand
    poke = K.reach(k, dict(kp, head=20, lean=10), KX, ky, (330, M.TABLE_TOP - 6), 'b')  # pushes the food around
    look = K.reach(k, dict(kp, head=-26, lean=-9), KX, ky, (318, M.TABLE_TOP - 4), 'b') # looks up at the ceiling (the knocks)
    k.key(0, y=ky, dir=1, pose=poke).key(0.25, pose=dict(poke, head=22)).key(0.55, pose=poke)
    k.key(0.95, pose=look).key(1.9, pose=dict(look, head=-28))
    k.key(2.45, pose=chin).key(3.75, pose=dict(chin, head=17))
    return H

def build():
    sc = S.Scene(Z.DUR)
    left(sc); right(sc)
    return sc
