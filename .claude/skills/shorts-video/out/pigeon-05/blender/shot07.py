"""07: and in the back, nine pans of mac and cheese and (T0 12.25, 2.67 s)  FOOD ROOM: slide along the front pans up to hero's drooling beak, then up on 'nine': all nine, his head counts them"""
from kit_r1 import *
T0 = 12.25; COUNT = ((28, 16), (6, 12), (-22, 12), (14, 6), (-4, 4), (-26, 6))      # head yaw, pitch: he looks at one pan after the other
def cam(t):
    k = ease(t / .85); b = ease((t - .92) / .34); d = (t - 1.2) * .03 * (t > 1.2)
    aim((-.40 + .52 * k - .04 * b, .66 - .46 * b + d, 1.24 + .74 * b - d), (-.32 + .70 * k - .22 * b, 1.55 + .42 * b, .84 - .06 * b), 58 - 17 * b, 1.0 + .85 * b, 5.6)
def draw(t):
    put('tab', lambda F: (table(F), nine(F)), 0, 2.3, 0, 0); wisps('steam', [(-34 + 34 * (i // 3), -70 + 70 * (i % 3), 84) for i in range(9)], t + 3, 34, 0, 2.3)
    m = talk(T0 + t)['open']; i = (t - 1.12) / .2; yw, pt = 20 - 26 * snap(t, .12) + 20 * snap(t, .55), 8 + 10 * snap(t, .30)
    if i > 0: j = min(int(i), 5); a, b = COUNT[max(0, j - 1)] if j else (yw, pt), COUNT[j]; u = ease((i - j) * .2 / .1); yw, pt = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    if t > 2.34: u = snap(t, 2.36); yw, pt = yw + (72 - yw) * u, pt - 4 * u
    put('stool', stool, .80, 1.62)
    def f(F):
        o = hero(F, .56, open=m, st=.045, head=(yw, pt - 5 * m, 0), hx=(3 * snap(t, .30), 1.4 * m + .4 * wave(t, 1.2)), pitch=8, lid=.24 + .9 * blink(t, .75, 2.2))
        u = (t * .9 + .2) % 1; u2 = max(0, u - .45) / .55; p = ap(o['head'], (1.55, .05, -.52)); F.tube([p, p - [0, 0, 1 + 5 * min(u, .45) + 3 * u2 * (u2 < .4)]], (.35, .6), '#cfeeff', 7, mat='wet', lump=0)       # drool
    put('hero', f, .80, 1.62, .56, 180)
if __name__ == '__main__': W.run(7, draw, cam, place='food', fill=(1.4, -32, 26))
