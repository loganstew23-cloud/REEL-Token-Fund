"""THE PHONE motion kit. Nothing is keyframed in Blender: every moving thing is a function of time t (SECONDS), and run() sets the scene for each frame.
  import life as L; s = L.Shot(4, day=365)            # both rooms, dressed for that day (stage_top / stage_bot below)
  A = s.man('A', 1); A.pose(0, p=(.2, 1.6), yaw=90); A.pose(1.2, rh=(.7, 1.7, 1.3)); A.walk(2, 3.4, (.6, 1.4)); s.run()
Room coordinates: x left/right (-2.15..2.15), y away from the camera (0 front .. 3.6 back wall), z up from that room's own floor. room 1 = top, 0 = bottom.
yaw (degrees): 0 faces the camera, 90 faces screen right, -90 screen left, 180 faces the back wall.
Body-local points (l, f, u): l = towards HIS LEFT, f = forward, u = up from the HIP joint (scaled with k).
Test: python shotNN.py -- <t[,t2,..]> <pct> <spp>  -> renders/tmp/key/sNN_t.jpg   |  -- strip <n> <pct> <spp> -> one picture with n moments, sNN_strip.jpg   |  -- anim <pct> <spp> (lead only)"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world as W
from mathutils import Vector, Matrix, Quaternion
V = Vector; OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24; D = W.DEP
LEN = {1: 5.5, 2: 4.0, 3: 4.0, 4: 5.0, 5: 5.0, 6: 4.5, 7: 5.0, 8: 6.25, 9: 6.0}     # seconds per shot
DAY = {1: 1, 2: 30, 3: 100, 4: 365, 5: 1000, 6: 3650, 7: 10000, 8: 10000, 9: 10000}
def smooth(a, b, t): t = max(0, min(1, (t - a) / (b - a))) if b > a else float(t >= b); return t * t * (3 - 2 * t)
class Tr:
    """Track: keys (t, number or point); smooth monotone curve through them (never overshoots, a repeated value holds still)."""
    def __init__(s, v=None): s.k = []; s.d = v
    def key(s, t, v):
        v = tuple(v) if hasattr(v, '__len__') else (float(v),); s.k = sorted([q for q in s.k if abs(q[0] - t) > 1e-6] + [(t, v)]); return s
    def __call__(s, t):
        K = s.k
        if not K: return s.d
        o = lambda v: v[0] if len(v) == 1 else V(v)
        if t <= K[0][0]: return o(K[0][1])
        if t >= K[-1][0]: return o(K[-1][1])
        i = max(j for j in range(len(K)) if K[j][0] <= t); r = []
        for c in range(len(K[0][1])):
            m = lambda j: (K[j + 1][1][c] - K[j][1][c]) / (K[j + 1][0] - K[j][0])
            def tan(j):
                if j in (0, len(K) - 1): return 0
                a, b = m(j - 1), m(j); return 0 if a * b <= 0 else 2 * a * b / (a + b)
            h = K[i + 1][0] - K[i][0]; x = (t - K[i][0]) / h; a, b = K[i][1][c], K[i + 1][1][c]
            r.append((2 * x**3 - 3 * x**2 + 1) * a + (x**3 - 2 * x**2 + x) * h * tan(i) + (-2 * x**3 + 3 * x**2) * b + (x**3 - x**2) * h * tan(i + 1))
        return o(tuple(r))
def fwd(y): y = math.radians(y); return V((math.sin(y), -math.cos(y), 0))
def left(y): y = math.radians(y); return V((math.cos(y), math.sin(y), 0))
# ---------------------------------------------------------------- bodies (people and robots share the same controls)
class Body:
    H, LEAN = .90, 0; REST = dict(lh=(.20, .05, -.12), rh=(-.20, .05, -.12), lf=(.10, 0, None), rf=(-.10, 0, None)); STRIDE = .60; ANK = .045; TOR, NEC = .45, .25
    def base(s, name, room, k):
        s.name, s.room, s.k = name, room, k; s.T = {q: Tr() for q in ('p', 'yaw', 'h', 'lean', 'nod', 'turn', 'le', 're', 'lk', 'rk')}; s.L, s.G, s.Wt, s.walks, s.vis = {}, {}, {}, [], Tr(1); s.breathe = 1; s.J = {}
        for q in ('lh', 'rh', 'lf', 'rf'): s.L[q], s.G[q], s.Wt[q] = Tr(), Tr(), Tr()
        s.phase = random.random() * 6
    def pose(s, t, **P):
        """Set any of these at time t (what you leave out keeps running on its own keys, so repeat a value to HOLD it before a move):
        p=(x, y) · yaw · h (hip height, standing .90, on the sofa .50) · lean (body forward, deg) · nod (head forward, deg) · turn (head to HIS LEFT, deg)
        lh / rh / lf / rf = hands / feet in ROOM coordinates (they stay there while the body moves); lhl / rhl / lfl / rfl = the same, body-local (l, f, u); 'rest' = hanging arm / standing foot.
        le re lk rk = where elbows / knees point, body-local direction."""
        for q, v in P.items():
            if q in s.G or (q[:-1] in s.G and q[-1] == 'l'):
                g = q in s.G; b = q if g else q[:-1]
                if v == 'rest': g = False; v = s.rest(b)
                K = s.Wt[b].k; new = 1 if g else 0; prev = [q for q in K if q[0] < t]; old = prev[-1][1][0] if prev else 0
                if old != new: s.Wt[b].key(max(prev[-1][0] if prev else -9, t - .5), old)      # changing between room and body space: blend over the last .5 s
                (s.G if g else s.L)[b].key(t, v); s.Wt[b].key(t, new)
            else: s.T[q].key(t, v)
        return s
    def rest(s, b): l, f, u = s.REST[b]; return (l, f, u if u is not None else -9)
    def walk(s, t0, t1, to, yaw=None, frm=None):
        """Walk with planted feet from where he stands (or frm) to (x, y) between t0 and t1, turned the way he goes; yaw = direction at the end. About .6 m per step, 2 steps a second is calm."""
        a = V(frm or s.T['p'](t0)).to_2d(); b = V(to); d = b - a; go = math.degrees(math.atan2(d.x, -d.y)); y0 = s.T['yaw'](t0) or 0
        if frm: s.T['p'].key(t0, frm)
        while go - y0 > 180: go -= 360
        while go - y0 < -180: go += 360
        ye = go if yaw is None else yaw
        while ye - go > 180: ye -= 360
        while ye - go < -180: ye += 360
        s.T['p'].key(t0, a); s.T['yaw'].key(t0, y0).key(t0 + .25, go).key(max(t0 + .26, t1 - .25), go).key(t1 + .05, ye); s.T['p'].key(t1, b)
        n = max(2, round(d.length / (s.STRIDE * s.k))); s.walks.append((t0, t1, a, b, n, y0, ye)); return s
    def loc(s, p, yaw, h, q): l, f, u = (c * s.k for c in q); u = s.ANK * s.k if q[2] <= -9 else h + u; return V((p.x, p.y, 0)) + left(yaw) * l + fwd(yaw) * f + V((0, 0, u))
    def solve(s, t):
        T = s.T; p = V(T['p'](t) or (0, 1.5)); yaw = T['yaw'](t) or 0; k = s.k; h = T['h'](t); h = s.H * k if h is None else h; lean = T['lean'](t); lean = s.LEAN if lean is None else lean; nod = T['nod'](t) or 0; turn = T['turn'](t) or 0; feet = {}; sw = 0
        for (t0, t1, a, b, n, y0, y1) in s.walks:
            if t0 <= t < t1:
                x = (t - t0) / (t1 - t0); e = .12; g = lambda x: (x * x / (2 * e) if x < e else (x - e / 2 if x < 1 - e else 1 - e - (1 - x)**2 / (2 * e))) / (1 - e); u = g(x); q = a.lerp(b, u); p = q; i = min(n - 1, int(u * n)); w = u * n - i; go = math.degrees(math.atan2((b - a).x, -(b - a).y))
                def plant(f, j):     # where foot f stands after j of its steps
                    if j <= 0: return s.loc(a.to_3d(), y0, 0, s.rest(f))
                    m = 2 * j - (1 if f == 'lf' else 0)      # global step number that put it there
                    if m >= n - 1: return s.loc(b.to_3d(), y1, 0, s.rest(f))
                    return s.loc(a.lerp(b, min(1, (m + .5) / n)).to_3d(), go, 0, s.rest(f))
                for f, o in (('lf', 0), ('rf', 1)):
                    done = (i + 1 - o) // 2 if (i % 2) != o else (i - o) // 2
                    if i % 2 == o:
                        z = smooth(0.05, .95, w); A0, B0 = plant(f, done), plant(f, done + 1); feet[f] = A0.lerp(B0, z) + V((0, 0, .085 * k * math.sin(math.pi * z)))
                    else: feet[f] = plant(f, done)
                sw = math.sin(math.pi * u * n + 0) * min(1, x * 8, (1 - x) * 8) * (-1 if True else 1); h -= .035 * k * min(1, x * 8, (1 - x) * 8) * (.6 + .4 * math.cos(2 * math.pi * u * n)); lean += 3 * min(1, x * 8, (1 - x) * 8)
        br = math.sin(t * 1.7 + s.phase) * s.breathe; h += .003 * br; F, S_ = fwd(yaw), left(yaw); hip = V((p.x, p.y, h)); r = math.radians(lean + .6 * br); up = V((0, 0, 1))
        ch = hip + (up * math.cos(r) + F * math.sin(r)) * s.TOR * k; r2 = r + math.radians(nod); hd = ch + (up * math.cos(r2) + F * math.sin(r2)) * s.NEC * k; P = {}
        for b in ('lh', 'rh', 'lf', 'rf'):
            w = s.Wt[b](t) or 0; q = s.L[b](t); q = s.rest(b) if q is None else tuple(q); a = s.loc(p, yaw, h, q)
            if b in feet: a = feet[b]
            elif b[1] == 'h' and sw and w < .5 and abs(q[2] - s.rest(b)[2]) < .06: a = a + F * (sw * .17 * k * (1 if b == 'lh' else -1)) + up * (.02 * k)
            elif b[1] == 'h' and q == s.rest(b) and w == 0: a = a + F * (math.sin(math.radians(lean)) * .25 * k)
            if w > 0 and s.G[b].k: a = a.lerp(V(s.G[b](t)), w)
            P[b] = a
        for b, dflt in (('le', (.45, -.5, -1)), ('re', (-.45, -.5, -1)), ('lk', (.12, 1, .2)), ('rk', (-.12, 1, .2))): q = T[b](t) or dflt; P[b] = S_ * q[0] + F * q[1] + up * q[2]
        P.update(hip=hip, chest=ch, head=hd, side=S_, face=F, yaw=yaw, turn=turn, up2=(up * math.cos(r2) + F * math.sin(r2)), up1=(up * math.cos(r) + F * math.sin(r))); return P
    def hand(s, b, t=None): return s.J[b]          # solved hand position in room coordinates (after apply)
class Man(Body):
    def __init__(s, shot, name, room, k=1.0, rgb=(.78, .80, .84)): s.base(name, room, k); s.o = W.Stick(name, shot.room[room], k, rgb)
    def apply(s, t):
        P = s.solve(t); on = s.vis(t) > .5; J = s.o.key(None, **{q: P[q] for q in ('hip', 'chest', 'head', 'lh', 'rh', 'lf', 'rf', 'side', 'face', 'le', 're', 'lk', 'rk')}); s.J = dict(P, lh=J['lfa'][1], rh=J['rfa'][1], lf=J['lsh'][1], rf=J['rsh'][1])
        for o in s.o.o.values(): o.hide_render = not on
def mat3(z, y):
    """Rotation whose local -Z runs along z and whose local -Y (front) is as close to y as it can be."""
    Z = -V(z).normalized(); Y = -V(y); Y = (Y - Z * Y.dot(Z)).normalized(); X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
class Bot(Body):
    """The robot. real / ghost per part index (W.PARTS): b.built(t, 17) = parts 0..16 are metal from t on (also takes a set). b.eyes = Tr 0..1 (light in eyes and chest)."""
    H = .92; REST = dict(lh=(.315, .0, -.15), rh=(-.315, 0, -.15), lf=(.11, 0, None), rf=(-.11, 0, None)); STRIDE = .5; ANK = .10; TOR, NEC = .52, .10
    GR = dict(pelvis=(8, 9), torso=(10, 11, 12, 17, 22), head=(23,), lth=(3,), lsh=(1, 2), lft=(0,), rth=(7,), rsh=(5, 6), rft=(4,), lua=(13,), lfa=(14, 15, 16), rua=(18,), rfa=(19, 20, 21))
    PIV = dict(pelvis=(0, 0, .925), torso=(0, 0, .925), head=(0, 0, 1.56), lth=(.11, 0, .925), lsh=(.11, 0, .525), lft=(.11, 0, .10), rth=(-.11, 0, .925), rsh=(-.11, 0, .525), rft=(-.11, 0, .10), lua=(.315, 0, 1.44), lfa=(.315, 0, 1.115), rua=(-.315, 0, 1.44), rfa=(-.315, 0, 1.115))
    def __init__(s, shot, name, room, k=1.0, built=24):
        s.base(name, room, k); s.eyes = Tr(1); s.breathe = 0; root = W.link(bpy.data.objects.new(name, None), shot.room[room]); root.scale = (k,) * 3; s.root = root; s.set = []; s.cur = None; m = W.mat(f'eye_{name}', rgb=(.4, .72, 1), emit=1); s.eye = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; s.g = {}; s.parts = {}
        for n, pv in s.PIV.items(): e = s.g[n] = W.link(bpy.data.objects.new(f'{name}_{n}', None), root); e.rotation_mode = 'QUATERNION'
        A, B = W.robot(None, (0, 0, 0), 0, 24), W.robot(None, (0, 0, 0), 0, 0); own = {i: n for n, q in s.GR.items() for i in q}
        for i in range(24):
            s.parts[i] = (A['real'][i], B['ghost'][i])
            for o in A['real'][i] + B['ghost'][i]:
                o.parent = s.g[own[i]]; o.location = -V(s.PIV[own[i]])
                for q in o.material_slots:
                    if q.material and q.material.name.startswith('eye0'): q.material = m
        for q in (A, B): bpy.data.objects.remove(q['root'])
        s.built(-1, built)
    def built(s, t, n): s.set = sorted(s.set + [(t, set(range(n)) if isinstance(n, int) else set(n))], key=lambda q: q[0]); return s
    def ghosts(s, on): s.noghost = not on; return s
    noghost = False
    def apply(s, t):
        P = s.solve(t); on = s.vis(t) > .5; now = [q for a, q in s.set if a <= t][-1]; S_, F = P['side'], P['face']; up1 = P['up1']; hip, k = P['hip'], s.k; up = V((0, 0, 1)); J = {}
        for i, (r, g) in s.parts.items():
            for o in r: o.hide_render = not (on and i in now)
            for o in g: o.hide_render = not (on and i not in now and not s.noghost)
        def put(n, at, m): e = s.g[n]; e.location = at / k; e.rotation_quaternion = m.to_quaternion()
        put('pelvis', hip, mat3(-up, F)); put('torso', hip, mat3(-up1, F)); q = Quaternion(P['up2'], math.radians(P['turn'])); hd = hip + up1 * .635 * k; put('head', hd, mat3(-P['up2'], q @ F)); J['head'] = hd + P['up2'] * .15 * k
        for a, sg in (('l', 1), ('r', -1)):
            sh = hip + up1 * .515 * k + S_ * sg * .315 * k; e, h = W.Stick.ik(sh, P[a + 'h'], .325 * k, .355 * k, P[a + 'e']); put(a + 'ua', sh, mat3(e - sh, F if abs((e - sh).normalized().dot(F)) < .95 else up)); put(a + 'fa', e, mat3(h - e, F if abs((h - e).normalized().dot(F)) < .95 else up)); J[a + 'h'] = h
            hp = hip + S_ * sg * .11 * k; kn, f = W.Stick.ik(hp, P[a + 'f'], .40 * k, .425 * k, P[a + 'k']); put(a + 'th', hp, mat3(kn - hp, F)); put(a + 'sh', kn, mat3(f - kn, F)); put(a + 'ft', f, mat3(-up, F)); J[a + 'f'] = f
        s.eye.default_value = .25 + 11 * s.eyes(t) * on; s.J = dict(P, **J)
# ---------------------------------------------------------------- props
class Prop:
    """Any object: q = s.prop(obj); q.at(t, loc, rot) keys it in room coordinates (rot = degrees x, y, z); q.hold(t0, t1, A, 'rh', off=(l, f, u), rot=(..)) sticks it to a hand (rot is body-local, off in metres); q.show(t0, t1)."""
    def __init__(s, o): s.o = o; s.L, s.R = Tr(), Tr(); s.H = []; s.vis = []; s.base = o.location.copy(), [math.degrees(a) for a in o.rotation_euler]
    def at(s, t, loc=None, rot=None):
        if loc is not None: s.L.key(t, loc)
        if rot is not None: s.R.key(t, rot)
        return s
    def hold(s, t0, t1, body, hand='rh', off=(0, 0, 0), rot=(0, 0, 0), blend=.12): s.H.append((t0, t1, body, hand, off, rot, blend)); return s
    def show(s, t0, t1=1e9): s.vis.append((t0, t1)); return s
    def apply(s, t):
        l = s.L(t); l = s.base[0] if l is None else l; r = s.R(t); r = s.base[1] if r is None else r; q = _eul(r)
        for t0, t1, b, h, off, rot, bl in s.H:
            if t0 <= t < t1:
                y = b.J['yaw']; hp = b.J[h] + left(y) * off[0] + fwd(y) * off[1] + V((0, 0, off[2])); w = min(1, (t - t0) / bl if bl else 1, (t1 - t) / bl if bl and t1 < 1e8 else 1); w = smooth(0, 1, w); l = V(l).lerp(hp, w); q = q.slerp(Quaternion((0, 0, 1), math.radians(y)) @ _eul(rot), w)
        s.o.location = l; s.o.rotation_mode = 'QUATERNION'; s.o.rotation_quaternion = q
        if s.vis: hide(s.o, not any(a <= t < b for a, b in s.vis))
def _eul(r): from mathutils import Euler; return Euler([math.radians(a) for a in r]).to_quaternion()
def hide(o, h):
    o.hide_render = h
    for c in o.children: hide(c, h)
class Phone:
    """His phone. Held between both hands (or in one), screen towards his head. ph.glow = Tr 0..1; ph.off(t0, t1, loc, rot) = it lies somewhere instead (rot degrees, (0,0,0) = flat, screen up)."""
    def __init__(s, shot, body, one=None):
        r = shot.room[body.room]; s.b, s.one, s.glow, s.away = body, one, Tr(1), []; n = body.name; s.e = W.link(bpy.data.objects.new('phone', None), r); s.e.rotation_mode = 'QUATERNION'
        W.box('phone', (-.040, -.082, -.004), (.040, .082, .004), W.mat('phoneback', rgb=(.16, .21, .32), rough=.25, coat=.5), s.e, .003); W.box('screen', (-.036, -.078, .0041), (.036, .078, .0046), W.mat(f'screen{n}', rgb=(.55, .75, 1), emit=10), s.e, 0); s.em = W.mat(f'screen{n}').node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        s.l = W.lamp('phone', (0, 0, .02), 1.6, (.45, .68, 1), .08, 'AREA', s.e); s.l.rotation_euler = (math.pi, 0, 0); s.k = 1.0; s.e.scale = (1.25,) * 3
    def off(s, t0, t1, loc, rot=(0, 0, 0)): s.away.append((t0, t1, V(loc), rot)); return s
    def apply(s, t):
        g = max(0, s.glow(t)); j = int(t * 1.6); g *= .86 + .14 * random.Random(j * 7 + 3).random(); s.em.default_value = 10 * g; s.l.data.energy = 1.9 * g * s.k; J = s.b.J
        m = J['rh' if s.one == 'rh' else 'lh'] if s.one else (J['lh'] + J['rh']) / 2; n = (J['head'] - m).normalized(); m = m + n * .035; x = J['side']; y = n.cross(x).normalized(); x = y.cross(n); q = Matrix((x, y, n)).transposed().to_quaternion()
        for t0, t1, l, r in s.away: w = smooth(t0, t0 + .18, t) * (1 - smooth(t1 - .18, t1, t)); m = m.lerp(l, w); q = q.slerp(_eul(r), w)
        s.e.location = m; s.e.rotation_quaternion = q
class Door:
    """Door in the back wall, hinge on the left, opens into the hall. d.ang = Tr degrees (0 shut, 85 open); the hall light follows it."""
    def __init__(s, shot, i, light=1.0):
        a, b, z = W.DOOR; r = shot.room[i]; s.ang = Tr(0); s.light = light; s.h = W.link(bpy.data.objects.new('hinge', None), r); s.h.location = (a, D + .06, 0); w = b - a; m = W.mat(f'door{i}', rgb=(.10, .15, .27) if i else (.075, .09, .125), rough=.45)
        W.box('door', (.004, 0, .008), (w - .004, .045, z - .004), m, s.h); [W.box('panel', (.1, -.008, c), (w - .1, .004, e), m, s.h, .012) for c, e in ((.18, .85), (1.0, 1.85))]; W.cylinder('knob', (w - .07, -.06, .98), (w - .07, 0, .98), .022, W.mat('joint'), s.h)
        hm = W.mat('hall', rgb=(.30, .38, .52), rough=.8)
        for q0, q1 in (((a - .35, D + 1.5, 0), (b + .55, D + 1.6, 2.5)), ((a - .45, D + .2, 0), (a - .35, D + 1.6, 2.5)), ((b + .55, D + .2, 0), (b + .65, D + 1.6, 2.5)), ((a - .45, D + .2, 2.45), (b + .65, D + 1.6, 2.55)), ((a - .45, D + .02, -.05), (b + .65, D + 1.6, 0))): W.box('hall', q0, q1, hm, r, 0)
        s.l = W.lamp('hall', ((a + b) / 2, D + .75, 2.35), 0, (.62, .8, 1), .5, 'AREA', r, look=((a + b) / 2, D + .7, 0)); s.l2 = W.lamp('hallspill', ((a + b) / 2, D + .55, 1.7), 0, (.6, .78, 1), .35, 'AREA', r, look=(-.9, 1.2, .1))
    def apply(s, t): g = s.ang(t); s.h.rotation_euler = (0, 0, math.radians(g)); e = min(1, max(0, g) / 50) * s.light; s.l.data.energy = 60 * e; s.l2.data.energy = 24 * e
# ---------------------------------------------------------------- walls that turn from grey to blueprint
def bloom(name, floor=False):
    """Grey wall / wood floor that becomes blueprint in a growing circle. Returns (material, radius socket, centre socket)."""
    g = W.mat('floor0', 'dark_wood', size=2.0, tint=(.15, .235, .42)) if floor else W.mat('wall0', 'grey_plaster_03', size=2.2, tint=(.085, .12, .20), bump=.7)
    m = W.blueprint(name); N, K = m.node_tree.nodes, m.node_tree.links; new = N.new('ShaderNodeBsdfPrincipled'); base = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (2 if floor else 2.2),) * 3; K.new(tc.outputs['Object'], mp.inputs[0])
    def img(k, nc):
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f"{W.R}/tex/{'dark_wood' if floor else 'grey_plaster_03'}_{k}.jpg", check_existing=True); n.projection = 'BOX'; n.projection_blend = .15; K.new(mp.outputs[0], n.inputs[0])
        if nc: n.image.colorspace_settings.name = 'Non-Color'
        return n.outputs[0]
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs[7].default_value = (*((.15, .235, .42) if floor else (.085, .12, .20)), 1); K.new(img('diff', 0), x.inputs[6]); K.new(x.outputs[2], new.inputs['Base Color']); K.new(img('rough', 1), new.inputs['Roughness']); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1 if floor else .7; K.new(img('nor', 1), nm.inputs['Color']); K.new(nm.outputs[0], new.inputs['Normal'])
    c = N.new('ShaderNodeCombineXYZ'); r = N.new('ShaderNodeValue'); r.outputs[0].default_value = 0; ds = N.new('ShaderNodeVectorMath'); ds.operation = 'DISTANCE'; K.new(tc.outputs['Object'], ds.inputs[0]); K.new(c.outputs[0], ds.inputs[1])
    def mr(a, b): n = N.new('ShaderNodeMath'); n.operation = 'SUBTRACT'; K.new(r.outputs[0], n.inputs[0]); K.new(ds.outputs['Value'], n.inputs[1]); q = N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs['From Min'].default_value, q.inputs['From Max'].default_value = a, b; K.new(n.outputs[0], q.inputs[0]); return q.outputs[0]
    f = mr(0, .10); edge = N.new('ShaderNodeMath'); edge.operation = 'SUBTRACT'; K.new(mr(-.01, .03), edge.inputs[0]); K.new(mr(.03, .20), edge.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.35, .62, 1, 1); st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = .55; xy = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], xy.inputs[0]); fr = N.new('ShaderNodeMath'); fr.operation = 'GREATER_THAN'; fr.inputs[1].default_value = .004; K.new(xy.outputs[1], fr.inputs[0]); e2 = N.new('ShaderNodeMath'); e2.operation = 'MULTIPLY'; K.new(edge.outputs[0], e2.inputs[0]); K.new(fr.outputs[0], e2.inputs[1]); K.new(e2.outputs[0], st.inputs[0]); K.new(st.outputs[0], em.inputs[1])
    ms = N.new('ShaderNodeMixShader'); K.new(f, ms.inputs[0]); K.new(new.outputs[0], ms.inputs[1]); K.new(base.outputs[0], ms.inputs[2]); ad = N.new('ShaderNodeAddShader'); K.new(ms.outputs[0], ad.inputs[0]); K.new(em.outputs[0], ad.inputs[1]); K.new(ad.outputs[0], N['Material Output'].inputs[0]); return m, r.outputs[0], c
# ---------------------------------------------------------------- the shot
class Shot:
    def __init__(s, n, dress=True, bloom_room=None):
        """bloom_room = 1 or 0: that room is grey and turns to blueprint: s.bloom_at(t0, (x, y, z), speed)."""
        a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['0', '25', '6']; s.args = a; s.n, s.day, s.len = n, DAY[n], LEN[n]; random.seed(4); s.scene = W.scene(int(a[-1]), int(a[-2]), expo=.3); s.things, s.fn, s.room = [], [], {}; s.br = None; s.broom = bloom_room; mats = {}
        s.scene.render.use_persistent_data = True
        if bloom_room is not None: w, r1, c1 = bloom('bloomw'); f, r2, c2 = bloom('bloomf', True); mats[bloom_room] = (w, f); s.br = ((r1, c1), (r2, c2))
        W.mat('shell', rgb=(.62, .66, .74), rough=.32, coat=.5); W.mat('joint', rgb=(.035, .045, .07), rough=.35, metal=.9)      # first maker of a name wins
        for i in (1, 0): s.room[i] = W.flat(i, s.day, *mats.get(i, (None, None)))
        s.door = {i: Door(s, i) for i in (1, 0)}; s.num = {i: bpy.data.objects[s.room[i]['num']] for i in (1, 0)}; skyline(s.room); s.lamps = {}; s.energy = {}
        if dress: stage_top(s, s.day); stage_bot(s, s.day)
    def man(s, name, room, **k): m = Man(s, name, room, **k); s.things.append(m); return m
    def bot(s, name, room, **k): m = Bot(s, name, room, **k); s.things.append(m); return m
    def phone(s, body, one=None): m = Phone(s, body, one); s.fn.append(m.apply); return m
    def prop(s, o): q = Prop(o); s.fn.append(q.apply); return q
    def on(s, f): s.fn.append(f); return f                 # any function of t, runs last on every frame
    def dim(s, room, name): s.energy[(room, name)] = q = Tr(1); return q      # light strength over time, e.g. s.dim(0, 'main').key(1, 1).key(1.2, 0)
    def bloom_at(s, t0, c, speed=2.2):
        for r, q in s.br: [setattr(q.inputs[k], 'default_value', c[k]) for k in range(3)]
        paint = [(W.mat(q).node_tree.nodes['Principled BSDF'].inputs['Base Color'], u, v) for q, u, v in ((f'paint{s.broom}', (.07, .08, .11), (.10, .16, .30)), (f'door{s.broom}', (.075, .09, .125), (.10, .15, .27)))]
        def f(t):
            x = max(0, t - t0); w = smooth(.1, 1.0, x)
            for i, u, v in paint: i.default_value = (*V(u).lerp(V(v), w), 1)
            for r, q in s.br: r.default_value = speed * x * (.35 + .65 * min(1, x)) - .02 if x > 0 else -1
        s.on(f)
    def pencil(s, room): e = W.link(bpy.data.objects.new('pencil', None), s.room[room]); W.cylinder('pencil', (0, 0, -.045), (0, 0, .10), .0095, W.mat('white', rgb=(.8, .85, .95), rough=.35), e, 6); W.mesh('tip', [(.0095 * math.cos(k), .0095 * math.sin(k), .10) for k in range(6)] + [(0, 0, .128)], [(k, (k + 1) % 6, 6) for k in range(6)], W.mat('ptip', rgb=(.6, .82, 1), emit=6), e); return s.prop(e)   # tip points along local +Z
    def draw(s, room, pts, t0, t1, r=.0045, emit=2.2):
        """A white line that grows from t0 to t1. pts in room coordinates (the back wall is y = 3.594). Returns f(t) -> the point where the tip is, to put the hand there."""
        pts = [V(p) for p in pts]; n = 40; L_ = [(b - a).length for a, b in zip(pts, pts[1:])]; tot = sum(L_)
        def at(u):
            d = u * tot
            for a, b, l in zip(pts, pts[1:], L_):
                if d <= l: return a.lerp(b, d / l if l else 0)
                d -= l
            return pts[-1].copy()
        o = W.line([at(i / n) for i in range(n + 1)], r, emit, s.room[room], 'drawn'); u = lambda t: smooth(t0, t1, t); s.on(lambda t: (setattr(o.data, 'bevel_factor_end', max(.0001, u(t))), setattr(o, 'hide_render', t <= t0))); return lambda t: at(u(t))
    def follow(s, body, hand, f, t0, t1, off=(0, 0, 0), n=12):
        """Hand (or foot) follows f(t) from t0 to t1."""
        for i in range(n + 1): t = t0 + (t1 - t0) * i / n; body.pose(t, **{hand: V(f(t)) + V(off)})
    def spark(s, room, loc, t0, t1, k=1.0):
        """Welding light at loc between t0 and t1."""
        e = W.link(bpy.data.objects.new('spark', None), s.room[room]); e.location = loc; m = W.mat('spark', rgb=(.6, .85, 1), emit=50); b = [W.cylinder('sp', (0, 0, 0), V((random.uniform(-1, 1), random.uniform(-1, .2), random.uniform(-.8, 1))).normalized() * .03, .0022, m, e, 5) for _ in range(14)]; l = W.lamp('sparkl', (0, -.05, 0), 1, (.5, .8, 1), .02, p=e)
        def f(t):
            on = t0 <= t < t1; r = random.Random(int(t * 24) * 13 + 1); l.data.energy = 6 * k * (.35 + r.random()) * on; l.hide_render = not on
            for i, o in enumerate(b): o.hide_render = not on or r.random() < .45; o.scale = (1, 1, 1); q = r.uniform(.4, 2.2) * k; o.scale = (q, q, q); o.rotation_euler = (r.random() * 6, r.random() * 6, r.random() * 6)
        s.on(f)
    def state(s, t):
        for i in s.things: i.apply(t)
        for (r, n), q in s.energy.items():
            for l, e in s.lamps[(r, n)]:
                if isinstance(l, bpy.types.Object): l.data.energy = e * q(t)
                else: l.default_value = e * q(t)
        for i in (1, 0): s.door[i].apply(t)
        for f in s.fn: f(t)
    def run(s):
        a, sc = s.args, s.scene; N = round(s.len * FPS); K = f'{OUT}/renders/tmp/key'; os.makedirs(K, exist_ok=True)
        if a[0] == 'anim':
            d = f'{OUT}/renders/tmp/shot{s.n:02d}'; os.makedirs(d, exist_ok=True); lo, hi = (int(x) for x in os.environ.get('FRANGE', f'1-{N}').split('-')); sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('RTHREADS', '4'))
            for f in range(max(1, lo), min(N, hi) + 1):
                p = f'{d}/f_{f:04d}.jpg'
                try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                s.state((f - 1) / FPS); W.render(p + '.tmp.jpg'); os.replace(p + '.tmp.jpg', p)
            return
        if a[0] == 'strip':
            n = int(a[1]); P = []
            for i in range(n): s.state(s.len * i / (n - 1) - (.02 if i == n - 1 else 0)); P.append(f'{K}/_s{s.n}_{i}.jpg'); W.render(P[-1])
            from PIL import Image; I = [Image.open(p) for p in P]; w, h = I[0].size; top = int(h * .13); hh = int(h * .93) - top; c = min(n, 5); O = Image.new('RGB', (w * c, hh * math.ceil(n / c)))
            for i, q in enumerate(I): O.paste(q.crop((0, top, w, top + hh)), (i % c * w, i // c * hh))
            O.save(f'{K}/s{s.n:02d}_strip.jpg', quality=92); [os.remove(p) for p in P]; return
        for t in a[0].split(','): s.state(float(t)); W.render(f'{K}/s{s.n:02d}_{t}.jpg')
# ---------------------------------------------------------------- set dressing per day (continuity lives here)
def skyline(rooms):
    r = random.Random(11); b = W.mat('tower', rgb=(.004, .008, .020), rough=.9); L_ = ([], [])
    for i in range(30):
        x = -9 + i * .72 + r.uniform(-.3, .3); y = 20 + r.uniform(-3, 6); w = r.uniform(.6, 1.5); h = r.uniform(3.2, 8.2); W.box('tower', (x, y, -9), (x + w, y + 1, h), b, None, 0)
        for z in range(int((h + 8.6) / .26)):
            for c in range(int((w - .1) / .2)):
                if r.random() < .20: L_[r.random() < .3].append((x + .08 + c * .2, y - .01, -8.5 + z * .26))
    for e, Q in zip((.25, .7), L_):
        vs = [(x + a, y, z + c) for x, y, z in Q for a, c in ((0, 0), (.085, 0), (.085, .12), (0, .12))]; W.mesh('wins', vs, [tuple(range(4 * k, 4 * k + 4)) for k in range(len(Q))], W.mat(f'win{e}', rgb=(.45, .66, 1), emit=e))
def lampfix(s, i, kind, x, y, e, rgb):
    """Ceiling lamp + its light, saved as s.lamps[(room, 'main')]."""
    r = s.room[i]; h = W.HGT
    if kind == 'work': W.model('hanging_industrial_lamp', (x, y, h - .70), size=.70, axis=2, p=r); l = W.lamp('main', (x, y, h - .68), e, rgb, .09, p=r)
    else: W.model('modern_ceiling_lamp_01', (x, y, h - .72), size=.72, axis=2, p=r); l = W.lamp('main', (x, y, h - .78), e, rgb, .12, p=r)
    s.lamps[(i, 'main')] = [(l, e)]
def light(s, i, name, *a, **k): l = W.lamp(name, *a, p=s.room[i], **k); s.lamps.setdefault((i, name), []).append((l, l.data.energy)); return l
SOFA = (.72, 2.35); SEAT = dict(p=(.62, 2.12), yaw=-12, h=.50)      # where he sits, both rooms
def table(s, i): return W.model('modern_coffee_table_01', (1.52, .78, 0), size=.80, p=s.room[i])
def plant(s, i, loc, size=.46, dead=0):
    """dead 0..1: hangs, dark and dry."""
    e = W.model('potted_plant_04', loc, size=size, axis=2, p=s.room[i])
    if dead: wilt(e, dead)
    return e
def wilt(e, k):
    import bmesh; bpy.context.view_layer.update(); r = random.Random(5)
    for o in [q for q in e.children_recursive if q.type == 'MESH']:
        M = e.matrix_world.inverted() @ o.matrix_world; I = M.inverted(); bm = bmesh.new(); bm.from_mesh(o.data); top = max((M @ v.co).z for v in bm.verts); pot = top * .42; seen = set(); kill = []
        for v0 in bm.verts:
            if v0 in seen: continue
            isl, st = [], [v0]; seen.add(v0)
            while st:
                v = st.pop(); isl.append(v)
                for ed in v.link_edges:
                    u = ed.other_vert(v)
                    if u not in seen: seen.add(u); st.append(u)
            z = [(M @ v.co).z for v in isl]
            if min(z) > pot * .9 and r.random() < k * .6: kill += isl
        for v in bm.verts:
            c = M @ v.co
            if c.z > pot: d = c.z - pot; rr = math.hypot(c.x, c.y); c.z = pot + d * (1 - .55 * k) - k * rr * 1.1; v.co = I @ c
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
        for q in o.material_slots:
            for n in q.material.node_tree.nodes:
                if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs[7].default_value = (.30, .32, .36, 1)
def cans(s, i, q):
    r = random.Random(3)
    for x, y, z, down in q: W.model('can_rusted', (x, y, z + (.035 if down else 0)), rot=r.random() * 6, size=.075, axis=0, p=s.room[i], tilt=(math.pi / 2, 0) if down else (0, 0))
def home(s, i, e=95):
    """Day 1: the same flat, twice."""
    r = s.room[i]; lampfix(s, i, 'home', -.25, 1.5, e, (.80, .89, 1)); W.model('sofa_02', (*SOFA, 0), size=2.0, p=r); table(s, i); s.tool = W.model('metal_toolbox', (-1.55, 1.25, 0), rot=.25, p=r)
    light(s, i, 'fill', (-.4, .15, 2.6), 16, (.55, .7, 1), 1.5, 'AREA', look=(0, 2.4, .6)); light(s, i, 'moon', (1.1, D + 1.0, 2.5), 40, (.35, .52, 1), .9, 'AREA', look=(.4, 1.6, .2))
def stage_bot(s, day):
    r = s.room[0]; E = {1: 95, 30: 62, 100: 40}.get(day, 0); home(s, 0, E or 1)
    if not E:
        for l, e in s.lamps[(0, 'main')]: l.data.energy = 0
        s.lamps[(0, 'main')] = [(l, 0) for l, e in s.lamps[(0, 'main')]]
    k = {1: 1, 30: 1, 100: 1.1, 365: 2.3, 1000: 2.2, 3650: 2.1, 10000: 2.0}[day]
    s.lamps[(0, 'fill')] = [(l, e * k) for l, e in s.lamps[(0, 'fill')]]; s.lamps[(0, 'moon')] = [(l, e * (1.5 if day > 100 else 1)) for l, e in s.lamps[(0, 'moon')]]
    light(s, 0, 'front', (.1, -2.2, 1.9), {1: 1, 30: 14, 100: 26}.get(day, 42), (.40, .58, 1), 1.8, 'AREA', look=(.1, 3.4, 1.3))      # keeps the dead-lamp room readable on a phone
    s.plant0 = plant(s, 0, (1.72, .92, .39), dead={1: 0, 30: .15, 100: .45, 365: .75}.get(day, 1))
    if day >= 30: cans(s, 0, [(1.30, .62, .39, 0), (1.45, .95, .39, 0)]); W.model('cardboard_box_01', (-1.72, .55, 0), rot=.5, p=r)
    if day >= 100: cans(s, 0, [(1.38, .80, .39, 0), (.85, .85, 0, 1), (.62, .62, 0, 0), (.35, .95, 0, 1)]); W.model('trashbag', (1.88, 1.75, 0), rot=.8, p=r)
    if day >= 365: cans(s, 0, [(1.0, .55, 0, 1), (.1, .60, 0, 0), (-.2, .85, 0, 1), (1.60, .60, .39, 1)]); W.model('trashbag', (-1.80, 2.35, 0), rot=2.2, p=r)
    if day >= 1000: W.model('cardboard_box_01', (-1.70, .60, .36), rot=1.1, p=r); cans(s, 0, [(-.5, .55, 0, 1), (-.75, .75, 0, 0), (.45, .40, 0, 1)])
    if day >= 3650: W.model('trashbag', (-1.78, 1.75, 0), rot=4, p=r); W.model('trashbag', (1.92, 2.45, 0), rot=3, p=r); cracks(s, 0)
def cracks(s, i):
    r = random.Random(8); m = W.mat('crack', rgb=(.004, .005, .008), rough=1)
    for x, z, a, n in ((-.75, 2.72, -1.2, 9), (.35, 2.72, -1.9, 6), (2.0, 1.5, 2.4, 5)):
        p = [(x, D - .003, z)]
        for _ in range(n): a += r.uniform(-.7, .7); x += .10 * math.cos(a); z += .10 * math.sin(a) if z + .1 * math.sin(a) < 2.74 else 0; p.append((x, D - .003, z))
        c = W.line(p, .0035, 1.6, s.room[i], 'crack'); c.data.materials.clear(); c.data.materials.append(m)
def stage_top(s, day):
    r = s.room[1]
    if day == 1: home(s, 1); s.plant1 = plant(s, 1, (1.72, .92, .39)); return
    e = {30: 120, 100: 150, 365: 150, 1000: 175, 3650: 190, 10000: 190}[day]; lampfix(s, 1, 'work', .30, 1.35, e, (.88, .94, 1)); light(s, 1, 'fill', (-.6, .15, 2.6), 34 if day < 1000 else 55, (.72, .85, 1), 1.6, 'AREA', look=(0, 2.4, .7))
    if day < 3650: W.drawing(r)
    if day >= 10000: s.rocket = rocket(s)
    if day <= 365:
        s.tool = W.model('metal_toolbox', (-1.55, 1.0, 0), rot=.3, p=r); W.model('wooden_stool_01', (1.72, 2.55, 0), p=r); W.model('classic_laptop', (1.72, 2.55, .44), rot=-.35, size=.36, p=r); W.model('modified_thermos', (-1.9, 1.75, 0), rot=1, p=r); s.plant1 = plant(s, 1, (1.72, .92, .0), .5)
    if day in (100, 365): cables(s)
    if day >= 1000: bench(s); s.plant1 = plant(s, 1, (-1.88, 2.75, 0), .62 if day == 1000 else .78)
    if day >= 3650: strings(s); shelf(s)
    if day >= 10000: W.model('sofa_02', (*SOFA, 0), size=2.0, p=r)
def cables(s, a=(1.62, 2.5, .47), b=((.92, 2.02, 1.25), (1.0, 2.04, 1.2))):
    m = W.mat('cable', rgb=(.012, .016, .03), rough=.5)
    for k, q in enumerate(b): c = W.line([V(a).lerp(V(q), t / 24) - V((0, 0, math.sin(math.pi * t / 24) * (.34 + .1 * k))) for t in range(25)], .007, 1.6, s.room[1], 'cable'); c.data.materials.clear(); c.data.materials.append(m)
def bench(s):
    """Workbench along the right wall (top z .80, x 1.55..2.12, y .75..2.35)."""
    r = s.room[1]; t = W.mat('benchtop', 'american_walnut_veneer', size=1.0, tint=(.16, .24, .45)); m = W.mat('joint'); W.box('bench', (1.55, .75, .76), (2.13, 2.35, .80), t, r, .006); [W.box('leg', (x, y, 0), (x + .05, y + .05, .76), m, r) for x in (1.58, 2.05) for y in (.8, 2.25)]; W.box('bar', (1.58, .8, .2), (2.10, 2.3, .23), m, r)
    W.model('classic_laptop', (1.84, 1.95, .80), rot=-1.1, size=.36, p=r); W.model('modified_thermos', (1.98, 1.0, .80), rot=1, size=None, p=r); s.tool = W.model('metal_toolbox', (1.84, 1.45, .23), rot=1.5, p=r)
def shelf(s):
    """Small shelf with toy robots over the plan / door side."""
    r = s.room[1]; m = W.mat('benchtop'); W.box('shelf', (-1.02, D - .2, 2.28), (.42, D, 2.31), m, r, .004); s.toys = []
    for k, x in enumerate((-.8, -.42, 0, .25)): q = W.robot(r, (x, D - .1, 2.31), .2 * (k - 1), 24, .25); q['root'].scale = ((.16, .20, .14, .17)[k],) * 3; s.toys.append(q['root'])
def strings(s):
    """Row of small lights under the ceiling, front to back wall."""
    r = s.room[1]; g = W.mat('bulb', rgb=(.72, .87, 1), emit=9); w = W.mat('cable', rgb=(.012, .016, .03), rough=.5); P = [(-2.1 + 4.2 * i / 48, D - .25, 2.66 - .16 * abs(math.sin(math.pi * i / 16))) for i in range(49)]; c = W.line(P, .004, 1.6, r, 'wire'); c.data.materials.clear(); c.data.materials.append(w)
    import bmesh; bm = bmesh.new()
    for i in range(2, 48, 4): bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.026, matrix=Matrix.Translation(V(P[i]) - V((0, 0, .03))))
    me = bpy.data.meshes.new('bulbs'); bm.to_mesh(me); bm.free(); o = W.link(bpy.data.objects.new('bulbs', me), r); me.materials.append(g); light(s, 1, 'string', (0, D - .6, 2.45), 22, (.75, .88, 1), 2.6, 'AREA', look=(0, 1.4, 0))

def rocket(s, x=-.36, z=.42, k=1.0, r=.0032, emit=1.1):
    """The next plan on the top wall (day 10000): a rocket, 1.75 m high. Returns the line objects from the ground up."""
    y = D - .006; L_ = []; ln = lambda q: L_.append(W.line([(x + a * k, y, z + b * k) for a, b in q], r, emit, s.room[1], 'rocket')); m = lambda q: [(-a, b) for a, b in q]
    body = [(.17, .28), (.20, .55), (.20, 1.05), (.16, 1.32), (.09, 1.55), (0, 1.72)]; fin = [(.19, .62), (.36, .34), (.36, .06), (.17, .28)]; ln([(-.55, 0), (.75, 0)])
    for q in ([(-.12, .28), (-.17, .10), (.17, .10), (.12, .28)], fin, m(fin), body, m(body), [(-.17, .28), (.17, .28)], [(-.20, .55), (.20, .55)], [(-.20, 1.05), (.20, 1.05)], [(-.13, 1.42), (.13, 1.42)], [(0, .06), (0, .50)]): ln(q)
    for rr in (.085, .055): ln([(rr * math.cos(t / 4), .82 + rr * math.sin(t / 4)) for t in range(27)])
    ln([(-.50, .06), (-.50, 1.72)]); [ln([(-.54, b), (-.46, b)]) for b in (.06, 1.72)]; ln([(.09, .84), (.45, 1.12), (.62, 1.12)])
    for t, a, b in ((70, -.61, .9), (3, .68, 1.12)): W.number(t, (x + a * k, y, z + b * k), .08, W.mat(f'line{emit}'), s.room[1])
    return L_
