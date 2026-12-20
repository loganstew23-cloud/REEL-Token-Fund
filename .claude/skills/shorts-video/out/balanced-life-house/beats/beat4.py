"""Beat 4 (11.25 s), 20:00 night.
LEFT: he opens the front door; warm porch light; 2 friends stand outside. He steps back to let them in: a firm handshake
with the first, a one-arm hug with the second; then the three of them sit down together on the couch. The partner waves
hello from the kitchen, where the kid draws at the table.
RIGHT: the kid opens the front door to the same 2 friends, then turns and points up at the office ceiling. Upstairs the
partner knocks on his door again. He keeps typing. Nothing. She rests her hand and forehead on the door. The kid lowers
their head; the friends nod, turn and walk off into the dark; the kid shuts the door and stands there."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sets as Z
import kit_q2 as K
S, M, HS = Z.S, Z.M, Z.HS
P = K.P
KNOB_Y = S.FLOOR - 0.48 * K.FRONT_H
def knob_x(op): return min(840, K.FRONT_X0 + K.FRONT_W * (1 - 0.88 * op) - 20)   # the house wall hides the door's far edge (x > 848)

def left(sc):
    H = Z.house(sc.L, 'L', sky=M.SKY_NIGHT, moon=1.0, hour=20.0)
    H.props['laptop'].key(0, open_=0.0, glow=0.0)
    dn = H.down
    fr = H.front
    fr.key(0, open_=0.0, light=0.0).key(0.2, open_=0.0, light=0.0).key(0.72, open_=1.0, light=1.0)

    # friends outside the door (seen only through the opening until they step in); the doorway is narrow, so the
    # second friend waits just behind the first
    f1 = Z.friend(820, h=450); f2 = Z.friend(842, h=430)
    gap = K.door_gap(fr)
    dn.add(K.Clip(f2, lambda t: gap(t) if t < 1.75 else None), z=2)
    dn.add(K.Clip(f1, lambda t: gap(t) if t < 0.95 else None), z=3)

    # him: opens the door, steps back out of the doorway, handshake, one-arm hug, sits
    b = Z.balanced(772); dn.add(b, z=4)
    st = P('stand', lean=3)
    k0 = K.reach(b, st, 772, S.FLOOR, (knob_x(0), KNOB_Y))
    b.key(0, dir=1, x=772, pose=k0).key(0.2, x=772, pose=k0)
    b.key(0.45, x=762, pose=K.reach(b, st, 762, S.FLOOR, (knob_x(0.55), KNOB_Y)))
    b.key(0.7, x=736, pose=K.reach(b, st, 736, S.FLOOR, (knob_x(1.0), KNOB_Y)))
    stepb = dict(lean=2, kl=8, kr=6, sa=-6, ea=10, sb=8, eb=10)
    b.key(0.9, x=690, pose=P('walk_b', hl=-14, hr=12, **stepb))          # two calm steps back, still facing them
    b.key(1.1, x=625, pose=P('walk_a', hl=-12, hr=14, **stepb))
    b.key(1.25, x=600, pose=P('stand', lean=3))
    HS_Y, HS_X = 1292, 656
    shake = lambda f, x, dy, d: K.reach(f, P('stand', lean=6, head=6), x, S.FLOOR, (HS_X, HS_Y + dy), d=d)
    b.key(1.42, pose=shake(b, 600, 0, 1))

    # friend 1: small wave from outside, steps in, handshake
    w1 = P('stand', sb=118, eb=-15, head=-4)
    f1.key(0, dir=-1, pose=P('stand')).key(0.55, pose=P('stand')).key(0.75, pose=w1).key(0.95, pose=dict(w1, eb=-5))
    K.walk(f1, 0.95, 1.32, 712, step=0.185, amp=0.6)
    f1.key(1.42, pose=shake(f1, 712, 0, -1))
    for i, dy in enumerate((-12, 8, -6, 0)):                                   # 2 firm pumps
        t = 1.54 + i * 0.11
        b.key(t, pose=shake(b, 600, dy, 1)); f1.key(t, pose=shake(f1, 712, dy, -1))
    b.key(1.95, pose=P('stand', lean=2, head=2))
    # friend 1 sits down at the far end of the couch
    s1, _ = K.sit_fit(f1, HS.COUCH_TOP, lift_at=None)
    sit1 = K.reach(f1, K.reach(f1, dict(s1, lean=-6, head=2), 726, S.FLOOR, (690, 1374), 'a', d=-1), 726, S.FLOOR, (672, 1368), 'b', d=-1)
    f1.key(1.95, x=712, pose=P('stand', head=2)).key(2.12, x=726, pose=P('stand', lean=-2, head=0, hl=-4, hr=4)).key(2.4, pose=sit1)
    f1.key(3.1, pose=dict(sit1, head=6)).key(3.75, pose=dict(sit1, head=4))

    # friend 2: waits in the doorway, then steps in for a one-arm hug
    f2.key(0, dir=-1, pose=P('stand', head=2)).key(1.75, pose=P('stand', head=2))
    K.walk(f2, 1.75, 2.18, 656, step=0.215, amp=0.6)
    b.key(1.98, x=600, pose=P('stand', lean=2)).key(2.18, x=564, pose=P('walk_a', lean=3, hl=-8, hr=8, kl=4, kr=4, sa=0, sb=0))
    hug_f2 = K.reach(f2, P("stand", lean=3, head=10), 656, S.FLOOR, (552, 1186), d=-1)
    hug_dad = K.reach(b, P("stand", lean=3, head=10), 564, S.FLOOR, (668, 1180))
    f2.key(2.27, pose=hug_f2).key(2.43, pose=dict(hug_f2, eb=hug_f2['eb'] + 18)).key(2.58, pose=hug_f2).key(2.7, pose=P('stand', lean=2))
    b.key(2.27, pose=hug_dad).key(2.43, pose=dict(hug_dad, eb=hug_dad['eb'] + 18)).key(2.58, pose=hug_dad).key(2.7, pose=P('stand', lean=2))

    # then he and friend 2 sit down next to friend 1: the three of them side by side
    K.walk(b, 2.7, 3.0, 506, step=0.3, amp=0.5)
    sb_, _ = K.sit_fit(b, HS.COUCH_TOP, lift_at=None)
    sitb = K.reach(b, K.reach(b, dict(sb_, lean=-6, head=-2), 506, S.FLOOR, (468, 1372), 'a', d=-1), 506, S.FLOOR, (452, 1366), 'b', d=-1)   # hands on his knees
    b.key(3.3, pose=sitb).key(3.75, pose=dict(sitb, head=-5))
    K.walk(f2, 2.7, 3.0, 617, step=0.3, amp=0.5)
    s2, _ = K.sit_fit(f2, HS.COUCH_TOP, lift_at=None)
    sit2 = K.reach(f2, K.reach(f2, dict(s2, lean=-6, head=2), 617, S.FLOOR, (582, 1374), 'a', d=-1), 617, S.FLOOR, (566, 1368), 'b', d=-1)
    f2.key(3.32, pose=sit2).key(3.75, pose=dict(sit2, head=2))

    # kitchen: the kid draws at the table, the partner waves hello
    k = dn.add(Z.kid(270), z=0); kp, ky = K.sit_fit(k)
    d0 = K.reach(k, dict(kp, sa=20, ea=40, head=22, lean=12), 270, ky, (340, M.TABLE_TOP - 4))
    d1 = K.reach(k, dict(kp, sa=20, ea=40, head=22, lean=12), 270, ky, (356, M.TABLE_TOP - 8))
    k.key(0, y=ky, dir=1, pose=d0)
    for i in range(1, 4): k.key(0.3 * i, pose=d1 if i % 2 else d0)
    k.key(1.2, pose=dict(d0, head=2, lean=4)).key(2.0, pose=dict(d0, head=0, lean=4)).key(2.4, pose=d0)   # looks up at the guests
    for i in range(9, 13): k.key(0.3 * i - 0.1, pose=d1 if i % 2 else d0)
    p = dn.add(Z.partner(360), z=1)
    p0 = P('stand', head=8, sa=30, ea=60, sb=40, eb=60)
    pw = P('stand', sb=112, eb=-20, head=-2)
    p.key(0, dir=1, pose=p0).key(1.0, pose=p0)
    p.key(1.25, pose=pw).key(1.5, pose=dict(pw, eb=-2)).key(1.75, pose=pw).key(2.15, pose=P('stand', head=2))
    p.key(3.75, pose=P('stand', head=4))
    return H

def right(sc):
    d = Z.dim(4)
    H = Z.house(sc.R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=20.0, light=dict(bedroom=d, kitchen=d, living=d), cups=3)
    up, dn = H.up, H.down
    fr = H.front

    # him: typing, never stops, never turns
    g = up.add(Z.grinder(585)); gp, gy = K.sit_fit(g)
    g.key(0, y=gy, dir=1)
    T0 = dict(gp, sb=72, eb=40, sa=64, ea=44, head=18, lean=15)
    K.typing(g, 0.0, Z.DUR, lambda t: T0)

    # kid opens the door to the friends
    k = Z.kid(722); dn.add(k, z=4)
    K.walk(k, 0.0, 0.38, 790, step=0.19, amp=0.7)
    kr = P('stand', lean=4)
    k.key(0.5, pose=K.reach(k, kr, 790, S.FLOOR, (knob_x(0), KNOB_Y)))
    fr.key(0, open_=0.0, light=0.0).key(0.5, open_=0.0, light=0.0).key(0.95, open_=1.0, light=0.45)
    k.key(0.72, pose=K.reach(k, kr, 790, S.FLOOR, (knob_x(0.45), KNOB_Y))).key(0.72, x=790)
    k.key(0.95, x=768, pose=K.reach(k, kr, 768, S.FLOOR, (knob_x(1.0), KNOB_Y)))
    k.key(1.12, x=742, pose=P('stand', head=-4))
    pt = P('stand', sb=158, eb=-6, head=-26, lean=-6)                          # points up at the ceiling: "he's up there"
    k.key(1.3, pose=pt).key(1.8, pose=dict(pt, head=-28))
    k.key(2.05, pose=P('stand', head=10)).key(2.35, pose=P('sad', head=22, lean=6)).key(2.9, pose=P('sad', head=24, lean=6))

    f1 = Z.friend(806, h=450); f2 = Z.friend(830, h=430)
    gap = K.door_gap(fr)
    dn.add(K.Clip(f2, gap), z=2); dn.add(K.Clip(f1, gap), z=3)
    w1 = P('stand', sb=112, eb=-12, head=-2)
    f1.key(0, dir=-1, pose=P('stand')).key(0.85, pose=P('stand')).key(1.05, pose=w1).key(1.3, pose=P('stand', head=-14))
    f1.key(1.9, pose=P('stand', head=-14)).key(2.2, pose=P('stand', head=16)).key(2.45, pose=P('stand', head=6))   # slow nod
    f2.key(0, dir=-1, pose=P('stand', head=2)).key(1.2, pose=P('stand', head=2)).key(1.45, pose=P('stand', head=-12))
    f2.key(2.1, pose=P('stand', head=-12)).key(2.4, pose=P('stand', head=10))
    for f, t0 in ((f2, 2.5), (f1, 2.62)):                                     # turn and walk off into the dark
        x0 = f.T['x'].at(t0)
        f.key(t0, s=1.0, alpha=1.0, x=x0)
        K.walk(f, t0, t0 + 0.6, x0 + 14, step=0.2, amp=0.6)
        f.key(t0 + 0.6, s=0.84, alpha=0.0)
        f.key(0, s=1.0, alpha=1.0)

    # kid shuts the door, stays there head down
    k.key(3.05, x=742, pose=P('sad', head=24, lean=6))
    k.key(3.28, x=782, pose=K.reach(k, kr, 782, S.FLOOR, (knob_x(0.7), KNOB_Y)))
    fr.key(3.15, open_=1.0, light=0.45).key(3.5, open_=0.0, light=0.0)
    k.key(3.5, pose=K.reach(k, P('stand', lean=6, head=16), 790, S.FLOOR, (knob_x(0), KNOB_Y)))
    k.key(3.75, pose=K.reach(k, P('stand', lean=6, head=22), 790, S.FLOOR, (knob_x(0) - 6, KNOB_Y + 20)))

    # partner upstairs knocks again; nothing; hand and forehead come to rest on the door
    w = up.add(Z.partner(252))
    ready = K.reach(w, P('stand', sa=-4, ea=8, head=0, lean=2), 252, S.FLOOR, (352, 1160), elbow=(20, 150))
    hit = K.reach(w, P('stand', sa=-4, ea=8, head=0, lean=3), 252, S.FLOOR, (369, 1168), elbow=(20, 150))
    w.key(0, dir=1, pose=P('stand', head=6)).key(0.95, pose=P('stand', head=4)).key(1.15, pose=ready)
    K.knock(w, 1.18, 1.85, ready, hit)
    H.door.key(0, knock=0.0).key(1.17, knock=0.0).key(1.23, knock=1.0).key(1.8, knock=1.0).key(1.95, knock=0.0)
    palm = K.reach(w, P('stand', sa=-4, ea=8, head=10, lean=5), 252, S.FLOOR, (370, 1185), elbow=(20, 150))
    w.key(2.05, pose=palm).key(2.4, pose=dict(palm, head=12))
    rest = K.reach(w, P('stand', lean=5, head=20, sa=-2, ea=8), 300, S.FLOOR, (371, 1236))   # leans in: palm low on the door, forehead against it
    w.key(2.4, x=252).key(2.95, x=300, pose=rest).key(3.75, pose=dict(rest, head=23))
    return H

def build():
    sc = S.Scene(Z.DUR)
    left(sc); right(sc)
    return sc
