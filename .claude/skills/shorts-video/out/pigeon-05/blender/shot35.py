"""35: New church, same box. (T0 63.83) the same box rolls in, unc parks it on 'box' (1.11) and pats the lid like a good car"""
from world import *; from kit_r6 import *
T0 = 63.83
def draw(t):
    p = min(t, 1.11); a = 1.11; d = .95 * (1 - (p / a)) ** 1.35; hit = max(0, t - 1.11); jolt = math.exp(-hit * 9) * math.sin(hit * 38) * (t > 1.11); X = -.12 - d; at = (X, 2.25, 0, 0)
    put('box', lambda F: (coffin(F, lid=0, flowers=0, wheels=1), spray(F, (-66, 0, 98), .7)), *at, )
    ph = (1 - d / .95) * .95 / (stride(17) / 100) + .35; w = pose(walk(ph, 17, lift=5)); sl = snap(t, 1.02, .16)
    if sl > .5: w = dict(hip=(0, 0, 62.6 + .3 * wave(t, .6)), feet=((2, 9, 0, 0), (-3, -9, 0, 0)), lean=5)
    pat = abs(math.sin(math.pi * (t - .91) / .20)) * 11 * (.91 < t < 1.51)          # three pats, the first lands on 'box'
    # he walks behind the box, right hand on the lid the whole way
    def u(F):
        o = person(F, 'unc', **(w | dict(twist=-34, lean=6, hands=((8, 30, 66 + 3 * wave(t, 1)), (13, -36, 96.5 + pat)), palm=(None, (.1, .1, -1)), grip=(.45, .06), head=(-44 + 12 * snap(t, .55) - 16 * snap(t, .95), 1 + 7 * snap(t, .95), 3 * wave(t, .8)), lid=.14 + .9 * blink(t, .35, 1.4), smile=.95, brow=0, gaze=(-.2, 0), st=.22))); suit(F, o['torso'], fork=1)
    put('unc', u, X + .33, 2.25 + .60, 0, 0)
    skid = 9 * ease((t - 1.11) / .16); wob = 10 * jolt
    def f(F): hero(F, .56, pitch=-3 + wob * 1.6 + 1.2 * wave(t, 1.3), head=(-30 + 34 * snap(t, .28) - 30 * snap(t, .62) + 14 * snap(t, 1.25), 2 - wob, 0), wings=(30 + 25 * jolt, 22 - 25 * jolt) if 1.12 < t < 1.36 else None, lid=.36 + .6 * blink(t, .5, 1.3), st=.045, open=talk(T0 + t)['open'])
    put('hero', f, *bp(-37 + skid, -8, 101, at), -58)
    for i, (x, y, who, c) in enumerate(((-1.35, 4.4, 'sister', 1), (-.62, 4.45, 'cousin', 0), (.10, 4.4, 'niece', 1), (.78, 4.42, 'mother', .8), (1.4, 4.45, 'deacon', 0))): sitter(t, who, x, y, -90 + 4 * (i % 3) - 4, .45, .43 * i, name=f'm{i}', cry=c)
    row(4.42, 400)
def cam(t): k = t / 1.58; aim((-.30 + .10 * k, .05 + .05 * k, 1.58), (-.055, 2.4, 1.235), 74 + 3 * k, 2.25, 4)
if __name__ == '__main__': import world as W; W.run(35, draw, cam, place='church3', fill=(1.1, -32, 26), sun=(1.6, 45, -40), strength=.6)
