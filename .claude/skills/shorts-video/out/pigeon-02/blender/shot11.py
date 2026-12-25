"""11: And don't nobody here (.2-.9) own a shoe (1.15-1.4)"""
import world as W; from world import *; from kit_p3 import *
Y = 1.75; SX, SH = .245, .64
def props():
    lawn(8000, (-1.0, 1.0), (2.25, 5.0), (.08, .24), 1, w=.006); lawn(3600, (-.48, .52), (1.2, 2.1), (.03, .08), 2, lambda x, y: 1.52 < y < 1.72); lawn(700, (-.35, .4), (.55, 1.15), (.04, .11), 3); grass(tufts(4, (-.9, .9), (2.5, 4.2), (1.1, 1.6), 2))
    for i, (x, y, h) in enumerate(((-.05, 2.2, .3), (-.30, 1.42, .16), (.10, 1.36, .13), (.02, 2.6, .4))): model('dandelion_01', (x, y, 0), 70 * i, h)
def draw(t):
    pk = pop(t, 1.13, .08, .05, .12); arr = ease((t + .25) / 1.25); X = -.60 + .455 * arr + .035 * pk - .03 * ease((t - 1.36) / .12); mv = t < .98
    ph = (X + .60) / .19; bobk = abs(wave(ph, 1)) if mv else 0
    hd = (-7 + 16 * (ph * 2 % 1 < .45)) if mv else -14 * snap(t, .98) + 26 * pk + 6 * snap(t, 1.42)      # head bobs on each step, then the look at the toe
    tn = 1 - 1.75 * pop(t, .34, .1, .2, .1) - .36 * snap(t, 1.52)
    hp = bird_on(X, Y - .10, 0, turn=tn, step=ph if mv else 0, bob=1.6 * bobk, head=hd, rot=7 * pk - 5 * ease((t - 1.36) / .1), gaze=(1, -.1) if t < 1.5 else (.3, .1), lid=max(.32 - .24 * snap(t, 1.0) + .3 * snap(t, 1.6), .95 * blink(t, .3)), tail=8 * pk)
    b_ = hp(3, -76); butterfly(b_[0], Y - .20, b_[2] - .004, .55 + .45 * wave(t, 1.6 + 0 * t), .15, 8 - .3 * hd)      # still up there
    cu = ease((t - 1.2) / .07) * (1 - .75 * ease((t - 1.5) / .25)); wg = lambda f, a, o=0: tuple(a * wave(t, f, o + .17 * n) for n in range(5)); q = 1 - ease((t - .9) / .15)
    sole(SX, 1.80, 0, SH, '#e8b896', '#3d6fd0', 's1', r=5 + 1.5 * wave(t, .6) + 4 * cu, wig=wg(2.1, 7 * q + 1), curl=cu, flower=True)
    sole(-.42, 2.0, 0, SH, '#8a5a42', '#e8dcc0', 's2', r=-9 + 1.5 * wave(t, .6, .4), flip=True, wig=wg(1.7, 9, .3), curl=.35 * max(0, wave(t, 1.1)), seed=1)
    for n, x in enumerate((-.30, .04)): sole(x, 2.72, 0, .56, '#c98a68', '#c23b7a', f's{3 + n}', r=(-1) ** (n + 1) * -9 + 3 * wave(t, .7, .3 * n), flip=n == 0, wig=wg(1.9, 9, .4 * n), curl=.4 * max(0, wave(t, 1.3, .5 * n)), seed=n)
    person('sunny', .62, 3.1, 1.7, flip=True, **HIGH, **sit(26, lean=-6 + 4 * wave(t, .5)), head=6 * wave(t, .5), armF=120 + 14 * wave(t, .5), elbF=-30, armB=100, elbB=-40)
    person('river', -.66, 3.3, 1.8, **HIGH, **sit(26, lean=-4 + 4 * wave(t, .5, .4)), head=6 * wave(t, .5, .5), armF=50 + 10 * wave(t, .6), elbF=-80, armB=20, elbB=-60)
def cam(t): k = t / 1.92; aim((-.08 + .12 * k, -.30, .26), (-.005 + .075 * k, Y, .43), 90, 1.95, 5.6)
W.run(11, draw, cam, 'woods', props=props)
