"""Beat 1 (0.00-3.75 s): MORNING, 6:00. Same room, same sunrise.
LEFT  (balanced): sits up on the bed edge, stands, a slow full stretch, turns to the window and stands tall in the sunrise.
RIGHT (one-track): sits on the bed edge hunched over his lit phone; gets up still staring at it and shuffles off to work."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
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
    b.key(0, x=318).key(1.05, y=y0, x=318).key(1.55, y=S.FLOOR, x=385, pose='stand', e='out')                       # stands up
    b.key(1.65, pose='stand').key(2.2, pose='stretch').key(2.75, pose='stretch')               # slow stretch, held
    b.key(3.05, pose='tall').key(3.06, dir=-1)                                                  # turns to the window
    b.key(Z.DUR, pose=('tall', dict(head=-12)))
    # ---------------- RIGHT: phone first
    R = sc.R; bedroom(R, 'R', 0.6)
    g = grinder = R.add(Z.grinder(318)); y1 = min(S.FLOOR, M.seat_y(g, M.BED_TOP))
    hunch = ('sit', dict(sb=58, eb=92, sa=48, ea=100, head=34, lean=18))
    g.key(0, y=y1, dir=1, pose=hunch)
    for k, tt in enumerate((0.35, 0.75, 1.15, 1.55, 1.95)):                                    # thumb scrolls
        g.key(tt, pose=('sit', dict(sb=58, eb=80 if k % 2 == 0 else 96, sa=48, ea=100, head=34, lean=18)))
    g.key(0, x=318).key(2.15, y=y1, x=318).key(2.6, y=S.FLOOR, x=390, pose=('phone', dict(head=34, lean=14)), e='out')   # stands, eyes still down
    g.walk(2.75, Z.DUR + 0.6, 640, step=0.32)                                                   # shuffles off to the desk
    for i in range(3):
        t0 = 2.75 + i * 0.4
        g.key(t0 + 0.01, pose=('phone', dict(head=34, lean=14, hl=-18, hr=18))).key(t0 + 0.2, pose=('phone', dict(head=34, lean=14, hl=18, hr=-18)))
    def held(c, t):
        hx, hy = g.hand(t, 'b'); hx2, hy2 = g.hand(t, 'a'); px, py = (hx + hx2) / 2, (hy + hy2) / 2 - 14
        M.glow(c, px, py - 40, r=230, color=M.COLD, k=1.0)
        M.phone(c, px, py, screen=1.0, s=0.75, t=t)
    R.add(S.Fn(held), z=5)
    return sc
