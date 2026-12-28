"""15: That's the boss. Don't look at him."""
import world as W; from world import *; from kit_r4 import *
T0 = 37.25
def draw(t):
    a = ease((t - .15) / .75); d = snap(t, 1.08)
    boss(t, -.10, 1.34, -84, lift=6, tongue=1 - .9 * ease((t - .7) / .3), st=.2, sst=.36, head=(-78 + 80 * a, 6 - 6 * a + 1.5 * wave(t, .8), 5 * wave(t, .35)), open=(.04 + .05 * (1 + wave(t, 2.2))) * (1 - a) , lid=.28 * ease((t - 1.0) / .5) + .75 * blink(t, .5), gaze=(0, -.1), p_head=(12 * wave(t, .3), 8, 0))
    put('rail', lambda F: fence(F, 300), -.12, .80, 0, 90)
    b = wave(t, 1.1)
    put('hero', lambda F: pigeon(F, .5, pitch=-2 + b + 6 * d, head=(-12 + 14 * snap(t, .32) + 84 * d, 2 + 17 * d - 4 * talk(T0 + t)['open'], 3 * b), hx=(-1, -5 * d + .6 * b), lid=.36 - .2 * a + .25 * d + .9 * blink(t, .9), feet=((-3, 1.5, 0), (5, -1.5, 0)), **talk(T0 + t)), .272 - .045 * d, .84, .445, 172)
    sniffers(t, -.95, 5.6, 40); ball_pair(t, 1.35, 6.6, 200); sitter(t, 'bulldog', .62, 4.6, -40)
def cam(t): k = t / 2; aim((.0, -.36 + .07 * k, .90), (.0, 1.34, .70 + .01 * k), 114 + 9 * k, 1.5, 9)
if __name__ == '__main__': W.run(15, draw, cam)
