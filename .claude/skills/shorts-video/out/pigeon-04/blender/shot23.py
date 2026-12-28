"""23: They carried me out anyway and made me the damn mayor. (T0 45, 2.75)"""
from kit_r4 import *
T0 = 45.0; V_ = .40
def cam(t): k = t / 2.75; aim((.20 - .10 * k, -.95 + .05 * k, 1.40), (.0, 2.4, 1.69 + .02 * k), 84 + 4 * k, 3.45 - .36 * t, 4)
def draw(t):
    m = talk(T0 + t)['open']; y = 2.85 - V_ * t; hat = None if t < 1.95 else 9 * (1 - clamp((t - 1.95) / .29) ** 2); sa = None if t < 1.62 else 70 * (1 - clamp((t - 1.62) / .24) ** 2)
    hit = math.exp(-((t - 2.29) / .06) ** 2); hs = math.exp(-((t - 1.90) / .05) ** 2); aft = snap(t, 2.24, .05)
    hx_, hy_, zc = litter(t, 0, y, -88, [('teen', dict(hat=beanie, wave=1, head=(8 * wave(t, .4), -6, 4))), ('cop', dict(hat=police_cap, head=(-10 + 8 * wave(t, .3), 0, 0))), ('gran', dict(wave=1, head=(10 * wave(t, .5), -8, 0))), ('poopman', dict(wave=1))], V_)
    put('hero', lambda F: sworn_in(F, .5, hat, sa, tip=7 * aft * math.exp(-(t - 2.24) * 5) * wave(t - 2.24, 4), z=-4 * hit - 1.5 * hs, roll=2.2 * wave(t, .8), pitch=-4 + 3 * hit, head=(-22 * snap(t, .10) + 44 * snap(t, .72) - 22 * snap(t, 1.42), 6 - 4 * m + 9 * hit, 6 * snap(t, .72) * (1 - snap(t, 1.42))), hx=(0, -7 * hit), lid=.36 + .55 * hit + .6 * blink(t, .78, 2.6) - .1 * snap(t, 2.45), open=m, st=.05), hx_, hy_, zc, -84)
    stander(t, 'auntie', -1.05, 4.7, -78, hat=church_hat, hands=((14, 30, 142 + 5 * wave(t, 2)), (14, -30, 142 + 5 * wave(t, 2, .4))), palm=((1, 0, 0),) * 2, smile=1)
    c = 7 * abs(wave(t, 1.6)); stander(t, 'sculptor', 1.0, 4.9, -106, p=.6, hands=((28, 3 + c, 100), (28, -3 - c, 100)), palm=((0, -1, 0), (0, 1, 0)), grip=(.1, .1), smile=1)
    stroll(t, 'tourist', .75, 6.6, 200, .8, p=.3)
if __name__ == '__main__': W.run(23, draw, cam, 'hall')
