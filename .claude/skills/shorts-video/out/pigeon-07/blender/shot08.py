"""08: I checked, ain't no seeds in that bitch (T0 12.83, 2.33 s). Hero digs with his whole head in a keyboard, keys fly; comes up with a key on his beak, shakes his head, spits it out"""
from kit_r2 import *
T0 = 12.83; X, Y, Z = -.10, 1.62, .765; YAW = -62; KX = 27
def dig(t): return abs(math.sin(math.pi * (6.5 * t + .1)))
def toss(p, v, dt):
    """fly() in his frame: lands on the desk, or on the floor when it goes over the front edge"""
    q, u = fly(p, v, 9, floor_=1.2); wy = Y + .01 * (q[0] * math.sin(math.radians(YAW)) + q[1] * math.cos(math.radians(YAW))); return fly(p, v, dt, floor_=1.2 if wy > Y - .44 else -75)
def keyboard(F, t):
    """big old keyboard in his frame, hole where his head went in; keys jump out at their own time and stay where they fall"""
    q = np.random.RandomState(8); bx(F, (KX, 0, 2.6), (22, 58, 5.2), '#d9d3c4', seed=1); bx(F, (KX, 0, 5.0), (18.5, 54, 1.2), '#5c6070', seed=2); F.blob((KX - 1, 0, 5.4), (9.5, 10.5, .9), '#17181f', 2, .10, seed=3)
    for i in range(9): a = 2 * math.pi * i / 9 + .3; F.tube([(KX - 1 + 8.8 * math.cos(a), 10 * math.sin(a), 5), (KX - 1 + 10.6 * math.cos(a), 12 * math.sin(a), 8 + 1.6 * (i % 3))], (1.9, .3), '#d9d3c4', 4, lump=0)
    n = 0
    for r in range(4):
        for c in range(13):
            x, y = KX - 6.3 + 4.2 * r, (c - 6) * 4.1; n += 1; inside = ((x - KX + 1) / 11) ** 2 + (y / 12.5) ** 2 < 1; u = q.uniform(size=6); go = -.12 + .78 * u[0] if inside else .15 + .62 * u[0] if u[5] < .30 else 9
            if t < go:
                if not inside or t < 0: key_(F, (x, y, 6.6 + .7 * abs(wave(t, 5, u[1])) * (t < .75)), i=n)
                continue
            a = 2 * math.pi * u[1]; p, w = toss((x, y, 8), ((38 + 45 * u[2]) * math.cos(a) + 22, (40 + 50 * u[3]) * math.sin(a), 125 + 115 * u[4]), t - go); key_(F, p, (360 * u[2] + 500 * w, 900 * w * (.5 + u[3]) % 360 if p[2] > 1.3 or p[2] < 0 else 0, 700 * w % 360 if p[2] > 1.3 or p[2] < 0 else 0), i=n)
def draw(t):
    m = talk(T0 + t)['open']; up = snap(t, .80, .13); d = dig(t); hang = 1 - snap(t, 1.83, .05); sh = clamp((t - 1.12) / .08) * (1 - ease((t - 1.60) / .12)); no = sh * math.sin(2 * math.pi * 4.6 * (t - 1.12)); spit = snap(t, 1.80, .06) - snap(t, 1.93, .12); us = snap(t, .98, .1) * (1 - .55 * sh)
    def h(F):
        keyboard(F, t); o = hero7(F, .56, badge=0, pitch=(35 + 6 * d) * (1 - up) + 5 * up + 7 * spit, tail=(18 + 14 * wave(t, 3.2)) * (1 - up), head=((14 * wave(t, 3.1)) * (1 - up) - 14 * us + 36 * no, 78 * (1 - up) + 2 * up - 7 * m * up * (1 - spit) + 9 * spit, 9 * no), hx=(3 * (1 - up) + 9 * spit, (-53 + 13 * d) * (1 - up)), feet=((-4, 9, 0), (4, -9, 0)), lid=.36 - .22 * snap(t, .84) + .22 * snap(t, 1.02) + .9 * blink(t, 1.72, 2.12), open=max(m * (.8 if hang > .5 else 1), .8 * spit), st=.045)
        lanyard(F, o, 9 * wave(t, 2.4) * (1 - up) + 10 * no)
        if up > .3 and hang > .5: M = o['head'] @ Tr(1.98, 0, -.16) @ Ry(40) @ Sc(1 / 8.7); held(F, M, lambda F: key_(F, (0, 0, 0), k=1.35, i=3))
        if hang <= .5: M0 = ap(o['head'], (1.5, 0, -.6)); p, w = toss(M0, (128, -84, 62), t - 1.83); key_(F, p, (700 * w, 800 * w, 0), 1.25, 3)
    floor(); back('wall', 5.2); cubes(t, 3.9, 3, seed=1, x0=-1.1); put('pl', lambda F: plant(F, 1.5), -.75, 3.4); put('desk', lambda F: desk(F, 190, 76, 76.5), .1, Y + .02, 0, -90); put('hero', h, X, Y + .07, Z, YAW)
    look = 14 * wave(t, .5); sitter(t, 'gran', .36, Y + .72, -96, .3, .4, hands=((37, 11, 92 + 1.2 * wave(t, 3)), (37, -11, 92 + 1.2 * wave(t, 3, .5))), lean=5, head=(-14 + 5 * wave(t, .7), 14 - 8 * up, 8), brow=.7, lid=.02 + .9 * blink(t, .55, 1.5))
    put('mug', lambda F: mug(F, (0, 0, 0), 60, '#ff4f9a'), -.42, Y + .12, .765); put('ch', lambda F: swivel(F, 0, CLOTH[2]), .36, Y + .74, -.02, -90)
def cam(t): k = t / 2.33; aim((.10 - .10 * k, .22 + .06 * k, 1.30), (.05, 1.6, .965 + .03 * ease((t - .75) / .3)), 60 + 5 * k, 1.35, 6)
if __name__ == '__main__': import world as W; W.run(8, draw, cam)
