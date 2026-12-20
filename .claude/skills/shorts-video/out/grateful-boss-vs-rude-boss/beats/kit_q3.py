"""Extras for beats 5-6 (render agent q3): a wider framing that keeps the floor line, extra poses (passed as dicts, so
nothing global changes), a held-prop follower (cup / box / coin in a figure's hands), a 5-star row whose stars pop in
(or drain) one by one, an animated coin stack that loses coins with a little 'poof', and a full-size door that a
480 px worker fits through (the sets.py door is only 320 px tall)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S = Z.S
import skia

# ------------------------------------------------------------------------------------------------ framing
def cam(zoom=1.0, cx=280):
    """Camera that keeps the floor at the default screen height (y ~1714) at any zoom. zoom 1.0 -> visible x ~10..550."""
    return dict(zoom=zoom, cx=cx, cy=S.FLOOR - 564 / zoom)

# ------------------------------------------------------------------------------------------------ poses
P = S.P
POSES = dict(
    serve=P(lean=8, head=10, sa=52, ea=40, sb=62, eb=30),                 # both hands out low: handing over a cup
    take=P(lean=6, head=4, sa=50, ea=58, sb=58, eb=52),                   # both hands up to receive it
    hold_cup=P(lean=-2, head=6, sa=28, ea=96, sb=36, eb=96),              # cup held at the chest
    sip=P(lean=-6, head=-14, sa=12, ea=20, sb=58, eb=128),                # cup up at the mouth
    toast=P(lean=-5, head=-16, sa=-14, ea=20, sb=158, eb=6),              # cup raised high, happy
    look_up=P(lean=-2, head=-16),                                         # watching the stars fill
    cheer_v=P(sb=140, eb=-8, sa=-140, ea=8, head=-14, lean=-2),            # arms up in a wide V (reads past the big head)
    cheer_up=P(sb=174, eb=-4, sa=168, ea=-4, head=-14, lean=-2),           # both arms straight up (no poking the neighbours)
    wave_next=P(sb=160, eb=-8, head=-6, lean=-2),                         # high wave, hand well above the queue
    wave_next2=P(sb=148, eb=16, head=-6, lean=-2),                        # (forearm rocks back: hand stays high)
    open_arms=P(lean=-4, head=-8, sa=-48, ea=30, sb=58, eb=20),           # proud, welcoming
    clap_c=P(lean=2, head=-4, sa=40, ea=100, sb=52, eb=94),               # clapping close to the chest: hands together
    clap_d=P(lean=2, head=-4, sa=22, ea=104, sb=36, eb=102),              # ... hands apart
    shy=P(lean=6, head=18, sa=20, ea=40, sb=26, eb=40),                   # new kid: hands together low, head down
    cheer_hop=P(sb=165, eb=-10, sa=155, ea=-10, head=-14, hl=-14, kl=24, hr=12, kr=24),
    crouch=P(lean=5, head=6, hl=26, kl=48, hr=20, kr=44, sa=-24, ea=16, sb=-18, eb=16),  # small knee dip before a hop, arms back
    # rude owner, sitting on the counter edge (hips on the top, shins hanging down)
    perch=P(lean=16, head=14, hl=84, kl=84, hr=92, kr=92, sa=-30, ea=10, sb=58, eb=100),       # hunched, coin hand up
    perch_flick=P(lean=14, head=-12, hl=84, kl=74, hr=92, kr=100, sa=-30, ea=10, sb=88, eb=60),  # flicks the coin up
    perch_yawn=P(lean=-10, head=-30, hl=84, kl=92, hr=92, kr=84, sa=168, ea=-12, sb=172, eb=-20),
    perch_chin=P(lean=26, head=8, hl=84, kl=80, hr=92, kr=96, sa=40, ea=150, sb=62, eb=22),     # chin on back hand, coin hand on knee
    perch_look=P(lean=4, head=-26, hl=84, kl=88, hr=92, kr=88, sa=-30, ea=10, sb=58, eb=100),
    # rude owner, beat 6
    sneer=P(lean=-4, head=-10, sa=40, ea=110, sb=35, eb=120),            # arms crossed (as beat 1), chin up
    look_coins=P(lean=18, head=26, sa=-8, ea=10, sb=30, eb=30),
    grab_coins=P(lean=24, head=24, sa=-10, ea=14, sb=60, eb=34),          # reaching after the vanishing coins
    stunned=P(lean=-6, head=14, sa=-30, ea=40, sb=-26, eb=46, hl=-10, kl=4, hr=10, kr=4),
    carry=P(sb=44, eb=74, sa=40, ea=76, lean=6, head=6),                   # box held against the chest
    carry_look=P(sb=44, eb=74, sa=40, ea=76, lean=-2, head=-6),
)

def pose(name, **kw):
    d = dict(POSES[name] if name in POSES else S.POSES[name]); d.update(kw); return d

def bob(fig, t0, t1, names, period):
    """Fig.bob with local (dict) poses."""
    n = max(1, int(round((t1 - t0) / period)))
    for i in range(n + 1): fig.key(t0 + (t1 - t0) * i / n, pose=pose(names[i % len(names)]))
    return fig

def hop(fig, t, h=40, up=0.13, down=0.14):
    """Little jump: off the floor at t, peak at t+up, land at t+up+down."""
    fig.key(t, lift=0).key(t + up, lift=h, e='out').key(t + up + down, lift=0, e='in')
    return fig

def sit_on(fig, top_y):
    """lift that puts the hips of the 'perch' poses on a surface at world y top_y (stroke rests on the edge)."""
    fig.key(0, pose=pose('perch'))
    j = fig.joints(0); hip_now = fig.T['y'].at(0) + j['hip'][1]
    return hip_now - (top_y - 0.55 * max(4.0, 0.026 * fig.h))

# ------------------------------------------------------------------------------------------------ held props
class Held:
    """Draws a prop in someone's hands. plan = [(t_from, fig, mode, dx, dy)], mode 'both' (between the hands) / 'a' / 'b'.
    fn(c, x, y, ...) gets the bottom-centre point = hand point + (dx*dir, dy). alpha follows the holder's alpha."""
    def __init__(self, fn, plan, z=1, **kw):
        self.fn, self.plan, self.z, self.kw = fn, sorted(plan, key=lambda p: p[0]), z, kw
    def where(self, t):
        cur = self.plan[0]
        for p in self.plan:
            if t >= p[0]: cur = p
        _, f, mode, dx, dy = cur
        if mode == 'both':
            (ax, ay), (bx, by) = f.hand(t, 'a'), f.hand(t, 'b'); x, y = (ax + bx) / 2, (ay + by) / 2
        else:
            x, y = f.hand(t, mode)
        return x + dx * f.T['dir'].at(t), y + dy, f
    def draw(self, c, t):
        x, y, f = self.where(t); a = f.T['alpha'].at(t)
        if a <= 0.01: return
        kw = dict(self.kw)
        if self.fn is Z.cup: kw['t'] = t
        self.fn(c, x, y, a=a, **kw)

class Toss:
    """A coin in a hand that is flicked up and caught: tosses = [(t_release, t_catch, height)]."""
    def __init__(self, fig, tosses, which='b', s=0.8, z=1):
        self.f, self.tosses, self.w, self.s, self.z = fig, tosses, which, s, z
    def draw(self, c, t):
        for (t0, t1, h) in self.tosses:
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0); x0, y0 = self.f.hand(t0, self.w); x1, y1 = self.f.hand(t1, self.w)
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 4 * h * u * (1 - u)
                c.save(); c.translate(x, y - 16 * self.s); c.scale(max(0.12, abs(math.cos(u * math.pi * 3))), 1)   # spinning
                Z.coin(c, 0, 0, s=self.s); c.restore(); return
        x, y = self.f.hand(t, self.w); Z.coin(c, x, y - 16 * self.s, s=self.s)

# ------------------------------------------------------------------------------------------------ star row
def _star_path(cx, cy, s):
    pa = skia.Path()
    for k in range(10):
        r = (27 if k % 2 == 0 else 12) * s; ang = math.radians(-90 + k * 36)
        (pa.moveTo if k == 0 else pa.lineTo)(cx + r * math.cos(ang), cy + r * math.sin(ang))
    pa.close(); return pa

class StarRow:
    """5-star rating row (same look as sets.stars). fill_at[i] = time star i turns gold with a pop (None = never,
    -1 = gold from the start). drain_at[i] = time a gold star dims back to grey and sags."""
    def __init__(self, x, y, s=1.0, fill_at=(None,) * 5, drain_at=(None,) * 5, z=-8):
        self.x, self.y, self.s, self.fill_at, self.drain_at, self.z = x, y, s, fill_at, drain_at, z
    def draw(self, c, t):
        for i in range(5):
            cx = self.x + (i - 2) * 64 * self.s; cy = self.y; k = 0.0; sc = 1.0
            fa, da = self.fill_at[i], self.drain_at[i]
            if fa is not None:
                if fa < 0 or t >= fa:
                    u = 1.0 if fa < 0 else (t - fa) / 0.32
                    k = 1.0
                    if u < 1: sc = 1 + 0.55 * math.sin(math.pi * min(1, u)) * (1 - u * 0.4)
                    if 0 <= u < 1:                                       # little sparkle burst
                        for r in range(8):
                            ang = math.radians(r * 45 + 22); d0 = (30 + 46 * u) * self.s
                            p0 = (cx + math.cos(ang) * d0, cy + math.sin(ang) * d0); d1 = d0 + 14 * self.s * (1 - u)
                            c.drawLine(*p0, cx + math.cos(ang) * d1, cy + math.sin(ang) * d1, Z._ol(4 * self.s, 1 - u, Z.GOLD))
            if da is not None and t >= da:
                u = min(1.0, (t - da) / 0.45); k = 1 - S.ease(u, 'inout'); cy += 10 * S.ease(u, 'out')
                sc = 1 - 0.12 * math.sin(math.pi * u)
            pa = _star_path(cx, cy, self.s * sc)
            c.drawPath(pa, S._fill(S.mixc(Z.BODY, Z.GOLD, k))); c.drawPath(pa, Z._ol(3.5 * self.s, 1, Z.LINE))

# ------------------------------------------------------------------------------------------------ coin stack that shrinks
class CoinStack:
    """Gold coin stack like sets.coins, n0 coins, top coins leave at the times in `leave` (rise + fade, a 'poof')."""
    def __init__(self, x, y, n0=8, leave=(), s=0.9, z=-5):
        self.x, self.y, self.n0, self.leave, self.s, self.z = x, y, n0, sorted(leave), s, z
    def draw(self, c, t):
        gone = [tt for tt in self.leave if t >= tt]
        n_full = self.n0 - len(gone); s = self.s
        if n_full > 0: Z.coins(c, self.x, self.y, n=n_full, s=s)
        for j, tt in enumerate(gone):                                    # coin j-th to leave sat at index n0-1-j
            u = (t - tt) / 0.35
            if u >= 1: continue
            i = self.n0 - 1 - j; a = 1 - u; yy = self.y - (i + 1) * 13 * s - 70 * S.ease(u, 'out')
            rc = skia.Rect.MakeXYWH(self.x - 34 * s * (1 - 0.5 * u), yy, 68 * s * (1 - 0.5 * u), 20 * s)
            c.drawOval(rc, S._fill(Z.GOLD, a)); c.drawOval(rc, Z._ol(3.5 * s, a, '#9a7a14'))
            for r in (-1, 0, 1):                                         # puff lines
                c.drawLine(self.x + r * 30 * s, yy - 10 - 20 * u, self.x + r * 42 * s, yy - 26 - 30 * u, Z._ol(3, 0.6 * a, Z.LINE))

# ------------------------------------------------------------------------------------------------ a door people fit through
def big_door(c, x=105, y=S.FLOOR, open_=0.0, w=180, h=540, a=1.0, **_):
    """Same look as sets.door (dark frame, grey slab that folds open to the left), sized for the cast."""
    Z._rr(c, x - w / 2, y - h, w, h, 8, a, '#0c0d0f')
    ww = w * (1 - 0.86 * open_)
    if open_ > 0.02:                                                     # a sliver of cold street light in the gap
        c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + ww, y - h + 6, w - ww - 6, h - 12), S._fill('#3a4152', 0.55 * a * min(1, open_ * 2)))
    Z._rr(c, x - w / 2, y - h, ww, h, 8, a)
    c.drawCircle(x - w / 2 + ww - 22, y - h * 0.48, 8, S._fill(Z.LINE, a))

# ------------------------------------------------------------------------------------------------ arm IK + perching
def ik(fig, base, t=0.0, a=None, b=None, elbow='down', x=None, d=None):
    """Pose dict = base pose with arm 'a' and/or 'b' bent so the hand lands on a world point. x / d = the figure's x and
    dir at that key (default: its value at t)."""
    p = dict(base); h = fig.h; Lu = Lf = 0.15 * h; s = fig.T['s'].at(t)
    x = fig.T['x'].at(t) if x is None else x; d = fig.T['dir'].at(t) if d is None else d
    tmp = S.Fig(0, h=h); tmp.key(0, pose=dict(p)); tmp.T['lift'].set(0, fig.T['lift'].at(t))
    j = tmp.joints(0); sh = j['sh']; lean = math.radians(p['lean'])
    for arm, tgt in (('a', a), ('b', b)):
        if tgt is None: continue
        lx, ly = (tgt[0] - x) * d / s, (tgt[1] - fig.T['y'].at(t)) / s
        vx, vy = lx - sh[0], ly - sh[1]; dist = min(math.hypot(vx, vy), (Lu + Lf) * 0.995)
        phi = math.atan2(vx, vy); al = math.acos(dist / (Lu + Lf))
        t1, t2 = (phi - al, phi + al) if elbow == 'down' else (phi + al, phi - al)
        p['s' + arm] = math.degrees(t1 - 0.3 * lean); p['e' + arm] = math.degrees(t2 - t1)
    return p

def perch(fig, t, pd, top_y, e='inout', **kw):
    """Key a seated pose dict pd with the lift that rests the hips on a surface at world y top_y."""
    tmp = S.Fig(0, h=fig.h); tmp.key(0, pose=dict(pd)); j = tmp.joints(0)
    lift = (fig.T['y'].at(t) + j['hip'][1]) - (top_y - 0.5 * max(4.0, 0.026 * fig.h))
    fig.key(t, e=e, pose=pd, lift=lift, **kw); return fig

def to(fig, t, pd, tr=0.18, e='inout', **kw):
    """Hold the current pose until t-tr, then move into pose pd by t (keys must be added in time order per figure)."""
    t0 = max(0.0, t - tr)
    fig.T['pose'].set(t0, dict(fig.T['pose'].at(t0)), 'inout')
    if isinstance(pd, str): pd = pose(pd)
    fig.key(t, e=e, pose=pd, **kw); return fig

def perch_to(fig, t, pd, top_y, tr=0.18, e='inout'):
    t0 = max(0.0, t - tr)
    fig.T['pose'].set(t0, dict(fig.T['pose'].at(t0)), 'inout'); fig.T['lift'].set(t0, fig.T['lift'].at(t0), 'inout')
    return perch(fig, t, pd, top_y, e=e)

def ik_rel(fig, base, a=None, b=None, elbow='down', lift=0.0):
    """Like ik(), but the hand targets are given relative to the figure's own shoulder: (forward px, down px), in units
    of the figure's height (so one call works for every size). Good for claps and holds close to the chest."""
    p = dict(base); tmp = S.Fig(0, h=fig.h); tmp.key(0, pose=dict(p)); j = tmp.joints(0); sh = j['sh']
    tgt = {}
    for arm, v in (('a', a), ('b', b)):
        if v is not None: tgt[arm] = (sh[0] + v[0] * fig.h, sh[1] + v[1] * fig.h + S.FLOOR)
    tmp.T['y'].set(0, S.FLOOR)
    return ik(tmp, p, a=tgt.get('a'), b=tgt.get('b'), elbow=elbow, x=0, d=1)

def knee_point(fig, pd, t=0.0, which='l'):
    """World position of a knee for pose pd at fig's x/dir/lift at time t (to rest a hand on it)."""
    tmp = S.Fig(fig.T['x'].at(t), h=fig.h); tmp.key(0, pose=dict(pd), dir=fig.T['dir'].at(t), lift=fig.T['lift'].at(t))
    return tmp.world(0, tmp.joints(0)['k' + which])

def walk_keep(fig, t0, t1, x1, base, step=0.26):
    """Walk to x1 keeping the upper body of pose dict `base` (arms carrying a box, head down...): only the legs cycle."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='linear')
    n = max(2, int((t1 - t0) / step))
    for i in range(n + 1):
        lp = S.POSES['walk_a' if i % 2 == 0 else 'walk_b']
        p = dict(base); p.update({k: lp[k] for k in ('hl', 'kl', 'hr', 'kr')})
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, p, 'inout')
    return fig

class Layered:
    """Draws a figure into its own layer so a fade is clean (no darker overlaps where its strokes cross). Add this to the
    panel instead of the figure itself."""
    def __init__(self, fig, z=0): self.f, self.z = fig, z
    def draw(self, c, t):
        a = self.f.T['alpha'].at(t)
        if a <= 0.01: return
        if a >= 0.99: self.f.draw(c, t); return
        c.saveLayerAlpha(None, int(a * 255)); tr = self.f.T['alpha']; self.f.T['alpha'] = S.Track(1.0)
        self.f.draw(c, t); self.f.T['alpha'] = tr; c.restore()

def head_point(fig, pd, t=0.0, fwd=0.0, up=0.0):
    """World point on/around the head for pose pd (fwd/up in head radii), e.g. to put the hands on the head."""
    tmp = S.Fig(fig.T['x'].at(t), h=fig.h); tmp.key(0, pose=dict(pd), dir=fig.T['dir'].at(t)); j = tmp.joints(0)
    hx, hy = j['head']; return tmp.world(0, (hx + fwd * j['rh'], hy - up * j['rh']))
