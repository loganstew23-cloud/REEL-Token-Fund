"""06: He been counting, 2,104 (T0 11.00). Pages full of tally marks fly by, he licks the pencil, then taps the last page and is proud of it"""
from kit_r1 import *
T0 = 11.0
def cam(t): k = ease(t / 3.33); aim((-.34 + .16 * k, .50 + .06 * k, 1.78), (.015, 2.15, 1.64 + .01 * k), 90 + 9 * k, 1.52, 9)
def bg(t):
    stroll(t, 'teen', 2.3, 6.8, 178, 1.0, p=.4, hat=beanie); stander(t, 'poopman', -.75, 6.6, 60); stroll(t, 'lady', -2.6, 8.2, 8, .9, p=.1); birds(t, .9, 5.6, 5, seed=3)
    put('fly', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2),) * 2, legs=False, st=.12), 3.2 - 1.5 * t, 8.0, 3.1 + .1 * t, 175)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3]); lick = ease((t - .46) / .16) * (1 - ease((t - .86) / .16)); pt = ease((t - 1.24) / .13); tap = sum(math.exp(-((t - a) / .045) ** 2) for a in (1.40, 1.80, 2.20)); proud = snap(t, 1.36, .2); up = ease((t - 2.45) / .2)
    hip = (0, 0, 62.5 + .25 * wave(t, .45)); head = (10 - 10 * lick - 6 * proud + 3 * wave(t, .4) * proud, 14 - 16 * lick - 8 * proud - 5 * up, 4 * proud + 5 * snap(t, 2.4, .2)); T = Tr(*hip) @ Rz(-4) @ Ry(1); H = hmat(hip, 1, -4, head); got = {}
    f0 = clamp((t - .02) / 1.16) * 6; turn = f0 % 1 if t < 1.18 else 0                  # six pages go over, the last one stays
    C = ap(T, (35, -1, 36.5)) + A3((0, 0, .8 * wave(t, .6) - 1.2 * tap + 1.5 * proud)); M = Tr(*C) @ Rz(-12) @ Rx(-3 + 5 * proud) @ Ry(58) @ Rz(180); k = 1.34       # pages look at us and a little up; writing stands upright for the reader
    spot = ap(M, (-4.4 * k, -8.2 * k, 1.0 * k)); n = unit(M[:3, 2]); tongue = ap(H, (10.6, -.3, -7.2)); hold = ap(M, (-1 * k, 13.0 * k, -2.0)); away = A3((44, -22, 100))
    tip = mixp(mixp(away, tongue, lick), spot + n * (1.0 + 3.2 * (1 - min(1, tap + .15))), pt); axis = unit(mixp(unit(A3((.75, -.62, -.15))), unit(A3((.62, -.55, -.50))), pt)); tail = tip + axis * 21; g = tip + axis * 11
    def f(F):
        o = statue(F, t, st=.23, hip=hip, twist=-4, head=head, lid=.10 + .85 * max(blink(t, 1.2), blink(t, 2.75)) + .22 * lick, brow=.7 * proud, gaze=(-.15 + .1 * proud, -.75 * (1 - lick) * (1 - proud) + .1 * proud + .6 * up), open=.36 * lick, tongue=1.2 * lick, smile=.95 * proud, wipe=SKIN, hands=(tuple(hold), tuple(g - axis * 0 + A3((0, -1.5, -1.5)))), palm=((.35, -1, .25), (-.35, .75, -.25)), elbow=((-.3, 1, -.5), (-.1, -1, -.6)), grip=(.45, .85))
        pages(F, M, turn, k, int(clamp((t - 1.38) / .22, 0, 1) * 5) if t > 1.38 else 0, int(f0)); pencil(F, tip, tail, 1.25)
        got['p'] = on_head(o, 0, 12.9)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); d = snap(t, .10); nose = snap(t, 1.62)
    put('hero', lambda F: hero(F, .5, pitch=26 * d + 8 * nose + 1.0 * wave(t, 1.0), head=(-10 * d + 16 * snap(t, .7) - 14 * snap(t, 1.62) + 10 * snap(t, 2.5), 40 * d + 14 * nose, 14 * snap(t, 1.0) - 22 * snap(t, 2.0)), hx=(8 * d + 3 * nose, -37 * d - 6 * nose), tail=20 * d, lid=.36 - .3 * nose + .8 * max(blink(t, .6), blink(t, 2.3)), feet=((-3, 7, 0), (5, -7, 0)), st=.055, open=talk(T0 + t)['open']), p[0], p[1], p[2] - .012, -84)
if __name__ == '__main__': import world as W; W.run(6, draw, cam)
