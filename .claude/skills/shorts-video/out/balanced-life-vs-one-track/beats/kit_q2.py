"""Extras for beats 3-4 (render agent q2). Only builds on sets.py / motiv.py; edits nothing shared."""
import math
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S, M = Z.S, Z.M
skia = Z.skia
_ol, _rr = Z._ol, Z._rr

def room_mix(a, b, k):
    """Room palette k of the way from a to b (the cold room dims a little more every beat)."""
    def hx(c): return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)
    return {n: hx(S.mixc(a[n], b[n], k)) for n in a}

# ------------------------------------------------------------------------------------------------ a door people fit through
DOOR_W, DOOR_H = 176, 640           # figures are 500-560 tall: a real door is ~1.15x a person

def door_rect(x, w=DOOR_W, h=DOOR_H): return (x - w / 2, S.FLOOR - h, w, h)

def door_open_rect(x, open_, hinge='R', w=DOOR_W, h=DOOR_H):
    """The part of the doorway not covered by the swinging panel (where a person in the doorway can be seen)."""
    x0, y0, _, _ = door_rect(x, w, h); pw = w * (1 - 0.86 * open_)
    return (x0, y0, w - pw, h) if hinge == 'R' else (x0 + pw, y0, w - pw, h)

def tall_door(c, x, open_=0.0, hinge='R', inside='#0b0d14', spill=0.0, a=1.0, **_):
    """Outlined door in the back wall (x = centre, bottom on the floor). open_ 0..1 swings the panel to the hinge side.
    inside = colour seen through the open doorway; spill 0..1 = warm light falling out of it onto the floor."""
    x0, y0, w, h = door_rect(x)
    c.drawRect(skia.Rect.MakeXYWH(x0 - 12, y0 - 12, w + 24, h + 12), S._fill('#2a2c31', a))          # frame
    c.drawRect(skia.Rect.MakeXYWH(x0 - 12, y0 - 12, w + 24, h + 12), _ol(5, a))
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, w, h), S._fill(inside, a))                                 # doorway
    if spill > 0.01 and open_ > 0.02:
        ow = door_open_rect(x, open_, hinge)
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, y0), skia.Point(0, S.FLOOR)], [S.col(M.WARM, 0.10 * spill * a), S.col(M.WARM, 0.32 * spill * a)]))
        c.drawRect(skia.Rect.MakeXYWH(*ow), g)
    pw = w * (1 - 0.86 * open_); px = x0 if hinge == 'L' else x0 + w - pw
    _rr(c, px, y0, pw, h, 6, a)
    for k in (0.08, 0.55):                                                                          # two plain inset panels
        if pw > 60: _rr(c, px + 22, y0 + h * k, pw - 44, h * 0.36, 6, a, M.BODY, '#4a4d55', 3)
    kx = px + 22 if hinge == 'R' else px + pw - 22
    if pw > 40: c.drawCircle(kx, y0 + h * 0.52, 8, S._fill(M.LINE, a))

def door_spill(c, x, open_=0.0, hinge='R', spill=1.0, a=1.0, **_):
    """Warm wedge of light on the floor in front of an open door (drawn above the floor, under people)."""
    k = spill * min(1.0, open_ * 1.5) * a
    if k <= 0.01: return
    ox, oy, ow, oh = door_open_rect(x, open_, hinge)
    g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(ox + ow / 2, S.FLOOR + 6), 300,
        [S.col(M.WARM, 0.30 * k).toColor(), S.col(M.WARM, 0).toColor()]))
    c.save(); c.scale(1, 0.3); c.translate(0, (S.FLOOR + 6) * (1 / 0.3 - 1)); c.drawCircle(ox + ow / 2, S.FLOOR + 6, 300, g); c.restore()
    g2 = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(ox + ow / 2, S.FLOOR - 250), 330,
        [S.col(M.WARM, 0.16 * k).toColor(), S.col(M.WARM, 0).toColor()]))
    c.drawCircle(ox + ow / 2, S.FLOOR - 250, 330, g2)

class Clipped:
    """Draw a figure clipped to a (keyed) rect while t < until (someone standing in a doorway, revealed as the door opens)."""
    def __init__(self, fig, rect_at, until, z=0): self.fig, self.rect_at, self.until, self.z = fig, rect_at, until, z
    def draw(self, c, t):
        if t < self.until:
            r = self.rect_at(t)
            if r[2] <= 1: return
            c.save(); c.clipRect(skia.Rect.MakeXYWH(*r)); self.fig.draw(c, t); c.restore()
        else: self.fig.draw(c, t)

# ------------------------------------------------------------------------------------------------ small props
def high_chair(c, x, seat=M.SEAT_Y - 60, back=1, a=1.0, **_):
    """Tall kid's chair: seat line at `seat`, back on the `back` side."""
    c.drawLine(x - 38, seat, x + 38, seat, _ol(8, a)); c.drawLine(x - 32, seat, x - 36, S.FLOOR, _ol(6, a)); c.drawLine(x + 32, seat, x + 36, S.FLOOR, _ol(6, a))
    c.drawLine(x - 34, seat + 70, x + 34, seat + 70, _ol(5, a))
    bx = x + back * 38; c.drawLine(bx, seat, bx, seat - 110, _ol(7, a))

def phone_flat(c, x, y=M.DESK_TOP, flip=0.0, lift=0.0, buzz=0.0, ping=0.0, glow=1.0, a=1.0, t=0, **_):
    """Phone lying on a desk, seen from the side (x = centre, y = desk top). flip 0 = screen up (lit top edge),
    1 = turned face down (dark). lift raises it (px). buzz 0..1 = it rattles on the desk + rings; ping 0..1 = a small
    red heart notification rises above it."""
    rot = 180 * S.ease(flip, 'inout'); dx = math.sin(t * 70) * 3 * buzz if lift < 2 else 0
    up = max(0.0, 1 - flip * 2)                                                     # screen faces up until halfway through the flip
    if up > 0.01 and glow > 0.01:
        M.glow(c, x, y - 40 - lift, r=170, color=M.COLD, k=0.9 * up * glow * a)
    c.save(); c.translate(x + dx, y - 6 - lift); c.rotate(rot)
    c.drawRoundRect(skia.Rect.MakeXYWH(-22, -6, 44, 12), 5, 5, S._fill('#0e0f11', a)); c.drawRoundRect(skia.Rect.MakeXYWH(-22, -6, 44, 12), 5, 5, _ol(3.5, a, S.INK))
    c.drawRoundRect(skia.Rect.MakeXYWH(-17, -8, 34, 5), 2, 2, S._fill('#b9c6ff' if glow > 0.01 else '#2a2b30', a))    # the screen side
    c.restore()
    if buzz > 0.01:
        for k in (1, 2):
            p = _ol(4, a * buzz * (0.95 - 0.3 * k), S.INK)
            for sgn in (-1, 1):
                cx = x + sgn * (34 + 14 * k)
                c.drawArc(skia.Rect.MakeXYWH(cx - 12 * k, y - 10 - 16 * k - lift, 24 * k, 32 * k), -40 if sgn > 0 else 140, 80, False, p)
    if ping > 0.01:
        bx, by = x + 12, y - 62 - lift - 10 * ping
        c.drawCircle(bx, by, 30, S._fill('#0e0f11', ping * a)); c.drawCircle(bx, by, 30, _ol(3.5, ping * a, '#b9c6ff'))
        S._heart(c, bx, by + 2, 0.42, ping * a, M.RED)

def hand_plates(fig, release, spots, z=4):
    """Two plates carried in the hands until `release`, then left on the table where they were put down.
    spots = ('a'|'b' hand per plate). Returns the Fn."""
    def at(t, w):
        hx, hy = fig.hand(min(t, release), w); return hx + (6 if w == 'b' else -4), min(M.TABLE_TOP, hy + 10)
    def draw(c, t):
        for w in spots:
            px, py = at(t, w)
            M.plate(c, px, py if t < release else M.TABLE_TOP, food=1.0)
    return S.Fn(draw, z=z)

# ------------------------------------------------------------------------------------------------ acting helpers
SIT_TYPE = ('sit', dict(lean=14, head=16, sa=36, ea=80, sb=42, eb=76))      # seated at the desk, hands on the keyboard

def type_keys(fig, t0, t1, base=SIT_TYPE, period=0.18, k0=0):
    """Small alternating finger/hand taps while typing (hands stay on the keys)."""
    n = max(1, int((t1 - t0) / period)); name, d = base
    for i in range(n + 1):
        dd = dict(d); k = (i + k0) % 2
        dd['ea'] = d['ea'] + (6 if k else -2); dd['eb'] = d['eb'] + (-2 if k else 6)
        fig.key(t0 + (t1 - t0) * i / n, pose=(name, dd))
    return fig

# ------------------------------------------------------------------------------------------------ exact hand placement (IK)
def reach(fig, x, y, base, target, arm='b', d=1, bend=1):
    """Return pose `base` (name, dict) with arm 'a'/'b' set so that hand lands on target (world x, y), for a figure standing
    at x, y facing d. Two-bone IK on the engine's own arm maths, so hands touch plates, shoulders and phones exactly."""
    name, kw = base if isinstance(base, tuple) else (base, {})
    pose = dict(S.POSES[name], **kw)
    tmp = S.Fig(x, y=y, h=fig.h); tmp.key(0, x=x, y=y, dir=d, pose=pose)
    j = tmp.joints(0); sx, sy = j['sh']
    Lu = Lf = 0.15 * fig.h; lean = math.radians(pose['lean']) * 0.3
    fx, fy = (target[0] - x) * d - sx, (target[1] - y) - sy
    dd = max(1e-3, min(Lu + Lf - 0.5, math.hypot(fx, fy)))
    th = math.atan2(fx, fy)                                         # angle from straight down, + toward the facing side
    al = math.acos(max(-1.0, min(1.0, (Lu * Lu + dd * dd - Lf * Lf) / (2 * Lu * dd))))
    ua = th - bend * al
    ex, ey = sx + math.sin(ua) * Lu, sy + math.cos(ua) * Lu
    fa = math.atan2(fx + sx - ex, fy + sy - ey)
    pose['s' + arm] = math.degrees(ua - lean); pose['e' + arm] = math.degrees(fa - ua)
    return (name, {k: v for k, v in pose.items()})

def calm_walk(fig, t0, t1, x1, steps=2, arms=8, end=None):
    """Unhurried walk: `steps` steps whose stride matches the distance (feet don't slide), small arm swing, no bounce.
    Ends in pose `end` (default 'stand'). Keys x linearly t0..t1 and faces the direction of travel."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    L = 0.42 * fig.h; half = abs(x1 - x0) / max(1, steps) / 2
    th = math.degrees(math.asin(max(-0.9, min(0.9, half / L))))
    fig.key(t0, x=x0, dir=d, e='linear').key(t1, x=x1, e='linear')
    for i in range(steps + 1):
        t = t0 + (t1 - t0) * i / steps
        if i == 0 or i == steps:
            continue
        sgn = 1 if i % 2 else -1
        fig.key(t, pose=('stand', dict(hl=-th * sgn, kl=4, hr=th * sgn, kr=4, sa=arms * sgn, ea=10, sb=-arms * sgn, eb=10, lean=2)))
    fig.key(t1, pose=end or 'stand')
    return fig
