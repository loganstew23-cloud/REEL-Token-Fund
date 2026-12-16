"""Beats 3-4 kit (agent q2) for 'Balanced Life vs One Track: THE HOUSE'. Helpers only; no new prop looks.
- sit_fit: hips exactly on a seat AND feet on the floor (legs angled), instead of dangling feet (M.seat_y dangles adults ~28 units).
- walk: calm walk with a pose tweak (sad walk = head down, small swing).
- typing: steady typing loop for the one-track man (no reaction to anything).
- knock: forearm knocks synced to the door's knock rings.
- Clip: draw a figure clipped to a rect (people standing outside an open front door).
- heart_up: a small heart that rises and fades.
"""
import math, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path: sys.path.insert(0, HERE)
import sets as Z
import skia
S, M, HS = Z.S, Z.M, Z.HS

DUSK = '#5b4560'                   # 18:30 sky in the windows
FRONT_X0, FRONT_W, FRONT_H = 765, 130, 480   # front door frame (local)

def P(name='stand', **kw):
    d = dict(S.POSES[name]); d.update(kw); return d

def sit_fit(fig, seat=M.SEAT_Y, lift_at=0.0, **tw):
    """(pose, y) so the hips rest on `seat` and the feet touch the floor if the legs are long enough. If they are too short
    (a kid on a chair) the feet dangle: y stays on the floor and the body is raised with `lift` (keyed at lift_at), so the
    soft floor shadow stays on the floor instead of floating under the feet."""
    L = 0.21 * fig.h; need = S.FLOOR - (seat - 5)
    k = (need - L) / L
    if k <= 1.0:
        a = math.degrees(math.acos(max(math.cos(math.radians(88)), min(math.cos(math.radians(35)), k))))
        return P('sit', hl=a, kl=a, hr=a + 2, kr=a + 2, **tw), S.FLOOR
    a = 85.0
    y = (seat - 5) + math.cos(math.radians(a)) * L + L
    if lift_at is not None: fig.key(lift_at, lift=S.FLOOR - y)
    return P('sit', hl=a, kl=a, hr=a + 2, kr=a + 2, **tw), S.FLOOR

def walk(fig, t0, t1, x1, step=0.4, amp=1.0, tw=None, end=None):
    """Walk from x(t0) to x1; legs/arms swing scaled by amp; tw = pose tweak on every step; end = pose at t1 (held)."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='inout' if amp < 1 else 'linear')
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(1, n + 1):
        base = S.POSES['walk_a' if i % 2 else 'walk_b']
        p = {k: v * amp for k, v in base.items()}
        if tw: p.update(tw)
        if i == n and end is not None: p = end
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, p, 'inout')
    return fig

def typing(fig, t0, t1, base, period=0.13, amp=9):
    """Hands tapping on the keyboard from t0 to t1; base(t) -> pose dict (lets the lean drift)."""
    n = int((t1 - t0) / period)
    for i in range(n + 1):
        t = t0 + i * period; d = dict(base(t))
        s = 1 if i % 2 else -1
        d['eb'] += s * amp; d['ea'] -= s * amp * 0.8
        fig.T['pose'].set(t, d, 'inout')
    return fig

def knock(fig, t0, t1, up, down, rate=3.2):
    """Knuckle knocks: alternate pose `up` (fist back) and `down` (fist on the door) at `rate` knocks a second."""
    n = int((t1 - t0) * rate)
    for i in range(n):
        ta = t0 + i / rate
        fig.T['pose'].set(ta, dict(up), 'inout'); fig.T['pose'].set(ta + 0.45 / rate, dict(down), 'out')
    fig.T['pose'].set(t0 + n / rate, dict(up), 'inout')
    return fig

class Clip:
    """Draw obj clipped to rect_fn(t) -> (x, y, w, h) or None (no clip)."""
    def __init__(self, obj, rect_fn, z=0): self.obj, self.rect_fn, self.z = obj, rect_fn, z
    def draw(self, c, t):
        r = self.rect_fn(t)
        if r is None: self.obj.draw(c, t); return
        c.save(); c.clipRect(skia.Rect.MakeXYWH(*r)); self.obj.draw(c, t); c.restore()

def door_gap(front):
    """Rect of the open part of the front door (people outside show only through it)."""
    def f(t):
        op = front.T['open_'].at(t); ww = FRONT_W * (1 - 0.88 * op)
        x = FRONT_X0 + ww + 3
        return (x, S.FLOOR - FRONT_H + 6, max(0.0, FRONT_X0 + FRONT_W - 6 - x), FRONT_H + 20)
    return f

def heart_up(stage, x, y, t0, rise=150, dur=1.3, s=0.9):
    h = stage.add(S.Prop(M.heart, x=x, y=y, s=s * 0.6, a=0.0), z=5)
    h.key(0, y=y, a=0.0, s=s * 0.6).key(t0, y=y, a=0.0, s=s * 0.6)
    h.key(t0 + 0.25, a=1.0, s=s, e='out').key(t0 + dur * 0.7, a=1.0)
    h.key(t0 + dur, y=y - rise, a=0.0, e='out')
    return h

def find(stage, fn, x):
    """The furnished prop drawn by fn at local x (to move/hide a chair etc. inside one beat)."""
    for it in stage.items:
        if isinstance(it, S.Prop) and it.fn is fn and abs(it.T['x'].at(0) - x) < 1: return it
    raise KeyError((fn, x))

def reach(fig, pose, x, y, target, which='b', elbow=(0, 150), d=1):
    """Pose with arm `which` ('a'/'b') set so its hand lands on target (local x, y) for a figure standing at (x, y) facing d.
    Grid search over shoulder/elbow (elbow bends forward only, like a real arm)."""
    import copy
    f = S.Fig(x, y, h=fig.h); f.key(0, dir=d, lift=fig.T['lift'].at(0))
    best = None
    for sa in range(-40, 181, 4):
        for ea in range(elbow[0], elbow[1] + 1, 5):
            p = dict(pose); p['s' + which] = sa; p['e' + which] = ea
            f.T['pose'] = S.Track(p); hx, hy = f.hand(0, which)
            e = (hx - target[0]) ** 2 + (hy - target[1]) ** 2
            if best is None or e < best[0]: best = (e, p)
    return best[1]
