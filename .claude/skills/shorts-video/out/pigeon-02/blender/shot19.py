"""This one hugging a tree, so I checked his feet."""
import world as W; from kit_p5 import *
CUT = 1.42
def bx(t): return .55 + .56 * ease((t - CUT) / .95) * .9 + .06 * (t - CUT)
def draw(t):
    sq = pop(t, .12, .22, .45, .35) + .7 * pop(t, 1.75, .2, .3, .3); B = t >= CUT
    moss_hug(t, 0, sq, head=8 + 8 * wave(t, .9, .1), pat=max(0, wave(t, 2.4)) * pop(t, .6, .1, .7))
    for n, (t0, x, z, v) in enumerate(((.15, 1.2, 2.25, .42), (-.6, 1.95, 2.1, .36), (.55, 1.45, 2.3, .5), (-1.2, 1.05, 2.3, .4))):
        u = t - t0
        if u > 0 and z - v * u > .02: leaf(x + .08 * math.sin(3 * u + n), 4.3, z - v * u, 40 * math.sin(3 * u + n) + 60 * n, .075, ('#9ccc3c', '#c9d64a')[n % 2], key=f'leaf{n}')
    if B:
        x = bx(t); w = strut(x); on = snap(t, 2.28, .12); go = 1 - on; h = w.pop('head')
        dove(x, 4.42, 0, head=h * go + 40 * on + 14 * snap(t, 2.5, .1), lid=.32 - .14 * on, gaze=(1, .5 * on), **w)
    else:
        x = 1.86 + .03 * t; person('sunny', x, 8.6, 1.7, key='sun', **{**HIGH, 'lid': 1, 'head': 10 * wave(t, .5), 'lean': 5 * wave(t, .5, .2), 'armF': 150 + 14 * wave(t, .5), 'elbF': -30, 'armB': 165 + 14 * wave(t, .5, .4), 'elbB': 30, **foot('F', 5, 0, 2), **foot('B', -6, 3 + 3 * wave(t, .5), 2, 20)})
def cam(t):
    if t < CUT: aim((.55 + .03 * t, -.1, 1.45), (1.66, 5, 1.45), 250, 5.05, 7)
    else: u = t - CUT; aim((.25 + .04 * u, -.2, .60), (1.38, 5, .60), 132 + 3 * u, 4.95, 9)
def props():
    tree(LX, LY, .19, 9, 2); grass([(.35, 4.2, 1), (2.3, 4.4, 1), (2.2, 5.6, 1.2), (.7, 6.2, 1.2), (1.2, 6.8, 1.1), (.2, 5.6, 1)])
if __name__ == '__main__': W.run(19, draw, cam, 'woods', props=props)
