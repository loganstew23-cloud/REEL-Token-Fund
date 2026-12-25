"""Helpers of shots 10-13: butterfly, flying bits of snow, big bare soles with toes, two people handing over a joint (exact), a big pinching hand."""
from world import *
import world as W, relief as Q
from kit_q1 import hero, on_screen
from kit_q3 import reach, wpt, lerp
O = lambda rx, ry=None, n=10, x=0, y=0: [(x + rx * math.cos(2 * math.pi * j / n), y + (ry or rx) * math.sin(2 * math.pi * j / n)) for j in range(n)]
shade = lambda c, y0, y1, d=.35, l=.12: (lambda a, b: mix(mix(c, '#ffffff', l), mix(c, '#3a1c2c', d), min(1, max(0, (b - y0) / (y1 - y0)))))
def bird_on(x, y, z, over=None, dy=.07, **k):
    """hero() that also returns f(a, b): world place of the point (a, b) of his head drawing, for things that sit on him. eye (6.5, -57), beak tip (35, -47), feathers on top (3, -72)"""
    c = {}
    def o(F):
        c['H'] = F.head
        if over: over(F)
    hero(x, y, z, over=o, **k); return lambda a, b: at((c['H'] @ [a, b, 1.0])[:2], x, y, .0042, dy) if z == 0 else tuple(np.add(at((c['H'] @ [a, b, 1.0])[:2], x, y, .0042, dy), (0, 0, z)))
def tufts(n, x, y, k, seed=0, keep=None, near=1.7):
    """n random grass spots in the box x, y with scales k; keep(x, y) = True leaves the spot free"""
    rr = np.random.RandomState(seed); P = []
    while len(P) < n:
        a, b, c = rr.rand(3); p = (x[0] + a * (x[1] - x[0]), y[0] + b * (y[1] - y[0]), k[0] + c * (k[1] - k[0]))
        if not (keep and keep(p[0], p[1])): P.append(p)
    return P
def lawn(n, x, y, h=(.05, .13), seed=0, keep=None, w=.0045):
    """n separate blades of grass in the box x, y (call in props), h = lowest and highest blade; keep(x, y) = True leaves the spot free. They stand in loose clumps"""
    rr = np.random.RandomState(seed); V_, F_, C_ = [], [], []; cx = rr.rand(max(3, n // 26), 2)
    for i in range(n):
        q = rr.rand(7); c = cx[i % len(cx)]; u, v = (c + .035 * rr.randn(2)) if q[0] < .72 else q[1:3]; px, py = x[0] + u * (x[1] - x[0]), y[0] + v * (y[1] - y[0])
        if keep and keep(px, py): continue
        H_ = h[0] + (h[1] - h[0]) * q[3] ** 1.6; a = 6.283 * q[4]; b = H_ * (.15 + .75 * q[5] ** 2); f = 6.283 * q[6]; sx, sy = math.cos(f) * w, math.sin(f) * w * .6; o = len(V_)
        for k, wd in ((0, 1), (.4, .85), (.75, .55)): X_, Y_, Z_ = px + b * k * k * math.cos(a), py + b * k * k * math.sin(a), H_ * k * (1 - .12 * k); V_ += [(X_ - sx * wd, Y_ - sy * wd, Z_), (X_ + sx * wd, Y_ + sy * wd, Z_)]
        V_.append((px + b * math.cos(a), py + b * math.sin(a), H_ * .88)); F_ += [(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4), (o + 4, o + 5, o + 6)]
        g = np.array([.10, .20, .025]) * (.6 + .9 * rr.rand()) + np.array([.10, .07, .0]) * rr.rand() ** 2; C_ += [np.clip(g * k, 0, 1) for k in (.55, .55, .9, .9, 1.25, 1.25, 1.5)]
    def mk(N, L, m):
        b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .6; c = N.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; L.new(c.outputs[0], b.inputs['Base Color']); tr = N.new('ShaderNodeBsdfTranslucent'); L.new(c.outputs[0], tr.inputs[0]); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    o = W._obj('lawn', V_, F_, W._mat('lawn', mk)); at_ = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.concatenate([np.array(C_), np.ones((len(C_), 1))], 1).ravel().astype('f')); return o
def wisp(name, t, x, y, z, h=.4, r=(.004, .04), sway=.05, turns=1.6, speed=.7, alpha=.5, lean=0, seed=0, n=44, col=(.93, .95, 1)):
    """one curling ribbon of smoke rising from (x, y, z), h high: thin and dense below, wide and gone on top. The curls travel upwards, no single balls to see"""
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*col, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = .3; ad = N.new('ShaderNodeAddShader'); L.new(d.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1])
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .1; mr.inputs['From Max'].default_value = .9; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; L.new(lw.outputs['Facing'], mr.inputs[0])
        vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; gb = N.new('ShaderNodeNewGeometry'); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(gb.outputs['Backfacing'], inv.inputs[1]); a, b = (N.new('ShaderNodeMath') for _ in 'ab'); a.operation = b.operation = 'MULTIPLY'; L.new(mr.outputs[0], a.inputs[0]); L.new(vc.outputs[0], a.inputs[1]); L.new(a.outputs[0], b.inputs[0]); L.new(inv.outputs[0], b.inputs[1])
        q = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(b.outputs[0], mx.inputs[0]); L.new(q.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    V_, C_ = [], []; m_ = 12
    for i in range(n + 1):
        u = i / n; w = 2 * math.pi * (turns * u ** .8 - speed * t) + seed; A_ = sway * u ** 1.1; px = x + lean * u * u + A_ * (math.sin(w)) + .35 * A_ * math.sin(2.3 * w + seed); rr = (r[0] + (r[1] - r[0]) * u ** 1.2) * (1 + .25 * math.sin(3 * w + 1))
        for j in range(m_): q = 2 * math.pi * j / m_; V_.append((px + rr * math.cos(q), y + rr * math.sin(q), z + h * u)); C_.append(alpha * min(1, u / .04 + .4) * (1 - u) ** 1.1 * (.8 + .2 * math.sin(2 * w)))
    o = W._obj(name, V_, [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n) for j in range(m_)], W._mat(f'wisp{col}', mk), smooth=True); o.visible_shadow = False
    k = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', np.repeat(np.array(C_, 'f'), 4)); return o
def glow(name, x, y, z, r, power=1.0, col=(1, .22, .02)):
    """soft light round a burning thing (adds light only, gone at the rim)"""
    if r < .002 or power < .02: return
    p_ = round(power, 1)
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; i = N.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], i.inputs[1]); w = N.new('ShaderNodeMath'); w.operation = 'POWER'; w.inputs[1].default_value = 11.0; L.new(i.outputs[0], w.inputs[0])
        g = N.new('ShaderNodeNewGeometry'); v = N.new('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; L.new(g.outputs['Backfacing'], v.inputs[1]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(w.outputs[0], a.inputs[0]); L.new(v.outputs[0], a.inputs[1]); b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; b.inputs[1].default_value = p_; L.new(a.outputs[0], b.inputs[0])
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); L.new(b.outputs[0], e.inputs[1]); t_ = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], ad.inputs[0]); L.new(t_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0])
    v, f = W._icos.setdefault(4, W._ico(4)); o = W._obj(name, [q * r for q in v], f, W._mat(f'glow{p_}{col}', mk), (x, y, z), True); o.visible_shadow = False; return o
def coal(name, x, y, z, r, power=3, col=(1, .13, .008), sq=(1, 1, 1), ang=0):
    """deep orange burning lump (W.ember burns out to white close up)"""
    p_ = round(power, 1)
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .05, .01, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = p_
    v, f = W._icos.setdefault(2, W._ico(2)); o = W._obj(name, [Vector((q.x * sq[0], q.y * sq[1], q.z * sq[2])) * r * (1 + .15 * W._nz.noise(q * 2.4)) for q in v], f, W._mat(f'coal{p_}{col}', mk), (x, y, z)); o.rotation_euler = (0, math.radians(-ang), 0); return o
def path(t, *k):
    """value through (time, value) keys, smooth between them; values may be tuples"""
    if t <= k[0][0]: return np.array(k[0][1], float)
    for (a, u), (b, v) in zip(k, k[1:]):
        if t < b: return np.array(u, float) + (np.array(v, float) - np.array(u, float)) * ease((t - a) / (b - a))
    return np.array(k[-1][1], float)
def butterfly(x, y, z, open=1.0, s=.10, r=0, key='bfly', col=('#ffb21c', '#ff5a2c')):
    """seen from behind, wings left and right; open 0..1; s = width in metres; feet at (x, y, z)"""
    F = Fig(key); A = chain(Rot(r), T(0, -14)); k = max(.34, open)
    for sd in (-1, 1):
        w = chain(A, S(sd * k, 1))
        F.draw(M('bfl', [(2, 4), (20, 2), (34, 12), (30, 30), (16, 34), (4, 18)], lambda a, b: mix(col[1], '#4a1420', min(1, max(0, (a + b - 34) / 26))), puff=1.2, rings=2, seed=2), w); F.draw(M('bfu', [(2, 4), (8, -20), (28, -38), (46, -36), (48, -20), (36, 0), (18, 8)], lambda a, b: mix(col[0], '#2a1620', min(1, max(0, (a - b - 52) / 22))), puff=1.4, rings=2, seed=1), w)
        for n, (a, b, q) in enumerate(((37, -26, 3), (25, -17, 4.6), (22, 18, 4))): F.draw(M('bfd%d' % n, O(q, n=7), '#fff3c9', puff=.2, rings=1), w @ T(a, b), decal=True)
        F.draw(M('bfa', [(0, -14), (1, -14), (12, -36), (14, -38), (11, -37)], '#2a1620', puff=.3, rings=1), chain(A, S(sd, 1)))
    F.draw(M('bfb', [(-2.4, -12), (0, -16), (2.4, -12), (2.8, 4), (1.4, 22), (-1.4, 22), (-2.8, 4)], '#2a1620', puff=2.4, rings=2), A); return F.build(key, (x, y, z), s)
def bits(t, t0, c, n=26, v=1.5, r=(.004, .013), seed=3, g=4.2, up=.8, side=1.0, life=.9):
    """clumps of old snow thrown off him at time t0 (they fly, fall, vanish in the grass)"""
    u0 = t - t0
    if not 0 < u0 < life + .4: return
    rr = np.random.RandomState(seed); V_, F_ = [], []; v0, f0 = W._icos.setdefault(1, W._ico(1))
    for i in range(n):
        q = rr.rand(6); u = u0 - .30 * q[5]
        if not 0 < u < life: continue
        a = 2 * math.pi * q[0]; w = v * (.45 + .75 * q[1]); p = np.array([c[0] + .10 * math.cos(a) + side * w * math.cos(a) * u, c[1] - .03 - .5 * w * q[2] * u, c[2] + .10 * math.sin(a) + (up + w * .5 * math.sin(a)) * u - g / 2 * u * u])
        if p[2] < .005: continue
        s = (r[0] + (r[1] - r[0]) * q[3] ** 2) * (1 - .5 * u / life); b = len(V_); V_ += [tuple(p + s * np.array(x) * (1 + .25 * math.sin(7 * k + i))) for k, x in enumerate(v0)]; F_ += [tuple(b + j for j in f) for f in f0]
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.92, .96, 1, 1); b.inputs['Emission Color'].default_value = (.9, .95, 1, 1); b.inputs['Emission Strength'].default_value = .2
    if V_: W._obj('bits', V_, F_, W._mat('bits', mk))
# ---- a bare sole, heel on the ground, toes up (units: 100 = height). big toe on the left; flip mirrors it
def sole(x, y, z, h, sk, hem, key, r=0, flip=False, wig=(0,) * 5, curl=0, flower=False, yaw=0, seed=0, dirt=.55):
    """wig = 5 toe angles (degrees), curl 0..1 bends the toes down over the ball"""
    F = Fig(key); A = chain(Rot(r), S(-1, 1) if flip else np.eye(3)); lt = mix(sk, '#ffb8a6', .38); mud = mix(sk, '#4b3f38', dirt)
    F.draw(M('shm' + hem, [(-30, -18), (-26, -56), (-4, -70), (24, -60), (33, -22), (24, 1), (-18, 1)], shade(hem, -70, 5, .55), puff=6, rings=3, seed=2), chain(A, T(3, 0)))
    F.draw(M('san' + sk, [(-11, -6), (-9, -40), (13, -42), (13, -6)], mix(sk, '#4a2418', .3), puff=5, rings=2), A)
    TO = ((-12.5, -77, 9.6, 13.5), (3.6, -80, 6.4, 11), (13.4, -76.5, 5.8, 10), (21.4, -70.5, 5.3, 9), (27.6, -63, 4.7, 7.6))
    for n, (a, b, p, q) in enumerate(TO):
        m = chain(A, T(a, b + 5 * curl + 3), Rot((-7, 0, 7, 13, 20)[n] + wig[n]), S(1, 1 - .28 * curl)); F.draw(M(f'sto{n}' + sk, [(-p * .72, 3), (-p * .84, -q * .55), (-p, -q * .95), (-p * .72, -q * 1.45), (0, -q * 1.62), (p * .72, -q * 1.45), (p, -q * .95), (p * .84, -q * .55), (p * .72, 3)], shade(lt, -q * 1.6, 6, .22), puff=p * .62, rings=3, seed=n), m)
        F.draw(M(f'stp{n}{seed}' + sk, O(p * .66, q * .42, 8), mix(lt, mud, .55 if (n + seed) % 3 else .3), puff=.2, rings=1), m @ T(0, -q * 1.02), decal=True)
    F.draw(M('sso' + sk, [(-13, -1), (0, 1), (12, -1), (17, -10), (16.5, -22), (18, -36), (24, -48), (29, -60), (25, -71), (12, -78), (-4, -80), (-18, -78), (-23, -68), (-20, -56), (-12, -42), (-11, -28), (-16, -18), (-17, -9)], shade(lt, -80, 4, .20), puff=6, rings=3, seed=5, jit=.03), A)
    for n, (q, k) in enumerate((([(-11, -3), (0, -1.4), (11, -3.4), (13.5, -11), (9, -19), (-3, -21), (-12, -16)], .8), ([(-18, -70), (-6, -75), (8, -73), (20, -66), (23, -58), (12, -54), (3, -60), (-9, -55), (-17, -60)], .62), ([(10, -50), (17, -46), (14, -30), (11, -26), (12, -38)], .4), ([(-8, -46), (-3, -44), (-6, -38)], .5))): F.draw(M(f'sdi{n}' + sk, q, mix(lt, mud, k), puff=.2, rings=1, seed=n), A, decal=True)
    for n, q in enumerate(([(-15, -52), (-2, -50), (10, -42), (9.4, -41), (-2, -48.6), (-15, -50.8)], [(-9, -33), (3, -32), (12, -35), (3, -31), (-9, -32)])): F.draw(M('scr%d' % n + sk, q, mix(lt, '#7a3a30', .45), puff=.1, rings=1), A, decal=True)
    m = chain(A, T(3.6, -83 + 5 * curl)); g = 1 if flower else .02                              # flower ring on the second toe (always drawn, tiny when off, so depths stay put)
    F.draw(M('sfr', [(-6.6, 1.4), (0, 3), (6.6, 1.4), (6.6, -1), (0, .6), (-6.6, -1)], '#4f9a3a', puff=1, rings=1), chain(m, S(g)))
    for n in range(6): F.draw(M('sfp', [(0, -1.6), (3, -4), (6.6, -3), (8, 0), (6.6, 3), (3, 4), (0, 1.6)], '#fffaf0', puff=1, rings=1), chain(m, S(g), Rot(60 * n + 10)))
    F.draw(M('sfc', O(3, n=8), '#ffc21c', puff=1.6, rings=2), chain(m, S(g))); return F.build(key, (x, y, z), h, yaw)
# ---- joint held between finger and thumb at an angle of my own
def hold(F, H, ang, grip=1.0, l=11.0, lit=1.0, thumb='#cf9674', flip=False):
    """H = hand matrix; the joint crosses the hand point at `grip` units from its butt, tip pointing at world angle ang (0 = right, 90 = up). Draws a finger over it. Returns the tip (figure units)."""
    p = (H @ [0, 0, 1])[:2]; B = chain(T(*p), Rot(-ang), T(-grip, 0)); q = joint(F, B @ T(-.6, -1.2), r=0, l=l, lit=lit)
    D = chain(T(*p), np.block([[H[:2, :2], np.zeros((2, 1))], [np.zeros((1, 2)), 1]])); F.draw(M('hth' + thumb, [(-2.3, -2.2), (-.6, -2.6), (1.5, -1), (2.2, 1.2), (1.2, 2.3), (-.4, 1.4), (-2, .2)], mix(thumb, '#fff1dc', .12), puff=1.1, rings=2), D); return q
def grab(who, x, h, flip, lean, X, Z, bob=37, z=0):
    """arm angles that put the front hand of a sitting person at world (X, Z)"""
    return reach((x - X if flip else X - x) * 100 / h, (Z - z) * 100 / h, lean, bob, who)
# ---- the big hand of 13: comes in from the right, pinches at (0, 0)
def pinch(F, sk, sl, dye, glow=0, l=26, fan=0, ang=0, turn=0):
    """returns the tip of the joint (figure units). fan = degrees the spare fingers wave, turn = whole hand (degrees), ang = joint in the hand"""
    A = Rot(turn)
    dk = lambda t: mix(sk, '#4a1c24', t); sh = lambda a, b: mix(mix(sk, '#fff1dc', .14), dk(.34), min(1, max(0, (b + 12) / 30)))
    FI = [(-2.6, 2), (-3.2, -6), (-2.8, -14), (-3, -20), (-1.6, -24), (1, -24.4), (2.8, -21), (3, -14), (3.6, -6), (3, 2)]
    for n, (a, b, r, k) in enumerate(((31, -8, 34, .84), (25, -10.5, 12, 1.0), (18.5, -11, -12, 1.06))):      # little, ring, middle finger, spread like a duchess
        m = chain(A, T(a, b), Rot(r + fan * (3 - n) * .5), S(k)); F.draw(M('pf', FI, sh, puff=3, rings=3, seed=2), m, tint=(.9 + .04 * n,) * 3); F.draw(M('pfk', [(-2.6, -13), (0, -12.4), (2.6, -13), (0, -11.7)], dk(.45), puff=.1, rings=1), m, decal=True); F.draw(M('pfn', [(-1.4, -20), (-1.2, -23), (.4, -23.8), (1.7, -22.4), (1.6, -19.8)], mix(sk, '#ffe3da', .6), puff=.3, rings=1), m, decal=True)
    F.draw(M('pcu' + sl, [(40, -12), (78, -17), (78, 20), (40, 14), (38, 1)], shade(sl, -17, 20, .45), puff=9, rings=3, seed=4), A)
    for n, c in enumerate(dye): F.draw(M(f'pcd{n}', [(43 + 8 * n, -12.6 - n), (47 + 8 * n, -13.4 - n), (49.4 + 8 * n, -4), (46.6 + 8 * n, 4), (48.6 + 8 * n, 14 + n), (44.6 + 8 * n, 13.6 + n), (42.4 + 8 * n, 4), (45 + 8 * n, -4)], c, puff=.2, rings=1), A, decal=True)
    F.draw(M('ppa', [(13, -9), (20, -13.4), (31, -12.6), (40, -8.6), (43, 0), (40, 10.4), (30, 13), (19, 10.4), (12, 4)], sh, puff=6, rings=3, seed=3), A); F.draw(M('pbr', [(37, -10.6), (40.6, -11), (42.6, 0), (41, 12.4), (37.6, 12), (39, 0)], '#ffd23c', puff=1.6, rings=2), A)
    F.draw(M('pix', [(19, -12.8), (10, -15.6), (3.4, -12), (-1.4, -6), (-3.4, -1.6), (-1.6, .6), (2, -.6), (6, -5.4), (11, -7.6), (18, -4)], sh, puff=3.4, rings=3, seed=6), A)
    F.draw(M('pin', [(-2.9, -2), (-1.6, -5), (.8, -7), (1.2, -4.4), (-.6, -1.2)], mix(sk, '#ffe3da', .6), puff=.3, rings=1), A, decal=True); F.draw(M('pik', [(8.6, -14.4), (9.4, -14.6), (9.2, -8), (8.4, -8.4)], dk(.45), puff=.1, rings=1), A, decal=True)
    J = chain(A, Rot(ang), S(-1, 1)); q = lambda a, b: mix('#fdf8ee', '#c9bca0', min(1, max(0, (b + 2) / 4.4)))
    F.draw(M('pjo', [(-9, -1.1), (4, -1.7), (l * .5, -2.1), (l, -2.7), (l, 2.7), (l * .5, 2.2), (4, 1.8), (-9, 1.1)], q, puff=2, rings=3, seed=2, jit=.03), J)
    for n, (a, w) in enumerate(((5.2, .5), (12, .35), (19, .45))): F.draw(M(f'pjc{n}', [(a, -2), (a + w, -2.1), (a + w + 1.6, 2.1), (a + 1.6, 2)], '#bfae8c', puff=.1, rings=1), J, decal=True)
    F.draw(M('pja', [(l - 1.2, -2.8), (l + 1, -3), (l + 1.4, -1), (l + .8, .6), (l + 1.6, 2), (l + .6, 3), (l - 1.6, 2.7), (l - .8, 1)], '#4a3a36', puff=2.2, rings=1), J); F.draw(M(f'pjt{round(glow, 1)}', [(l + .6, -2.8), (l + 3.6, -2.5), (l + 5.4, -.4), (l + 4.8, 1.7), (l + 2.6, 2.8), (l + .4, 2.7), (l + 1.2, .4)], lambda a, b: mix(mix('#8b807c', '#ff5a14', .35 + .65 * glow), '#ffd23c', glow * (.55 if int(a * 2 + b * 3) % 2 else .1)), puff=2.6, rings=2, seed=3), J)
    F.draw(M('pth', [(20, 8.6), (12, 10), (4, 7.6), (-2.4, 4), (-4, 1.2), (-2.4, -1), (1.6, -.2), (7, 2), (13, 1.6), (20, -1)], sh, puff=3.8, rings=3, seed=7), A); F.draw(M('ptn', [(-3.4, 1.2), (-2, -.2), (1.4, .8), (2.4, 2.8), (.4, 4), (-1.8, 3.2)], mix(sk, '#ffe3da', .6), puff=.3, rings=1), A, decal=True)
    return (J @ [l + 5, 0, 1.0])[:2]
