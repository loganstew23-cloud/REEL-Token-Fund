"""24: Then I looked (.15-.55) at the couch (.6-1.25). Double take; behind him a white hill breathes on the couch, its tail starts to beat"""
from kit_r6 import *
T0 = 57.08; HX, HY = -.55, 1.93
def hill(F, t):
    b = 1 + .025 * wave(t, .7); up = ease((t - .58) / .16); w = up * wave(t, 3.6)
    F.blob((0, 0, 17), (45, 25, 25 * b), '#f4ead6', 3, .06, seed=1, spike=.18); F.blob((-24, 1, 21), (27, 25, 25 * b), '#f7efdf', 3, .06, seed=2, spike=.17); F.blob((24, 0, 17), (25, 24, 22 * b), '#f2e7d0', 3, .06, seed=3, spike=.17)
    M = Tr(36, -4, 20) @ Rx(-10) @ Ry(28 * w + 95 - 75 * up); F.blob((7, 0, 9), (12, 11, 14), '#f4ead6', 3, .06, M, seed=8, spike=.2); F.blob((13, 0, 24), (12, 11, 14), '#fbf4e4', 3, .06, M, seed=9, spike=.2)
def draw(t):
    home_couch(); put('hill', lambda F: hill(F, t), HX, HY, SEAT)
    turn = -8 + 5 * wave(t, .4) - 106 * snap(t, .2) + 100 * snap(t, .56, .1) - 99 * snap(t, .80, .1); big = snap(t, .82, .12); tk = talk(T0 + t)['open']
    put('hero', lambda F: pigeon(F, .5, pitch=-3 - 7 * big, head=(turn, 1 - 4 * tk - 6 * big, 6 * wave(t, .9) * (1 - big)), hx=(-2 * big, 1.0 * wave(t, 1.1) * (1 - big) + 5 * big), lid=.5 + .2 * snap(t, .56) - .95 * big + .9 * blink(t, .10, .60), gaze=(0, .1), tuft=big, puff=1 + .05 * big, leash=True, st=.045, open=max(tk, .22 * big)), .14, .62, 0, -78)
def cam(t): k = t / 1.42; aim((.10, -.52 + .10 * ease(k), .47), (.085 + .022 * k, .62, .435), 88, 1.12, 7)
if __name__ == '__main__': W.run(24, draw, cam, place='home')
