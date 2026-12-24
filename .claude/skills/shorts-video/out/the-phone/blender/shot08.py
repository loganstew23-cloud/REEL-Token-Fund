"""Shot 8, day 10000, same night: the old builder gives his robot the pencil and points down. It walks out, comes in below, holds the pencil out. The old scroller looks up, puts the phone aside and slowly takes it."""
import life as L, math
V = L.V
s = L.Shot(8)
ST = dict(lf=(.74, 1.55, .045), rf=(.42, 1.58, .045))
def stroll(b, t0, t1, pts, y0, y1, stride=.66, dip=.05, e0=.16, e1=.16):
    """Walk along a rounded path with planted feet. Speed: soft start (e0) and stop (e1); 0 = already / still walking at the cut."""
    P = [V((x, y, 0)) for x, y in pts]; Q = [P[0]]
    for i in range(1, len(P) - 1):       # round every corner
        r = min(.42, (P[i] - P[i - 1]).length * .5, (P[i + 1] - P[i]).length * .5); a = P[i] + (P[i - 1] - P[i]).normalized() * r; c = P[i] + (P[i + 1] - P[i]).normalized() * r
        Q += [a.lerp(P[i], u / 8).lerp(P[i].lerp(c, u / 8), u / 8) for u in range(9)]
    Q.append(P[-1]); S = [0]
    for a, c in zip(Q, Q[1:]): S.append(S[-1] + (c - a).length)
    tot = S[-1]
    def at(d):
        d = max(0, min(tot, d)); i = max(j for j in range(len(S) - 1) if S[j] <= d + 1e-9); q = (Q[i + 1] - Q[i]); return Q[i] + q * ((d - S[i]) / max(1e-9, S[i + 1] - S[i]))
    def go(d): v = at(d + .06) - at(d - .06); return math.degrees(math.atan2(v.x, -v.y))
    def near(a, ref): return a + 360 * round((ref - a) / 360)
    def way(t):                          # metres walked at time t
        x = max(0, min(1, (t - t0) / (t1 - t0))); q = 1 - e0 / 2 - e1 / 2
        return tot * ((x * x / (2 * e0) if e0 and x < e0 else x - e0 / 2 if x <= 1 - e1 else 1 - e0 / 2 - e1 / 2 - (1 - x)**2 / (2 * e1)) / q)
    N = 40; ref = y0; yaw = {}
    for i in range(N + 1):
        t = t0 + (t1 - t0) * i / N; d = way(t); g = near(go(d), ref); ref = g; w = L.smooth(0, .22, t - t0) * (1 if y1 is None else 1 - L.smooth(-.30, 0, t - t1))
        if w < 1: o = near(y0 if t < (t0 + t1) / 2 else y1, g); g = o + (g - o) * w
        q = at(d); b.pose(t, p=(q.x, q.y), yaw=g); yaw[i] = g
    Y = lambda t: yaw[max(0, min(N, round((t - t0) / (t1 - t0) * N)))]
    n = max(2, round(tot / stride)); inv = lambda d: next(t0 + (t1 - t0) * i / 400 for i in range(401) if way(t0 + (t1 - t0) * i / 400) >= d - 1e-6)
    foot = lambda f, d, y: s_loc(b, at(d), y, f); H = b.H * b.k; b.pose(t0, h=H, lean=b.T['lean'](t0) or 0)
    cur = {f: foot(f, 0, Y(t0)) for f in ('lf', 'rf')}; [b.pose(t0, **{f: c}) for f, c in cur.items()]
    for j in range(n):                   # step j: foot lands ahead of the hip, which is then in the middle of the next step
        f = ('lf', 'rf')[j % 2]; a, c = inv(tot * j / n), inv(tot * (j + 1) / n); d = tot if j >= n - 2 and e1 else min(tot, tot * (j + 1.5) / n); a -= .10 * (c - a) if j else 0; m = (a + c) / 2
        new = foot(f, d, Y(c) if j < n - 1 else Y(t1)); old = cur[f]; mid = old.lerp(new, .5) + V((0, 0, .075 * b.k)); b.pose(a, **{f: old}); b.pose(m, **{f: mid}); b.pose(c, **{f: new}); cur[f] = new
        b.pose(m, h=H - .012); b.pose(c, h=H - dip if j < n - 1 or not e1 else H)
    return at, way
def s_loc(b, p, y, f): return b.loc(p, y, 0, b.rest(f))
def swing(b, t0, t1, n, hands=('lh', 'rh'), a=.16):
    """Arms swing n steps between t0 and t1 (left arm back when the left foot goes forward)."""
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n; q = 0 if j in (0, n) else (a if j % 2 else -a)
        for h in hands: l, f, u = b.REST[h]; b.pose(t, **{h + 'l': (l, f + (-q if h == 'lh' else q), u + (.03 if q else 0))})
# ---------------- top
A = s.man('A', 1); K = s.man('K', 1, k=.97); R1 = s.bot('R1', 1); R2 = s.bot('R2', 1, k=.62)
THL, THR = (.12, .38, .06), (-.12, .38, .06)
G, PT = (.05, 1.56, .88), (.16, 1.60, .44)             # where the pencil changes hands, top; where he points: the floor
A.pose(0, **L.SEAT, **ST, lean=20, nod=10, lhl=THL, rhl=THR); A.pose(.06, yaw=-12, lean=20, nod=10, rhl=THR)
A.pose(.52, yaw=-60, lean=32, nod=-8, rh=G); A.pose(.86, yaw=-60, lean=32, nod=-8, rh=G, lhl=THL)
A.pose(1.02, yaw=-58, lean=28, nod=10, rh=(.10, 1.62, .74)); A.pose(1.14, rh=PT, nod=24, yaw=-56, lean=28); A.pose(1.26, rh=(.16, 1.60, .56)); A.pose(1.38, rh=PT); A.pose(1.62, rh=PT, nod=24, yaw=-56, lean=28)
A.pose(2.05, nod=-2, yaw=-74, lean=16, rhl=THR); A.pose(2.9, nod=-2, yaw=-74, lean=16); A.pose(3.5, **L.SEAT, lean=20, nod=25)
K.pose(0, p=(-.45, 2.9), yaw=40, nod=0).pose(.3, nod=6).pose(1.4, yaw=40, nod=6).pose(1.9, yaw=-30, nod=2).pose(2.8, yaw=-30, nod=2).pose(3.6, yaw=40, nod=10)
R2.pose(0, p=(-1.6, .95), yaw=40, turn=0).pose(.3, turn=0, nod=0).pose(.7, turn=35, nod=-6).pose(1.5, turn=35, nod=-6).pose(2.0, turn=110, nod=-6).pose(3.0, turn=110, nod=-6).pose(3.6, turn=0, nod=0)
R1.pose(0, p=(-1.05, 1.75), yaw=35, turn=0, nod=0, lh='rest', rh='rest')
stroll(R1, .04, .66, [(-1.05, 1.75), (-.45, 1.62)], 35, 88, stride=.3, dip=.03, e0=.25, e1=.3)
HO = (-.02, 1.52, .88)
R1.pose(.22, rh='rest', turn=0, nod=0, lean=0); R1.pose(.70, rh=HO, turn=8, nod=14, lean=9); R1.pose(.88, rh=HO, turn=8, nod=14, lean=9)
CAR = (-.24, .26, .12)                                 # carries the pencil in front of him
R1.pose(1.14, rhl=CAR, turn=5, nod=14, lean=0, lh='rest'); R1.pose(1.28, nod=28); R1.pose(1.42, nod=28, turn=5, lean=0); R1.pose(1.7, nod=0, turn=0, lean=5)
stroll(R1, 1.38, 2.85, [(-.45, 1.62), (-1.60, 2.60), (-1.60, 4.15), (-.88, 4.2)], 88, None, e0=.18, e1=0)      # out, then right behind the wall
swing(R1, 1.38, 2.85, 5, ('lh',)); s.door[1].ang.key(0, 0).key(1.46, 0).key(1.88, 84).key(2.72, 84).key(3.05, 0)
GONE = 2.85
s.on(lambda t: [setattr(o, 'hide_render', True) for r, g in R1.parts.values() for o in r + g] if t >= GONE else None)
pc = s.pencil(1).show(0, GONE)
pc.hold(-1, .80, A, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0); pc.hold(.80, 99, R1, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0)
pc.o.scale = (1.7,) * 3                                # a bit big, so it reads on a phone (shot 7 too)
pk = s.pencil(1); pk.hold(-1, 99, K, 'rh', rot=(80, 0, 0), blend=0)
# ---------------- bottom
B = s.man('B', 0); LAP = dict(lhl=(.05, .30, .05), rhl=(-.05, .30, .05))
B.pose(0, **L.SEAT, **ST, lean=14, nod=5, **LAP); B.pose(1.2, nod=14, lean=16); B.pose(2.75, **L.SEAT, lean=16, nod=14, **LAP)
ph = s.phone(B); ph.glow.key(0, 0)
class Steady:      # phone stays with the left hand
    @property
    def J(q): J = dict(B.J); J['rh'] = J['lh'] - J['side'] * .10; return J
ph.b = Steady(); ph.off(4.53, 99, (.98, 2.15, .47), (0, 0, -20))
B.pose(3.05, yaw=-42, lean=8, nod=-8); B.pose(4.17, yaw=-42, lean=8, nod=-8, lhl=LAP['lhl']); B.pose(4.55, lh=(.95, 2.13, .52), lean=8, nod=-10); B.pose(4.67, lh=(.95, 2.13, .52)); B.pose(5.05, lhl=(.12, .36, .06), rhl=LAP['rhl'], yaw=-42, lean=8, nod=-10)
G0 = (.17, 1.46, .90)
B.pose(5.45, rh=(.32, 1.60, .84), lean=20); B.pose(5.72, rh=G0, lean=32, nod=-14, yaw=-46); B.pose(5.85, rh=G0, lean=32, nod=-14, yaw=-46); B.pose(6.23, rhl=(-.14, .34, .20), lean=8, nod=-8, yaw=-35)
Rb = s.bot('R1b', 0); s.on(lambda t: [setattr(o, 'hide_render', True) for r, g in Rb.parts.values() for o in r + g] if t < 2.55 else None)
T0, T1 = 2.58, 4.83
Rb.pose(0, p=(-.88, 4.2), yaw=-90, rhl=CAR, lh='rest', turn=0, nod=0)
stroll(Rb, T0, T1, [(-.88, 4.2), (-1.60, 4.15), (-1.60, 2.60), (-.12, 1.45)], -90, 70, stride=.70, dip=.06, e0=0, e1=.22)
swing(Rb, T0, T1, 5, ('lh',)); RO = (.10, 1.42, .92)
Rb.pose(4.35, turn=0, nod=0, lean=4); Rb.pose(4.75, turn=42, nod=12, lean=0, rhl=CAR); Rb.pose(5.11, rh=RO, nod=16, lean=9); Rb.pose(5.83, rh=RO, nod=16, lean=9, turn=42); Rb.pose(6.21, rh='rest', lean=0, nod=8, turn=42)
s.door[0].ang.key(0, 0).key(2.48, 0).key(2.88, 80)
pb = s.pencil(0).show(2.55)
pb.hold(-1, 5.79, Rb, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0); pb.hold(5.79, 99, B, 'rh', off=(0, .02, .055), rot=(5, 0, 0), blend=0)
pb.o.scale = (1.7,) * 3
s.run()
