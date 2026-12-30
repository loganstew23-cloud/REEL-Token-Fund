"""36: I said, "How the fuck you get in here?" (T0 69.67, 2 s) hero on the giant desk, both wings slam on the table on 'fuck' (.97), leans right at us like a boss; Kevin behind him with the mug, same look; the new bird's wet head in front, back to us"""
from kit_r6 import *
T0 = 69.67
def draw(t):
    office(t, chair=None, pencil=0, open_=2); m = talk(T0 + t)['open']; sl = ease((t - .90) / .09); hit = math.exp(-9 * max(0, t - .98)) * (t > .98); j = snap(t, .66) * (1 - sl)
    w = lerp1(lerp1(-52, 34, j), -69, sl); y = 2.24 - .20 * snap(t, .20) - .06 * sl
    k = dict(sw=9 * wave(t, 1.1) + 22 * hit * wave(t, 3), pitch=-3 - 6 * j + 21 * sl, z=2.0 * j - 1.5 * sl - 1.5 * hit, wings=(w, w), head=(12 * snap(t, .10) - 12 * snap(t, .60) - 9 * snap(t, 1.40), 2 + 4 * sl - 6 * m, 13 * snap(t, .10) - 13 * snap(t, .60) + 15 * snap(t, 1.40)), hx=(5 * sl, 1.5 * m - 2 * sl), lid=.36 - .10 * sl + .9 * blink(t, .62, 1.42), open=m)
    put('hero', lambda F: hero7(F, .62, tie=1 + .5 * hit, st=.045, feet=((-8 * sl - 2, 8, 0), (-8 * sl + 6, -8, 0)), **k), -.03, y, TOP, -90)
    sip = 0
    def km(F, o): b = o['body']; mug(F, tuple(ap(b, (33, -20, -6))), 10, '#ffffff', 1, 1.15); [F.tube([ap(b, p) for p in ((8, -19, 6 - 5 * i), (24, -27, 1 - 5 * i), (38, -24, 2 - 4 * i))], (2.8, 2.4, 1), ('#5d6884', '#454e68')[i % 2], 7, .5, seed=i) for i in range(3)]
    kevin(t, .27, 2.52, TOP, -98, s=.60, f=km, st=.05, pitch=-3 + 8 * snap(t, 1.05), head=(-10 * snap(t, .22) + 10 * snap(t, .72) - 9 * snap(t, 1.52) + 4, 2 + 4 * snap(t, 1.05), 13 * snap(t, .22) - 13 * snap(t, .72) + 15 * snap(t, 1.52)), lid=.36 + .9 * blink(t, .74, 1.54))
    # the wet one, back to us; ducks at the slam
    newb(t, (-.235, 1.70, TOP), 72, s=.44, drip=9, pud=20, st=.055, z=-15 - 7 * snap(t, 1.0) + .6 * wave(t, 7), pitch=-4, feet=((3, 9, 0), (5, -9, 0)), head=(-14 * snap(t, .5) * (1 - snap(t, 1.3)), 0 + 12 * snap(t, 1.0), 6 * wave(t, 6)), tail=-14)
def cam(t): k = t / 2; p = ease((t - .92) / .14); aim((.04 - .05 * k, .52 + .05 * k + .05 * p, 1.13 - .03 * k), (.05 - .02 * k, 2.1, 1.075 - .02 * p), 67 + 3 * k + 4 * p, 1.55, 7)
if __name__ == '__main__': import world as W; W.run(36, draw, cam)
