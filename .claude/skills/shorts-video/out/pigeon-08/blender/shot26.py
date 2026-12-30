"""26: now it's cows up here (T0 37.92, 1.67 s). A whole cow sails low over the desk, hero ducks under its belly on 'cows' (.60), it bends its head and looks at him; others tumble behind, one eats a bit of cloud"""
from kit_r4 import *
T0 = 37.92
def cam(t): k = t / 1.67; aim((-.10 + .10 * k, .05 + .10 * k, 1.30), (.02, 2.3, 1.46 + .02 * k), 53, 2.0, 11)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(0, 2.2); moons(t, -1.3, 11, 6.1, 62, 1.35, -.55)
    x = 1.42 - .93 * t; lk = ease((t - .75) / .35)
    fcow(t, 'cowA', x, 2.62, 1.64 + .03 * wave(t, .5), 184, .74, pitch=-6 + 6 * t, roll=4 * wave(t, .4), turn=22 + 50 * lk, nod=6 + 44 * lk, lid=.3 - .1 * lk, legs=20)
    fcow(t, 'cowB', 1.0 - .2 * t, 5.8, 3.55 + .1 * t, 150, .8, pitch=20 + 26 * t, roll=165 + 20 * t, p=1.3, turn=20, lid=.2)
    bite = .5 + .5 * wave(t, 1.3); fcow(t, 'cowC', -1.12 + .12 * t, 5.2, 2.75 + .1 * t, -28, .8, pitch=-14 - 8 * t, roll=-14, p=.6, turn=-22, nod=-6 + 7 * bite, f=lambda F, H: chunk(F, ap(H, (56, 0, -16)), 27 - 6 * t, 3))
    fcow(t, 'cowD', 1.5 - .1 * t, 9.5, 3.0 + .2 * t, 60 + 30 * t, .9, pitch=40 * t, roll=30, p=2)
    fcow(t, 'cowE', -1.6 + .1 * t, 12, 3.3 + .2 * t, 200 - 30 * t, .9, pitch=-50 * t, roll=70, p=3)
    d = snap(t, .50, .12) * (1 - .55 * snap(t, 1.12, .14)); h = dict(pitch=-3 + 10 * d, z=-9 * d, head=(18 - 38 * snap(t, .14) + 30 * snap(t, .5) - 62 * snap(t, .85) + 50 * snap(t, 1.28), 3 + 10 * d - 34 * snap(t, .85) * (1 - snap(t, 1.28)), 0), hx=(5 * d, -21 * d), puff=1 + .1 * d, lid=.36 - .22 * d + .8 * blink(t, 1.42), wings=None, gaze=(0, 0))
    put('hero', lambda F: hero8(F, .54, y=10 * wave(t, .5), roll=14 + 5 * wave(t, 1.1) + 8 * d, st=.045, **h, **talk(T0 + t)), -.10, 2.05, DTOP, -84)
if __name__ == '__main__': import world as W; W.run(26, draw, cam)
