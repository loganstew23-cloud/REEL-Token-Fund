"""06: Unc, waist up, screams at the phone in his hand; leans back for air; goes again, louder."""
from kit_q2 import *
def bell(t, a, b, r=.1): return ease((t - a) / r) * (1 - ease((t - b) / r))
def draw(t):
    yell = bell(t, -.5, 1.05) + bell(t, 1.55, 2.5) + bell(t, 2.98, 9); air = bell(t, 1.08, 1.45, .16) + bell(t, 2.55, 2.85, .14); big = bell(t, 1.55, 2.5)
    syl = abs(wave(t, 1.9, .2)) ** .7; ch = wave(t, 1.9, .05); sh = wave(t, 7.5) * yell
    m = max(.2, min(1.3, .16 * (1 - yell) + yell * (.5 + .8 * syl) + .25 * air))
    P = dict(lean=3 + 7 * yell + 3 * big + 4 * syl * yell - 6 * air, head=2 + 8 * yell * syl + 1.2 * sh - 13 * air, armF=44 + 3 * ch + 2 * big + 1.2 * sh, elbF=-92 - 5 * ch * yell + 8 * air, armB=36 + 18 * yell + 21 * ch * yell, elbB=-62 + 36 * yell - 18 * ch * yell, wrB=-10 * ch,
             mouth=m, smile=-.8, brow=-1.5 * yell + 1.0 * air, eye=1.12 + .3 * yell * syl, lid=.95 if air > .85 else 0, gaze=(1, .5), blush=round(.5 + .5 * yell, 1), breath=2.2 * air - .5 * yell, bob=2 - 1.2 * syl * yell)
    x, y, hm = -.195, 1.55, []; person('shouter', x, y, 1.80, 6, push=2, extra=grip, over=lambda F, r: hm.append(r['head'] @ [8, -3, 1]), **P, **foot('F', 8, 0, 2), **foot('B', -9, 0, 2))
    for j in range(9):                                                                      # spit
        a = (t * 2.3 + j * .377) % 1; s = (.5 + .5 * ((j * 7) % 5) / 4) * (1 if yell > .5 and a < .8 else .02); F = W.Fig('spit%d' % j); F.draw(M('spit', [(-.5, -.35), (.5, -.2), (.6, .2), (-.4, .4)], '#d9f1ff', puff=.4, rings=1), S(s * 1.3))
        F.build('spit%d' % j, (x + hm[0][0] * .018 + .30 * a, y - .10, -hm[0][1] * .018 + (.10 - .05 * (j % 4)) * a - .16 * a * a), 1.8)
def cam(t): aim((-.02 + .03 * t, -.25 + .02 * t, 1.46), (.03 + .01 * t, 1.5, 1.39), 71, 1.72, 4)
if __name__ == '__main__': W.run(6, draw, cam)
