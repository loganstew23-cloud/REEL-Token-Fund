"""16: dude in a mask KICKED (.82) the damn door in, hollering: the doors swing back shut on him, he boots them open again and stomps up the aisle"""
from kit_r3 import *
T0 = 32.0; K = .84
def dy(t): return 4.42 if t < K + .16 else 4.42 - 1.85 * (t - K - .16)
def leaf(t):
    if t < K: return 96 * (1 - ease(t / .42)) + 3 + 7 * max(0, ring_out(t, .42, 1, 2.5, 7))
    u = t - K; return 3 + 99 * (1 - math.exp(-17 * u) * math.cos(20 * u))
def man(t):
    if t < K + .16:                                                        # stands, gets the doors in his face, winds up, kicks
        w = ease((t - .5) / .18); k = ease((t - K + .07) / .08); f = lp((0, -8, 0, 0), (12, -7, 40, -20), w); f = lp(f, (47, -9, 78, -80), k)
        return dict(hip=(-3 * w, 0, 64), lean=4 - 6 * w - 12 * k, feet=((0, 8, 0, 0), f), head=(0, 4 + 6 * w, 0), hands=((14, 34, 72 + 14 * w), (16, -36, 88 + 8 * w)))
    u = t - K - .16; ph = u * 185 / stride(31) + .10; p = pose(walk(ph, 31, 17)); w = walk(ph, 31); b = ease(u / .16); K0 = man(K + .1599); p['feet'] = [lp(K0['feet'][0], p['feet'][0], b), lp(K0['feet'][1], p['feet'][1], b)]; p['hip'] = lp(K0['hip'], p['hip'], b); p['twist'] *= b
    return p | dict(lean=K0['lean'] * (1 - b) + 9 * b, head=lp(K0['head'], (14 * wave(t, 1.3), -2, 5 * wave(t, 1.9)), b), hands=(lp(K0['hands'][0], swing(w, 0, 26, 74), b), lp(K0['hands'][1], (18 + 8 * wave(t, 2), -30, 100 + 12 * wave(t, 2.2)), b)))
def draw(t):
    door(max(0, leaf(t))); y = dy(t); flock(t + 5, 0, (2.3, 3.0), look=min(y, 3.6)); guy(t, y, st=.32, **man(t)); u = t - K
    put('dust', lambda F: (burst(F, u, (20, 0, 0), 60, seed=5), motes(F, t, 30, box_=(240, 170, 200))), 0, 3.8, 0, -90)
def cam(t): k = ease((t - .7) / 1.6); aim((.16 - .1 * k, .75 - .85 * k, 1.12 + .1 * k), (0, 3.2, 1.05 - .02 * k), 57 - 9 * k, dy(t) + .1, 5)
if __name__ == '__main__': import world as W; W.run(16, draw, cam, place='church')
