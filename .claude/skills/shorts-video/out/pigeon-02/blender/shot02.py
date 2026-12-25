"""02: My beak froze shut (.66-1.0)"""
import world as W; from world import *; from kit_p1 import *
CR = 1.0; Lc = (BX, BY, BZ)
def draw(t):
    e = pop(t, .02, .08, .12, .08) + 1.15 * pop(t, .34, .08, .12, .08) + 1.5 * pop(t, .62, .08, .28, .08)                   # three goes, the last one with everything he has
    done = snap(t, CR + .1, .1); tr = e * shiv(t, 11.5)
    H = icebird(t, us=.12 + .75 * done, k=.6, lid=.34 - .24 * min(1, e) - .08 * (1 - done) + .28 * snap(t, 1.24, .16), h=-9 * e + 4 * tr + 5 * pop(t, CR, .05, .03, .15), gaze=(.9 - .85 * done, .55 - .55 * done), beak=.16 * min(1, e) + .05 * tr, over=lambda F, q: (cheek(F, .5 * min(1.2, e)), heap(F, 1, .5 * q)))
    beakice(H, 1.0)
    if t >= CR:                                                                            # one thin crack, and a bit of frost
        c = hpt(H, (27, -53), d=.105); crack(H, ease((t - CR) / .08))
        chips(t, CR, c, 7, .55, size=.0075, life=.5, dirx=.4)
    breath('br', t, *hpt(H, (24, -60), d=.05), .98, 1, .022, .6); flakes(t, box=((-2, 2), (1.5, 9), (0, 4)))
    snowcap('cap', -.23, 1.24, .795, .44, .34, .045)
def cam(t): aim((-.08 + .02 * t, .0 + .05 * t, 1.34), (-.165, 1.18, 1.31), 150, 1.10, 18)
if __name__ == '__main__': W.run(2, draw, cam, box=(-.23, 1.24))
