"""Beat 8 (26.25 s), the ending. LEFT: the warm family at the kitchen table at 7:00, calm small movements. RIGHT: he opens
his door for the first time, kneels and picks up the kid's drawing, holds it to his chest while the light comes back room
by room (office, bedroom, stairs, kitchen, living room). Hard cut at 2.25 s: 7:00, he sits at the kitchen table with
the partner and the kid, the kid leans in, her hand finds his. The last 0.8 s holds still: both houses the same warm."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_q4 as Q
Z, S, M, HS = Q.Z, Q.S, Q.M, Q.HS

CUT = 2.25
STILL = Z.DUR - 0.8                                       # everything holds from here
DAWN, NIGHT = S.rgb(M.SKY_DAWN), S.rgb(M.SKY_NIGHT)
ROOMS = ('bedroom', 'office', 'kitchen', 'living')

# ------------------------------------------------------------------------------------------------ the family at the table
# him on chair 425 (facing left); the partner standing at the table's far side (x 292, behind the table) facing him; the
# kid standing behind his chair (x 518) with arms round his shoulders. Only one person sits, so no knees meet under the
# small table, and no two heads touch. Their hands meet on the table top at x ~355.
SITKW = dict(hl=46)
def dad_pose(dad, hand=(70, -205), **kw):
    y, p = Q.sit(dad, lean=0, head=2, sa=16, ea=70, **SITKW)
    p.update(kw); Q.ik(dad, p, (hand[0], hand[1] + (S.FLOOR - y)), 'b'); return p
def par_pose(par, hand, **kw):
    p = Q.pose('stand', lean=0, head=4, sa=-4, ea=14, sb=10, eb=24); p.update(kw)
    if hand: Q.ik(par, p, hand, 'b')
    return p
def kid_pose(kid, hug=1.0, **kw):
    p = Q.pose('stand', lean=1, head=4 + 8 * hug); p.update(kw)
    if hug > 0.5: Q.ik(kid, p, (90, -262), 'b'); Q.ik(kid, p, (82, -252), 'a')
    else: p.update(sb=10, eb=20, sa=-4, ea=16)
    return p

def family(dn, kid_h=330):
    """Returns dad, par, kid. Plates on the table."""
    dn.add(S.Prop(M.plate, x=292, food=1.0), z=-5); dn.add(S.Prop(M.plate, x=404, food=1.0), z=-5)
    dad = dn.add(Z.balanced(425)); par = dn.add(Z.partner(292), z=-8); kid = dn.add(S.Fig(518, h=kid_h, name='kid'), z=-1)
    dad.key(0, dir=-1, y=Q.sit(dad, **SITKW)[0]); par.key(0, dir=1, y=S.FLOOR); kid.key(0, dir=-1, y=S.FLOOR)
    return dad, par, kid

HOLD_HANDS = dict(dad=(70, -205), par=(64, -208))          # her hand comes to rest on his on the table (~ x 355)
def final_poses(dad, par, kid):
    return (dad_pose(dad, HOLD_HANDS['dad'], head=-3),
            par_pose(par, HOLD_HANDS['par'], lean=2, head=4),
            kid_pose(kid, 1.0, lean=2, head=14))

# ------------------------------------------------------------------------------------------------ LEFT
def left(sc):
    H = Z.house(sc.L, 'L', sky=M.SKY_DAWN, sun=0.45, hour=7.0)
    H.props['laptop'].key(0, x=722, open_=0.0, glow=0.0)
    for r in ROOMS: H.light(r, 0, 1.0)
    H.clock.key(0, hour=7.0).key(STILL, hour=7.06, e='linear')
    dad, par, kid = family(H.down)
    fd, fp, fk = final_poses(dad, par, kid)

    # him: hand on the table, then up to hold the kid's hands at his shoulder, then back down to her hand
    d0 = dad_pose(dad, (66, -205), head=6)
    dad.key(0, pose=d0).key(0.25, pose=d0)
    dad.key(0.75, pose=dad_pose(dad, (12, -262), head=-4, lean=2)).key(1.55, pose=dad_pose(dad, (12, -262), head=-5, lean=2))
    dad.key(2.05, pose=dad_pose(dad, (66, -205), head=2)).key(2.45, pose=dad_pose(dad, (66, -205), head=0))
    dad.key(2.85, pose=fd).key(Z.DUR, pose=fd)
    # partner: a quiet laugh, then her hand slides across the table to his
    p0 = par_pose(par, None)
    par.key(0, pose=p0).key(0.55, pose=p0).key(0.8, pose=par_pose(par, None, head=-6, lean=2))
    par.key(1.05, pose=par_pose(par, None, head=4)).key(1.25, pose=par_pose(par, None, head=-3, lean=3))
    par.key(1.6, pose=p0).key(2.3, pose=p0).key(2.85, pose=fp).key(Z.DUR, pose=fp)
    # kid: arms round his shoulders the whole time, squeezes a little tighter
    k0 = kid_pose(kid, 1.0, lean=0, head=8)
    kid.key(0, pose=k0).key(0.9, pose=k0).key(1.4, pose=fk).key(Z.DUR, pose=fk)
    return H

# ------------------------------------------------------------------------------------------------ RIGHT
def right(sc):
    d = Z.dim(7)
    H = Z.house(sc.R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=5.1, light=dict(bedroom=d, office=0.06, kitchen=d, living=d), cups=2)
    up, dn = H.up, H.down
    # light comes back room by room, warm: office, bedroom, stairs, kitchen, living room
    H.light('office', 0, 0.06, color=M.COLD)
    for r in ('bedroom', 'kitchen', 'living'): H.light(r, 0, d)
    for r, t0, t1 in (('office', 0.55, 0.95), ('bedroom', 1.0, 1.35), ('kitchen', 1.5, 1.9), ('living', 1.6, 2.0)):
        H.light(r, t0 - 0.01, H.stage(r).shade[r][2].at(t0), color=M.WARM); H.light(r, t1, 1.0)
    sg = S.Track(0.0); sg.set(1.25, 0.0); sg.set(1.6, 1.0); sg.set(2.0, 0.55); sg.set(CUT, 0.0, 'step'); Q.stairs_glow(H, sg)
    # sky turns toward dawn while he walks out; after the cut it is 7:00, sun up, like the left house
    for r in ROOMS:
        w = H.windows[r]
        w.key(0, sky=NIGHT, moon=1.0, sun=0.0).key(0.5, sky=NIGHT, moon=1.0, sun=0.0)
        w.key(2.2, sky=S.lerp(NIGHT, DAWN, 0.55), moon=0.35, sun=0.0)
        w.key(CUT, sky=DAWN, moon=0.0, sun=0.45, e='step')
    H.clock.key(0, hour=5.1).key(CUT - 0.01, hour=5.4, e='linear').key(CUT, hour=7.0, e='step').key(STILL, hour=7.06, e='linear')

    # office: the dead screen and the crashed chart, gone after the cut (laptop shut)
    lp = H.props['laptop']; lp.key(0, open_=1.0, glow=0.0).key(CUT, open_=0.0, e='step')
    ch = up.add(S.Prop(M.chart, x=702, y=1004, vals=(2, 3, 3.6, 5, 6.2, 8, 9.5, 11, 0.4), t=1.0, s=0.63, color=M.RED), z=-9)
    ch.key(0, a=1.0).key(CUT, a=0.0, e='step')
    H.props['cups'].key(0, a=1.0).key(CUT, a=0.0, e='step')
    H.door.key(0, open_=0.0).key(0.5, open_=0.0).key(0.68, open_=0.3, e='in').key(1.05, open_=1.0, e='out')

    # him, upstairs
    g = up.add(Z.grinder(600))
    def stand(**kw): return Q.pose('stand', **kw)
    def chest(**kw):
        p = stand(**kw); Q.ik(g, p, (26, -268), 'b'); return p
    g.key(0, x=600, dir=-1, pose=chest(lean=6, head=-3, sa=-6, ea=10))
    g.walk(0.06, 0.42, 548, step=0.18)
    h0 = stand(lean=3, head=2); Q.ik(g, h0, (45, -259), 'b')
    g.key(0.42, pose=stand(lean=2, head=0)).key(0.55, pose=h0)
    h1 = stand(lean=4, head=0, hl=-10, hr=8); Q.ik(g, h1, (84, -259), 'b'); g.key(0.68, pose=h1)
    g.key(0.92, pose=stand(lean=0, head=-4)).key(0.95, x=548)                    # lets go, looks out at the lit room
    g.walk(0.97, 1.32, 460, step=0.18)
    kneel = Q.pose('stand', lean=34, head=22, hl=80, kl=114, hr=0, kr=90, sa=30, ea=40)
    Q.ik(g, kneel, (66, -90), 'b')
    Q.ik(g, kneel, (88, -104), 'a')                                                # other hand on his knee
    g.key(1.32, pose=stand(lean=10, head=16)).key(1.55, pose=kneel).key(1.62, pose=kneel)
    look = stand(lean=4, head=24); Q.ik(g, look, (62, -262), 'b'); Q.ik(g, look, (56, -256), 'a')
    g.key(1.9, pose=look).key(1.98, pose=look)
    hug = stand(lean=6, head=30, kl=6, kr=6); Q.ik(g, hug, (34, -266), 'b'); Q.ik(g, hug, (30, -258), 'a')
    g.key(2.2, pose=hug)
    g.key(0, alpha=1.0).key(CUT - 0.001, alpha=1.0).key(CUT, alpha=0.0, e='step')

    dr = up.add(Q.Drawing(394, 1456, rot=0, fig=g, dy=44))
    dr.key(0, hold=0.0, rot=0.0, dy=44).key(1.55, hold=0.0, rot=0.0).key(1.62, hold=1.0, e='linear')
    dr.key(1.9, rot=0.0, dy=0.0).key(0, a=1.0).key(CUT, a=0.0, e='step')
    wall = dn.add(Q.Drawing(400, 952, rot=-3), z=-9)                                 # after the cut: it hangs on the kitchen wall
    wall.key(0, a=0.0).key(CUT, a=1.0, e='step')

    # downstairs: partner and kid sit in the dark kitchen, heads down; the light reaches them and they look up
    dad, par, kid = family(dn)
    fd, fp, fk = final_poses(dad, par, kid)
    dad.key(0, alpha=0.0).key(CUT, alpha=1.0, e='step')
    kp = kid_pose(kid, 0.0, lean=6, head=26)                                       # stands by his empty chair, head down
    kid.key(0, pose=kp).key(1.7, pose=kp).key(2.0, pose=kid_pose(kid, 0.0, lean=-2, head=-14))   # looks up the stairs
    pd = par_pose(par, None, head=24, lean=6)
    par.key(0, pose=pd).key(1.75, pose=pd).key(2.05, pose=par_pose(par, None, head=-8, lean=0))
    # the cut: he sits with them; the kid is at his shoulder and leans in, her hand finds his
    d1 = dad_pose(dad, (66, -205), head=12, lean=0)          # just sat down, head bowed
    dad.key(0, pose=d1).key(2.55, pose=d1).key(2.92, pose=fd).key(Z.DUR, pose=fd)
    k1 = kid_pose(kid, 0.0, lean=0, head=4)
    kid.key(CUT, pose=k1, e='step').key(2.3, pose=k1).key(2.68, pose=fk).key(Z.DUR, pose=fk)
    p1 = par_pose(par, None, head=0, lean=0)
    par.key(CUT, pose=p1, e='step').key(2.42, pose=p1).key(2.88, pose=fp).key(Z.DUR, pose=fp)
    return H

def build():
    sc = S.Scene(Z.DUR)
    left(sc); right(sc)
    return sc
