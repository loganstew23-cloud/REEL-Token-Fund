"""24: Then I look up (.25-.5), and who running the circle (.95-1.5)? Low behind him: head off the crumb, and the whole circle is bowing to a cloud with a hat in it."""
from kit_p6 import *
PX, PY = -.17, .95; SX, SY = .10, 6.0
def props(): model('tree_stump_01', (SX, SY, 0), 0)
def kneel(t, per, o, low=62, **k):
    """worship: arms up, then slowly down to the ground and up again"""
    q = .5 - .5 * math.cos(2 * math.pi * (t / per + o)); q = ease(q)
    return {**dict(lean=-8 + low * q, head=-14 + 22 * q, bob=20 + 3 * q, legF=4, kneeF=88, ankF=30, legB=-6, kneeB=80, ankB=30, armF=168 - 34 * q, elbF=-8 - 10 * q, armB=158 - 24 * q, elbB=-14 - 8 * q), **HIGH, 'gaze': (1, 0), **k}
def draw(t):
    up = snap(t, .27, .13); lk = snap(t, .92, .12); tl = pop(t, .27, .08, .05, .2); ti = snap(t, 1.5, .12)
    bird3(PX, PY, -.012, yaw=42, turn=16 * up + 6 * lk, key='hero24', bob=13 - 10.5 * ease((t - .30) / .3), rot=25 * (1 - up), head=88 - 96 * up - 6 * lk, lid=.32 - .22 * up, tail=7 * tl, puff=1 + .04 * tl, tuft=1 + .25 * tl, gaze=(1, -.2 * up))
    F = W.Fig('crumb'); F.draw(M('p6cr', [(-4, 0), (-3.6, -3.4), (-1, -4.8), (2.4, -4.2), (4.2, -1.6), (3.6, 0)], lambda a, b: mix('#fbdc96', '#c98a3e', min(1, max(0, (b + 5) / 5))), puff=3, rings=2, seed=4, jit=.1)); F.build('crumb', (PX + .235, PY + .17, 0), .5)
    person('moss', -.82, 4.3, 1.8, **kneel(t, 2.6, .10)); person('sunny', .92, 4.3, 1.7, flip=True, **kneel(t, 2.4, .28))
    person('river', -.62, 5.4, 1.8, **kneel(t, 2.7, .42)); person('jay', .80, 5.4, 1.76, flip=True, **{**kneel(t, 3, 0, 0), 'lean': -4 + 9 * wave(t, .6), 'head': -10 - 8 * wave(t, .6, .1), 'armF': 150 + 22 * wave(t, .6, .2), 'armB': 172 - 22 * wave(t, .6, .2)})
    op = ease((t - 1.0) / .95); w = wave(t, .5)
    kev(SX, SY - .1, .50, key='kevin24', red=1, lid=.46, flap=-46 - 5 * w, far=212 + 5 * w, turn=-1, head=-9)
    cloud('glow', SX, SY + 1.0, .95, .8, .55, (1, .62, .14), 3, 1, 1.0)
    for j in range(16):
        a = j * 2.39996; r = .10 + .055 * j ** .8; sd = 1 if j % 2 else -1; cloud(f'c{j}', SX + r * math.cos(a) * 1.3 + sd * .42 * op + .02 * wave(t, .4, j * .3), SY - .45 + .03 * (j % 5), .665 + r * .8 * math.sin(a) - .04 * op, .22 + .05 * op, .72 * (1 - .85 * op), seed=j % 7)
def cam(t):
    k = ease((t - .55) / .45); d = 1.4 + 4.8 * k; aim((.05 + .03 * t, -.45 + .04 * t, .37), (.05, 6, .98 + .03 * t), 80, d, 5 + 7 * k)
if __name__ == '__main__': W.run(24, draw, cam, 'woods', props=props)
