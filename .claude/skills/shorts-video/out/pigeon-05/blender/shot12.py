"""12: ain't blink at me once. She want me. (T0 24.33). Stare contest, beak to beak, with the fake bird on mother's hat; then he fluffs up and winks"""
from kit_r2 import *
T0 = 24.3333
def cam(t): z = ease((t - 1.6) / .6); k = t / 2.75; aim((.085 + .05 * k + .05 * z, .95, 1.66), (.055 + .09 * z, 2.3, 1.60 + .02 * z), 78 + 6 * k + 22 * z, 1.36, 4)
def draw(t):
    m = talk(T0 + t)['open']; s1 = .6 * abs(wave(t, .9)); fl = snap(t, 1.72, .2); w = ease((t - 2.08) / .09) * (1 - ease((t - 2.46) / .1))
    sitter(t, 'mother', -.26, 2.42, -38, .3, .2, head=(0, 2 + s1, 0), hands=((24, 10, 57), (24, -10, 57)), lid=.5, lean=6); row(2.42)
    lean = 3.4 * snap(t, .32) + 3.6 * snap(t, .95) - 5 * snap(t, 1.62); r = -13 * snap(t, .66) + 13 * snap(t, 1.2) + 15 * snap(t, 1.95)
    def g(F): o = hero(F, .56, pitch=-2 - 5 * fl, puff=1 + .15 * fl + .015 * wave(t, 5) * fl, head=(1 + 62 * snap(t, 1.62) + 0 * m, 3 - 4 * m - 4 * fl, r), hx=(lean, 1.5 * snap(t, 1.62)), lid=.22 + .10 * snap(t, .95) + .12 * wave(t, 9) * (.7 < t < 1.55) * .4 + .06 * fl, st=.045, tuft=.5 * fl, open=m); wink(F, o['head'], 1, w)
    put('hero', g, .385, 2.27, 1.195, 180); put('perch', lambda F: pew(F, 60), .53, 2.01, .185, -90)
    mourners(t + .6, 3.9, seed=2, who=('cousin', 'sister', 'deacon', 'niece'), x0=-.95, dx=.66); mourners(t + 1.4, 5.0, seed=1, who=('niece', 'deacon', 'preacher'), x0=-.8, dx=.8)
if __name__ == '__main__': import world as W; W.run(12, draw, cam)
