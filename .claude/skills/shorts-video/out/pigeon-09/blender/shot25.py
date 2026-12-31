"""25: She ain't even open the menu (T0 36.08). Chin on one wing, in love: with ONE feather of the other she shoves the closed menu to the edge and on 'menu' (.90) over it, without a look; it tips and tumbles off the table, his head goes after it, her eyes never leave him"""
from kit_r4 import *
T0 = 36.08; L_ = (.09, 2.90); MY = 2.24; XE = .578; GO = .88; P0 = (-.12, 2.03)
def cam(t): k = ease(t / 1.42); p = .058 * ease((t - .62) / .42); aim((.10 + .05 * k, .60 + .03 * k, 1.27), (.25 + p, 2.4, 1.155), 61 + 1.5 * k, 1.75, 7)
def push(t):
    """where the middle of the menu stands (x in m): little shoves, then over the edge"""
    return .375 + .075 * ease((t - .30) / .14) + .075 * ease((t - .56) / .14) + .055 * ease((t - GO + .04) / .10)
def draw(t):
    m = talk(T0 + t)['open']; guests(t, ((-1.25, 4.6, 0), (1.35, 5.0, 3)), st=.6)
    put('table', lambda F: (rtable(F, 56), [candle(F, p, t, i, h) for i, (p, h) in enumerate((((26, 14, 78), 11), ((-22, -40, 78), 14)))], glass(F, (-8, -41, 78)), dish(F, (12, -12, 78), 24, '#dfe5ee')), 0, TY, 0, -90); put('lchair', lambda F: rchair(F, k=1.15, high=112), L_[0], L_[1] + .10, 0, -90)
    x = push(t); a = t - GO; fr = min(1, a / .22) ** 2.2 if a > 0 else 0; s = max(0, a - .20); roll = 5 * math.sin(26 * (t - .44)) * math.exp(-9 * max(0, t - .44)) * (.44 < t < .60) + 5 * math.sin(26 * (t - .70)) * math.exp(-9 * max(0, t - .70)) * (.70 < t < GO) - 62 * fr - 430 * s
    put('menu', lambda F: menu(F, Tr(0, (x - XE) * 100, .1) @ Sc(1.12)), XE + .34 * s, MY - .10 * s, TOP - .55 * s - 4.9 * s * s, -90, roll=roll)
    rch = ease((t - .04) / .22); out = ease((t - 1.02) / .24); tx = x - .135 + .004 - .05 * (1 - rch) - .10 * out + .01 * wave(t, .8) * out; tz = TOP + .235 + .03 * (1 - rch) + .05 * out
    if a > 0: tx = push(GO + min(a, .06)) - .131 + .03 * min(1, a / .06) - .13 * out
    W2L = lambda X, Y, Z: A3(((L_[1] - Y) * 100, (X - L_[0]) * 100, Z * 100)); tipp = W2L(tx, MY + .01, tz); hand = tipp + A3((-4, -25, 4 + 2 * out)); lov = .5 + .5 * wave(t, .7)
    def f(F, o):
        q = hand + A3((3, 0, 1)); F.tube([q, q * .5 + tipp * .5 + [1.5, 0, 1.8], tipp + [0, -2.5, .3], tipp], (3.0, 3.4, 2.5, .6), '#d08a4a', 8, .5, side=(0, 0, 1), lump=.03, seed=3); F.tube([q * .45 + tipp * .55 + [1.5, 0, 1.7], tipp + [.2, -3.0, .3]], (3.45, 2.6), '#f3e3c0', 8, .5, side=(0, 0, 1), lump=.02, seed=3)      # THE one feather
    lady(t, x=L_[0], y=L_[1], lean=9, st=.05, hands=(tuple(hand), (37, -17, 111 + .5 * lov)), tool=((0, 0, 1), (.25, .35, 1)), head=(-10 + 1.5 * lov, 13, -11 - 3 * lov - 3 * snap(t, GO + .06, .12)), hx=(4, 1.0 * lov), lid=max(.30 - .10 * snap(t, 1.0, .2), .97 * blink(t, .22)), pup=.50 + .10 * ease(t / 1.4), brow=.45, gaze=(-.42, -.42), f=f)
    see = snap(t, .46); dn = snap(t, 1.02, .12); bk = snap(t, 1.30, .10)
    def he(F): o = hero2(F, head=(16 - 38 * see - 16 * dn + 40 * bk, -22 + 20 * see + 24 * dn - 30 * bk - 4 * m, 5 * see - 9 * bk), hx=(1 + 2 * see + 5 * dn * (1 - bk), .5 * wave(t, .9) + 2 * dn * (1 - bk)), lid=max(.36 - .24 * dn * (1 - bk), .95 * blink(t, .40)), gaze=(-.2 * see, 0), open=m, st=.045, puff=1.01 + .02 * wave(t, .9), tuft=.6 * dn * (1 - bk), pitch=-2 + 5 * dn * (1 - bk)); return o
    put('hero', he, *P0, TOP + .012, 38)
if __name__ == '__main__': import world as W; W.run(25, draw, cam)
