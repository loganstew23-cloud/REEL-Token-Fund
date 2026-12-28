"""02: some big fat fluffy fucker comes chasing my shit. Slow-motion hero gallop, then full speed; pigeon runs into the front"""
import world as W; from kit_r1 import *
T0 = 2.25
def draw(t):
    f = max(0, t - 1.7); d = .40 * t + .31 * f * f; x, y = -.30 + .02 * d, 4.5 - d; ph = .42 * t + .35 * f * f + .12      # slow motion first, then he comes
    rundog(x, y, -88 + 2 * wave(t, .4), ph, t, st=.3, head=(-3 + 4 * wave(t, .5), 4 * wave(ph, 1), 5 * wave(ph, 1, .3)), lid=-.35 + 1.2 * blink(t, .95), ear=.45 + .55 * wave(ph, 1, .1), open=.72 + .25 * wave(ph, 1), sway=3.2 * wave(ph, 1, .2))
    u = t - 1.72
    if u > 0:                                                              # the pigeon: from the left edge to the front, looking back
        q = 1.12 * u - .17 * u * u; a = math.radians(-41); turn = 74 - 118 * snap(t, 2.22) + 118 * snap(t, 2.68) - 112 * snap(t, 2.98)
        put('hero', lambda F: pigeon(F, .5, pitch=-6, head=(turn, -2 - 5 * talk(T0 + t)['open'], 6 * wave(t, 3)), wings=(12 + 30 * wave(t, 4.5), 12 + 30 * wave(t, 4.5)), lid=.02, gaze=(0, 0), st=.05, **prun(q / PST), **talk(T0 + t)), -.98 + q * math.cos(a), 1.75 + q * math.sin(a), 0, -41)
    man_bench(t, 1.62, 6.3, -112); boss_stroller(t + 2, -3.0, 9.4, 0, .55); sniffers(t + 2, 1.0, 5.0, 185); far_bull(t); far_lady(t); far_spotty(t); far_shiba(t); far_poop(t)
def cam(t): k = t / 3.5; e = ease(k); aim((.02, -.95 + .06 * k, .46), (-.36 + .23 * e, 4 - 1.2 * k, .47 - .03 * k), 118 - 38 * e, 4.4 - 1.9 * e, 6)
if __name__ == '__main__': W.run(2, draw, cam)
