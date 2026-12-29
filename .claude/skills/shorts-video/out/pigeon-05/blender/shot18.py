"""18: I stood my ass UP (1.02), blanket and all: a lump on the coffin grows into a ghost, higher and higher; the robber freezes in the aisle"""
from kit_r3 import *; from shot19 import scared
T0 = 35.42; P = (-14, -8, 97.5)
def draw(t):
    box(); unc(t, st=.34, hip=(0, 0, 63 + .5 * wave(t, .3)))
    a = ease((t - .28) / .16); b = ease((t - .70) / .16); c = ease((t - 1.0) / .18); d = ease((t - 1.55) / .2); up = .16 * a + .22 * b + .42 * c + .10 * d + .04 * ring_out(t, 1.18, 1, 3, 5); tall = .30 + up + .012 * wave(t, .9); fl = 1.75 - .75 * up / .8 + .12 * wave(t, .8)
    turn = 16 * wave(t, .7) * (1 - c) + 26 * snap(t, 1.32) - 40 * snap(t, 1.72) + 14 * snap(t, 2.1); m = talk(T0 + t)['open'] if t > 1.0 else 0
    put('g', lambda F: (spook(F, open=m, t=t, turn=turn, tall=tall * 1.15, flare=fl, beak=1, lean=2 * wave(t, 1.3)), up > .3 and ghost_feet(F, (8, 7, 0), (10, -7, 0))), *bp(*P), -76)
    guy(t, 3.85, x=-1.0, st=.32, hip=(0, 0, 63 - 3 * c), lean=6 - 12 * c + wave(t, .6), head=(-8 + 20 * c + 2 * c * wave(t, 9), 4 - 4 * c, 0), lid=.9 * blink(t, .4, 1.75), brow=-.8 + 1.9 * c, hands=((20 + 4 * c, 27, 74 + 32 * c + c * wave(t, 8)), (20, -30, 84)))
    row(4.5, 200, -1.25); row(5.45, 330, -.9)
    for i, (w, x, y, dl) in enumerate((('sister', -1.02, 4.5, 0), ('cousin', -1.55, 4.5, .1), ('mother', -.30, 5.45, .06), ('deacon', -.95, 5.45, .16), ('niece', -1.6, 5.45, .2))): scared(t, i, w, x, y, ease((t - 1.02 - dl) / .16))
def cam(t): k = ease(t / 2.3); u = ease((t - .9) / .6); aim((.36 - .10 * k, .10, 1.34 - .10 * k), (-.17, 2.15, 1.19 + .10 * u), 72 - 5 * u, 2.05, 4.5)
if __name__ == '__main__': import world as W; W.run(18, draw, cam, place='church', fill=(1.6, -32, 26))
