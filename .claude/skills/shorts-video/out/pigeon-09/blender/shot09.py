"""09: They asked, how spicy are you? (T0 11.83, 2.08 s). App land: in the giant phone three huge chili peppers pop in one after the other (.77, 1.03, 1.43), the third one burns; he looks at them with one eye, then with the other"""
from kit_r1 import *
T0 = 11.83; ON = (.74, 1.03, 1.45)
def cam(t): k = ease(t / 2.08); aim((.16 - .10 * k, -.30 + .12 * k, .92), (.0, 2.6, .80 + .02 * k), 88 + 4 * k, 2.5, 9)
def popin(a): return 0 if a <= 0 else 1 - math.exp(-9 * a) * math.cos(20 * a)
def draw(t):
    ask = ease(t / .12) * (1 - ease((t - .56) / .14))
    def inside(F):
        if ask > .02: F.tube([(-14, 0, 88), (-10, 0, 88)], 24 * ask, '#ffffff', 34, lump=0, ends=False, mat='horn'); icon(F, Tr(-8.5, 0, 88) @ Rx(10 * wave(t, 2.0)), 20 * ask * (1 + .06 * wave(t, 3)))
        for i, (y, l, z) in enumerate(((-27, 50, 122), (-2.5, 60, 126), (28, 78, 132))):
            a = t - ON[i]; p = popin(a)
            if p > .01: chili(F, Tr(-15, y, z + 0) @ Rx(-8 + 9 * bounce(t, ON[i], 1, 2.4, 2.2) + 2.5 * wave(t, .9, i * .3)) @ Sc(p), l, ('#e3172e', '#e01226', '#d40a1c')[i], flame=ease((a - .10) / .2) if i == 2 else 0, t=t, seed=i)
    appland(t, f=inside, bg='#ffb0a0')
    m = talk(T0 + t)['open']; e0 = snap(t, .10); s1 = snap(t, 1.06); s2 = snap(t, 1.62); hp = [max(0, 1 - ((t - q - .09) / .09) ** 2) for q in ON]; j = .028 * sum(hp)
    put('pf', lambda F: puff(F, (0, 0, 0), 20, 4, col='#ffd9e6'), -.165, 1.62, -.03)
    def h(F): hero(F, .5, pitch=-5 - 3 * snap(t, ON[2]), head=((104 * e0 - 204 * s1 + 200 * s2) + 3 * wave(t, .8), -10 - 6 * snap(t, .78) + 8 * snap(t, 1.62), -14 * e0 + 28 * s1 - 24 * s2), hx=(1 + 1.5 * m, 1 + 1.5 * m), lid=max(.36 - .16 * s1 , .9 * blink(t, .52, 1.40)), gaze=(0, .35), open=m, puff=1 + .02 * wave(t, .8) + .05 * hp[2], st=.05, tail=6 * wave(t, 1.1) + 14 * sum(hp), tuft=.8 * s1)
    put('hero', h, -.165, 1.62, .155 + j, 88)
if __name__ == '__main__': W.run(9, draw, cam, place='cloud')
