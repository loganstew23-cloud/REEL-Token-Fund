"""16: free BED, three MEALS. (T0 29.50) he drops on the bunk and bounces; the camera slides along to the tray that comes in"""
from kit_r3 import *
T0 = 29.50; BK = (-.05, 1.62)
def draw(t):
    m = talk(T0 + t)['open']; put('bunk', lambda F: bunk(F, 190), *BK, 0, 90)     # pillow at the left, blanket to the right
    b = abs(math.sin(math.pi * (t - .10) / .30)) * math.exp(-2.6 * max(0, t - .1)) if t > .10 else 1 - (t / .10) ** 2; z = .50 + .17 * b * (t < .75); sq = max(0, 1 - abs(t - .11) / .07) + .6 * max(0, 1 - abs(t - .42) / .07); k = ease((t - .62) / .30)
    def w(F): hero(F, .5, z=-9 * sq, pitch=-4 + 10 * k, wings=(40 * b + 6,) * 2 if t < .40 else None, head=(-14 + 14 * snap(t, .32) + 6 * k - 24 * snap(t, 1.24), 2 - 4 * m + 34 * snap(t, .92) * (1 - snap(t, 1.24)), 0), hx=(7 * k, 0), feet=((-2, 7, -6 * b), (4, -7, -6 * b)) if t < .75 else ((-2, 7, 0), (4, -7, 0)), lid=.36 + .5 * sq - .2 * snap(t, .92) + .9 * blink(t, .70), st=.045, open=m)
    put('hero', w, -.25, 1.46, z, -52)
    s = ease((t - .60) / .32); tx = .15 + .62 * (1 - s); put('tray', lambda F: tray(F, Tr(0, 0, 1.5)), tx, 1.42, .515, -90, .0082)
    put('arms', lambda F: push_arms(F), tx + .345, 1.42, .578, 180)
def cam(t): k = ease((t - .55) / .50); aim((-.16 + .24 * k, -.05 - .10 * k, 1.02 + .26 * k), (-.22 + .29 * k, 1.46, .75 - .10 * k), 90 - 10 * k, 1.55, 5)
if __name__ == '__main__': import world as W; W.run(16, draw, cam, place='jail')
