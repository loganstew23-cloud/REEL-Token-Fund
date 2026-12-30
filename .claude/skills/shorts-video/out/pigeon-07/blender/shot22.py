"""22: Two weeks later, I'm the damn boss. (T0 41.08, 2.33 s) Hero rises behind the giant desk like on an elevator, big red chair, gold tie; the old boss puts her glasses on him on 'boss' (1.66)"""
from kit_r4 import *
T0 = 41.08; BX = (-.60, 3.12, .0); BYAW = -72; CH = (0, 2.92); GT = 1.62
def rise(t): u = clamp((t - .08) / 1.0); return -40 + 62 * ease(u) + 2.0 * math.exp(-9 * max(0, t - 1.08)) * math.sin(34 * max(0, t - 1.08))
def cam(t): k = ease(t / 2.33); aim((.22 - .10 * k, .30 + .12 * k, 1.20), (-.17, 2.9, 1.10), 70 + 3 * k, 2.55, 4)
def draw(t):
    up = rise(t); office(t, up=up, pencil=0, chair=CH, lamp=0); m = talk(T0 + t)['open']; g = snap(t, GT, .10); hz = seat(up); out = {}
    def h(F):
        o = hero7(F, .56, tie=1, sw=3 * wave(t, .8), st=.045, open=m, head=(-22 * snap(t, 1.22) + 22 * snap(t, 1.78), -4 * snap(t, .5) - 5 * m, 0), hx=(0, 1.5 * m), lid=.36 + .9 * blink(t, .7, 1.95) - .2 * snap(t, 1.24) + .2 * snap(t, 1.8), puff=1 + .07 * snap(t, 1.8))
        out['h'] = o['head']; g > .5 and bird_glasses(F, o['head'])
    put('hero', h, CH[0], CH[1] - .06, hz, -88)
    # old boss: holds the glasses by one temple, brings them to his face, lets go, claps her hands together
    a, b = ease((t - .75) / .80), ease((t - 1.78) / .30); w0, w1, w2 = A3((-.42, 2.85, 1.12)), A3((-.17, 2.80, seat(22) + .50)), A3((-.46, 2.86, 1.06)); w = w0 + (w1 - w0) * a + (w2 - w1) * b
    def p(F):
        o = person(F, 'boss', **(dict(hip=(0, 0, 62.6 + .4 * wave(t, .5)), lean=6 + 5 * a - 4 * b, twist=4 * wave(t, .2), hands=(loc(*BX[:2], BYAW, w), loc(*BX[:2], BYAW, w2 + [-.10, -.02, 0])), palm=((0, -1, -.1), (0, 1, -.2)), grip=(.75 - .5 * b, .4), head=(14 + 4 * wave(t, .3), 2 + 6 * b, 3 * b), gaze=(.2, 0), smile=.8 + .4 * b, lid=.08 + .9 * blink(t, .6, 1.9), st=.22) | dress('boss'))); boss_extra(F, o, 0)
    put('boss', p, BX[0], BX[1], 0, BYAW)
    if g <= .5: put('gls', lambda F: bird_glasses(F, Sc(8.7)), w[0] + .10, w[1] - .02, w[2] - .02, -80)
if __name__ == '__main__': import world as W; W.run(22, draw, cam)
