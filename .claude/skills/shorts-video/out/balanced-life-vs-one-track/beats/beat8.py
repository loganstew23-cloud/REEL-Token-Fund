"""Beat 8 (26.25-30.00 s): THE ENDING, full width. The wall between the two lives dissolves into one room.
The split does not slide apart: the two half panels are windows onto the same full-width room (crop), so when sc.split
goes 1 -> 0 (0.3-1.1 s) nothing jumps; only the divider fades and the room becomes one.
Sides stay as in the whole video: the balanced person and his people on the LEFT (warm), the one-track person on the
RIGHT (cold), at his desk in the dark, his back to them.
He slowly closes the laptop (its glow dies), straightens up and turns to the warm side. The balanced person walks over
and puts a hand on his shoulder; they turn and walk a few steps together towards the warm light, which spreads over him.
A calm hold for the last 0.8 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q4 as K
S, M = Z.S, Z.M
D = Z.DUR

OFF = 570                               # right half-panel x + OFF = full-room x  (left half: x - 30)
DX = 330 + OFF; LX = DX + 40            # desk + laptop, where they stood in the right panel
GX = 200 + OFF                          # where he stood at the end of beat 7
CAM_F = dict(zoom=Z.ZOOM, cx=540, cy=Z.CAM['cy'])
T_SPLIT0, T_SPLIT1 = 0.3, 1.1


def room(F):
    F.bg(0, Z.ROOM_DARK); F.camera(0, **CAM_F)
    edge = F.add(S.Prop(K.warm_tint, edge=540, soft=90), z=-30)                  # warm half of the room
    edge.key(0, edge=540, soft=90).key(2.3, edge=540, soft=90).key(3.3, edge=1250, soft=260, e='inout')
    # warm side: golden window, warm lamp, warm floor light
    F.add(S.Prop(M.window, x=100, y=470, sky=M.SKY_DAWN, sun=0.3), z=-10)
    F.add(S.Prop(M.lamp, x=270, y=430, on=1.0, color=M.WARM, r=558), z=-9)
    F.add(S.Prop(M.floor_glow, x=270, on=1.8, color=M.WARM), z=-9)
    # cold side: night window, dead lamp, the crashed chart, the desk
    F.add(S.Prop(M.window, x=120 + OFF, y=470, sky=M.SKY_NIGHT, moon=1.0), z=-10)
    F.add(S.Prop(M.clock, x=440 + OFF, y=560, hour=3.1, s=0.9), z=-10)
    F.add(S.Prop(M.lamp, x=290 + OFF, y=430, on=0.0, color=M.COLD), z=-9)
    F.add(S.Prop(K.crash_chart, x=262 + OFF, y=960, s=0.9, vals=(0.06, 0.12, 0.22, 0.36, 0.55, 0.76, 0.98, 0.34, 0.04), p=1.0, red=1.0), z=-8)
    F.add(S.Prop(M.desk, x=DX, w=280), z=-6); F.add(S.Prop(M.chair, x=DX - 150, back=-1), z=-7)
    F.add(S.Fn(lambda c, t: K.desk_cups(c, (446 + OFF,))), z=-5)
    lp = F.add(S.Prop(M.laptop, x=LX, open_=1.0, glow=1.0), z=-5)
    # the warm light reaching across the room at the end
    spill = F.add(S.Prop(M.glow, x=640, y=1180, r=520, color=M.WARM, k=0.0), z=-8)
    spill.key(0, k=0.0).key(2.3, k=0.0).key(3.3, k=0.7, e='inout')
    fl = F.add(S.Prop(M.floor_glow, x=660, on=0.0, color=M.WARM), z=-9)
    fl.key(0, on=0.0).key(2.3, on=0.0).key(3.3, on=1.3, e='inout')
    return lp


def build():
    sc = S.Scene(D)
    F = sc.F; lp = room(F)

    # ---------------------------------------------------------------- the split dissolves into one room (no jump)
    sc.split.set(0, 1.0).set(T_SPLIT0, 1.0).set(T_SPLIT1, 0.0, 'inout')
    for P, dx, cx1 in ((sc.L, 30, 270 - 600), (sc.R, -OFF, 270 + 600)):
        P.bg(0, Z.ROOM_DARK); P.camera(0, **Z.CAM).camera(T_SPLIT0, cx=270).camera(T_SPLIT1, cx=cx1, e='inout')
        P.add(K.crop(F, dx))
    def divider(c, t):
        sp = sc.split.at(t)
        if 0.001 < sp <= 0.98: c.drawRect(S.skia.Rect.MakeXYWH(S.W / 2 - 4, 0, 8, S.H), S._fill('#d9dbe0', sp ** 2))
    sc.overlay.append(S.Fn(divider))

    # ---------------------------------------------------------------- the people
    FAX, FBX, PX, KX, BX = 68, 194, 324, 396, 456
    fa = F.add(Z.friend(FAX, h=505), z=0); fb = F.add(Z.friend(FBX, h=530), z=0)
    pt = F.add(Z.partner(PX), z=0); kd = F.add(Z.kid(KX), z=1)
    b = F.add(Z.balanced(BX), z=3); g = F.add(Z.grinder(GX), z=2)

    # friends: talking quietly, then they turn to watch him go
    fa0 = dict(S.POSES['stand'], lean=0, head=2, sa=-12, ea=18, sb=10, eb=22)
    fa.key(0, x=FAX, dir=1, pose=fa0).key(0.9, pose=dict(fa0, head=-4)).key(1.6, pose=dict(fa0, head=4)).key(D, pose=dict(fa0, head=0))
    fb0 = dict(S.POSES['stand'], lean=0, head=2, sa=-10, ea=16, sb=8, eb=16)
    fb.key(0, x=FBX, dir=-1, pose=fb0).key(0.8, pose=dict(fb0, head=-4)).key(1.15, dir=1, pose=dict(fb0, head=0))
    fb.key(D, pose=dict(fb0, head=-2))
    # partner + kid: watching
    pt.key(0, x=PX, dir=1, pose=('stand', dict(head=2))).key(D, pose=('stand', dict(head=-3)))
    k0 = dict(S.POSES['stand'], head=-12)
    kd.key(0, x=KX, dir=1, pose=k0).key(2.55, x=KX, pose=k0)
    kd.key(3.05, pose=dict(k0, head=-6, sb=48, eb=8, lean=4))                          # a small hand out to them
    kd.key(D, pose=dict(k0, head=-8, sb=46, eb=10, lean=4))

    # ---------------------------------------------------------------- him: closes the laptop, straightens, turns
    lean_on = dict(S.POSES['stand'], lean=24, head=34, kl=10, kr=8, sb=16, eb=148, sa=-14, ea=12, hl=-6, hr=6)
    lean_on = K.arm_to(g, lean_on, 292 + OFF, M.DESK_TOP - 11, 'a', GX, S.FLOOR, 1)
    g.key(0, x=GX, y=S.FLOOR, dir=1, pose=lean_on).key(0.3, pose=lean_on)
    t_on, t_shut = 0.62, 1.05
    reach = dict(lean_on, lean=28, head=26)
    def at_lid(o, base=reach):
        hx, hy = K.lid_tip(LX, o); return K.arm_to(g, K.arm_to(g, base, hx - 2, hy - 8, 'b', GX, S.FLOOR, 1), 292 + OFF, M.DESK_TOP - 11, 'a', GX, S.FLOOR, 1)
    g.key(t_on, pose=at_lid(1.0))                                                      # his hand finds the lid
    for k in range(1, 6):
        f = k / 5; g.key(t_on + (t_shut - t_on) * f, pose=at_lid(1 - S.ease(f)), e='linear')
    lp.key(0, open_=1.0, glow=1.0).key(t_on, open_=1.0, glow=1.0).key(t_shut, open_=0.0)
    lp.key((t_on + t_shut) / 2 - 0.01, glow=0.0, e='in')                             # the glow dies out before the lid hides it
    g.key(1.25, pose=at_lid(0.0, dict(reach, head=30)))                                # a pause, hand on the closed lid
    stand = dict(S.POSES['stand'], lean=1, head=16, sa=-8, ea=10, sb=8, eb=10)
    g.key(1.25, x=GX).key(1.65, x=GX - 12, pose=stand, e='inout')                       # straightens up
    g.key(1.75, dir=-1)                                                                # turns to the warm side
    g.key(2.0, pose=dict(stand, head=6))                                               # looks up: someone is coming
    GX2 = GX - 12

    # ---------------------------------------------------------------- the balanced person walks over
    b0 = dict(S.POSES['stand'], head=0, lean=0)
    b.key(0, x=BX, dir=1, pose=b0).key(0.95, x=BX, pose=dict(b0, head=4))
    BX2 = GX2 - 162                                                                  # an arm's length: heads never touch
    b.walk(1.0, 1.9, BX2, step=0.3)
    gp = dict(stand, head=6)
    sx, sy = K.point(g, gp, 'sh', GX2, S.FLOOR, -1)
    hand = K.arm_to(b, dict(b0, head=2, lean=0), sx + 4, sy + 10, 'b', BX2, S.FLOOR, 1)
    b.key(1.9, pose=b0).key(2.2, pose=hand, e='out')                                  # a hand on his shoulder
    g.key(2.05, pose=gp).key(2.22, pose=dict(gp, head=12)).key(2.36, pose=dict(gp, head=7))                # a small nod

    # ---------------------------------------------------------------- together, into the warm light
    T0, T1, STEP = 2.42, 2.97, 0.27
    b.key(2.38, dir=-1)
    walk_dx = 104
    upper_b = K.arm_to(b, dict(b0, head=-2, lean=2), sx + 4, sy + 10, 'a', BX2, S.FLOOR, -1)
    b.key(2.37, pose=hand).key(2.38, pose=upper_b, e='step')                          # turns with him: same hand, now the back arm
    K.walk_legs(b, T0, T1, BX2 - walk_dx, upper_b, step=STEP)
    g.key(T0, x=GX2)
    K.walk_legs(g, T0, T1, GX2 - walk_dx, lambda f: dict(gp, head=8 - 10 * f), step=STEP)
    b.key(D, pose=dict(upper_b, head=-5))
    g.key(D, pose=dict(gp, head=-6, lean=0))                                          # chin up, in the light
    F.add(K.follow_glow(g, lambda t: 0.9 * K.ramp(t, 2.4, 3.3), r=300), z=-1)
    return sc
