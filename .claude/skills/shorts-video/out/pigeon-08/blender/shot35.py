"""35: "Nobody ever said that to me." (T0 54.33) Hero's face huge, receiver held to his cheek: beak shakes, eyes fill, he leans on the receiver; the halo sinks and for the first time sits STRAIGHT on 'me' (1.37)"""
from kit_r5 import *
T0 = 54.3333; HERO = (0, 2.2, DTOP)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_()
    str_ = ease((t - 1.16) / .34); lean_ = ease((t - .95) / .5); q = .035 * wave(t, 9.3) * (1 - .6 * str_) * ss(.1, .5, t); sw = snap(t, .36, .12)
    hd = (-6 + 5 * sw + 3 * lean_, 5 - 7 * snap(t, .80, .14) + .8 * wave(t, 8.1) * (1 - str_), 9 * lean_)
    op = max(0, .62 * talk(T0 + t)['open'] + q + .02 * (1 - str_))
    def h(F):
        o = hero(F, .5, pitch=-2, head=hd, hx=(0, 1.2 * wave(t, .5)), lid=clamp(.40 - .20 * snap(t, .36, .14) + .75 * blink(t, 1.02) + .10 * str_), gaze=(0, .25 * snap(t, .8)), open=op, st=.045, puff=1.0 + .03 * wave(t, .6))
        H = o["head"]; halo(F, H, 40 * (1 - str_), 15 * (1 - str_) - hd[2] * str_, -9 * (1 - str_) - hd[1] * str_, 1.62 - .06 * str_ + .10 * math.sin(math.pi * str_))      # straight = level in the WORLD
        for s in (1, -1):                                                  # eyes swim: a wet edge on the lower lid that swells, then ONE tear on his left side
            w = ss(.15, 1.1, t); F.tube([ap(H, (.50 + .355 * math.cos(b) * .62, s * (.60 + .30 * math.cos(b * .9)) , .16 - .25 - .012 * math.cos(3 * b))) if 0 else ap(H, A3((.50, s * .60, .16)) + .352 * unit((.62 + .55 * a, s * (.80 - .55 * a), -.52 + .20 * a * a))) for a in (-.9, -.45, 0, .45, .9)], (.05, .30 * w, .42 * w + .02, .30 * w, .05), '#d4efff', 7, lump=0, mat='wet')
        u = clamp((t - .86) / .85); k = ss(.8, 1.05, t)
        if k > 0: p = ap(H, (.74 - .10 * u, .74 + .03 * u, -.10 - .62 * u ** 1.4)); F.blob(p, (.6 * k, .6 * k, .95 * k), '#9fdcff', 2, 0, mat='wet')
        e, m = A3(ap(H, (.10, -1.20, .15))), A3(ap(H, (1.05, -1.02, -1.25)));  y = unit(e - m); z = -unit(A3((0, 1, 0)) - y * y[1]); receiver(F, frame_(np.cross(y, z), y, z, (e + m) / 2 + z * 2.2) @ Sc(1.0), '#23242e')
    put('hero', h, *HERO, -112)
    for i, (x, z, r) in enumerate(((-1.75, 3.0, 42), (-.95, 3.45, 27))): put('moon%d' % i, lambda F: moon(F, (0, 0, 0), r), x, 9, z, -80)
    put('cow', lambda F: cow(F, np.eye(4), t, turn=20, legs=12), 1.9 - .06 * t, 9.5, 2.5 + .04 * wave(t, .4), -165 + 8 * t)
def cam(t): k = ease(t / 1.83); aim((.02 - .02 * k, 1.36 + .05 * k, DTOP + .40), (-.062, 2.1, DTOP + .425 + .012 * k), 88 + 5 * k, .70, 5)
if __name__ == '__main__': import world as W; W.run(35, draw, cam, place='cloud')
