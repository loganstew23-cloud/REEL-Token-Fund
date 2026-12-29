"""33: We ate all nine pans. (T0 60.17) both flat on the table behind nine scraped pans, two round bellies"""
from world import *; from kit_r6 import *
T0 = 60.17; W_ = 170; TOP = 78.3
def draw(t):
    pop = snap(t, .82, .10)                                                 # on 'nine': the button gives up
    def tab(F):
        table(F, 300, W_)
        for i in range(9):
            c, r = i % 3, i // 3; j = (3 * c + r) % 4; F.M = Tr(-53.5 + 9 * r, 24.5 - 24.6 * c + (.8, -.8, .5)[r], TOP + .2 + 5.9 * r) @ Rz((3, -4, 4, -3)[j]); mac(F, (0, 0, 0), 0, k=.72, seed=i + 1)
        F.M = np.eye(4)
    put('tab', tab, 0, 2.3, 0, 90)
    br = .5 + .5 * wave(t, .75)                                             # slow full breath
    def big(F, o):
        T1 = o['torso']; k = 1 + .045 * br; F.blob((11.5, 0, 10), (20.5 * k, 21 * k, 20.5 * k), '#ffffff', 3, .012, T1, seed=4)
        pop > 0 or F.blob((11.5 + 20.6 * k, 0, 8), (1.1, 2.4, 2.4), '#d6336c', 2, .02, T1, mat='horn')
    o = unc(t, at=(-.21, 2.60, TOP / 100 - .52, 0), lie=12, fork=0, st=.26, lid=.62 + .1 * br + .5 * blink(t, .5, 1.45), smile=.8, gaze=(.2, -.2), head=(-6 + 3 * wave(t, .3), 8, 0), hands=((30, 21, 70), (30, -17, 72)), palm=((-1, -.5, 0), (-1, .5, 0)), grip=(.2, .2), f=big)
    u = clamp((t - .82) / .60, 0, 1.12); pop > 0 and put('btn', lambda F: F.blob((0, 0, 0), (2.4, 2.4, 1.1), '#d6336c', 2, .02, Rx(900 * u), mat='horn'), -.10 - .06 * u, 2.42 - .55 * u, 1.18 + 1.9 * u - 1.95 * u * u)
    kick = wave(t, 1.5) * (1 - snap(t, .9, .5) * .6); hic = max(0, 1 - abs(t - 1.38) / .10)
    def f(F):
        F.M = Tr(0, 0, 12.5 + .6 * br + 2 * hic) @ Ry(-78) @ Tr(0, 0, -20)      # on his back, beak side up
        o = hero(F, .56, feet=((6, 9, 4 + 3 * kick), (6, -9, 4 - 3 * kick)), head=(62 - 40 * snap(t, .5) + 34 * snap(t, 1.05), 20, 0), hx=(6, -4), lid=.52 + .12 * br + .45 * blink(t, .3, 1.2), st=.045, open=talk(T0 + t)['open'])
        F.blob((9, 0, -5), (27 * (1 + .04 * br), 25, 24), '#aab4cc', 3, .02, o['body'], seed=3)
        H = o['head']; F.tube([ap(H, p) for p in ((1.52, .33, -.24), (1.55, .30, .06), (1.56, .10, .30), (1.56, -.12, .29), (1.55, -.30, .06), (1.5, -.36, -.16))], 1.05, '#ffb31f', 7, lump=.03)
    put('hero', f, -.15, 2.24, TOP / 100, 180)
def cam(t): k = t / 1.67; aim((.05 - .05 * k, .55 + .06 * k, 1.84), (.0, 2.27, .945), 70 + 3 * k, 1.95, 6)
if __name__ == '__main__': import world as W; W.run(33, draw, cam, place='food', fill=(1.0, -32, 26), sun=(1.7, 45, -45), strength=.85)
