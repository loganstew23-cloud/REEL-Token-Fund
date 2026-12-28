"""21: Got his ass"""
import world as W; from world import *; from kit_r5 import *
T0 = 51.6667; O = (.46, .86, 0); BW = 170; PY = 66
def draw(t):
    tk = talk(T0 + t); n = ss(.78, .88, t) - ss(.90, 1.04, t); st_ = .5 - .5 * math.cos(2 * math.pi * 1.25 * (t + .2))
    put('hero', lambda F: hen(F, 1, head=(-34 + 38 * snap(t, .08), -3 - 4 * tk['open'] + 15 * n, 5 * snap(t, .08) + 1.5 * wave(t, .8)), hx=(2 * n, -3 * n), lid=clamp(.40 + .10 * n + .9 * blink(t, .10), 0, 1), gaze=(.1, 0), tail=5 * max(0, wave(t, 2.2)), st=.045, **tk), *wpos(O, BW, (48, 12, SHOE)), BW + PY)
    hR = (50 - 2 * st_, 18 - 6 * st_, 56.5 - 1.0 * st_); hL = (18, 36, 60)
    def man(F):
        bench(F); person(F, 'oldman', hip=(-9, 0, 53), lean=58, twist=14, feet=((42, 11, 0, 0), (12, -15, 0, 0)), hands=(hL, hR), grip=((.5, .5, .5, .6, .6), (.12, .55, .7, .8, .6)), palm=((0, 0, 1), (0, 0, -1)), head=(20, 16, 5), st=.3, smile=2.0, lid=.2)
        bread(F, Tr(hL[0], hL[1], hL[2] + 3.6) @ Rz(20) @ Sc(1.2))
    put('bench', man, *O, BW)
    sniffers(t + 1, -.75, 4.4, 20)
    put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'run', t * 2.2), wag=wave(t, 3), open=.6, st=.45), -.2 + 1.0 * t, 6.6, 0, 0)
    put('lady', lambda F: person(F, 'lady', twist=8 * wave(t, .5), hands=((34, 26, 120 + 12 * wave(t, .9)), None), palm=((0, 0, 1), None), grip=(.2, .4), head=(0, 6, 0), smile=.6, st=.45), .35, 7.6, 0, 200)
def cam(t): k = t / 1.17; aim((-.12 + .02 * k, -.32 + .05 * k, .47), (-.03, .74, .365 + .01 * k), 74 + 5 * k, 1.0, 5)
if __name__ == '__main__': W.run(21, draw, cam)
