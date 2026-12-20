"""Extras for beats 5-6 (render agent q3). Same look as motiv.py: grey outlines, dark fills, few props.
- arm_to(): 2-bone IK so a hand lands exactly on a keyboard / a laptop lid (no floating hands).
- lid_tip(): where the top edge of an M.laptop lid is for a given open_.
- wall_chart(): bare line chart like M.chart but on an ABSOLUTE scale (0..1 of the board), so two panels compare honestly.
- blanket_fn(): duvet over a sleeper, gentle breathing rise.
- desk_cups(): n empty cups placed around the laptop without covering it."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S, M = Z.S, Z.M
import skia

R = math.radians


def _joints(fig, pose):
    tmp = S.Fig(0, y=0, h=fig.h); tmp.T['pose'] = S.Track(dict(pose)); return tmp.joints(0)


def arm_to(fig, pose, wx, wy, which='b', x=None, y=None, d=1, s=1.0):
    """Return a copy of pose (dict or POSES name or (name, tweaks)) with arm `which` bent so its hand sits at world (wx, wy).
    x, y = the figure's world feet position at that moment (default: its first keyed values); d = facing dir."""
    if isinstance(pose, str): pose = dict(S.POSES[pose])
    elif isinstance(pose, tuple): pose = dict(S.POSES[pose[0]], **pose[1])
    else: pose = dict(pose)
    x = fig.T['x'].at(0) if x is None else x; y = fig.T['y'].at(0) if y is None else y
    j = _joints(fig, pose); shx, shy = j['sh']
    tx, ty = (wx - x) / (s * d), (wy - y) / s
    Lu = Lf = 0.15 * fig.h; dx, dy = tx - shx, ty - shy
    dist = max(1.0, min(Lu + Lf - 0.5, math.hypot(dx, dy)))
    pt = math.atan2(dx, dy)                                       # 0 = straight down, + = forward
    al = math.acos(max(-1, min(1, (Lu * Lu + dist * dist - Lf * Lf) / (2 * Lu * dist))))
    pu = pt - al                                                  # elbow hangs below the reach line
    ex, ey = shx + Lu * math.sin(pu), shy + Lu * math.cos(pu)
    pf = math.atan2(tx - ex, ty - ey)
    ln = R(pose['lean']) * 0.3
    pose['s' + which] = math.degrees(pu - ln); pose['e' + which] = math.degrees(pf - pu)
    return pose


def lid_tip(lx, open_, y=M.DESK_TOP):
    """Top edge of the lid of M.laptop(x=lx) at open_ (0 closed .. 1 open)."""
    hx, hy = lx + 55, y - 10; a = R(180 - 80 * open_)
    return hx + math.cos(a) * 95, hy - math.sin(a) * 95


def wall_chart(c, x, y, vals=(0, 1), p=1.0, s=1.0, color=M.GREEN, a=1.0, **_):
    """Bare line chart on the wall (x,y = bottom-left), values on a fixed 0..1 scale;
    p = how much is drawn (0..1). A small dot marks the live tip of the line."""
    w, h = 260 * s, 180 * s
    c.drawLine(x, y - h, x, y, M._ol(5 * s, a)); c.drawLine(x, y, x + w, y, M._ol(5 * s, a))
    n = len(vals)
    pts = [(x + 20 * s + i * (w - 40 * s) / (n - 1), y - 18 * s - max(0, min(1, v)) * (h - 30 * s)) for i, v in enumerate(vals)]
    k = max(0.0, min(1.0, p)) * (n - 1); pa = skia.Path(); pa.moveTo(*pts[0]); tip = pts[0]
    for i in range(1, n):
        f = min(1.0, k - (i - 1))
        if f <= 0: break
        tip = (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f); pa.lineTo(*tip)
    c.drawPath(pa, M._ol(9 * s, a, color))
    c.drawCircle(tip[0], tip[1], 9 * s, S._fill(color, a))


def desk_cups(c, spots, y=M.DESK_TOP, a=1.0, **_):
    """Empty cups (same look as M.coffee_cups) at the given x centres."""
    for x in spots: M._rr(c, x - 14, y - 36, 28, 36, 5, a, '#e9ebef', M.LINE, 3)


def _smooth(pa, pts):
    """Continue path pa from pts[0] through all pts with a smooth Catmull-Rom curve."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        pa.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)


def blanket_fn(x0, x1, top, breath, hip=None):
    """Duvet over a sleeper lying on a bed (M.bed): from x0 (tucked under the chin) to x1 (the foot end), top edge at
    `top`, draping over the mattress side. breath(t) -> 0..1 lifts the chest part a few px (slow breathing).
    hip = (x, bump px) a soft rise where the hip/knees are."""
    def draw(c, t):
        b = breath(t); ch = 7 * b                                   # chest rise in px
        bot = M.BED_TOP + 70                                        # hangs just past the mattress side
        pa = skia.Path(); pa.moveTo(x0 + 8, bot)
        pa.quadTo(x0 - 6, top + 40, x0 + 6, top + 12)               # tucked under the chin
        hx_, hb = hip if hip else ((x0 + x1) / 2, 0)
        pts = [(x0 + 6, top + 12), (x0 + 48, top - 4 - ch), (hx_ - 80, top + 5 - ch * 0.3), (hx_, top - hb),
               (x1 - 34, top + 14), (x1 - 6, M.BED_TOP - 6)]          # shoulder (breathes), waist, hip, legs, feet
        _smooth(pa, pts)
        pa.quadTo(x1 + 4, M.BED_TOP + 10, x1 + 2, bot)
        pa.quadTo((x0 + x1) / 2, bot + 6, x0 + 8, bot); pa.close()
        c.drawPath(pa, S._fill('#34363d')); c.drawPath(pa, M._ol(6))
        fl = skia.Path(); fl.moveTo(x0 + 70, M.BED_TOP + 4); fl.quadTo((x0 + x1) / 2, M.BED_TOP + 14, x1 - 30, M.BED_TOP + 2)
        c.drawPath(fl, M._ol(4, 0.35))                              # the mattress edge felt through the duvet
    return S.Fn(draw)


def head_world(fig, pose, x, y, d=1, s=1.0):
    """World centre + radius of the head for a pose dict at feet (x, y)."""
    j = _joints(fig, pose); hx, hy = j['head']
    return x + hx * s * d, y + hy * s, j['rh'] * s


def hands_behind_head(fig, pose, x, y, lift=135):
    """Leaning back, hands laced behind the head. The solid head hides any hand, so the upper arms point forward-up
    (elbows clear of the head) and the forearms fold back into the head. Angles set directly (IK picks the hidden elbow)."""
    if isinstance(pose, tuple): pose = dict(S.POSES[pose[0]], **pose[1])
    pose = dict(pose); ln = pose['lean'] * 0.3
    hx, hy, rh = head_world(fig, pose, x, y); j = _joints(fig, pose); shx, shy = x + j['sh'][0], y + j['sh'][1]
    Lu = 0.15 * fig.h
    for w, up in (('b', lift), ('a', lift - 10)):
        ex, ey = shx + Lu * math.sin(R(up)), shy + Lu * math.cos(R(up))
        fdir = math.degrees(math.atan2(hx - 0.2 * rh - ex, hy - ey))
        pose['s' + w] = up - ln; pose['e' + w] = (fdir - up + 180) % 360 - 180
    return pose
