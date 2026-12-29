"""01: They put unc in the softest nest I ever SEEN! (T0 0). LOOK of the film; shot 37 repeats this framing (look_cam, crowd)"""
from world import *
T0 = 0; HERO = (-9, -6, 101)                                                # box cm: he stands on the shut half
def look_cam(t): k = t / 3.1; aim((1.02 - .05 * k, .72 + .07 * k, 1.66), (.27, 2.2, 1.075), 54 + 2.5 * k, 1.75, 6)
def crowd(t, who=('sister', 'deacon', 'mother', 'cousin'), who2=('niece', 'preacher', 'sister2')):
    """the pews behind"""
    mourners(t, 4.5, who=who, x0=-2.15, dx=.66); mourners(t + 1.3, 5.7, seed=2, who=('niece', 'cousin', 'deacon'), x0=-2.9, dx=.8)
def bird(t, m, **k):
    """hero's act in the box: yells at us, throws the wing at unc on 'nest' (1.66)"""
    p = ease((t - 1.2) / .14) * (1 - ease((t - 2.3) / .2)); turn = -8 + 34 * snap(t, .62) - 34 * snap(t, .95) + 42 * snap(t, 1.2) - 42 * snap(t, 1.95) + 14 * snap(t, 2.5) - 14 * snap(t, 2.85)
    return dict(pitch=-4 - 6 * p + 1.2 * wave(t, 1.1), head=(turn, 3 - 6 * m, 5 * snap(t, 1.95)), hx=(0, 1.6 * m), wings=(-60 + 42 * p + 5 * wave(t, 3) * p, -66) if p > .02 else None, lid=.36 - .26 * snap(t, 1.95) * (1 - snap(t, 2.8)) + .9 * blink(t, .6, 2.05), st=.045, open=m) | k
def draw(t):
    crowd(t); box(); unc(t, st=.22, hip=(0, 0, 63 + .5 * wave(t, .3)))
    put('hero', lambda F: hero(F, .56, **bird(t, talk(T0 + t)['open'])), *bp(*HERO), -48)
if __name__ == '__main__': import world as W; W.run(1, draw, look_cam)
