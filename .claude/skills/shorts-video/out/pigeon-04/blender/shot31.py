"""31: I said, "Bro." (T0 63.75). Shot 03 with him: head tilted up at the bird on top of him, camera a little below his face. Only the feet of the other one show"""
from kit_r6 import *
T0 = 63.75
def cam(t): k = t / 1.58; aim((-.36 + .03 * k, 1.50 + .03 * k, 1.77), (.004, 2.22, 1.948 + .006 * k), 92 + 4 * k, .78, 10)
def draw(t):
    m = talk(T0 + t)['open']; monument(); g = {}; b = snap(t, .84, .1); hd = (-2 + 9 * snap(t, .10) - 7 * b, -17 - 6 * b - 3 * m * b, 6 * snap(t, .10) - 11 * b)
    def f(F): g['o'] = boss(F, wipe=1, pitch=-2 + .6 * wave(t, .7), head=hd, hx=(0, 1.5 * m * b), gaze=(-.1, 1.3), lid=.20 + .10 * snap(t, .5) - .13 * b + .25 * snap(t, 1.25) + .9 * blink(t, .42, 1.22), open=m)
    put('hero', f, *MAYOR_AT)
    kev(t, g['o'], z=-1.2 * abs(wave(t, .6)), pitch=-2, head=(30 * snap(t, .55), 10, 0), feet=((-3, 4.5, 0), (0, -4.5, 2.2 * max(0, wave(t, 3)) * (t < .34))), st=.07)
    for i in range(2): put('fly', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), 4.1 - 1.4 * t + .6 * i, 7.5 + .5 * i, 3.3 + .25 * i, 172)
if __name__ == '__main__': import world as W; W.run(31, draw, cam)
