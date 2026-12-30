"""32: Damn, I couldn't do that to Kevin. (T0 60.42, 2.08 s) hero and Kevin side by side on the desk, long look, the hero's beak shakes and his eye goes wide and wet, on 'Kevin' (1.52) the wing goes round him, Kevin tips against him"""
from kit_r6 import *
T0 = 60.42; H = (-.17, 2.02, TOP); K = (.135, 1.88, TOP)
def draw(t):
    office(t, chair=(.95, 3.1), spin=20 * wave(t, .1), pencil=0); m = talk(T0 + t)['open']; hug = ease((t - 1.40) / .16); q = clamp((t - .30) / .2) * (1 - snap(t, .74)); sh = q * wave(t, 9)
    look = snap(t, .14); aw = snap(t, .84) * (1 - snap(t, 1.22)); w0 = lerp1(-66, 7, hug) + 3 * hug * wave(t, 2)
    def h(F):
        o = hero7(F, .56, tie=1, sw=6 * wave(t, .8) + 8 * hug * wave(t, 2.2), st=.045, pitch=-1 - 2 * hug, roll=3 * wave(t, .5) + 6 * hug, wings=(w0, -66) if t > 1.38 else None, head=(58 * look - 58 * aw, 3 + 1.2 * sh - 5 * m, 10 * snap(t, 1.5) + 2 * sh), hx=(0, .5 * sh + 1.5 * m), lid=.36 - .30 * snap(t, .30) + .16 * aw + .9 * blink(t, .86, 1.24), gaze=(.3 * look, .1 * sh), open=max(m, q * (.10 + .10 * wave(t, 9.5))))
        u = clamp((t - .62) / .9); 0 < u < 1 and F.blob(ap(o['head'], (.78, .66, -.12)) + [1.0, 0, -13 * u * u], (.8, .8, 1.2), '#bfe4ff', 1, .02, mat='wet')
    put('hero', h, *H, -86)
    def tip(F, o):                                                          # the hero's feathers come round his far shoulder
        if hug > .55:
            e = ease((hug - .55) / .45); [F.tube([ap(o['body'], p) for p in ((-2, 23, 15 - 6 * j), (14, 20.5, 13 - 6.4 * j), (22, 13 + 6 * (1 - e), 11 - 6.6 * j))], (2.6, 3.0, 1.3), ('#5d6884', '#454e68', '#7d87a3')[j], 7, .5, seed=j) for j in range(3)]
    tp = {}
    def kf(F, o): tp['o'] = o
    kevin(t, *K, -94, s=.52, st=.045, f=kf, roll=-1 - 6 * hug, pitch=3, puff=1.10 - .04 * hug, head=(-46 * snap(t, .34) + 46 * snap(t, 1.0) - 40 * snap(t, 1.62), 7 - 3 * snap(t, 1.62), -9 * snap(t, 1.62)), lid=.62 - .22 * snap(t, 1.62) + .4 * blink(t, .36, 1.02, 1.64))
    put('tip', lambda F: tip(F, tp['o']), *K, -94); put('mg', lambda F: mug(F, (0, 0, 0), 15, '#ffffff', 1), .30, 1.76, TOP, -90)
def cam(t): k = t / 2.08; aim((-.03 + .05 * k, .58 + .07 * k, 1.19), (.012, 2.0, 1.03), 66 + 4 * k, 1.42, 7)
if __name__ == '__main__': import world as W; W.run(32, draw, cam)
