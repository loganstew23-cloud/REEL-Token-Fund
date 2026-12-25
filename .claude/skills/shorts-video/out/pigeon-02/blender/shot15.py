"""Then they eyes go red, and they forget how to blink."""
import world as W; from world import *; from kit_p4 import *; from kit_q6 import fowl
Y = 4.6; HS, HJ = 1.75, 1.76; LAND, UP, W1 = 1.02, 1.18, 1.86
def draw(t):
    red = ease((t - .12) / .6); ro = wave(t, .3); BOB = 0
    F_ = dict(HIGH, red=1.35 * red, lid=.42 - .30 * red, eye=1.55 + .25 * red, gaze=(1, 0), mouth=.1, brow=.5 + .9 * red, smile=.6, blush=.5)
    s = man('sunny', -.245 + .004 * ro, Y, HS, head=2 + 1.5 * ro, lean=2, **F_)
    j = man('jay', .215 + .004 * ro, Y, HJ, flip=True, head=3 - 1.5 * ro, lean=2, **F_)
    n = [s['at'](headp(s, 8.6, -6.6), 0), j['at'](headp(j, 8.6, -6.6), 0)]
    mx = (n[0][0] + n[1][0]) / 2; mz = max(n[0][2], n[1][2]) + .012
    # butterfly lands on both noses
    u = min(1, max(0, (t - .10) / (LAND - .10))); e = 1 - (1 - u) ** 2; fl = abs(wave(t, 7)) if u < 1 else .5 + .5 * wave(t, .9)
    if t > .10: butterfly(mx + .22 * (1 - e) * math.cos(4 * u), n[0][1] - .02, mz + .24 * (1 - e) + .02 * math.sin(9 * u) * (1 - u), .135, .35 + .65 * fl)
    # him, up between them
    k = ease((t - UP) / .22) + .08 * math.sin(math.pi * min(1, max(0, (t - UP - .16) / .2))); a, b, c = snap(t, 1.50), snap(t, 1.74), snap(t, 2.40); wv = ease((t - W1) / .12) - ease((t - 2.36) / .12)
    turn = 1 - 2 * a + 2 * b - 2 * snap(t, W1) + 1.74 * c
    fowl(-.10, Y - .30, .24 + .60 * k + .06 * wv, head=(-16 + 10 * c) * k, lid=max(.18 + .14 * c, blink(t, 1.40, 1.64, 1.95, 2.28)), turn=turn, gaze=(1 - .8 * c, -.45 + .45 * c), flap=-wv * (74 + 34 * wave(t, 5.2)), far=None)
def cam(t): aim((0, 0, 1.5), (-.005, 4.6, 1.50), 244 + 5 * t, 4.5, 11)
draw = primed(draw, 1.2)
if __name__ == '__main__': W.run(15, draw, cam, 'woods')
