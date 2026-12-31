"""35: YOU a hawk (T0 51.67). He stands on the rim of a wine glass, eye to eye with her, and pokes her between the eyes with one feather on 'you' (.09) and 'hawk' (.43); her eyes cross, her head bounces, the glass rocks"""
from world import *; from kit_r5 import *
T0 = 51.6667; LP = (.62, 2.17, 0); LYAW = -150; LS = 1.08; GP = (-.18, 1.93); HY = 8; GH = .325
def poke(t): return max(ease((t - .02) / .07) * (1 - ease((t - .19) / .10)), ease((t - .36) / .07))
def draw(t):
    m = talk(T0 + t)['open']; hit = damp(t - .09, 7, 9) + 1.25 * damp(t - .43, 7, 7); pk = poke(t); push = 5 * hit + 3 * ease((t - .40) / .1); rock = 3.0 * wave(t, 1.7, .1) + 2.5 * hit
    guests(t, ((-1.25, 4.6, 0),), st=.5)
    put('table', lambda F: (rtable(F, 52), candle(F, (34, -8, 78), t, 0, 12)), -.12, 2.08, 0, -90); put('lchair', lambda F: rchair(F, k=1.15, high=112), LP[0] + .05, LP[1] + .05, 0, LYAW)
    def w(F):
        o = hawk(F, LS, hip=(0, 0, 45), lean=7 - .35 * push, legs=0, st=.04, hands=((33, 34, 84 + 5 * hit), (33, -36, 86 + 5 * hit)), tool=((.2, -.5, 1), (.2, .5, 1)), head=(9 + 2 * wave(t, .8), 17 - push, -3 + 1.5 * hit), gaze=(0, .55 + .2 * pk), cross=.2 + .8 * ease((t - .05) / .08) - .3 * ease((t - .24) / .1) * (1 - ease((t - .38) / .07)), lid=.04 + .5 * blink(t, .12), brow=.8, pup=.34 - .06 * pk, open=.08 + .12 * abs(hit) + .10 * ease((t - .5) / .2), crest=.4 + .5 * pk); bib5(F, o); knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5); fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7); return o
    o = put('lady', w, *LP, LYAW); HM = Tr(*LP) @ Rz(LYAW) @ Sc(.01) @ o['head']; spot_ = ap(HM, (1.00, 0, .52))
    # the glass rocks round its foot, he rides on it
    G = Tr(GP[0], GP[1], TOP + .001) @ Ry(rock * .45) @ Rx(1.2 * wave(t, 1.3)); put('wine', lambda F: glass(F, (0, 0, 0), 1.71, M=Sc(100) @ G @ Sc(.01)), 0, 0); at = tuple(ap(G, (0, 0, GH)))
    def g(F):
        i0 = len(F.P); lean = -8 + 6 * pk + 3 * m - rock
        b = pigeon(F, .5, legs=False, pitch=lean, roll=-2 * wave(t, 1.3), z=-3 + 2 * pk, head=(-14 + 8 * pk + 10 * snap(t, .22) - 10 * snap(t, .36), 6 - 8 * m + 4 * pk, 5 * wave(t, 1.2)), hx=(-1 * pk, 5 * pk), lid=.24 - .20 * snap(t, .03), open=m, tuft=.9, st=.04, puff=1.03 + .03 * m, tail=-8 * hit); nowing(F, i0, 1)
        legs(F, .5, b['body'], ((-1, 9, .6), (1, -9, .6))); bowtie(F, b); arm(F, .5, b['body'], 1, A3(loc(spot_, at, HY)) + A3((-13, -3, -9)) * (1 - pk)); return b
    put('hero', g, *at, HY)
def cam(t): k = t / .92; aim((.02 + .03 * k, .12 + .06 * k, 1.42), (.135, 2.0, 1.345), 75 + 3 * k, 1.85, 7)
if __name__ == '__main__': import world as W; W.run(35, draw, cam)
