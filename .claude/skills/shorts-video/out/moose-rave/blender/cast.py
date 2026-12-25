"""Moose king, cool fish (one biped rig) and flopping fish."""
from rk import *
GOLD = lambda: mat('Gold', '#ffb52b', .16, 1.)
BASE = dict(root=V(0, 0, 0), spin=V(0, 0, 0), hip=V(0, 0, 0), hyaw=0., hroll=0., lean=4., side=0., cyaw=0., head=V(0, 0, 0), hl=V(.42, -.18, -.45), hr=V(-.42, -.18, -.45), fl=V(.2, 0, 0, 12, 0), fr=V(-.2, 0, 0, -12, 0), cl=.5, cr=.5, el=V(.6, .5, -.6), er=V(-.6, .5, -.6))
def P(**k): d = dict(BASE); d.update({a: (np.asarray(b, float) if not np.isscalar(b) else float(b)) for a, b in k.items()}); return d
def mix(a, b, t): return {k: a[k] * (1 - t) + b[k] * t for k in a}
def seq(b, keys, snap=.55):
    """keys [(beat, pose)]: each pose is HIT on its beat (moves in the last `snap` beats, tiny overshoot), then held."""
    for (b0, p0), (b1, p1) in zip(keys, keys[1:]):
        if b < b1:
            t = (b - max(b0, b1 - snap)) / min(snap, b1 - b0); t = min(1, max(0, t)); return mix(p0, p1, 1 - (1 - t) ** 2.2 * (1 - .0 * t) if t else 0)
    return keys[-1][1]
class Biped:
    """hands: chest space, feet: root space (x, y, z, yaw, pitch); hip = offset from rest. spin = yaw, pitch, roll of the whole body about its pivot."""
    def __init__(s, name, legs, arms, hipz, hipw, spine, shw, leg_r, arm_r, mats, foot, pivot=1.):
        s.n, s.legs, s.arms, s.hipz, s.hipw, s.spine, s.shw, s.lr, s.ar, s.piv = name, legs, arms, hipz, hipw, spine, shw, leg_r, arm_r, pivot
        strip = lambda r, a: 1 if (a < 24 or a > 336) else 0
        s.L = [Tube(f'{name}Leg{i}', 26, 20, mats['leg'], strip) for i in (0, 1)]; s.A = [Tube(f'{name}Arm{i}', 26, 18, mats['arm'], strip) for i in (0, 1)]
        s.F = [s.shoe(f'{name}Shoe{i}', foot, mats) for i in (0, 1)]; s.H = [s.hand(f'{name}Hand{i}', arm_r[2], mats['skin'], 1 if i == 0 else -1) for i in (0, 1)]; s.cuffs = [torus(f'{name}Cuff{i}', arm_r[2] * 1.02, arm_r[2] * .22, mats['cuff']) for i in (0, 1)]
    def shoe(s, n, k, mats):
        e = empty(n); w, g = mats.get('shoe', mat('ShoeWhite', '#f4f4f7', .35, coat=.4)), mats.get('shoe2', GOLD()); sole = mat('Sole', '#fbfbff', .5)
        a = prim(n + 'b', 'ball', (.115 * k, .2 * k, .1 * k), (0, -.07 * k, .1 * k), w, e); prim(n + 'h', 'ball', (.1 * k, .11 * k, .13 * k), (0, .05 * k, .14 * k), w, e)
        prim(n + 's', 'box', (.23 * k, .42 * k, .06 * k), (0, -.06 * k, .03 * k), sole, e, bevel=.028 * k); prim(n + 't', 'box', (.09 * k, .03 * k, .12 * k), (0, -.07 * k, .19 * k), g, e, (58, 0, 0), .01 * k)
        for q in (-1, 1): prim(n + f'g{q}', 'box', (.012 * k, .16 * k, .03 * k), (q * .108 * k, -.04 * k, .11 * k), g, e, (12, 0, 0), .005 * k)
        for q in range(3): prim(n + f'l{q}', 'box', (.12 * k, .018 * k, .014 * k), (0, (-.13 + q * .045) * k, (.183 + q * .018) * k), sole, e, (30, 0, 0), .005 * k)
        return e
    def hand(s, n, r, m, sd):
        e = empty(n); prim(n + 'p', 'ball', (r * 1.15, r * .72, r * 1.2), (0, 0, -r * .9), m, e); e['r'] = r; s_ = []
        for q in range(3):
            j = empty(n + f'j{q}', e); j.location = ((q - 1) * r * .68, 0, -r * 1.75); prim(n + f'f{q}', 'ball', (r * .37, r * .4, r * .62), (0, 0, -r * .42), m, j, seg=14); k = empty(n + f'k{q}', j); k.location = (0, 0, -r * .85); prim(n + f't{q}', 'ball', (r * .34, r * .37, r * .5), (0, 0, -r * .28), m, k, seg=14); s_.append((j, k))
        t = empty(n + 'th', e); t.location = (-sd * r * .85, -r * .3, -r * .7); t.rotation_euler = (0, sd * .7, 0); prim(n + 'tb', 'ball', (r * .36, r * .36, r * .75), (0, 0, -r * .45), m, t, seg=14); e_ = dict(e=e, f=s_, th=t); return e_
    def solve(s, p):
        G = rot(*p['spin']); piv = V(0, 0, s.piv); base = p['root']; g = lambda v: G @ (np.asarray(v, float) - piv) + piv + base; gd = lambda v: G @ np.asarray(v, float)
        hip = V(0, 0, s.hipz) + p['hip']; Rh = rot(p['hyaw'], 0, p['hroll']); Rc = rot(p['hyaw'] + p['cyaw'], p['lean'], p['side'])
        mid = hip + (Rh @ V(0, 0, 1) * .5 + Rc @ V(0, 0, 1) * .5) * s.spine * .5; ch = mid + Rc @ V(0, 0, s.spine * .5); s.gd, s.g = gd, g; s.hip, s.ch, s.Rc, s.Rh, s.mid = g(hip), g(ch), G @ Rc, G @ Rh, g(mid)
        for i, (sd, f, h, c, e) in enumerate(((1, 'fl', 'hl', 'cl', 'el'), (-1, 'fr', 'hr', 'cr', 'er'))):
            f = p[f]; yaw, pit = f[3], f[4]; Rf = rot(yaw, pit); ank = f[:3] + Rf @ V(0, .05, .17 * s.fk) + V(0, 0, max(0, math.sin(math.radians(abs(pit)))) * .2 * s.fk)
            H = hip + Rh @ V(sd * s.hipw, 0, 0); k, t = ik(H, ank, *s.legs, Rf @ V(sd * .25, -1, .1)); c_, d = path([g(H), g(k), g(t)], 26, .42); out = gd(Rf @ V(sd, 0, 0)); X, Y = axes(d, out); u = np.linspace(0, 1, 26); r = np.interp(u, (0, .5, 1), s.lr); s.L[i].update(c_, r, r, X, Y)
            Gf = G @ Rf; frame(s.F[i], g(t) - Gf @ V(0, .05, .17 * s.fk), *Gf.T)
            S = ch + Rc @ V(sd * s.shw, 0, -.1 * s.spine); T = ch + Rc @ p[h]; k, t = ik(S, T, *s.arms, Rc @ p[e]); S0 = ch + Rc @ V(sd * s.shw * .7, 0, -.1 * s.spine); c_, d = path([g(S), g(k), g(t)], 26, .42); X, Y = axes(d, gd(nrm(np.cross(t - k, S - k)) * -sd) * .01 + s.Rc @ V(sd, .3, .4)); r = np.interp(u, (0, .06, .5, 1), (s.ar[0] * .8, s.ar[0], s.ar[1], s.ar[2])); s.A[i].update(c_, r, r, X, Y)
            d = nrm(g(t) - g(k)); fr = s.Rc @ V(0, -1, .3); y = -nrm(fr - d * (fr @ d)); z = -d; x = np.cross(y, z); e = s.H[i]; frame(e['e'], g(t) + d * .01, x, y, z); frame(s.cuffs[i], g(t), x, y, z)
            for j, k2 in e['f']: j.rotation_euler = (-1.5 * p[c], 0, 0); k2.rotation_euler = (-1.75 * p[c], 0, 0)
class Moose(Biped):
    fk = 1.25
    def __init__(s):
        fur = mat('Fur', '#7a4a28', .75, bump=('fur', 45, .012)); red = mat('Track', '#d8142c', .42, bump=('n', 9, .012)); g = mat('Stripe', '#ffd34a', .3, .4)
        super().__init__('Moose', (.56, .56), (.46, .44), 1.17, .17, .82, .36, (.2, .165, .12), (.155, .12, .092), dict(leg=[mat('Pants', '#f4efe4', .5, bump=('n', 9, .012)), g], arm=[red, g], skin=fur, cuff=g), 1.25)
        s.T = Tube('MooseTorso', 30, 36, [mat2('Jacket', '#d8142c', '#f5f2ea', .75, ((0, 0), (.3, 0), (.42, .02), (1, .1)), .42, .1, 0, '#ffd34a'), mat('Pants'), g], lambda r, a: 1 if r < .27 else 2 if r < .31 else 0)
        s.N = Tube('MooseNeck', 14, 24, [fur]); s.hd = empty('MooseHead'); s.build_head(fur); s.ck = empty('MooseChain'); chain(s.ck, .3, .25, .34, .044, 24, big=True)
    def build_head(s, fur):
        h = s.hd; tan = mat('Muzzle', '#a97a4e', .7, bump=('fur', 45, .01)); dark = mat('Dark', '#1a0f0a', .35, coat=.5); bone = mat('Antler', '#e3bd84', .5, bump=('n', 14, .02)); ink = mat('Lens', '#07070c', .04, coat=1.)
        sk = Tube('MooseSkull', 24, 28, [fur, tan], lambda r, a: 1 if r > .5 else 0); u = np.linspace(0, 1, 24)
        # back of the skull -> long nose, dropping at the end (front is -Y)
        c = np.stack([0 * u, np.interp(u, (0, 1), (.2, -.78)), np.interp(u, (0, .25, .5, .8, 1), (.16, .2, .1, .0, -.09))], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; X = np.tile(V(1, 0, 0), (24, 1)); Y = np.cross(d, X)
        rx = np.interp(u, (0, .05, .2, .4, .6, .82, .95, 1), (.01, .12, .21, .2, .155, .19, .13, .01)); ry = np.interp(u, (0, .05, .2, .4, .6, .82, .95, 1), (.01, .13, .23, .21, .165, .2, .13, .01)); ker = lambda q: np.convolve(np.pad(q, 1, 'edge'), (.25, .5, .25), 'valid'); sk.update(c, ker(rx), ker(ry), X, Y); sk.o.parent = h
        for q in (-1, 1):
            prim(f'Nostril{q}', 'ball', (.012, .016, .03), (q * .05, -.785, -.05), mat('Nose', '#3a2113', .9), h, (0, q * 40, 0)); prim(f'EyeW{q}', 'ball', .066, (q * .125, -.17, .34), mat('EyeW', '#ffffff', .15, coat=1), h); prim(f'Pup{q}', 'ball', .036, (q * .13, -.215, .345), dark, h)
            e = empty(f'Ear{q}', h); e.location = (q * .19, .1, .3); prim(f'EarA{q}', 'ball', (.2, .04, .085), (q * .17, 0, .0), fur, e); prim(f'EarB{q}', 'ball', (.14, .02, .05), (q * .18, -.03, 0), tan, e); e.rotation_euler = (0, q * .1, q * -.2); s.__dict__.setdefault('ears', []).append((e, q))
            a = plate(f'Antler{q}', [(0, -.04), (.16, -.02), (.30, -.10), (.44, -.27), (.42, -.08), (.56, -.02), (.74, -.1), (.66, .06), (.8, .1), (.99, .1), (.84, .22), (.88, .34), (1.03, .43), (.84, .43), (.8, .54), (.88, .72), (.7, .57), (.6, .62), (.58, .8), (.48, .58), (.38, .46), (.28, .22), (.14, .07), (0, .06)], .018, .022, bone, h); a.scale = (q * 1.02, 1.02, 1); a.location = (q * .1, .06, .37); a.rotation_euler = (math.radians(76), 0, math.radians(q * 12)); prim(f'Burr{q}', 'ball', .07, (q * .12, .06, .37), bone, h)
        s.jaw = empty('Jaw', h); s.jaw.location = (0, -.3, -.04); prim('JawB', 'ball', (.12, .24, .055), (0, -.18, -.1), tan, s.jaw); prim('Tongue', 'ball', (.07, .17, .03), (0, -.19, -.055), mat('Tongue', '#ff5d7a', .3), s.jaw)
        s.dew = empty('Dew', h); s.dew.location = (0, -.12, -.1); prim('DewB', 'ball', (.06, .08, .17), (0, 0, -.12), fur, s.dew)
        s.gl = empty('MGlass', h); shades(s.gl, .155, .075, ink, .29); s.gl.location = (0, -.27, .33)
        c = empty('Crown', h); c.location = (0, .02, .41); c.rotation_euler = (math.radians(-6), 0, 0); crown(c, .17)
    def pose(s, p, jaw=0., beat=0., glasses=1.):
        s.solve(p); u = np.linspace(0, 1, 30); a, m, b = s.hip, s.mid, s.ch; hz = s.Rh @ V(0, 0, 1); cz = s.Rc @ V(0, 0, 1); a0 = a - hz * .16; b0 = b + cz * .07
        c, d = path([a0, m, b0], 30, .7); X = np.outer(1 - u, s.Rh @ V(1, 0, 0)) + np.outer(u, s.Rc @ V(1, 0, 0)); X -= d * (X * d).sum(1)[:, None]; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(d, X)
        s.T.update(c, np.interp(u, (0, .04, .12, .35, .7, .88, .96, 1), (.05, .2, .31, .335, .4, .38, .25, .1)), np.interp(u, (0, .04, .12, .35, .7, .88, .96, 1), (.04, .17, .26, .3, .29, .25, .18, .08)), X, Y)
        Rn = s.Rc; hy, hp, hr = p['head']; base = b + Rn @ V(0, 0, .0); hp0 = base + Rn @ V(0, -.17, .36); Rl = s.Rc @ rot(0, -p['lean'] * .7, -p['side'] * .5) @ rot(hy, hp, hr); frame(s.hd, hp0, *Rl.T)
        c, d = path([base - cz * .06, base + Rn @ V(0, .01, .2), hp0 + Rl @ V(0, .06, .16)], 14, .5); X, Y = axes(d, s.Rc @ V(1, 0, 0)); s.N.update(c, np.linspace(.2, .16, 14), np.linspace(.2, .18, 14), X, Y)
        s.jaw.rotation_euler = (-.0 + jaw * .5, 0, 0); w = math.sin(beat * math.tau); s.dew.rotation_euler = (.25 * w, .2 * w, 0)
        for e, q in s.ears: e.rotation_euler = (0, q * (.1 + .25 * abs(math.sin(beat * math.pi))), -q * .2)
        s.gl.location = (0, -.27, .33 + (1 - glasses) * .13); s.gl.rotation_euler = ((1 - glasses) * -.7, 0, 0); frame(s.ck, b + Rn @ V(0, 0, .06), *(Rn @ rot(0, 5 * w - p['lean'], 7 * math.sin(beat * math.pi))).T)
def shades(e, sx, sz, ink, w=.2):
    g = GOLD(); n = e.name
    for q in (-1, 1): prim(f'{n}L{q}', 'box', (w * 1.05, .035, w * .68), (q * w * .56, 0, 0), ink, e, (0, 0, -q * 8), .017); prim(f'{n}F{q}', 'box', (w * 1.12, .025, w * .1), (q * w * .56, -.006, w * .32), g, e, (0, 0, -q * 8), .008); prim(f'{n}T{q}', 'box', (.018, w * 1.6, w * .1), (q * w * 1.08, w * .8, w * .22), g, e, (0, 0, 0), .006)
    prim(f'{n}B', 'box', (w * .3, .03, w * .1), (0, -.008, w * .2), g, e, (0, 0, 0), .008)
def crown(c, r):
    g = GOLD(); n = c.name; prim(n + 'b', 'cyl', (r, r, r * .42), (0, 0, r * .2), g, c, seg=32, bevel=.01)
    for i in range(8):
        a = i * math.tau / 8; prim(f'{n}s{i}', 'cyl', (r * .27, r * .12, r * .75), (math.cos(a) * r * .93, math.sin(a) * r * .93, r * .72), g, c, (0, 0, math.degrees(a) + 90), seg=4, r2=.05); prim(f'{n}o{i}', 'ball', r * .1, (math.cos(a) * r * .93, math.sin(a) * r * .93, r * 1.12), g, c, seg=12); prim(f'{n}j{i}', 'ball', r * .1, (math.cos(a) * r * 1.0, math.sin(a) * r * 1.0, r * .2), mat('Ruby' if i % 2 else 'Sapph', '#ff1440' if i % 2 else '#18b6ff', .08, coat=1, emit=.6), c, seg=12)
def chain(e, rx, ry, drop, r, n, big=False):
    """Links round the neck, hanging down the front, with a medal."""
    g = GOLD()
    for i in range(n):
        a = i * math.tau / n; f = max(0, -math.sin(a)); x, y, z = rx * math.cos(a), ry * math.sin(a) - f * .13, -drop * f ** 1.6; b = a + .01; f2 = max(0, -math.sin(b)); t = Vector((rx * math.cos(b) - x, ry * math.sin(b) - f2 * .13 - y, -drop * f2 ** 1.6 - z)); o = torus(f'{e.name}{i}', r, r * .34, g, e, (x, y, z), n=16, k=8); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = t.to_track_quat('X', 'Z') @ Matrix.Rotation(math.pi / 2 * (i % 2), 3, 'X').to_quaternion(); o.scale = (1.35, 1, 1)
    m = empty(e.name + 'Medal', e); m.location = (0, -ry - .14, -drop - r * 2.6); k = r * 2.7; o = prim(e.name + 'M', 'cyl', (k, k, k * .28), (0, 0, 0), g, m, (90, 0, 0), .008, 32)
    pts = [(-.62, 0), (-.25, .3), (.2, .26), (.42, .05), (.7, .3), (.62, 0), (.7, -.3), (.42, -.05), (.2, -.26), (-.25, -.3)]; f = plate(e.name + 'Fish', [(x * k, y * k) for x, y in pts], .012, .004, mat('Ice', '#bff4ff', .05, .2, coat=1, emit=.35), m, True); f.rotation_euler = (math.pi / 2, 0, 0); f.location = (0, -k * .16, 0)
class CoolFish(Biped):
    fk = .95
    def __init__(s, n, c, belly, fin, lens='#07070c', hat=None):
        sk = mat('S' + n, c, .26, .15, coat=.7, bump=('scale', 26, .03)); be = mat('B' + n, belly, .35, coat=.5); fi = mat('F' + n, fin, .35, coat=.4); s.kit = dict(leg=[sk, sk], arm=[sk, sk], skin=fi, cuff=GOLD(), shoe2=fi)
        super().__init__(n, (.33, .33), (.43, .42), .72, .13, .62, .3, (.1, .078, .066), (.088, .078, .066), s.kit, .95, .7); s.U = np.linspace(0, 1, 34)
        s.B = Tube(n + 'Body', 34, 36, [mat2('Sk2' + n, c, belly)]); s.D = Sheet(n + 'Dorsal', 16, fi); s.tl = plate(n + 'Tail', [(0, .05), (.2, .22), (.42, .36), (.34, .1), (.3, 0), (.34, -.1), (.42, -.36), (.2, -.22), (0, -.05)], .012, .012, fi, None, True)
        h = s.hd = empty(n + 'Head'); dk = mat('Dark', '#1a0f0a', .35, coat=.5); lip = mat('Lip' + n, fin, .22, coat=.8)
        s.l1 = torus(n + 'Lip', .085, .042, lip, h, (0, -.335, -.12), (78, 0, 0), (1.5, .5, 1)); prim(n + 'Mo', 'ball', (.1, .03, .04), (0, -.32, -.12), dk, h)
        for q in (-1, 1): prim(f'{n}E{q}', 'ball', .105, (q * .15, -.24, .12), mat('EyeW', '#ffffff', .15, coat=1), h); prim(f'{n}P{q}', 'ball', .05, (q * .155, -.315, .125), dk, h); torus(f'{n}G{q}', .16, .012, fi, h, (q * .285, -.03, -.16), (0, 90, 0), (1.3, .6, 1), 20, 6)
        g = empty(n + 'Gl', h); shades(g, 0, 0, mat('Lens' + n, lens, .04, coat=1.), .235); g.location = (0, -.365, .13)
        s.ck = empty(n + 'Chain'); chain(s.ck, .37, .35, .17, .036, 26)
    def pose(s, p, beat=0.):
        s.solve(p); u = s.U; hz, cz = s.Rh @ V(0, 0, 1), s.Rc @ V(0, 0, 1); hy, hp, hr = p['head']; Rl = s.Rc @ rot(hy * .8, hp, hr); a0 = s.hip - hz * .2; top = s.ch + cz * .12 + Rl @ V(0, 0, .52); c, d = path([a0, s.ch - cz * .05, top], 34, .8)
        X = np.outer(1 - u, s.Rh @ V(1, 0, 0)) + np.outer(u, Rl @ V(1, 0, 0)); X -= d * (X * d).sum(1)[:, None]; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(d, X)
        k = (0, .03, .1, .25, .45, .62, .78, .9, .97, 1); s.B.update(c, np.interp(u, k, (.03, .12, .21, .29, .325, .32, .3, .22, .11, .01)), np.interp(u, k, (.03, .11, .19, .27, .3, .32, .31, .23, .12, .01)), X, Y)
        frame(s.hd, s.ch + cz * .1 + Rl @ V(0, 0, .16), *Rl.T); i = np.linspace(11, 32, 16).astype(int); r = np.interp(u[i], k, (.03, .11, .19, .27, .3, .32, .31, .23, .12, .01)); v = np.linspace(0, 1, 16); hgt = .2 * np.sin(np.pi * v ** .7) * (1 - .18 * (np.arange(16) % 2)) + .01; a = c[i] + Y[i] * (r - .02)[:, None]; s.D.update(a, a + Y[i] * hgt[:, None] + d[i] * (.05 * v)[:, None])
        w = 20 * math.sin(beat * math.pi); R = s.Rh @ rot(w, 0, 0); frame(s.tl, s.hip + s.Rh @ V(0, .17, -.02), R @ nrm(V(0, 1, .25)), R @ nrm(V(0, -.25, 1)), R @ V(1, 0, 0)); s.l1.scale = (1.5, .5 + .35 * max(0, math.cos(beat * math.tau)), 1)
        frame(s.ck, s.ch + cz * .06, *(s.Rc @ rot(0, 0, 6 * math.sin(beat * math.pi))).T)
class Flop:
    """Fish on its side: slaps the floor ON the beat, jumps between. kind: (length, height, width)."""
    def __init__(s, n, pos, yaw, size, c, belly, fin, seed=0, every=1, H=.45, tall=.23, off=0.):
        s.pos, s.yaw, s.k, s.every, s.H, s.off, s.sd, s.tall = np.asarray(pos, float), yaw, size, every, H, off, seed, tall; sk = mat('S' + c, c, .24, .2, coat=.8, bump=('scale', 24, .02)); be = mat('B' + belly, belly, .3, coat=.6); fi = mat('F' + fin, fin, .35, coat=.4); dk = mat('Dark', '#1a0f0a', .35, coat=.5)
        s.B = Tube(n, 26, 22, [mat2('Fl' + c, c, belly, .75, ((0, .1), (.3, .15), (.7, .13), (.88, 0)), .24, .8, 24)]); s.D = Sheet(n + 'D', 12, fi); s.A = Sheet(n + 'A', 8, fi); s.t = plate(n + 'T', [(q * size, w * size) for q, w in [(-.04, .04), (.12, .15), (.3, .27), (.22, .06), (.2, 0), (.22, -.06), (.3, -.27), (.12, -.15), (-.04, -.04)]], .008, .008, fi, None, True)
        s.h = empty(n + 'H'); s.h.scale = (size,) * 3
        for q in (-1, 1): prim(f'{n}E{q}', 'ball', .052, (0, tall * .22, q * .068), mat('EyeW', '#ffffff', .15, coat=1), s.h, seg=16); prim(f'{n}P{q}', 'ball', .029, (-.005, tall * .22, q * .1), dk, s.h, seg=12)
        s.m = torus(n + 'M', .045, .02, fi, s.h, (-.17, -.02, 0), (0, 90, 0), n=18, k=8); s.pf = [plate(f'{n}Pf{q}', [(0, .03), (.16, .1), (.2, 0), (.14, -.07), (0, -.03)], .005, .005, fi, None, True) for q in (0, 1)]
    def pose(s, b):
        b = (b + s.off) / s.every; n = math.floor(b); f = b - n; k = s.k; rnd = lambda i: (math.sin((n + i) * 12.9898 + s.sd * 78.233) * 43758.5453) % 1
        air = min(1, max(0, (f - .1) / .9)); z = s.H * (.75 + .5 * rnd(0)) * 4 * air * (1 - air); hit = math.exp(-f * 9); bend = -1.15 * math.exp(-f * 7) + 1.5 * math.sin(math.pi * air) * math.cos(math.pi * air * 2.0 + math.pi) * .9 - .25 * (air > .85) * (air - .85) / .15 * 4.6
        e = air * air * (3 - 2 * air); wig = lambda i: s.yaw + 38 * (((math.sin((i) * 12.9898 + s.sd * 78.233) * 43758.5453) % 1) - .5) * 2; yaw = wig(n) * (1 - e) + wig(n + 1) * e; side = 180 * (n + e) if s.sd % 3 == 0 else 14 * math.sin(math.pi * air) * (1 if n % 2 else -1)
        u = np.linspace(0, 1, 26); th = (u - .45) * -bend * 1.5; dx = np.cos(th); dz = np.sin(th); x = np.concatenate([[0], np.cumsum((dx[1:] + dx[:-1]) / 2)]) / 25; zc = np.concatenate([[0], np.cumsum((dz[1:] + dz[:-1]) / 2)]) / 25; x -= x.mean(); zc -= zc.mean()
        R = np.array(Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(side), 3, 'X')); q = (0, .03, .12, .32, .6, .85, 1); ry = np.interp(u, q, (.03, .4, .72, 1, .74, .3, .2)) * s.tall; rx = np.interp(u, q, (.03, .4, .74, 1, .7, .26, .12)) * .125
        T = np.stack([np.cos(th), 0 * u, np.sin(th)], 1) @ R.T; Nn = np.stack([-np.sin(th), 0 * u, np.cos(th)], 1) @ R.T; W = np.tile(R @ V(0, 1, 0), (26, 1)); c = np.stack([x, 0 * u, zc], 1) @ R.T * k; low = (c[:, 2] - k * (np.abs(Nn[:, 2]) * rx + np.abs(W[:, 2]) * ry)).min(); c += s.pos + V(0, 0, z + .01 - low)
        s.B.update(c, rx * k, ry * k, Nn, W); i = np.linspace(6, 20, 12).astype(int); v = np.linspace(0, 1, 12); a = c[i] + W[i] * (ry[i] * k * .93)[:, None]; s.D.update(a, a + (W[i] * (.13 * np.sin(np.pi * v ** .6) + .01)[:, None] + T[i] * .06) * k); i = np.linspace(13, 21, 8).astype(int); v = np.linspace(0, 1, 8); a = c[i] - W[i] * (ry[i] * k * .93)[:, None]; s.A.update(a, a - (W[i] * (.09 * np.sin(np.pi * v ** .6) + .01)[:, None] - T[i] * .05) * k)
        frame(s.t, c[-1], T[-1], W[-1], np.cross(T[-1], W[-1])); j = 4; X, Y, Z = T[j], W[j], np.cross(T[j], W[j]); s.h.matrix_world = Matrix.Translation(Vector(c[j])) @ Matrix((X, Y, Z)).transposed().to_4x4() @ Matrix.Scale(k, 4); s.m.scale = (1, 1 + .5 * hit, 1)
        for g, sg in ((0, 1), (1, -1)): fl = .5 + .5 * math.sin(b * math.tau * 2 + g); X = nrm(T[9] * .7 + Nn[9] * sg * (.3 + fl) - W[9] * .3); Zz = nrm(np.cross(X, W[9])); frame(s.pf[g], c[9] + Nn[9] * sg * rx[9] * k * .9 - W[9] * .05 * k, X * k, np.cross(Zz, X) * k, Zz * k)
        s.low = z
