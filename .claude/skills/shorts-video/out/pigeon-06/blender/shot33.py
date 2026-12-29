"""33: First law, free bread (T0 63.75): he bangs the hammer on the rail, the sky opens: loaves rain on the jury and Tony, one lands on his own head and stays"""
from kit_r6 import *
T0 = 63.75; LAW, RAIN, BONK = .43, .92, 1.36
WHO = JURY[:9] + ('tony',) + JURY[10:]
def acts(t):
    d = {}
    for i in range(12):
        a = ease((t - .98 - .035 * ((i * 5) % 7)) / .2); jmp = abs(wave(t, 1.9 + .17 * (i % 4), .21 * i)); st_ = (i % 3 != 1 or i == 4) * a; look = ease((t - .74 - .02 * ((i * 3) % 5)) / .12); w = 4 * wave(t, 2.3, .3 * i); bk = i // 6
        hz = 47 + (14 + 5 * jmp) * st_ + (7 if i == 9 else 0); up = 62 + 5 * jmp
        d[i] = dict(hip=(0, 1.5 * wave(t, 1.1, .2 * i), hz), lean=5 - 6 * a, hands=((24 - 6 * a, 11 + 13 * a + w * a, 58 + (hz - 47 + up) * a), (24 - 6 * a, -11 - 13 * a + w * a, 58 + (hz - 47 + up) * a)), palm=((0, -.3 * a, -1 + 1.9 * a), (0, .3 * a, -1 + 1.9 * a)), grip=(.35, .35), head=((14 * wave(t, .3, .3 * i)) * (1 - look) + 8 * wave(t, .7, .2 * i), 4 - 24 * look + 8 * a, 5 * wave(t, 1.3, .3 * i) * a), brow=.7 * look, smile=-.5 + 1.5 * a, lid=(.35 if i % 2 else .1) * (1 - look) + .9 * blink((t + .37 * i) % 2.1, .6))
    def held(F, o): loaf(F, Tr(*o['hold'][0]) @ Rx(-14) @ Ry(-82) @ Tr(7, 0, 0), 1.3)      # waved like a trophy
    def mouth(F, o): t > 1.2 and loaf(F, o['head'] @ Tr(17, 0, -5.4) @ Ry(8), .62)
    def hug(F, o):
        if t > 1.14: h = (A3(o['hold'][0]) + A3(o['hold'][1])) / 2; [loaf(F, Tr(*(h + [2, (j - 1) * 2, 3 + 7 * j])) @ Rz(90 + 8 * j), 1.2) for j in range(3)]
    if t > 1.12: d[4]['f'] = held; d[9]['f'] = held
    d[1].update(f=mouth); k = ease((t - 1.02) / .15); d[1]['hands'] = ((24, 12, 58), (24, -12, 58)); d[1]['palm'] = ((0, 0, -1), (0, 0, -1)); d[1]['lid'] = .1 if t < 1.2 else .75
    d[3].update(f=hug, hands=((25, 9 - 3 * k, 58 + 14 * k), (25, -9 + 3 * k, 58 + 14 * k)), palm=((-.4, 0, 1), (-.4, 0, 1)))
    return d
def rain(F, t):
    q = np.random.RandomState(12)
    for i in range(46):
        x, y, t0, w, a, k = q.uniform(-85, 85), q.uniform(-15, 150), RAIN + (.0 if i < 4 else .06 + q.uniform(0, .62)), q.uniform(-320, 320), q.uniform(0, 360), q.uniform(1.0, 1.45); h = t - t0
        if i % 6 == 0: y = q.uniform(-62, -38)                               # a few close to the camera
        if abs(x) < 30 and y < 0: x = math.copysign(34 + abs(x) * .5, x)       # never across his face
        z = 330 - 90 * h - 360 * h * h
        if h < 0 or z < 5: continue
        loaf(F, Tr(x, y, z) @ Rz(a) @ Ry(w * h + a), k)
def draw(t):
    m = talk(T0 + t)['open']; jury(t, who=WHO, st=.4, kw=acts(t), dx=.47); t > RAIN + .1 and put('rain', lambda F: rain(F, t), 0, 2.35, 0)
    hit = ease((t - LAW + .09) / .09) * (1 - ease((t - LAW - .12) / .2)); u = (t - BONK) ; bonk = math.exp(-10 * max(0, u)) * (u > 0)
    a, b = bangarm(hit)
    def h(F):
        o = jbird(F, t, .56, (-46, a), 1, b, head=(10 - 26 * snap(t, .80) + 16 * snap(t, 1.0), 4 + 4 * hit - 16 * snap(t, .80) + 16 * snap(t, 1.0) - 4 * m, 0), hx=(0, -7 * bonk), z=-3 * bonk, lid=.36 - .2 * snap(t, .80) + .2 * snap(t, 1.0) + .3 * bonk + .9 * blink(t, .82, BONK + .03), open=m, st=.045)
        p = A3(ap(o['head'], (-.22, 0, 1.30))); g = max(0, BONK - t); z = 90 * g + 360 * g * g; r = 14 * math.sin(26 * max(0, u)) * math.exp(-6 * max(0, u))
        if BONK - .62 < t: loaf(F, Tr(*(p + [0, 0, z + 1.5])) @ Rz(90) @ Ry(r + 420 * g), 1.0)
    put('jhero', h, 0, 2.30, .845, -90)
def cam(t): k = t / 1.67; aim((.10 - .12 * k, .22 - .10 * k, 1.42), (-.01, 2.4, 1.30), 60 - 4 * k, 2.12, 5)
if __name__ == '__main__': import world as W; W.run(33, draw, cam, place='jury')
