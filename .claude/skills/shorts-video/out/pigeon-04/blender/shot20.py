"""20: and climbed his ass up the wall. (T0 37.58, 1.83)"""
from kit_r4 import *
T0 = 37.58
def cam(t): k = t / 1.83; aim((-.10, -.95, 1.02 + .04 * k), (.20, 1.9, 1.34 + .05 * k), 42 + k, 2.7, 6)
def draw(t):
    m = talk(T0 + t)['open']; u = ramp(t, (.05, 0), (.28, .20), (.36, .24), (.56, .50), (.64, .54), (.84, .80), (.90, .83), (1.08, 1)); sc = t / .52 + .1; d = snap(t, 1.12); bl = blink(t, 1.45)
    cling(t, .58, 2.0, 6, u, sc, near=1, st=.27, w=420, dy=.2, head=(-74 - 14 * d, 2 + 20 * d, 0), brow=1.3, lid=-.3 + 1.1 * bl, open=.35 - .15 * d, smile=-.6, gaze=(-.1 * d, -.5 * d))
    v = .40; x = -.50 + v * min(t, 1.42); st_ = snap(t, 1.36, .10); w = birdwalk(x / birdstride()) if st_ < .5 else dict(feet=((-2, 7, 0), (6, -7, 0)))
    put('hero', lambda F: hero(F, .5, **w, head=(-34 - 10 * st_, 2 - 16 * st_ - 4 * m, 10 * st_), lid=.36 + .6 * blink(t, .7), open=m, st=.05), x, .95, 0, -14)
if __name__ == '__main__': W.run(20, draw, cam, 'jail')
