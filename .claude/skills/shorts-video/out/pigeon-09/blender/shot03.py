"""03: See, Denise put me out (T0 3.42, 1.75 s). Home in the blue sky: he stands on the front rim of the nest, Denise shoves him, takes a run-up and kicks him out on 'out' (1.26); he flies right at us with the same dull face, his little suitcase after him"""
from kit_r1 import *
T0 = 3.42; OUT = 1.26; NX = -.06; RIM = HZ - .06 + .155; HX, HY = .115, 2.12; DX, DY = -.30, 2.21
def cam(t): k = ease(t / OUT); a = max(0, t - OUT); f = snap(t, OUT, .3); aim((.16 - .06 * f, .42 + .08 * k, 2.99 + .02 * k), (-.06 + .09 * f, 2.3, 2.84 + .02 * k), 75 + 6 * k - 9 * f, max(.60, 1.62 - 2.25 * a) if a else 1.66, 8)
def draw(t):
    home(nest=0); put('nest', lambda F: twignest(F, r=40), NX, 2.33, HZ - .06, -90)
    m = talk(T0 + t)['open']; sh = snap(t, .06, .10) * (1 - snap(t, .24, .22)); wu = ease((t - .70) / .36) * (1 - snap(t, OUT - .08, .09)); ki = snap(t, OUT - .08, .09) * (1 - ease((t - OUT - .20) / .28)); a = max(0, t - OUT); fl = a > 0; post = ease((t - OUT - .30) / .15)
    ln = .15 * ki - .055 * wu + .07 * sh; yw = -16; c, s_ = math.cos(math.radians(yw)), math.sin(math.radians(yw)); hop = .012 * abs(wave(t, 3.2)) * (1 - wu) * (1 - ki) * (t < .70)
    th = snap(t, OUT + .10, .08) * (1 - ease((t - OUT - .26) / .2))
    put('denise', lambda F: denise(F, pitch=-4 + 10 * sh - 18 * wu - 30 * ki, wings=(24 + 40 * wu + 30 * ki - 60 * sh + 30 * th, 25 + 30 * wu + 45 * ki + 60 * th + 14 * wave(t, 2.2)), feet=((-2 - 4 * ki, 7, 0), (6 - 26 * wu + 34 * ki, -7, 9 * wu + 34 * ki)), head=(-22 + 4 * wave(t, 1.1) + 10 * wu + 12 * ki, 4 + 6 * sh + 22 * ki - 2 * wu, 8 * wu - 6 * ki), hx=(6 * sh + 6 * ki - 3 * wu, 2 * ki), lid=.10 + .25 * wu + .15 * post, gaze=(.1, -.1), st=.05, puff=1.10 + .06 * wu), DX + ln * c, DY + ln * s_, RIM - .005 + hop, yw)
    wob = bounce(t, .10, 9, 2.6, 5); lk = snap(t, .54) * (1 - snap(t, .92))
    if not fl:
        put('hero', lambda F: hero(F, .5, pitch=8 * sh + wob, wings=(30 + 60 * wave(t, 6), 30 + 60 * wave(t, 6)) if .12 < t < .42 else None, head=(-40 + 6 * snap(t, .08) * (1 - snap(t, .4)) - 72 * lk, -6 * sh - .8 * wob + 3, 0), hx=(2 * m, 0), lid=.36, open=m, puff=1 + .02 * wave(t, .8), st=.045, gaze=(0, 0)), HX + .02 * sh, HY, RIM, -34)
    else:
        e = ease(a / .22); y = HY - 2.12 * a + .35 * a * a; x = HX + .30 * a * math.exp(-5 * a) + .02 * e * a
        put('hero', lambda F: hero(F, .5, pitch=-26 * math.exp(-6 * a) + 8 * a, roll=16 * a, wings=(48 + 30 * wave(a, 5), 40 + 30 * wave(a, 5, .15)), feet=((8 + 6 * wave(a, 5), 10, 4), (0 - 6 * wave(a, 5), -10, 8)), head=(-40 * (1 - e) - 4 * e, 22 * math.exp(-7 * a) - 5, -10 * a), hx=(-5 * math.exp(-8 * a), 0), lid=.36, open=m, puff=1.03, st=.045), x, y, RIM + .62 * a - 1.75 * a * a, -34 - 50 * e)
    b = t - OUT - .13
    if b < 0: put('case', lambda F: suitcase(F, Tr(0, 0, 14.5) @ Sc(.35)), -.10, 2.42, HZ, 8)
    else: put('case', lambda F: suitcase(F, Tr(0, 0, 7) @ Sc(.38)), -.10 - .02 * b, 2.36 - 2.1 * b, HZ + .30 + 1.55 * b - 2.4 * b * b, 8 + 200 * b, tilt=110 * b, roll=40 * b)
    feathers_(t, .10, (HX - .1, 2.12, RIM + .22), n=3, seed=3, fall=.45, k=.3); feathers_(t, OUT, (HX - .15, 2.12, RIM + .20), n=13, seed=6, v=(1.3, .8, 1.2), k=.34, name='f2', cols=('#8f9bb8', '#5d6884', '#c4cbe0', '#a07a86'))
    poof(t, OUT, (HX - .15, 2.08, RIM + .16), r=2.3, n=16, spread=20, life=.30)
if __name__ == '__main__': W.run(3, draw, cam, place='cloud')
