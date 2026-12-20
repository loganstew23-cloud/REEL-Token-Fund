"""Extras for beats 3-4 (render agent q2): a few poses, a walk with a mood, props that ride in a figure's hands,
a coin that is flicked in an arc and lands flat on the floor."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S = Z.S
import skia

S.POSES.update({
    'q2_tap': S.P(sb=78, eb=82, sa=10, ea=20, lean=6, head=-4),                   # customer taps the owner's back (h 450, 100 px away)
    'q2_tap2': S.P(sb=68, eb=98, sa=10, ea=20, lean=4, head=-4),
    'q2_shoo': S.P(sb=128, eb=-12, sa=-10, ea=15, lean=-8, head=-12),          # arm up and out at the exit, chin up: "out!"
    'q2_flick_a': S.P(sb=-20, eb=142, sa=-6, ea=8, lean=-4, head=-10),          # coin cocked by the chest
    'q2_flick_b': S.P(sb=-4, eb=112, sa=-6, ea=8, lean=-6, head=-12),           # wrist snaps out, the coin flies
    'q2_look_down': S.P(lean=4, head=44, sa=4, ea=6, sb=6, eb=6),              # staring at something at his feet
    'q2_staff_take': S.P(sb=24, eb=94, sa=16, ea=96, lean=2),          # worker's hands out for the gift (h 480)
    'q2_staff_hold': S.P(sb=-2, eb=122, sa=-10, ea=122, head=4),                # worker hugs the gift to his chest (h 480)
    'q2_gift_up': S.P(sb=145, eb=15, sa=150, ea=10, lean=-8, head=-16),                    # gift held high over his head (h 480)
    'q2_clap_in_a': S.P(sb=20, eb=130, sa=14, ea=140, head=4),                  # claps close to the chest (h 560)
    'q2_clap_in_b': S.P(sb=24, eb=105, sa=4, ea=150, head=4),
    'q2_droop': S.P(lean=2, head=44, sa=2, ea=4, sb=4, eb=4, hl=-2, kl=12, hr=4, kr=12),   # head hangs, shoulders drop
    'q2_wait': S.P(sb=-16, eb=58, sa=-14, ea=50, head=-2),                      # hands folded low, waiting (h 480)
    'q2_hope': S.P(sb=35, eb=75, sa=28, ea=80, head=-4),                        # hands held together in front, waiting
    'q2_take': S.P(sb=36, eb=96, sa=26, ea=100),                 # both hands out to receive (customer, h 450)
    'q2_offer': S.P(sb=-2, eb=92, sa=-6, ea=90, lean=4, head=6),               # owner holds the cup out at waist height (h 560)
    'q2_hold_cup': S.P(sb=18, eb=124, sa=8, ea=128, head=4),                    # cup held close at the chest
    'q2_pick': S.P(sb=14, eb=126, sa=-6, ea=12, lean=10, head=12),              # owner lifts a cup off the counter (h 560)
    'q2_hold_cup_big': S.P(sb=4, eb=120, sa=-2, ea=118, head=4),                # owner carries the cup at his chest (h 560)
    'q2_stack_up': S.P(sb=120, eb=6, sa=6, ea=8, head=4, lean=-4),                              # (owner at stack x - 145: arm clears his head)           # rude owner: coin lifted over the stack
    'q2_stack_dn': S.P(sb=100, eb=30, sa=6, ea=8, head=8, lean=-4),           # ...and set down on top
    'tip': S.P(sb=48, eb=72, sa=10, ea=10, head=14, lean=4),                  # one hand up at the counter, waiting
})

def walk_mood(f, t0, t1, x1, step=0.28, **mods):
    """Like Fig.walk but every stride keeps a mood (e.g. head=26, lean=14 for a sad exit)."""
    x0 = f.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    f.key(t0, x=x0, dir=d, e='linear'); f.key(t1, x=x1, e='linear')
    n = max(2, int((t1 - t0) / step))
    for i in range(n + 1):
        f.T['pose'].set(t0 + (t1 - t0) * i / n, dict(S.POSES['walk_a' if i % 2 == 0 else 'walk_b'], **mods), 'inout')
    return f

def turn(f, t, to):
    """Turn round: holds the old facing until t, then snaps to `to` (a blend through dir 0 squashes the figure flat)."""
    f.key(t - 0.001, dir=-to); f.key(t, dir=to, e='step'); return f

def mid_hands(f, t, dy=0.0):
    (ax, ay), (bx, by) = f.hand(t, 'a'), f.hand(t, 'b')
    return (ax + bx) / 2, (ay + by) / 2 + dy

def _mix(p, q, k):
    k = S.ease(max(0.0, min(1.0, k)), 'inout'); return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)

def carried(draw, path, blend=0.15, z=1):
    """A prop handed along a path: path = [(t, where)], where = (x, y) fixed or a function t -> (x, y).
    From each entry's t on the prop follows that `where`, sliding over from the previous one in `blend` s."""
    at = lambda w, t: w(t) if callable(w) else w
    def pos(t):
        i = max([k for k, (tk, _) in enumerate(path) if tk <= t] or [0])
        cur = at(path[i][1], t)
        if i == 0 or t >= path[i][0] + blend: return cur
        return _mix(at(path[i - 1][1], t), cur, (t - path[i][0]) / blend)
    return S.Fn(lambda c, t: draw(c, t, *pos(t)), z=z)

STACK_X = 420          # beats 3-4: the rude owner's own coin stack, drawn in front of the till (z -4), so he can
                       # stand 145 px left of it with his arm clear of his head and still leave room for a visitor

def stacking(P, r, st, adds, n0, ox=-6):
    """Rude owner r adds one coin to stack prop st at each time in adds (stack_up 0.3 s before, stack_dn on the time).
    The coin rides his hand and is kept just above the stack top, so it never sinks into the stack."""
    for k, tk in enumerate(adds):
        r.key(tk - 0.3, pose='q2_stack_up').key(tk, pose='q2_stack_dn', e='back')
        st.key(tk - 0.01, n=n0 + k, e='step').key(tk, n=n0 + 1 + k, e='step')
    def draw(c, t):
        for tk in adds:
            if tk - 0.45 < t < tk:
                x, y = r.hand(t, 'b'); a = min(1.0, (t - tk + 0.45) / 0.12)
                top = st.T['y'].at(t) - st.T['n'].at(t) * 13 * 0.9
                flat_coin(c, x + ox, min(y + 4, top - 9), sq=0.3, s=1.53, a=a)
    P.add(S.Fn(draw, z=2))

def flat_coin(c, x, y, sq=0.3, s=1.0, a=1.0):
    """One gold coin seen at an angle: sq = 1 face-on, small = lying flat (x,y = centre)."""
    rc = skia.Rect.MakeXYWH(x - 20 * s, y - 20 * s * sq, 40 * s, 40 * s * sq)
    c.drawOval(rc, S._fill(Z.GOLD, a)); c.drawOval(rc, Z._ol(3.5 * s, a, '#9a7a14'))

def flicked_coin(t0, p0, t1, p1, peak=120, spin=7.0, s=1.0, rest_sq=0.32):
    """Coin leaves p0 at t0, arcs (peak px above the higher end) and lands at p1 at t1, bounces once, settles flat."""
    def draw(c, t):
        if t < t0: return
        if t < t1:
            k = (t - t0) / (t1 - t0); x = p0[0] + (p1[0] - p0[0]) * k
            top = min(p0[1], p1[1]) - peak
            y = (1 - k) ** 2 * p0[1] + 2 * k * (1 - k) * (2 * top - (p0[1] + p1[1]) / 2) + k * k * p1[1]
            flat_coin(c, x, y, sq=max(0.15, abs(math.cos((t - t0) * spin * math.pi))), s=s)
            return
        u = t - t1
        if u < 0.22:                                                       # one small bounce
            k = u / 0.22; y = p1[1] - 4 * 26 * k * (1 - k); x = p1[0] + 10 * k
            flat_coin(c, x, y, sq=max(0.15, abs(math.cos(u * 12))), s=s); return
        w = min(1.0, (u - 0.22) / 0.25)                                     # wobble down flat
        flat_coin(c, p1[0] + 10, p1[1], sq=rest_sq + (1 - w) * 0.25 * abs(math.sin(u * 30)), s=s)
    return S.Fn(draw, z=-1)                                               # behind the people: never over a head

def pop(P, x, y, t, s=1.2, rise=110, fn=None, dur=None, z=5):
    """A heart (or other icon) that pops in at t with overshoot, then drifts up and stays to the end of the beat."""
    h = P.add(S.Prop(fn or Z.heart, x=x, y=y, s=0.0, a=0.0), z=z)
    h.key(t, s=0.0, a=0.0).key(t + 0.25, s=s, a=1.0, e='back').key(dur or Z.DUR, y=y - rise, s=s * 0.9, a=1.0)
    return h
