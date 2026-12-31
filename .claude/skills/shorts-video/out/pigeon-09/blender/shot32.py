"""32: "It's a food app." (T0 47.25). Her wing pushes a phone in front of him: on the screen his cardboard hawk between a pizza and a burger; on 'food' the fork-and-knife badge jumps out, huge, and blinks. His face beside it falls slowly, the lemon slice slides off his head"""
from kit_r4 import *
T0 = 47.25; P0 = (-.142, 2.02); PH = (.100, 1.85, 1.115)
def cam(t): k = t / 1.25; aim((-.03 + .04 * k, .86, 1.17), (.005, 1.9, 1.155), 67 + 3 * k, 1.0, 7)
def draw(t):
    dinner(t, vase=0, men=0, plate=0); m = talk(T0 + t)['open']; platter(t, *P0)
    c = 1 - (1 - ease(t / .24)) ** 2; pop = ease((t - .45) / .10) * (1 + .22 * math.exp(-8 * max(0, t - .52)) * math.cos(24 * (t - .52))) if t > .45 else 0; bl = (t > .45) * (.5 + .5 * math.cos(2 * math.pi * 4 * (t - .5)))
    bob = 1.2 * math.exp(-7 * max(0, t - .22)) * math.sin(22 * max(0, t - .22)); p = (PH[0] + .34 * (1 - c), PH[1], PH[2] - .05 * (1 - c) + .01 * bob); py = -94 - 14 * (1 - c)
    fall = ease((t - .60) / .55); us = snap(t, .93, .16); jolt = math.exp(-9 * max(0, t - .50)) * (t > .50)
    def bird(F):
        i0 = len(F.P); o = hero2(F, z=-17, pitch=-16 + 4 * fall, feet=((17, 9, 7), (18, -9, 7)), head=(-6 + 44 * snap(t, .14) + 8 * jolt - 40 * us, 4 - 8 * jolt + 8 * fall, -6 * snap(t, .30) + 6 * snap(t, .5) + 9 * us), hx=(3 * snap(t, .14) - 3 * jolt - 2 * fall, 2 * jolt - 7 * fall), lid=max(0, .36 - .36 * snap(t, .48) + .16 * fall + .8 * blink(t, .88)), gaze=(.2 * (1 - us), .1), st=.04, open=max(m, .38 * fall), tuft=1.2 * jolt - 1.6 * fall)
        glaze(F, i0, len(F.P) - 3, tint=(1.10, 1.06, .86), k=.75); coat(F, o['body'], 1.0, '#b3a878'); u = clamp((t - .74) / .5); q, n = on_head((.22 - .15 * u, -.12 - .95 * u ** 1.5, 1.07 - .45 * u ** 2), .10); lemon(F, o['head'] @ basis(q, n) @ Sc(1 / 7.75), 5.2); sprig(F, o['head'] @ Tr(-.35, .35, .88) @ Rz(140) @ Ry(-30) @ Sc(1 / 7.75), 8, 9)
    put('hero', bird, *P0, TOP + .025, -88); put('phone', lambda F: (app_phone(F, t, pop, bl), grip_edge(F, 12.5, -16)), *p, py)
    if pop > .3:                                                               # short rays round the badge
        q = np.random.RandomState(5); u = (t * 4 - 1.8) % 1; put('rays', lambda F: [F.tube([d * (9.6 + 2.0 * u), d * (10.6 + 2.0 * u + 3.4 * math.sin(math.pi * u) * k)], (.55, .15), '#ffd24a', 5, lump=0, mat='glow') for d, k in [(A3((0, math.cos(a), math.sin(a))), q.uniform(.6, 1.2)) for a in np.linspace(-.1, 3.24, 9) + q.uniform(-.1, .1, 9)]], p[0], p[1] - .045, p[2] + .194, py)
    L_ = (.10, 2.68); e = A3((p[0] + .13, p[1] + .03, p[2] - .15)); h = ((L_[1] - e[1]) * 100, (e[0] - L_[0]) * 100, e[2] * 100)
    lady(t, x=L_[0], y=L_[1], bib_=1, lean=10, hip=(0, 0, 71 + .6 * wave(t, .5)), hands=(h, None), tool=((0, 0, 1), (0, 0, 1)), head=(4 * wave(t, .8), 22 - 5 * snap(t, .5), -5 - 9 * snap(t, .5)), brow=.6, lid=.25, pup=.55, gaze=(-.1, -.5))
if __name__ == '__main__': import world as W; W.run(32, draw, cam)
