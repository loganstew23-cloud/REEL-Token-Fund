"""Beat 6 (18.75-22.50 s): NIGHT.
LEFT  (balanced), 23:00, moon: the whole house is asleep. He and the partner in bed under one duvet, her head on his
      chest, slow breathing, soft z's, one low warm light in the bedroom. The laptop is shut. Total calm.
RIGHT (one-track), 3:00, moon: only the office glows; cold light leaks under the shut door. The kid comes to the door
      holding a drawing, stops, looks up, knocks softly twice. Waits. Nothing: he types on. The kid kneels, props the
      drawing against the door, stands, looks at it a moment, and walks away with the head down. In the office his head
      sinks, nodding off (he never even heard), snaps up, and he keeps typing."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
import kit_q3 as K
S, M, HS = Z.S, Z.M, Z.HS

FX = 600                                   # office chair hips (same as beat 5)
BREATH = 1.875                             # one slow breath = half the beat
DRAW_SPOT = (394, S.FLOOR - 44)            # the drawing propped against the foot of the office door (bedroom side): beat 7 keeps it here


def sit(**tw): return dict(S.POSES['sit'], **tw)


def lamps_off(H, rooms):
    for r in rooms: H.lamps[r].key(0, on=0.0); H.glows[r].key(0, on=0.0)


def build():
    sc = S.Scene(Z.DUR); D = Z.DUR
    breath = lambda t: 0.5 - 0.5 * math.cos(2 * math.pi * t / BREATH)
    # ================================================================ LEFT: the whole house asleep
    HL = Z.house(sc.L, 'L', sky=M.SKY_NIGHT, moon=1.0, hour=23)
    HL.clock.key(0, hour=23.0).key(D, hour=23.12, e='linear')
    HL.light('bedroom', 0, 0.9)                                                        # one low warm light
    for r in ('office', 'kitchen', 'living'): HL.light(r, 0, 0.34)
    lamps_off(HL, ('office', 'kitchen', 'living'))
    HL.lamps['bedroom'].key(0, on=0.5); HL.glows['bedroom'].key(0, on=0.9)
    HL.up.add(S.Prop(M.glow, x=200, y=1330, r=330, color=M.WARM, k=0.55), z=-2)         # bedside night light on the sleepers
    HL.props['laptop'].key(0, x=722, open_=0.0, glow=0.0)                               # shut since the morning (beat 5)
    up = HL.up
    me, her = Z.balanced(0), Z.partner(0)
    up.add(S.Prop(K.pillow, x=128, y=1346), z=-5)                                        # her pillow, just behind his
    up.add(K.sleeper_head(her, 168, 1304, (214, 1338), breath, color='#c9ccd3'), z=1)   # she lies behind him (further back)
    up.add(K.blanket_fn(150, 372, 1340, breath, humps=((200, 10), (268, 16), (326, 10))), z=2)
    up.add(K.sleeper_head(me, 104, 1322, (156, 1350), breath, bob=1.0, ring=HS.ROOM_BACK), z=3)
    K.tick(up.add(S.Prop(M.zzz, x=128, y=1210, a=0.0, t=0.0), z=5)).key(0, a=0.0).key(0.6, a=0.8).key(D, a=0.8)

    # ================================================================ RIGHT: 3 a.m.
    dv = Z.dim(6)
    HR = Z.house(sc.R, 'R', sky=M.SKY_NIGHT, moon=1.0, hour=3, light=dict(bedroom=dv, kitchen=dv, living=dv), cups=2)
    HR.clock.key(0, hour=3.0).key(D, hour=3.12, e='linear')
    for r in ('bedroom', 'kitchen', 'living'): HR.light(r, 0, dv)
    HR.light('office', 0, 1.0)
    lamps_off(HR, ('bedroom', 'kitchen', 'living'))
    up = HR.up
    up.add(K.door_spill(450), z=-3)                                                      # his screen light under the shut door
    # ---- the kid
    kid = up.add(Z.kid(222), z=1)
    hold = dict(S.POSES['stand'], sa=38, ea=78, sb=46, eb=74, head=6, lean=2)            # the drawing held to the chest
    kid.key(0, x=222, dir=1, pose=hold)
    K.walk_hold(kid, 0.0, 0.84, 336, hold, step=0.28)                                     # small, slow steps
    look = dict(hold, head=-12)
    kid.key(1.02, pose=look)                                                             # stops; looks up at the door
    kn = lambda d, h=look: K.arm_to(kid, h, 386 - d, 1286, 'b', 336, S.FLOOR)            # front knuckle at the door
    one = dict(look, sa=6, ea=8)                                                         # the drawing lowered to the side
    kid.key(1.1, pose=one)
    kid.key(1.26, pose=kn(0, one)).key(1.36, pose=kn(16, one)).key(1.46, pose=kn(0, one)).key(1.58, pose=kn(14, one))
    kid.key(1.72, pose=dict(look, sa=6, ea=8, sb=20, eb=30, head=-6))                  # hand comes down; listens
    wait = dict(look, sa=4, ea=6, sb=10, eb=20, head=10, lean=4)
    kid.key(1.98, pose=wait)                                                             # nothing. the head drops
    up.add(K.knock_rings(kid, [(1.2, 0.0), (1.26, 0.75), (1.34, 0.2), (1.46, 0.75), (1.54, 0.2), (1.7, 0.0)]), z=1.2)
    # kneels and props the drawing against the door
    crouch = dict(S.POSES['stand'], lean=34, head=18, hl=78, kl=104, hr=36, kr=96, sb=20, eb=20)
    t_set = 2.5
    hx, hy = DRAW_SPOT[0] - 10, DRAW_SPOT[1] + 6                                         # hand at the drawing's left edge
    kid.key(2.12, pose=K.arm_to(kid, dict(crouch, lean=18, hl=40, kl=50, hr=20, kr=40), hx - 8, hy - 40, 'a', 336, S.FLOOR))
    kid.key(t_set, pose=K.arm_to(kid, crouch, hx, hy, 'a', 336, S.FLOOR))
    kid.key(t_set + 0.14, pose=K.arm_to(kid, crouch, hx - 6, hy + 2, 'a', 336, S.FLOOR))  # lets go
    sad = dict(S.POSES['sad'], head=26, lean=8)
    kid.key(2.95, pose=sad)                                                              # stands slowly; looks at it
    kid.key(3.26, pose=dict(sad, head=32))
    kid.key(3.28, dir=1)
    K.walk_hold(kid, 3.3, D, 270, dict(sad, head=28, lean=10), step=0.3)               # walks away, head down
    up.add(K.carried(kid, t_set, DRAW_SPOT, t_blend=0.2, off=(10, -6), which='a'), z=1.5)
    # ---- him: tired typing straight through the knock, nods off, snaps up, types on
    g = up.add(Z.grinder(FX)); yg = M.seat_y(g)
    g.key(0, x=FX, y=yg, dir=1)
    tired = sit(lean=20, head=24)
    kb = K.auto_keys(g, tired, FX, yg)
    K.typing(g, FX, yg, 0.0, 2.1, 0.3, tired, keys=kb, lift=8)
    g.key(2.62, pose=K.on_keys(g, sit(lean=21, head=54), FX, yg, keys=kb), e='in')   # head sinks
    snap = K.on_keys(g, sit(lean=8, head=-6), FX, yg, keys=kb)
    g.key(2.72, pose=snap, e='out')                                                       # snaps up: the one fast move
    g.key(3.0, pose=K.on_keys(g, sit(lean=15, head=6), FX, yg, keys=kb))
    K.typing(g, FX, yg, 3.2, D, 0.22, tired, keys=kb, lift=8)
    return sc
