"""03: So I got my ass in. (T0 5.08, 1.58 s)  Hero hops off the shut half and flops on his back beside unc; unc jumps, satin bounces"""
from kit_r1 import *
T0 = 5.08; UP, DN = .26, .70
def cam(t): k = t / 1.58; aim((.74 - .05 * k, .74 + .04 * k, 1.86), (.24 + .05 * k, 2.12, 1.13), 56 + 5 * k, 1.6, 5)
def boing(t, a=1, f=3.2, d=5): return 0 if t < 0 else a * math.exp(-d * t) * math.sin(2 * math.pi * f * t)
def draw(t):
    m = talk(T0 + t)['open']; mourners(t + 5, 4.5, x0=-2.15, dx=.66); mourners(t + 6.3, 5.7, seed=2, who=('niece', 'cousin', 'deacon'), x0=-2.9, dx=.8)
    u = clamp((t - UP) / (DN - UP)); b = boing(t - DN, 1); s = ease((t - .45) / .3)      # unc makes room as the bird lands
    box(dip=5 * max(0, b) + 2 * s); hd = -44 * ease((t - DN + .10) / .16)
    unc(t, at=(0, 2.2 + US * ease((t - DN + .13) / .12), .055 * abs(boing(t - DN, 1, 1.9, 6)), 0), st=.25, head=(hd - 12 * b, 5 * b, 8 * b), hip=(0, 0, 63 + .5 * wave(t + 5.08, .3)))
    def g(F):
        cr = ease(t / .12) * (1 - ease((t - UP + .06) / .08)) + 0
        if u <= 0:                                                         # look, squat, wings back
            hero(F, .56, z=-9 * cr, pitch=6 + 10 * cr, open=m, st=.045, wings=(-20 - 50 * cr, -20 - 50 * cr), head=(20 - 20 * snap(t, .1), 8 * cr - 4, 0), feet=((-2, 7, 0), (6, -7, 0)), lid=.36)
        feathers(F, t - DN, (30, -24, 100), 11, 3)
    if u <= 0: put('hero', g, *bp(-9, -16, 101), -20)
    else:
        def f(F):
            v = u * u * .35 + u * .65; x, y, z, r = SPOT; a = 63 * ease(u * 1.1) + 300 * 0; h = 36 * 4 * u * (1 - u) * .8 + (1 - u) * 28 - 7 * max(0, b); x0 = -9 + (x + 9) * v; y0 = -16 + (y + 16) * u
            land = clamp((t - DN) / .1); w = 34 * (1 - land) * abs(wave(t, 5)) + land * (10 - 40 * ease((t - DN - .1) / .3) + 26 * b); wig = 5 * wave(t, 3.4) * ease((t - .98) / .1) * (1 - ease((t - 1.36) / .15))
            M = Tr(x0, y0, z + h) @ Rz(-20 - 160 * ease(u * 1.1) + wig) @ Ry(-a); F.M = M
            kick = (1 - ease((t - DN) / .5)) * u; hero(F, .56, open=m, st=.045, wings=(w, w * (1 - land) - 80 * land), pitch=-6 * b, head=(-26 * snap(t, 1.0) + 26 * snap(t, 1.32) - 20 * snap(t, 1.36), 4 + 10 * b - 5 * m, 0), hx=(0, 1.5 * m), feet=((10 + 10 * kick, 8, 6 + 9 * kick * wave(t, 4)), (12 + 8 * kick, -8, 6 - 9 * kick * wave(t, 4))), lid=.36 - .3 * (u < 1) + .55 * ease((t - 1.0) / .1) * (1 - ease((t - 1.34) / .1)))
            F.M = np.eye(4); feathers(F, t - DN, (30, -24, 100), 11, 3)
        put('hero', f, *BOX)
if __name__ == '__main__': W.run(3, draw, cam)
