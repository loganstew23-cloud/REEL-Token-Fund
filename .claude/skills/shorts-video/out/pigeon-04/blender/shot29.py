"""29: Then something warm hit me on the head (T0 59.50). He is a statue. A thump on the hat, then the splat. Only his eyes move"""
from kit_r6 import *
T0 = 59.5; HIT = 1.0
def cam(t): k = t / 2.08; aim((-.12 + .03 * k, 1.40 + .04 * k, 1.90), (.0, 2.25, 1.915 + .004 * k), 108 + 4 * k, .74, 9)
def draw(t):
    m = talk(T0 + t)['open']; monument(); th = math.exp(-7 * (t - .3)) * math.sin(24 * (t - .3)) if t > .3 else 0; hb = math.exp(-9 * (t - HIT)) * math.sin(22 * (t - HIT)) if t > HIT else 0; up = snap(t, .42) - snap(t, .80) + .9 * snap(t, 1.22) - .5 * snap(t, 1.8)
    def f(F):
        o = boss(F, sp=dict(k=ease((t - HIT) / .10), drip=.4 + .9 * ease((t - HIT) / .9)), pitch=.5 * wave(t, .5), hx=(0, -1.6 * max(0, th) - 2.0 * max(0, hb)), head=(-6, 1.5 * th + 5 * max(0, hb) , 0), tip=3 * th, gaze=(-.25 * snap(t, .42) + .3 * snap(t, 1.8), 1.5 * up), lid=.40 - .16 * up + .5 * clamp(hb * 1.6) + .9 * blink(t, .2, 1.66), open=m)
        if HIT - .16 < t < HIT + .01: u = (t - HIT + .16) / .17; drop(F, ap(o['head'], (.98 - .08 * u, -.42, 1.9 - 1.2 * u)), 1.35)
    put('hero', f, *MAYOR_AT)
    stroll(t, 'jogger', -1.0, 8.0, 5, 1.5, p=.3); stroll(t, 'lady', 1.7, 7.2, 184, .8); birds(t, .9, 7.5, 3)
if __name__ == '__main__': import world as W; W.run(29, draw, cam)
