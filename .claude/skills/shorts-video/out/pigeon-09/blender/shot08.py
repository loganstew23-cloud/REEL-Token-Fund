"""08: A motherfucking hawk (T0 10.25, 1.58 s). His profile picture: the life size cardboard hawk whips up with a flash (.27); behind the empty hole he searches; on 'hawk' (1.07) his own small serious face pops through, second flash; one cardboard wing gives up"""
from kit_r1 import *
T0 = 10.25; UP = .27; POP = 1.07; K = KERB / 100; BY = 2.02
def cam(t): k = ease(t / 1.0); z = ease((t - POP + .10) / .24); flash(t, UP, POP + .04, base=-.05, amp=1.5); aim((-.12 + .10 * k, .34, .74 + .10 * z), (.0 + .11 * z, 2.02, .69 + .06 * z), 53 + 2 * k + 9 * z, 1.66, 7)
def draw(t):
    kerb(1.98); lamppost(-.70, 4.1, 2.2, yaw=20)
    u = clamp(t / UP); up = -86 * (1 - u ** 1.7) + (bounce(t, UP, 7, 3.2, 6) if t > UP else 0); up += bounce(t, POP, 3.5, 4, 7); sg = ease((t - POP - .14) / .16); sag = 48 * sg + (bounce(t, POP + .30, 11, 3.0, 5) if t > POP + .30 else 0)
    put('board', lambda F: boardhawk(F, sag), 0, BY, K, -90 + 3 * wave(t, .5), tilt=-up * -1)
    m = talk(T0 + t)['open']; pop = snap(t, POP - .06, .10)
    if t > UP - .02:
        s1 = snap(t, .40) * (1 - snap(t, .62)); s2 = snap(t, .62) * (1 - snap(t, .86)); dn = snap(t, .86) * (1 - pop); cx = -.055 * s1 + .06 * s2; cz = -.03 * s1 + .015 * s2 - .07 * dn - .10 * (1 - snap(t, .36, .1))
        def h(F): o = hero(F, .6, pitch=-4, head=(-26 * s1 + 30 * s2 + 0 * pop + 3 * wave(t, .7) * pop, 2 - 5 * pop + 3 * bounce(t, POP + .04, 1, 4, 6), 10 * s1 - 12 * s2), hx=(17 + 1.2 * m, -1 + 1.5 * bounce(t, POP, 1, 4, 6)), lid=max(.36 - .12 * pop, .9 * blink(t, .74)), gaze=(0, 0), open=m, puff=.98, st=.045, tuft=.7 * pop, legs=False)
        put('hero', h, cx, BY + .248 + .14 * (1 - pop), K + .80 - .525 + cz, -90)
if __name__ == '__main__': W.run(8, draw, cam, place='night', strength=.95, expo=-.05)
