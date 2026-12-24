"""...and the whole man fell apart."""
import world as W; from world import *; from kit_q6 import *; import kit_q5 as K5
X, Y, H = 0, 3.3, 2.0; BU = .98                                                               # BU: the coat bursts
#   n, x, y, z at the burst, velocity x z, late flap phase
FLY = [(0, .0, -.02, .10, -.15, .5), (1, .1, .05, .15, .75, .9), (2, -.1, .05, .15, -.8, .8), (3, -.1, -.05, .45, -.95, 1.6), (4, .1, .06, .45, .9, 1.7), (5, .0, -.03, .7, .35, 2.4), (6, -.05, .08, .62, -.6, 1.9), (7, .05, -.12, 1.0, .75, 2.0), (8, -.1, .1, 1.05, -.35, 1.9), (9, -.02, .12, .6, -.1, 2.9)]
GOLD = '#ffc93a'; POPS = (.62, -1, .28, .04); ZF = {}                                           # when each gold button goes (the second one went in shot 18)
def disc(r, n=10): return [(r * math.cos(j * 2 * math.pi / n), r * math.sin(j * 2 * math.pi / n)) for j in range(n)]
def button(F, m):
    F.draw(M('bt1', disc(2.1), lambda a, b: mix('#ffe07a', '#c98512', min(1, max(0, (b + 2) / 4))), puff=.9, rings=2), m); F.draw(M('bt2', disc(1.35), '#e8a51f', puff=.1), m, decal=True)
def whole(t):
    """the fat man of shots 16-18, shaking; his top half slides off sideways along a cut at the belly"""
    k = ease((t - .22) / .7); sh = (.8 + 1.1 * ease(t / .8)) * math.sin(2 * math.pi * 11 * t); fl = round(min(1, .62 + .38 * k), 1)
    def inner(F, b, sx):                                                                         # the eye in the gap, as at the end of shot 18
        E = chain(b, T(3.9, -19.5), S(1 / sx, 1)); [F.draw(M(n, disc(r), c, puff=q), E @ T(a, 0)) for n, r, c, q, a in (('ey0', 3.1, '#e9d3cc', .5, 0), ('ey1', 2.5, '#ff8a1f', .4, 0), ('ey2', 1.2, '#120d18', .1, .5 + .8 * wave(t, 3)))]
    def over(F, b, sx):
        for n in range(4): y = -27.4 + 7.2 * n; off = t >= POPS[n]; m = chain(b, T([2.0, 3.2, 3.7, 3.6][n] * (1 - .55 * fl), y), S(1 / sx, 1)); F.draw(M('strap', [(-1.4, -1.0), (6.6, -.8), (7.4, 0), (6.6, .8), (-1.4, 1.0)], '#2b2140', puff=.5), m @ S(.02 if off else 1)); button(F, m @ S(.02 if off else 1.15))
    F, _ = K5._fig('tall19', False, K5.FAT + .8 * wave(t, 5), 8, None, None, None, None, fl, inner, over, dict(lean=2 + .8 * sh, head=6 * math.sin(2 * math.pi * 5 * t) - 12 * k, bob=2, wob=1.6 + 1.6 * k, ph=t * 34, armF=-38 + 26 * k + 9 * wave(t, 5), elbF=-20 - 20 * wave(t, 4), armB=-14 - 46 * k + 9 * wave(t, 5, .5), elbB=-25, **foot('F', 6, 0, 2), **foot('B', -7, 0, 2)))
    m = chain(T(8 * k, -3 * k), T(8, -40), Rot(12 * k), T(-8, 40)); lo = W.Fig('tall19b'); T1, C1 = [], []
    for j, a in enumerate(F.t):
        c = F.c[j]; up = a[..., 1].mean(1) < -40 + 2 * np.sin(a[..., 0].mean(1) * .5); b = a[up].copy(); b[..., :2] = b[..., :2] @ m[:2, :2].T + m[:2, 2]
        if len(b): T1.append(b); C1.append(c[up])
        dn = ~up & ~((c.max(1) < .32) & (a[..., 1].min(1) < -36))                               # no dark thigh spikes above the cut
        if dn.any(): lo.t.append(a[dn]); lo.c.append(c[dn])
    if not ZF: g = np.concatenate(T1); h = g[(g[..., 1].mean(1) > -60)]; ZF['z'] = np.percentile(h[..., 2], 99) * H / 100; print('FRONT', ZF)
    F.t, F.c = T1, C1; F.build('tall19', (X, Y, 0), H, 0); lo.build('tall19b', (X, Y, 0), H, 0)
    for q, (n, x, fp, a) in enumerate(((3, -.24, 1, .40), (0, .10, 0, .52), (5, -.06, 0, .68))):           # heads shoot out of the cut
        e = snap(t, a, .1) + .18 * pop(t, a + .02, .08, .02, .12)
        if t > a: g = .25 + .75 * e; sz = COUS[n][1] * g; cous(n, X + x + .05 * k, Y - ZF['z'] + .06 - .03 * q, .70 - .29 * sz + .01 * wave(t, 7, q * .3), key='h', only='head', s=sz, flip=bool(fp), head=8 * wave(t, 4, q * .4), lid=.05, gaze=(wave(t, 3, q * .3), 0))
def draw(t):
    u = t - BU
    if u < 0:
        whole(t)
        for n, (vx, vz, z) in enumerate(((.8, 1.4, 1.50), (0, 0, 0), (-.8, 1.7, 1.22), (.75, 1.8, 1.08))):       # gold buttons shoot off
            v = t - POPS[n]
            if n != 1 and v >= 0: F = W.Fig(f'btn{n}'); button(F, chain(Rot(-700 * v), S(1, .4 + .6 * abs(math.cos(17 * v))))); F.build(f'btn{n}', (X + .1 + vx * v, Y - .62 - .5 * v, z + vz * v - 3.2 * v * v), 2.4)
        for n, (a, vx) in enumerate(((.40, -.5), (.56, .15), (.74, -.2))):                         # loaves tumble out of the cut
            v = t - a
            if v >= 0: z = .80 + .5 * v - 4.6 * v * v; bread(X - .1 + .12 * n + vx * v, Y - .66 - .05 * n, max(.055, z), 330 * v if z > .055 else 4, n, key='lw')
        feathers(t, 9, (X, Y - .25), (1.0, 1.5), v=.5, seed=8, key='fa')
    else:
        d = 1 - math.exp(-4.2 * u); fall = 1.1 * u * u
        coat_back(X + .02, Y + .2, -.35 * ease(u / .8), H * (1 + .1 * pop(u, 0, .08, .05, .3)), w=1.05 + .4 * d, sway=5 * wave(u, 1.2), key='cb19')
        coat_front(X, Y - .02 + .16, -.35 * ease(u / .8), H, open=.35 + .65 * snap(u, 0, .1), w=1.05 + .4 * d, sway=5 * wave(u, 1.2), arms=(40 + 55 * d + 8 * wave(u, 3), 40 + 55 * d - 8 * wave(u, 3)), bend=(20, 20), key='cf19')
        for n, x, y, z, vx, vz in FLY:
            q = max(.0, z + vz * .32 * d - .5 * u * u * (n < 3)); px = X + x + vx * .62 * d + .12 * vx * u
            cous(n, px, Y + y - .22, q, key='f', flip=vx < 0, flap=55 + 62 * wave(t, 6.5, n * .27), far=60 + 58 * wave(t, 6.5, n * .27 + .12), lid=.05, gaze=(wave(t, 3, n * .3), wave(t, 2.2, n * .2)), head=-12 + 16 * wave(t, 5, n * .35), tilt=(-26 if vx > 0 else 26) * min(1, z + .2) + 10 * wave(t, 2, n * .3), puff=1.05)
        kevin(X - .02 + .1 * d, Y - .34, 1.10 + .22 * d - .35 * u * u, key='kv19', hatoff=True, flap=60 + 60 * wave(t, 8), far=60 + 60 * wave(t, 8, .1), lid=.05, gaze=(-.2, -1), head=-22 + 8 * wave(t, 6), tilt=-8 + 10 * wave(t, 2.6))
        for n, (vx, vz, r) in enumerate(((-.7, 1.5, 300), (.62, 1.3, -260), (.1, 1.9, 420), (-.35, 2.2, -350), (.85, 2.1, 380))):
            z = .9 + vz * u - 2.9 * u * u; bread(X + vx * (.15 + d * .62), Y - .42 - .04 * n, max(.055, z), r * u + 40 * n if z > .055 else 4 * n, n, key='lb')
        feathers(t, 34, (X, Y - .3), (1.7, 1.9), v=.4, seed=3, key='fb', burst=BU, size=1.15)
        hat(X - .06 - .5 * d, Y - .52, 1.52 + 1.5 * u - 1.3 * u * u, -260 * u, .5)
_draw = draw
def draw(t):
    if t == 0: K5.big('tall19', X, Y, H, fat=K5.FAT, lumps=8, flap=.6, inner=lambda F, b, sx: [F.draw(M('strap0', disc(3), GOLD, puff=.3), b @ T(3.9, -19.5)) for _ in range(3)], over=lambda F, b, sx: [F.draw(M('strap0', disc(1), GOLD, puff=.3), b @ T(3, -20)) for _ in range(8)]); W.Q.DEPTH.update({('tall19', n): W.Q.DEPTH['tall19', n] + 7 for n in range(*K5.ARM['tall19'])}); _draw(BU + .02); _draw(.9); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('cb19', 'cf19', 'cz', 'kv19', 'lb', 'fb', 'hat', 'tall19', 'btn', 'lw', 'fa'))]       # freeze the depths of the burst figures the same way in every process
    _draw(t)
def cam(t): aim((-.32 + .04 * t, -.35 + .05 * t, .90), (X, Y, .86), 72, 3.6, 6)
if __name__ == '__main__': W.run(19, draw, cam, place='alley')
