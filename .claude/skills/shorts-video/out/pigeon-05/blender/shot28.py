"""28: It was UNC! (T0 52.42). He sits straight up with a big grin, hero falls backwards into the flowers"""
from kit_r5 import *
T0 = 52.42
def draw(t):
    m = talk(T0 + t)['open']; up = track(t, (.12, 0.), (.40, 1.07), (.54, 1.)); f = ease((t - .36) / .26); b = clamp((t - .62) / .2)
    box(); unc(t, up=up, lid=1 - ease((t - .1) / .12) + .9 * blink(t, .95), smile=1.3 * ease((t - .15) / .2), open=.36 * ease((t - .30) / .1), brow=.5, head=(20 * up + 5 * wave(t, .7) * up, -4 * up, 5 * wave(t, .9) * up), hands=(hb(6, -30, 95, up), hb(6, 28, 95, up)), palm=(vb(0, 0, -1), vb(0, 0, -1)), elbow=(vb(.5, -1, .2), vb(.5, 1, .2)), st=.24)
    fl = f * (1 - .6 * clamp((t - .7) / .3)); z = 101 + 16 * math.sin(math.pi * clamp((t - .36) / .30)) + 6 * f - 1.5 * math.sin(math.pi * b)
    put('hero', lambda F: hero(F, .5, z=-17 * f * clamp((t - .5) / .12), pitch=-8 * snap(t, .2) - 88 * f, wings=(24 + 45 * fl * wave(t, 6.5), 24 + 45 * fl * wave(t, 6.5, .1)) if t > .30 else None, feet=((-2 + 24 * f + 5 * f * wave(t, 5), 7, 46 * f), (6 + 18 * f + 5 * f * wave(t, 5, .5), -7, 50 * f)), head=(-30 * (1 - .5 * f), 52 * f - 6 * m, 0), hx=(-3 * snap(t, .2), 0), lid=.36 - .36 * snap(t, .18), st=.05, open=m), *bp(-16 - 17 * f, -8, z), 0)
    if t > .61: put('petals', lambda F: burst(F, (-48, -2, 108), t - .60, 16, 5, 190, 260, 5.5, ('#ffffff', '#ff5aa8', '#ffd24a', '#ff7a4a')), *BOX)
def cam(t): aim((-.42 + .04 * t, .20, 1.72), (-.115, 2.2, 1.22), 53, 2.0, 5)
if __name__ == '__main__': import world as W; W.run(28, draw, cam)
