"""Helpers for beats 1-2 (render agent q1): pinned joints, stride-matched calm walks, typing, held props, room setup."""
import sys, os, math
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path: sys.path.insert(0, HERE)
import sets as Z
S, M, HS = Z.S, Z.M, Z.HS

ROOMS = ('bedroom', 'office', 'kitchen', 'living')

def pose(name='stand', **kw):
    d = dict(S.POSES[name]); d.update(kw); return d

def joint_offset(fig, t, joint):
    """World offset of a joint from the fig's (x, y) anchor at time t (scale, dir and rot applied)."""
    j = fig.joints(t)[joint]; s = fig.T['s'].at(t); d = fig.T['dir'].at(t); r = math.radians(fig.T['rot'].at(t))
    px, py = j[0] * s * d, j[1] * s
    return (px * math.cos(r) - py * math.sin(r), px * math.sin(r) + py * math.cos(r))

def pin(fig, t0, t1, joint, target, dt=1 / 30):
    """Dense linear x/y keys over [t0, t1] so `joint` follows target(t) (or a fixed (x, y)). Call after pose/rot keys."""
    n = max(2, int(round((t1 - t0) / dt)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        ox, oy = joint_offset(fig, t, joint)
        tx, ty = target(t) if callable(target) else target
        fig.T['x'].set(t, tx - ox, 'linear'); fig.T['y'].set(t, ty - oy, 'linear')

def lerp2(a, b, t0, t1, e='inout'):
    return lambda t: (a[0] + (b[0] - a[0]) * S.ease((t - t0) / (t1 - t0), e), a[1] + (b[1] - a[1]) * S.ease((t - t0) / (t1 - t0), e))

def walk(fig, t0, t1, x1, period=0.36, end=None, lean=3, arms=None):
    """Calm walk from x(t0) to x1; the stride is sized to the distance so the feet do not skate."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    n = max(1, int(round((t1 - t0) / period))); per = (t1 - t0) / n
    leg = 0.42 * fig.h * fig.T['s'].at(t0)
    amp = math.degrees(math.asin(min(0.6, abs(x1 - x0) / n / (2 * leg))))
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='linear')
    A = pose('stand', hl=-amp, kl=6, hr=amp, kr=10, sa=amp * 1.1, ea=18, sb=-amp * 1.1, eb=14, lean=lean)
    B = pose('stand', hl=amp, kl=10, hr=-amp, kr=6, sa=-amp * 1.1, ea=14, sb=amp * 1.1, eb=18, lean=lean)
    if arms:                                                     # keep some arm angles (e.g. a held mug) while walking
        A = dict(A, **arms); B = dict(B, **arms)
    for i in range(n):
        fig.T['pose'].set(t0 + per * (i + 0.5), dict(A if i % 2 == 0 else B), 'linear' if i else 'inout')
    if end is not None: fig.T['pose'].set(t1, dict(end) if isinstance(end, dict) else dict(S.POSES[end]), 'inout')
    return fig

def typing(fig, t0, t1, base, period=0.17, amp=7, seed=0):
    """Small alternating finger/forearm motion on a keyboard (base = pose dict)."""
    n = max(1, int((t1 - t0) / period))
    for i in range(n + 1):
        k = 1 if (i + seed) % 2 else -1; p = dict(base)
        p['eb'] = base['eb'] + amp * k; p['ea'] = base['ea'] - amp * k * 0.8
        p['sb'] = base['sb'] + 2 * k; p['sa'] = base['sa'] - 2 * k
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, p, 'inout')
    return fig

def held(stage, fig, draw, hand='b', t0=-1, t1=99, z=None, dx=0, dy=0):
    """Draw something at the fig's hand between t0 and t1. draw(c, x, y, t). z: above the fig for 'b', below for 'a'."""
    zz = (fig.z + (0.5 if hand == 'b' else -0.5)) if z is None else z
    def f(c, t):
        if t0 <= t < t1 and fig.T['alpha'].at(t) > 0.01:
            x, y = fig.hand(t, hand); draw(c, x + dx * fig.T['dir'].at(t), y + dy, t)
    return stage.add(S.Fn(f), z=zz)

def mug(s=0.55, steam=True):
    return lambda c, x, y, t: M.cup(c, x, y + 26 * s, s, t=t, steam=steam)

def table_cup(stage, x, s=0.55, steam=True, t0=-1, t1=99, z=-4):
    def f(c, t):
        if t0 <= t < t1: M.cup(c, x, M.TABLE_TOP, s, t=t, steam=steam)
    return stage.add(S.Fn(f), z=z)

def rooms(H, t, v, color=None):
    for r in ROOMS: H.light(r, t, v[r] if isinstance(v, dict) else v, color)

def windows(H, t, **kw):
    for r in ROOMS: H.windows[r].key(t, **kw)

class _ShadowFig(S.Fig):
    """A Fig whose floor shadow can be keyed off (T['shadow'] < 0.5), e.g. while lying or sitting on a bed."""
    def joints(self, t):
        if getattr(self, '_real_lift', None) is not None:
            fake = self.T['lift']; self.T['lift'] = self._real_lift
            try: return super().joints(t)
            finally: self.T['lift'] = fake
        return super().joints(t)
    def draw(self, c, t):
        if self.T['shadow'].at(t) >= 0.5: return super().draw(c, t)
        self._real_lift = self.T['lift']; self.T['lift'] = S.Track(1e4)
        try: super().draw(c, t)
        finally: self.T['lift'] = self._real_lift; self._real_lift = None

def shadow_keys(fig, *keys):
    """shadow_keys(fig, (0, 0), (1.8, 1)): floor shadow off/on (step) at those times."""
    fig.__class__ = _ShadowFig; fig._real_lift = None
    tr = S.Track()
    for t, v in keys: tr.set(t, float(v), 'step')
    fig.T['shadow'] = tr
    return fig
