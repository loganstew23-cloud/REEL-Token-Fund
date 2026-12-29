"""17: 'Where the BREAD at?' close on the mask, he yells (HIS mouth) and shakes the empty sack, one crumb falls out"""
from kit_r3 import *
T0 = 34.33
def draw(t):
    door(100); m = talk(T0 + t)['open']; flock(t + 5, 0, (2.95,), look=1.95); sh = ease((t - .12) / .1); j = wave(t, 6.5) * sh; h = (34 + 2 * j, -23 - 1.5 * wave(t, 3.2) * sh, 120 + 7 * j)
    guy(t, 1.95, -88, st=.2, name='rob', full=.05 + .05 * wave(t, 6.5, .2), hip=(0, 0, 62.6 + .6 * m), lean=5 + 5 * m, twist=5 * wave(t, 1.1), head=(9 - 16 * snap(t, .37) + 14 * snap(t, .85), 3 - 9 * m, 5 * wave(t, 1.6)), open=min(1, 1.6 * m), brow=-2.6, lid=.13 + .9 * blink(t, .98), gaze=(.5 - 1.0 * snap(t, .37) + .9 * snap(t, .85), 0), hands=((26, 37, 92 + 5 * m), h), palm=((0, -.6, .8), (-.3, .2, -1)), grip=(.1, 1))
    u = t - .42
    if u > 0: x, y, z = wpt((33, -25, 88), 0, 1.95, 0, -88); put('crumb', lambda F: (F.blob((0, 0, 0), (1.9, 1.5, 1.4), '#d99a4a', 1, .2), F.blob((2, 3, 1), (.8, .7, .6), '#f3d9a0', 1, .2)), x, y, z - 4.9 * u * u * .6, 500 * u, tilt=300 * u)
    put('motes', lambda F: motes(F, t, 30, box_=(240, 170, 200)), 0, 3.4, 1.2, -90)
def cam(t): aim((.13 - .04 * t, .33 + .07 * t, 1.22), (-.065, 1.95, 1.30), 82 + 7 * t, 1.5, 4)
if __name__ == '__main__': import world as W; W.run(17, draw, cam, place='church')
