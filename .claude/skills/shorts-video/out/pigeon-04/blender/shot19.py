"""19: Biggest dude in there took one look at me (T0 35.75, 1.83)"""
from kit_r4 import *
T0 = 35.75
def cam(t): k = t / 1.83; aim((.12 - .03 * k, -.80 + .04 * k, .36), (.0, 1.35, 1.265 + .03 * k), 61 + 2 * k, 2.35, 5)
def draw(t):
    m = talk(T0 + t)['open']; s = snap(t, 1.36, .13); g = snap(t, 1.60, .16)
    p1 = max(0, 1 - abs(t - .22) / .13) + max(0, 1 - abs(t - .80) / .13); gap = 21 * (1 - ease(min(1, p1)))                                                        # fist into the palm: .22 (biggest), .80
    a, b = A3((41, 3, 92)), A3((41 - .3 * gap, -4 - gap, 92 + .15 * gap)); a2, b2 = A3((37, 17, 100)), A3((37, -17, 100)); L_ = a + (a2 - a) * g; R_ = b + (b2 - b) * g; n = math.sin(math.pi * clamp((t - .30) / .9)) * (1 - s)
    put('tank', lambda F: person(F, 'tank', hip=(-3 * g, 1.0 * wave(t, .5), 62.5 + .4 * wave(t, .8)), lean=5 - 6 * g, twist=-6 * n, feet=((4, 13, 0, 0), (0, -13, 0, 0)), hands=(L_, R_), palm=((g, -1 + g, 0), (g * 1, 1 - g, 0)) if g < .5 else ((1, 0, .1),) * 2, grip=(.15, .95 - .8 * g),
        head=(-16 * snap(t, .12) * (1 - snap(t, .62)) + 17 * snap(t, .62) * (1 - s) + 9 * s, -4 + 30 * s - 5 * g, 5 * snap(t, .62) * (1 - s)), gaze=(.15 * s, -.25 * s), brow=-.9 * (1 - s) + 1.3 * s, lid=.20 * (1 - s) - .32 * s + .7 * blink(t, .62), smile=-.5 - .3 * s, open=.32 * g, round=.5 * g, st=.24), .05, 1.42, 0, -92, .0125)
    put('cell', lambda F: cell(F, 420), 0, 3.0, 0, 90)
    put('hero', lambda F: hero(F, .5, pitch=-3, head=(14 * snap(t, .4) - 8 * snap(t, 1.0) - 6 * snap(t, 1.62), -20 - 9 * snap(t, .4) - 5 * m, 8 * snap(t, 1.0) * (1 - snap(t, 1.62))), lid=.36 + .6 * blink(t, 1.15), open=m, st=.05), -.20, .42, .30, 24)
    bucket(-.19, .42)
if __name__ == '__main__': W.run(19, draw, cam, 'jail')
