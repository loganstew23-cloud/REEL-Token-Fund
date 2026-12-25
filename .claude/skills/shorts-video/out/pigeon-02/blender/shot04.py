"""04: I'm a pigeon (.1). We don't migrate (1.0-1.3). That's goose business (2.0-2.5)"""
import world as W; from world import *; from kit_p1 import *
C, A, L = (-.02, -.62, .60), (-.235, 1.18, 1.315), 124; G0, G1 = 1.55, 3.0
def draw(t):
    ch = ease((t - .02) / .22); no = snap(t, .95, .1) - 2 * snap(t, 1.13, .1) + snap(t, 1.33, .1)                    # chest out; a small firm no
    up = snap(t, 1.72, .1); bk = snap(t, 2.68, .1); f = ease((t - 1.8) / .9); us = 1 - up + bk
    H = icebird(t, k=.45, us=min(1, max(0, us - .5 * abs(no))), rot=-3 - 8 * ch + 1.5 * bk, puff=1.10 + .12 * ch + .015 * wave(t, .6), h=9 * ch * us + 5 * no - up * (1 - bk) * (30 - 16 * f), lid=.32 + .10 * ch - .30 * up * (1 - bk) + .22 * snap(t, 2.80, .14) + .5 * blink(t, .6),
                gaze=(.05 + .9 * (1 - us), -.05 - .55 * (1 - us)) , over=lambda F, q: heap(F, 1, .5 * q))
    beakice(H, .62); chips(t, .06, hpt(H, (0, -76), d=.03), 9, .5, size=.008, life=.8, col='#ffffff')
    u = (t - G0) / (G1 - G0)
    if -.1 < u < 1.15:
        for n, (dx, dz) in enumerate(((0, 0), (-.58, .34), (-.62, -.30), (-1.18, .66), (-1.26, -.52))):
            y = 7 + .4 * n; ph = 2.2 * t + .17 * n; hk = max(0, wave(t, 3.1, .23 * n)) ** .6; goose(-1.75 + 4.1 * u + dx, y, 4.95 + dz + .10 * n + .03 * math.sin(6.283 * ph), .80, up=math.sin(6.283 * ph), honk=hk, head=6 * hk, neck=3 * wave(t, 2.2, .3), key=f'g{n}', lid=.12)
    snowcap('cap', -.23, 1.24, .795, .44, .34, .045); flakes(t, box=((-3.5, 3.5), (1.5, 9), (0, 7)))
def cam(t): aim((C[0], C[1] + .03 * t, C[2]), A, L, 1.9, 22)
if __name__ == '__main__': W.run(4, draw, cam, yaw=-72, box=(-.23, 1.24))
