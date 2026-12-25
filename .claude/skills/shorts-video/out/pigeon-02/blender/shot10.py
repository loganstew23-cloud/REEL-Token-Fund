"""10: It's warm (.1-.4). It's grass everywhere (1.2-1.6)"""
import world as W; from world import *; from kit_p3 import *
X, Y = -.05, 1.9; C, A, L = (.08, -.35, .40), (0, Y, .325), 122
def props():
    lawn(9000, (-1.1, 1.1), (2.0, 5.5), (.10, .30), 1, w=.006); lawn(3200, (-.42, .42), (1.35, 2.05), (.03, .10), 2, lambda x, y: abs(x - .01) < .12 and 1.72 < y < 1.95); lawn(700, (-.3, .3), (.75, 1.3), (.05, .13), 3)
    grass(tufts(6, (-.95, .95), (2.4, 4.5), (1.1, 1.8), 4) + [(.30, 2.1, 1.0), (-.36, 2.15, 1.0)])
    for i, (x, y, h) in enumerate(((-.30, 2.02, .30), (.26, 2.06, .36), (.36, 2.5, .42), (-.44, 2.6, .42), (-.22, 1.62, .15), (.24, 1.58, .18), (.12, 2.9, .4), (-.12, 1.42, .10), (.33, 1.3, .16))): model('dandelion_01', (x, y, 0), 70 * i, h)
def draw(t):
    sh = pop(t, -.02, .06, .46, .16); w = wave(t, 8.5) * sh                                   # the shake: body, neck and tail against each other
    tn = 1 - 1.75 * snap(t, .84) + 1.75 * snap(t, 1.22) - .34 * snap(t, 2.0)
    hd = -16 * w - 8 * snap(t, .84) + 4 * snap(t, 1.22) - 7 * snap(t, 1.60) + 7 * snap(t, 2.0)
    lid = max(.62 * sh, .32 - .27 * snap(t, .62)); lid = lid if t < 1.98 else .05 + .27 * snap(t, 2.02)
    g = (1, 0) if t < 1.60 else (.15, -1) if t < 2.0 else (.5, .1)
    hp = bird_on(X, Y, 0, turn=tn, rot=5 * w, head=hd, lid=max(lid, .95 * blink(t, 1.10)), gaze=g, tail=14 * w, flap=10 * abs(w), puff=1.12 - .17 * ease((t - .5) / .25) + .05 * abs(w) + .008 * wave(t, .6), bob=1.5 * pop(t, 1.5, .05, .02, .12))
    top = hp(3, -76); bits(t, .10, (top[0], Y - .12, top[2] - .04), n=34, v=1.1); bits(t, .16, (X, Y - .14, .32), n=30, seed=8); k = 1 - ease((t - .10) / .22)      # the last snow on his head and back comes off
    if k > .02: snowcap('hcap', top[0] + .005, Y - .05, top[2] - .04 + .12 * (1 - k), .115 * k, .13 * k, .075 * k)
    L_ = np.array([top[0], top[2]]); p = path(t, (.55, (.40, .80)), (.85, (.26, .70)), (1.12, (.22, .74)), (1.50, L_))      # flutters down, lands on his head feathers
    if t > .5: a = 1 - ease((t - 1.42) / .1); butterfly(p[0] + .012 * wave(t, 3) * a, Y - .10, p[1] - .004 + .016 * wave(t, 5) * a, .55 + .45 * wave(t, 7 if a > .5 else 1.6), .15, 14 * wave(t, 2.2) * a + 8)
    person('moss', -.72, 12, 1.8, **sit(lean=-4 + 5 * wave(t, .3)), armF=40, elbF=-70, armB=40 + 30 * wave(t, .5), elbB=-40, **HIGH); person('sunny', .92, 12, 1.7, flip=True, **sit(lean=-14), armF=130 + 20 * wave(t, .5), elbF=-20, armB=110 + 20 * wave(t, .5, .3), elbB=-20, **HIGH)
def cam(t): k = t / 2.33; aim((C[0] - .10 * k, C[1] + .10 * k, C[2] - .03 * k), (A[0], A[1], A[2] + .005 * k), L, 2.2, 4)
W.run(10, draw, cam, 'woods', props=props)
