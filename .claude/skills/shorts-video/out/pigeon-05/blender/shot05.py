"""05: Best roommate I ever had. (T0 8.08, 1.75 s)  Hero drags the white blanket up over both with his beak, tucks in, pats unc's chest"""
from kit_r1 import *
from shot04 import bed_unc
T0 = 8.08; PATS = (.80, 1.12, 1.42)
def cam(t): k = t / 1.75; aim((-.40 + .05 * k, 1.36 + .04 * k, 1.99), (.43 + .02 * k, 2.17, 1.045), 68 + 4 * k, 1.42, 5.6)
def draw(t):
    m = talk(T0 + t)['open'] * (.25 + .75 * ease((t - .49) / .06)); pull = .35 * ease((t + .06) / .16) + .65 * ease((t - .16) / .22); dn = ease((t - .42) / .14); pat = max(1 - abs(t - a) / .10 if abs(t - a) < .10 else 0 for a in PATS); arm = ease((t - .56) / .14)
    box(dip=2); bed_unc(t + 8.08, st=.22, hip=(0, 0, 63 + .6 * wave(t + 8.08, .3) - 1.2 * ease(pat)), head=(-24, -3 * ease(pat), 0))
    up = .34 * (1 - dn); xh = 20 + 15 * pull; xu = 17 + 13 * pull; H = {}
    def f(F):
        o = lying(F, up=up, open=m, st=.045, feet=((12, 8, 6), (14, -8, 6)), head=(-50 * snap(t, .60) + 50 * snap(t, 1.28), 40 * (1 - dn) - 5 * m + 4 * snap(t, .9) * (1 - snap(t, 1.05)), 0), hx=(3 * (1 - dn), 1.4 * m), lid=.36 + .2 * snap(t, 1.28) + .9 * blink(t, .5, 1.5))
        H['b'] = ap(o['M'] @ o['head'], (1.95, 0, -.22))
    def wing(F):
        F.add([(0, 0, 60), (1, 0, 60), (0, 1, 60)], [(0, 1, 2)], '#5d6884')
        if arm > .02:                                                      # his wing comes out over the blanket and pats
            a, b = A3((34, -17, 101)), A3((24, 5, 111 + 9 * (1 - ease(pat)))); c = a + (b - a) * arm; k = (a + c) / 2 + [0, 0, 7]; F.tube([a, k, c], (5.5, 5, 3.4), '#5d6884', 8, .8, seed=4)
            for j in range(5): e = c + arm * A3((-9 + 4.5 * j, 13 - .8 * (j - 2) ** 2, -2.5 - 1 * ease(pat))); F.tube([(k + c) / 2, (c + e) / 2 + [0, 0, 1], e], (3.6, 4.2, 1.8), ('#454e68', '#5d6884', '#7b86a3')[j % 3], 7, .34, side=(0, 0, 1), seed=j)
    put('hero', f, *BOX); hold = None if dn >= 1 else (*(A3(H['b']) * (1 - dn) + A3((35, SPOT[1], 104)) * dn),)
    cover(xu, xh, t, cap=(200, 200 if dn >= 1 else 104), hold=hold); put('wing', wing, *BOX)
if __name__ == '__main__': W.run(5, draw, cam)
