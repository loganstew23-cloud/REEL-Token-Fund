"""09: My bad (T0 12.67, .92 s). Hero still sits on the warm red button, deadpan to us, one slow blink on 'bad' (.29); behind him the second moon shoves the first one along, bump"""
from kit_r2 import *
T0 = 12.67
def cam(t): aim((-.05 + .04 * t, .70, 1.20), (.0, 2.1, 1.255), 78 + 4 * t, 1.34, 9)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(0, 2.2); m = talk(T0 + t)['open']; put('rb', lambda F: redbutton(F, press=.6, on=1), 0, 2.06, DTOP, -90)
    b = snap(t, .42, .10); x = .55 * t; hop = .10 * abs(math.sin(9 * max(0, t - .42))) * math.exp(-4 * max(0, t - .42)) if t > .42 else 0
    put('m1', lambda F: moon(F, (0, 0, 0), 78), .92 + .25 * x + .42 * b * (1 - math.exp(-3 * max(0, t - .42))), 9.2, 2.62 + hop, -90 + 10 * t, roll=14 * b)
    put('m2', lambda F: moon(F, (0, 0, 0), 74, col='#f4d9b0'), min(-1.30 + 1.25 * t, -.77 + .3 * (t - .42)), 8.9, 2.22 + hop * .6, -60 + 25 * t)
    k = math.sin(math.pi * clamp((t - .27) / .34)); look = snap(t, .06, .10)
    put('hero', lambda F: hero8(F, .54, st=.045, legs=False, puff=1.22 + .02 * wave(t, .8), z=0, pitch=-4, open=m, lid=.36 + .64 * k, gaze=(0, 0), head=(30 - 62 * look, 2 - 4 * m + 3 * k, -6 * look), hx=(0, 1.5 * m), roll=14 + 3 * snap(t, .3) + 2 * wave(t, .9)), 0, 2.06, DTOP + .035, -90)
if __name__ == '__main__': import world as W; W.run(9, draw, cam)
