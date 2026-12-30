"""29: "Kevin, you work here?" (T0 55.58, 1.67 s). Hero's face huge, eyes pop open; on 'work' (.86) the gold tie flips up and slaps him on the beak; he leans in and stares"""
from kit_r5 import *
T0 = 55.58; HY = 1.90
def cam(t): z = ease((t - .80) / .16); k = t / 1.67; aim((.17 - .06 * k, .72 + .06 * z, 1.17), (.0, HY - .10, 1.150 + .008 * z), 146 + 6 * k + 14 * z, 1.05, 18)
def draw(t):
    office(t, desk=(0, 2.2), chair=(0, 3.0), lamp=0, pencil=0); m = talk(T0 + t)['open']; br = wave(t, .8); u = max(0, t - .84); fl = (1 - math.exp(-30 * u)) * (1 - ease((t - 1.18) / .16)) + .10 * math.exp(-6 * max(0, t - 1.32)) * abs(math.sin(16 * max(0, t - 1.32))) * (t > 1.32); w = snap(t, .82, .10)
    def h(F):
        o = hero(F, .5, open=m, st=.045, lid=-.12 - .22 * w + 1.2 * blink(t, .60, 1.40) + .30 * (1 - ease(t / .10)), puff=1 + .015 * br + .05 * w * math.exp(-5 * max(0, t - .9)), pitch=2 + 5 * w - 3 * m, roll=1.2 * wave(t, .6), tuft=1.5 * w, head=(8 - 10 * snap(t, .06) + 12 * snap(t, .56) - 14 * snap(t, 1.12), 2 - 5 * m + 2 * w, 9 * snap(t, .06) - 15 * snap(t, .56) + 6 * snap(t, .84) + 13 * snap(t, 1.12)), hx=(5 * w, 2 * m + 2 * w), gaze=(0, 0))
        lanyard(F, o, 5 * wave(t, .7) + 10 * w * math.exp(-4 * max(0, t - .86)) * math.sin(14 * max(0, t - .86))); gtie(F, o, fl, 22 * fl * math.sin(30 * u) * math.exp(-5 * u))
    put('hero', h, 0, HY, TOP, -88)
if __name__ == '__main__': import world as W; W.run(29, draw, cam, fill=(2.1, -32, 24))
