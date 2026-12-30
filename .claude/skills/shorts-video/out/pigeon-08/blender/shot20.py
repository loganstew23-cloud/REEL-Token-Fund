"""20: the sharks was pissed. Two upright sharks stand in the ocean of soup up to the chest, noodles on their heads, fins crossed; a pea like a football bobs by and bonks one; on 'pissed' (.99) the brows slam down, teeth, both glare at us"""
from world import *; from kit_r3 import *
T0 = 29.17; Z = .30
def draw(t):
    soupsea(t, Z, free=[(-42, 270, 75), (58, 340, 80), (5, 185, 48)], x=(-260, 260), y=(150, 1500), n=(46, 34, 34, 46), seed=4); j = snap(t, .99, .13); w = wave
    bob = lambda x, y: Z + soupz(np.float64(x), np.float64(y), t) / 100
    hit = snap(t, .50, .1) * (1 - snap(t, .66, .2))
    def a(F):
        o = shark(F, open=.15 + .65 * j * (.8 + .2 * w(t, 5)), angry=.1 + .9 * j, lid=.42 - .22 * j + .5 * blink(t, .3), gaze=(-.7 * (1 - j) + .35 * hit, -.6 * (1 - j)), turn=-34 + 26 * j + 3 * w(t, .4), nod=6 - 10 * j - 9 * hit, st=2.4, t=t); noodlehat(F, o['head'], t, 1)
        q = np.linspace(0, 1, 7); s = 1 - ease(t / .95); m = o['mouth']; s > .04 and F.tube([m + A3((-6 + 3 * math.sin(7 * u + 9 * t), 5 * math.sin(5 * u + 12 * t), 2 - 62 * u * s)) for u in q], 2.4, NOOD, 8, lump=.03, mat='horn')       # he still sucks one noodle in
    def b(F):
        k = snap(t, 1.07, .13); o = shark(F, open=.55 * k * (.8 + .2 * w(t, 4, .3)), angry=.2 + .8 * k, lid=.5 - .28 * k + .5 * blink(t, .62), gaze=(.8 * (1 - k), .1), turn=38 - 34 * k + 3 * w(t, .3, .4), nod=-4 + 5 * k, st=2.6, t=t + .7, col='#6f7f9c'); noodlehat(F, o['head'], t + .5, 5, 7); carrot(F, o['head'] @ Tr(4, 5, 6) @ Ry(12) @ Rx(-14), 17)
    put('sh1', a, -.42, 2.70, bob(-42, 270) + .10, -84); put('sh2', b, .60, 3.55, bob(58, 340) + .20, -98, k=.0108)
    x = -115 + 150 * t; x2 = -78 + 62 * max(0, t - .5); X = -100 + 116 * min(t, .5) + 58 * max(0, t - .5); Y = 196 - 22 * max(0, t - .5); put('pea', lambda F: pea(F, (0, 0, 0), 15), X / 100, Y / 100, bob(X, Y) + .07 + .10 * hit, 160 * t)
    def d(F): ripple(F, -42, 270, t, 50); ripple(F, 58, 340, t + .4, 54); splash(F, (-42, 225, 0), t - 1.0, 30, 3); splash(F, (60, 300, 0), t - 1.08, 24, 5)
    put('rip', d, 0, 0, Z); put('moon', lambda F: moon(F, (0, 0, 0), 90), -3.3, 13, 7.0, -80); put('moon2', lambda F: moon(F, (0, 0, 0), 55, col='#f6d8c0'), -1.55, 14, 8.0, -95); flyer_(t, 'gran', 1.55 - .5 * t, 8, 3.75, -120, p=.3)
def cam(t): u = t / 1.67; aim((.02 + .05 * u, -.45 + .28 * ease(u), 1.22), (.0, 2.9, 1.09), 49, 3.1, 8)
if __name__ == '__main__': import world as W; W.run(20, draw, cam)
