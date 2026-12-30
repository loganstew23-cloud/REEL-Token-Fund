"""20: Lady by the water told me everybody's business. (T0 37.08, 2.58 s) Lady with the big earrings whispers behind her hand to the hero on top of the cooler; he leans in more and more, eyes wide on 'business' (2.08), the cooler goes mad with bubbles"""
from kit_r4 import *
T0 = 37.08; CO, CZ = (.24, 2.30), .83                                    # cooler scaled: bottle top z 1.18
LX, LY, LYAW = -.34, 2.40, -62
def crowd(t, seed=0):
    floor(); back('win', 5.6, t, x=.3, top=300); put('rim', lambda F: bx(F, (0, 0, 0), (700, 5, 12), '#ffffff'), .3, 5.52, 2.99, 0); side(-1, 2.6, 'wall', y=2); side(1, 2.8, 'wall', y=2)
    cubes(t, 5.0, 3, seed=1); stroll(t, 'chart', 1.7, 3.5, 180, v=.5, p=.3); stander(t, 'poopman', 1.15, 3.75, -130, p=.6)
    put('pl', lambda F: plant(F, 1.5, 3), -1.15, 3.3, 0)
def water(t, bub=1, boil=0, k=CZ):
    def f(F):
        cooler(F, t, 0); Q_ = np.random.RandomState(5).uniform(size=(24, 3))                                                      # own bubbles: they rise along the inside of the glass
        for i in range(7 + int(17 * boil)): u = (t * (.5 + .5 * Q_[i, 0]) + Q_[i, 1]) % 1; a = -1.25 + 2.5 * Q_[i, 2]; r = (1.0 + i % 4 * .45) * (1 if i > 6 else .7 + .3 * bub) * math.sin(math.pi * min(1, .15 + u)) ** .5; F.blob((15.0 * math.cos(a), 15.0 * math.sin(a), 107 + 27 * u), (r * .6, r, r), '#ffffff', 1, .02)
    put('wc', f, *CO, 0, -80, k=k / 100)
def cam(t): k = ease(t / 2.58); aim((-.02 + .05 * k, .55 + .22 * k, 1.40), (-.05, 2.3, 1.33), 66 + 3 * k, 1.75, 4)
def draw(t):
    crowd(t); m = talk(T0 + t)['open']; w = snap(t, 2.06); lean = .25 * ease(t / .3) + .35 * ease((t - .7) / .25) + .4 * ease((t - 1.45) / .25); water(t, .6 + lean, w)
    psst = wave(t, 2.6) * (t < 2.1)
    def l(F):
        o = person(F, 'water', **(dict(hip=(0, 0, 63 + .4 * wave(t, .5)), lean=9 + 2 * lean + .6 * psst, twist=3 * wave(t, .3), hands=(loc(LX, LY, LYAW, (.13, 2.222, 1.03)), loc(LX, LY, LYAW, (-.205, 2.085, 1.285 + .004 * psst), .04)), palm=((-.1, 1, 0), (-.88, .47, 0)), grip=(.12, .0), elbow=((-.3, .3, -1), (-.3, -.8, -.7)),
            head=(22 + 2 * psst, -10 + 2 * psst, -5), gaze=(.5 - 1.1 * snap(t, 1.0) + 1.1 * snap(t, 1.42), .1), round=.35 + .2 * psst, lid=.08 + .9 * blink(t, .5, 1.75), brow=.3, st=.2) | dress('water'))); extra(F, 'water', o)
    put('lady', l, LX, LY, .04, LYAW)
    put('hero', lambda F: hero7(F, .54, sw=5 * lean * wave(t, .9), st=.045, open=m, pitch=4 + 17 * lean - 14 * w, head=(18 * (1 - w) * lean + 34 * w, 10 * lean - 12 * w - 4 * m, 14 * lean * (1 - w)), hx=(5 * lean * (1 - w), 5 * w), lid=.36 + .9 * blink(t, .62, 1.38) - .36 * w, puff=1 + .1 * w, feet=((-4, 7, 0), (4, -7, 0))), CO[0] + .01, CO[1], 1.18, -150 + 22 * w)
if __name__ == '__main__': import world as W; W.run(20, draw, cam)
