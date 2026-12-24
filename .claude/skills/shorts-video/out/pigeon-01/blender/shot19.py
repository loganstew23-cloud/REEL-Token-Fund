"""...and the whole man fell apart."""
import world as W; from world import *; from kit_q6 import *
X, Y, H = 0, 3.3, 1.85; BU = .98                                                               # BU: the coat bursts
#   n, x, y, z at the burst, velocity x z, late flap phase
FLY = [(0, .0, -.02, .10, -.15, .5), (1, .1, .05, .15, .75, .9), (2, -.1, .05, .15, -.8, .8), (3, -.1, -.05, .45, -.95, 1.6), (4, .1, .06, .45, .9, 1.7), (5, .0, -.03, .7, .35, 2.4), (6, -.05, .08, .8, -.5, 2.5), (7, .05, -.12, 1.0, .75, 2.0), (8, -.1, .1, 1.05, -.35, 1.9), (9, .12, .12, .6, .15, 3.1)]
def whole(t):
    """the man, shaking; his top half slides off sideways along a cut at the belly"""
    k = ease((t - .22) / .7); sh = (.8 + 1.1 * ease(t / .8)) * math.sin(2 * math.pi * 11 * t); F = W.Fig('tall19')
    folk(F, 0, 0, 'tall', dict(lean=2 + .8 * sh, head=6 * math.sin(2 * math.pi * 5 * t) - 12 * k, bob=0, wob=2.4 + 1.6 * k, ph=t * 34, armF=26 + 30 * k + 9 * wave(t, 5), elbF=-20 - 20 * wave(t, 4), armB=-24 - 36 * k + 9 * wave(t, 5, .5), elbB=-25, **foot('F', 5, 0, 0), **foot('B', -6, 0, 0)), 'real')
    m = chain(T(15 * k, -2 * k), T(8, -36), Rot(17 * k), T(-8, 36)); lo = W.Fig('tall19b')
    T1, C1 = [], []
    for j, a in enumerate(F.t):
        up = a[..., 1].mean(1) < -36 + 2.5 * np.sin(a[..., 0].mean(1) * .9)
        b = a[up].copy(); b[..., :2] = b[..., :2] @ m[:2, :2].T + m[:2, 2]; c = F.c[j]
        if len(b): T1.append(b); C1.append(c[up])
        dn = ~up & ~((c.max(1) < .32) & (a[..., 1].min(1) < -33))                               # no dark thigh spikes above the cut
        if dn.any(): lo.t.append(a[dn]); lo.c.append(c[dn])
    F.t, F.c = T1, C1; lo.build('tall19b', (X, Y - .24, 0), H, 0)                                  # the lower half a step nearer, so heads can come up between the halves
    F.build('tall19', (X, Y, 0), H, 0)
    if k > .02:                                                                                 # birds look out of the cut
        for q, (n, x, fl, a) in enumerate(((3, -.13, 1, .3), (0, .07, 0, .48), (5, -.02, 0, .64))):
            e = snap(t, a, .12); cous(n, X + x + .06 * k, Y - .30 - .03 * q, -.02 + .44 * e + .02 * wave(t, 7, q * .3), key='h', only='head', flip=bool(fl), head=8 * wave(t, 4, q * .4), lid=.05, gaze=(wave(t, 3, q * .3), 0))
def draw(t):
    u = t - BU
    if u < 0:
        whole(t)
        for n, (a, vx, vz) in enumerate(((.05, -.9, 1.5), (.3, .8, 1.9), (.62, -.7, 2.1))):       # gold buttons shoot off
            v = t - a
            if 0 < v < .7: F = W.Fig(f'btn{n}'); F.draw(M('q6btn', [(3 * math.cos(j * .785), 3 * math.sin(j * .785)) for j in range(8)], '#ffc93c', puff=1.2), Rot(700 * v)); F.build(f'btn{n}', (X + .1 + vx * v, Y - .4 - .5 * v, 1.0 - .22 * n + vz * v - 3.2 * v * v), 1.6, 40 * n)
        feathers(t, 9, (X, Y - .25), (1.0, 1.5), v=.5, seed=8, key='fa')
    else:
        d = 1 - math.exp(-4.2 * u); fall = 1.1 * u * u
        coat_back(X + .02, Y + .2, -.35 * ease(u / .8), H * (1 + .1 * pop(u, 0, .08, .05, .3)), w=1.05 + .4 * d, sway=5 * wave(u, 1.2), key='cb19')
        coat_front(X, Y - .02 + .16, -.35 * ease(u / .8), H, open=.35 + .65 * snap(u, 0, .1), w=1.05 + .4 * d, sway=5 * wave(u, 1.2), arms=(40 + 55 * d + 8 * wave(u, 3), 40 + 55 * d - 8 * wave(u, 3)), bend=(20, 20), key='cf19')
        for n, x, y, z, vx, vz in FLY:
            q = max(.0, z + vz * .32 * d - .5 * u * u * (n < 3)); px = X + x + vx * .62 * d + .12 * vx * u
            cous(n, px, Y + y - .22, q, key='f', flip=vx < 0, flap=55 + 62 * wave(t, 6.5, n * .27), far=60 + 58 * wave(t, 6.5, n * .27 + .12), lid=.05, gaze=(wave(t, 3, n * .3), wave(t, 2.2, n * .2)), head=-12 + 16 * wave(t, 5, n * .35), tilt=(-26 if vx > 0 else 26) * min(1, z + .2) + 10 * wave(t, 2, n * .3), puff=1.05)
        kevin(X - .02 + .1 * d, Y - .34, 1.02 + .22 * d - .35 * u * u, key='kv19', hatoff=True, flap=60 + 60 * wave(t, 8), far=60 + 60 * wave(t, 8, .1), lid=.05, gaze=(-.2, -1), head=-22 + 8 * wave(t, 6), tilt=-8 + 10 * wave(t, 2.6))
        for n, (vx, vz, r) in enumerate(((-.7, 1.5, 300), (.62, 1.3, -260), (.1, 1.9, 420), (-.35, 2.2, -350), (.85, 2.1, 380))):
            z = .9 + vz * u - 2.9 * u * u; bread(X + vx * (.15 + d * .62), Y - .42 - .04 * n, max(.055, z), r * u + 40 * n if z > .055 else 4 * n, n, key='lb')
        feathers(t, 34, (X, Y - .3), (1.7, 1.9), v=.4, seed=3, key='fb', burst=BU, size=1.15)
        hat(X - .06 - .5 * d, Y - .52, 1.52 + 1.5 * u - 1.3 * u * u, -260 * u, .5)
_draw = draw
def draw(t):
    if t == 0: _draw(BU + .02); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('cb19', 'cf19', 'cz', 'kv19', 'lb', 'fb', 'hat'))]       # freeze the depths of the burst figures the same way in every process
    _draw(t)
def cam(t): aim((-.32 + .04 * t, -.35 + .05 * t, .85), (X, Y, .78), 76, 3.6, 6)
if __name__ == '__main__': W.run(19, draw, cam, place='alley')
