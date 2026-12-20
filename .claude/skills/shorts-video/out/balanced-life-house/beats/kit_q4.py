"""Extras for beats 7-8 (render agent q4): seating that puts feet on the floor, arm IK, the kid's drawing as a keyed
prop that can lie by the door / ride in a hand / hang on a wall, a warm stairs glow, a cup in a hand."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sets as Z
import skia
S, M, HS = Z.S, Z.M, Z.HS

K = HS.K

def grown_kid(x=380):                      # "years later": the kid a little taller (290 -> 330)
    return S.Fig(x, h=330, name='kid')

def pose(name='stand', **kw):
    d = dict(S.POSES[name]); d.update(kw); return d

def _joints(h, p):
    f = S.Fig(0, h=h); f.key(0, pose=dict(p)); return f.joints(0)

def sit(fig, seat=M.SEAT_Y, tuck=0, hl=None, **kw):
    """(feet y, pose) for sitting with the hips on `seat`. Adults: thighs slope down so the feet stand on the floor
    (tuck = degrees the shins angle back under the seat; or give hl = thigh angle and the tuck is solved, which keeps
    the knees short of a facing neighbour's). Short legs (the kid) keep level thighs and dangle."""
    h = fig.h; L = 0.21 * h; D = S.FLOOR - (seat - 5)
    if hl is not None:
        ct = (D - L * math.cos(math.radians(hl))) / L
        if 0 < ct < 1: a, tuck = hl, math.degrees(math.acos(ct))
        else: hl = None
    if hl is None:
        c = (D - L * math.cos(math.radians(tuck))) / L
        a = math.degrees(math.acos(c)) if 0 < c < 1 else 88
        if a < 58: a, tuck = 86, 0                                      # legs too short to reach: dangle
    p = pose('sit', hl=a, kl=a + tuck, hr=a + 3, kr=a + 3 + tuck); p.update(kw)
    j = _joints(h, p)
    return seat - 5 - j['hip'][1], p

def ik(fig, p, target, which='b', flip=False):
    """Set the arm angles in pose p so that hand `which` reaches target (fig space: +x = facing side, y up = negative,
    origin = floor under the hips). Returns p."""
    j = _joints(fig.h, p); L = 0.15 * fig.h; lean = math.radians(p['lean'])
    sx, sy = j['sh']; vx, vy = target[0] - sx, target[1] - sy
    d = min(math.hypot(vx, vy), 2 * L - 0.5); phi = math.atan2(vx, vy); al = math.acos(d / (2 * L))
    sols = [(phi - al, phi + al), (phi + al, phi - al)]
    low = max(sols, key=lambda s: sy + math.cos(s[0]) * L)              # the elbow that hangs lower (natural)
    A, B = (min(sols, key=lambda s: sy + math.cos(s[0]) * L) if flip else low)
    p['s' + which] = math.degrees(A - lean * 0.3); p['e' + which] = math.degrees(B - A)
    return p

def to_fig(fig, x, y, t=0):
    """Stage point -> fig space of fig (as posed at t: x, y, dir)."""
    return ((x - fig.T['x'].at(t)) * fig.T['dir'].at(t), y - fig.T['y'].at(t))

class Drawing:
    """The kid's drawing. x, y = centre; rot = degrees; a = alpha; hold 0..1 = ride at fig's hand 'b' (or the mid
    of both hands when one=False), its centre dy below the hand (keyable)."""
    def __init__(self, x, y, rot=0.0, fig=None, z=2, one=True, dy=0.0):
        self.T = dict(x=S.Track(float(x)), y=S.Track(float(y)), rot=S.Track(float(rot)), a=S.Track(1.0), hold=S.Track(0.0),
                      dy=S.Track(float(dy)))
        self.fig, self.z, self.one = fig, z, one
    def key(self, t, e='inout', **kw):
        for n, v in kw.items(): self.T[n].set(t, float(v), e)
        return self
    def draw(self, c, t):
        a = self.T['a'].at(t)
        if a <= 0.01: return
        x, y, h = self.T['x'].at(t), self.T['y'].at(t), self.T['hold'].at(t)
        if self.fig is not None and h > 0.001:
            if self.one: hx, hy = self.fig.hand(t, 'b')
            else:
                (ax, ay), (bx, by) = self.fig.hand(t, 'a'), self.fig.hand(t, 'b'); hx, hy = (ax + bx) / 2, (ay + by) / 2
            x, y = x + (hx - x) * h, y + (hy + self.T['dy'].at(t) - y) * h
        c.save(); c.translate(x, y); c.rotate(self.T['rot'].at(t)); HS.kid_drawing(c, 0, 0, a); c.restore()

def stairs_glow(H, track):
    """Warm light running down the kitchen stairs, drawn above the room shade (panel level). track: 0..1."""
    def f(c, t):
        k = track.at(t)
        if k <= 0.01: return
        c.save(); c.translate(0, HS.GROUND - S.FLOOR * K); c.scale(K, K)
        c.clipRect(skia.Rect.MakeXYWH(14, HS.LOCAL_CEIL - 30, 420, S.FLOOR - HS.LOCAL_CEIL + 30))
        for i in range(7):
            u = i / 6; x = 40 + (185 - 40) * u; y = HS.LOCAL_CEIL + 40 + (S.FLOOR - 40 - HS.LOCAL_CEIL) * u
            M.glow(c, x, y, r=170, color=M.WARM, k=0.55 * k)
        c.restore()
    H.P.add(S.Fn(f), z=5)

class HandCup:
    """A white cup riding in a figure's hand (stage-local)."""
    def __init__(self, fig, which='a', z=3, s=0.75, dx=0, dy=12):
        self.fig, self.which, self.z, self.s, self.dx, self.dy = fig, which, z, s, dx, dy
        self.a = S.Track(1.0)
    def draw(self, c, t):
        a = self.a.at(t)
        if a <= 0.01: return
        x, y = self.fig.hand(t, self.which)
        M.cup(c, x + self.dx * self.fig.T['dir'].at(t), y + self.dy, s=self.s, a=a * self.fig.T['alpha'].at(t), t=t, steam=False)
