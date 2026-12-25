"""Helpers of shots 14, 15, 16, 18: man() = person() that can hide his small drawn hand, hand3() = a real open hand with fingers that can turn, smoke ring, spider web, butterfly, heart, snail."""
import world as W, relief as Q, folk as FO
from world import *
from world import FK_c, _obj, _mat, _ico
from kit_q3 import wpt, reach
RSK, RPL = WHO['river']['skin'], '#c98f70'                                                    # river: skin, palm
class PFig(W.Fig):
    """hide = 'F' | 'B' | 'FB': these hands are not drawn (a hand3 takes their place)"""
    def __init__(s, key, hide=''): super().__init__(key); s.hide = hide; s.hn = 0; s.ha = ()
    def draw(s, m, mat=None, tint=None, **k):
        if m in s.ha or any(m is v for n, v in FK_c.items() if n.endswith('}ha') or n.endswith(')]ha')):
            s.hn += 1
            if ('B' if s.hn == 1 else 'F') in s.hide: return
        super().draw(m, mat, tint, **k)
def man(who, x, y, h, flip=False, key=None, hide='', push=0, extra=None, over=None, z=0, **pose):
    """person() that returns the figure: r['F'] (for wpt), r['head'] matrix, r['wF'], r['wB'] = wrist matrices (units; +y runs on along the forearm)"""
    F = PFig(key or who, hide); r = folk(F, 0, 0, who, pose, 'real', flip); F.push = push; H = r['hand'](); F.push = 0; r['F'] = F; r['H'] = H
    fl = S(-1, 1) if flip else np.eye(3); w = WHO[who].get('wide', 1)
    for n, dx in (('F', -.8), ('B', 1.5)): r['w' + n] = chain(fl, T(0, -48 + pose.get('bob', 0)), Rot(pose.get('lean', 0)), T(dx * w, -29.4), Rot(-pose.get('arm' + n, 0)), T(0, 14.5), Rot(pose.get('elb' + n, 0)), T(0, 11.5))
    if extra: extra(F, r)
    if over: over(F, r)
    F.build(key or who, (x, y, z), h); r['at'] = lambda p, d=.012, zz=None: wpt(F, p, (x, y, z), h, z=zz, eps=d); return r
def headp(r, a, b): return (r['head'] @ np.array([a, b, 1.0]))[:2]
def primed(draw, *times):
    """parts that only appear later must get their frozen depth at t = 0 too, or two render processes disagree: draw = primed(draw, .3)"""
    def d(t):
        if t == 0:
            old = set(bpy.data.objects)
            for q in times: draw(q)
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in old]
        draw(t)
    return d
# ---------------------------------------------------------------- a mesh with a colour on every face
def painted(name, v, f, c, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); c = np.asarray(c, float); lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); n = [len(q) for q in f]
    col = np.ones((sum(n), 4)); col[:, :3] = np.repeat(lin, n, 0); me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel().astype('f')); me.materials.append(Q.paint()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def _rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
class _Hand:
    N = 12
    def __init__(s): s.v, s.f, s.kind = [], [], []
    def tube(s, secs, kind, e=2.3):
        """secs = [(centre, 3x3 frame (columns side, depth, along), rx, ry)]"""
        b = len(s.v); N = s.N
        for c, R, rx, ry in secs:
            for j in range(N): a = 2 * math.pi * (j + .5) / N; ca, sa = math.cos(a), math.sin(a); s.v.append(c + R @ np.array([rx * math.copysign(abs(ca) ** (2 / e), ca), ry * math.copysign(abs(sa) ** (2 / e), sa), 0]))
        for i in range(len(secs) - 1):
            for j in range(N):
                a, b_, c_, d = b + i * N + j, b + i * N + (j + 1) % N, b + i * N + N + (j + 1) % N, b + i * N + N + j; s.f += [(a, b_, c_), (a, c_, d)] if (i + j) % 2 else [(a, b_, d), (b_, c_, d)]; s.kind += [kind] * 2
        s.f.append(tuple(range(b + (len(secs) - 1) * N, b + len(secs) * N))); s.kind.append(kind)
    def finger(s, base, R0, L, w, curl, kind, seg=(.44, .31, .25)):
        """three bones, a soft bulge at every joint, a round tip, a nail on the back"""
        p, R = np.array(base, float), R0; S_ = [(p - R @ np.array([0, 0, .06]), R, w * .98, w * .86)]
        for n, q in enumerate(seg):
            R = R @ _rx(math.radians(curl * (1.0 if n else .8))); l = L * q; ws = w * (1 - .09 * n)
            for u, g in ((.12, 1.05), (.5, .93), (.88, 1.03)): S_.append((p + R @ np.array([0, 0, l * u]), R, ws * g, ws * g * .88))
            p = p + R @ np.array([0, 0, l])
        ws = w * .8
        for u, g in ((.02, .98), (.055, .80), (.078, .45)): S_.append((p + R @ np.array([0, -.004, u - .03]), R, ws * g, ws * g * .84))
        s.tube(S_, kind); b = len(s.v); o = p + R @ np.array([0, w * .80, -.045])
        for a, c, d in ((-.6, -.045, 0), (.6, -.045, 0), (.66, .02, -.002), (.4, .052, -.012), (-.4, .052, -.012), (-.66, .02, -.002), (0, .0, .016)): s.v.append(o + R @ np.array([a * w * .95, d, c]))
        for j in range(6): s.f.append((b + (j + 1) % 6, b + j, b + 6)); s.kind.append('nail')
        return p
def hand3(name, wrist, up, turn=0, size=.30, curl=(6, 5, 6, 9), spread=1.0, thumb=0, thumbcurl=8, skin=RSK, palm=RPL, left=False, pin=None, dry=False):
    """open hand: wrist = world point, up = world direction of the fingers, size = wrist to middle finger tip in metres.
    turn 0 = palm to the camera, 90 = seen from the thumb side, 180 = back of the hand to us. curl per finger (index .. little, degrees per joint, towards the palm); thumb = degrees swung into the palm.
    left = mirrored (thumb on the other side). pin = world point: the wrist is moved so that thumb tip and first finger tip meet there (dry = only return the wrist). Returns f(x, y, z) -> world point for hand coordinates (x to the side, y back, z along the fingers, 1 = hand length)."""
    H = _Hand(); I = np.eye(3); mv = np.array
    H.tube([(mv([cx, cy, z]), I, a, b) for z, cx, cy, a, b in ((-.16, 0, 0, .115, .088), (-.05, 0, 0, .118, .085), (.05, -.005, 0, .155, .092), (.16, -.01, .002, .198, .096), (.30, 0, .004, .222, .088), (.42, .002, .006, .226, .078), (.49, .0, .006, .205, .062), (.525, 0, .004, .16, .04))], 'palm', 2.6)
    H.tube([(mv([-.115, -.035, .02]), _ry(-.42), .05, .05), (mv([-.125, -.05, .09]), _ry(-.42), .088, .075), (mv([-.15, -.05, .18]), _ry(-.5), .092, .07), (mv([-.18, -.04, .26]), _ry(-.6), .06, .05)], 'mound')
    H.tube([(mv([.12, -.03, .03]), I, .05, .045), (mv([.125, -.045, .12]), I, .078, .06), (mv([.13, -.04, .24]), I, .074, .055), (mv([.13, -.025, .34]), I, .04, .03)], 'mound')
    for n, (x, z, L, w, a) in enumerate(((-.158, .475, .40, .0605, -13), (-.052, .505, .455, .063, -3), (.055, .495, .41, .060, 6), (.152, .455, .325, .052, 17))):
        q_ = H.finger((x, .006, z), _ry(math.radians(a * spread)), L, w, curl[n], 'fin%d' % n)
        if n == 0: t0 = q_
    t1 = H.finger((-.165, -.012, .20), _ry(math.radians(-50 * (.45 + .55 * spread) + .4 * thumb)) @ _rx(math.radians(8 + thumb * .6)) @ _rz(math.radians(-38)), .37, .069, thumbcurl, 'thumb', (.40, .36, .24))
    v = np.array(H.v); f = H.f; rr = np.random.RandomState(4); col = []; sk, pl = rgb(skin), rgb(palm)
    for q, k in zip(f, H.kind):
        p = v[list(q)]; nr = np.cross(p[1] - p[0], p[2] - p[0]); nr = nr / (np.linalg.norm(nr) + 1e-9); c = p.mean(0); j = 1 + rr.uniform(-.045, .045)
        if k == 'nail': col.append(np.clip(mix(pl, '#ffe4d6', .3) * (1 + .3 * (j - 1)), 0, 1)); continue
        ny = nr[1]; g = min(1, max(0, .5 - 1.25 * ny)); a = mix(sk * 1.04, pl, g); a = mix(a, '#5a2436', .13 * (1 - g) * (.5 + .5 * math.sin(c[2] * 26)) if k[:3] in ('fin', 'thu') else 0); col.append(np.clip(a * j, 0, 1))
    ln = []                                                                                  # lines of the palm, painted
    for P in ([(-.20, .33), (-.10, .305), (-.03, .22), (.0, .10)], [(-.19, .345), (-.05, .325), (.07, .27), (.14, .20)], [(-.07, .43), (0, .385), (.10, .375), (.20, .39)]):
        P = np.array(P); t_ = np.linspace(0, 3, 13); xy = np.stack([np.interp(t_, range(4), P[:, i]) for i in (0, 1)], 1); xy = np.concatenate([xy[:1], (xy[:-2] + 2 * xy[1:-1] + xy[2:]) / 4, xy[-1:]]); ln.append(xy)
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([tuple(p) for p in v], f); V_, F_, C_ = list(v), list(f), list(col)
    for xy in ln:
        b = len(V_); d = np.gradient(xy, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        for i, (p, e) in enumerate(zip(xy, d)):
            w = .0062 * math.sin(math.pi * (i + .6) / (len(xy) + .2)) + .0012
            for sg in (-1, 1): a = p + sg * w * np.array([-e[1], e[0]]); h = bv.ray_cast(Vector((a[0], -1, a[1])), Vector((0, 1, 0)))[0]; V_.append(np.array([a[0], (h.y if h else -.08) - .004, a[1]]))
        for i in range(len(xy) - 1): F_.append((b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2)); C_.append(mix(pl, '#5a2a24', .55))
    v = np.array(V_); mir = np.array([-1 if left else 1, 1, 1.0]); u = np.array(up, float); u /= np.linalg.norm(u); sx = np.cross([0, 1, 0], u); sx = sx / np.linalg.norm(sx); B = np.stack([sx, np.cross(u, sx), u], 1) @ _rz(math.radians(turn)); w = np.array(wrist, float)
    if pin is not None: w = np.array(pin, float) - B @ ((t0 + t1) / 2 * mir) * size
    if dry: return w
    fn = lambda x, y, z: w + B @ (np.array([x, y, z]) * mir) * size; painted(name, w + (v * mir) @ B.T * size, F_, C_); return fn
def cuff(name, wrist, up, size, col, col2):
    """sleeve end: a short tube round the wrist of a hand3"""
    H = _Hand(); I = np.eye(3); H.tube([(np.array([0, 0, z]), I, a, a * .8) for z, a in ((-.42, .19), (-.30, .20), (-.16, .19), (-.10, .165), (-.02, .165), (-.02, .10))], 'c'); u = np.array(up, float); u /= np.linalg.norm(u); sx = np.cross([0, 1, 0], u); sx /= np.linalg.norm(sx); B = np.stack([sx, np.cross(u, sx), u], 1); rr = np.random.RandomState(1)
    painted(name, np.array(wrist) + np.array(H.v) @ B.T * size, H.f, [np.clip(rgb(col2 if np.mean([H.v[i][2] for i in q]) > -.14 else col) * rr.uniform(.93, 1.05), 0, 1) for q in H.f])
def reachw(wx, wy, lean, bob, who='river', back=False, down=1):
    """arm + elbow angles that put the WRIST at (wx, wy) units: in front of the feet, over the ground"""
    w = WHO[who].get('wide', 1); L = T(0, -48 + bob) @ Rot(lean) @ np.array([(1.5 if back else -.8) * w, -29.4, 1]); dx, dy = wx - L[0], -wy - L[1]; a, b = 14.5, 11.5; d = min(a + b - .3, max(5, math.hypot(dx, dy)))
    al = math.degrees(math.acos((a * a + d * d - b * b) / (2 * a * d))); ga = math.degrees(math.acos((a * a + b * b - d * d) / (2 * a * b))); n = 'B' if back else 'F'; return {'arm' + n: math.degrees(math.atan2(dx, dy)) - down * al + lean, 'elb' + n: down * (ga - 180)}
def knee(who, p, n='F'):
    """figure point (x, up) of the knee of a pose"""
    a = math.radians(p['leg' + n]); return (1 if n == 'F' else -1) * WHO[who].get('wide', 1) + 24 * math.sin(a), 48 - p['bob'] - 24 * math.cos(a)
def stick(name, a, b, lit=1.0, r=.0062):
    """the 'worm on fire' as a round thing from the mouth end a to the tip b (world points). Returns the tip."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); H = _Hand(); H.N = 9; I = np.eye(3); u = (b - a) / L; sx = np.cross([0, 1, 0], u); sx /= np.linalg.norm(sx); B = np.stack([sx, np.cross(u, sx), u], 1)
    H.tube([(np.array([0, 0, z * L]), I, r * k, r * k) for z, k in ((0, .62), (.2, .75), (.24, .78), (.45, .9), (.7, 1.08), (.93, 1.2))], 'p', 2); H.tube([(np.array([0, 0, z * L]), I, r * k, r * k) for z, k in ((.92, 1.22), (.96, 1.25), (1.0, 1.1), (1.03, .7))], 'a', 2); rr = np.random.RandomState(2)
    painted(name, a + np.array(H.v) @ B.T, H.f, [np.clip((mix('#5c5350', '#ff6a1c', lit) if k == 'a' else rgb('#d8cbb0' if np.mean([H.v[i][2] for i in q]) < .22 * L else '#f6efdf')) * rr.uniform(.9, 1.04), 0, 1) for q, k in zip(H.f, H.kind)]); return b + u * .03 * L
# ---------------------------------------------------------------- smoke ring, web, small animals
def ring(name, loc, R, r, tilt=(0, 0), alpha=.7, wob=0, col=(.95, .96, 1), glow=.3):
    """soft smoke ring; its hole looks along x, tilt = (turn to the camera, roll) in degrees"""
    if alpha < .02: return
    V_, F_ = [], []; n, m = 40, 14; A = _rz(math.radians(tilt[0])) @ _ry(math.radians(tilt[1]))
    for i in range(n):
        a = 2 * math.pi * i / n; q = R * (1 + .06 * math.sin(3 * a + wob)); k = r * (1 + .22 * math.sin(5 * a + 1.7 * wob))
        for j in range(m): b = 2 * math.pi * j / m; V_.append(A @ np.array([k * math.sin(b) + .15 * r * math.sin(4 * a - wob), (q + k * math.cos(b)) * math.cos(a), (q + k * math.cos(b)) * math.sin(a)]))
    F_ = [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j) for i in range(n) for j in range(m)]
    tmp = W.cloud('ringm', 0, 0, -50, .01, alpha, col, 0, 1, glow); mat = tmp.data.materials[0]; o = _obj(name, V_, F_, mat, loc, True); o.visible_shadow = False
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def strands(name, lines, r=.0011, col=(.95, .97, 1), glow=.5):
    """thin threads: lines = lists of world points"""
    V_, F_ = [], []
    for L in lines:
        P = np.array(L, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; s = np.cross(d, [0, 1, .01]); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; q = np.cross(d, s); b = len(V_)
        for i in range(len(P)): V_ += [P[i] + r * (math.cos(j * 2.094) * s[i] + math.sin(j * 2.094) * q[i]) for j in range(3)]
        F_ += [(b + i * 3 + j, b + i * 3 + (j + 1) % 3, b + i * 3 + 3 + (j + 1) % 3, b + i * 3 + 3 + j) for i in range(len(P) - 1) for j in range(3)]
    def mk(N, L, m): p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = glow
    return _obj(name, V_, F_, _mat(f'strand{col}{glow}', mk))
def web(name, hub, ends, rings=5, sag=.13, r=.0011):
    """cobweb: hub and outer anchor points (world, in order round the hub)"""
    h = np.array(hub, float); E = [np.array(e, float) for e in ends]; L = [[h, h * .5 + e * .5, e] for e in E]
    for k in range(1, rings + 1):
        u = (k / (rings + .6)) ** .9
        for a, b in zip(E, E[1:] + E[:1]): p, q = h + (a - h) * u, h + (b - h) * u; L.append([p, (p + q) / 2 + (h - (p + q) / 2) * sag, q])
    return strands(name, L, r)
def spider(x, y, z, k=.06, t=0, key='spider'):
    F = Fig(key); D = lambda n, p, c, m=np.eye(3), f=1.5: F.draw(M('sp' + n, p, c, puff=f, rings=2), m); o = lambda a, b, n=9: [(a * math.cos(i * 6.283 / n), b * math.sin(i * 6.283 / n)) for i in range(n)]
    for sd in (-1, 1):
        for j in range(4): w = 7 * math.sin(9 * t + j * 1.7 + sd); D('l', [(0, -1.6), (17, -15), (34, 2), (32.5, 3.5), (17, -11), (0, 1.6)], '#2a2026', chain(T(sd * 6, 0), S(sd, 1), Rot(-38 + 27 * j + w)), 1)
    D('b', o(17, 20), '#3a2a34', T(0, -16), 9); D('h', o(12, 11), '#4a3640', T(0, 8), 7)
    for sd in (-1, 1): D('e', o(4.6, 4.6, 8), '#ffffff', T(sd * 5, 10), 1); D('p', o(2.1, 2.1, 6), '#150f16', T(sd * 4.4, 11), .4)
    F.build(key, (x, y, z), k)
def butterfly(x, y, z, k=.12, flap=1.0, tilt=0, col=('#ffb21c', '#ff5a2a'), key='bfly', yaw=0):
    """side view, both wings up; flap 1 = wings up, 0 = spread flat"""
    F = Fig(key); f = .22 + .78 * flap; g = lambda a, b: mix(col[0], col[1], min(1, max(0, (-b - 12) / 40)))
    for far in (1, 0):
        m = chain(T(3 * far, -4), S(1, f), Rot(16 * far)); d = (.72,) * 3 if far else None
        F.draw(M('bw1', [(-2, 2), (4, 0), (30, -34), (33, -52), (20, -58), (2, -40), (-4, -12)], g, puff=1.2, rings=2), m, d); F.draw(M('bw2', [(0, 3), (-3, -8), (-14, -34), (-28, -36), (-33, -24), (-24, -8), (-8, 2)], g, puff=1.2, rings=2), m, d)
        if not far:
            for j, (a, b, q) in enumerate(((24, -47, 4.2), (16, -36, 3), (-24, -26, 3.4))): F.draw(M('bws%d' % j, [(a + q * math.cos(i * 1.047), b + q * math.sin(i * 1.047)) for i in range(6)], '#2a1a22' if j != 1 else '#fff3c9', puff=.2, rings=1), m, decal=True)
    F.draw(M('bbo', [(-20, 3), (-6, -3), (10, -3), (15, -1), (13, 3), (0, 4)], '#2a1a22', puff=3, rings=2), None)
    for a in (-1, 1): F.draw(M('ban', [(0, -.6), (15, -12), (17, -11), (0, .8)], '#2a1a22', puff=.4, rings=1), chain(T(12, -2), Rot(-14 * (a > 0))))
    F.build(key, (x, y, z), k, yaw, tilt=tilt)
def heart(x, y, z, k, r=0, col='#ff3d6e', n=0):
    F = Fig(); F.draw(M('hrt' + col, [(0, 40), (-34, 6), (-42, -16), (-32, -34), (-14, -36), (0, -20), (14, -36), (32, -34), (42, -16), (34, 6)], lambda a, b: mix(mix(col, '#ffffff', .25), col, min(1, max(0, (b + 36) / 40))), puff=20, rings=3, seed=2), Rot(r)); F.draw(M('hrs', [(-29, -16), (-25, -26), (-17, -28), (-22, -22), (-25, -12)], '#ffe6ee', puff=.4, rings=1), Rot(r), decal=True); F.build('heart%d' % n, (x, y, z), k)
def snail(x, y, z, k=.1, out=1.0, tilt=0, key='snail', flip=False):
    F = Fig(key); B = S(-1, 1) if flip else np.eye(3); o = lambda a, n=11: [(a * math.cos(i * 6.283 / n), a * math.sin(i * 6.283 / n)) for i in range(n)]
    for j in (0, 1): F.draw(M('snh', [(-1.2, 0), (1.2, 0), (1, -15), (2, -17.5), (0, -19), (-2, -17.5), (-1, -15)], '#d9b48a', puff=1, rings=1), chain(B, T(31 * out + 3 * j, -12), Rot(8 + 22 * j), S(1, .3 + .7 * out)))
    F.draw(M('snb', [(-40, 0), (-24, -7), (10, -9), (24, -17), (33, -18), (38, -11), (34, -3), (26, 0)], lambda a, b: mix('#e8c79c', '#b98a5e', min(1, max(0, (b + 18) / 18))), puff=6, rings=2), chain(B, S(.8 + .2 * out, 1)))
    c = chain(B, T(-5, -22)); F.draw(M('sns', o(21), '#b5562e', puff=13, rings=3, seed=3), c)
    a = [i * .42 for i in range(1, 34)]; P = [(1.32 * q * math.cos(q), 1.32 * q * math.sin(q)) for q in a]; W_ = [(.55 + .11 * q) for q in a]; ou = [((r_ + w) * math.cos(q), (r_ + w) * math.sin(q)) for q, w in zip(a, W_) for r_ in (1.32 * q,)]; inn = [((r_ - w) * math.cos(q), (r_ - w) * math.sin(q)) for q, w in zip(a, W_) for r_ in (1.32 * q,)]
    for i in range(0, len(P) - 1): F.draw(M('snw%d' % i, [ou[i], ou[i + 1], inn[i + 1], inn[i]], '#ffd9a0', puff=.1, rings=1), c, decal=True)
    F.build(key, (x, y, z), k, tilt=tilt)
