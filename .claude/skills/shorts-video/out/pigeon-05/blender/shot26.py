"""26: Then something behind me WENT (T0 49.67). Hero on the lectern, blanket slides off his head; out of focus a hand comes up out of the coffin"""
from kit_r5 import *
T0 = 49.67
def draw(t):
    m = talk(T0 + t)['open']; s = ease((t - .10) / .42); r = track(t, (.22, 0.), (.52, 1.), (.62, .93)); w = ease((t - .5) / .15)
    box(); unc(t, hands=((12 + 58 * r, 6 + 4 * w * wave(t, 2.6), 101), (28, -5, 78)), palm=((-.15, 1, -.1), (-1, 0, -.1)), grip=(.75 - .68 * ease((t - .4) / .2) + .10 * w * wave(t, 5.2), .15), elbow=((-.2, .3, -.9), (-.2, -1, -.3)), st=.4)
    look = snap(t, .87); turn = 14 - 24 * snap(t, .30) + 24 * snap(t, .58) + 62 * look
    def g(F): cape(F, s, t); hero(F, .5, head=(turn, 2 - 6 * m - 4 * look, 4 * snap(t, .3) - 4 * snap(t, .58)), hx=(0, 1.5 * m + 2 * look), gaze=(.5 * look, 0), lid=.36 - .36 * look + .9 * blink(t, .22), pitch=-2 + wave(t, 1.1), st=.045, open=m)
    put('lect', lectern, -.13, 1.22, .04, -90); put('hero', g, -.13, 1.21, .99, -84)
def cam(t): aim((.10 - .04 * t, -.25 + .06 * t, 1.42), (.0, 1.22, 1.30), 76, 1.46, 5.5)
if __name__ == '__main__': import world as W; W.run(26, draw, cam)
