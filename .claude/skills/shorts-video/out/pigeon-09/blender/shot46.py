"""46: new order, family size (T0 68.33). Hero and KEVIN tiny on the table from behind, still over the phone; behind the table edge the forks and knives of somebody rise one by one; on 'family' (.97) the whole EAGLE FAMILY shoots up: father, mother, three chicks, all with bibs, and they bang on the table in turn, everything hops"""
from kit_r6 import *
T0 = 68.3333; EY = 3.05
#        kind   x     y      s    up at  hit times                 fork side, colour of the crest thing
FAM = (('eagle', -.27, EY + .20, 1.46, .93, (1.34, 1.72)), ('eagle', .33, EY + .14, 1.24, 1.01, (1.24, 1.58)), ('chick', .02, EY - .02, .78, 1.12, (1.40, 1.60, 1.80)), ('chick', -.56, EY - .10, .66, 1.20, (1.30, 1.50, 1.76)), ('chick', .58, EY - .12, .69, 1.16, (1.44, 1.66, 1.86)))
RISE = (.03, .20, .12, .42, .32)                                            # when the cutlery of each comes up
def cam(t): k = snap(t, .93, .22); aim((.0, .20 - .10 * k, 1.46 - .02 * k), (.015, 2.6, 1.14 + .26 * k), 84 - 16 * k, 2.45 + .1 * k, 13)
def thump(t): return max([0] + [math.exp(-9 * (t - h)) * abs(math.cos(26 * (t - h))) for f in FAM for h in f[5] if 0 <= t - h < .4])
def member(t, i):
    kind, x, y, s, up, hits = FAM[i]; u = snap(t, up, .20); over = boing(t, up + .16, 3.2, 6); r0 = snap(t, RISE[i], .22); hit = max([0] + [ease(1 - abs(t - h + .05) / .09) if t < h else math.exp(-14 * (t - h)) for h in hits if -.14 < t - h < .5]); wind = max([0] + [ease((t - h + .26) / .14) * (1 - ease((t - h + .06) / .06)) for h in hits])
    hid = TOP * 100 / s; zz = (TOP - (1.655 if i < 2 else 1.77) * s) * (1 - u) + (TOP - .62 * s) * u + .05 * s * over                      # crouched behind the table edge -> up: his table top is at model height z = 62
    tl = 62; sc = 100 * s
    peek = (TOP + (-.30 + .30 * r0) - zz) / s * 100                                                                        # model height of the table top seen from here while hidden
    hz = (tl + 9) * u + (peek + 3) * (1 - u); w2 = .5 + .5 * math.sin(2 * math.pi * 2.3 * t + i)
    yy = [(12, 24), (22, 13), (20, 20), (20, 20), (20, 20)][i]; hh = [(38 * u + 5 * (1 - u), yy[0 if q > 0 else 1] * q, hz + (17 * wind - 0 * hit + (3 * w2 if t > up else 2.5 * wave(t, 1.6, i * .3 + .2 * q))) * (1 if (q > 0) == (i % 2 == 0) or i > 1 else .55)) for q in (1, -1)]
    def g(F):
        o = hawk(F, 1.0, hip=(0, 0, 50), kind=kind, gown=0, pearls=int(i == 1), hoops=int(i == 1), rose=int(i == 1), lash=int(i == 1), legs=0, st=.07 if i < 2 else .09, hk=1.0 if i < 2 else 1.22, hands=tuple(hh), tool=((.05, -.60 if i == 0 else -.12, 1), (.05, .55 if i == 1 else .12, 1)), lean=6 * u + 4 * hit, puff=1.0 if i < 2 else 1.08,
                 head=((10 * wave(t, .5, i * .37) + (0, -14, 0, 34, -32)[i] * u), 14 * u + 9 * hit - 6 * wind + (6, 4, -14, 4, 4)[i], 7 * wave(t, .8, i * .21)), open=clamp((.30 + .35 * wind + .15 * wave(t, 2 + .3 * i, i * .2)) * u), lid=max(.10 if i != 0 else .20, .97 * blink(t, 1.52 + .07 * i)), brow=(-.7, -.1, .3, 0, .2)[i], pup=.34 if i < 2 else .55, gaze=(0, -.45), crest=.5 * u)
        bib(F, o); knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5); fork_(F, o['face'][1] @ Tr(0, 0, 13), 1.5)
        if i > 1 and u > .5:                                                  # drool on the little ones
            v = (t * 1.3 + i * .3) % 1; F.blob(ap(o['head'], (1.35, .08, -.42 - .9 * v * v)), (.9, .9, 1.5 + v), '#cfeaff', 1, .02, mat='wet')
    if r0 > .01 or u > .01: put(f'fam{i}', g, x, y + (.0 if i < 2 else .13) * (1 - u), zz, -90 + (0, 0, 0, 10, -10)[i] - math.degrees(math.atan2(-x, 2.6)) * .4, k=.01 * s)
def draw(t):
    th = thump(t); hop = 5 * th; put('table', lambda F: rtable(F, 74), 0, TY + .10, 0, -90)
    put('stuff', lambda F: (candle(F, (4, 55, 78 + 2.5 * th), t, 0, 12), candle(F, (8, -56, 78 + 3 * thump(t - .02)), t, 1, 12)), 0, TY + .10, 0, -90)
    s1, s2 = snap(t, .14, .10), snap(t, .98, .10); P = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float); f1 = .5 + .5 * math.sin(2 * math.pi * 6 * t)
    put('phone', lambda F: fone(F, Tr(0, 0, 1.2 + 1.6 * th) @ Rz(5 * wave(t, 9) * (t < .5)) @ P, 1.3, on='#ff5208') or bell(F, Tr(0, 0, 1.2 + 1.6 * th) @ P @ Tr(1.4, 0, .2), 20 * wave(t, 6), 1.0), .0, 2.02, TOP); lit('ph', (0, 2.06, TOP + .25), 2.0 + 1.0 * f1)
    def he(F): return bird(F, head=(-22 + 40 * snap(t, .10) - 26 * snap(t, .36) + 9 * snap(t, .98), 12 - 16 * s1 - 24 * s2, 5 * wave(t, .7)), hx=(1 - 4 * s2, 2 * s2), lid=.12, tuft=1.3 * s2, st=.05, open=talk(T0 + t)['open'], z=0, puff=1 + .10 * s2, tail=14 * s2, pitch=-7 * s2 + 3 * wave(t, .5))
    put('hero', he, -.235 - .02 * s2, 2.14 - .06 * s2, TOP + .010 * hop, 68)
    def ke(F): return bird(F, 'kevin', hair=.9 + .4 * boing(t, 1.02, 5, 4), head=(26 - 46 * snap(t, .24) + 18 * snap(t, 1.08), 12 - 14 * snap(t, .24) - 22 * snap(t, 1.08), 0), lid=.55 - .2 * s2, st=.05, pitch=2 * wave(t, .4), puff=1.12)
    [member(t, i) for i in range(5)]
    put('kev', ke, .24, 2.16, TOP + .009 * hop, 112)
if __name__ == '__main__': W.run(46, draw, cam, fill=(1.3, -25, 26), props=lambda: lamp_('ph', (1, .36, .07), .06))
