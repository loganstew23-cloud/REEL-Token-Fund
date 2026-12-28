"""01: SIX YEARS I been shitting on this statue! (T0 0). LOOK of the film; shot 33 repeats this framing"""
from world import *
T0 = 0
def look_cam(t): k = t / 2.6; aim((.05 - .05 * k, -.45 + .06 * k, 1.72), (-.03, 2.30, 2.40 - .01 * k), 116 + 3 * k, 2.75, 7)
def crowd(t):
    """the busy square behind"""
    put('lamp', lamp_post, -.80, 5.2, 0, 0)
    put('kevin', lambda F: kevin(F, .46, head=(-62 + 26 * snap(t, .7) - 30 * snap(t, 1.9), 14, 0), hx=(0, .5 * wave(t, .8)), lid=.42 + .5 * blink(t, 1.1), st=.08), -.80, 5.2, 2.76, -42, cast=KEVIN)
    for i in range(3): put('fly', lambda F: pigeon(F, .4, z=0, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), 1.9 - 1.5 * t + .5 * i, 8.5 + .5 * i, 3.75 + .22 * i + .1 * t, 172)
    stroll(t, 'tourist', 1.5, 7.2, 186, .75, p=.2); stroll(t, 'teen', -1.9, 9.0, 8, 1.0, hat=beanie); stander(t, 'gran', 1.5, 5.6, 150)
def draw(t):
    x = T0 + t; crowd(t); m = talk(x)['open']; k = ease((t - 1.36) / .10); squat = math.sin(math.pi * clamp((t - 1.05) / .5)); base(*MAN[:2], 0, MAN[3]); turn = -34 * snap(t, .12) + 12 * snap(t, 1.0) + 26 * snap(t, 1.62) - 24 * snap(t, 2.1); got = {}
    def f(F):
        o = statue(F, t, st=.24, lid=1); splat(F, o['head'], head_field(WHO['stoneman']), (8.2, -1.0, 5.6), r=2.3, k=k, drip=.7 + .5 * ease((t - 1.5) / 1.0)); got['p'] = on_head(o, 1.0, 12.9)
        if 1.22 < t < 1.37: u = (t - 1.22) / .15; drop(F, ap(o['head'], (8.9 + .9 * (1 - u), -1.2, 12.5 - 7.5 * u)), 2.0)
    put('man', f, *MAN); p = wpt(got['p'], *MAN)
    put('hero', lambda F: hero(F, .5, z=-7 * squat, pitch=-4 - 7 * squat + 1.2 * wave(t, 1.1), head=(turn, 4 - 5 * m, 4 * snap(t, 1.62)), hx=(0, 1.2 * m), tail=-14 * squat, lid=.34 - .24 * snap(t, .1) * (1 - snap(t, 1.0)) + .3 * squat + .9 * blink(t, 2.02), feet=((-3, 6, 0), (6, -6, 0)), st=.045, open=m), p[0], p[1], p[2] - .012, -58)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
