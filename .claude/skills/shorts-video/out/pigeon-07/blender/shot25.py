"""25: Then they said, "Boss, you gotta fire somebody." (T0 46.17, 3.0 s) Two dark suits lean in over the desk from both sides of the hero; left one says 'Boss' (1.03), right one 'you gotta fire', both 'somebody' (2.37); hero looks from one to the other"""
from kit_r4 import *
T0 = 46.17
def cam(t): k = ease(t / 3); aim((-.14 + .20 * k, .30 + .22 * k, 1.27), (0, 2.6, 1.11), 61 + 3 * k, 2.15, 5)
def suitman(t, who, s, a, m, talking, look, p):
    """leans in: a 0..1, both hands on the desk, head to the hero (look 0) or to the other suit (look 1)"""
    x, y, yaw = .50 * s, 3.02, -90 - 13 * s; nod = 5 * m * talking
    def g(F):
        o = person(F, who, **(dict(hip=(-3 + 3 * a, 0, 61 + .4 * wave(t, .4, p)), lean=6 + 24 * a + wave(t, .35, p) + .4 * nod, twist=2 * wave(t, .23, p), hands=(loc(x, y, yaw, (x + .23 - .02 * s, 2.60, TOP + .03)), loc(x, y, yaw, (x - .23 - .02 * s, 2.60, TOP + .03))), palm=((0, 0, -1), (0, 0, -1)), grip=(.12, .12),
            head=(-s * (16 + 30 * look), -14 * a + nod + 1.5 * wave(t, .5, p), 3 * s * look), gaze=(-.55 * s, -.25 * (1 - look)), open=m if talking else 0, brow=.5 * talking, lid=.06 + .9 * blink((t + p) % 2.3, 1.7), st=.21) | dress(who))); extra(F, who, o)
    put(who, g, x, y, 0, yaw)
def draw(t):
    office(t, chair=(0, 3.45), pencil=0, lamp=0); m = talk(T0 + t)['open']; m = min(1, m * (1 + 2.2 * snap(t, 2.36, .04))); q = t > .97; say1, say2 = .97 < t < 1.62 or t > 2.32, t > 1.62; end = ease((t - 2.80) / .12)
    suitman(t, 'suit1', -1, ease((t + .12) / .5), m, say1, end * .8, .2); suitman(t, 'suit2', 1, ease((t - .10) / .5), m, say2, end * .8, 1.1)
    h = -62 * snap(t, .98) + 124 * snap(t, 1.66) - 124 * snap(t, 2.36) + 62 * snap(t, 2.72); up = 1 - snap(t, .30) + snap(t, .98) - snap(t, 2.72)      # looks up at the one who speaks, then dead ahead at us, eyes wide
    put('hero', lambda F: hero7(F, .56, tie=1, sw=4 * wave(t, .9), st=.045, open=0 if q else m, head=(h, -10 * up - 4 * (0 if q else m), 0), roll=1.5 * wave(t, .4), lid=.36 + .9 * blink(t, .55, 1.50, 2.2) - .34 * snap(t, 2.74), puff=1 + .015 * wave(t, .7) - .05 * snap(t, 2.74)), 0, 2.24, TOP, -90)
if __name__ == '__main__': import world as W; W.run(25, draw, cam)
