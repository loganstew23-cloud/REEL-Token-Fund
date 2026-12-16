"""Extras for beats 5-6 of THE HOUSE (render agent q3). Same look as motiv.py / house.py: grey outlines, dark fills, light
figures. All coordinates are STAGE-LOCAL (floor 1500, house x 0..900) unless a name says world.
- arm_to(): 2-bone IK so a hand lands exactly on a keyboard / a laptop lid / a door (no floating hands).
- typing(): hands on the keys, one lifting at a time.   lid_tip(): top edge of an M.laptop lid at open_.
- wall_chart(): bare line chart like M.chart but on an ABSOLUTE 0..1 scale, so both houses compare honestly.
- tick(): key a prop's 't' so time-driven props (M.zzz, house door knock rings) animate inside a Prop.
- walk_hold(): walk with the legs cycling but the upper body held (carrying something, head down).
- knock_rings(): soft knock rings at a knuckle (the house door's ring style, placed at the hand).
- carried(): HS.kid_drawing held at a hand, then set down at a spot and left there.
- door_spill(): cold screen light leaking under a shut door onto the floor.
- blanket_fn() + sleeper_head(): two people asleep in the house bed (heads on the pillow end, a duvet over them)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S, M, HS = Z.S, Z.M, Z.HS
import skia

R = math.radians
LAPTOP_X = 760
KEY_Y = M.DESK_TOP - 18                    # hand centre resting on the laptop keyboard


def _pose(p):
    if isinstance(p, str): return dict(S.POSES[p])
    if isinstance(p, tuple): return dict(S.POSES[p[0]], **p[1])
    return dict(p)


def _joints(fig, pose):
    tmp = S.Fig(0, y=0, h=fig.h); tmp.T['pose'] = S.Track(_pose(pose)); return tmp.joints(0)


def arm_to(fig, pose, wx, wy, which='b', x=None, y=None, d=1):
    """Copy of pose with arm `which` bent so its hand sits at stage point (wx, wy). x, y = feet position, d = facing."""
    pose = _pose(pose)
    x = fig.T['x'].at(0) if x is None else x; y = fig.T['y'].at(0) if y is None else y
    j = _joints(fig, pose); shx, shy = j['sh']
    tx, ty = (wx - x) * d, (wy - y)
    Lu = Lf = 0.15 * fig.h; dx, dy = tx - shx, ty - shy
    dist = max(1.0, min(Lu + Lf - 0.5, math.hypot(dx, dy)))
    pt = math.atan2(dx, dy)
    al = math.acos(max(-1, min(1, (Lu * Lu + dist * dist - Lf * Lf) / (2 * Lu * dist))))
    pu = pt - al                                                  # elbow hangs below the reach line
    ex, ey = shx + Lu * math.sin(pu), shy + Lu * math.cos(pu)
    pf = math.atan2(tx - ex, ty - ey)
    ln = R(pose['lean']) * 0.3
    pose['s' + which] = math.degrees(pu - ln); pose['e' + which] = math.degrees(pf - pu)
    return pose


def auto_keys(fig, base, x, y, reach=(124, 136), cap=798):
    """Key x positions for both hands: almost a full arm's reach from the shoulder, so the elbows stay above the desk."""
    j = _joints(fig, base); sx = x + j['sh'][0]
    return (min(cap - 12, sx + reach[0]), min(cap, sx + reach[1]))


def typing(fig, x, y, t0, t1, period, base, keys=None, lift=10):
    """Hands on the keyboard (IK), one lifting at a time, from t0 to t1."""
    keys = keys or auto_keys(fig, base, x, y)
    n = max(1, int(round((t1 - t0) / period)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n; up = i % 2
        p = arm_to(fig, base, keys[1], KEY_Y - (lift if up == 0 and i < n else 0), 'b', x, y)
        p = arm_to(fig, p, keys[0], KEY_Y - (lift if up == 1 and i < n else 0), 'a', x, y)
        fig.key(t, pose=p)


def on_keys(fig, base, x, y, keys=None):
    keys = keys or auto_keys(fig, base, x, y)
    return arm_to(fig, arm_to(fig, base, keys[1], KEY_Y, 'b', x, y), keys[0], KEY_Y, 'a', x, y)


def lid_tip(lx, open_, y=M.DESK_TOP, f=1.0):
    """Point on the lid of M.laptop(x=lx) at open_, a fraction f of the way from the hinge to the top edge."""
    hx, hy = lx + 55, y - 10; a = R(180 - 80 * open_)
    return hx + math.cos(a) * 95 * f, hy - math.sin(a) * 95 * f


def wall_chart(c, x, y, vals=(0, 1), p=1.0, s=1.0, w=260, h=180, color=M.GREEN, a=1.0, **_):
    """Bare line chart (x,y = bottom-left, w x h), values on a fixed 0..1 scale; p = how much is drawn; s = line weight."""
    c.drawLine(x, y - h, x, y, M._ol(5 * s, a)); c.drawLine(x, y, x + w, y, M._ol(5 * s, a))
    n = len(vals)
    pts = [(x + 16 + i * (w - 32) / (n - 1), y - 14 - max(0, min(1, v)) * (h - 24)) for i, v in enumerate(vals)]
    k = max(0.0, min(1.0, p)) * (n - 1); pa = skia.Path(); pa.moveTo(*pts[0]); tip = pts[0]
    for i in range(1, n):
        f = min(1.0, k - (i - 1))
        if f <= 0: break
        tip = (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f); pa.lineTo(*tip)
    c.drawPath(pa, M._ol(9 * s, a, color))
    c.drawCircle(tip[0], tip[1], 10 * s, S._fill(color, a))


def desk_cups(c, spots, y=M.DESK_TOP, a=1.0, **_):
    for x in spots: M._rr(c, x - 14, y - 36, 28, 36, 5, a, '#e9ebef', M.LINE, 3)


def tick(prop, dur=Z.DUR):
    tr = prop.T.setdefault('t', S.Track(0.0)); tr.set(0, 0.0, 'linear'); tr.set(dur, float(dur), 'linear'); return prop


def walk_hold(fig, t0, t1, x1, upper, step=0.32):
    """Walk from the current x at t0 to x1 by t1: legs cycle, arms/torso/head stay as in `upper` (a pose dict)."""
    x0 = fig.T['x'].at(t0); d = 1 if x1 >= x0 else -1
    fig.key(t0, x=x0, dir=d, e='linear'); fig.key(t1, x=x1, e='linear')
    n = max(2, int(round((t1 - t0) / step))); up = _pose(upper)
    for i in range(n + 1):
        legs = S.POSES['walk_a' if i % 2 == 0 else 'walk_b']
        p = dict(up); p.update({k: legs[k] * 0.8 for k in ('hl', 'kl', 'hr', 'kr')})
        if i == n: p.update({k: S.POSES['stand'][k] for k in ('hl', 'kl', 'hr', 'kr')})
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, p, 'inout')
    return fig


def knock_rings(fig, keys, side=1, scale=0.8):
    """Soft knock rings at the front hand of fig. keys = [(t, strength)] keyed track."""
    tr = S.Track(0.0)
    for t, v in keys: tr.set(t, v)
    def draw(c, t):
        k = tr.at(t)
        if k <= 0.01: return
        kx, ky = fig.hand(t, 'b'); kx += side * 14
        ph = (t * 2.6) % 1.0
        for i in range(2):
            q = (ph + i * 0.5) % 1.0; r = (14 + 22 * q) * scale; al = k * (1 - q)
            c.drawArc(skia.Rect.MakeXYWH(kx - r, ky - r, 2 * r, 2 * r), 90 - side * 90 - 50, 100, False, M._ol(4, al, S.INK))
    return S.Fn(draw)


def carried(fig, t_set, spot, t_blend=0.18, off=(10, -6), which='a', a_keys=None):
    """HS.kid_drawing held at fig's hand until t_set - t_blend, eased onto `spot` (x, y centre) by t_set, left there."""
    def draw(c, t):
        def held(tt):
            hx, hy = fig.hand(tt, which); return hx + off[0] * fig.T['dir'].at(tt), hy + off[1]
        if t >= t_set: x, y = spot
        elif t > t_set - t_blend:
            k = S.ease((t - (t_set - t_blend)) / t_blend); hx, hy = held(t); x, y = hx + (spot[0] - hx) * k, hy + (spot[1] - hy) * k
        else: x, y = held(t)
        HS.kid_drawing(c, x, y)
    return S.Fn(draw)


def door_spill(x=450, k=1.0, kt=None):
    """Cold light leaking under the shut interior door: a thin bright line at its foot and a soft pool on the floor."""
    def draw(c, t):
        kk = k if kt is None else kt.at(t)
        if kk <= 0.01: return
        c.drawLine(x - 68, S.FLOOR - 5, x + 68, S.FLOOR - 5, M._ol(7, 0.95 * kk, '#c9d4ff'))
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x - 75, S.FLOOR), 260,
            [skia.Color4f(*S.rgb(M.COLD), 0.5 * kk).toColor(), skia.Color4f(*S.rgb(M.COLD), 0).toColor()]))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 320, S.FLOOR - 420, 320 - 75, 426))     # the bedroom side only (left of the door)
        c.scale(1, 0.5); c.translate(0, S.FLOOR); c.drawCircle(x - 75, S.FLOOR, 260, g); c.restore()
    return S.Fn(draw)


def _smooth(pa, pts):
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        pa.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)


def pillow(c, x, y, a=1.0, **_):                                  # a second pillow like M.bed's (x = left, y = top)
    M._rr(c, x, y, 80, 32, 14, a, '#e9ebef', M.LINE, 4)


def blanket_fn(x0, x1, top, breath, humps=()):
    """Duvet over the bed (M.bed top BED_TOP) from x0 (tucked under the chins) to x1 (foot end), top edge at `top`.
    humps = [(x, px)] soft rises (shoulders, hips, knees). breath(t) 0..1 lifts the first hump a few px."""
    def draw(c, t):
        b = breath(t); bot = M.BED_TOP + 46
        pa = skia.Path(); pa.moveTo(x0 + 6, bot)
        pa.quadTo(x0 - 8, top + 34, x0 + 6, top + 10)
        pts = [(x0 + 6, top + 10)]
        for i, (hx, hp) in enumerate(humps): pts.append((hx, top - hp - (6 * b if i == 0 else 2 * b)))
        pts += [(x1 - 26, top + 18), (x1 - 4, M.BED_TOP - 2)]
        _smooth(pa, pts)
        pa.quadTo(x1 + 6, M.BED_TOP + 10, x1 + 4, bot)
        pa.quadTo((x0 + x1) / 2, bot + 6, x0 + 6, bot); pa.close()
        c.drawPath(pa, S._fill('#3a3b42')); c.drawPath(pa, M._ol(6))
        fl = skia.Path(); fl.moveTo(x0 + 50, M.BED_TOP + 6); fl.quadTo((x0 + x1) / 2, M.BED_TOP + 14, x1 - 24, M.BED_TOP + 4)
        c.drawPath(fl, M._ol(4, 0.35))
    return S.Fn(draw)


def sleeper_head(fig, x, y, neck_to, breath=None, bob=2.0, color=S.INK, ring=None):
    """A sleeper's head (fig's own head size + line width) at (x, y), with a short neck line running to neck_to
    (under the duvet). breath(t) bobs it a hair. color: a slightly darker ink for the one lying further back;
    ring = colour of a thin outline that separates a front head from the one behind it."""
    rh = 0.105 * fig.h; lw = max(4.0, 0.026 * fig.h)
    def draw(c, t):
        dy = -bob * breath(t) if breath else 0
        c.drawLine(x, y + dy, neck_to[0], neck_to[1] + dy, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw,
                   StrokeCap=skia.Paint.kRound_Cap, Color4f=S.col(color)))
        if ring: c.drawCircle(x, y + dy, rh + lw / 2 + 3, S._fill(ring))
        c.drawCircle(x, y + dy, rh + lw / 2, S._fill(color))
    return S.Fn(draw)
