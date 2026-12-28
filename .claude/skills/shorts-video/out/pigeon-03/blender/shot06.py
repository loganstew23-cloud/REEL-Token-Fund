"""06 and he forgot (.2-.6) I exist (.7-1.3)"""
import world as W; from world import *; from kit_r2 import *; T0 = 11.42
def draw(t):
    look = 44 * snap(t, .02, .16) - 88 * snap(t, .42, .2) + 62 * ease((t - .72) / .5)                     # left, right, then the nose follows the butterfly
    go = ease((t - 1.0) / .5); d = .26 * go * go + .06 * go; yaw = -84 + 40 * go; q = math.radians(yaw)
    p = dogpose('fluffy', 'walk', .12 + d / (dstride('fluffy') / 100) + .45 * go) if t > 1.0 else dogpose('fluffy')
    put('fluffy', lambda F: dog(F, 'fluffy', p, wag=wave(t, 2.3), head=(look * (1 - .6 * go), -4 - 8 * snap(t, .72, .3), 7 * snap(t, .42, .2) - 14 * snap(t, .8, .25)), open=.42 + .1 * wave(t, 2.8), sway=1.6 * wave(t, 2.8, .2), ear=.1 + .45 * snap(t, .72, .2), lid=.9 * blink(t, .36), gaze=(0, .25), st=.24), .0 + d * math.cos(q), 1.95 + d * math.sin(q), 0, yaw)
    u = (t - .45) / 1.05
    if u > 0: butterfly(t, -.50 + .98 * u, 1.12 + .1 * u, .99 + .05 * wave(t, 1.6) + .05 * u, 12, 1.2)
    put('hero', lambda F: pigeon(F, .5, pitch=-14, wings=flap(t), feet=((-9, 6, 11 + 2 * wave(t, 3.1, .3)), (-5, -6, 9 + 2 * wave(t, 3.1, .1))), head=(28 - 40 * snap(t, .66) + 10 * snap(t, 1.05), 26 - 22 * snap(t, .66), 0), lid=.36 + .55 * blink(t, .7), tail=-8, st=.06, **talk(T0 + t)), .02, 1.78, 1.14 + hover(t), -72)
    man_bench(t, 1.75, 6.6, -112); sniffers(t, -1.35, 5.6, 160); bull(t, .95, 5.2, -120); stroll(t, 'jogger', -2.6, 8.6, 5, 1.5)
def cam(t): k = t / 1.5; aim((-.05 + .05 * k, -.62, 1.02), (.02 + .03 * k, 1.9, 1.0), 60 + 2 * k, 2.35, 5)
if __name__ == '__main__': W.run(6, draw, cam)
