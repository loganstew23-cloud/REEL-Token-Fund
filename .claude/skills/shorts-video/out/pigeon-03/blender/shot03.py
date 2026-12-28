"""03: Full speed! Tongue out! Side close-up; he gallops round the camera, the camera pans with him"""
import world as W; from kit_r1 import *
T0 = 5.75; R = 2.25; V = 2.35
def th(t): return -80 + math.degrees(V * t / R)                            # compass angle of the dog
def draw(t):
    a = math.radians(th(t)); ph = V * t / RUN * 1.25 + .3; tg = ease((t - 1.12) / .22); op = .55 + .12 * wave(ph, 1) + .33 * tg
    rundog(R * math.sin(a), R * math.cos(a), -th(t), ph, t, st=.24, k=.8, head=(-20 - 20 * ease((t - 1.1) / .3), 3 * wave(ph, 1), 5 * wave(ph, 1, .3)), open=op, lid=-.3 - .25 * tg + 1.2 * blink(t, .7), gaze=(-.35 * tg, 0), ear=.75 + .35 * wave(ph, 1, .1), wind=dict(side=-1, back=.15 + .85 * tg, L_=6 + 9 * tg))
    P = lambda c, r: (r * math.sin(math.radians(c)), r * math.cos(math.radians(c)))
    man_bench(t, *P(-68, 6.8), -35); boss_stroller(t, *P(-50, 6.6), 25, .6); sniffers(t, *P(-31, 4.9), 30); far_lady(t, *P(-17, 6.4), 250); far_spotty(t, *P(-9, 5.2), 160); far_bull(t, *P(9, 4.6), -110)
    jogger(t, *P(-4, 7.6), -8, 2.0); far_poop(t, *P(33, 5.6), 200); far_shiba(t, *P(38, 4.9), 150); far_lady(t, *P(52, 7.0), 170)
def cam(t): a = math.radians(th(t) + 14.5 + 2 * wave(t, .4)); aim((0, 0, .80), (R * math.sin(a), R * math.cos(a), .82), 80 + 10 * ease((t - 1.05) / .3), R - .15, 5)
if __name__ == '__main__': W.run(3, draw, cam)
