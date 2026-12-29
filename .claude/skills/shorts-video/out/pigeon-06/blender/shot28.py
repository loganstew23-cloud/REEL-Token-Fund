"""28: 900 pages. (T0 55.08, 1.42 s). Pages storm; hero rips them over with his beak; a juror fell asleep against the bench and his beard grows and grows"""
from world import *; from kit_r5 import *
T0 = 55.08; K = .86; SP = 5.2
def beard(F, HM, L_, t):
    """white beard from the chin, L_ cm long, follows the belly down"""
    c = A3(ap(HM, (7.2, 0, -9.0))); n = 9
    for j, (y, r, l) in enumerate(((0, 5.2, 1), (4.6, 3.9, .86), (-4.6, 3.9, .9), (8, 2.8, .62), (-8, 2.8, .66))):
        P = []
        for i in range(n):
            u = i / (n - 1); d = L_ * l * u; P.append(c + [3 * math.sin(1.6 * min(1, d / 30)) + 3.5 * min(1, d / 14), y * (1 + .25 * math.sin(3 * u)) + 1.6 * u * math.sin(2 * u * 6 + 5 * t + j), -d])
        F.tube(P, [r * (1.05 - .8 * (i / (n - 1)) ** 1.6) for i in range(n)], ('#efece4', '#dcd8ce')[j % 2], 7, 1, side=(1, 0, 0), lump=.10, seed=j)
def draw(t):
    court(); m = talk(T0 + t)['open']; fl = [((t * SP + i / 7) % 1) for i in range(7)]; BM = Tr(38, 0, 60.4) @ Sc(K); sw = wave(t, 2.6)
    def hd(i, s): q = (t * 2.6 + .5 * i) % 1; a = math.pi * (q if q < .5 else 1 - q) * 2; return (36, s * 4 + (19 if s < 0 else 13) * math.cos(a) * -s, 78 + 13 * math.sin(a))
    judge(t, f=lambda F, o: lawbook(F, BM, 0, flips=fl), up=.35, lean=10, twist=4 * sw, hands=(hd(0, 1), hd(1, -1)), palm=((0, -.4, -1), (0, .4, -1)), grip=(.2, .2), head=(-8 + 8 * wave(t, 1.3), 13 + 4 * wave(t, 2.6), 3 * sw), brow=.7, lid=.18 + .9 * blink(t, .5, 1.2))
    pk = (t * 2.6 + .30) % 1; dn = max(0, math.sin(2 * math.pi * pk)) ** 1.5; dn *= 1 - snap(t, .82) * (1 - snap(t, 1.16)); side = snap(t, .82) * (1 - snap(t, 1.16))      # bobs like at a bread crust; looks at us on 'pages'
    def h(F):
        o = hero(F, .47, pitch=-3 + 24 * dn, head=(-12 * dn + 74 * side, 34 * dn - 6 * m, 14 * (1 - dn) * wave(t, 2.6) * (1 - side)), hx=(7 * dn, -9 * dn), st=.045, open=max(m, .25 * dn))
        if side < .5: M = o['head'] @ Tr(1.75, 0, -.35); sheet(F, ap(M, (.0, 0, -.2)), -90, 62 - 30 * dn, 0, .72, seed=3)
    put('hero', h, .355, BY + .10, 1.58 + .115 * K, 187)
    def f(F, o): beard(F, o['head'], 5 + 62 * ease(t / 1.35), t)
    stander(t, 'poopman', -.27, BY - .36, -88, st=.24, z=.06, hip=(0, 0, 62), lean=-5, twist=0, head=(-4, 13 + 3 * wave(t, .7), -13 + 2 * wave(t, .7)), lid=1, f=f)
    def g(F):
        for i in range(24):
            u = (t * (.75 + .5 * rnd(i, 1)) + rnd(i, 2)) % 1; a = 6.28 * rnd(i, 3) + 4.5 * u; r = 14 + 52 * u + 14 * rnd(i, 4)
            if rnd(i, 2) + t * (.75 + .5 * rnd(i, 1)) < .25: continue
            x, y, z = r * math.cos(a) * .45 - 26 * u + 4, r * math.sin(a) * .95, 24 + 92 * u + 12 * rnd(i, 5)
            near = ease((z - 16) / 16) * ease((96 - z) / 16) * ease((x + 58) / 16); face = 1 - near * (1 - ease((abs(y) - 17) / 15))      # smaller when it passes his face, so it never jumps or covers him
            sheet(F, (x, y, z), 360 * rnd(i, 6) + 200 * u, 60 * wave(u, 1.5, rnd(i, 7)), 70 * wave(u, 1.2, rnd(i, 8)), .95 * face * min(1, 6 * u, 6 * (1 - u)) + .01, seed=i)
    put('pages', g, 0, BY + .14, 1.58, -90)
def cam(t): k = t / 1.42; aim((-.48 + .16 * k, .22 + .16 * k, 2.02 - .03 * k), (.02, 3.1, 1.80), 67 + 3 * k, 2.8, 5.6)
if __name__ == '__main__': import world as W; W.run(28, draw, cam, fill=(1.6, -32, 26))
