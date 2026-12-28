"""16: So dogs got staff"""
import world as W; from world import *; from kit_r4 import *
T0 = 39.25
def draw(t):
    b = wave(t, 1.1); d = snap(t, .64)
    put('hero', lambda F: pigeon(F, .5, pitch=-3 + b, head=(100 - 26 * snap(t, .28) - 92 * d, 1 - 4 * talk(T0 + t)['open'] - 3 * d, 3 * b + 9 * snap(t, .28) - 9 * d), hx=(0, .6 * b + 2 * d), lid=.36 - .32 * d + .9 * blink(t, .45, 1.35), **talk(T0 + t)), .10, .56, 0, -72)
    boss(t, .15, 7.5, 4, v=.38, st=.4, head=(-50 + 15 * wave(t, .3), 0, 6)); ball_pair(t, 1.40, 4.9, 118, p0=.5)
    butler(t, -.98, 4.7, -30)
def butler(t, x, y, yaw):
    def f(F):
        p = person(F, 'poopman', lean=24 + 4 * wave(t, .8), feet=((4, 10, 0, 0), (-3, -10, 0, 0)), hands=((36, 14, 84 + 1.5 * wave(t, .8)), None), palm=((0, 0, -1), None), grip=(.95, .4), head=(-8, 14, 0), smile=.7, st=.4); bag(F, (36, 14, 80 + 1.5 * wave(t, .8)))
    put('poopman', f, x, y, 0, yaw)
    sitter(t, 'shiba', x + .72, y - .28, 172, head=(-16, -14, 0), collar='#ffcf3a')
def cam(t): k = t / 1.7; aim((.0, -.42 + .05 * k, .61), (.045, .72, .50), 63, .97, 6.5)
if __name__ == '__main__': W.run(16, draw, cam)
