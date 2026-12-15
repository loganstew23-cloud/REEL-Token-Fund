"""Beat 4 (11.25-15.00 s): FRIENDS, 20:00, night.
LEFT  (balanced): the door opens, a friend is there; he goes to meet him: a handshake that turns into a half-hug with a
                  pat on the back. A second friend comes in and pulls the door shut. The three stand together, gently laughing.
RIGHT (one-track): his door opens behind him, warm hallway light; a friend beckons him. Without turning round he raises
                  one hand over his shoulder: not now. The friend's hand drops; he lingers, then leaves. The door closes,
                  the warm light goes, he keeps typing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q2 as K
S, M = Z.S, Z.M
D = Z.DUR

def night(P, side, light, room=None):
    Z.home(P, side, sky=M.SKY_NIGHT, moon=1.0, hour=20.0, light=light, room=room)
    Z.find(P, M.clock).key(0, hour=20.0).key(D, hour=20.25, e='linear')

def laugh(fig, t0, t1, base, period=0.34, k0=0):
    """Gentle laugh: the head tips back a little and the shoulders lift, softly, a few times (no hops)."""
    name, d = base; n = max(1, int((t1 - t0) / period))
    for i in range(n + 1):
        up = (i + k0) % 2 == 1
        fig.key(t0 + (t1 - t0) * i / n, pose=(name, dict(d, head=d.get('head', 0) - (10 if up else 0), lean=d.get('lean', 0) - (4 if up else 0))))

def build():
    sc = S.Scene(D)
    # ================================================================ LEFT: friends at the door
    L = sc.L; night(L, 'L', 1.15)
    DX = 445                                                                       # door on the right wall
    dr = L.add(S.Prop(K.tall_door, x=DX, open_=0.0, hinge='L', inside='#0d1322'), z=-8)
    dr.key(0, open_=0.0).key(0.1, open_=0.0).key(0.6, open_=1.0, e='out')
    dr.key(2.2, open_=1.0).key(2.85, open_=0.0, e='inout')                          # friend 2 pulls it shut behind him
    in_door = lambda t: K.door_open_rect(DX, dr.T['open_'].at(t), 'L')

    b = Z.balanced(30); f1 = Z.friend(430, h=528); f2 = Z.friend(600, h=500)
    stand = ('stand', dict(head=-4))
    # friend 1: in the doorway as it opens, raises a hand hello, comes in
    f1.key(0, x=430, dir=-1, pose=('tall', dict(head=-6)))
    f1.key(0.55, pose=('tall', dict(head=-6)))
    K.calm_walk(f1, 0.62, 1.05, 372, steps=1)
    # balanced: goes to meet him
    b.key(0, x=30, dir=1, pose=stand)
    K.calm_walk(b, 0.3, 1.05, 128, steps=2, end=stand)
    # handshake (IK: both front hands meet in the middle), two calm shakes
    BX, FX = 128, 372; mid = ((BX + FX) / 2, 1236)
    def shake(dy, bx=BX, fx=FX, m=mid, lb=4, lf=4, hb=4, hf=6):
        pb = K.reach(b, bx, S.FLOOR, ('stand', dict(lean=lb, head=hb)), (m[0] - 4, m[1] + dy), 'b')
        pf = K.reach(f1, fx, S.FLOOR, ('stand', dict(lean=lf, head=hf)), (m[0] + 4, m[1] + dy), 'b', -1)
        return pb, pf
    for t, dy in ((1.15, 0), (1.3, 12), (1.45, -6), (1.6, 8), (1.75, 0)):
        pb, pf = shake(dy); b.key(t, pose=pb); f1.key(t, pose=pf)
    # ...pulled into a half-hug: they step in, hands still clasped between them, a pat on the back
    HB, HF = 172, 312; hm = ((HB + HF) / 2, 1262)
    def hug(pat):
        pb, pf = shake(0, HB, HF, hm, 3, 3, -6, -6)
        fsh = S.Fig(HF, h=f1.h); fsh.key(0, x=HF, dir=-1, pose=pf); s1 = fsh.world(0, fsh.joints(0)['sh'])
        bsh = S.Fig(HB, h=b.h); bsh.key(0, x=HB, dir=1, pose=pb); s0 = bsh.world(0, bsh.joints(0)['sh'])
        pb = K.reach(b, HB, S.FLOOR, pb, (s1[0] + 22, s1[1] + 40 + pat), 'a')            # his arm round the friend's back
        pf = K.reach(f1, HF, S.FLOOR, pf, (s0[0] - 22, s0[1] + 40 + pat), 'a', -1)
        return pb, pf
    b.key(1.75, x=BX).key(2.1, x=HB); f1.key(1.75, x=FX).key(2.1, x=HF)
    for t, pat in ((2.1, 0), (2.25, -14), (2.4, 0), (2.55, -14), (2.75, 0)):
        pb, pf = hug(pat); b.key(t, pose=pb); f1.key(t, pose=pf)
    # ...and they ease apart, his hand left on the friend's shoulder; the three laugh together, softly
    EB, EF = 168, 310
    b.key(2.75, x=HB).key(3.1, x=EB); f1.key(2.75, x=HF).key(3.1, x=EF)
    fsh = S.Fig(EF, h=f1.h); fsh.key(0, x=EF, dir=-1, pose=('stand', dict(head=-4))); s1 = fsh.world(0, fsh.joints(0)['sh'])
    bend = K.reach(b, EB, S.FLOOR, ('stand', dict(head=-4)), (s1[0] - 14, s1[1] + 6), 'b')
    b.key(3.1, pose=bend); f1.key(3.1, pose=('stand', dict(head=-4, sa=-8, ea=12, sb=10, eb=14)))
    laugh(b, 3.1, D, bend); laugh(f1, 3.1, D, ('stand', dict(head=-4, sa=-8, ea=12, sb=10, eb=14)), k0=1)

    # friend 2: arrives from outside into the doorway, steps in, pulls the door shut behind him, joins in
    f2.key(0, x=600, dir=-1, pose='stand')
    K.calm_walk(f2, 1.0, 1.75, 474, steps=2, end=('stand', dict(head=-4)))
    K.calm_walk(f2, 1.95, 2.3, 446, steps=1, end=('stand', dict(head=-4)))           # steps in...
    pull = ('stand', dict(head=-2, sa=-62, ea=-24, sb=10, eb=10))                   # ...reaches back and pulls the door to
    f2.key(2.5, pose=pull).key(2.7, pose=pull)
    f2.key(3.0, pose=('stand', dict(head=-6, sb=8, eb=12)))
    laugh(f2, 3.1, D, ('stand', dict(head=-6, sb=8, eb=12)), period=0.4)

    L.add(K.Clipped(f2, in_door, 1.75), z=-1)
    L.add(K.Clipped(f1, in_door, 0.62), z=0)
    L.add(b, z=1)

    # ================================================================ RIGHT: not now
    R = sc.R; night(R, 'R', 0.25, K.room_mix(Z.ROOM, Z.ROOM_DIM, 0.5))
    RX = 88                                                                         # his door: behind him, on the left
    rd = R.add(S.Prop(K.tall_door, x=RX, open_=0.0, hinge='L', inside='#3a2c1c', spill=1.0), z=-8.5)
    rd.key(0, open_=0.0).key(0.25, open_=0.0).key(0.75, open_=1.0, e='out')
    rd.key(3.15, open_=1.0).key(3.6, open_=0.0, e='inout')
    R.add(S.Fn(lambda c, t: K.door_spill(c, RX, rd.T['open_'].at(t), 'L', 1.0)), z=-8)
    R.add(S.Prop(M.coffee_cups, x=302, n=4), z=-7)                                  # 4 cups now
    Z.workdesk(R, glow=1.0, cups=0)
    R.add(S.Prop(K.phone_flat, x=446, flip=1.0, glow=0.0), z=-4)                     # the phone still face down
    in_rdoor = lambda t: (K.door_open_rect(RX, rd.T['open_'].at(t), 'L')[0], 0, 600, 2000)   # hidden only behind the door panel / left jamb

    fr = Z.friend(RX - 4, h=520)
    fr.key(0, x=RX - 4, dir=1, pose=('stand', dict(head=-2)))
    fr.key(0.65, pose=('stand', dict(head=-2)))
    bk_a = dict(head=4, lean=4, sb=30, eb=100, sa=-6, ea=10)                        # beckoning with the forearm: come on
    bk_b = dict(head=4, lean=4, sb=28, eb=150, sa=-6, ea=10)
    fr.key(0.9, pose=('stand', bk_a)).key(1.08, pose=('stand', bk_b)).key(1.26, pose=('stand', bk_a)).key(1.44, pose=('stand', bk_b))
    fr.key(1.62, pose=('stand', dict(head=0, lean=6, sb=16, eb=20)))               # waits, hopeful
    fr.key(1.95, pose=('stand', dict(head=0, lean=6, sb=16, eb=20)))
    fr.key(2.45, pose=('stand', dict(head=16, lean=5, sb=6, eb=10)))                 # sees the hand; his head drops; he lingers
    fr.key(2.75, pose=('stand', dict(head=18, lean=6, sb=4, eb=10)))
    fr.key(2.8, dir=-1)
    K.calm_walk(fr, 2.85, 3.45, RX - 140, steps=2)                                 # and goes
    R.add(K.Clipped(fr, in_rdoor, 99), z=-7.5)

    g = R.add(Z.grinder(186)); yg = min(S.FLOOR, M.seat_y(g))
    def on_keys(lean, head, a_to=None):
        q = K.reach(g, 186, yg, ('sit', dict(lean=lean, head=head)), (350, M.DESK_TOP - 12), 'b')
        return K.reach(g, 186, yg, q, a_to or (336, M.DESK_TOP - 10), 'a')
    typing = on_keys(14, 16)
    g.key(0, x=186, y=yg, dir=1, pose=typing)
    K.type_keys(g, 0.0, 1.6, typing)
    up = on_keys(12, 14); up = (up[0], dict(up[1], sa=-164, ea=-19))               # hand up over his shoulder: not now
    g.key(1.6, pose=typing).key(1.9, pose=up)
    for t in (2.05, 2.25, 2.45):                                                       # the other hand keeps typing
        g.key(t, pose=(up[0], dict(up[1], eb=up[1]['eb'] + (5 if t == 2.25 else -2))))
    g.key(2.7, pose=on_keys(14, 16))
    K.type_keys(g, 2.75, D, typing)
    return sc
