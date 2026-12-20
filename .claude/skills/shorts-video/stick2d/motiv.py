"""MOTIVATION kit (user 2026-12-15): minimal props + rooms for the 2D comparison style (stick2d, S.PLAIN=True).
Shared by every MOTIVATION video: dark grey rooms, light figures, few props, feeling from light + body language.
Import: sys.path to stick2d/, then `import stick2d as S, motiv as M`."""
import math
import skia
import stick2d as S

S.PLAIN = True
LINE = '#8d9099'               # prop outline grey (props stay quieter than the people)
BODY = '#2a2b30'               # prop fill (just lighter than the wall)
WARM, COLD = '#ffc46b', '#7f9cff'
RED, GOLD, GREEN = '#ff5a5f', '#f2c12e', '#46d17d'

# ------------------------------------------------------------------------------------------------ minimal props
def _ol(w=6, a=1.0, color=LINE):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join,
                      StrokeCap=skia.Paint.kRound_Cap, Color4f=S.col(color, a))
def _rr(c, x, y, w, h, r=12, a=1.0, fill=BODY, line=LINE, lw=6):
    rc = skia.Rect.MakeXYWH(x, y, w, h); c.drawRoundRect(rc, r, r, S._fill(fill, a)); c.drawRoundRect(rc, r, r, _ol(lw, a, line))

def counter(c, x=395, y=1160, w=300, a=1.0, **_):            # x = centre, y = top; stands on the floor
    _rr(c, x - w / 2, y, w, S.FLOOR - y, 14, a)

def register(c, x=345, y=1160, a=1.0, **_):                   # tiny till on the counter (x = centre, y = counter top)
    _rr(c, x - 45, y - 60, 90, 60, 8, a); _rr(c, x - 28, y - 95, 56, 30, 6, a)

def coins(c, x, y, n=6, s=1.0, a=1.0, **_):                    # stack of n gold coins (x,y = bottom centre)
    for i in range(int(round(n))):
        rc = skia.Rect.MakeXYWH(x - 34 * s, y - (i + 1) * 13 * s, 68 * s, 20 * s)
        c.drawOval(rc, S._fill(GOLD, a)); c.drawOval(rc, _ol(3.5 * s, a, '#9a7a14'))

def coin(c, x, y, s=1.0, a=1.0, **_):                          # one coin seen face-on (flying / tossed)
    c.drawCircle(x, y, 20 * s, S._fill(GOLD, a)); c.drawCircle(x, y, 20 * s, _ol(4 * s, a, '#9a7a14'))

def heart(c, x, y, s=1.0, a=1.0, **_):                         # small red heart floating up (no bubble)
    S._heart(c, x, y, s, a, RED)

def anger(c, x, y, s=1.0, a=1.0, **_):                         # red anger mark
    S._anger(c, x, y, s, a)

def cup(c, x, y, s=1.0, a=1.0, t=0, steam=True, **_):           # white cup (x,y = bottom centre)
    _rr(c, x - 24 * s, y - 52 * s, 48 * s, 52 * s, 8 * s, a, '#e9ebef', LINE, 4 * s)
    c.drawArc(skia.Rect.MakeXYWH(x + 14 * s, y - 44 * s, 22 * s, 28 * s), -90, 180, False, _ol(5 * s, a, '#e9ebef'))
    if steam:
        for k in (-1, 1):
            pa = skia.Path(); x0 = x + k * 10 * s; ph = t * 6 + k
            pa.moveTo(x0, y - 60 * s)
            for i in range(1, 6): pa.lineTo(x0 + math.sin(ph + i) * 6 * s, y - (60 + i * 9) * s)
            c.drawPath(pa, _ol(3.5 * s, 0.5 * a, '#e9ebef'))

def box(c, x, y, s=1.0, a=1.0, **_):                            # plain box (x,y = bottom centre)
    _rr(c, x - 50 * s, y - 80 * s, 100 * s, 80 * s, 6 * s, a); c.drawLine(x - 50 * s, y - 60 * s, x + 50 * s, y - 60 * s, _ol(4 * s, a))

def gift(c, x, y, s=1.0, a=1.0, **_):                           # small gift with a red ribbon
    _rr(c, x - 40 * s, y - 70 * s, 80 * s, 70 * s, 6 * s, a, '#e9ebef', LINE, 4 * s)
    c.drawRect(skia.Rect.MakeXYWH(x - 7 * s, y - 70 * s, 14 * s, 70 * s), S._fill(RED, a))
    c.drawRect(skia.Rect.MakeXYWH(x - 40 * s, y - 45 * s, 80 * s, 12 * s), S._fill(RED, a))

def cal(c, x, y, num=1, s=1.0, a=1.0, **_):                     # wall calendar: outlined page with a number (x,y = centre)
    _rr(c, x - 70 * s, y - 80 * s, 140 * s, 160 * s, 10 * s, a)
    c.drawLine(x - 70 * s, y - 40 * s, x + 70 * s, y - 40 * s, _ol(5 * s, a))
    S.text(c, str(num), x, y + 22 * s, (74 if len(str(num)) < 3 else 58) * s, S.INK, a)

def stars(c, x, y, filled=5, s=1.0, a=1.0, **_):                # 5-star rating row centred at x,y (gold = filled)
    for i in range(5):
        cx = x + (i - 2) * 64 * s; pa = skia.Path()
        for k in range(10):
            r = (27 if k % 2 == 0 else 12) * s; ang = math.radians(-90 + k * 36)
            (pa.moveTo if k == 0 else pa.lineTo)(cx + r * math.cos(ang), y + r * math.sin(ang))
        pa.close(); c.drawPath(pa, S._fill(GOLD if i < filled else BODY, a)); c.drawPath(pa, _ol(3.5 * s, a, LINE))

def chart(c, x, y, vals=(1, 2, 3), t=1.0, s=1.0, color=GREEN, a=1.0, **_):   # bare line chart, no board (x,y = bottom-left)
    w, h = 260 * s, 180 * s
    c.drawLine(x, y - h, x, y, _ol(5 * s, a)); c.drawLine(x, y, x + w, y, _ol(5 * s, a))
    n = len(vals); lo, hi = min(vals), max(vals); m = max(1e-6, hi - lo)
    pts = [(x + 20 * s + i * (w - 40 * s) / (n - 1), y - 20 * s - (v - lo) / m * (h - 40 * s)) for i, v in enumerate(vals)]
    k = max(0.0, min(1.0, t)) * (n - 1); pa = skia.Path(); pa.moveTo(*pts[0])
    for i in range(1, n):
        f = min(1.0, k - (i - 1))
        if f <= 0: break
        pa.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
    c.drawPath(pa, _ol(9 * s, a, color))

def door(c, x=110, y=S.FLOOR, open_=0.0, boards=0.0, a=1.0, **_):   # outlined door (x = centre, y = floor); boards 0..1
    w, h = 150, 320
    _rr(c, x - w / 2, y - h, w, h, 8, a, '#141518')
    ww = w * (1 - 0.85 * open_); _rr(c, x - w / 2, y - h, ww, h, 8, a)
    c.drawCircle(x - w / 2 + ww - 20, y - h / 2, 7, S._fill(LINE, a))
    for k, (yy, rot) in enumerate(((0.3, -12), (0.62, 10))):
        aa = a * max(0.0, min(1.0, boards * 2 - k))
        if aa > 0: c.save(); c.translate(x, y - h * yy); c.rotate(rot); _rr(c, -w * 0.62, -16, w * 1.24, 32, 4, aa, '#4a4c52'); c.restore()

def lamp(c, x=230, y=560, on=1.0, color=WARM, r=430, a=1.0, **_):  # hanging bulb + soft light pool; on 0..1
    c.drawLine(x, -400, x, y - 22, _ol(4, a))
    if on > 0.01:
        rr = skia.Color4f(*S.rgb(color), 0.0)
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r,
            [skia.Color4f(*S.rgb(color), 0.30 * on * a).toColor(), skia.Color4f(*S.rgb(color), 0.10 * on * a).toColor(), rr.toColor()], [0, 0.45, 1]))
        c.drawCircle(x, y, r, g)
    c.drawCircle(x, y, 22, S._fill(S.mixc(BODY, '#fff3d6' if color == WARM else '#e3e9ff', on), a)); c.drawCircle(x, y, 22, _ol(4, a))

def floor_glow(c, x=270, on=1.0, color=WARM, a=1.0, **_):        # pool of light on the floor under the lamp
    if on <= 0.01: return
    g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, S.FLOOR + 10), 320,
        [skia.Color4f(*S.rgb(color), 0.22 * on * a).toColor(), skia.Color4f(*S.rgb(color), 0).toColor()]))
    c.save(); c.scale(1, 0.35); c.translate(0, (S.FLOOR + 10) * (1 / 0.35 - 1)); c.drawCircle(x, S.FLOOR + 10, 320, g); c.restore()

# rooms: the same super dark grey on both sides; the light (lamp colour) tells them apart
ROOM = dict(wall='#1c1d20', floor='#232428', trim='#34363c')
ROOM_DARK = dict(wall='#111214', floor='#151619', trim='#222326')


# ------------------------------------------------------------------------------------------------ home / life props (2026-12-15)
SKY_DAY, SKY_DAWN, SKY_NIGHT = '#4f6f96', '#9c5f48', '#141a2b'

def window(c, x=110, y=520, w=170, h=230, sky=SKY_DAY, sun=0.0, moon=0.0, a=1.0, **_):
    """Outlined window (x = centre, y = top). sky colour + sun 0..1 (rises from the sill) + moon 0..1 (fades in)."""
    rc = skia.Rect.MakeXYWH(x - w / 2, y, w, h); c.save(); c.clipRect(rc)
    c.drawRect(rc, S._fill(sky if isinstance(sky, str) else sky, a))
    if sun > 0.01: c.drawCircle(x + 20, y + h - sun * h * 0.6, 34, S._fill('#ffd58a', a))
    if moon > 0.01:
        c.drawCircle(x + 25, y + 60, 26, S._fill('#e8ecf5', a * moon)); c.drawCircle(x + 38, y + 52, 22, S._fill(sky if isinstance(sky, str) else sky, a * moon))
    c.restore()
    c.drawRoundRect(rc, 8, 8, _ol(7, a)); c.drawLine(x, y, x, y + h, _ol(5, a)); c.drawLine(x - w / 2, y + h / 2, x + w / 2, y + h / 2, _ol(5, a))

def clock(c, x, y, hour=7.0, s=1.0, a=1.0, **_):                 # outlined wall clock; hour may be fractional
    c.drawCircle(x, y, 52 * s, S._fill(BODY, a)); c.drawCircle(x, y, 52 * s, _ol(6 * s, a))
    ha = math.radians(hour * 30 - 90); ma = math.radians((hour % 1) * 360 - 90)
    c.drawLine(x, y, x + math.cos(ha) * 26 * s, y + math.sin(ha) * 26 * s, _ol(7 * s, a, S.INK))
    c.drawLine(x, y, x + math.cos(ma) * 40 * s, y + math.sin(ma) * 40 * s, _ol(5 * s, a, S.INK))

def desk(c, x, w=280, a=1.0, **_):                               # work desk standing on the floor; top at FLOOR-230
    top = S.FLOOR - 230
    _rr(c, x - w / 2, top, w, 22, 6, a)
    for lx in (x - w / 2 + 18, x + w / 2 - 18): c.drawLine(lx, top + 22, lx, S.FLOOR, _ol(8, a))
DESK_TOP = S.FLOOR - 230

def laptop(c, x, y=DESK_TOP, open_=1.0, glow=1.0, r=380, a=1.0, t=0, **_):
    """Laptop on a desk (x = centre, y = desk top), screen faces left (-x). open_ 0..1 (closed..open); glow = cold screen light."""
    _rr(c, x - 60, y - 10, 120, 10, 3, a)                         # base
    hx, hy = x + 55, y - 10; L = 95
    lx, ly = hx + math.cos(math.radians(180 - 80 * open_)) * L, hy - math.sin(math.radians(180 - 80 * open_)) * L
    if glow > 0.01 and open_ > 0.5:
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point((hx + lx) / 2, (hy + ly) / 2), r,
            [skia.Color4f(*S.rgb(COLD), 0.34 * glow * a).toColor(), skia.Color4f(*S.rgb(COLD), 0).toColor()]))
        c.drawCircle((hx + lx) / 2, (hy + ly) / 2, r, g)
    c.drawLine(hx, hy, lx, ly, _ol(12, a, '#b9c6ff' if glow > 0.3 and open_ > 0.5 else LINE))

def chair(c, x, a=1.0, back=-1, **_):                            # simple chair; seat at FLOOR-130; back = -1 left side / 1 right
    sy = S.FLOOR - 130
    c.drawLine(x - 45, sy, x + 45, sy, _ol(9, a)); c.drawLine(x - 38, sy, x - 38, S.FLOOR, _ol(7, a)); c.drawLine(x + 38, sy, x + 38, S.FLOOR, _ol(7, a))
    bx = x + back * 45; c.drawLine(bx, sy, bx, sy - 150, _ol(8, a))
SEAT_Y = S.FLOOR - 130

def seat_y(fig, seat=None):
    """Feet y for fig so its hips rest on a seat line (default the chair's SEAT_Y; a bed edge: BED_TOP). Use with pose 'sit'."""
    return (SEAT_Y if seat is None else seat) - 5 + 0.2283 * fig.h * fig.T['s'].at(0)

def table(c, x, w=360, a=1.0, **_):                              # dining table; top at FLOOR-200
    top = S.FLOOR - 200
    _rr(c, x - w / 2, top, w, 20, 6, a)
    for lx in (x - w / 2 + 24, x + w / 2 - 24): c.drawLine(lx, top + 20, lx, S.FLOOR, _ol(8, a))
TABLE_TOP = S.FLOOR - 200

def plate(c, x, y=TABLE_TOP, food=1.0, a=1.0, **_):              # plate on the table (y = table top); food 0..1
    c.drawOval(skia.Rect.MakeXYWH(x - 38, y - 12, 76, 14), S._fill('#e9ebef', a))
    if food > 0.01: c.drawOval(skia.Rect.MakeXYWH(x - 20, y - 22 * food, 40, 20 * food), S._fill('#e0a458', a))

def bed(c, x, w=340, a=1.0, **_):                                # low bed; mattress top at FLOOR-110, pillow at the left end
    top = S.FLOOR - 110
    _rr(c, x - w / 2, top, w, 60, 10, a); c.drawLine(x - w / 2 + 10, top + 60, x - w / 2 + 10, S.FLOOR, _ol(8, a)); c.drawLine(x + w / 2 - 10, top + 60, x + w / 2 - 10, S.FLOOR, _ol(8, a))
    _rr(c, x - w / 2 - 8, top - 90, 18, 150, 6, a)                 # headboard
    _rr(c, x - w / 2 + 18, top - 30, 80, 32, 14, a, '#e9ebef', LINE, 4)
BED_TOP = S.FLOOR - 110

def dumbbell(c, x, y, s=1.0, rot=0, a=1.0, **_):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawLine(-34 * s, 0, 34 * s, 0, _ol(8 * s, a, S.INK))
    for k in (-1, 1): _rr(c, k * 34 * s - 9 * s, -20 * s, 18 * s, 40 * s, 4 * s, a, '#5a5d66', LINE, 3 * s)
    c.restore()

def phone(c, x, y, buzz=0.0, icon=None, screen=0.0, s=1.0, a=1.0, t=0, **_):   # phone (x,y = centre); buzz 0..1 shakes + rings; screen 0..1 = lit
    if s != 1.0: c.save(); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
    dx = math.sin(t * 70) * 5 * buzz
    _rr(c, x - 22 + dx, y - 38, 44, 76, 8, a, '#0e0f11', S.INK, 4)
    if screen > 0.01: c.drawRoundRect(skia.Rect.MakeXYWH(x - 16 + dx, y - 31, 32, 62), 5, 5, S._fill('#b9c6ff', screen * a))
    if buzz > 0.01:
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 16 + dx, y - 31, 32, 62), 5, 5, S._fill('#9fb3ff', 0.85 * buzz * a))
        for k in (1, 2):
            p = _ol(4, a * buzz * (0.9 - 0.3 * k), S.INK)
            for sgn in (-1, 1): c.drawArc(skia.Rect.MakeXYWH(x - 30 * k - 6 + dx, y - 30 * k, 60 * k + 12, 60 * k), 90 - sgn * 90 - 25, 50, False, p)
    if icon == 'heart' and buzz > 0.01: S._heart(c, x + dx, y, 0.35, a * buzz, RED)
    if s != 1.0: c.restore()

def glow(c, x, y, r=200, color=COLD, k=1.0, a=1.0, **_):        # soft light blob (screen light on a face, sun through a window)
    if k <= 0.01: return
    g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r,
        [skia.Color4f(*S.rgb(color), 0.35 * k * a).toColor(), skia.Color4f(*S.rgb(color), 0).toColor()]))
    c.drawCircle(x, y, r, g)

def zzz(c, x, y, a=1.0, t=0, **_):                               # rising sleep z's
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1.0
        S.text(c, 'z', x + k * 18 + ph * 20, y - ph * 120, 30 + 16 * k, S.INK, a * (1 - ph) * 0.9)

def coffee_cups(c, x, y=DESK_TOP, n=1, a=1.0, **_):              # n empty cups lined up on the desk
    for i in range(int(n)): _rr(c, x + i * 34 - 14, y - 36, 28, 36, 5, a, '#e9ebef', LINE, 3)

def sweat(c, x, y, a=1.0, t=0, **_):                             # stress drop falling beside a head
    ph = (t * 1.6) % 1.0; yy = y + ph * 60
    pa = skia.Path(); pa.moveTo(x, yy - 14); pa.quadTo(x + 10, yy + 2, x, yy + 6); pa.quadTo(x - 10, yy + 2, x, yy - 14)
    c.drawPath(pa, S._fill('#9fd3ff', a * (1 - ph)))

# ------------------------------------------------------------------------------------------------ life meters (HUD, screen space)
def _i_heart(c, x, y, a): S._heart(c, x, y, 0.42, a, RED)
def _i_family(c, x, y, a):                                       # little house
    pa = skia.Path(); pa.moveTo(x - 17, y - 2); pa.lineTo(x, y - 18); pa.lineTo(x + 17, y - 2); c.drawPath(pa, _ol(4, a, S.INK))
    c.drawRect(skia.Rect.MakeXYWH(x - 12, y - 4, 24, 20), _ol(4, a, S.INK))
def _i_friends(c, x, y, a):                                      # two small people
    for dx, r in ((-9, 7), (9, 7)): c.drawCircle(x + dx, y - 8, r, S._fill(S.INK, a)); c.drawArc(skia.Rect.MakeXYWH(x + dx - 11, y + 1, 22, 22), 180, 180, True, S._fill(S.INK, a))
def _i_work(c, x, y, a):                                         # briefcase
    _rr(c, x - 18, y - 8, 36, 24, 4, a, BODY, S.INK, 4); c.drawRect(skia.Rect.MakeXYWH(x - 7, y - 15, 14, 8), _ol(3.5, a, S.INK))
METER_ICONS = (_i_heart, _i_family, _i_friends, _i_work)          # health, family, friends, work

def meter_color(v):
    return S.mixc(RED, '#f2a93b', min(1, v / 0.4)) if v < 0.4 else S.mixc('#f2a93b', GREEN, min(1, (v - 0.4) / 0.3))

def meters(c, x0, y, vals, a=1.0, w=540, flash=None):
    """Four life meters across a panel (x0 = panel left, y = icon row). vals = (health, family, friends, work) 0..1.
    flash = index to pulse (draws a soft ring) or None."""
    if a <= 0.01: return
    n = len(vals); cw = w / n
    for i, v in enumerate(vals):
        cx = x0 + cw * (i + 0.5); c.save(); c.translate(cx, y); c.scale(1.45, 1.45); METER_ICONS[i](c, 0, 0, a); c.restore()
        bw, bh = cw * 0.74, 18; bx, by = cx - bw / 2, y + 44
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 9, 9, S._fill('#2c2e33', a))
        vv = max(0.0, min(1.0, v))
        if vv > 0.01: c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, max(bh, bw * vv), bh), 9, 9, S._fill(meter_color(vv), a))
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 9, 9, _ol(2.5, a * 0.8, '#4a4d55'))
        if flash == i: c.drawRoundRect(skia.Rect.MakeXYWH(bx - 6, by - 6, bw + 12, bh + 12), 12, 12, _ol(3, a * 0.6, meter_color(vv)))
