"""Beat 7 (22.50-26.25 s): THE PAYOFF vs THE COST, later in life.
LEFT  (balanced): golden evening, light 1.8. His people around him: a friend on each side, partner and kid close. He puts
      an arm around his partner, she leans in; the kid steps in to his side and he rests a hand on the kid's shoulder.
      The friends laugh quietly. Warm light blooms. A long calm hold.
RIGHT (one-track): 3:00, the room almost dark. Typing; he stops, stands up from the desk, a hand goes to his chest. He
      sways, nearly falls, catches himself on the desk. His red wall chart crashes (meters crash ~1.9 s). The lamp
      flickers and dies. Alone, head down, lit only by the laptop."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q4 as K
S, M = Z.S, Z.M
D = Z.DUR

DX = 330; LX = DX + 40                  # desk + laptop (Z.workdesk layout, same as beat 5)
FX = 185                                # hips over the chair
KEY_Y = M.DESK_TOP - 22
CHART = dict(x=262, y=960, s=0.9)


def chest(fig, pose, x, y, d, fwd=26, k=0.42):
    """World point just in front of the chest for a pose (hand-on-heart target)."""
    j = K.joints(fig, pose); nx, ny = j['neck']; hx, hy = j['hip']
    px, py = nx + (hx - nx) * k + fwd, ny + (hy - ny) * k
    return x + px * d, y + py


def heart(pose, sb=16, eb=148):
    """Front hand pressed to the chest: elbow down by the ribs, forearm folded up."""
    return dict(pose, sb=sb, eb=eb)


def build():
    sc = S.Scene(D)
    # ================================================================ LEFT: together
    L = sc.L
    Z.home(L, 'L', sky=M.SKY_DAWN, sun=0.5, hour=18.0, light=1.8)
    Z.find(L, M.window).key(0, sun=0.52).key(D, sun=0.34, e='linear')                # the sun goes down slowly
    Z.find(L, M.clock).key(0, hour=18.0).key(D, hour=18.25, e='linear')
    L.camera(0, **Z.CAM).camera(D, **Z.CAM_PUSH, e='inout')
    bloom = L.add(S.Prop(M.glow, x=272, y=1180, r=560, color=M.WARM, k=0.15), z=-8)
    bloom.key(0, k=0.15).key(1.6, k=0.2).key(3.1, k=0.75, e='inout')                  # the warmth grows as they close in

    FAX, PX, BX, KX0, KX1, FBX = 80, 202, 336, 404, 400, 470
    fa = L.add(Z.friend(FAX, h=505), z=0); fb = L.add(Z.friend(FBX, h=530), z=0)
    pt = L.add(Z.partner(PX), z=1); kd = L.add(Z.kid(KX0), z=1); b = L.add(Z.balanced(BX), z=2)
    L.add(K.halo(b, color='#26211b', w=6))                                             # his head stays clear of hers

    # friends: relaxed, a quiet laugh (head back, settle), a small weight shift
    fa0 = dict(S.POSES['stand'], lean=-1, head=0, sa=-14, ea=20, sb=10, eb=24)
    fa.key(0, x=FAX, dir=1, pose=fa0).key(0.3, pose=fa0)
    fa.key(0.85, pose=dict(fa0, lean=-2, head=-8)).key(1.6, pose=dict(fa0, lean=1, head=4)).key(2.6, pose=dict(fa0, lean=0, head=-2))
    fb0 = dict(S.POSES['stand'], lean=-1, head=0, sa=-12, ea=16, sb=4, eb=12)
    fb.key(0, x=FBX, dir=-1, pose=fb0).key(0.45, pose=fb0)
    fb.key(1.0, pose=dict(fb0, lean=-2, head=-6)).key(1.75, pose=dict(fb0, lean=0, head=5)).key(2.7, pose=dict(fb0, lean=-1, head=-1))

    # partner leans in, her hand at his waist
    p0 = dict(S.POSES['stand'], head=0)
    p1 = K.arm_to(pt, dict(S.POSES['stand'], lean=7, head=6), BX - 16, S.FLOOR - 262, 'b', PX, S.FLOOR, 1)
    pt.key(0, x=PX, dir=1, pose=p0).key(0.5, pose=p0).key(1.2, pose=p1).key(D, pose=dict(p1, head=9))

    # balanced: arm around her shoulders (elbow up, over her back), later a hand on the kid's head
    b0 = dict(S.POSES['tall'], head=2)
    sx, sy = K.point(pt, p1, 'sh', PX, S.FLOOR, 1)
    b1 = K.arm_to(b, dict(b0, lean=3, head=4), sx - 30, sy + 2, 'b', BX, S.FLOOR, -1)
    k1 = dict(S.POSES['stand'], lean=8, head=-16)                                       # kid leans in, looks up at him
    khx, khy = K.point(kd, k1, 'head', KX1, S.FLOOR, -1); krh = 0.105 * kd.h
    b2 = K.arm_to(b, b1, khx + 4, khy - krh - 4, 'a', BX, S.FLOOR, -1, elbow=-1)
    b.key(0, x=BX, dir=-1, pose=b0).key(0.6, pose=b0).key(1.35, pose=b1)
    b.key(1.8, pose=b1).key(2.35, pose=b2).key(3.0, pose=dict(b2, head=-2)).key(D, pose=dict(b2, head=-3))

    # kid: by his side; leans into him, small arm around his leg
    k0 = dict(S.POSES['stand'], head=-6)
    k2 = K.arm_to(kd, k1, BX + 20, S.FLOOR - 175, 'b', KX1, S.FLOOR, -1)
    kd.key(0, x=KX0, dir=-1, pose=k0).key(1.3, x=KX0, pose=k0)
    kd.key(1.85, x=KX1, pose=k2).key(D, pose=dict(k2, head=-18))                          # leans into his side

    # ================================================================ RIGHT: the cost
    R = sc.R
    Z.home(R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=3.0, light=0.4, room=Z.ROOM_DARK)
    Z.find(R, M.clock).key(0, hour=3.0).key(D, hour=3.08, e='linear')
    R.camera(0, **Z.CAM).camera(D, **Z.CAM_PUSH, e='inout')
    lp = Z.workdesk(R, x=DX, glow=1.0, cups=0)
    R.add(S.Fn(lambda c, t: K.desk_cups(c, (446,))), z=-5)
    vals = (0.06, 0.12, 0.22, 0.36, 0.55, 0.76, 0.98, 0.34, 0.04)
    ch = R.add(S.Prop(K.crash_chart, vals=vals, p=6 / 8, red=0.0, **CHART), z=-8)
    ch.key(0, p=6 / 8, red=0.0).key(1.55, p=6 / 8, red=0.0).key(2.2, p=1.0, red=1.0, e='in')     # crashes as his meters crash
    lamp, fglow = Z.find(R, M.lamp), Z.find(R, M.floor_glow)
    for tt, v in ((0, 0.4), (2.35, 0.4), (2.4, 0.08), (2.47, 0.36), (2.56, 0.04), (2.7, 0.28), (2.76, 0.0), (2.95, 0.14), (3.0, 0.0)):
        lamp.key(tt, on=v, e='step'); fglow.key(tt, on=v * 0.6, e='step')            # flickers, dies

    g = R.add(Z.grinder(FX)); ys = M.seat_y(g)
    hard = dict(S.POSES['sit'], lean=22, head=26)
    g.key(0, x=FX, y=ys, dir=1, rot=0)
    for i in range(4):                                                                  # still typing, fast
        t = i * 0.12; up = i % 2
        p = K.arm_to(g, hard, 356, KEY_Y - (9 if up == 0 else 0), 'b', FX, ys)
        p = K.arm_to(g, p, 322, KEY_Y - (9 if up == 1 else 0), 'a', FX, ys)
        g.key(t, pose=p)
    stop = K.arm_to(g, K.arm_to(g, dict(hard, head=14), 356, KEY_Y, 'b', FX, ys), 322, KEY_Y, 'a', FX, ys)
    g.key(0.5, pose=stop)                                                               # stops: something is wrong
    GX = 200
    up = dict(S.POSES['stand'], lean=10, head=12, sa=-12, ea=14, sb=10, eb=14)
    g.key(0.55, x=FX, y=ys).key(1.1, x=GX, y=S.FLOOR, pose=up, e='inout')              # stands up from the desk
    h1 = dict(up, lean=12, head=24, sa=-14, ea=12)                                     # back hand hangs clear of the desk
    h1 = heart(h1)
    g.key(1.45, pose=h1, e='out').key(1.6, pose=h1, rot=0)                              # a hand to his chest
    sw1 = dict(h1, lean=4, head=16, kl=14, kr=16, hl=-2, hr=8)
    sw1 = heart(sw1)
    g.key(1.9, pose=sw1, rot=-3.0)                                                      # sways back...
    sw2 = dict(h1, lean=18, head=26, kl=18, kr=12, sa=30, ea=10)
    sw2 = heart(sw2)
    g.key(2.15, pose=sw2, rot=3.5)                                                      # ...tips forward
    lean_on = dict(h1, lean=24, head=34, kl=10, kr=8)
    lean_on = heart(lean_on)
    lean_on = K.arm_to(g, lean_on, 292, M.DESK_TOP - 11, 'a', GX, S.FLOOR, 1)
    g.key(2.4, pose=lean_on, rot=0, e='out')                                            # catches himself on the desk
    br = dict(lean_on, lean=21, head=32)
    br = K.arm_to(g, heart(br), 292, M.DESK_TOP - 11, 'a', GX, S.FLOOR, 1)
    g.key(3.0, pose=br).key(D, pose=dict(lean_on, head=36))                            # heavy breath, head down. Alone.
    return sc
