"""06: So I got on the app (T0 8.00, 1.33 s). Same kerb, rain over: a phone bigger than he is leans on the suitcase. He looks at it with one eye, then the other, pecks it on 'app' (.82): it lights up pink and orange, the badge pops up; total trust"""
from kit_r1 import *
T0 = 8.0; HIT = .82; K = KERB / 100; PX, PY = .17, 2.02
def cam(t): k = t / 1.33; aim((-.22 + .06 * k, .42 + .08 * k, .60), (.0, 2.0, .405), 76 + 4 * k, 1.5, 6)
def draw(t):
    kerb(1.98); case_stand(PX + .19, PY + .15, K, -24); lamppost(-.62, 3.7, 2.2, yaw=20)
    puds(1.98, (-20, -34, 34, 10), (40, -40, 22, 7))
    on = 1 if t >= HIT else 0; a = t - HIT; pop = on * (1 - math.exp(-9 * a) * math.cos(22 * a)) if on else 0; kn = bounce(t, HIT, 4, 5, 9)
    put('fone', lambda F: bigfone(F, k=3.3, on=on, badge=pop), PX, PY, K, -128, tilt=-9 + kn)
    p = pecks(t, HIT); m = talk(T0 + t)['open']; e1 = snap(t, .06) * (1 - snap(t, .36)); e2 = snap(t, .36) * (1 - snap(t, .64)); tr = snap(t, HIT + .20, .16)
    def h(F):
        o = hero(F, .5, pitch=4 - 9 * min(0, p) * -1 + 20 * max(0, p) - 4 * tr, head=(-20 + 34 * e1 - 40 * e2 - 4 * max(0, p) + 2 * tr, -4 + 10 * min(0, p) * -1 + 16 * max(0, p) - 7 * tr + 1.5 * wave(t, 1), 16 * e1 - 14 * e2 + 15 * tr), hx=(4 + 6 * min(0, p) + 11 * max(0, p), -2 * max(0, p) + 1.5 * tr), lid=max(.36 - .33 * tr, .9 * blink(t, .60), .7 * max(0, p) * (a < .04)), gaze=(0, .15 * tr), open=m * (1 - max(0, p)), puff=1 + .03 * wave(t, .8) + .04 * tr, st=.045, tuft=1.6 * tr, tail=8 * max(0, p) + 5 * wave(t, 1.2))
        i0 = len(F.P); [drop(F, A3((20, 6 * s_, 34)) * .5 + A3((0, 0, -((t * 1.1 + s_ * .4) % 1) ** 2 * 26)), .5) for s_ in (1, -1) if t < .7]
    put('hero', h, -.215, 1.90, K, 6)
    lamp_set('pink', (PX - .03, PY - .06, K + .42), (-.12, 1.88, .46), 7.5 * on * (1 + .25 * math.exp(-9 * max(0, a)))); lamp_set('oran', (PX - .03, PY - .06, K + .14), (-.18, 1.86, .30), 4.5 * on)
    if on: hearts(a + 5, PX + .03, PY - .10, K + .42 - .12, n=4, seed=3, k=.42 * ease(a / .3), w=.16)
if __name__ == '__main__': W.run(6, draw, cam, place='night', strength=.95, expo=-.05, props=lambda: (lamp_setup('pink', (1, .22, .50), .22), lamp_setup('oran', (1, .30, .06), .22)))
