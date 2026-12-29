"""37: and I always open with... (T0 67.33) picture of shot 01 run at u = t - 2, so t = 2 IS shot 01 at 0: mourners plop down, hero clears his throat, winks, spreads the wing"""
from world import *; from kit_r6 import *; import shot01 as S
T0 = 67.33; LEN = 2.0
def draw(t):
    u_ = t - LEN; S.crowd(u_); n = 0
    for o in list(bpy.data.objects):                                        # they sit down one after another (feet are hidden by the box)
        if o.name.split('.')[0] in ('sister', 'deacon', 'mother', 'cousin', 'niece', 'preacher', 'sister2'):
            a = .10 + .11 * ((n * 3) % 7); k = ease((t - a) / .30); h = max(0, t - a - .30); o.location.z += .17 * (1 - k) - .022 * math.exp(-9 * h) * math.sin(22 * h) * (h > 0) * (t < 1.9); n += 1
    pk = snap(t, 1.42, .07) * (1 - snap(t, 1.68, .07)); w = .5 * wave(u_, .3)
    box(); unc(u_, st=.22, hip=(0, 0, 63 + w), peek=pk)
    m = talk(T0 + t)['open'] * (1 - ease((t - 1.80) / .15)); b = S.bird(u_, m); y0, p0, r0 = b['head']
    ahem = max(0, 1 - abs(t - .10) / .10) + .8 * max(0, 1 - abs(t - .34) / .09); wink = snap(t, .80, .07) * (1 - snap(t, 1.04, .07)); p = ease((t - 1.08) / .15) * (1 - ease((t - 1.68) / .22)); air = ease((t - 1.62) / .14) * (1 - ease((t - 1.80) / .16))
    b['head'] = (y0 + 5 * snap(t, .56) - 5 * snap(t, 1.10) + 30 * snap(t, 1.10) - 30 * snap(t, 1.64), p0 + 17 * ahem - 7 * air, r0 + 11 * snap(t, .74) * (1 - snap(t, 1.10)))
    b['hx'] = (b['hx'][0] + 1.5 * ahem, b['hx'][1] - 2 * ahem + 1.5 * air); b['pitch'] += 3 * ahem - 5 * p - 3 * air; b['lid'] = .36 + .4 * ahem * (t < .5) - .10 * snap(t, .56) * (1 - snap(t, 1.64)) + .5 * blink(t, .56)
    b['wings'] = (-60 + 66 * p + 5 * wave(t, 3) * p, -60 + 56 * p) if p > .02 else None
    def f(F):
        o = hero(F, .56, **b)
        if wink > .3:                                                       # one eye shut: a lid over the eyeball
            H = o['head'] @ Tr(.50, .60, .16); F.blob((0, 0, .02), (.375, .375, .375 * (.4 + .6 * wink)), '#8493bd', 3, .01, H, mat='skin'); F.tube([(.20, .33, -.06), (.30, .22, -.12), (.36, .04, -.08)], .022, '#2a2730', 6, M=H, mat='horn', lump=0)
    put('hero', f, *bp(*S.HERO), -48)
def cam(t):
    """starts close on his face, pulls back into the picture of shot 01 while the wing opens"""
    k = (t - LEN) / 3.1; c = 1 - ease((t - 1.0) / .75); A, B_ = A3((.27, 2.2, 1.075)), A3((-.02 + .012 * t, 2.14, 1.365)); d = tuple(A + (B_ - A) * c)
    aim((1.02 - .05 * k - .20 * c, .72 + .07 * k, 1.66 - .02 * c), d, 54 + 2.5 * k + 34 * c, 1.75 - .07 * c, 6)
if __name__ == '__main__': import world as W; W.run(37, draw, cam)
