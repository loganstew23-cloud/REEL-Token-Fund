"""27: I still got it (T0 38.83). Hero close: flicks his crest back with a bent wing, WINKS on 'got', his beak flashes gold; behind him, out of focus, she licks a spoon and never looks away"""
from kit_r4 import *
T0 = 38.83; HERO = (-.07, 1.86, TOP)
def cam(t): k = t / 1.0; aim((-.03 + .03 * k, .82 + .05 * k, 1.20), (.0, 1.9, 1.195), 88 + 6 * k, 1.0, 4.0)
def her(t):
    up = .5 + .5 * wave(t, 1.25, -.12)
    def f(F, o):
        spoon(F, o['face'][-1] @ Tr(0, 0, 9), 1.9); a, b = A3((1.0, 0, -.22)), A3((1.66, -.22, -.60 + .40 * up)); F.tube([a, (a + b) / 2 + [.05, 0, -.05], b, b + [.10, 0, .12]], (.13, .14, .13, .05), '#ef7a92', 9, .5, o['head'], side=(0, 0, 1), mat='wet', lump=0)
    lady(t, x=.31, y=3.22, st=.06, head=(-6, 9 - 7 * up, 7), lid=.40, pup=.62, gaze=(-.25, -.3), open=.38, brow=.3, hands=(None, (48, -15, 109 + 6 * up)), tool=((0, 0, 1), (-.10, .62, 1)), f=f)
def draw(t):
    dinner(t, vase=0, men=0, plate=0); guests(t, ((-1.25, 4.6, 0),), st=.6); her(t); m = talk(T0 + t)['open']
    up = snap(t, .02, .16) * (1 - snap(t, .60, .20)); fl = ease((t - .24) / .16); w = snap(t, .55, .07) * (1 - snap(t, .86, .08)); yw = -14 * snap(t, .10) + 20 * snap(t, .38) - 18 * snap(t, .53)
    tip = A3((34, -30, 0)) * (1 - up) + A3((36 - 30 * fl, -9 + 2 * fl, 66 + 9 * math.sin(math.pi * fl) - 1 * fl)) * up; arms = (None, tip if up > .02 else None)
    def f(F): o = hero2(F, arms, wink=w, head=(yw, -4 + 5 * w - 5 * m, -8 * snap(t, .38) + 2 * w), hx=(0, 1 - 2 * snap(t, .40) * (1 - snap(t, .52))), tuft=-1.4 * up * (1 - fl) + 1.3 * fl * math.exp(-4 * max(0, t - .40)) * math.cos(14 * max(0, t - .40)), lid=.30 + .06 * wave(t, 1), open=m, puff=1.04 + .02 * wave(t, 1.2), pitch=-3, st=.04, akw=({}, dict(pole=(-.2, 1, -.5), fd=(-.8, .45, -.35)))); return o
    o = put('hero', f, *HERO, -86); p = Tr(*HERO) @ Rz(-86) @ Sc(.01) @ o['head']; glint('gl', tuple(ap(p, (2.16, .10, .10))), (t - .64) / .32, .027, col='#ffd24a')
if __name__ == '__main__': import world as W; W.run(27, draw, cam)
