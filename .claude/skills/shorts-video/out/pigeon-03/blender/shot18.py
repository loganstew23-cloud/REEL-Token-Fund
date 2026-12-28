"""18: I want one"""
import world as W; from world import *; from kit_r4 import *
T0 = 44.25
def draw(t):
    b = wave(t, 1.1); d = snap(t, .06)
    put('hero', lambda F: pigeon(F, .5, pitch=-3 + b, head=(-62 + 60 * d, 3 - 5 * d - 3 * talk(T0 + t)['open'], 2 * b), hx=(1.5 * ease(t / .9), .5 * b), lid=.36 - .34 * snap(t, .16) + .7 * blink(t, .1), st=.045, **talk(T0 + t)), .0, .78, 0, -84)
    boss(t, -.75, 5.2, 8, v=.6, st=.42, head=(-40, 0, 0)); ball_pair(t, .95, 4.4, 160, p0=.4); sitter(t, 'shiba', .30, 6.3, 230)
def cam(t): k = t / .92; aim((-.02, -.30 + .06 * k, .54), (.0, .78, .415 + .005 * k), 114 + 6 * k, .97, 7)
if __name__ == '__main__': W.run(18, draw, cam)
