"""stick2d: simple 2D stick-figure animation engine for split-screen comparison Shorts (skia-python, pipes raw frames to ffmpeg).

Look: thick black round-cap strokes, white round heads with simple faces, flat pastel rooms, soft floor shadows.
Coordinates: every Panel has its own local space, 540 wide x 1920 tall, y down, floor at FLOOR (1500). A full-width panel
(Panel('F')) is 1080 wide. Times are seconds, local to the beat (0..dur).

    import stick2d as S
    sc = S.Scene(dur=3.8)
    L, R = sc.L, sc.R                      # left / right half panels
    L.bg(0, S.WARM); R.bg(0, S.COLD); R.bg(3.0, S.GLOOM)   # keyed room colours
    good = L.add(S.Fig(270, h=520, **S.GOOD_OWNER))
    good.key(0, pose='stand', face='smile').key(0.6, pose='wave_r', face='big_smile')
    L.add(S.Prop(S.cup, x=200, y=1200, s=1.0))
    sc.render_frames(...)   # done by render2d.py, not by beat files

Poses are dicts of joint angles in degrees (see POSES). Limb angle 0 = hanging straight down, + = swung forward (toward
the facing side), elbow/knee = extra bend. Figures face +x when face_dir=1, -x when -1.
"""
import math, skia, copy

W, H, PW = 1080, 1920, 540
FLOOR = 1500.0
INK = '#eceef2'          # line colour of figures + prop outlines (light, on dark rooms)
PLAIN = False             # True = minimal look: solid light heads, no faces, no clothes/hats/hair (set by a video's sets.py)
DARK = '#16171a'         # face features, hair, hats, numbers on white props
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_TF = None

def col(c, a=1.0):
    if isinstance(c, (tuple, list)): return skia.Color4f(c[0], c[1], c[2], c[3] if len(c) > 3 else a)
    c = c.lstrip('#'); return skia.Color4f(int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)

def rgb(c):
    c = c.lstrip('#'); return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255)

def mixc(a, b, k):
    a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))

# ------------------------------------------------------------------------------------------------ easing + keyframes
def ease(k, kind='inout'):
    k = max(0.0, min(1.0, k))
    if kind == 'linear': return k
    if kind == 'in': return k * k * k
    if kind == 'out': return 1 - (1 - k) ** 3
    if kind == 'back':                                       # overshoot then settle (snappy cartoon)
        c1 = 1.9; c3 = c1 + 1; return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2
    if kind == 'step': return 1.0 if k >= 1 else 0.0
    return 4 * k * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2

def lerp(a, b, k):
    if isinstance(a, dict):
        return {n: lerp(a.get(n, 0.0), b.get(n, 0.0), k) for n in set(a) | set(b)}
    if isinstance(a, (tuple, list)): return tuple(lerp(x, y, k) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + (b - a) * k
    return b if k >= 0.5 else a

class Track:
    """Keyed value: keys (t, value, ease-into-this-key). Holds before first / after last key."""
    def __init__(self, v=None): self.k = [] if v is None else [(-1e9, v, 'linear')]
    def set(self, t, v, e='inout'):
        self.k = [x for x in self.k if abs(x[0] - t) > 1e-6] + [(t, v, e)]; self.k.sort(key=lambda x: x[0]); return self
    def at(self, t):
        if not self.k: return None
        if t <= self.k[0][0]: return self.k[0][1]
        for (t0, v0, _), (t1, v1, e) in zip(self.k, self.k[1:]):
            if t <= t1: return lerp(v0, v1, ease((t - t0) / max(1e-6, t1 - t0), e))
        return self.k[-1][1]

# ------------------------------------------------------------------------------------------------ palettes + cast looks
WARM = dict(wall='#232428', floor='#2e2f35', trim='#2e9e5b')        # dark rooms (user 2026-12-15: super dark grey bg, light characters)
BRIGHT = dict(wall='#2a2b31', floor='#36373e', trim='#3fbf72')
COLD = dict(wall='#1f2023', floor='#2a2b2f', trim='#b8962e')
GLOOM = dict(wall='#17181a', floor='#202124', trim='#6e5a1f')
NIGHT = dict(wall='#101113', floor='#16171a', trim='#3a3a3a')
STREET = dict(wall='#26282d', floor='#313238', trim='#55575e')

GOOD_OWNER = dict(acc=('cap', 'apron'), color='#2e9e5b', hair=None)                  # green cap + green apron
BAD_OWNER = dict(acc=('tophat', 'shades', 'chain', 'suit'), color='#2b2b33')         # black suit, top hat, gold chain
STAFF = dict(acc=('apron',), color='#e8833a')                                       # orange apron (both shops' staff)
CUSTOMER = dict(acc=(), color='#5b8def')

# ------------------------------------------------------------------------------------------------ poses
# lean = torso forward tilt, head = head tilt, sa/ea = shoulder/elbow (arm 'a' = near/back arm, 'b' = far/front arm),
# hl/kl = hip/knee left, hr/kr = hip/knee right. Angles in degrees.
P0 = dict(lean=0, head=0, sa=-8, ea=10, sb=8, eb=10, hl=-6, kl=4, hr=6, kr=4)
def P(**kw): d = dict(P0); d.update(kw); return d
POSES = {
    'stand': P(),
    'proud': P(lean=-6, head=-8, sa=-30, ea=95, sb=-30, eb=95),                      # hands on hips, chin up
    'arms_crossed': P(lean=-4, head=-6, sa=40, ea=110, sb=35, eb=120),
    'wave': P(sb=120, eb=-20),
    'wave2': P(sb=112, eb=-48),
    'point': P(sb=85, eb=0, lean=4),
    'point_out': P(sb=95, eb=-5, lean=-4, head=-6),                                  # "get out!"
    'yell': P(lean=12, head=6, sa=-40, ea=40, sb=60, eb=30),
    'shrug': P(sa=-50, ea=120, sb=-50, eb=120, head=8),
    'handshake': P(sb=60, eb=20, lean=6),
    'give': P(sb=70, eb=25, sa=55, ea=30, lean=8),                                   # both hands forward, offering
    'hold': P(sb=40, eb=75, sa=30, ea=80),                                           # holding a box/tray in front
    'hold_up': P(sb=150, eb=10, sa=150, ea=10),                                       # trophy / box over head
    'cheer': P(sb=165, eb=-10, sa=155, ea=-10, head=-10),
    'clap_a': P(sb=70, eb=60, sa=60, ea=65),
    'clap_b': P(sb=55, eb=40, sa=45, ea=45),
    'think': P(sb=60, eb=140, sa=25, ea=95, head=10),                                # hand to chin
    'sad': P(lean=14, head=22, sa=4, ea=4, sb=4, eb=4),
    'slump': P(lean=24, head=26, sa=10, ea=10, sb=10, eb=10, hl=-2, kl=14, hr=4, kr=14),
    'facepalm': P(sb=75, eb=150, head=18, lean=6),
    'bow': P(lean=40, head=10, sa=10, ea=5, sb=10, eb=5),
    'sit': P(hl=85, kl=85, hr=88, kr=88, sa=20, ea=40, sb=25, eb=40),                  # thighs level, shins down (fixed 2026-12-15)
    'sit_lazy': P(lean=-18, head=-6, hl=80, kl=70, hr=92, kr=88, sa=-30, ea=120, sb=-25, eb=120),
    'walk_a': P(hl=-24, kl=10, hr=26, kr=12, sa=24, ea=20, sb=-24, eb=14, lean=4),
    'walk_b': P(hl=26, kl=12, hr=-24, kr=10, sa=-24, ea=14, sb=24, eb=20, lean=4),
    'run_a': P(hl=-35, kl=60, hr=50, kr=20, sa=45, ea=80, sb=-40, eb=70, lean=14),
    'run_b': P(hl=50, kl=20, hr=-35, kr=60, sa=-40, ea=70, sb=45, eb=80, lean=14),
    'carry_box': P(sb=50, eb=60, sa=45, ea=65, lean=6, head=4),
    'count_money': P(sb=55, eb=70, sa=35, ea=90, head=14, lean=6),
    'throw': P(sb=130, eb=-20, sa=-20, ea=30, lean=-6),
    'reach': P(sb=100, eb=5, sa=-10, ea=20, lean=16),
    'kneel': P(lean=6, hl=95, kl=-120, hr=-10, kr=95, sa=30, ea=30, sb=50, eb=20),
    'pat': P(sb=95, eb=55, lean=6),                                                   # hand on someone's shoulder
    'hug': P(sb=85, eb=70, sa=80, ea=70, lean=8),
    'cry': P(sb=90, eb=150, sa=90, ea=150, head=20, lean=10),
    'phone': P(sb=58, eb=92, sa=48, ea=100, head=30, lean=10),                      # both hands at the chest, head down at a phone
    'stretch': P(sb=148, eb=-8, sa=208, ea=-8, head=-16, lean=-6),                   # big calm morning stretch
    'tall': P(lean=-3, head=-8, sa=-6, ea=6, sb=6, eb=6),                          # standing tall, chest up, calm
    'type': P(sb=72, eb=40, sa=64, ea=44, head=16, lean=12),                       # hands forward on a keyboard
    'beg': P(sb=75, eb=40, sa=70, ea=40, lean=24, head=-6),
}

# ------------------------------------------------------------------------------------------------ the stick figure
class Fig:
    """Stick figure. h = full height (px). acc = accessories: cap, tophat, apron, suit, shades, chain, tie, bow, hair,
    glasses, bag, crown. color = accessory/outfit colour. Keys: x, y (floor y of the feet), pose, face, dir (1 right/-1
    left), s (scale), lift (px off the floor, for jumps), alpha."""
    def __init__(self, x=270, y=FLOOR, h=520, acc=(), color='#3a7bd5', hair=None, skin='#f7f7f9', name=''):
        self.h, self.acc, self.color, self.hair, self.skin, self.name = h, tuple(acc), color, hair, skin, name
        self.T = dict(x=Track(float(x)), y=Track(float(y)), pose=Track(dict(POSES['stand'])), face=Track('smile'),
                      dir=Track(1.0), s=Track(1.0), rot=Track(0.0), lift=Track(0.0), alpha=Track(1.0), sweat=Track(0.0), blush=Track(0.0))
        self.z = 0

    def key(self, t, e='inout', **kw):
        for n, v in kw.items():
            if n == 'pose' and isinstance(v, str): v = dict(POSES[v])
            if n == 'pose' and isinstance(v, tuple): v = dict(POSES[v[0]], **v[1])      # ('point', dict(head=10))
            self.T[n].set(t, float(v) if isinstance(v, int) and n not in ('face',) else v, 'step' if n in ('face', 'dir') else e)   # dir snaps: no paper-thin squash on turns
        return self

    def walk(self, t0, t1, x1, step=0.28, run=False):
        """Walk (or run) from the current x at t0 to x1 by t1, legs cycling; faces the direction of travel."""
        x0 = self.T['x'].at(t0); d = 1 if x1 >= x0 else -1
        self.key(t0, x=x0, dir=d, e='linear'); self.key(t1, x=x1, e='linear')
        a, b = ('run_a', 'run_b') if run else ('walk_a', 'walk_b'); n = max(2, int((t1 - t0) / step))
        for i in range(n + 1):
            self.T['pose'].set(t0 + (t1 - t0) * i / n, dict(POSES[a if i % 2 == 0 else b]), 'inout')
        return self

    def bob(self, t0, t1, poses=('clap_a', 'clap_b'), period=0.22):
        """Alternate between poses (clapping, laughing shakes, yelling, cheering)."""
        n = max(1, int((t1 - t0) / period))
        for i in range(n + 1): self.T['pose'].set(t0 + (t1 - t0) * i / n, dict(POSES[poses[i % len(poses)]]), 'inout')
        return self

    # skeleton in figure space (origin = floor under the hips, +x = facing side, y down)
    def joints(self, t):
        p = self.T['pose'].at(t); h = self.h
        Lt, Lh, Lu, Lf, Lth, Lsh = 0.30 * h, 0.105 * h, 0.15 * h, 0.15 * h, 0.21 * h, 0.21 * h
        R = math.radians
        def leg(hip_a, knee_a):
            k = (math.sin(R(hip_a)) * Lth, math.cos(R(hip_a)) * Lth)
            f = (k[0] + math.sin(R(hip_a - knee_a)) * Lsh, k[1] + math.cos(R(hip_a - knee_a)) * Lsh)
            return k, f
        kl, fl = leg(p['hl'], p['kl']); kr, fr = leg(p['hr'], p['kr'])
        hipy = -max(fl[1], fr[1]) - self.T['lift'].at(t)           # lowest foot on the floor
        hip = (0.0, hipy)
        lean = R(p['lean'])
        neck = (math.sin(lean) * Lt, hipy - math.cos(lean) * Lt)
        hd = R(p['head']) + lean
        head = (neck[0] + math.sin(hd) * Lh * 1.05, neck[1] - math.cos(hd) * Lh * 1.05)
        sh = (hip[0] + (neck[0] - hip[0]) * 0.9, hip[1] + (neck[1] - hip[1]) * 0.9)
        def arm(sa, ea):
            e = (sh[0] + math.sin(R(sa) + lean * 0.3) * Lu, sh[1] + math.cos(R(sa) + lean * 0.3) * Lu)
            w = (e[0] + math.sin(R(sa + ea) + lean * 0.3) * Lf, e[1] + math.cos(R(sa + ea) + lean * 0.3) * Lf)
            return e, w
        ea_, wa = arm(p['sa'], p['ea']); eb_, wb = arm(p['sb'], p['eb'])
        return dict(hip=hip, neck=neck, head=head, sh=sh, ea=ea_, wa=wa, eb=eb_, wb=wb,
                    kl=(kl[0], hipy + kl[1]), fl=(fl[0], hipy + fl[1]), kr=(kr[0], hipy + kr[1]), fr=(fr[0], hipy + fr[1]),
                    rh=Lh, hd=hd)

    def world(self, t, pt):
        s = self.T['s'].at(t); d = self.T['dir'].at(t)
        return (self.T['x'].at(t) + pt[0] * s * d, self.T['y'].at(t) + pt[1] * s)

    def hand(self, t, which='b'):
        """World (panel) position of a hand: 'b' = front arm (the one that waves/points), 'a' = back arm."""
        return self.world(t, self.joints(t)['w' + which])

    def head_top(self, t):
        j = self.joints(t); return self.world(t, (j['head'][0], j['head'][1] - j['rh'] * 1.1))

    def draw(self, c, t):
        a = self.T['alpha'].at(t)
        if a <= 0.01: return
        j = self.joints(t); s = self.T['s'].at(t); d = self.T['dir'].at(t)
        x, y = self.T['x'].at(t), self.T['y'].at(t); h = self.h
        c.save(); c.translate(x, y); c.rotate(self.T['rot'].at(t)); c.scale(s * d, s)   # rot: degrees about the feet (lying down = -90/90 + lift)
        lw = max(4.0, 0.026 * h)
        ink = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw, StrokeCap=skia.Paint.kRound_Cap,
                         StrokeJoin=skia.Paint.kRound_Join, Color4f=col(INK, a))
        fill = lambda cc, aa=1.0: skia.Paint(AntiAlias=True, Color4f=col(cc, a * aa))
        # floor shadow
        if self.T['lift'].at(t) < 400:
            c.drawOval(skia.Rect.MakeXYWH(-0.16 * h, -0.018 * h, 0.32 * h, 0.036 * h), fill('#000000', 0.35 / (1 + self.T['lift'].at(t) / 80)))
        def line(*pts):
            pa = skia.Path(); pa.moveTo(*pts[0])
            for q in pts[1:]: pa.lineTo(*q)
            c.drawPath(pa, ink)
        acc, cc = (() if PLAIN else self.acc), self.color
        line(j['wa'], j['ea'], j['sh'])                                     # back arm first (+ its hand, behind the body)
        c.drawCircle(*j['wa'], lw * 0.85, skia.Paint(AntiAlias=True, Color4f=col(INK, a)))
        line(j['fl'], j['kl'], j['hip']); line(j['fr'], j['kr'], j['hip'])  # legs
        if 'suit' in acc:                                                   # suit jacket: filled torso trapezoid
            pa = skia.Path(); hx, hy = j['hip']; nx, ny = j['neck']; w = 0.075 * h
            pa.moveTo(nx - w, ny + 0.02 * h); pa.lineTo(nx + w, ny + 0.02 * h); pa.lineTo(hx + w * 1.1, hy + 0.03 * h); pa.lineTo(hx - w * 1.1, hy + 0.03 * h); pa.close()
            c.drawPath(pa, fill(cc)); c.drawPath(pa, ink)
            pb = skia.Path(); pb.moveTo(nx - w * 0.35, ny + 0.02 * h); pb.lineTo(nx, ny + 0.10 * h); pb.lineTo(nx + w * 0.35, ny + 0.02 * h); pb.close()
            c.drawPath(pb, fill('#ffffff'))
            line((nx, ny + 0.05 * h), (nx, ny + 0.13 * h))
        else:
            line(j['hip'], j['neck'])
        if 'apron' in acc:
            hx, hy = j['hip']; nx, ny = j['neck']; w = 0.06 * h
            top = (nx * 0.55 + hx * 0.45, ny * 0.55 + hy * 0.45)
            pa = skia.Path(); pa.moveTo(top[0] - w * 0.8, top[1]); pa.lineTo(top[0] + w * 0.8, top[1]); pa.lineTo(hx + w, hy + 0.1 * h); pa.lineTo(hx - w, hy + 0.1 * h); pa.close()
            c.drawPath(pa, fill(cc)); c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw * 0.6, Color4f=col(INK, a)))
            line(top, (nx, ny + 0.01 * h))
        if 'tie' in acc:
            nx, ny = j['neck']; pa = skia.Path(); pa.moveTo(nx, ny + 0.01 * h); pa.lineTo(nx + 0.022 * h, ny + 0.09 * h); pa.lineTo(nx, ny + 0.12 * h); pa.lineTo(nx - 0.022 * h, ny + 0.09 * h); pa.close()
            c.drawPath(pa, fill(cc))
        if 'chain' in acc:
            nx, ny = j['neck']; r = 0.06 * h
            c.drawArc(skia.Rect.MakeXYWH(nx - r, ny - r * 0.6, 2 * r, 2 * r), 20, 140, False,
                      skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw * 0.7, Color4f=col('#f2c12e', a)))
            c.drawCircle(nx, ny + r * 1.35, lw * 0.9, fill('#f2c12e'))
        # head
        hx, hy = j['head']; rh = j['rh']
        if PLAIN:                                                          # minimal: solid head, body only
            c.drawCircle(hx, hy, rh + lw / 2, fill(INK))
            line(j['hip'], j['hip']); line(j['wb'], j['eb'], j['sh']); c.drawCircle(*j['wb'], lw * 0.85, fill(INK))
            c.restore(); return
        c.drawCircle(hx, hy, rh, fill(self.skin)); c.drawCircle(hx, hy, rh, ink)
        self._face(c, t, hx, hy, rh, j['hd'], a, lw)
        hats_paint = fill(cc)
        c.save(); c.translate(hx, hy); c.rotate(math.degrees(j['hd']))
        if 'cap' in acc:
            pa = skia.Path(); pa.addArc(skia.Rect.MakeXYWH(-rh * 1.02, -rh * 1.08, 2.04 * rh, 1.2 * rh), 180, 180); pa.close()
            c.drawPath(pa, hats_paint); c.drawPath(pa, ink)
            c.drawRoundRect(skia.Rect.MakeXYWH(0.2 * rh, -0.56 * rh, 1.15 * rh, 0.2 * rh), 0.1 * rh, 0.1 * rh, hats_paint)
        if 'tophat' in acc:
            for rr in (skia.Rect.MakeXYWH(-0.8 * rh, -2.35 * rh, 1.6 * rh, 1.42 * rh), skia.Rect.MakeXYWH(-1.25 * rh, -1.0 * rh, 2.5 * rh, 0.22 * rh)):
                c.drawRect(rr, fill(DARK)); c.drawRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw * 0.6, Color4f=col(INK, a)))
            c.drawRect(skia.Rect.MakeXYWH(-0.8 * rh, -1.25 * rh, 1.6 * rh, 0.22 * rh), fill('#c9302c'))
        if 'crown' in acc:
            pa = skia.Path(); pa.moveTo(-0.8 * rh, -0.8 * rh)
            for k, (px, py) in enumerate(((-0.8, -1.6), (-0.4, -1.1), (0, -1.75), (0.4, -1.1), (0.8, -1.6), (0.8, -0.8))): pa.lineTo(px * rh, py * rh)
            pa.close(); c.drawPath(pa, fill('#f2c12e')); c.drawPath(pa, ink)
        hair_ol = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw * 0.5, StrokeJoin=skia.Paint.kRound_Join, Color4f=col(INK, a))
        if self.hair == 'spiky':
            pa = skia.Path(); pa.moveTo(-rh, -0.2 * rh)
            for k in range(7): pa.lineTo(-rh + (k + 0.5) * rh * 2 / 7, -rh * (1.45 if k % 2 == 0 else 1.0)); pa.lineTo(-rh + (k + 1) * rh * 2 / 7, -rh * 0.85)
            pa.lineTo(rh, -0.2 * rh); pa.close(); c.drawPath(pa, fill(DARK)); c.drawPath(pa, hair_ol)
        elif self.hair == 'bun':
            c.drawCircle(-0.1 * rh, -1.15 * rh, 0.42 * rh, fill(DARK)); c.drawCircle(-0.1 * rh, -1.15 * rh, 0.42 * rh, hair_ol)
            c.drawArc(skia.Rect.MakeXYWH(-rh, -rh, 2 * rh, 2 * rh), 180, 180, True, fill(DARK))
        elif self.hair == 'long':
            c.drawArc(skia.Rect.MakeXYWH(-rh * 1.05, -rh * 1.05, 2.1 * rh, 2.1 * rh), 160, 220, True, fill(DARK))
            c.drawRect(skia.Rect.MakeXYWH(-rh * 1.05, -0.1 * rh, 0.35 * rh, 1.2 * rh), fill(DARK)); c.drawRect(skia.Rect.MakeXYWH(-rh * 1.05, -0.1 * rh, 0.35 * rh, 1.2 * rh), hair_ol)
        elif self.hair == 'flat':
            c.drawArc(skia.Rect.MakeXYWH(-rh, -rh, 2 * rh, 2 * rh), 185, 170, True, fill(DARK))
        c.restore()
        if self.hair in ('bun', 'long', 'flat'): c.drawCircle(hx, hy, rh, ink)
        line(j['hip'], j['hip'])                                           # (keeps hip joint round)
        line(j['wb'], j['eb'], j['sh'])                                     # front arm on top
        c.drawCircle(*j['wb'], lw * 0.85, fill(INK))
        c.restore()

    def _face(self, c, t, hx, hy, rh, hd, a, lw):
        f = self.T['face'].at(t); ink = col(DARK, a)
        c.save(); c.translate(hx, hy); c.rotate(math.degrees(hd))
        P_ = lambda w=lw * 0.55: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color4f=ink)
        dot = skia.Paint(AntiAlias=True, Color4f=ink)
        ex, ey, er = 0.32 * rh, -0.12 * rh, 0.11 * rh
        eyes = [(ex - 0.32 * rh, ey), (ex + 0.22 * rh, ey)]
        if 'shades' in self.acc:
            for (px, py) in eyes: c.drawRoundRect(skia.Rect.MakeXYWH(px - 0.22 * rh, py - 0.14 * rh, 0.44 * rh, 0.26 * rh), 0.08 * rh, 0.08 * rh, dot)
            c.drawLine(eyes[0][0] + 0.2 * rh, ey - 0.06 * rh, eyes[1][0] - 0.2 * rh, ey - 0.06 * rh, P_())
        elif f in ('laugh', 'happy_closed'):
            for (px, py) in eyes: c.drawArc(skia.Rect.MakeXYWH(px - 0.12 * rh, py - 0.02 * rh, 0.24 * rh, 0.18 * rh), 200, 140, False, P_())
        elif f in ('shock', 'scared'):
            for (px, py) in eyes: c.drawCircle(px, py, er * 1.5, P_(lw * 0.45))
            for (px, py) in eyes: c.drawCircle(px, py, er * 0.6, dot)
        elif f == 'cry':
            for (px, py) in eyes: c.drawLine(px - 0.1 * rh, py, px + 0.1 * rh, py, P_())
            c.drawOval(skia.Rect.MakeXYWH(eyes[1][0] - 0.05 * rh, ey + 0.12 * rh, 0.1 * rh, 0.22 * rh), skia.Paint(AntiAlias=True, Color4f=col('#5bb5f5', a)))
        else:
            for (px, py) in eyes: c.drawCircle(px, py, er, dot)
        # brows
        if f in ('angry', 'yell', 'smug'):
            k = 0.18 if f == 'smug' else 0.3
            c.drawLine(eyes[0][0] - 0.12 * rh, ey - 0.28 * rh, eyes[0][0] + 0.12 * rh, ey - (0.28 - k) * rh, P_())
            c.drawLine(eyes[1][0] - 0.12 * rh, ey - (0.28 - k) * rh, eyes[1][0] + 0.12 * rh, ey - 0.28 * rh, P_())
        elif f in ('sad', 'worried', 'cry', 'beg'):
            c.drawLine(eyes[0][0] - 0.12 * rh, ey - 0.2 * rh, eyes[0][0] + 0.12 * rh, ey - 0.3 * rh, P_())
            c.drawLine(eyes[1][0] - 0.12 * rh, ey - 0.3 * rh, eyes[1][0] + 0.12 * rh, ey - 0.2 * rh, P_())
        # mouth
        mx, my = 0.1 * rh, 0.38 * rh
        if f in ('smile', 'happy_closed'):
            c.drawArc(skia.Rect.MakeXYWH(mx - 0.3 * rh, my - 0.25 * rh, 0.6 * rh, 0.36 * rh), 20, 140, False, P_())
        elif f in ('big_smile', 'laugh'):
            pa = skia.Path(); pa.addArc(skia.Rect.MakeXYWH(mx - 0.34 * rh, my - 0.3 * rh, 0.68 * rh, 0.5 * rh), 0, 180); pa.close()
            c.drawPath(pa, dot)
        elif f == 'smug':
            pa = skia.Path(); pa.moveTo(mx - 0.25 * rh, my); pa.quadTo(mx + 0.05 * rh, my + 0.05 * rh, mx + 0.3 * rh, my - 0.14 * rh); c.drawPath(pa, P_())
        elif f in ('angry', 'sad', 'worried', 'cry', 'beg'):
            c.drawArc(skia.Rect.MakeXYWH(mx - 0.25 * rh, my - 0.02 * rh, 0.5 * rh, 0.3 * rh), 200, 140, False, P_())
        elif f in ('yell', 'shock', 'scared'):
            c.drawOval(skia.Rect.MakeXYWH(mx - 0.16 * rh, my - 0.12 * rh, 0.32 * rh, 0.36 * rh if f == 'yell' else 0.26 * rh), dot)
        else:
            c.drawLine(mx - 0.18 * rh, my, mx + 0.18 * rh, my, P_())
        if self.T['blush'].at(t) > 0.01:
            for px in (eyes[0][0] - 0.05 * rh, eyes[1][0] + 0.1 * rh):
                c.drawOval(skia.Rect.MakeXYWH(px - 0.12 * rh, 0.12 * rh, 0.24 * rh, 0.12 * rh), skia.Paint(AntiAlias=True, Color4f=col('#ff8a8a', a * 0.6 * self.T['blush'].at(t))))
        if self.T['sweat'].at(t) > 0.01:
            pa = skia.Path(); sx, sy = -0.75 * rh, -0.55 * rh
            pa.moveTo(sx, sy); pa.quadTo(sx - 0.14 * rh, sy + 0.25 * rh, sx, sy + 0.28 * rh); pa.quadTo(sx + 0.14 * rh, sy + 0.25 * rh, sx, sy)
            c.drawPath(pa, skia.Paint(AntiAlias=True, Color4f=col('#5bb5f5', a * self.T['sweat'].at(t))))
        c.restore()

# ------------------------------------------------------------------------------------------------ props (draw fns)
def _ink(w=8, a=1.0): return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color4f=col(INK, a))
def _fill(c_, a=1.0): return skia.Paint(AntiAlias=True, Color4f=col(c_, a))
def _box(c, x, y, w, h, fc, r=10, lw=7, a=1.0):
    rr = skia.Rect.MakeXYWH(x, y, w, h); c.drawRoundRect(rr, r, r, _fill(fc, a)); c.drawRoundRect(rr, r, r, _ink(lw, a))

def text(c, s, x, y, size=60, color=DARK, a=1.0, align='center'):
    """Numbers / symbols only (house rule: no words on screen)."""
    global _TF
    if _TF is None: _TF = skia.Typeface.MakeFromFile(FONT)
    f = skia.Font(_TF, size); w = f.measureText(s)
    dx = -w / 2 if align == 'center' else (0 if align == 'left' else -w)
    c.drawString(s, x + dx, y + size * 0.36, f, _fill(color, a))

def counter(c, x, y, w=420, h=200, color='#c98b4f', a=1.0, **_):        # shop counter (x = centre, y = top)
    _box(c, x - w / 2, y, w, h, color, 12, a=a); c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 6, y + 6, w - 12, 26), _fill('#ffffff', 0.25 * a))

def register(c, x, y, s=1.0, a=1.0, **_):
    _box(c, x - 60 * s, y - 80 * s, 120 * s, 80 * s, '#7d8b99', 10 * s, 6 * s, a); _box(c, x - 40 * s, y - 120 * s, 80 * s, 44 * s, '#2b3440', 8 * s, 5 * s, a)

def cup(c, x, y, s=1.0, color='#ffffff', steam=True, t=0, a=1.0, **_):  # coffee cup (x,y = bottom centre)
    pa = skia.Path(); pa.moveTo(x - 32 * s, y - 80 * s); pa.lineTo(x + 32 * s, y - 80 * s); pa.lineTo(x + 24 * s, y); pa.lineTo(x - 24 * s, y); pa.close()
    c.drawPath(pa, _fill(color, a)); c.drawPath(pa, _ink(6 * s, a))
    c.drawRect(skia.Rect.MakeXYWH(x - 30 * s, y - 56 * s, 58 * s, 20 * s), _fill('#8b5a2b', a))
    c.drawArc(skia.Rect.MakeXYWH(x + 20 * s, y - 64 * s, 32 * s, 36 * s), -90, 180, False, _ink(6 * s, a))
    if steam:
        for k in (-1, 1):
            pa = skia.Path(); ox = x + k * 12 * s + math.sin(t * 6 + k) * 4 * s
            pa.moveTo(ox, y - 92 * s); pa.cubicTo(ox - 14 * s, y - 112 * s, ox + 14 * s, y - 128 * s, ox, y - 150 * s)
            c.drawPath(pa, _ink(5 * s, 0.35 * a))

def money(c, x, y, n=3, s=1.0, a=1.0, **_):                             # stack of n green bills (x,y = bottom centre)
    for i in range(int(n)):
        yy = y - (i + 1) * 22 * s; dx = ((i * 37) % 11 - 5) * s
        _box(c, x - 70 * s + dx, yy, 140 * s, 22 * s, '#5cb85c', 4 * s, 4 * s, a)
        c.drawCircle(x + dx, yy + 11 * s, 6 * s, _fill('#2e7d32', a))

def money_pile(c, x, y, s=1.0, a=1.0, **_):                             # big heap of cash + coins (x,y = bottom centre)
    for i, (dx, dy, k) in enumerate(((-120, 0, 1), (0, 0, 1), (120, 0, 1), (-60, -40, 1), (60, -40, 1), (0, -80, 1))):
        money(c, x + dx * s, y + dy * s, 2, s, a)
    for (dx, dy) in ((-150, -10), (150, -14), (-20, -130), (90, -95)):
        c.drawCircle(x + dx * s, y + dy * s, 18 * s, _fill('#f2c12e', a)); c.drawCircle(x + dx * s, y + dy * s, 18 * s, _ink(4 * s, a))

def gift(c, x, y, s=1.0, color='#e94b6a', a=1.0, **_):
    _box(c, x - 50 * s, y - 90 * s, 100 * s, 90 * s, color, 8 * s, 6 * s, a)
    c.drawRect(skia.Rect.MakeXYWH(x - 9 * s, y - 90 * s, 18 * s, 90 * s), _fill('#f2c12e', a))
    for k in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(x - 20 * s + k * 20 * s, y - 118 * s, 40 * s, 30 * s), _ink(6 * s, a))

def paper(c, x, y, s=1.0, rot=0, a=1.0, **_):
    c.save(); c.translate(x, y); c.rotate(rot)
    _box(c, -40 * s, -52 * s, 80 * s, 104 * s, '#ffffff', 4 * s, 5 * s, a)
    for k in range(4): c.drawLine(-24 * s, (-30 + k * 18) * s, 24 * s, (-30 + k * 18) * s, _dk(3 * s, 0.5 * a))
    c.restore()

def box(c, x, y, s=1.0, color='#c69c6d', a=1.0, **_):                   # cardboard box (x,y = bottom centre)
    _box(c, x - 70 * s, y - 100 * s, 140 * s, 100 * s, color, 6 * s, 6 * s, a)
    c.drawLine(x - 70 * s, y - 70 * s, x + 70 * s, y - 70 * s, _ink(4 * s, 0.5 * a))

def stars(c, x, y, n=5, filled=5, s=1.0, a=1.0, **_):                   # rating row centred at x,y
    for i in range(n):
        cx = x + (i - (n - 1) / 2) * 70 * s; pa = skia.Path()
        for k in range(10):
            r = (30 if k % 2 == 0 else 13) * s; ang = math.radians(-90 + k * 36)
            (pa.moveTo if k == 0 else pa.lineTo)(cx + r * math.cos(ang), y + r * math.sin(ang))
        pa.close(); c.drawPath(pa, _fill('#f7c331' if i < filled else '#d5d5d5', a)); c.drawPath(pa, _ink(4 * s, a))

def bubble(c, x, y, icon='heart', s=1.0, a=1.0, t=0, **_):               # speech bubble with an icon (no words)
    _box(c, x - 70 * s, y - 120 * s, 140 * s, 110 * s, '#ffffff', 40 * s, 6 * s, a)
    pa = skia.Path(); pa.moveTo(x - 20 * s, y - 12 * s); pa.lineTo(x - 36 * s, y + 26 * s); pa.lineTo(x + 6 * s, y - 12 * s); pa.close()
    c.drawPath(pa, _fill('#ffffff', a)); c.drawLine(x - 20 * s, y - 10 * s, x - 36 * s, y + 26 * s, _ink(6 * s, a)); c.drawLine(x - 36 * s, y + 26 * s, x + 6 * s, y - 10 * s, _ink(6 * s, a))
    ICONS[icon](c, x, y - 65 * s, s, a)

def _heart(c, x, y, s=1.0, a=1.0, color='#e8434f'):
    pa = skia.Path(); pa.moveTo(x, y + 30 * s); pa.cubicTo(x - 60 * s, y - 10 * s, x - 30 * s, y - 50 * s, x, y - 18 * s); pa.cubicTo(x + 30 * s, y - 50 * s, x + 60 * s, y - 10 * s, x, y + 30 * s)
    c.drawPath(pa, _fill(color, a))
def _anger(c, x, y, s=1.0, a=1.0):
    p = _ink(7 * s, a); p.setColor4f(col('#e0312b', a))
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.drawArc(skia.Rect.MakeXYWH(x + dx * 18 * s - 14 * s, y + dy * 18 * s - 14 * s, 28 * s, 28 * s), (math.degrees(math.atan2(-dy, -dx)) - 45), 90, False, p)
def _thumb(c, x, y, s=1.0, a=1.0, down=False):
    c.save(); c.translate(x, y); c.rotate(180 if down else 0)
    _box(c, -26 * s, -8 * s, 44 * s, 44 * s, '#ffcf6b', 8 * s, 5 * s, a); _box(c, -16 * s, -40 * s, 18 * s, 40 * s, '#ffcf6b', 8 * s, 5 * s, a)
    c.restore()
def _money_icon(c, x, y, s=1.0, a=1.0): text(c, '$', x, y, 70 * s, '#2e9e5b', a)
def _excl(c, x, y, s=1.0, a=1.0): text(c, '!', x, y, 80 * s, '#e0312b', a)
def _q(c, x, y, s=1.0, a=1.0): text(c, '?', x, y, 80 * s, DARK, a)
def _zzz(c, x, y, s=1.0, a=1.0): text(c, 'z', x - 15 * s, y + 10 * s, 40 * s, DARK, a); text(c, 'z', x + 15 * s, y - 14 * s, 54 * s, DARK, a)
def _dk(w, a=1.0):
    p = _ink(w, a); p.setColor4f(col(DARK, a)); return p
def _sad(c, x, y, s=1.0, a=1.0):
    c.drawCircle(x, y, 30 * s, _fill('#ffd04d', a)); c.drawCircle(x, y, 30 * s, _dk(4 * s, a))
    c.drawCircle(x - 10 * s, y - 6 * s, 4 * s, _fill(DARK, a)); c.drawCircle(x + 10 * s, y - 6 * s, 4 * s, _fill(DARK, a))
    c.drawArc(skia.Rect.MakeXYWH(x - 12 * s, y + 6 * s, 24 * s, 14 * s), 200, 140, False, _dk(4 * s, a))
ICONS = dict(heart=_heart, anger=_anger, thumb=_thumb, thumb_down=lambda c, x, y, s=1, a=1: _thumb(c, x, y, s, a, True),
             money=_money_icon, excl=_excl, q=_q, zzz=_zzz, sad=_sad)

def icon(c, x, y, name='heart', s=1.0, a=1.0, **_): ICONS[name](c, x, y, s, a)

def chart(c, x, y, vals, s=1.0, color='#2e9e5b', t=1.0, a=1.0, **_):    # small line chart on a board; t = how much is drawn (0..1)
    w, h = 300 * s, 220 * s
    _box(c, x - w / 2, y - h, w, h, '#ffffff', 10 * s, 6 * s, a)
    n = len(vals); lo, hi = min(vals), max(vals); m = max(1e-6, hi - lo)
    pts = [(x - w / 2 + 30 * s + i * (w - 60 * s) / (n - 1), y - 30 * s - (v - lo) / m * (h - 70 * s)) for i, v in enumerate(vals)]
    k = max(0.0, min(1.0, t)) * (n - 1); pa = skia.Path(); pa.moveTo(*pts[0])
    for i in range(1, n):
        if i <= k: pa.lineTo(*pts[i])
        else:
            f = k - (i - 1)
            if f > 0: pa.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
            break
    p = _ink(9 * s, a); p.setColor4f(col(color, a)); c.drawPath(pa, p)

def sign(c, x, y, s=1.0, color='#2e9e5b', num=None, lit=1.0, a=1.0, **_):   # shop sign board (x,y = centre); num = number only
    _box(c, x - 170 * s, y - 55 * s, 340 * s, 110 * s, color, 14 * s, 7 * s, a)
    if lit < 1: c.drawRoundRect(skia.Rect.MakeXYWH(x - 170 * s, y - 55 * s, 340 * s, 110 * s), 14 * s, 14 * s, _fill('#000000', (1 - lit) * 0.55 * a))
    if num is not None: text(c, str(num), x, y, 64 * s, '#ffffff', a)

def awning(c, x, y, w=440, colors=('#2e9e5b', '#ffffff'), a=1.0, **_):      # striped shop awning (x = centre, y = top)
    n = 8; sw = w / n
    for i in range(n):
        pa = skia.Path(); x0 = x - w / 2 + i * sw
        pa.moveTo(x0, y); pa.lineTo(x0 + sw, y); pa.lineTo(x0 + sw, y + 70); pa.arcTo(skia.Rect.MakeXYWH(x0, y + 50, sw, 40), 0, 180, False); pa.close()
        c.drawPath(pa, _fill(colors[i % 2], a))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 90), _ink(7, a))

def window(c, x, y, w=160, h=200, lit=1.0, a=1.0, **_):
    _box(c, x - w / 2, y, w, h, '#86afcc', 8, 7, a)
    if lit < 1: c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y, w, h), 8, 8, _fill('#1d2330', (1 - lit) * 0.8 * a))
    c.drawLine(x, y, x, y + h, _ink(5, a)); c.drawLine(x - w / 2, y + h / 2, x + w / 2, y + h / 2, _ink(5, a))

def door(c, x, y, w=170, h=330, color='#8a5a35', open_=0.0, boards=0.0, a=1.0, **_):   # x = centre, y = floor
    _box(c, x - w / 2, y - h, w, h, '#2a2018', 6, 7, a)
    ww = w * (1 - 0.8 * open_); _box(c, x - w / 2, y - h, ww, h, color, 6, 7, a)
    c.drawCircle(x - w / 2 + ww - 22, y - h / 2, 8, _fill('#f2c12e', a))
    if boards > 0:
        for k, (yy, rot) in enumerate(((0.3, -12), (0.62, 10))):
            c.save(); c.translate(x, y - h * yy); c.rotate(rot); _box(c, -w * 0.62, -20, w * 1.24, 40, '#b08355', 4, 6, a * min(1, boards * 2 - k)); c.restore()

def plant(c, x, y, s=1.0, a=1.0, **_):
    for k in (-1, 0, 1):
        c.drawOval(skia.Rect.MakeXYWH(x + k * 30 * s - 22 * s, y - 150 * s - abs(k) * -20 * s, 44 * s, 90 * s), _fill('#4caf50', a))
    pa = skia.Path(); pa.moveTo(x - 45 * s, y - 70 * s); pa.lineTo(x + 45 * s, y - 70 * s); pa.lineTo(x + 34 * s, y); pa.lineTo(x - 34 * s, y); pa.close()
    c.drawPath(pa, _fill('#d9774a', a)); c.drawPath(pa, _ink(6 * s, a))

def clock(c, x, y, hour=9, s=1.0, a=1.0, **_):                           # wall clock; hour can be fractional
    c.drawCircle(x, y, 60 * s, _fill('#ffffff', a)); c.drawCircle(x, y, 60 * s, _ink(7 * s, a))
    ha = math.radians(hour * 30 - 90); ma = math.radians((hour % 1) * 360 - 90)
    c.drawLine(x, y, x + math.cos(ha) * 30 * s, y + math.sin(ha) * 30 * s, _dk(7 * s, a)); c.drawLine(x, y, x + math.cos(ma) * 46 * s, y + math.sin(ma) * 46 * s, _dk(5 * s, a))

def calendar(c, x, y, num=1, s=1.0, a=1.0, **_):                         # wall calendar page with a number
    _box(c, x - 80 * s, y - 90 * s, 160 * s, 180 * s, '#ffffff', 10 * s, 6 * s, a)
    c.drawRect(skia.Rect.MakeXYWH(x - 77 * s, y - 87 * s, 154 * s, 44 * s), _fill('#e0312b', a))
    text(c, str(num), x, y + 25 * s, 80 * s, DARK, a)

def sparkle(c, x, y, s=1.0, a=1.0, t=0, **_):
    k = 0.6 + 0.4 * math.sin(t * 12)
    for ang in range(0, 360, 90):
        r = math.radians(ang); c.drawLine(x + math.cos(r) * 8 * s, y + math.sin(r) * 8 * s, x + math.cos(r) * 30 * s * k, y + math.sin(r) * 30 * s * k, _ink(6 * s, a))

def rain_cloud(c, x, y, s=1.0, a=1.0, t=0, **_):                         # little gloom cloud with rain
    for dx, r in ((-50, 40), (0, 55), (50, 40)): c.drawCircle(x + dx * s, y, r * s, _fill('#6b7280', a))
    for k in range(5):
        yy = y + 40 * s + ((t * 400 + k * 37) % 90) * s; xx = x + (k - 2) * 26 * s
        c.drawLine(xx, yy, xx - 6 * s, yy + 20 * s, _ink(5 * s, 0.7 * a))

def crowd_line(c, x0, y, n, s=0.8, t=0, a=1.0, seed=1, **_):             # queue of tiny happy customers (x0 = first)
    import random; r = random.Random(seed)
    for i in range(int(n)):
        f = Fig(x0 + i * 70 * s, y, h=420 * s * r.uniform(0.85, 1.05), color=r.choice(['#5b8def', '#e94b6a', '#9c6ade', '#f2a03c']),
                hair=r.choice([None, 'flat', 'bun', 'spiky', 'long']), acc=r.choice([(), ('cap',)]))
        f.key(0, dir=-1, pose='stand', face='smile'); f.T['lift'].set(0, abs(math.sin(t * 5 + i)) * 6)
        f.draw(c, t)

# ------------------------------------------------------------------------------------------------ panels + scene
class Prop:
    """A keyed prop: fn = one of the draw functions above; any numeric kwarg can be keyed: Prop(cup, x=..).key(1.0, x=..)."""
    def __init__(self, fn, z=0, **kw):
        self.fn, self.z = fn, z; self.T = {n: Track(v) for n, v in kw.items()}
        if 'a' not in self.T: self.T['a'] = Track(1.0)
    def key(self, t, e='inout', **kw):
        for n, v in kw.items():
            if n not in self.T: self.T[n] = Track(v)
            self.T[n].set(t, v, e)
        return self
    def draw(self, c, t):
        kw = {n: tr.at(t) for n, tr in self.T.items()}
        if kw.get('a', 1) <= 0.01: return
        if self.fn in (cup, sparkle, rain_cloud, bubble, crowd_line, chart): kw.setdefault('t', t)
        self.fn(c, **kw)

class Fn:
    """Free-form drawable: Fn(lambda c, t: ..., z=0). Use for anything special (flying bills, shake lines...)."""
    def __init__(self, f, z=0): self.f, self.z = f, z
    def draw(self, c, t): self.f(c, t)

class Panel:
    def __init__(self, side):
        self.side, self.items = side, []
        self.room = Track(None); self.cam = dict(zoom=Track(1.0), cx=Track(PW / 2 if side != 'F' else W / 2), cy=Track(1150.0), shake=Track(0.0))
        self.floor_y = FLOOR
    def bg(self, t, pal, e='inout'): self.room.set(t, {k: rgb(v) for k, v in pal.items()}, e); return self
    def camera(self, t, zoom=None, cx=None, cy=None, shake=None, e='inout'):
        for n, v in (('zoom', zoom), ('cx', cx), ('cy', cy), ('shake', shake)):
            if v is not None: self.cam[n].set(t, v, e)
        return self
    def add(self, obj, z=None):
        if z is not None: obj.z = z
        self.items.append(obj); return obj
    def draw(self, c, t, x0, w):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, 0, w, H)); c.translate(x0, 0)
        room = self.room.at(t) or {k: rgb(v) for k, v in WARM.items()}
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, H), skia.Paint(Color4f=skia.Color4f(*room['wall'], 1)))
        z = self.cam['zoom'].at(t); cx, cy = self.cam['cx'].at(t), self.cam['cy'].at(t); sk = self.cam['shake'].at(t)
        c.save(); c.translate(w / 2 + math.sin(t * 61) * sk, 1150 + math.cos(t * 47) * sk); c.scale(z, z); c.translate(-cx, -cy)
        c.drawRect(skia.Rect.MakeXYWH(-2000, self.floor_y, 4000 + w, 2000), skia.Paint(Color4f=skia.Color4f(*room['floor'], 1)))
        c.drawRect(skia.Rect.MakeXYWH(-2000, self.floor_y - 16, 4000 + w, 16), skia.Paint(Color4f=skia.Color4f(*room['trim'], 1)))
        for it in sorted(self.items, key=lambda o: o.z): it.draw(c, t)
        c.restore(); c.restore()

class Scene:
    """One beat: dur seconds, panels L and R (split) and/or F (full width). split = Track of the split amount (1 = split,
    0 = full panel F shown); divider is drawn between L and R."""
    def __init__(self, dur):
        self.dur = dur; self.L, self.R, self.F = Panel('L'), Panel('R'), Panel('F'); self.split = Track(1.0)
        self.overlay = []                                               # Fn drawables in screen space, on top
    def draw(self, c, t):
        sp = self.split.at(t)
        if sp < 0.999: self.F.draw(c, t, 0, W)
        if sp > 0.001:
            w = PW * sp; c.save()
            self.L.draw(c, t, -PW * (1 - sp), PW); self.R.draw(c, t, W - PW * sp, PW)
            c.restore()
            if sp > 0.98:
                c.drawRect(skia.Rect.MakeXYWH(W / 2 - 4, 0, 8, H), skia.Paint(Color4f=col('#d9dbe0')))
        for o in self.overlay: o.draw(c, t)

def render(scenes, out_mp4, fps=30, audio=None, start=None, end=None, preview_pngs=None, crf=18):
    """Render [(scene, t_start_global)] back to back into out_mp4 (raw frames piped to ffmpeg). preview_pngs = list of
    global times to save as PNG instead (quick checks)."""
    import subprocess, numpy as np
    total = sum(s.dur for s in scenes)
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    def frame_at(gt):
        acc = 0.0
        for s in scenes:
            if gt < acc + s.dur or s is scenes[-1]: return s, gt - acc
            acc += s.dur
    if preview_pngs:
        for gt in preview_pngs:
            s, t = frame_at(gt); c = surf.getCanvas(); c.clear(skia.ColorWHITE); s.draw(c, t)
            surf.makeImageSnapshot().save(preview_pngs[gt] if isinstance(preview_pngs, dict) else f'/tmp/stick_{gt:.2f}.png', skia.kPNG)
        return
    n0 = int((start or 0) * fps); n1 = int(round((end if end is not None else total) * fps))
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-']
    if audio: cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', str(crf), '-preset', 'medium', '-movflags', '+faststart', out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        s, t = frame_at(n / fps); c = surf.getCanvas(); c.clear(skia.ColorWHITE); s.draw(c, t)
        img = surf.makeImageSnapshot(); p.stdin.write(img.tobytes() if hasattr(img, 'tobytes') else np.asarray(img).tobytes())
    p.stdin.close(); p.wait()
    return n1 - n0
