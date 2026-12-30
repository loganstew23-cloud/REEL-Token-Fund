"""33: So I fired everybody else. (T0 62.50, 1.92 s) the whole office marches out past the hero with boxes and plants on 'everybody' (.82): boss in front with a cactus, the bearded man carries his chair on his head. Hero waves. Kevin types at the back"""
from kit_r6 import *
T0 = 62.50
def draw(t):
    floor(); back('win', 5.6, t, n=5, w=900); side(-1, 3.4, w=1200, y=3.0); side(1, 3.0, w=1200, y=3.0); m = talk(T0 + t)['open']; Y = -62; c, s = math.cos(math.radians(Y)), math.sin(math.radians(Y))
    def go(who, d, lane, f=None, p=0, **k):
        """d = place in the row (m behind the boss), lane = sideways"""
        stroll(t, who, .0 - d * c + lane * -s, 2.95 - d * s + lane * c, Y, .74, .34 if d < 1.2 else .45, 22, p, f, name='p' + who, **k)
    B = 1.6 * wave(t, 1.9)
    go('boss', 0, .10, lambda F, o: cactus(F, Tr(27, 0, 74) @ Sc(1.05)), .1, hands=((27, 8.5, 80), (27, -8.5, 80)), palm=((0, -1, 0), (0, 1, 0)), head=(-6 + 8 * wave(t, .4), -4, 0), smile=.3)
    go('bigman', .90, -.02, lambda F, o: with_M(F, Tr(3, 0, 207 + B) @ Rx(180) @ Sc(.92), lambda: swivel(F, 40 * wave(t, .5), '#ffc52e')), .55, hands=((4, 21, 161 + B), (4, -21, 161 + B)), palm=((0, 0, 1), (0, 0, 1)), head=(6 * wave(t, .5), 3, 0), brow=.7)
    go('water', 1.10, .66, box_(), .3, **BOXH); go('hr', 1.75, .98, box_(), .9, smile=.9, **BOXH)
    go('gran', 1.75, -.48, lambda F, o: with_M(F, Tr(30, 0, 58), lambda: plant(F, .85, 3)), .2, hands=((30, 12, 70), (30, -12, 70)), palm=((0, -1, 0), (0, 1, 0))); go('chart', 2.3, .40, box_(), .7, **BOXH); go('teen', 2.1, -1.05, box_(), .4, **BOXH)
    kevindesk(t, 1.18, 4.0, -100, h=104, s=.70)
    [put('lamp%d' % i, lamp, x, y, 2.18, 90) for i, (x, y) in enumerate(((-.75, 3.6), (.95, 3.6), (.1, 4.9)))]
    # the hero on a desk in front, waves them off
    put('ds', lambda F: desk(F, 90, 60, 82), -.32, 1.02, 0, -90); wv = ease((t - .36) / .12); a = 58 + (24 * wave(t, 3.1)) * ease((t - .5) / .2)
    put('hero', lambda F: hero7(F, .56, tie=1, sw=5 * wave(t, 1.2), st=.045, pitch=-2, wings=(-56, lerp1(-50, a, wv)), head=(lerp1(-8, 34, snap(t, .28)) - 34 * snap(t, .80) + 38 * snap(t, 1.36), 2 - 5 * m, 6 * snap(t, .82) * (1 - snap(t, 1.36))), hx=(0, 1.5 * m), lid=.36 + .9 * blink(t, .80, 1.36), open=m), -.19, .96, .82, -72)
def cam(t): k = t / 1.92; aim((.06 + .06 * k, -.66 + .05 * k, 1.42), (.05 + .02 * k, 2.4, 1.10), 54 + 2 * k, 2.4, 7)
if __name__ == '__main__': import world as W; W.run(33, draw, cam)
