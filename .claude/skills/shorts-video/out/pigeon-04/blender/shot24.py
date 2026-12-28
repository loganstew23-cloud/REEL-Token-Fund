"""24: First law, bread. Podium in the hall: he slams the desk with a wing, bread rains (T0 47.75)"""
from kit_r5 import *
T0 = 47.75; P = (0, 2.15, 1.0)
LO = [(1.09, (15, -14, 103.5), 74, 0, 5), (1.30, (-19, -9, 103.5), 20, 4, 8), (1.47, (23, -13, 111.5), 24, 4, 3)]
RAIN = [(1.17 + .032 * i, (x, y, -20), 40 * i, 0, 20 + i) for i, (x, y) in enumerate([(-62, 170), (58, 120), (-34, 230), (80, 210), (30, 160), (-75, 120), (46, 260), (-50, 190), (70, 140), (-25, 140), (36, 220), (-80, 220), (60, 180), (-42, 130), (24, 250), (85, 160), (-64, 240), (-20, 180), (52, 130), (-90, 150), (20, 200), (74, 250), (-48, 150)])]
def cam(t): k = t / 1.58; aim((-.04 + .03 * k, .10, 1.44), (.0, 2.15, 1.27 + .008 * k), 122 + 7 * k, 2.02, 6)
def draw(t):
    x = T0 + t; m = talk(x)['open']; hit = ease((t - .37) / .10); after = math.exp(-max(0, t - .47) * 9) * (t > .47); w = 38 + 34 * ease(t / .34) - 143 * hit + 9 * after * math.sin(max(0, t - .47) * 38)
    put('pod', lambda F: (podium(F), mic(F, (20, 13, 99), (24, 17, 115))), P[0], P[1] - .06, 0, -90)
    look = 26 * snap(t, 1.05) * (1 - snap(t, 1.34)); nod = 26 * snap(t, 1.05) * (1 - snap(t, 1.34))
    put('hero', lambda F: onewing(F, 1, w, pitch=9 * hit * (1 - .6 * ease((t - .6) / .3)) - 5 * (1 - hit) + .8 * wave(t, 1.1), z=1.0 * after, head=(-4 + 9 * snap(t, .12) - look, 3 - 5 * m + 5 * hit * after + nod, 5 * snap(t, .5) - 5 * snap(t, 1.34)), hx=(0, 1.2 * m), drop=.16 * after, tip=5 * after, tail=-6 * hit, lid=.36 - .18 * hit * (1 - snap(t, .8)) + .9 * blink(t, .9), open=m, st=.045), P[0], P[1] + .05, P[2], -76)
    loaves('loaves', t, LO, P[0], P[1])
    loaves('rain', t, RAIN, 0, 2.4, k=1.05, spin=.7, top=3.4)
    cheer(t, 'auntie', -.62, 4.5, -62, 1.06, p=.3, hat=church_hat); cheer(t, 'teen', .72, 5.0, -118, 1.14, p=.7, hat=beanie); cheer(t, 'poopman', .22, 6.2, -80, 1.2, p=.1); stroll(t, 'gran', -1.6, 6.6, 6, .55, p=.2)
if __name__ == '__main__': import world as W; W.run(24, draw, cam, place='hall')
