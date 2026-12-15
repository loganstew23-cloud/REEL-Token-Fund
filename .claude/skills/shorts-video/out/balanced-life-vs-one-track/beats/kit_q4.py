"""Extras for beats 7-8 (render agent q4). Same look as motiv.py.
- arm_to(): 2-bone IK so a hand lands exactly on a shoulder, a desk edge or a laptop lid (no floating hands).
- lid_tip(): top edge of an M.laptop lid for a given open_.
- crash_chart(): bare wall line chart on a fixed 0..1 scale (same look as beat 5's) whose colour turns green -> red.
- desk_cups(): empty cups at given x centres.
- warm_tint(): the warm half of the beat-8 room (wall, trim, floor), soft edge at x = edge (keyable: spreads).
- crop(): draw a full-width panel's items inside a half panel (beat 8 opens from the split without a jump).
- follow_glow(): a soft light blob that follows a figure's chest."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sets as Z
S, M = Z.S, Z.M
import skia

R = math.radians


def _pose(p):
    if isinstance(p, str): return dict(S.POSES[p])
    if isinstance(p, tuple): return dict(S.POSES[p[0]], **p[1])
    return dict(p)


def joints(fig, pose):
    tmp = S.Fig(0, y=0, h=fig.h); tmp.T['pose'] = S.Track(_pose(pose)); return tmp.joints(0)


def arm_to(fig, pose, wx, wy, which='b', x=None, y=None, d=1, s=1.0, elbow=1):
    """Copy of pose with arm `which` bent so its hand sits at world (wx, wy). x, y = the figure's feet, d = facing dir.
    elbow=1: elbow hangs below the reach line (natural); -1: elbow above (arm over a shoulder)."""
    pose = _pose(pose)
    x = fig.T['x'].at(0) if x is None else x; y = fig.T['y'].at(0) if y is None else y
    j = joints(fig, pose); shx, shy = j['sh']
    tx, ty = (wx - x) / (s * d), (wy - y) / s
    Lu = Lf = 0.15 * fig.h; dx, dy = tx - shx, ty - shy
    dist = max(1.0, min(Lu + Lf - 0.5, math.hypot(dx, dy)))
    pt = math.atan2(dx, dy)
    al = math.acos(max(-1, min(1, (Lu * Lu + dist * dist - Lf * Lf) / (2 * Lu * dist))))
    pu = pt - al * elbow
    ex, ey = shx + Lu * math.sin(pu), shy + Lu * math.cos(pu)
    pf = math.atan2(tx - ex, ty - ey)
    ln = R(pose['lean']) * 0.3
    pose['s' + which] = math.degrees(pu - ln); pose['e' + which] = math.degrees(pf - pu)
    return pose


def point(fig, pose, name, x, y=S.FLOOR, d=1):
    """World position of joint `name` ('sh', 'neck', 'head', 'hip', ...) for a figure standing at x, y facing d."""
    j = joints(fig, pose); px, py = j[name]; return x + px * d, y + py


def lid_tip(lx, open_, y=M.DESK_TOP):
    hx, hy = lx + 55, y - 10; a = R(180 - 80 * open_)
    return hx + math.cos(a) * 95, hy - math.sin(a) * 95


def crash_chart(c, x, y, vals=(0, 1), p=1.0, s=1.0, red=0.0, a=1.0, **_):
    """Wall line chart (x,y = bottom-left) on a fixed 0..1 scale, p = how much is drawn, red 0..1 = green -> red.
    A dot marks the live tip."""
    w, h = 260 * s, 180 * s; col = S.mixc(M.GREEN, M.RED, max(0.0, min(1.0, red)))
    c.drawLine(x, y - h, x, y, M._ol(5 * s, a)); c.drawLine(x, y, x + w, y, M._ol(5 * s, a))
    n = len(vals)
    pts = [(x + 20 * s + i * (w - 40 * s) / (n - 1), y - 18 * s - max(0, min(1, v)) * (h - 30 * s)) for i, v in enumerate(vals)]
    k = max(0.0, min(1.0, p)) * (n - 1); pa = skia.Path(); pa.moveTo(*pts[0]); tip = pts[0]
    for i in range(1, n):
        f = min(1.0, k - (i - 1))
        if f <= 0: break
        tip = (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f); pa.lineTo(*tip)
    c.drawPath(pa, M._ol(9 * s, a, col))
    c.drawCircle(tip[0], tip[1], 9 * s, S._fill(col, a))


def desk_cups(c, spots, y=M.DESK_TOP, a=1.0, **_):
    for x in spots: M._rr(c, x - 14, y - 36, 28, 36, 5, a, '#e9ebef', M.LINE, 3)


def warm_tint(c, edge=540, soft=90, k=1.0, a=1.0, **_):
    """Paints the warm room colours (Z.ROOM_WARM) over a darker room, left of x = edge, fading out over +-soft px."""
    if k * a <= 0.01: return
    pal = Z.ROOM_WARM
    def band(y0, y1, colr):
        g = skia.GradientShader.MakeLinear([skia.Point(edge - soft, 0), skia.Point(edge + soft, 0)],
                                           [S.col(colr, k * a).toColor(), S.col(colr, 0).toColor()])
        c.drawRect(skia.Rect.MakeLTRB(-3000, y0, 4000, y1), skia.Paint(AntiAlias=True, Shader=g))
    band(-3000, S.FLOOR - 16, pal['wall']); band(S.FLOOR - 16, S.FLOOR, pal['trim']); band(S.FLOOR, 4000, pal['floor'])


def crop(full, dx):
    """Fn for a half panel that draws every item of the full panel `full`, shifted by dx (half-panel x = full x + dx)."""
    def f(c, t):
        c.save(); c.translate(dx, 0)
        for it in sorted(full.items, key=lambda o: o.z): it.draw(c, t)
        c.restore()
    return S.Fn(f)


def follow_glow(fig, k, r=260, color=M.WARM, dy=0.0, z=-1):
    """Soft light blob on a figure's chest; k(t) -> 0..1 strength."""
    def f(c, t):
        kk = k(t)
        if kk <= 0.01: return
        j = fig.joints(t); px, py = fig.world(t, ((j['hip'][0] + j['neck'][0]) / 2, (j['hip'][1] + j['neck'][1]) / 2))
        M.glow(c, px, py + dy, r=r, color=color, k=kk)
    return S.Fn(f, z)


def ramp(t, t0, t1, e='inout'):
    return S.ease((t - t0) / max(1e-6, t1 - t0), e)


def halo(fig, color='#17181b', w=9, a=0.9, z=None):
    """Dark ring just outside a figure's solid head, drawn right under the figure: where two light heads or a head and a
    limb overlap, the front one keeps a clean edge instead of melting into one blob."""
    def f(c, t):
        al = fig.T['alpha'].at(t) * a
        if al <= 0.01: return
        j = fig.joints(t); lw = max(4.0, 0.026 * fig.h); s = fig.T['s'].at(t)
        c.save(); c.translate(fig.T['x'].at(t), fig.T['y'].at(t)); c.rotate(fig.T['rot'].at(t)); c.scale(s * fig.T['dir'].at(t), s)
        c.drawCircle(j['head'][0], j['head'][1], j['rh'] + lw / 2 + w / 2, M._ol(w, al, color))
        c.restore()
    return S.Fn(f, fig.z - 0.5 if z is None else z)


def walk_legs(fig, t0, t1, x1, upper, step=0.32, legs=None):
    """Walk from the current x at t0 to x1 by t1 with only the legs cycling; the upper body holds `upper` (a pose dict:
    a hand on someone's shoulder, head up...). Faces the direction of travel unless the figure's dir is already keyed."""
    x0 = fig.T['x'].at(t0)
    fig.key(t0, x=x0, e='linear'); fig.key(t1, x=x1, e='linear')
    A = {k: S.POSES['walk_a'][k] for k in ('hl', 'kl', 'hr', 'kr')}; B = {k: S.POSES['walk_b'][k] for k in ('hl', 'kl', 'hr', 'kr')}
    n = max(2, int(round((t1 - t0) / step)))
    for i in range(n + 1):
        lg = (A if i % 2 == 0 else B) if 0 < i < n else {k: S.POSES['stand'][k] for k in A}
        up = upper(i / n) if callable(upper) else upper
        fig.T['pose'].set(t0 + (t1 - t0) * i / n, dict(up, **lg), 'inout')
    return fig
