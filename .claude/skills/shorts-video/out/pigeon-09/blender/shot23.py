"""23: Warm as hell, though (T0 32.92). INSIDE the silver bag on the way: hero sits squeezed between a pizza box, a soup cup and fries like in a hot tub, wings over the edges, sweat, bliss on 'warm' (.08); takes a fry and eats it; the bag sways and hops"""
from kit_r3 import *; from clay import _pf
T0 = 32.92; Y, Z = 1.45, .40
def cam(t): u = ease(t / 1.17); aim((-.05 + .09 * u, .0, Z + .42), (.005 + .01 * u, Y, Z + .225 + .012 * u), 116 + 12 * u, None)
def hop(t): return sum(math.exp(-9 * (t - a)) * abs(math.sin(13 * (t - a))) * h for a, h in ((.22, 2.0), (.80, 2.6)) if t > a)
def draw(t):
    h = hop(t); h2 = hop(t - .05); sw = 3.2 * wave(t, .75, .1)
    def walls(F): W_ = 58; quilt(F, Tr(-24, 0, 52), 70, 117, st=1.3); [quilt(F, Tr(30, -30 * q, 52) @ Rz(90 * q), 117, 117, st=1.3) for q in (1, -1)]; quilt(F, Tr(45, 0, 0) @ Ry(-90), 70, 143, st=1.3); F.tube([(-21, -30, 70), (-21, 30, 70)], .7, '#ffb35a', 6, mat='glow', lump=0)
    put('walls', walls, 0, Y, Z, -90)
    def food(F):
        F.M = Tr(-6, -16.5, 1.5 + h2 * .6) @ Rz(16) @ Rx(-9 + sw * .5) @ Ry(-10); pizzabox(F, k=1.0)
        F.M = Tr(-3, 17.5, 2 + h2 * .9) @ Rx(3 + sw * .6); soupcup(F, t, k=1.12); puffs(F, (0, 0, 21), t * 1.2, 5, 1.0, 9, 30)
        F.M = Tr(15.5, 13.5, 2 + h2) @ Rz(-14) @ Rx(6 + sw * .7); friesbox(F, k=.92, skip=(5,) if t > .40 else ())
        F.M = Tr(17, -14, 2.5 + h2 * 1.1) @ Rz(30); [fry(F, (0, 3 * i - 3, .5 * i), (.2 * i, 1, .05), 10, 1.2, i) for i in range(3)]
    put('food', food, 0, Y, Z, -90)
    m = talk(T0 + t)['open']; bl = snap(t, .06, .14); rg = snap(t, .34, .10) * (1 - snap(t, .46, .12)); br = snap(t, .46, .14); ch = snap(t, .68, .08); eat = clamp((t - .62) / .30); dn = snap(t, .88, .14); C = A3((0, 0, 27 + .8 * h)); R = Ry(-52)[:3, :3]; b = wave(t, .9)
    def he(F):
        F.M = Tr(-3, .3 * sw, .4 * h) @ Rx(-.4 * sw); W2B = lambda q: R.T @ (A3(q) * 2 - C); HD = A3((3.5, 0, 34 + .5 * b)); fd = A3((1, -.10 + .55 * rg + .12 * ch, .10 * bl * (1 - rg) - .35 * rg - .02)); hx = HD * 2 - C - R @ A3((24, 0, 47)); hd = aimhead(fd, A3((-.2, .16 * wave(t, .5) - .2 * bl * (1 - rg), 1)))
        beak = HD + unit(fd) * 14.5 + (0, 0, -1); f0 = A3((15, 12, 22)); L_ = 8.0 * (1 - eat) + 2.8; dr = unit((.25, .62, -.95)); f1 = beak + dr * (L_ + .8); hand = A3((7, 20, 27.5 + .6 * b)) * (1 - max(rg, br)) + (f0 * (1 - br) + f1 * br) * max(rg, br); hand = hand * (1 - dn) + A3((9, 19, 28)) * dn
        o = armhero(F, tips=(W2B(hand), W2B((3, -24, 37 + .8 * b))), poles=(tuple(R.T @ A3((-.1, 1, -.8))), tuple(R.T @ A3((.6, 1, .8)))), backs=(tuple(R.T @ A3((-.1, 1, -.75))), tuple(R.T @ A3((-.1, 1, -.8)))), spread=(.55, .6), pitch=-52, z=C[2] - 40, feet=((22, 13, 5 + 1.5 * wave(t, 1.7)), (22, -13, 5 + 1.5 * wave(t, 1.3))), head=hd, hx=(hx[0], hx[2]), lid=max(.46 + .36 * bl * (1 - br) - .50 * rg, .92 * ch), open=max(.8 * m, .28 * ch * max(0, wave(t, 5))), st=.042, puff=1.08, tie=0)
        tie_at(F, face_m(HD + (10.5, 0, -10.2), (1, 0, .30)) @ Sc(.55))
        H = o['head']; f = _pf()
        for i, (y, z, d) in enumerate(((.42, .92, 0), (-.30, .98, .4), (-.62, .74, .7), (.10, 1.02, .85), (.70, .55, .2), (-.78, .30, .55))):       # sweat beads run down
            u = (t * .55 + d) % 1; q = f_on(f, (.75 - .1 * abs(y), y, z - .75 * u ** 2)); F.blob(q, (.05, .055, .085 + .05 * u), '#d8f0ff', 2, 0, H, mat='wet')
        if br > 0 and eat < 1: q = o['tips'][0]; q = ap(o['body'], q); q = q * (1 - br) + (beak + dr * L_) * br; fry(F, q + dr * 1.5 * br, unit(beak + (-1.5, 0, 0) - q), L_ + 1.5, 1.25, 2)
        for i in range(9):
            r = np.random.RandomState(20 + i); a = t - .70 - .045 * i - .03 * r.rand()
            if a > 0: q = beak + (1 + 9 * a * r.rand(), 9 * a * r.uniform(-1, 1), -1.5 + 8 * a - 190 * a * a); q[2] > 1 and F.blob(q, (r.uniform(.3, .6),) * 3, '#ffc02e', 1, .12, seed=i)
    put('hero', he, 0, Y, Z, -90)
def f_on(f, p):
    """point p (head units) pulled onto the skin"""
    p = np.array([p], f32)
    for _ in range(5): p = (p - f(p)[:, None] * unit(grad(f, p, .02)[0])).astype(f32)
    return p[0]
if __name__ == '__main__': import world as W; W.run(23, draw, cam, sun=(2.3, 42, -10), expo=.1)
