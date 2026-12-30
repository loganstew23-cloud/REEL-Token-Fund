"""34: Gary, the heart of the film (T0 51.92). Closer, from his other side: feather still on his hair, phone at his ear, one tear. HE says "Damn, I'm sorry, little man" (.50 to 2.06), looks up into the sky on 'little man'"""
from kit_r5 import *
T0 = 51.9167; HIP = (0, 0, 62.6)
def draw(t):
    m = talk(T0 + t)['open'] if t > .48 else 0; sigh = snap(t, .02, .5) - snap(t, .52, .5); up = ease((t - 1.52) / .32); sh = .5 * wave(t, 6.5) * snap(t, .9, .3) * (1 - snap(t, 2.0, .3))
    head = (13 - 5 * up, 9 - 11 * up - 2 * sigh + 3 * snap(t, 1.24, .2) * (1 - up), 5 + 3 * snap(t, 1.24, .3) + sh * .5); lean = 5 - 2 * up - 1.5 * sigh; H, _ = headM(HIP, lean, 0, head)
    def g(F):
        gary(F, t, HIP, lean, 0, head, hat=None, open=.5 * m, round=.25, lh=(25, 24, 74 + sigh), lpalm=(-.9, -.35, .1), lgrip=.5, lid=min(1, .26 - .14 * up + .7 * blink(t, .34, 1.22, 2.2)), gaze=(-.25 * up, -.65 + 1.15 * up), smile=-.45 + .35 * up, brow=1, st=.2)
        A = Rz(20) @ Ry(58) @ Rx(10) @ Sc(1.95); fedora(F, Tr(*(A3((25, 24, 74 + sigh)) - ap(A, (3.5, 12.0, 8.4)))) @ A)
        for s in (1, -1): F.tube([ap(H, (8.35 - .1 * abs(a), s * (3.25 + a), -.62 - .10 * (1 - a * a))) for a in (-1.0, -.4, .3, .9)], (.05, .17, .20, .05), '#c4dcea', 6, M=None, lump=0, mat='wet')      # wet lower lids
        u = clamp((t - .62) / 1.55); v = u * u * (3 - 2 * u) * .75 + .25 * u                                                    # one tear: swells, then rolls down over the cheek
        if t > .25:
            P = [(8.45, 3.7, -.8), (8.05, 4.1, -2.0), (7.9, 4.7, -3.6), (7.3, 5.0, -5.2), (6.7, 4.7, -7.0), (6.2, 4.1, -8.6)]; x = v * 4.99; i = int(x); p = A3(P[i]) + (A3(P[i + 1]) - A3(P[i])) * (x - i); p = on_face('gary', p, sml=-.3, brow=1) * [1.012, 1.012, 1]; k = ss(.25, .7, t); F.blob(ap(H, p), (.9 * k, 1.1 * k, 1.65 * k), '#9fdcff', 2, .0, mat='wet')
        pfeather(F, Tr(*ap(H, (3.6, -.6, 13.4))) @ Rz(70) @ Ry(8 + 2 * wave(t, .6)) @ Rx(-38 + 4 * wave(t, .8)), 1.05)
    put('gary', g, 0, 2.2, 0, -100)
def cam(t): k = t / 2.42; aim((.16 - .05 * k, .74 + .08 * k, 1.30), (-.005, 2.2, 1.35), 80 + 4 * k, 1.25, 4)
if __name__ == '__main__': import world as W; W.run(34, draw, cam, place='street')
