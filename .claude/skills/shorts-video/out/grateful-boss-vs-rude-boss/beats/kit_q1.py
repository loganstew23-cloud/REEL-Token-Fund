"""Extras for beats 1-2 (render agent q1). Reusable: arm IK so hands really meet (handshake, pat, finger in the face),
a cup that is carried, dropped, falls, tips over and spills, a carry-walk, and a few extra poses."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S = Z.S
import skia

# ------------------------------------------------------------------------------------------------ extra poses
P = S.P
POSES = dict(
    trip=P(lean=34, head=-24, sa=128, ea=-12, sb=104, eb=-22, hl=-35, kl=55, hr=30, kr=8),        # stumbles forward: back foot kicks up, arms fly out
    oops=P(lean=6, head=12, sa=165, ea=120, sb=160, eb=125),                                         # both hands on the head
    cower=P(lean=-8, head=16, sa=125, ea=75, sb=118, eb=70, hl=-12, kl=16, hr=8, kr=16),             # shrinks back, forearms up in front of the face
    curl_cry=P(lean=18, head=32, sa=105, ea=135, sb=100, eb=140, hl=6, kl=30, hr=14, kr=30),          # hunched over, hands to face, knees bent
    curl_cry2=P(lean=22, head=36, sa=108, ea=132, sb=103, eb=137, hl=6, kl=36, hr=14, kr=36),         # (sob: alternate with curl_cry)
    stand_tall=P(lean=-4, head=-10, sa=-10, ea=8, sb=10, eb=8),                                      # straightened up, chin up
    stomp_a=P(lean=9, head=4, hl=-22, kl=28, hr=26, kr=8, sa=-30, ea=30, sb=-25, eb=35),            # angry storming steps
    stomp_b=P(lean=9, head=4, hl=26, kl=8, hr=-22, kr=28, sa=-30, ea=30, sb=-25, eb=35),
    fists=P(lean=8, head=4, sa=-28, ea=25, sb=-22, eb=30),                                           # tense: stiff arms pushed down and back
)

def pose(name, **kw):
    """Pose dict by name (kit first, then engine) with overrides. Kit poses are not registered globally, so other
    agents' kits can't clash with them."""
    d = dict(POSES[name] if name in POSES else S.POSES[name]); d.update(kw); return d

# ------------------------------------------------------------------------------------------------ arm IK
def _shoulder(h, p, lift=0.0):
    tmp = S.Fig(0, h=h); tmp.key(0, pose=dict(p)); tmp.T['lift'].set(0, lift)
    return tmp.joints(0)['sh']

def reach(fig, base, target, x, dir=1, arm='b', elbow='down', s=1.0, lift=0.0):
    """Pose = base (name or dict) with one arm solved so its hand lands on target (world x, y) when the figure stands at
    x facing dir. Two-link IK in the engine's angle convention (0 = straight down, + = forward)."""
    p = pose(base) if isinstance(base, str) else dict(base)
    sh = _shoulder(fig.h, p, lift)
    tx, ty = (target[0] - x) / (s * dir), (target[1] - S.FLOOR) / s
    dx, dy = tx - sh[0], ty - sh[1]
    L = 0.15 * fig.h; d = min(math.hypot(dx, dy), 2 * L * 0.999)
    phi = math.atan2(dx, dy); al = math.acos(d / (2 * L))
    lean = math.radians(p['lean']) * 0.3
    A, B = (phi - al, phi + al) if elbow == 'down' else (phi + al, phi - al)
    p['s' + arm] = math.degrees(A - lean); p['e' + arm] = math.degrees(B - A)
    return p

def head_at(fig, p, x, dir=1, s=1.0):
    """World centre of the head and its radius for pose p at x."""
    tmp = S.Fig(0, h=fig.h); tmp.key(0, pose=dict(p)); j = tmp.joints(0)
    return (x + j['head'][0] * s * dir, S.FLOOR + j['head'][1] * s), j['rh'] * s

def shoulder_at(fig, p, x, dir=1, s=1.0):
    tmp = S.Fig(0, h=fig.h); tmp.key(0, pose=dict(p)); j = tmp.joints(0)
    return (x + j['sh'][0] * s * dir, S.FLOOR + j['sh'][1] * s)

def hands_to_face(fig, base, x, dir=1, s=1.0):
    """base pose with both hands IK'd onto the front of the face (just outside the solid head, so they stay visible)."""
    p = pose(base) if isinstance(base, str) else dict(base)
    (hx, hy), rh = head_at(fig, p, x, dir, s)
    p = reach(fig, p, (hx + dir * rh * 1.05, hy + rh * 0.45), x, dir, 'b', s=s)
    return reach(fig, p, (hx + dir * rh * 0.95, hy + rh * 0.75), x, dir, 'a', s=s)

def hand_to_forehead(fig, base, x, dir=1, s=1.0):
    """base pose with the front hand IK'd onto the forehead, elbow low and in front (forearm visible): "oh no!"."""
    p = pose(base) if isinstance(base, str) else dict(base)
    (hx, hy), rh = head_at(fig, p, x, dir, s)
    return reach(fig, p, (hx + dir * rh * 1.02, hy - rh * 0.15), x, dir, 'b', s=s)

# ------------------------------------------------------------------------------------------------ carry-walk
def walk_carry(fig, t0, t1, x1, step=0.28, arm=None):
    """Walk like Fig.walk, but the arms keep a fixed carry pose (arm = dict(sb=.., eb=.., sa=.., ea=..))."""
    fig.walk(t0, t1, x1, step=step)
    if arm:
        for i, (t, v, e) in enumerate(fig.T['pose'].k):
            if t0 - 1e-6 <= t <= t1 + 1e-6: v = dict(v); v.update(arm); fig.T['pose'].k[i] = (t, v, e)
    return fig

def walk_calm(fig, t0, t1, x1, step=0.3, amp=0.55):
    """Unhurried walk: like Fig.walk, but shorter strides, small arm swing and an upright body."""
    fig.walk(t0, t1, x1, step=step)
    for i, (t, v, e) in enumerate(fig.T['pose'].k):
        if t0 - 1e-6 <= t <= t1 + 1e-6:
            v = dict(v)
            for n in ('hl', 'hr', 'kl', 'kr', 'sa', 'sb', 'ea', 'eb'): v[n] = v[n] * amp
            v['lean'] = 0.0; fig.T['pose'].k[i] = (t, v, e)
    return fig

# ------------------------------------------------------------------------------------------------ cup drop
SPILL = '#6b4528'

def mug(c, s=1.0, open_k=0.0, a=1.0, t=0.0, steam=True):
    """Cup in local space (bottom centre at 0,0, upright). open_k 0..1 fakes perspective on the mouth: 0 = rim seen
    edge-on, 1 = round opening full of coffee (used when it lies on its side, so it reads as a spilled cup, not a bag).
    The handle turns away (shrinks) as the opening shows."""
    w, h = 48 * s, 52 * s
    Z._rr(c, -w / 2, -h, w, h, 8 * s, a, '#e9ebef', Z.LINE, 4 * s)
    hk = 1.0 - open_k
    if hk > 0.05:
        c.drawArc(skia.Rect.MakeXYWH(w / 2 - 10 * s, -h + 8 * s, 22 * s * hk, 28 * s), -90, 180, False, Z._ol(5 * s, a, '#e9ebef'))
    if open_k > 0.02:
        ry = (3 + 12 * open_k) * s
        rc = skia.Rect.MakeXYWH(-w / 2 + 2 * s, -h - ry, w - 4 * s, 2 * ry)
        c.drawOval(rc, S._fill('#e9ebef', a)); c.drawOval(rc.makeInset(5 * s, 4 * s * open_k + 1), S._fill(SPILL, a))
        c.drawOval(rc, Z._ol(4 * s, a))
    if steam:
        for k in (-1, 1):
            pa = skia.Path(); x0 = k * 10 * s; ph = t * 6 + k
            pa.moveTo(x0, -60 * s)
            for i in range(1, 6): pa.lineTo(x0 + math.sin(ph + i) * 6 * s, -(60 + i * 9) * s)
            c.drawPath(pa, Z._ol(3.5 * s, 0.5 * a, '#e9ebef'))

class CupDrop:
    """A cup held in fig's front hand until t_rel, then it flies to land=(x, t) on the floor (pop-up speed vy, gravity
    solved so it lands exactly there and then: lands on a music hit), tips onto its side (tip = -1 mouth to the left,
    +1 to the right), shows the coffee in its mouth and spills a puddle. Coffee drops trail it while it flies."""
    def __init__(self, fig, t_rel, land, vy=-300, tip=-1, s=0.85, z=3):
        self.f, self.tr, self.tip, self.s, self.z = fig, t_rel, tip, s, z
        hx, hy = fig.hand(t_rel, 'b'); self.p0 = (hx, hy + 8 * s)
        self.xl, self.tl = land; dt = self.tl - self.tr
        self.vx = (self.xl - self.p0[0]) / dt; self.vy = vy
        self.g = 2 * (S.FLOOR - self.p0[1] - vy * dt) / (dt * dt)

    def pos(self, t):
        dt = min(max(0.0, t - self.tr), self.tl - self.tr)
        return self.p0[0] + self.vx * dt, self.p0[1] + self.vy * dt + self.g * dt * dt / 2

    def draw(self, c, t):
        s = self.s
        if t < self.tr:                                                           # held: bottom on the hand
            hx, hy = self.f.hand(t, 'b'); c.save(); c.translate(hx, hy + 8 * s); mug(c, s, 0, 1.0, t, True); c.restore(); return
        if t < self.tl:                                                           # flying, turning, coffee drops trail
            x, y = self.pos(t); k = (t - self.tr) / (self.tl - self.tr)
            for i, lag in enumerate((0.035, 0.07, 0.105)):
                if t - lag > self.tr:
                    dx, dy = self.pos(t - lag); c.drawCircle(dx - self.tip * 10, dy - 40 * s, (7 - 1.5 * i) * s, S._fill(SPILL, 0.9))
            c.save(); c.translate(x, y - 26 * s); c.rotate(self.tip * 70 * k); c.translate(0, 26 * s); mug(c, s, 0.3 * k, 1.0, t, False); c.restore()
            return
        k = S.ease(min(1.0, (t - self.tl) / 0.16), 'back')                       # tips over onto its side
        if t > self.tl + 0.06:                                                    # puddle grows out of the mouth
            kk = S.ease(min(1.0, (t - self.tl - 0.06) / 0.45), 'out'); w = 110 * s * kk
            mx = self.xl + self.tip * (24 * s + 52 * s)
            c.drawOval(skia.Rect.MakeXYWH(mx + self.tip * w * 0.4 - w / 2, S.FLOOR - 8 * s, w, 18 * s), S._fill(SPILL, 0.95))
        px = self.xl + self.tip * 24 * s                                          # pivot: bottom corner on the tip side
        c.save(); c.translate(px, S.FLOOR); c.rotate(self.tip * 90 * k); c.translate(-self.tip * 24 * s, 0)
        mug(c, s, min(1.0, 0.3 + 0.7 * k), 1.0, t, False); c.restore()

def pop(P, fn, x, y, t0, t1=None, s=1.0, rise=110, z=6, **kw):
    """Symbol (heart / anger) that pops in with overshoot at t0 and drifts up; fades at t1 (if given)."""
    pr = P.add(S.Prop(fn, x=x, y=y, s=0.0, a=0.0, **kw), z=z)
    pr.key(t0, s=0.0, a=0.0).key(t0 + 0.25, s=1.25 * s, a=1.0, e='back').key(t0 + 0.45, s=s, a=1.0)
    end = t1 if t1 is not None else Z.DUR
    pr.key(end, y=y - rise, s=s, a=1.0, e='out')
    if t1 is not None: pr.key(t1 + 0.25, a=0.0)
    return pr
