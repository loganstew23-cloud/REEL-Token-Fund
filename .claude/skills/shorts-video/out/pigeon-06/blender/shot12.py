"""12: No food, just pecking (T0 23.67, 1.67 s). Close on the keys, her chin above them: nails peck the keys, the hero's head slides in behind the paper and studies it"""
from kit_r2 import *
T0 = 23.67
def draw(t):
    m = talk(T0 + t)['open']; station(t, .407, .965, 150, paper=.24 + .10 * t, st=.24, dw=120, dd=110, dx=.20, bob=14); court(y=3.6, witness=0, desk_=0); judge(t, y=3.6, st=.4, lid=.9, head=(6, 16, 10)); stander(t, 'bailiff', -.7, 2.7, -80, p=.4); stander(t, 'orange', .95, 2.9, -140, p=.9)
    a = ease((t + .04) / .26); pk = snap(t, 1.05, .07) * (1 - ease((t - 1.17) / .08)) + snap(t, 1.33, .07) * (1 - ease((t - 1.44) / .08))
    def h(F): o = hero(F, .52, pitch=6 + 9 * pk, head=(-8 + 34 * snap(t, .32) - 40 * snap(t, .62) + 26 * snap(t, .88), 16 - 5 * m + 24 * pk, 24 * snap(t, .32) - 40 * snap(t, .62) + 18 * snap(t, .88)), hx=(2 + 8 * pk, -5 - 14 * pk + m), lid=.30 + .14 * snap(t, .62) + .9 * blink(t, .32, .90), st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, -.55 + .235 * a, 1.50 - .02 * a, .74, -38)
def cam(t): k = t / 1.67; aim((-.05 + .04 * k, .26 + .03 * k, 1.20), (-.005, 1.22, .972), 80 + 5 * k, .97, 9)
if __name__ == '__main__': import world as W; W.run(12, draw, cam)
