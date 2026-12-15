"""Extras for beats 7-8 (render agent q4): wide 'Day 365' framing, overhead clapping, a sad head-down walk, sitting on
the floor hugging the knees, a flickering lamp, arm IK for a real handshake, and the full-width warm shop (panel F).
Poses stay local (passed as dicts), so other agents' kits can't clash with them."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S = Z.S

# ------------------------------------------------------------------------------------------------ extra poses
P = S.P
POSES = dict(
    clap_up_a=P(head=-12, sa=150, ea=22, sb=160, eb=8),                   # clapping over the head: hands together
    clap_up_b=P(head=-12, sa=128, ea=36, sb=172, eb=-14),                 # ... hands apart
    bow_deep=P(lean=38, head=16, sa=6, ea=4, sb=14, eb=6),                # thank-you bow, arms at the sides
    heart_hand=P(lean=-3, head=-4, sa=-6, ea=10, sb=48, eb=118),          # upright, hand on the chest
    look_down=P(lean=10, head=24, sa=-4, ea=8, sb=4, eb=8),
    look_up=P(lean=-8, head=-32, sa=-14, ea=14, sb=-6, eb=14),            # staring up at the lamp
    feel_counter=P(lean=14, head=20, sa=4, ea=8, sb=62, eb=10),           # hand out over the empty counter
    slump_deep=P(lean=30, head=32, sa=12, ea=8, sb=12, eb=8, hl=-2, kl=22, hr=4, kr=22),
    floor_sit=P(lean=8, head=42, sa=62, ea=34, sb=68, eb=30, hl=120, kl=110, hr=126, kr=116),  # on the floor, hugging knees
    walk_sad_a=P(hl=-16, kl=8, hr=18, kr=10, sa=10, ea=8, sb=-10, eb=8, lean=12, head=26),
    walk_sad_b=P(hl=18, kl=10, hr=-16, kr=8, sa=-10, ea=8, sb=10, eb=8, lean=12, head=26),
    beg_low=P(sb=30, eb=100, sa=24, ea=106, lean=16, head=34),            # asking: hands clasped at the chest, eyes down
    beg_up=P(sb=30, eb=100, sa=24, ea=106, lean=10, head=-4),             # asking, looking up at him
    offer=P(lean=4, head=6, sa=-8, ea=10, sb=58, eb=18),                  # hand held out, waiting
)

def pose(name, **kw):
    d = dict(POSES[name] if name in POSES else S.POSES[name]); d.update(kw); return d

# ------------------------------------------------------------------------------------------------ framing
def cam_for(zoom, cx=270):
    """Camera dict that keeps the floor line where the default camera has it (screen y ~1714) at any zoom."""
    return dict(zoom=zoom, cx=cx, cy=S.FLOOR - 564 / zoom)


# ------------------------------------------------------------------------------------------------ motion helpers
def walk_sad(fig, t0, t1, x1, step=0.36):
    """Slow walk with the head hanging (like Fig.walk, own leg poses)."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='linear')
    n = max(2, int((t1 - t0) / step))
    for i in range(n + 1):
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, pose('walk_sad_a' if i % 2 == 0 else 'walk_sad_b'), 'inout')
    return fig

def clap_up(fig, t0, t1, period=0.21, **kw):
    n = max(1, int((t1 - t0) / period))
    for i in range(n + 1):
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, pose('clap_up_a' if i % 2 == 0 else 'clap_up_b', **kw), 'inout')
    return fig

def _shoulder(h, p):
    tmp = S.Fig(0, h=h); tmp.key(0, pose=dict(p)); return tmp.joints(0)['sh']

def reach(fig, base, target, x, dir=1, arm='b', elbow='down'):
    """base pose (name or dict) with one arm solved by 2-link IK so its hand lands on target (world x, y) when the figure
    stands at x facing dir (engine angle convention: 0 = straight down, + = forward)."""
    p = pose(base) if isinstance(base, str) else dict(base)
    sh = _shoulder(fig.h, p)
    tx, ty = (target[0] - x) / dir, target[1] - S.FLOOR
    dx, dy = tx - sh[0], ty - sh[1]
    L = 0.15 * fig.h; d = min(math.hypot(dx, dy), 2 * L * 0.999)
    phi = math.atan2(dx, dy); al = math.acos(d / (2 * L)); lean = math.radians(p['lean']) * 0.3
    A, B = (phi - al, phi + al) if elbow == 'down' else (phi + al, phi - al)
    p['s' + arm] = math.degrees(A - lean); p['e' + arm] = math.degrees(B - A)
    return p

def arm_ik(h, p, rel, arm='b', elbow='down'):
    """Set arm 'a'/'b' of pose p so its hand sits at rel = (dx, dy) from the shoulder, in figure space (+x = facing)."""
    p = dict(p); L = 0.15 * h; dx, dy = rel; d = min(math.hypot(dx, dy), 2 * L * 0.999)
    phi = math.atan2(dx, dy); al = math.acos(d / (2 * L)); lean = math.radians(p['lean']) * 0.3
    A, B = (phi - al, phi + al) if elbow == 'down' else (phi + al, phi - al)
    p['s' + arm] = math.degrees(A - lean); p['e' + arm] = math.degrees(B - A); return p

def hand_on_heart(h, p):
    """Pose p with the front hand resting on the chest (IK), whatever the lean."""
    L = math.radians(p['lean']); d, f = 0.075 * h, 0.035 * h
    return arm_ik(h, p, (-math.sin(L) * d + math.cos(L) * f, math.cos(L) * d + math.sin(L) * f), 'b', 'up')   # elbow out front

def beg(h, up=False, **kw):
    """Humble asking pose: hands clasped low in front of the belly, head bowed (up=True: looking up at him)."""
    p = pose('beg_up' if up else 'beg_low', **kw); k = h / 560
    return arm_ik(h, arm_ik(h, p, (40 * k, 104 * k), 'a', 'down'), (47 * k, 98 * k), 'b', 'down')

def clap_poses(h, base='stand', at=(0.22, -0.07), spread=0.09, **kw):
    """Two poses for a side-view clap: a = hands together at `at` (x h, from the shoulder, in front of the chest),
    b = hands apart (back hand lower and further out, front hand higher and nearer), so the beat reads at phone size."""
    p = pose(base, **kw); ax, ay = at[0] * h, at[1] * h; sp = spread * h
    a = arm_ik(h, arm_ik(h, p, (ax - 2, ay + 4), 'a', 'down'), (ax, ay - 4), 'b', 'down')
    b = arm_ik(h, arm_ik(h, p, (ax + sp * 0.15, ay + sp * 0.8), 'a', 'down'), (ax - sp * 0.2, ay - sp * 0.9), 'b', 'down')
    return a, b

def clap(fig, t0, t1, period=0.21, **kw):
    """Clap from t0 to t1. The arms first fold up close to the chest (so they never sweep out through a neighbour)."""
    a, b = clap_poses(fig.h, **kw); n = max(1, int((t1 - t0) / period))
    fig.T['pose'].set(t0 - 0.07, dict(a, sa=22, ea=140, sb=26, eb=140), 'inout')
    for i in range(n + 1): fig.T['pose'].set(t0 + (t1 - t0) * i / n, dict(a if i % 2 == 0 else b), 'inout')
    return fig

def cord_top(P, x=230, y0=-1600, y1=-400, z=-10):
    """Lamp cord above the sets.lamp line (which starts at y -400): wide shots see higher, so the cord must reach the
    top of the frame instead of ending in mid-air."""
    return P.add(S.Fn(lambda c, t: c.drawLine(x, y0, x, y1 + 2, Z._ol(4))), z=z)

def flicker(prop, keys, field='on', scale=1.0):
    """Hard on/off lamp flicker: keys = [(t, value), ...] set with step easing."""
    for t, v in keys: prop.key(t, e='step', **{field: v * scale})
    return prop

# ------------------------------------------------------------------------------------------------ beat 7 layout (shared with beat 8's split part)
WIDE = cam_for(0.70, cx=300)          # beat 7: wide shot of the whole shop (a year has passed): visible x about -86..686
WIDE_END = cam_for(0.72, cx=300)      # slow push-in to here by the end of beat 7
LX = dict(owner=27, staff_a=304, staff_b=454, cust=600)    # owner faces right; his two workers + a customer face him
RX = dict(owner=250, sit=292)                             # right panel: rude owner start / where he slides down the counter
CHART = dict(x=262, y=650, s=1.3)                         # bare chart on the wall, between the lamp and the calendar
UP = (1.0, 1.35, 1.2, 1.9, 2.5, 2.3, 3.3, 4.4)
DOWN = (4.4, 4.0, 4.3, 3.2, 2.6, 2.8, 1.6, 0.6)

# ------------------------------------------------------------------------------------------------ full-width warm shop (panel F)
FX = dict(staff_a=105, staff_b=226, cust=340, good=492, good_to=598, rude_from=1190, rude=862)
def warm_shop_full(F, warmth=2.0, day=365):
    """The grateful owner's shop as one 1080-wide room, same look as the left shop: dark grey room, warm lamps (two,
    wider light), counter + register on the left where his team stands, the green chart and the day-365 calendar."""
    F.bg(0, Z.ROOM)
    for lx in (300, 780):
        cord_top(F, x=lx)
        F.add(S.Prop(Z.lamp, x=lx, y=560, on=1.0, color=Z.WARM, r=430 + 160 * max(0, warmth - 1)), z=-9)
        F.add(S.Prop(Z.floor_glow, x=lx, on=warmth, color=Z.WARM), z=-9)
    ch = F.add(S.Prop(Z.chart, x=372, y=650, vals=UP, s=1.0, color=Z.GREEN), z=-9); ch.T['t'] = S.Track(1.0)
    if day is not None: F.add(S.Prop(Z.cal, x=930, y=760, num=day, s=0.75), z=-9)
    F.add(S.Prop(Z.counter, x=190, y=1160, w=260), z=-6)
    F.add(S.Prop(Z.register, x=250, y=1160), z=-5)

# ------------------------------------------------------------------------------------------------ beat 7 panels
B = Z.BEAT
def hug_knees(h, p):
    """Pose p with both hands wrapped round the front of the knees (floor sitting)."""
    f = S.Fig(0, h=h); f.key(0, pose=dict(p)); j = f.joints(0); sh = j['sh']; kn = max((j['kl'], j['kr']), key=lambda k: k[0])
    p = arm_ik(h, p, (kn[0] + 0.02 * h - sh[0], kn[1] + 0.03 * h - sh[1]), 'a', 'down')
    return arm_ik(h, p, (kn[0] + 0.035 * h - sh[0], kn[1] - 0.005 * h - sh[1]), 'b', 'down')

def left7(L, o=0.0, until=0.0):
    """Beat 7 LEFT, keys shifted by o (beat 8 rebuilds the end state with o = -DUR; until = extra clapping time).
    Day 365, warmth 2: the green chart climbs; the owner bows to his two workers and a customer, who clap for him;
    he comes up with his hand on his heart and bows again; hearts rise."""
    Z.good_shop(L, day=365, warmth=2.0); cord_top(L)
    L.camera(o, **WIDE).camera(o + Z.DUR, **WIDE_END)
    ch = L.add(S.Prop(Z.chart, vals=UP, t=0.0, color=Z.GREEN, **CHART), z=-9)
    ch.T['t'].set(o + 0.15, 0.0); ch.T['t'].set(o + 2.3, 1.0)     # (Prop.key can't take 't')
    ow = L.add(Z.good_owner(LX['owner']), z=3); ow.key(o, dir=1, pose='stand')
    sa = L.add(Z.staff(LX['staff_a']), z=2); sb = L.add(Z.staff(LX['staff_b']), z=2); cu = L.add(Z.customer(LX['cust']), z=2)
    for f in (sa, sb, cu): f.key(o, dir=-1, pose='stand')
    H = ow.h; hh = hand_on_heart(H, pose('heart_hand')); bw = pose('bow_deep', lean=24, head=22); bw2 = hand_on_heart(H, dict(bw, lean=16, head=26))
    ow.key(o + B, pose='stand').key(o + B + 0.3, pose=bw, e='out')                                 # bow 1
    ow.key(o + 1.5, pose=dict(bw, head=26)).key(o + 1.85, pose=hh, e='back')                        # up, hand on heart
    ow.key(o + 2.25, pose=hh).key(o + 2.55, pose=bw2, e='out')                                      # bow 2, hand stays
    ow.key(o + 3.0, pose=dict(bw2, head=30)).key(o + 3.35, pose=hand_on_heart(H, pose('heart_hand', head=-4)), e='out')
    # they answer: claps start as the first bow lands, different phases so it doesn't look copy-pasted
    for f, t0, per, at in ((sa, 0.95, 0.21, (0.12, -0.21)), (sb, 1.03, 0.23, (0.14, -0.2)), (cu, 1.1, 0.2, (0.14, -0.2))):
        f.key(o + t0 - 0.16, pose='stand'); clap(f, o + t0, o + Z.DUR + until, period=per, head=-8, at=at, spread=0.08)
    for (hx, hy, t0) in ((360, 960, 1.25), (515, 975, 2.5)):
        h = L.add(S.Prop(Z.heart, x=hx, y=hy, s=0.0, a=0.0), z=5)
        h.key(o + t0, s=0.0, a=0.0).key(o + t0 + 0.3, s=1.1, a=1.0, e='back').key(o + t0 + 1.2, y=hy - 80, s=1.0, a=1.0)
    return dict(owner=ow, staff_a=sa, staff_b=sb, cust=cu)

def right7(R, o=0.0):
    """Beat 7 RIGHT: Day 365, no coins. The red chart falls; he feels the empty counter; the lamp flickers (he looks up),
    goes out on beat 3 (room goes dark); he slumps, steps back and sinks to the floor, hugging his knees."""
    Z.rude_shop(R, day=365, chill=0.5, coins_n=0); cord_top(R)
    R.room = S.Track(None); R.bg(o, Z.ROOM)                      # (rude_shop keys t=0; rebuild so an offset o works)
    R.camera(o, **WIDE).camera(o + Z.DUR, **WIDE_END)
    ch = R.add(S.Prop(Z.chart, vals=DOWN, t=0.0, color=Z.RED, **CHART), z=-9)
    ch.T['t'].set(o + 0.15, 0.0); ch.T['t'].set(o + 2.0, 1.0)
    lamp, glow = Z.find(R, Z.lamp), Z.find(R, Z.floor_glow)
    fk = [(0, .5), (B, .1), (B + .07, .6), (B + .14, .06), (B + .22, .45), (2 * B, .04), (2 * B + .06, .4),
          (2 * B + .12, 0.0), (2 * B + .2, .3), (2 * B + .26, .05), (2 * B + .33, .35), (3 * B, 0.0)]
    flicker(lamp, [(o + t, v) for t, v in fk]); flicker(glow, [(o + t, v) for t, v in fk], scale=0.8)
    R.bg(o + 3 * B - 0.02, Z.ROOM).bg(o + 3 * B + 0.25, Z.ROOM_DARK, e='out')
    ow = R.add(Z.rude_owner(RX['owner']), z=3)
    feel = reach(ow, 'feel_counter', (365, 1150), RX['owner'], 1)
    ow.key(o, dir=1, pose=feel).key(o + 0.25, pose=dict(feel, sb=feel['sb'] + 8))         # pats the empty spot
    ow.key(o + 0.45, pose=feel)
    ow.key(o + B + 0.02, pose=feel).key(o + B + 0.2, pose=pose('look_up'), e='back')        # first flicker: looks up
    ow.key(o + 2 * B, pose=pose('look_up')).key(o + 2 * B + 0.15, pose=pose('look_up', head=-38, lean=-12))
    ow.key(o + 3 * B, pose=pose('look_up', head=-38, lean=-12))
    ow.key(o + 3 * B + 0.3, pose=pose('slump_deep'), e='out')                                # lights out: he sags
    ow.key(o + 3 * B + 0.4, dir=1).key(o + 3 * B + 0.55, dir=-1)                             # turns his back to the counter
    ow.key(o + 3 * B + 0.4, x=RX['owner']).key(o + 4 * B + 0.15, x=RX['sit'])               # backs into it
    ow.key(o + 4 * B + 0.2, pose=pose('slump_deep'))
    sit = hug_knees(ow.h, pose('floor_sit'))
    ow.key(o + 5 * B + 0.05, pose=sit, e='out')                                                # slides down to the floor
    ow.key(o + Z.DUR, pose=hug_knees(ow.h, pose('floor_sit', head=48, lean=10)))
    return dict(owner=ow, lamp=lamp)
