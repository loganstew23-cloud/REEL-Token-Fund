"""12: "Hell yeah, two." (T0 15.50) From below, proud: chest out, wings swing open on 'yeah', on 'two' (.94) a walnut lands on each open wing, one much bigger, that wing dips; he nods at us"""
from kit_r2 import *
T0 = 15.50; TWO = .94
def wingp(B, sg, a, u):
    """point on the top edge of pigeon()'s open wing (u 0 shoulder .. 1 tip)"""
    a = math.radians(a); a2 = a * .55 + math.radians(4); r0 = A3((9, 14 * sg, 8)); r1 = r0 + 30 * A3((.10, sg * math.cos(a), math.sin(a))); r2 = r1 + 36 * A3((-.22, sg * math.cos(a2), math.sin(a2))); return ap(B, r0 + (r1 - r0) * u * 2 if u < .5 else r1 + (r2 - r1) * (u * 2 - 1))
def draw(t):
    heaven(hole=(0, 90, 175), seed=8, n=52); m = talk(T0 + t)['open']; op = snap(t, .42, .16); k1, k2 = lag(t, TWO, 3.2, 5), lag(t, TWO + .05, 3.4, 6); w1, w2 = ease((t - TWO) / .1), ease((t - TWO - .05) / .1); j = .06 * lag(t, .58, 3, 5)
    wa = (-60 + 78 * op + 9 * j * 10 * op - 13 * w1 - 17 * k1 + 1.2 * wave(t, .9), -60 + 76 * op + 9 * j * 10 * op - 4 * w2 - 8 * k2 + 1.2 * wave(t, .9, .3))
    nod = sum(hop((t - a) / .17) for a in (.10, 1.16, 1.33)); chest = ease(t / .12)
    def f(F):
        o = hero(F, .5, open=m, pitch=-9 * chest - 2 * m, puff=1 + .10 * chest + .025 * m, wings=wa if op > .02 else None, z=2.0 * hop((t - .40) / .22) - 1.4 * abs(k1) , feet=((0, 10, 0), (0, -10, 0)), head=(4 * wave(t, .5) + 24 * snap(t, .98, .09) * (1 - snap(t, 1.10, .09)), 7 + 15 * nod - 5 * m, 0), hx=(1, 1.5 - 2 * nod), lid=.36 - .10 * snap(t, .96, .08) + .16 * snap(t, 1.14) + .6 * blink(t, .33), st=.045)
        for sg, a, r, d, u, h in ((1, wa[0], 1.62, TWO, .41, 9), (-1, wa[1], .92, TWO + .05, .43, 5)):
            p = wingp(o['body'], sg, a, u); fall = t - d; R_ = 5.0 * r
            if fall < -.30: continue
            z = 460 * max(0, -fall) ** 2 + 90 * max(0, -fall) + (0 if fall < 0 else 4.0 / r * hop(fall / .16) + 1.2 * hop((fall - .16) / .10)); walnut(F, Tr(p[0] + 1.2, p[1] - sg * 0, p[2] + R_ * .93 + 1.6 + z) @ Rx(sg * (260 * min(0, fall) + 6 * lag(t, d, 4, 6)) + (wa[0] if sg > 0 else -wa[1]) * .5) @ Rz(35 * sg), r, 2 + sg)
            if 0 < fall < .28:
                for i in range(6): q = rnd(i + 20 * sg + 50); v = q.uniform(-1, 1, 2); feather(F, (p[0] + 14 * v[0] * fall * 3, p[1] + 26 * v[1] * fall * 2.5, p[2] + 22 * fall * q.uniform(.6, 1.4) - 60 * fall * fall), (360 * q.rand(), 50 * fall * 9, 40), .34 * r * .8 * (1 - fall / .3), '#aebad2')
    put('hero', f, .0, 1.55, .008, -86)
def cam(t): k = t / 1.5; aim((-.05 + .03 * k, .02 + .04 * k, .22), (.004, 1.55, .325 + .004 * k), 93 + 3 * k, 1.5, 6)
if __name__ == '__main__': import world as W; W.run(12, draw, cam, place='cloud')
