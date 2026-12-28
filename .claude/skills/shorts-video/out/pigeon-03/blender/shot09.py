"""09 Dog took a shit (.1-.9) on the grass (.9-1.6). Man said (2.0-2.5) GOOD BOY (2.74-3.4)"""
import world as W; from world import *; from kit_r2 import *; T0 = 17.08
def words(t):
    """mouth of 'Good boy': oo, shut on d-b, oy opening then spreading, shut"""
    g = ease((t - 2.72) / .08) * (1 - ease((t - 2.92) / .08)); o = ease((t - 3.05) / .08) * (1 - ease((t - 3.30) / .14)); y = ease((t - 3.18) / .14)
    return dict(open=.34 * g + .62 * o * (1 - .45 * y), round=.95 * g + .85 * o * (1 - y), smile=.78 * (1 - max(g, o * (1 - y))) + .35 * ease((t - 3.2) / .2))
def lerpose(a, b, u):
    r = {k: (a[k] + (b[k] - a[k]) * u if k != 'feet' else [[p + (q - p) * u for p, q in zip(f, g)] for f, g in zip(a[k], b[k])]) for k in a}; return r
def draw(t):
    up = ease((t - .82) / .3); st = .46 * ease((t - .86) / .75); q = math.radians(-58); strain = (1 - up) * (.6 + .4 * wave(t, 2.6))
    p = lerpose(dogpose('shiba', 'squat'), dogpose('shiba', 'walk', st / (dstride('shiba') / 100)) if st < .459 else dogpose('shiba'), up)
    x, y = -.17, 1.98; hy = 14 - 6 * snap(t, 2.0, .2) - 4 * snap(t, 2.9)
    put('shiba', lambda F: dog(F, 'shiba', p, wag=(.15 * wave(t, 5) * (1 - up) + up * (.3 + .7 * snap(t, 2.75, .2)) * wave(t, 2.8)), head=(-26 + 8 * up - 4 * wave(t, .4), 2 + hy * .3 - 5 * strain, 9 * snap(t, 1.0) * (1 - snap(t, 1.9))), open=.0 + .45 * snap(t, 2.8, .2), tongue=.0 + .8 * snap(t, 2.8, .2), lid=.12 + .34 * strain + .8 * blink(t, 1.45, 2.45), ear=.2 - .7 * strain + .3 * up, gaze=(-.1, .1), st=.22, dz=.5 * wave(t, 9) * (1 - up)), x + st * math.cos(q), y + st * math.sin(q), 0, -58)
    if t > .80: k = ease((t - .80) / .14); put('swirl', lambda F: poop(F, (0, 0, 0), 1.0 * k + .12 * math.sin(math.pi * clamp((t - .9) / .25))), -.36, 2.15, 0, 0)
    e = ease((t - 1.35) / .75); b = wave(t, .9)
    if t > 1.2:
        lean = 12 + 34 * e + 1.5 * b; hp = (-9 * e, 0, 60 - 13 * e); op = 1 + .10 * wave(t, 1.1) + .10 * snap(t, 2.75, .2)
        put('poopman', lambda F: person(F, 'poopman', hip=hp, lean=lean, feet=((4, 13, 0, 0), (-3, -13, 0, 0)), hands=((44, 48 * op, 74 + 4 * b), (44, -48 * op, 78 - 4 * b)), palm=((.5, -.6, .62), (.5, .6, .62)), grip=(.15, .15), head=(5 * wave(t, .5), 6 + 3 * e + 5 * (snap(t, 2.74, .1) - snap(t, 2.95, .1) + snap(t, 3.05, .1) - snap(t, 3.3, .2)), 7 * snap(t, 2.0, .3) - 10 * snap(t, 3.0, .25)), brow=.1, lid=.08 + .9 * blink(t, 2.3), gaze=(0, -.2), st=.2, **words(t)), .20 + .75 * (1 - e), 2.50 + .25 * (1 - e), 0, -92)
    sniffers(t, -1.15, 5.8, 120); fluffy(t, 3.4, 8.6, 178, v=1.3, k=.7); man_bench(t, 1.95, 7.6, -112); lady(t, -1.9, 8.2, -30); spotty(t, .35, 7.0, 190)
def cam(t):
    k = ease((t - 1.25) / .9); aim((.04, -.32, .80 + .08 * k), (-.06 + .10 * k, 1.95, .33 + .36 * k), 84 - 18 * k + 1.0 * t, 2.2, 5.6)
if __name__ == '__main__': W.run(9, draw, cam)
