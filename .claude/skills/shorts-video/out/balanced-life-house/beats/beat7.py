"""Beat 7 (22.50 s). LEFT: years later, the living room full and warm: partner, kid and 2 friends with him; his arm around
the partner, the kid at his side; a quiet laugh, a small heart. RIGHT: he stands up in the office, a hand to his chest,
sways, steadies himself on the desk; the red chart crashes; the screen light dies. The rest of the house is dark and
empty; the kid's drawing still lies outside his door. In the dark he lifts his head and turns to the door."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q4 as Q
Z, S, M, HS = Q.Z, Q.S, Q.M, Q.HS

def left(sc):
    H = Z.house(sc.L, 'L', sky=M.SKY_NIGHT, moon=1.0, hour=20.0)
    H.props['laptop'].key(0, x=722, open_=0.0, glow=0.0)                       # work is done for the day (closed in beat 5)
    for r in HS.ROOMS: H.light(r, 0, 1.0)
    H.clock.key(0, hour=20.0).key(Z.DUR, hour=20.12, e='linear')
    dn = H.down

    # the whole open downstairs is full: a friend at the kitchen table with a cup, then kid, him and partner, and a friend by
    # the front door telling a story
    kid = dn.add(Q.grown_kid(488)); dad = dn.add(Z.balanced(560)); par = dn.add(Z.partner(668))
    f1 = dn.add(Z.friend(270, h=440)); f2 = dn.add(Z.friend(792, h=445))
    for f in (kid, dad, par, f1): f.key(0, dir=1)
    f2.key(0, dir=-1)

    # him: front arm across her shoulders, back hand on the kid's shoulder; a quiet laugh, then he looks to her
    def dadp(**kw):
        p = Q.pose('tall', **kw); Q.ik(dad, p, (116, -297), 'b'); Q.ik(dad, p, (-68, -236), 'a'); return p
    dad.key(0, pose=dadp()).key(0.95, pose=dadp())
    dad.key(1.15, pose=dadp(head=-5, lean=-3)).key(1.32, pose=dadp(head=2, lean=0)).key(1.48, pose=dadp(head=-4, lean=-2))
    dad.key(1.8, pose=dadp(head=5, lean=2)).key(3.2, pose=dadp(head=6, lean=2))

    pp = lambda **kw: Q.pose('stand', **dict(dict(lean=-2, sa=-4, ea=10, sb=8, eb=12), **kw))
    par.key(0, pose=pp()).key(0.95, pose=pp())
    par.key(1.15, pose=pp(lean=2, head=10, sb=45, eb=100)).key(1.32, pose=pp(lean=0, head=2, sb=45, eb=100))
    par.key(1.48, pose=pp(lean=2, head=8, sb=45, eb=100))
    par.key(1.85, pose=pp(lean=-2, head=-3, sb=20, eb=50)).key(3.2, pose=pp(lean=-2, head=-4, sb=20, eb=50))   # leans back into his arm

    kid.key(0, pose=Q.pose('stand', lean=3, head=4)).key(1.4, pose=Q.pose('stand', lean=3, head=4))
    kid.key(1.85, pose=Q.pose('stand', lean=10, head=14, sb=52, eb=70, sa=34, ea=60))   # leans into his side, arms round him
    kid.key(3.2, pose=Q.pose('stand', lean=11, head=15, sb=52, eb=70, sa=34, ea=60))

    # friend 1 sits at the kitchen table with a cup; friend 2 tells something with an open hand; everyone laughs quietly
    f1y, f1s = Q.sit(f1, M.SEAT_Y, sa=20, ea=40, sb=34, eb=96, lean=-3)
    f1p = lambda **kw: dict(f1s, **kw)
    f1.key(0, y=f1y, pose=f1p()).key(0.95, pose=f1p()).key(1.15, pose=f1p(head=-12, lean=-8)).key(1.32, pose=f1p(head=-4, lean=-5))
    f1.key(1.5, pose=f1p(head=-10, lean=-7)).key(1.9, pose=f1p(head=2)).key(3.2, pose=f1p(head=3))
    dn.add(Q.HandCup(f1, 'b', dy=14, z=1))
    f2.key(0, pose=Q.pose('stand', sb=30, eb=40)).key(0.25, pose=Q.pose('stand', sb=30, eb=40))
    f2.key(0.6, pose=Q.pose('stand', sb=58, eb=48, lean=4, head=4)).key(0.85, pose=Q.pose('stand', sb=50, eb=56, lean=4, head=4))
    f2.key(1.1, pose=Q.pose('stand', sb=40, eb=80, lean=-3, head=-10)).key(1.3, pose=Q.pose('stand', sb=35, eb=85, lean=-1, head=-3))
    f2.key(1.5, pose=Q.pose('stand', sb=35, eb=85, lean=-2, head=-8)).key(1.9, pose=Q.pose('stand', sb=12, eb=20, head=2))
    f2.key(3.2, pose=Q.pose('stand', sb=12, eb=20, head=3))

    hrt = dn.add(S.Prop(M.heart, x=614, y=1000, s=0.9, a=0.0), z=4)
    hrt.key(0, a=0.0, y=1010).key(1.95, a=0.0, y=1010).key(2.25, a=1.0, y=975).key(3.0, a=0.85, y=925, e='linear').key(3.6, a=0.0, y=890)
    return H

def right(sc):
    d = Z.dim(7)
    H = Z.house(sc.R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=5.0, light=dict(bedroom=d, kitchen=d, living=d), cups=2)
    for r in ('bedroom', 'kitchen', 'living'): H.light(r, 0, d)
    H.light('office', 0, 1.0, color=M.COLD)
    H.clock.key(0, hour=5.0).key(Z.DUR, hour=5.1, e='linear')
    up = H.up

    # the wall chart: a long steep climb, then it crashes and turns red
    ch = up.add(S.Prop(M.chart, x=702, y=1004, vals=(2, 3, 3.6, 5, 6.2, 8, 9.5, 11, 0.4), t=7 / 8, s=0.63, color=M.GREEN), z=-9)
    ch.T['t'].set(0, 7 / 8).set(1.1, 7 / 8).set(1.6, 1.0, 'in')
    ch.T['color'] = S.Track(M.GREEN); ch.T['color'].set(1.1, M.RED, 'step')

    # the drawing the kid left in beat 6, still by his door (bedroom side)
    up.add(Q.Drawing(394, 1456, rot=0)                     # where beat 6 leaves it)

    lp = H.props['laptop']
    lp.key(0, glow=1.0).key(1.95, glow=1.0)
    for t, v in ((2.02, 0.2), (2.08, 0.9), (2.16, 0.1), (2.22, 0.55), (2.3, 0.0)): lp.key(t, glow=v, e='linear')
    H.light('office', 1.95, 1.0)
    for t, v in ((2.02, 0.35), (2.08, 0.85), (2.16, 0.25), (2.22, 0.5), (2.3, 0.06)): H.light('office', t, v, e='linear')

    g = up.add(Z.grinder(585)); g.key(0, dir=1)
    ys, ps = Q.sit(g, lean=12, head=16, sb=72, eb=40, sa=64, ea=44)
    ps2 = dict(ps, sb=66, eb=46, sa=70, ea=38, head=18)
    g.key(0, y=ys, x=585, pose=ps)
    for i, t in enumerate((0.1, 0.2, 0.3, 0.4, 0.5)): g.key(t, pose=ps2 if i % 2 == 0 else ps)
    g.key(0.58, pose=dict(ps, head=2, lean=6, sb=40, eb=70), y=ys, x=585)   # stops; something is wrong
    # stands up, front hand to his chest
    def chest(lean=8, head=14, **kw):
        p = Q.pose('stand', lean=lean, head=head, **kw); Q.ik(g, p, (26, -268), 'b'); return p
    g.key(0.95, pose=chest(lean=10, head=12, sa=4, ea=8), y=S.FLOOR, x=600)
    g.key(1.2, pose=chest(lean=12, head=20, sa=2, ea=8))
    # sways
    g.key(1.2, rot=0.0).key(1.42, rot=-3.5).key(1.66, rot=3.0).key(1.86, rot=-1.0).key(2.0, rot=0.0)
    g.key(1.42, pose=chest(lean=4, head=10, sa=-14, ea=10, kl=10, kr=8)).key(1.66, pose=chest(lean=18, head=24, sa=20, ea=10, kl=14, kr=12))
    # steadies himself: back hand flat on the desk top, bent over
    def lean_desk(lean=28, head=28, **kw):
        p = chest(lean=lean, head=head, kl=12, kr=10, **kw); Q.ik(g, p, (118, -232), 'a'); return p
    g.key(1.86, pose=lean_desk()).key(2.45, pose=lean_desk(lean=26, head=30))
    g.key(2.75, pose=lean_desk(lean=22, head=26)).key(3.0, pose=lean_desk(lean=25, head=29))     # breathing hard in the dark
    # lifts his hand off the desk, straightens a little and turns to look at the door
    g.key(3.18, pose=chest(lean=10, head=4, sa=6, ea=10), dir=1)
    g.key(3.26, dir=-1)
    g.key(3.42, pose=chest(lean=6, head=-2, sa=-6, ea=10)).key(3.75, pose=chest(lean=6, head=-3, sa=-6, ea=10))
    return H

def build():
    sc = S.Scene(Z.DUR)
    left(sc); right(sc)
    return sc
