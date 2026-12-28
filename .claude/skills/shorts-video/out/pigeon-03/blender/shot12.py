"""12: Girl, hold on to your shit."""
import world as W; from world import *; from kit_r3 import *
T0 = 27.4167; PX, PY, PA = .04, 1.75, -48; TOP = .457
A, B, B0, B1 = (1.15, 4.5, .30), (-1.15, 3.9, .36), .62, 1.42                 # her ball flies by behind him
def draw(t):
    n = wave(t, 1.0); o = talk(T0 + t)['open']; go = snap(t, .82); back = snap(t, 1.24)
    sh = 13 * (snap(t, .50, .09) - 2 * snap(t, .62, .09) + 1.0 * snap(t, .74, .09))                     # "tsk tsk": two small shakes
    turn = -34 + 22 * (1 - snap(t, .10)) + sh + 58 * (go - back)
    put('hero', lambda F: pigeon(F, .5, pitch=-4 + 1.2 * n, head=(turn, 5 - 5 * o + 9 * snap(t, .12) * (1 - go) + 7 * back, 5 * wave(t, .5) - 9 * back), hx=(1.5 * back, .7 * n - 2 * go * (1 - back)), lid=.46 - .20 * go + .24 * back + .5 * blink(t, .3, 1.27), gaze=(0, 0), feet=((4.7, 5.2, 0), (-4.7, -5.2, 0)), puff=1 + .012 * n, st=.045, **talk(T0 + t)), PX, PY, TOP, PA)
    put('fence', lambda F: fence(F, 400), PX + .25, PY, 0, 90)
    if B0 - .1 < t < B1 + .3: dball(fly(t, A, B, B0, B1), .055, 600 * t)
    q = (t - .80) * 3.4; x = 1.75 - q; ph = q * 100 / dstride('spotty', True)                      # and the dog again
    if t > .5: put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'run', ph), wag=wave(t, 3), open=.6, tongue=.8, collar='#2f6fe0', head=(0, -12, 0), ear=.4 * wave(ph), st=.36), x, 5.0, 0, 184)
    fr = snap(t, .42, .14); put('lady', lambda F: person(F, 'lady', twist=14 * fr, lean=6, hands=((14, 26, 66), (20 + 16 * fr, -24, 128 - 14 * fr)), palm=(None, (1, 0, .1)), grip=(.4, .3), head=(20, -4, 0), smile=1, st=.4), (.70), 8.2, 0, 200)
    man_bench(t, -.95, 9.6, -60, st=.45)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2), open=.4, head=(25 * wave(t, .4), 0, 0), collar='#ffb52e', st=.45), -.28, 10.5, 0, -120)
def cam(t): k = ease(t / 1.83); aim((-.02, -.40 + .10 * k, 1.02), (.075, 1.75, .755 + .008 * k), 160, 2.02, 6)
if __name__ == '__main__': W.run(12, draw, cam)
