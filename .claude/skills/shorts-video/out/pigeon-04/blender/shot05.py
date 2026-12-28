"""05: Then he pulled out a notebook (T0 9.50). The stone hand goes behind the lapel and comes out with a fat red notebook"""
from kit_r1 import *
T0 = 9.50
def book(F, M, k=1.0):
    """shut fat notebook in the yz plane of M, front cover +x, 17 wide (y), 22 high (z), centre 0"""
    M = M @ Sc(k); bx(F, (0, 0, 0), (6.4, 15.6, 20.6), '#f3ecd8', M, seed=2)
    for i in range(4): bx(F, (-2.4 + 1.5 * i, -.4 + .3 * (i % 2), -.3), (.35, 16.2, 20.9), '#cfc4a4', M, seed=i)
    for x in (-3.7, 3.7): bx(F, (x, 0, 0), (1.0, 17.4, 22.4), '#d0342a', M, seed=4)
    F.tube([(0, 8.2, -11), (0, 8.2, 11)], 4.0, '#a5241e', 9, .4, M, seed=2, lump=.01); bx(F, (4.4, -4.6, 0), (.5, 1.5, 22.8), '#22242c', M); [bx(F, (.8 * j, -8.6, 6 - 5 * j), (.4, 3.4, 2.4), c, M) for j, c in enumerate(('#ffd23a', '#3ac0ff', '#7be04a'))]
def cam(t): k = ease(t / 1.5); aim((.62 - .10 * k, .55 + .05 * k, 1.42 + .03 * k), (.02, 2.25, 1.70 + .02 * k), 90 + 6 * k, 1.75, 7)
def bg(t):
    stroll(t, 'poopman', -1.9, 6.6, 15, .8, p=.2); stander(t, 'auntie', -.9, 7.6, 235, hat=church_hat); stroll(t, 'jogger', .6, 8.0, 172, 1.6, p=.5); birds(t, -1.4, 5.0, 4, seed=7)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3]); inn = snap(t, .02, .22); out = ease((t - .36) / .22); show = ease((t - .62) / .20); thud = math.exp(-max(0, t - .84) * 9) * (t > .84) * math.sin((t - .84) * 38)
    hip = (0, 0, 62.5 + .25 * wave(t, .45)); tw = 6 * inn - 14 * out; head = (12 * inn - 14 * show, 12 * inn - 16 * show, 4 * inn - 7 * show); T = Tr(*hip) @ Rz(tw) @ Ry(1); got = {}
    B0, B1, B2 = ap(T, (21, 5, 12)), ap(T, (24, 5, 38.5)), ap(T, (37, 1, 34)); C = track(t, (.34, B0), (.58, B1), (.84, B2)) + A3((0, 0, 2.0 * thud)); yaw = float(track(t, (.36, [-6 + 6]), (.58, [-6]), (.84, [8]))[0]); M = Tr(*C) @ Rz(yaw) @ Ry(1 - 7 * show) @ Rx(-4 * (1 - out) + 9 * show - 5 * thud)
    grab = ap(M, (1.0, -9.5, -6)); P = track(t, (0, (24, -19, 98)), (.24, ap(T, (24, -4, 30)))) if t < .34 else None
    P = mixp(ap(T, (24, -4, 30)), grab, ease((t - .30) / .18)) if P is None else P
    def f(F):
        o = statue(F, t, st=.24, hip=hip, twist=tw, head=head, lid=.12 + .85 * blink(t, .5) + .25 * inn * (1 - show), brow=.8 * show, gaze=(-.2 * show + .3 * inn * (1 - show), -.5 * inn * (1 - show) + .55 * show), smile=.7 * show, wipe=SKIN, hands=((3, 23, 72), tuple(P)), palm=((0, -1, .2), (-1 + .4 * out, .9 * out, .1)), elbow=((-.3, 1, 0), (-.1, -1, -.75)), grip=(.5, .3 + .25 * out)); i0 = len(F.P)
        fl = ease((t - .60) / .14); dp = 11.5 - 8.5 * fl; L_ = o['torso'] @ Tr(15 + dp / 2 + .5 * inn, 5, 13); bx(F, (0, 0, 0), (dp, 20.5, 23), '#8f8f8f', L_, seed=3); bx(F, (.4, 0, 11.6), (dp + 1, 21.5, 2.4), '#a4a4a4', L_, seed=2); [F.blob((dp / 2 + .8, 8.0 * e, 11.4), (1.0, 1.3, 1.3), '#c8c8c8', 1, .02, L_) for e in (1, -1)]; stone(F, i0)
        if t > .345: book(F, M)
        crumbs(F, t, .40, ap(T, (20, 2, 30)), 9, 4); crumbs(F, t, .84, C, 8, 6); got['p'] = on_head(o, 0, 12.9)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); look = snap(t, .42)
    put('hero', lambda F: hero(F, .5, pitch=4 + 24 * look + 1.0 * wave(t, 1.0), head=(12 - 30 * look, 18 + 40 * look, -14 * snap(t, 1.0)), hx=(7 * look, -36 * look), tail=18 * look, lid=.36 - .2 * snap(t, .9) + .6 * blink(t, .3), feet=((-3, 7, 0), (5, -7, 0)), st=.06, open=talk(T0 + t)['open']), p[0], p[1], p[2] - .012, -72)
if __name__ == '__main__': import world as W; W.run(5, draw, cam)
