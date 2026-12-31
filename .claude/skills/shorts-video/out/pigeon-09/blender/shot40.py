"""40: It said, "Food talks too much." (T0 58.67, 2.0 s). The waiter of 37 reads her review from a phone, dead serious (HIS mouth talks, .69 to 1.8), then looks down at the food over his little glasses; the hero on his plate on the bare table, gold star still on his head, turns to us deeply hurt"""
from kit_r5 import *
import kit_r6 as K6, world as W
T0 = 58.6667; HX, HY = -.175, 2.0; WX, WY = .135, 2.86; YW = -94
def cam(t): k = ease(t / 2); aim((.03 - .03 * k, .12 + .10 * k, 1.24), (.0, 2.6, 1.215), 100 + 6 * k, 2.35, 11)
def waiter(F, t):
    a = min(1, 1.05 * talk(T0 + t)['open']) if t > .60 else 0; r = float(W._m('round', T0 + t)) if t > .60 else 0; rd = 1 - snap(t, 1.60, .16); nod = 2.4 * a; tilt = 1.5 * wave(t, .55)
    o = person(F, 'waiter', hip=(0, .8 * wave(t, .3), 62.6), lean=6, twist=2 * wave(t, .22), hands=((25, 27, 84 + .8 * wave(t, .8)), (32, 1, 91 + .7 * wave(t, .7) + 2.0 * snap(t, .62, .1))), palm=((0, 0, 1), (-.25, .95, .15)), grip=(.12, .55), head=(8 * rd - 17 * (1 - rd) + 1.2 * wave(t, .5), 5 * rd + 12 * (1 - rd) - nod, 2 * rd - 5 * (1 - rd)), st=.2, open=a, round=r, brow=.1 + .8 * (1 - rd) + .35 * snap(t, 1.0, .1) * rd, lid=max(.36 * rd + .16 * (1 - rd), .95 * blink(t, .46)), gaze=(.05 * rd - .35 * (1 - rd), -.75 * rd - .5 * (1 - rd)))
    livery(F, o); glasses(F, o['head']); h = A3(o['hold'][1]); fone(F, Tr(*h) @ Tr(1.0, 6.4, 3.5) @ Rz(172) @ Ry(-24), 1.35, glow=0)
    p = A3(o['hold'][0]); m = Tr(p[0], p[1], p[2] + 2.0) @ Rx(3 * wave(t, .7) + 2) @ Ry(2 * wave(t, .5)); F.tube([(0, 0, 0), (0, 0, 1.0)], (14.5, 16), SILVER, 30, M=m, lump=0, mat='horn', ends=False); F.tube([(16 * math.cos(b), 16 * math.sin(b), 1.2) for b in np.linspace(0, 2 * math.pi, 37)], .7, SILVER, 6, M=m, lump=0, ends=False, side=(0, 0, 1), mat='horn'); cloche(F, (0, 0, 1.4), .74, m)
def food(F, t):
    sad = ease((t - 1.06) / .5); m = talk(T0 + t)['open'] if t < .60 else 0; e = snap(t, 1.02); up = snap(t, .30) * (1 - e); wg = ease((t - 1.32) / .22)
    mv = lambda p, q: tuple(A3(p) * (1 - wg) + A3(q) * wg + A3((9, -4, 0)) * math.sin(math.pi * wg)); arm = dict(to=mv((8, -27, -6), (38.5, 1.5, 7 - 1.2 * abs(wave(t, 1.8)))), dirn=tuple(A3((-.2, -.1, -.9)) * (1 - wg) + A3((.12, .95, .28)) * wg), l=(23, 27), grip=.9, pole=(.0, -1, -.45), n=4)
    o = K6.bird(F, 'hero', arms=(None, arm if wg > .01 else None), pitch=-3 + 5 * sad, head=(-4 + 96 * up + 5 * e - 8 * snap(t, 1.62) , 2 - 22 * up + 9 * sad + 2 * m, 5 * up - 9 * e + 3 * sad), hx=(0, -4.5 * sad + 1.5 * m), lid=max(.36 - .20 * sad, .95 * blink(t, .98, 1.50)), gaze=(0, .2 * sad), open=m, puff=1.02 - .06 * sad, st=.045, tuft=-1.2 * sad); H = o['head']
    star9(F, H @ Tr(-.10, .05 * sad, 1.78 - .04 * sad) @ Rx(10 + 3 * wave(t, .9) + 7 * sad) @ Ry(-5), 1.87)
    if t > 1.14: g = ease((t - 1.14) / .3); u = clamp((t - 1.58) / .5); welled(F, H, g, (0, u * u), .12)
def tb(F):
    """the bare table of 39: glass, fallen candle, her tears"""
    bare(F); glass(F, (-16, -33, 78), 1.05); F.tube([(16, 27, 79.7), (5, 35.5, 79.7)], 1.7, '#fbf3df', 8, seed=2); F.tube([(5, 35.5, 79.7), (3.9, 36.4, 79.9)], .25, INK, 5, lump=0); F.blob((3, 38, 78.1), (4.5, 3.6, .35), '#fbf3df', 2, .10, seed=4); [F.blob((x, y, 78.2), (1.5 + .3 * i, 1.9 - .3 * i, .45), '#a8dcf4', 2, .06, seed=i, mat='wet') for i, (x, y) in enumerate(((22, -30), (30, 16), (12, -39)))]
def draw(t):
    guests(t, ((-1.25, 5.0, 2),), st=.5); put('table', tb, HX, HY + .10, 0, -90); put('plate', lambda F: salad(F, 25), HX, HY + .02, TOP); put('waiter', lambda F: waiter(F, t), WX, WY, 0, YW); put('hero', lambda F: food(F, t), HX, HY, TOP + .012, -80)
if __name__ == '__main__': W.run(40, draw, cam)
