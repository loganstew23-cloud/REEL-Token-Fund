"""28: bitch, you talking to a pigeon (T0 41.67, 1.67 s). Hero close on the giant desk with a receiver that is bigger than he is, scolds into it, then turns to us on 'pigeon' (1.07), dead face; behind him the professor still shouts upside down on a TV and a cow glides by on its back"""
from kit_r4 import *
T0 = 41.67; RC = Tr(-9, 24, 33) @ Rx(7) @ np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]) @ Sc(2.25)
def cam(t): k = t / 1.67; e = ease((t - .95) / .3); aim((.16 - .10 * k, .42 + .08 * e, 1.22), (.055 - .01 * k, 2.1, 1.105 + .01 * e), 80 + 3 * k, 1.62, 9)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(0, 2.25); moons(t, -1.55, 14, 3.9, 52, 2.75, .2); u = snap(t, 1.03, .12); n = snap(t, .08) - snap(t, .30) + snap(t, .47) - snap(t, .68)
    def h(F):
        hbird(F, .56, y=12 * wave(t, .6), hroll=15 + 7 * wave(t, 1.2) + 5 * u, pitch=-4 - 3 * n * (1 - u), wings=(22 + 7 * n * (1 - u), -52 - 6 * n), head=(42 * (1 - u) + 3 * u, -4 + 9 * n * (1 - u), 10 * n * (1 - u)), hx=(3 * n * (1 - u), -3 * u), lid=.16 + .28 * u + .56 * blink((t - 1.36) / 1.9, 0), st=.04, puff=1.10 - .06 * u, **talk(T0 + t))
    put('hero', h, -.03, 2.05, DTOP, -86)
    def r(F): F.M = Tr(0, 0, 0) @ Rx(1.5 * n); bigrec(F, RC)
    put('rec', r, -.03, 2.05, DTOP, -86)
    put('ph', lambda F: phone(F, (0, 0, 0), RED, 1.25, off=1), -.33, 2.30, DTOP, -70); a = ap(RC, (0, -12, 2)); put('cord', lambda F: cord(F, (a[0] - 5, a[1] - 3, 3), (-22, -26, 5), 22, 1.5, '#8a1512'), -.03, 2.05, DTOP, -86)
    def T(F): H = tv(F, np.eye(4), 'brain', '#18a08a', .34, open=.35 + .55 * abs(wave(t, 1.7)), brow=.9, head=(12 * wave(t, .8), 0, 180 + 8 * wave(t, 1.3))); wildhair(F, H); glasses(F, H, '#23242e')
    put('tvb', T, -.44, 3.4, 1.20, -80)
    fcow(t, 'cow', 1.0 - .80 * t, 4.6, 1.97 + .05 * wave(t, .5), 186, .60, pitch=6 - 8 * t, roll=172 + 10 * t, turn=30, nod=-10, lid=.2)
if __name__ == '__main__': import world as W; W.run(28, draw, cam)
