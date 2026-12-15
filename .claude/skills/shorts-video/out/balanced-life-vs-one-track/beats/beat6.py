"""Beat 6 (18.75-22.50 s): NIGHT.
LEFT  (balanced), 23:00, moon: asleep in bed under a warm duvet; slow, deep breathing (the duvet rises and falls),
      soft z's, a low warm night light. Total calm.
RIGHT (one-track), 3:00, moon, dim room: still at the desk, 5 empty cups, the laptop the only light. He types slower and
      slower, his head sinks... and snaps back up. He blinks it off and keeps typing."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S, M = Z.S, Z.M
B = Z.BEAT

# ---- sleeper geometry (bed x=285 w=430: 70..500, pillow centre x 128, mattress top M.BED_TOP)
BED_X, BED_W = 285, 430
HEAD = (138, M.BED_TOP - 30 - 60)        # head centre resting on the pillow
BODY_Y = HEAD[1] + 36                    # body line under the duvet (the pillow lifts the head above it)
LIFT = 400                               # hides the floor shadow (it would stand up as a dark blob once rotated)
SLEEP = dict(S.POSES['stand'], head=-36, hl=72, kl=118, hr=76, kr=124, sa=4, ea=8, sb=8, eb=8)   # on his side, knees drawn up (hidden)
BREATH = 1.875                           # one slow breath = half the beat

# ---- office (same layout as beat 5)
DX = 330; LX = DX + 40; FX = 185
KEY_Y = M.DESK_TOP - 22


def seated(**tw): return dict(S.POSES['sit'], **tw)


def build():
    sc = S.Scene(Z.DUR)
    # ---------------------------------------------------------------- LEFT: deep, calm sleep
    L = sc.L
    Z.home(L, 'L', sky=M.SKY_NIGHT, moon=1.0, hour=23.0, light=0.32)
    Z.find(L, M.clock).key(0, hour=23.0).key(Z.DUR, hour=23.25, e='linear')
    L.camera(0, **Z.CAM).camera(Z.DUR, **Z.CAM_PUSH, e='inout')                       # slow push in on the sleeper
    L.add(S.Prop(M.glow, x=230, y=1330, r=360, color=M.WARM, k=0.55), z=-8)           # soft warm night light on the bed
    L.add(S.Prop(M.bed, x=BED_X, w=BED_W), z=-6)
    s = L.add(Z.balanced(0))
    hx, hy = HEAD
    s.key(0, x=hx + 336 + LIFT, y=BODY_Y, dir=-1, rot=-90, lift=LIFT, pose=SLEEP)    # rotated: world y = y + fig x
    breath = lambda t: 0.5 - 0.5 * math.cos(2 * math.pi * t / BREATH)                # 0 = out, 1 = in
    for k in range(5):                                                                   # the head rides the breath a hair
        tt = k * BREATH / 2; s.key(tt, y=BODY_Y - (1.5 if k % 2 else 0))
    L.add(K.blanket_fn(hx + 46, BED_X + BED_W / 2, BODY_Y - 18, breath, hip=(352, 14)), z=2)
    L.add(S.Prop(M.zzz, x=hx + 40, y=hy - 96, a=0.0), z=3).key(0, a=0.0).key(0.5, a=0.85).key(Z.DUR, a=0.85)

    # ---------------------------------------------------------------- RIGHT: 3 a.m., nodding off at the desk
    R = sc.R
    Z.home(R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=3.0, light=0.0, room=Z.ROOM_DIM)
    Z.find(R, M.clock).key(0, hour=3.0).key(Z.DUR, hour=3.25, e='linear')
    R.camera(0, **Z.CAM).camera(Z.DUR, **Z.CAM_PUSH, e='inout')
    R.add(S.Prop(M.chair, x=DX - 150, back=-1), z=-7)
    lp = Z.workdesk(R, x=DX, glow=1.15, cups=0, chair_x=False)
    R.add(S.Fn(lambda c, t: K.desk_cups(c, (213, 245, 277, 430, 456))), z=-5.5)         # 5 cups, behind the laptop lid
    g = R.add(Z.grinder(FX)); y = M.seat_y(g)
    R.add(S.Fn(lambda c, t: M.glow(c, *g.world(t, g.joints(t)['head']), r=170, color=M.COLD, k=0.45)), z=1)  # screen light on him
    g.key(0, x=FX, y=y, dir=1)

    def on_keys(base, lift_b=0, lift_a=0, nb=352, na=320):
        p = K.arm_to(g, base, nb, KEY_Y - lift_b, 'b', FX, y)
        return K.arm_to(g, p, na, KEY_Y - lift_a, 'a', FX, y)

    tired = seated(lean=18, head=24)
    # slow, heavy typing that keeps slowing down
    for k, tt in enumerate((0.0, 0.35, 0.75, 1.2)):
        g.key(tt, pose=on_keys(tired, 10 if k % 2 == 0 else 0, 0 if k % 2 == 0 else 10))
    # the head sinks, hands slide off the keys to rest on the desk edge
    g.key(1.55, pose=on_keys(seated(lean=22, head=40), 0, 0, 330, 300))
    g.key(1.95, pose=on_keys(seated(lean=22, head=50), 0, 0, 312, 284), e='in')               # head nearly on the keys
    # snaps up: the one fast move of the beat
    snap = on_keys(seated(lean=2, head=-6), 16, 10, 336, 306)
    g.key(2.08, pose=snap, e='out')
    g.key(2.45, pose=on_keys(seated(lean=4, head=-2), 14, 8, 338, 308))                # a beat of stillness
    # drags himself back in and keeps going, a bit faster, forcing it
    g.key(2.7, pose=on_keys(seated(lean=16, head=20)))
    for k in range(1, 6):
        tt = 2.7 + k * 0.2
        g.key(tt, pose=on_keys(seated(lean=16, head=20), 10 if k % 2 else 0, 0 if k % 2 else 10))
    return sc
