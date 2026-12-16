"""Beat 3 (7.50-11.25 s): FAMILY, 18:30, dusk.
LEFT  (balanced): holds two plates, bends and sets them on the dinner table, sits down with his partner and kid; the kid
                  leans into him and his arm goes round the kid; one small heart rises. Warm lamp over the table.
RIGHT (one-track): still at the desk. The phone at the end of the desk buzzes with a heart (family). He stops, looks at
                  it, holds... reaches over, turns it face down and goes back to typing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q2 as K
S, M = Z.S, Z.M
D = Z.DUR
TT = M.TABLE_TOP

def dusk(P, side, light, room=None):
    Z.home(P, side, sky=M.SKY_DAWN, sun=0.0, hour=18.5, light=light, room=room)
    Z.find(P, M.window).key(0, sun=0.30).key(D, sun=0.16, e='linear')           # the sun sinks to the sill
    Z.find(P, M.clock).key(0, hour=18.5).key(D, hour=18.75, e='linear')

def no_shadow(fig, y, t=0):
    """Feet that hang above the floor (a kid on a chair) get no floor shadow: raise y and lift by the same amount."""
    fig.key(t, y=y + 420, lift=420)

def build():
    sc = S.Scene(D)
    # ================================================================ LEFT: dinner together
    L = sc.L; dusk(L, 'L', 1.05)
    Z.find(L, M.lamp).T['x'].set(0, 300); Z.find(L, M.floor_glow).T['x'].set(0, 300)   # the lamp hangs over the table
    L.add(S.Prop(M.glow, x=290, y=1200, r=380, color=M.WARM, k=0.5), z=-8).key(0, k=0.5).key(2.3, k=0.5).key(3.2, k=0.85)
    L.add(S.Prop(M.table, x=300, w=340), z=-3)
    L.add(S.Prop(M.chair, x=92, back=-1), z=-7)
    L.add(S.Prop(M.chair, x=478, back=1), z=-7)
    L.add(S.Prop(M.chair, x=284, back=1), z=-7)
    L.add(S.Prop(M.plate, x=404, food=1.0), z=-2)                                 # the partner's plate is already there

    # partner: seated at the far end, forearms resting on the table, watching him come in
    p = L.add(Z.partner(474)); yp = min(S.FLOOR, M.seat_y(p))
    def pr(head, lean, dx=0):
        q = K.reach(p, 474, yp, ('sit', dict(head=head, lean=lean)), (364 + dx, TT - 4), 'b', -1)
        return K.reach(p, 474, yp, q, (384 + dx, TT - 4), 'a', -1)
    p.key(0, x=474, y=yp, dir=-1, pose=pr(-2, 4))
    p.key(1.4, pose=pr(-2, 4))
    p.key(2.0, pose=pr(8, 8, -6))                                                 # leans in a little as he sits
    p.key(2.7, pose=pr(14, 9, -6))                                                # warm tilt of the head
    p.key(D, pose=pr(13, 9, -6))

    # kid: on the middle chair behind the table, facing his dad, hands on the table
    k = L.add(Z.kid(296), z=-5); yk = min(S.FLOOR, M.seat_y(k))
    def kp(x, head, lean):
        q = K.reach(k, x, yk, ('sit', dict(head=head, lean=lean)), (x - 48, TT - 3), 'b', -1)
        return K.reach(k, x, yk, q, (x - 34, TT - 3), 'a', -1)
    k.key(0, x=296, dir=-1, pose=kp(296, -6, 0)); no_shadow(k, yk)
    k.key(1.6, pose=kp(296, -8, 0))                                                # watches dad sit down
    k.key(2.05, pose=kp(296, -4, 2))
    KX = 244                                                                       # shuffles over to him...
    k.key(0, x=296).key(2.05, x=296).key(2.65, x=KX)
    lean_in = K.reach(k, KX, yk, ('sit', dict(head=30, lean=24)), (KX - 50, TT - 3), 'a', -1)
    lean_in = K.reach(k, KX, yk, lean_in, (KX - 36, TT - 3), 'b', -1)             # ...and leans into him
    k.key(2.65, pose=lean_in)
    k.key(D, pose=(lean_in[0], dict(lean_in[1], head=32, lean=25)))
    def kid_front(c, t):                                                           # head + shoulders over his arm (the hug)
        if t < 2.3: return
        c.save(); c.clipRect(K.skia.Rect.MakeXYWH(104, 0, 400, TT - 2)); k.draw(c, t); c.restore()
    L.add(S.Fn(kid_front), z=2)

    # balanced: holds the plates, sets them down, sits, arm round the kid
    b = L.add(Z.balanced(122)); ys = min(S.FLOOR, M.seat_y(b))
    hold = ('stand', dict(sb=40, eb=70, sa=32, ea=76, head=12))
    serve = K.reach(b, 122, S.FLOOR, ('stand', dict(lean=24, head=18)), (222, TT - 10), 'b')
    serve = K.reach(b, 122, S.FLOOR, serve, (168, TT - 10), 'a')
    def seated(head, lean, hug_to=None):                                          # hands resting on his lap, or round the kid
        q = K.reach(b, 98, ys, ('sit', dict(head=head, lean=lean)), (172, 1352), 'a')
        return K.reach(b, 98, ys, q, hug_to or (184, 1350), 'b')
    b.key(0, x=122, y=S.FLOOR, dir=1, pose=hold)
    b.key(0.3, pose=hold)
    b.key(0.95, pose=serve, e='inout')                                           # bends and puts the plates down
    b.key(1.2, pose=serve)
    b.key(1.5, pose=('stand', dict(head=8, sa=-4, ea=12, sb=6, eb=12)))
    b.key(0, x=122).key(1.5, x=122, y=S.FLOOR)
    b.key(2.05, x=98, y=ys, pose=seated(6, 4), e='inout')                        # sits down with them, hands on the table
    # his arm goes round the kid: hand on the kid's back, just below the far shoulder
    kf = S.Fig(KX, h=k.h); kf.key(0, x=KX, y=yk, dir=-1, pose=lean_in); ksh = kf.world(0, kf.joints(0)['sh'])
    b.key(2.4, pose=seated(12, 8))
    b.key(2.85, pose=seated(16, 10, (ksh[0] + 14, ksh[1] + 8)))
    b.key(D, pose=seated(17, 11, (ksh[0] + 14, ksh[1] + 8)))
    L.add(K.hand_plates(b, 0.95, ('a', 'b')), z=1)

    # one small heart rises between them
    h = L.add(S.Prop(M.heart, x=170, y=1060, s=0.55, a=0.0), z=6)
    h.key(0, a=0.0, y=1060).key(2.6, a=0.0, y=1060).key(2.95, a=1.0, y=1025, e='out').key(3.3, a=1.0).key(D, a=0.0, e='in')
    h.key(D, y=930, e='out')

    # ================================================================ RIGHT: the family call goes face down
    R = sc.R; dusk(R, 'R', 0.3, K.room_mix(Z.ROOM, Z.ROOM_DIM, 0.25))
    for cx in (213, 245, 406):                                                      # 3 empty cups by now (beat 2 left 2)
        R.add(S.Prop(M.coffee_cups, x=cx, n=1), z=-5.5)
    lp = Z.workdesk(R, glow=1.0, cups=0)
    g = R.add(Z.grinder(186)); yg = min(S.FLOOR, M.seat_y(g))
    def on_keys(lean, head, dx=0):                                                  # hands stay on the keyboard
        q = K.reach(g, 186, yg, ('sit', dict(lean=lean, head=head)), (350 + dx, M.DESK_TOP - 12), 'b')
        return K.reach(g, 186, yg, q, (336 + dx, M.DESK_TOP - 10), 'a')
    typing = on_keys(14, 16)
    stop = on_keys(14, 14)
    look = on_keys(21, 38)
    GX = 218
    PX = 452                                                                         # phone: right end of the desk
    def grab(x, lean, head, lift=0):
        return K.reach(g, x, yg, (typing[0], dict(typing[1], lean=lean, head=head)), (PX, M.DESK_TOP - 12 - lift), 'b')
    g.key(0, x=186, y=yg, dir=1, pose=typing)
    K.type_keys(g, 0.0, 0.7, typing)
    g.key(0.9, pose=stop)                                                           # hands stop on the keys
    g.key(1.2, pose=on_keys(8, 2, -14))                                              # sits up: a pause...
    g.key(1.6, pose=look)                                                           # ...leans to it and looks... holds
    g.key(1.9, pose=on_keys(21, 40))
    g.key(0, x=186).key(1.9, x=186).key(2.25, x=GX).key(2.75, x=GX).key(3.1, x=186)
    g.key(2.25, pose=grab(GX, 26, 10))                                              # reaches over and takes it
    g.key(2.45, pose=grab(GX, 25, 8, 30))                                          # lifts it, turns it over
    g.key(2.62, pose=grab(GX, 26, 10, 0))                                           # face down
    g.key(2.75, pose=grab(GX, 26, 10, 0))
    g.key(3.1, pose=on_keys(14, 18))                          # eyes back on the screen
    K.type_keys(g, 3.15, D, typing)

    ph = S.Prop(K.phone_flat, x=PX, flip=0.0, buzz=0.0, ping=0.0, glow=0.0)
    ph.key(0, buzz=0.0, ping=0.0, glow=0.0).key(0.55, buzz=0.0, ping=0.0, glow=0.0)
    ph.key(0.62, buzz=1.0, glow=1.0, e='out').key(0.85, ping=1.0, e='out')          # lights up and buzzes: a heart
    ph.key(2.2, buzz=1.0).key(2.3, buzz=0.0).key(2.2, ping=1.0).key(2.45, ping=0.0)
    ph.key(2.3, flip=0.0).key(2.6, flip=1.0).key(2.0, glow=1.0).key(2.52, glow=0.0, e='in')
    PX = g.hand(2.25, 'b')[0]; ph.T['x'] = S.Track(PX)                              # rests exactly where his hand lands
    def phone_draw(c, t):                                                           # follows his hand while he holds it
        kw = {n: tr.at(t) for n, tr in ph.T.items()}
        if 2.25 <= t <= 2.62:
            hx, hy = g.hand(t, 'b'); kw['x'] = hx; kw['lift'] = max(0.0, M.DESK_TOP - 12 - hy)
        K.phone_flat(c, t=t, **kw)
    R.add(S.Fn(phone_draw), z=-4)
    return sc
