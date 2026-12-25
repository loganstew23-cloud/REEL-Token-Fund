"""05: But Kevin went to the store (.25-.9) three weeks ago (1.2) and ain't come back (2.0-2.4)"""
import world as W; from world import *; from kit_p1 import *; from kit_q6 import fowl, KC
CUT = 1.94; Y0 = 3.2; C, A, L = (-.30, -.25, .90), (-.14, 3.2, .27), 128; X0 = -.42
def px(t): a = min(t, .80); b = max(0, min(t - 1.22, 9)); return X0 + .40 * a + .10 * max(0, min(t, 1.22) - .8) + 1.05 * b * min(1, .4 + b)
def draw(t):
    if t < CUT:
        x = px(t); ph = x / .17; q = (2 * ph) % 1; bk = snap(t, .84, .1) - snap(t, 1.2, .1); go = 1 - bk; quick = snap(t, 1.24, .1); sw = 9 * math.sin(2 * math.pi * ph) + 16 * pop(t, .84, .1, .06, .3) - 14 * quick
        def ov(F): W.hatted(F, 0, -4 * bk - 1.5); paperbag(F, sw, .92)
        fowl(x, Y0 + .30 * (x - X0), 0, .42, key='kevinb', cast=KC, over=ov, step=ph, bob=1.3 * abs(math.sin(2 * math.pi * ph)), head=(10 - 20 * ease(q / .22) + 20 * ease((q - .45) / .5)) * go + 4 * bk + 6 * quick, turn=1 - 2 * bk, lid=.40 - .33 * bk - .1 * quick, gaze=(1, .1), tail=6 * math.sin(4 * math.pi * ph), puff=1.03, rot=5 * quick)
        st = .085; prints([X0 - .5 + st * n for n in range(60) if X0 - .5 + st * n < x - .01], Y0 - .02 - .30 * X0, 1.0, .30)
        flakes(t, box=((-3.5, 3.5), (1.6, 9), (0, 4)))
    else:
        u = t - CUT; st = .085; prints([X0 - .5 + st * n for n in range(26)], Y0 - .02 - .30 * X0, .40 * (1 - ease((t - 2.15) / .5)) + .03, .30)
        flakes(t, wind=2.6, fall=.5, n=2400, box=((-3.5, 3.5), (1.6, 9), (0, 4)))
        for n in range(9): w = u * 1.5 - .10 * n; cloud(f'wd{n}', -.95 + 1.25 * w, Y0 - .25 + .05 * n, .07 + .05 * math.sin(3 * w + n) + .10 * w * (n % 3) / 2, .06 + .11 * max(0, w), .75 * ease(w / .15) * (1 - ease((w - .75) / .5)), seed=n, glow=.30, sq=.7, col=(.62, .74, .92))
        lk = snap(t, 2.1, .1) - 2 * snap(t, 2.42, .1) + 1.0 * snap(t, 2.7, .1); backhead(t, -.33, .98, .36, look=lk)
def cam(t): aim((C[0] + .02 * t, C[1], C[2]), A, L, 3.4 if t < CUT else 2.4, 9 if t < CUT else 11)
if __name__ == '__main__': W.run(5, draw, cam, yaw=162)
