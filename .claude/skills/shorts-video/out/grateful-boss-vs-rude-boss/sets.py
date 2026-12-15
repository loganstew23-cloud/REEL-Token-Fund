"""Shared sets + cast for 'Grateful Boss vs Rude Boss' (stick2d). MINIMAL look (user 2026-12-15): super dark grey rooms,
plain light stick figures with solid heads, NO faces, NO clothes/hats/hair, very few props. Feeling comes from body
language, light and colour: the LEFT shop slowly fills with warm light, the RIGHT shop goes cold, then dark.
Panel space: 540 x 1920, floor y = S.FLOOR (1500). Every beat builds its panels with these so both shops match.

LEFT  = the GRATEFUL owner's coffee shop (warm amber glow, red hearts).
RIGHT = the RUDE RICH owner's coffee shop (cold blue-grey light, gold coins).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stick2d'))
import stick2d as S
import skia

S.PLAIN = True                 # solid light heads, no faces, no accessories
BEAT = 0.6275                  # music beat (s); every beat file is 6 beats long
DUR = 6 * BEAT                 # 3.765 s
CAM = dict(zoom=1.2, cx=270, cy=1030)       # default framing: visible x 45..495, world y 122..1680 (floor near the bottom)
LINE = '#8d9099'               # prop outline grey (props stay quieter than the people)
BODY = '#2a2b30'               # prop fill (just lighter than the wall)
WARM, COLD = '#ffc46b', '#7f9cff'
RED, GOLD, GREEN = '#ff5a5f', '#f2c12e', '#46d17d'

# ------------------------------------------------------------------------------------------------ cast (size = role)
def good_owner(x=150, **kw): return S.Fig(x, h=560, name='good', **kw)     # owners are the tallest figure in a panel
def rude_owner(x=150, **kw): return S.Fig(x, h=560, name='rude', **kw)
def staff(x=400, **kw):      return S.Fig(x, h=480, name='staff', **kw)
def customer(x=450, **kw):   return S.Fig(x, h=450, name='cust', **kw)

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

# ------------------------------------------------------------------------------------------------ the two shops
def good_shop(P, day=None, warmth=1.0, cam=True):
    """Left shop. warmth 0..2 scales the warm lamp (1 = normal, later beats use up to 2 = glowing, fuller room)."""
    P.bg(0, ROOM)
    if cam: P.camera(0, **CAM)
    if day is not None: P.add(S.Prop(cal, x=430, y=760, num=day, s=0.75), z=-9)
    P.add(S.Prop(lamp, x=230, y=560, on=min(1.0, warmth), color=WARM, r=430 + 160 * max(0, warmth - 1)), z=-9)
    P.add(S.Prop(floor_glow, x=230, on=warmth, color=WARM), z=-9)
    P.add(S.Prop(counter, x=430, y=1160, w=240), z=-6)
    P.add(S.Prop(register, x=470, y=1160), z=-5)

def rude_shop(P, day=None, chill=1.0, coins_n=8, cam=True):
    """Right shop. chill 1 = cold light, 0 = lights out. coins_n = height of his gold coin stack on the counter (0 hides it)."""
    P.bg(0, ROOM if chill > 0.3 else ROOM_DARK)
    if cam: P.camera(0, **CAM)
    if day is not None: P.add(S.Prop(cal, x=430, y=760, num=day, s=0.75), z=-9)
    P.add(S.Prop(lamp, x=230, y=560, on=chill, color=COLD), z=-9)
    P.add(S.Prop(floor_glow, x=230, on=chill * 0.8, color=COLD), z=-9)
    P.add(S.Prop(counter, x=430, y=1160, w=240), z=-6)
    P.add(S.Prop(register, x=470, y=1160), z=-5)
    if coins_n > 0: P.add(S.Prop(coins, x=375, y=1160, n=coins_n, s=0.9), z=-5)

def find(P, fn):
    """(helper) the first Prop in panel P drawn by fn, e.g. find(P, lamp).key(t, on=0)."""
    for it in P.items:
        if isinstance(it, S.Prop) and it.fn is fn: return it
