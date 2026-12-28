"""25: Second law, see first law. The bread rises round him up to the neck, he does not mind (T0 49.33)"""
from kit_r5 import *
T0 = 49.33; P = (0, 2.15, 1.0); LAND = (.02, .10, .42, .78, 1.12, 1.42)
H = heap(4, 6, lambda l: LAND[l], (3, 0, 100), rings=((.18, 6), (.31, 8), (.45, 12)), dz=5.6)
H0 = heap(9, 1, lambda l: -9, (0, 0, 84), slope=.8, rings=((.42, 12), (.56, 14), (.72, 16)))
RAIN = [(-.2 + .07 * i, (x, y, -20), 47 * i, 0, 20 + i) for i, (x, y) in enumerate([(-62, 170), (58, 120), (-34, 230), (80, 210), (30, 160), (-75, 120), (46, 260), (-50, 190), (70, 140), (-25, 140), (36, 220), (-80, 220), (60, 180), (-42, 130), (24, 250), (85, 160), (-64, 240)] * 2)]
def cam(t): k = t / 1.92; aim((.05 - .05 * k, .30, 1.52), (.0, 2.15, 1.325 + .02 * k), 108 + 14 * k, 1.8, 6)
def draw(t):
    x = T0 + t; m = talk(x)['open']; sink = ease((t - .5) / .9); jig = sum(math.exp(-abs(t - a) * 16) * (t > a) for a in LAND)
    put('pod', lambda F: podium(F), P[0], P[1] - .06, 0, -90)
    turn = -30 * snap(t, .1) + 34 * snap(t, .43) - 16 * snap(t, .93) + 20 * snap(t, 1.43)
    bop = math.exp(-max(0, t - 1.60) * 7) * (t > 1.60)
    def f(F):
        o = mayor(F, pitch=1.0 * wave(t, 1.1), z=.7 * jig - 2.5 * bop, head=(turn, 5 - 5 * m + 10 * (snap(t, .1) - snap(t, .43)), 6 * snap(t, .93) - 6 * snap(t, 1.43) + 3 * bop), hx=(0, 1.2 * m + 3 * sink), tip=-4 * jig, lid=.36 + .9 * blink(t, .72) + .2 * snap(t, 1.62, .1), open=m, st=.045); c = ap(o['head'], (-.30, 0, 1.78)) + [0, 0, 1.6]; loaf(F, t, 1.60, c, 84, 1, 5, 12)
    put('hero', f, P[0], P[1] + .03, P[2], -80)
    loaves('floor', t, H0, P[0], P[1]); loaves('heap', t, H, P[0], P[1] + .03, spin=.8, side=300); loaves('rain', t, RAIN, 0, 2.5, k=1.05, spin=.7, top=3.4)
    cheer(t, 'auntie', .66, 4.4, -112, -1, p=.3, hat=church_hat); cheer(t, 'cop', -.70, 4.9, -64, -1, p=.7, f=1.7, hat=police_cap); cheer(t, 'gran', -.1, 6.4, -96, -1, p=.1); stroll(t, 'tourist', 1.7, 6.6, 176, .6, p=.2)
if __name__ == '__main__': import world as W; W.run(25, draw, cam, place='hall')
