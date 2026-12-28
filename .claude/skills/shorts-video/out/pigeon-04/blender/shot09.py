"""09: Lady hollered, "He's alive!" (T0 18.08) Auntie's arms fly up, the hat jumps off her head on ALIVE and sits down crooked"""
from kit_r2 import *
T0 = 18.08
def lips(t):
    k = (.86, .93, 1.02, 1.10, 1.16, 1.24, 1.36, 1.46, 1.54, 1.68, 1.80); f = lambda *v: float(np.interp(t, k, v))      # HE-Z a-LI-I-V
    return dict(open=f(0, .55, .50, .22, .50, 1, .95, .70, .22, .08, 0), round=f(0, 0, 0, 0, .1, 0, 0, 0, .25, .1, 0), smile=f(.1, .9, 1.0, .7, .3, .2, .4, .9, .3, .5, .7))
def draw(t):
    up = ease((t - .22) / .16); sh = 1 + .10 * math.exp(-max(0, t - .38) * 9) * math.sin(max(0, t - .38) * 40) * (t > .38); w = (t > .38) * math.sin(2 * math.pi * 3.1 * t) * (.4 + .6 * snap(t, 1.1)); hop = 26 * max(0, 4 * (u := clamp((t - 1.18) / .50)) * (1 - u)); tl = 11 * ease((t - 1.3) / .35)
    al = snap(t, 1.14); dip = 3 * math.sin(math.pi * clamp((t - .08) / .2)) + 2.0 * math.sin(math.pi * clamp((t - 1.02) / .14))
    A = lambda s: mixp((17, 11 * s, 97), ((15, 39 * s, 150 + 5 * al + 4 * w * s)), up * sh)
    def f(F): o = person(F, 'auntie', hip=(0, .8 * w, 62.6 - dip + 1.5 * al), lean=5 - 7 * up + 3 * al, twist=2.5 * w, hands=(A(1), A(-1)), palm=(mixp((-1, -.3, 0), (1, -.12, .15), up), mixp((-1, .3, 0), (1, .12, .15), up)), grip=(.5 - .42 * up,) * 2, elbow=((-.3, 1, -.7), (-.3, -1, -.7)), head=(-10 + 13 * snap(t, .20) + 3 * w, 6 - 9 * up - 5 * al + 2 * snap(t, 1.55), 3 * w), lid=.16 * (1 - snap(t, .14)) + .95 * blink(t, 1.86), brow=1.0 * snap(t, .14) + .25 * al, gaze=(.15, -.05), st=.2, **lips(t)); church_hat(F, Tr(0, 0, hop) @ o['head'] @ Ry(-.16 * hop) @ Rx(tl), '#ffd21f')
    put('auntie', f, .0, 2.0, 0, -80)
    # the square behind her: one walks on till she yells and jumps round, one runs off, birds take off
    j = snap(t, .98); hp = 7 * math.sin(math.pi * clamp((t - .98) / .28)); tt = min(t, 1.0); stander(t, 'tourist', .72, 4.6, 20 - 130 * j, hip=(0, 0, 62.4 + hp), feet=((0, 9, hp, 8 * (hp > 0)), (0, -9, hp, 8 * (hp > 0))), brow=1.1 * j)
    stroll(t, 'teen', -.42 - .1, 5.6, 172, .7, p=.4, hat=beanie, head=(70 * snap(t, .5), 0, 0))
    for i in range(4): a = t - .42 - .07 * i; up_ = max(0, a); put('pg', lambda F: pigeon(F, .42, wings=(50 * wave(t, 5.5, i * .3),) * 2 if a > 0 else None, legs=a < .05, pitch=-14 * (a > 0), st=.12), .30 + .24 * i + (1.5 + .2 * i) * up_, 6.4 + .3 * i, .02 + 1.5 * up_, 12 + 6 * i, cast=(.95, .9, .92))
def cam(t): k = ease(t / 2.0); z = ease((t - 1.1) / .25); aim((.06, -.35, 1.18), (.0, 2.0, 1.41 + .03 * z), 78 + 2.5 * k + 1.5 * z, 2.2, 3.2)
if __name__ == '__main__': import world as W; W.run(9, draw, cam)
