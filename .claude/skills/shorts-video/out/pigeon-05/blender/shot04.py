"""04: He ain't say shit. (T0 6.67, 1.42 s)  Two heads on one pillow, from the foot end. A loose feather lands on unc's nose, he puffs it away; hero looks at us and misses it"""
from kit_r1 import *
from kit_r5 import shave
T0 = 6.67
UNC_HEAD = (-44, 0, 0)                                                     # face up while he has company
def bed_unc(t, **k):
    k = dict(st=.2, f=shave, head=UNC_HEAD, hip=(0, 0, 63 + .6 * wave(t, .3))) | k; return unc(t, at=UAT, **k)
def cam(t): k = t / 1.42; aim((-.24 + .03 * k, 2.17, 2.12), (.52, 2.215, 1.00), 61 + 3 * k, 1.28, 5.6)
def draw(t):
    m = talk(T0 + t)['open']; box(dip=2); o = bed_unc(t + 6.67)
    away = snap(t, .74); lk = snap(t, .06); 
    def f(F): lying(F, open=m, st=.045, feet=((12, 8, 6), (14, -8, 6)), head=((-58 * lk) * (1 - away) + 10 * away, 6 * lk + 4 * snap(t, .34) - 10 * snap(t, .5) - 5 * m, 12 * snap(t, .34) * (1 - away)), hx=(0, 1.4 * m), lid=.36 - .1 * lk * (1 - away) + .9 * blink(t, .3, .98, 1.16))
    n = o['w'](ap(o['head'], (13.2, 0, -4.6))); n = [(n[0]) * 100, (n[1] - 2.2) * 100, n[2] * 100]                    # tip of his nose
    def fl(F):                                                             # the loose feather: sails down, sits on the nose, gets blown off
        a = ease(t / .42); q = clamp((t - .90) / .5); r = t < .90
        feather(F, (n[0] + 9 * (1 - a) + 26 * q, n[1] + 11 * math.sin(3.1 * (1 - a)) - 4 * q, n[2] + 1 + 24 * (1 - a) + 30 * math.sin(1.9 * q)), (100 + 50 * (1 - a) + 420 * q, 26 * (1 - a) + 200 * q, 26 * (1 - a) * wave(t, 2) + (6 * wave(t, 6) if .62 < t < .9 else 0)), .95, '#8f9bb8')
    put('hero', f, *BOX); cover(17, 20, t); put('feather', fl, *BOX)
if __name__ == '__main__': W.run(4, draw, cam)
