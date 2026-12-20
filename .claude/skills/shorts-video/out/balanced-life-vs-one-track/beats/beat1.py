"""Beat 1 (0.00-3.75 s): MORNING, 6:00. Same room, same sunrise.
LEFT  (balanced): sits up on the bed edge, stands, a slow full stretch, turns to the window and stands tall in the sunrise.
RIGHT (one-track): sits on the bed edge hunched over his lit phone; gets up still staring at it and shuffles off to work."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit_q1 as K
S, M = Z.S, Z.M
B = Z.BEAT

def bedroom(P, side, sun_k):
    Z.home(P, side, sky=M.SKY_DAWN, sun=0.0, hour=6.0, light=0.55 if side == 'L' else 0.35)
    Z.find(P, M.window).key(0, sun=0.15 * sun_k).key(Z.DUR, sun=0.85 * sun_k, e='out')
    Z.find(P, M.clock).key(0, hour=6.0).key(Z.DUR, hour=6.25, e='linear')
    P.add(S.Prop(M.bed, x=225, w=300), z=-6)

def build():
    sc = S.Scene(Z.DUR)
    # ---------------- LEFT: wakes with the sun
    L = sc.L; bedroom(L, 'L', 1.0)
    sunbeam = L.add(S.Prop(M.glow, x=150, y=1000, r=420, color=M.WARM, k=0.0), z=-8)
    sunbeam.key(0, k=0.0).key(Z.DUR, k=0.9, e='out')
    b = L.add(Z.balanced(318)); y0 = min(S.FLOOR, M.seat_y(b, M.BED_TOP))
    b.key(0, y=y0, dir=1, pose=('sit', dict(head=24, lean=10, sa=10, sb=14, ea=20, eb=20)))
    b.key(0.55, pose=('sit', dict(head=24, lean=10, sa=10, sb=14, ea=20, eb=20)))
    b.key(1.0, pose=('sit', dict(head=-4, lean=0, sa=10, sb=14, ea=20, eb=20)))               # looks up
    b.key(0, x=318).key(1.15, y=y0, x=318)
    b.key(1.2, pose=('sit', dict(head=8, lean=30, sa=10, sb=14, ea=20, eb=20)))                # leans forward over his feet
    b.key(1.65, y=S.FLOOR, x=405, pose='stand', e='inout')                                      # rises, feet stay planted
    # slow stretch: hands come up the chest, past the face, push up and out; held; then fold back down (hands stay in the panel)
    b.key(1.75, pose='stand').key(1.95, pose=('stand', dict(sb=30, eb=120, sa=-30, ea=-120, head=-2)), e='in')
    b.key(2.12, pose=('stand', dict(sb=85, eb=95, sa=-85, ea=-95, head=-6)), e='linear')
    b.key(2.35, pose=('stand', K.STRETCH_V), e='out').key(2.75, pose=('stand', K.STRETCH_V))
    b.key(2.92, pose=('stand', dict(sb=100, eb=80, sa=-100, ea=-80, head=-4)), e='in')
    b.key(3.08, pose=('stand', dict(sb=30, eb=140, sa=-30, ea=-140, head=-2)), e='linear')
    b.key(3.09, dir=-1).key(3.4, pose='tall', e='out')                                          # turns to the window, stands tall
    b.key(Z.DUR, pose=('tall', dict(head=-12)))
    # ---------------- RIGHT: phone first
    R = sc.R; bedroom(R, 'R', 0.6)
    g = grinder = R.add(Z.grinder(318)); y1 = min(S.FLOOR, M.seat_y(g, M.BED_TOP))
    hunch = K.sit(**K.PHONE_UP)
    g.key(0, y=y1, dir=1, pose=hunch)
    for k, tt in enumerate((0.35, 0.75, 1.15, 1.55, 1.95)):                                    # thumb scrolls
        g.key(tt, pose=K.sit(**(K.PHONE_UP2 if k % 2 == 0 else K.PHONE_UP)))
    g.key(0, x=318).key(2.15, y=y1, x=318)
    g.key(2.6, y=S.FLOOR, x=410, pose=('stand', K.PHONE_UP), e='inout')                        # stands, eyes still down
    K.walk_upper(g, 2.75, Z.DUR + 0.6, 640, K.PHONE_UP, step=0.34)                              # shuffles off to the desk, never looks up
    def held(c, t):
        hx, hy = g.hand(t, 'b'); hx2, hy2 = g.hand(t, 'a'); px, py = (hx + hx2) / 2 - 4, (hy + hy2) / 2 - 14
        M.glow(c, px, py - 40, r=230, color=M.COLD, k=1.0)
        M.phone(c, px, py, screen=1.0, s=0.75, t=t)
    R.add(S.Fn(held), z=5)
    return sc
