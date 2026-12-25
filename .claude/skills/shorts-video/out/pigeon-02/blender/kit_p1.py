"""Shots 01-05, 29: the frozen hero (shiver, snow heap, icicles, ice lump on the beak), the man in the ice, chips, sliding lady, Kevin's bag, footprints."""
from kit_q1 import *
import world as W, bmesh
BX, BY, BZ = -.29, 1.18, .845
shiv = lambda t, f=9.3, o=0: .75 * math.sin(2 * math.pi * f * t + o) + .25 * math.sin(2 * math.pi * 1.7 * f * t + 1 + o)      # fast tremble, -1..1
WH = lambda a, b: mix('#ffffff', '#b9cdf0', min(1, max(0, (b + 82) / 22)))
IC = lambda a, b: mix('#eaf7ff', '#8cc4ee', min(1, max(0, (b + 2) / 22)))
def heap(F, k=1.0, dx=0, dy=0):
    """snow on his head, k = height; the tuft tips still look out"""
    m = chain(F.head, T(2 + dx, -65 + dy), S(1, max(.05, k)), T(0, 65))
    F.draw(M('p1hp', [(-17, -61), (-18, -67), (-13, -73), (-7, -76), (-3, -81), (4, -82), (9, -77), (14, -74), (18, -67), (16, -61.5), (9, -64), (3, -62.5), (-5, -64), (-11, -61)], WH, puff=7, rings=3, seed=6, jit=.02), m)
    for q, (a, x, l) in enumerate(((-30, -5, 11), (2, 2, 14), (28, 8, 10))): F.draw(M('p1ht%d' % q, [(-2.4, 5), (2.4, 5), (3, -l * .5), (1, -l), (-2, -l * .5)], '#b9c4e6', puff=1.4, rings=1), chain(F.head, T(1 + x + dx, -65 - 13 * k + dy), Rot(a)))
def icicle(F, x, y, l, w=2.6, n=0, r=0):
    m = chain(F.head, T(x, y), Rot(r), S(w / 2.6, l / 20)); F.draw(M('p1ic%d' % (n % 3), [(-2.8, -2), (2.8, -2), (2.4, 5), (1.5, 11), (.2, 20), (-1.2, 12), (-2.2, 5)], IC, puff=2.6, rings=2, seed=n % 3 + 1), m)
    F.draw(M('p1ig', [(-1.4, 0), (-.5, 0), (-.3, 9), (-.8, 9)], '#ffffff', puff=.1, rings=1), m, decal=True)
def fluff(F, k=1.0, rot=0, bob=0, puff=1.0):
    """chest feathers standing on end"""
    for q, (x, y, a, l) in enumerate(((42.5, -36, 70, 6), (44.5, -28, 86, 8), (43, -19, 100, 9), (38, -10, 114, 8), (32, -2, 128, 9), (25, 4, 142, 7), (17, 9, 158, 8), (8, 11, 172, 7), (-1, 11, 184, 7), (10, 4, 176, 12))):
        F.draw(M('p1fl%d' % (q % 3), [(-5, 5), (5, 5), (4.6, -3), (2.6, -8), (.8, -6.4), (-1, -10), (-2.6, -6), (-4.4, -4)], lambda a, b, q=q: mix('#a9b4d4', '#c3cbe0', min(1, max(0, (b + 8) / 10))), puff=1.8, rings=1, seed=q % 3), chain(S(-1, 1) if np.linalg.det(F.head[:2, :2]) < 0 else np.eye(3), T(0, -26 + bob), Rot(rot), T(0, -10), S(1, puff), T(0, 10), T(x - 1.5, y), S(1, 1 / puff), Rot(a), S(.9, k * l / 11)))
def band(F, flower=1):
    """the hippie headband he brought home"""
    H = F.head
    F.draw(M('p1bd', [(-14.6, -66), (-5, -67.5), (6, -70), (15, -71), (18, -66.5), (8, -64.8), (-4, -62), (-14.4, -60.4)], lambda a, b: ('#ff3d8b', '#ffcf24', '#18c5c0', '#ff7a1c')[int((a + 40) / 4) % 4], puff=2.2, rings=2, seed=1), H)
    F.draw(M('p1bt', [(-13, -65), (-22, -60), (-31, -47), (-26, -48), (-23, -43), (-18, -54), (-12, -60)], '#ff3d8b', puff=1.2), H)
    if flower:
        for q in range(6): a = q * math.pi / 3; F.draw(M('p1fp', [(-1.6, -1), (0, -2.6), (2.6, -6), (0, -8.4), (-2.6, -6)], '#ffffff', puff=1, rings=1), chain(H, T(-7, -66), Rot(q * 60), S(.82)))
        F.draw(M('p1fc', [(2.4 * math.cos(a), 2.4 * math.sin(a)) for a in np.arange(0, 6.28, .785)], '#ffc21c', puff=1.4, rings=1), H @ T(-7, -66))
def hpt(H, p, loc=(BX, BY, BZ), s=.42, d=.0, yaw=0, tilt=0):
    """head point (units) -> world; d = metres in front of the figure's plane"""
    q = H @ np.array([*p, 1.0]); a = math.radians(yaw); x, y = q[0] * s / 100, -d; return loc[0] + x * math.cos(a) - y * math.sin(a), loc[1] + x * math.sin(a) + y * math.cos(a), loc[2] - q[1] * s / 100
def _icemat():
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .94, 1, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (.95, .98, 1, 1); g.inputs['Roughness'].default_value = .08; d_ = N.new('ShaderNodeBsdfDiffuse'); d_.inputs[0].default_value = (.45, .78, 1, 1)
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22; a = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], a.inputs[0]); L.new(tr.outputs[0], a.inputs[1]); L.new(g.outputs[0], a.inputs[2]); b = N.new('ShaderNodeMixShader'); b.inputs[0].default_value = .14; L.new(a.outputs[0], b.inputs[1]); L.new(d_.outputs[0], b.inputs[2]); L.new(b.outputs[0], out.inputs[0])
    return W._mat('p1ice', mk)
def lump3(name, c, r, seed=0, rot=0, amp=.3):
    """knobbly clear lump of ice, r = (x, y, z) radii"""
    v, f = W._icos.setdefault(2, W._ico(2)); k = Vector((seed, 2.3, 1.1)); o = W._obj(name, [Vector((p.x * r[0], p.y * r[1], p.z * r[2])) * (1 + amp * W._nz.noise(p * 1.5 + k)) for p in v], f, _icemat(), c); o.rotation_euler.y = math.radians(rot); o.visible_shadow = False; return o
def drip3(name, c, l, r, rot=0, seed=0):
    """clear icicle hanging down from c"""
    n = 7; V_ = []; rr = np.random.RandomState(seed)
    for z, q in ((.03, .5), (-.02, 1), (-.2, .85), (-.45, .62), (-.75, .32), (-.97, .08)): V_ += [(q * r * math.cos(6.283 * i / n) * (1 + .15 * rr.randn()), q * r * math.sin(6.283 * i / n), z * l) for i in range(n)]
    F_ = [(n * a + i, n * a + n + i, n * a + n + (i + 1) % n, n * a + (i + 1) % n) for a in range(5) for i in range(n)] + [tuple(range(n))] + [tuple(range(5 * n, 6 * n))]
    o = W._obj(name, V_, F_, _icemat(), c); o.rotation_euler.y = math.radians(rot); o.visible_shadow = False; return o
def chips(t, at_, c, n=10, v=.8, seed=3, size=.012, g=2.6, life=.9, col='#eef7ff', dirx=0, up=.8, key='chp'):
    """bits of ice or snow flying off from c at time at_"""
    u = t - at_
    if not 0 <= u < life: return
    rr = np.random.RandomState(seed)
    for i in range(n):
        a, b, q, w = rr.rand(4); F = Fig(f'{key}{i}'); F.draw(M('p1ch%d' % (i % 3), [(-1, .2), (-.4, -.9), (.7, -.7), (1, .3), (.1, .9)], mix(col, '#a9c8ee', .25 * (i % 3)), puff=.7, rings=1, seed=i % 3), Rot(360 * q + 700 * (q - .5) * u))
        F.build(f'{key}{i}', (c[0] + v * ((a - .5) * 1.6 + dirx) * u, c[1] - .03 - .15 * b * u, c[2] + v * (up * (.4 + b)) * u - g * u * u), size * 50 * (.6 + .9 * w) * (1 - .6 * max(0, u / life - .6) / .4), 0)
def clear(o, veil=.05, rim=.16):
    """a cleaner cut of world.ice: the man inside must read on a phone"""
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'LAYER_WEIGHT': n.inputs[0].default_value = rim
        if n.type == 'MIX_SHADER' and not n.inputs[0].is_linked: n.inputs[0].default_value = veil
    return o
def flakes(t, **k): snow(t, **{'box': ((-3.5, 3.5), (1.35, 9), (0, 5)), **k})
def _shine():
    def mk(N, L, m):
        out = N['Material Output']; N.remove(N['Principled BSDF']); t_ = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.93, .98, 1, 1); e.inputs[1].default_value = .9; x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .42; L.new(t_.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
    return W._mat('p1shine', mk)
def shine(name, x, y, z, h, w, lean=.35):
    """a slanted glint on the flat front of an ice block"""
    o = W._obj(name, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2 + lean * h, 0, h), (-w / 2 + lean * h, 0, h)], [(0, 1, 2, 3)], _shine(), (x, y, z)); o.visible_shadow = False
def iceblock(name, x, y, z, w, d, h, seed=0, cap=.09, drips=5):
    """clear block with glints, a snow cap and icicles along its front top edge"""
    clear(ice(name, x, y, z, w, d, h, seed)); snowcap(name + 'c', x, y, z + h * .985, w * .9, d * .9, cap, 2); f = y - d / 2 - .012
    shine(name + 's0', x - w * .40, f, z + h * .60, h * .27, w * .07); shine(name + 's1', x - w * .28, f, z + h * .70, h * .17, w * .03); shine(name + 's2', x + w * .20, f, z + h * .10, h * .20, w * .06)
    for q in range(drips): a = (q + .5) / drips - .5; drip3(f'{name}d{q}', (x + a * w * .84, y - d * .46, z + h * .965), h * (.07 + .07 * ((q * 7) % 5) / 4), w * .022, 0, q)
def frozen_man(t, gaze=(1, 0), lid=0, x=.52, y=4.6, foot=.10, cap=.09, eye=1.9, yaw=0):
    st = step(.1); person('walker', x - .02, y, 1.76, yaw=yaw, key='iceman', mouth=.7, brow=1.2, eye=eye, gaze=gaze, lid=lid, **{**st, 'armF': 34, 'elbF': -96, 'armB': -30, 'elbB': -40})
    iceblock('ice', x + .02, y + .02, 0, .96, .8, 1.95, cap=cap); snowcap('ifoot', x, y - .1, -.01, 1.5, 1.1, foot, 5)
def beakice(H, k=1.0, loc=(BX, BY, BZ), yaw=0, drips=True, seed=0):
    """clear lump frozen round the beak, icicles under it. k = size"""
    r = 15 * .0042 * k; q_ = max(.55, min(1, abs(np.linalg.det(H[:2, :2])))); lump3('blump', hpt(H, (28, -50.5), loc, d=.045, yaw=yaw), (r * .92 * q_, r * .8, r * .68), seed, amp=.45)
    if drips:
        for q, (x, l, w) in enumerate(((20, 9, 1.9), (26, 20, 2.6), (32, 14, 2.1), (37, 7, 1.5))): drip3(f'bd{q}', hpt(H, (x, -50.5 + 7.2 * k), loc, d=.05, yaw=yaw), l * .0042 * k, w * .0042 * k, 0, q)
def crack(H, k=1.0, loc=(BX, BY, BZ), d=.10):
    """white zigzag on the lump, k = grown 0..1"""
    def mk(N, L, m): b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Color'].default_value = (.95, .98, 1, 1); b.inputs['Emission Strength'].default_value = .9
    P = [(20, -57), (24, -52), (26, -55.5), (30, -49.5), (33, -51.5), (37, -46)]; V_, F_ = [], []
    for i, p in enumerate(P[:max(2, round(1 + 5 * k))]): w = .55 * (1 - i / 6); V_ += [hpt(H, (p[0] + w, p[1] - w), loc, d=d), hpt(H, (p[0] - w, p[1] + w), loc, d=d)]
    for i in range(len(V_) // 2 - 1): F_.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    W._obj('crack', V_, F_, W._mat('p1crk', mk)).visible_shadow = False
def cheek(F, k):
    """k 0..1 (always call it, the part must exist in every picture)"""
    F.draw(M('p1ck', [(11 * math.cos(a), 9 * math.sin(a)) for a in np.arange(0, 6.28, .5236)], lambda a, b: mix('#8f9cc2', '#7683aa', min(1, max(0, (b + 9) / 18))), puff=8, rings=3, seed=4), chain(F.head, T(4 - 1 * k, -47 + 3 * k), S(.06 + 1.34 * min(1, max(0, k)))))
def icebird(t, us=1.0, lid=.32, h=0, k=1.0, over=None, **kw):
    """the freezing hero. Returns his head matrix"""
    q = shiv(t) * k; r = shiv(t, 11.1, 2) * k; box = {}
    P = dict(x=BX + .0022 * r, y=BY, z=BZ, turn=1 - .34 * us, head=h + 2.2 * q, rot=-3 + 1.1 * r, bob=1.5 + .7 * q, puff=1.13 + .025 * r, flap=2.5 * q, tail=5 * r, gaze=(1 - .95 * us, -.05 * us), lid=max(.05, min(.93, lid)))
    P.update(kw)
    def ov(F): fluff(F, 1 + .12 * r, P['rot'], P['bob'], P['puff']); over and over(F, q); box['H'] = F.head
    hero(over=ov, **P); return box['H']
def paperbag(F, sw=0, k=1.0):
    """Kevin's little shopping bag, hanging from his beak"""
    p = (F.head @ np.array([30, -48.5, 1.0]))[:2]; A = chain(T(*p), Rot(sw), S(k)); c = lambda a, b: mix('#ff7ab8', '#d92c78', min(1, max(0, (b - 9) / 22)))
    F.draw(M('p1b0', [(-8, 9), (8, 9), (8.6, 12), (-8.6, 12)], '#9c1a54', puff=1, rings=1), A)
    F.draw(M('p1b1', [(-7, 11), (-2, -1), (2, -1), (7, 11), (5.4, 11), (1, 1.2), (-1, 1.2), (-5.4, 11)], '#ffe9f3', puff=.8, rings=1), A)
    F.draw(M('p1b2', [(-9, 10), (-4.5, 11.4), (0, 10), (4.5, 11.4), (9, 10), (10, 30), (-10, 30)], c, puff=4, rings=3, seed=3), A)
    for q in (-1, 0, 1): F.draw(M('p1b3', [(-1.2, 11.6), (1.2, 11.6), (1.4, 29.6), (-1.4, 29.6)], '#ffd9ea', puff=.1, rings=1), A @ T(5.6 * q, 0), decal=True)
def prints(xs, y, k=1.0, slope=0):
    """three-toed tracks in the snow; k = how fresh (1) or snowed in (0)"""
    if k <= .02 or not xs: return
    def mk(N, L, m): b = N['Principled BSDF']; f = round(k, 2); b.inputs['Base Color'].default_value = (.80 - .50 * f, .87 - .43 * f, 1 - .26 * f, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    V_, F_ = [], []
    for n, x in enumerate(xs):
        yy = y + slope * x + (.028 if n % 2 else -.028)
        for a, l in ((-28, .052), (0, .06), (28, .052), (180, .03)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); w = .0085; i = len(V_); V_ += [(x + c * u - s * v, yy + (s * u + c * v) * 1.3, .004) for u, v in ((0, -w), (l * .7, -w), (l, 0), (l * .7, w), (0, w))]; F_.append(tuple(range(i, i + 5)))
    W._obj('prints', V_, F_, W._mat(f'prn{round(k, 2)}', mk))
def backhead(t, x, y, z, s=.42, look=0, key='bhead', extra=None):
    """our hero seen from behind: neck, head, tuft, snow. look -1..1 = beak peeps out left / right"""
    F = Fig(key); q = shiv(t); H = chain(T(6 * look, -58), Rot(3 * look + 1.6 * q)); lk = look if abs(look) > .05 else .05
    F.draw(M('p1bb', [(-24, 20), (-30, -2), (-24, -20), (-10, -30), (10, -30), (24, -20), (30, -2), (24, 20)], lambda a, b: mix('#aab4d2', '#8390b4', min(1, max(0, (b + 30) / 50))), puff=16, rings=3, seed=3), T(0, 0))
    F.draw(M('p1bn', [(-19, 2), (-13, -22), (-10, -46), (10, -46), (13, -22), (19, 2), (8, 10), (-8, 10)], lambda a, b: mix('#1fb08a', '#8a4fd0', min(1, max(0, (b + 40) / 42 + .22 * math.sin(a * .55)))), puff=14, rings=3, seed=3, jit=.09), chain(T(3 * look, -18), Rot(4 * look)))
    F.draw(M('p1bk', [(10, -8), (22, -3), (31, 4), (28, 6), (10, 4)], '#5d5563', puff=3, rings=1), chain(H, T(-3 * look, 0), S(lk, 1)))
    for n, (a, l) in enumerate(((-34, 15), (-4, 19), (26, 14))): F.draw(M('p1bu%d' % n, [(-3.6, 5), (3.6, 5), (4.2, -l * .6), (1, -l), (-2.6, -l * .6)], '#b9c4e6', puff=2, rings=1), chain(H, T(0, -15), Rot(a)))
    F.draw(M('p1bh', [(-17, 4), (-18, -6), (-12, -16), (0, -19), (12, -16), (18, -6), (17, 4), (9, 12), (-9, 12)], lambda a, b: mix('#8a97bd', '#6d7aa2', min(1, max(0, (b + 16) / 28))), puff=13, rings=3, seed=9), H)
    F.head = chain(H, T(-2, 57)); heap(F, 1.0, 0, -6)
    F.build(key, (x, y, z), s)
def slider(t, x, y, h=1.68, yaw=0, dx=.86, key='slady'):
    """the lady on her heels, towed to the left by the tiny dog at full gallop"""
    w = wave(t, 1.6); w2 = wave(t, 3.1, .2); bb = 6 + 1.0 * w2
    hd = person('lady', x, y, h, yaw, flip=True, key=key, lean=-24 + 5 * w, head=16 - 6 * w, bob=bb, armF=82 + 7 * w2, elbF=-12, armB=74 + 12 * w, elbB=-16, **foot('F', 21 + 1.5 * w, .5 + max(0, 3 * w2), bb, -20), **foot('B', 9, .5, bb, -16), brow=1.6, eye=1.4, mouth=.95, smile=-.5, blush=.7, gaze=(1.2, .3))
    a = math.radians(yaw); F = Fig('dog'); X, Y = x - dx * math.cos(a), y - dx * math.sin(a) - .05; c = terrier(F, 0, 0, t * 4.6, True); F.build('dog', (X, Y, .03 * abs(wave(t, 2.3))), 1.75, yaw, tilt=4 * wave(t, 4.6))
    f = lambda p, X_, Y_, k, d: (X_ + p[0] * k * math.cos(a) + d * math.sin(a), Y_ + p[0] * k * math.sin(a) - d * math.cos(a), -p[1] * k); rod('leash', f((hd @ [0, 0, 1])[:2], x, y, h / 100, .13), f(c, X, Y, .0175, .08), .009, (.7, .03, .05))
    for q in range(6): u = (t * 2.4 + q / 6) % 1; cloud(f'spr{q}', x - .30 * math.cos(a) + (.05 + .55 * u) * (1 if q % 3 else -.5), y - .3 * math.sin(a) - .12, .05 + .5 * u - .42 * u * u, .03 + .10 * u, .8 * (1 - u), seed=q, glow=.5)
