"""02: and this motherfucker ain't even USING it. (T0 3.08, 2.00 s)  Hero pokes unc's cheek; one eye of unc peeks when he looks away"""
from kit_r1 import *
import shot01
T0 = 3.08; POKES = (.30, .52, .82, 1.26)
def poke(t): return max(snap(t, a - .07, .07) * (1 - ease((t - a - .03) / .13)) for a in POKES)
def cam(t): k = t / 2; aim((.56 - .04 * k, .78 + .05 * k, 1.64), (.225 + .02 * k, 2.12, 1.215), 57 + 2 * k, 1.34, 5.6)
def draw(t):
    p = poke(t); m = talk(T0 + t)['open']; away = snap(t, 1.50); pk = snap(t, 1.62, .06) * (1 - snap(t, 1.86, .06))
    shot01.crowd(t + 3.08); box()
    unc(t, st=.2, hip=(0, 0, 63 + .5 * wave(t + 3.08, .3)), head=(-9 * p, -4 * p, 5 * p), peek=pk, brow=.5 * pk, gaze=(-.5 * pk, .2))
    lean = 9 + 4 * ease(t / .2) + 5 * p - 9 * away
    put('hero', lambda F: hero(F, .56, roll=-lean, pitch=4, st=.045, open=m, wings=(-37 + 50 * (1 - p) * (1 - away) - 42 * away, -70), head=(58 + 8 * snap(t, .95) - 58 * away, 6 - 6 * m - 8 * snap(t, .95) * (1 - snap(t, 1.2)), 8 * snap(t, .95) * (1 - away)), hx=(2 * p, 1.6 * m),
        lid=.36 + .14 * p - .1 * away + .9 * blink(t, .68)), *bp(-1 + 4 * p, -21, 101), -92)
if __name__ == '__main__': W.run(2, draw, cam)
