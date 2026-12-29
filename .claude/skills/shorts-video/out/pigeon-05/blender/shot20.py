"""20: Whole church screamed, "Ghost." Three faces, hats jump off on GHOST (1.24)"""
from kit_r4 import *
T0 = 39.58; G = 1.22
def scr(t, p=0):
    """mouth: gasp first, then the scream"""
    m = talk(T0 + t)['open']; g = ease((t - G + .06) / .1); return max(.16 + .10 * snap(t, .1 + p) + .22 * snap(t, .68 + p) * (1 - g), g * (.95 + .25 * m) * (1 - .12 * abs(wave(t, 6, p))))
def jump(t, d=0, v=95, g_=170):
    """hat height in head units"""
    u = t - G - d; return max(0, v * u - g_ * u * u) if u > 0 else 0
def draw(t):
    g = ease((t - G) / .12); q = lambda p, f=9: g * wave(t, f, p); mourners(t + .7, 4.4, cry=0, x0=-1.5, dx=.85, who=('niece', 'cousin', 'niece', 'deacon')) if t < 0 else None
    for i, (w, x, y) in enumerate((('niece', -.72, 3.5), ('cousin', .78, 3.6), ('preacher', .05, 4.3))):
        stander(t, w, x, y, -90 + (14, -16, 0)[i], p=i * .4, name='b%d' % i, open=scr(t, .1 * i), lid=0, brow=1, hands=((24, 24, 108 + 14 * g + 2 * q(.2 * i)), (24, -24, 108 + 14 * g + 2 * q(.3 + .2 * i))), palm=((1, 0, .2), (1, 0, .2)), grip=(.05, .05), elbow=((-.1, 1, -.3), (-.1, -1, -.3)))
    row(3.05, 420)
    a = snap(t, .06, .14); b = snap(t, .22, .14); c = snap(t, .36, .14)
    ju, jm = jump(t), jump(t, .06, 85)
    stander(t, 'sister', -.30, 2.32, -90, st=.2, p=.1, hip=(-3 * g, 0, 60 + 3 * g), lean=2 - 7 * g, head=(38 * (1 - a) + 5 * wave(t, .4) + 5, 6 - 16 * g + 1.2 * q(.1), -5 + 1.5 * q(.6, 7)), open=scr(t), lid=.35 * (1 - a), brow=.25 + .75 * a, gaze=(.15 * a, .15), hat=hat_on('sister', ju, -.10 * ju, 1.3 * ju, 9 * ju), hands=((20, 40, 112 + 14 * g + q(.2)), (20, -31, 104 + 14 * g + q(.5))), palm=((1, 0, .2), (1, 0, .2)), grip=(.05, .05), elbow=((-.1, 1, -.5), (-.1, -1, -.5)))
    stander(t, 'mother', .33, 2.50, -90, st=.2, p=.8, hip=(-2 * g, 0, 66 + 2.5 * g), lean=3 - 6 * g, head=(-44 * (1 - c) + 4 * wave(t, .5, .3) - 7, 4 - 10 * g + 1.2 * q(.7), 4 + 1.8 * q(.35, 7)), open=scr(t, .16), lid=.5 * (1 - c), brow=.3 + .7 * c, gaze=(-.1, .2), hat=hat_on('mother', jm, .05 * jm, -1.6 * jm, -7 * jm), hands=((20, 31, 110 + 12 * g + q(.1)), (20, -38, 116 + 14 * g + q(.8))), palm=((1, 0, .2), (1, 0, .2)), grip=(.05, .05), elbow=((-.1, 1, -.5), (-.1, -1, -.5)))
    stander(t, 'deacon', .02, 1.90, -90, st=.2, p=.5, hip=(-3 * g, 0, 24 + 4 * g), feet=((14, 9, -36, 0), (14, -9, -36, 0)), lean=1 - 6 * g, head=(30 * (1 - b) + 3 * wave(t, .5), 2 - 13 * g + 1.2 * q(.4), 4 + 1.8 * q(.2, 7)), open=scr(t, .1), lid=.3 * (1 - b), brow=.2 + .8 * b, gaze=(0, .1), hands=((25, 27, 74 + 12 * g + q(.8)), (25, -27, 74 + 12 * g + q(.3))), palm=((1, 0, .2), (1, 0, .2)), grip=(.05, .05), elbow=((-.1, 1, -.6), (-.1, -1, -.6)))
def cam(t): k = ease(t / 2.08); d = .10 * ease((t - G) / .16); aim((-.02 + .05 * k, .18 + .16 * k + d, 1.24), (.02, 2.1, 1.25), 66, 1.85, 4)
if __name__ == '__main__': import world as W; W.run(20, draw, cam, place='church', fill=(1.8, -32, 26))
