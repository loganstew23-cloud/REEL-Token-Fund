"""26: Then they wanted a statue of me. The sculptor whips the sheet off his proud, terrible little pigeon; its eye drops off (T0 51.25)"""
from kit_r5 import *
T0 = 51.25; S = (.29, 2.0, 0, -108)
def cam(t): k = t / 1.67; aim((.06 - .08 * k, .02, 1.36), (.015, 1.70, 1.225), 71 + 6 * k, 1.62, 5.6)
def draw(t):
    x = T0 + t; m = talk(x)['open']; up = ease((t - .62) / .17); fl = max(0, t - .80); back = ease((t - .92) / .28); eye = max(0, t - 1.24)
    st = A3((35, -8, 97 + .5 * wave(t, .9))); tip = st + [0, 0, 40]; hr = tip * (1 - up) + A3((14, -38, 150)) * up; hr = hr * (1 - back) + A3((31, -30, 99)) * back
    def f(F):
        o = person(F, 'sculptor', hip=(0, 1.0 * wave(t, .4), 62.6 + 1.2 * up * (1 - back)), lean=5 - 5 * up + 2 * back, twist=-6 - 8 * up + 8 * back, head=(-6 + 14 * snap(t, 1.0, .2) + 2 * wave(t, .6), 8 - 12 * up + 4 * back, 4 * wave(t, .5) + 6 * back), hands=(tuple(st + [-1, 5, -1]), tuple(hr)), palm=((0, -.25, 1), tuple(A3((.4, .2, -.8)) * (1 - back) + A3((.3, .75, .45)) * back)), grip=(.2, .9 - .75 * back), lid=.05 + .9 * blink(t, .55, 1.45), smile=1.1 + .9 * up, brow=.2 + 1.0 * up, gaze=(-.5 + .6 * snap(t, 1.0, .2), -.35 + .35 * snap(t, 1.0, .2)), st=.24)
        sculpture(F, Tr(*st) @ Rz(-34) @ Sc(1.18), eye) if up > .22 else None
        if fl == 0: cloth(F, Tr(*(hr - [0, 0, 40])), 1 - .7 * up, t, 40, 21)
        elif fl < .7: cloth(F, Tr(*(hr * 0 + A3((14, -38, 150)) - [0, 0, 40] + A3((-150, 60, 210)) * fl - [0, 0, 490 * fl * fl])) @ Ry(-300 * fl), .3 + .6 * ease(fl / .3), t, 40, 21)
    put('sculptor', f, *S)
    put('stand', lambda F: (bx(F, (0, 0, 45), (30, 30, 84), '#c9c2b2', seed=4), bx(F, (0, 0, 89.5), (36, 36, 7), '#d8d2c4', seed=6)), -.30, 1.68, 0, -30)
    look = -40 + 52 * snap(t, .12) - 26 * snap(t, .46) + 26 * snap(t, .82); tl = 14 * snap(t, 1.0); cm = snap(t, 1.40)
    put('hero', lambda F: mayor(F, pitch=-2 * up + .8 * wave(t, 1.1), head=(look * (1 - cm) - 30 * cm, 4 - 5 * m, -tl * (1 - cm)), hx=(2.5 * snap(t, .82) - 2.5 * cm, 1.2 * m), lid=.36 - .30 * snap(t, .82) * (1 - snap(t, 1.40)) + .06 * cm + .9 * blink(t, .5, 1.52), open=m, st=.045), -.30, 1.68, .93, -34)
    stander(t, 'teen', -.62, 4.6, -40, p=.4, hat=beanie); stroll(t, 'jogger', 1.7, 6.0, 178, 1.5, p=.2); stander(t, 'gran', -.1, 6.8, 30, p=.8); birds(t, -1.0, 7.6, 3, seed=4)
if __name__ == '__main__': import world as W; W.run(26, draw, cam)
