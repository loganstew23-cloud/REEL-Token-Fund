"""18: and Big Tony looking at nine years. (T0 36.00) Blue keeps talking and points; swing to BIG Tony on 'Tony' (.46): tiny gold cuffs with a pink bow, he sobs so hard the table, the cup and the cupcake jump"""
from world import *; from kit_r3 import *
T0 = 36.00; TX, TY, K = .30, 2.50, 1.16; TB = .74
def draw(t):
    m = talk(T0 + t)['open']; row(3.75, 420); a = .55 + .45 * snap(t, .5, .2); q = lambda f, p=0: wave(t, f, p); jig = abs(q(4.1)) * a; sob = abs(q(2.05)) * a
    for i, (x, who, c) in enumerate(((-1.05, 'auntie', 0), (-.50, 'oldman', 0), (.0, 'cousin', 0), (.78, 'gran', 1), (1.30, 'jogger', 0))): sitter(t + 1.3 * i, who, x, 3.75, -90 + 5 * (i % 3) - 5, .45, .4 * i, name=f'm{i}', cry=c, **(dict(lid=.85 + .1 * q(.3), head=(-16, 24, -10)) if i == 1 else {}))
    # the table hops on two legs
    zt = .012 * jig; put('desk', lambda F: desk(F, 104, 60), TX - .02, TY - .64, zt, -90)
    h1, h2 = max(0, q(4.1, .1)) * a, max(0, q(4.1, .55)) * a
    def stuff(F):
        F.tube([(0, 0, 0), (0, 0, 9)], (3.8, 4.4), '#ffffff', 14, M=Tr(4, -34, 3.6 * h1) @ Rx(8 * h1), lump=0, mat='horn'); F.tube([(0, 0, 8.4), (0, 0, 9.1)], 3.9, '#5b3018', 14, M=Tr(4, -34, 3.6 * h1) @ Rx(8 * h1), lump=0, mat='horn'); ring(F, (4, -39.6, 4.8 + 3.6 * h1), 2.6, .7, '#ffffff', 'x')
        [F.blob((4 + 2 * i, -34 - 2 * i, 12 + 9 * h1 + 2 * i), (.8, .8, 1.1), '#5b3018', 1, .02, mat='wet') for i in range(3) if h1 > .35]
        c = Tr(6, 28, 4.5 * h2) @ Rx(-9 * h2); F.tube([(0, 0, 0), (0, 0, 6)], (3.6, 5.0), '#c8ff3a', 12, M=c, lump=.03); [F.blob((0, 0, 7.4 + 2.6 * i), (5.2 - 1.5 * i, 5.2 - 1.5 * i, 2.4), '#ff9cc4', 2, .05, c, seed=i) for i in range(3)]; F.blob((0, 0, 15.2), (1.6, 1.6, 1.6), '#e0342e', 2, .02, c, mat='horn')
    put('stuff', stuff, TX - .02, TY - .64, TB + zt, -90)
    ln = 7 + 5 * sob; hz = (TB + zt) * 100 / K + 3.6; hx = 100 * .60 / K
    def tony(F):
        o = person(F, 'tony', hip=(0, 0, 50 + .8 * sob), lean=ln, twist=2 * q(.6), feet=((30, 12, 0, 0), (30, -12, 0, 0)), hands=((hx, 9.5, hz), (hx, -9.5, hz)), palm=((0, -.25, -1), (0, .25, -1)), grip=(.35, .35), elbow=((-.3, 1, -.4), (-.3, -1, -.4)), head=(key(t, (0, 12), (.55, 12), (.75, -6), (1.4, -4), (1.6, 14)), 2 + 9 * sob, 5 * q(1.0)), lid=.30 + .22 * sob, brow=1.0, smile=-.8, st=.23, **dress('tony')); extra(F, 'tony', o); bawl(F, o['head'], t, 1.7, 7)
        w = o['wrist']; cuffs(F, *w, A3(o['hold'][0]) - w[0], A3(o['hold'][1]) - w[1])
    put('tony', tony, TX, TY, 0, -90, k=.01 * K)
    jab = 2.5 * abs(q(1.6)); by = -34; tgt = local((TX - .22, TY - .16, 1.20), -.44, 2.30, 0, by)
    stander(t, 'blue', -.44, 2.30, by, st=.28, hands=((tgt[0] * .62 + jab, tgt[1] * .62 + 4, 104 + jab), None), palm=((.1, -1, .3), None), grip=(.12, .4), elbow=((-.3, .8, -.8), None), twist=0, lean=5 + 2 * m, head=(-38 + 36 * snap(t, .60), 1 - 5 * m, 4 * q(.9)), open=m, brow=-.7, lid=.06 + .9 * blink(t, .56, 1.35))
def cam(t): q = ease((t - .10) / .42); k = t / 1.92; aim((-.10 + .12 * q, -.10 + .10 * k, 1.38), (-.34 + .52 * q, 2.25, 1.22 - .03 * q), 74 - 6 * q + 5 * k, 2.2, 5)
if __name__ == '__main__': import world as W; W.run(18, draw, cam, place='room')
