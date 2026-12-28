"""17: free food, free rides, somebody to carry they shit (three hard cuts)"""
import world as W; from world import *; from kit_r4 import *
T0 = 40.92; C1, C2 = .832, 1.625                                            # cuts, on frame edges of 24 fps
def food(t):
    a = ease((t + .06) / .28); bite = t > .555; chew = (.16 + .14 * wave(t, 6)) if bite else .75 * ease((t - .05) / .2); B = (.17, 1.42, -98)
    def dg(F):
        r = dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 4), collar='#2f6fe0', st=.2, open=chew, tongue=1 - .8 * bite, ear=.5 * a, head=(-38 + 24 * ease((t - .56) / .14), -10 + 5 * bite, 6 * wave(t, 1.4) * bite), gaze=(-.3 * (1 - bite), .4 * (1 - bite)), lid=.18 * ease((t - .60) / .1))
        if bite: G = np.eye(4); G[:3, 3] = ap(r['head'], (9.6, 0, -3.3)); G[:3, :3] = r['head'][:3, :3] / np.linalg.norm(r['head'][:3, 0]) @ Rz(90)[:3, :3]; biscuit(F, G @ Sc(1.35))
        return r
    r = put('bulldog', dg, *B[:2], 0, B[2])
    m = to_world(ap(r['head'], (11.6, 0, -2.6)), *B); P = (-.53, 1.47, -14); back = ease((t - .58) / .25); h = to_local(m, *P) + [-15 - 14 * (1 - a) - 8 * back, 0, 3 + 5 * (1 - a) + 4 * back]
    def f(F):
        o = person(F, 'jogger', hip=(-6, 0, 56), lean=60, feet=((6, 10, 0, 0), (-8, -10, 0, 0)), hands=(None, h), palm=(None, (0, .55, -.8)), grip=(.4, .34 - .2 * back), head=(-14, 16 - 8 * back, 0), smile=.8, st=.3, lid=.9 * blink(t, .16))
        if not bite: biscuit(F, Tr(*(h + [10.5, 1, -2.2])) @ Rx(35) @ Sc(1.5))
    put('jogger', f, P[0], P[1], 0, P[2])
def rides(t):
    boss(t, -.18, 2.05, -44, v=.8, st=.24, sst=.34, head=(18 - 50 * ease((t - .12) / .3), -9 + 2 * wave(t, 1.6), 4), open=.10 + .05 * wave(t, 3), sway=1.6)
def carry(t):
    b = ease(t / .4); n = ease((t - .95) / .3); S = (.18, 1.42, -96)
    def f(F):
        h = A3((40 + 6 * b, 7, 74 + 16 * b + .8 * wave(t, 1.2))); person(F, 'poopman', hip=(-4, 0, 62), lean=20 + 9 * b + 1.5 * wave(t, .7), feet=((3, 9, 0, 0), (-4, -9, 0, 0)), hands=(h, (36, 0, 100)), palm=((0, 0, -1), (-1, 0, 0)), grip=(.95, .15), head=(-10, 9 + 4 * wave(t, .7), 5 * n), smile=.8, lid=.12 + .85 * blink(t, .7), st=.22); bag(F, h - [0, 0, 3], 1.6, '#a6de2c')
    put('poopman', f, -.26, 1.78, 0, -52)
    put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'sit'), wag=.4 * wave(t, 1), collar='#ffcf3a', st=.24, open=.03, tongue=0, head=(-34 * (1 - n) + 40 * n, -10 - 8 * n, 0), lid=.35 + .4 * n + .6 * blink(t, .45)), S[0], S[1], 0, S[2])
def draw(t):
    if t < C1: food(t); ball_pair(t, .95, 5.6, 170); sitter(t, 'poodle', -.9, 6.0, -30)
    elif t < C2: rides(t - C1); sniffers(t, .75, 5.4, 60); sitter(t, 'spotty', -1.0, 6.4, 20, mode='bow')
    else: carry(t - C2); sitter(t, 'bulldog', -.75, 5.0, -20, p=.3); sniffers(t, .9, 6.6, 0); boss(t, .2, 7.6, 176, v=.5, st=.45)
def cam(t):
    if t < C1: k = t / C1; aim((.05 * k, -.30, .72), (-.02, 1.4, .56 + .01 * k), 80, 1.62, 7)
    elif t < C2: k = t - C1; aim((.02 + .1 * k, -.45, .66), (-.23 + .50 * k, 1.9, .83 - .02 * k), 106, 2.4 - .5 * k, 7)
    else: k = (t - C2) / 1.7; aim((.10 - .10 * k, -.42, .80), (-.02, 1.6, .80), 82 + 4 * k, 1.95, 7)
if __name__ == '__main__': W.run(17, draw, cam)
