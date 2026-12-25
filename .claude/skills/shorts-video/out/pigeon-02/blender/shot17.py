"""17: Unc back home (.05-.6) cuss his hand out (.75-1.7). Shot 06 of video 1, now frozen stiff and just as loud."""
from kit_p6 import *
OFF = 1.36                                                                                 # an icicle breaks off the beard here
def draw(t):
    air = bell(t, .56, .70, .10); yell = 1 - air; big = bell(t, .74, 1.8); k = 1.9
    syl = abs(wave(t, k, .2)) ** .7; ch = wave(t, k, .05); sh = wave(t, 7.5) * yell
    m = max(.2, min(1.3, .16 * (1 - yell) + yell * (.5 + .8 * syl) + .25 * air))
    P = dict(lean=3 + 7 * yell + 3 * big + 4 * syl * yell + 3 * air, head=2 + 8 * yell * syl + 1.2 * sh - 7 * air, armF=44 + 3 * ch + 2 * big + 1.2 * sh, elbF=-92 - 5 * ch * yell + 8 * air, armB=36 + 18 * yell + 21 * ch * yell, elbB=-62 + 36 * yell - 18 * ch * yell, wrB=-10 * ch,
             mouth=m, smile=-.8, brow=-1.5 * yell + 1.0 * air, eye=1.12 + .3 * yell * syl, lid=0, gaze=(1, .5), blush=1, breath=2.2 * air - .5 * yell, bob=2 - 1.2 * syl * yell)
    x, y, hm = -.195, 1.55, []
    def ov(F, r): hm.append(r['head']); frost(F, r['head'], .8 * syl * yell + 5.5 * math.sin(math.pi * max(0, min(1, (t - .76) / .26))), t > OFF, 2 * sh - 13 * snap(t, .8, .2))
    person('uncw', x, y, 1.80, 6, push=2, extra=grip, over=ov, key='uncsnow', **P, **foot('F', 8, 0, 2), **foot('B', -9, 0, 2))
    p = at((hm[0] @ [8, -3, 1])[:2], x, y, .018)
    for n in range(-2, 5): shout(f'b{n}_', t, p[0] + .03, y - .02, p[2] + .035, .06 + .40 * n, .15 if n != 2 else .18)
    if t > OFF: u = t - OFF; q = at((hm[0] @ [2.3, 5, 1])[:2], x, y, .018); F = W.Fig('icf'); F.draw(M('p6icf', [(-1, -3), (1, -3), (.5, 1), (0, 4.4), (-.6, 1)], '#bfe4fb', puff=.9), Rot(600 * u)); F.build('icf', (q[0] + .5 * u, y - .16, q[2] + .9 * u - 4 * u * u), 2.0)
    snow(t, 1100, box=((-3, 3), (2.2, 9), (0, 5)))
def cam(t): aim((.02 + .03 * t, -.25 + .02 * t, 1.46), (.06 + .01 * t, 1.5, 1.44), 75, 1.72, 4)
if __name__ == '__main__': W.run(17, draw, cam, 'snow')
