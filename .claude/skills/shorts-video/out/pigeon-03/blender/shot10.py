"""10 Then he picked it up (.1-.9), and he KEPT it (1.25-2.0)"""
import world as W; from world import *; from kit_r2 import *; T0 = 20.75
def draw(t):
    u = ease((t - .08) / .62); h = ease((t - 1.22) / .24); b = wave(t, .8); sq = 1.5 * math.sin(math.pi * clamp((t - 1.42) / .3)); rock = h * 3.5 * wave(t - 1.4, .9)
    hz = 34 + 5 * u + 6 * h; lean = 30 - 18 * u - 3 * h
    p0, p1, p2 = A3((44, -20, 26)), A3((36, -33, 92)), A3((22, -5, 81))                                    # knot of the bag: ground, face, chest
    k = p0 + (p1 - p0) * u + (p2 - p1) * h + [0, 0, 1.2 * b * u * (1 - h)]
    lo = A3((36, 22, 48)); lh = lo + (k + [6.5, 5, -11] - lo) * h
    face = dict(smile=.4 + .38 * u, brow=.12 * u, lid=.14 + .5 * h * snap(t, 1.4, .25) + .85 * blink(t, .82), gaze=(-.25 * u * (1 - h), -.3 + .2 * u))
    put('poopman', lambda F: (person(F, 'poopman', hip=(-12, 0, hz), lean=lean, twist=rock, feet=((12, 17, 0, 0), (-2, -15, 0, 12)), foot_yaw=(16, -16), hands=(lh, k + [0, 0, 3]), palm=((-h, -1 + .6 * h, .1), (0, 1, -.15)), grip=(.3 + .25 * h, .9), head=(-33 * u + 20 * h, 24 - 18 * u + 12 * h, -4 * u - 13 * h + rock), st=.2, **face), bag(F, k, 2.1 + .12 * sq, '#a6de2c')), .15, 2.05, 0, -88)
    s1 = snap(t, .15, .3); s2 = snap(t, 1.35, .2)
    put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'sit'), wag=.5 * wave(t, 1.6), head=(38 * s1 - 62 * snap(t, 1.72, .14) , 8 - 20 * s1 + 8 * s2, 15 * s2 - 12 * snap(t, 1.72, .14)), open=.3 * (1 - s2), tongue=.6 * (1 - s2), lid=.10 + .28 * s2 + .85 * blink(t, .6, 1.7), ear=.2 + .3 * s1 - .5 * s2, st=.22), -.40, 1.62, 0, -62)
    sniffers(t, 1.25, 5.8, 160); fluffy(t, -2.8, 8.8, 3, v=1.4, k=.75); bull(t, -.95, 5.4, -40); lady(t, 1.75, 8.0, 205); stroll(t, 'jogger', -2.4, 7.4, -8, 1.0)
def cam(t): k = t / 2.25; aim((-.06 + .03 * k, -.10 + .10 * k, .98), (-.05 + .03 * k, 1.95, .76 + .06 * k), 60 + 6 * k, 1.75, 5.6)
if __name__ == '__main__': W.run(10, draw, cam)
