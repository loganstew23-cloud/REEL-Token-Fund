"""25: so I cut gravity off (T0 36.50, 1.42 s). Hero hangs on the lever of a giant old light switch in the sky, pedals; it clacks down on 'off' (1.00) and at once he, his bread and the clouds float up, he turns upside down"""
from kit_r4 import *
T0 = 36.50; C = (0, 3.0, 1.74)
def cam(t): k = t / 1.42; aim((-1.25 + .22 * k, .42 - .06 * k, 1.40 + .05 * k), (.05, 2.72, 1.60 + .05 * k), 64, 2.4, 11)
def lever(t): b = .5 - .5 * math.cos(2 * math.pi * 2.6 * t); u = clamp((t - .97) / .07); return 40 - 7 * b * (t < .97) - 5 * ease(t / .9) - 78 * u * u + 7 * math.sin(clamp((t - 1.04) / .12) * math.pi)
def draw(t):
    heaven(hole=(0, 380, 200)); moons(t, -2.3, 11, 5.0, 60, 3.6, -.9); a = lever(t); e = []
    put('sw', lambda F: e.append(bigswitch(F, a)), *C, -90); p = e[0]; g = clamp(t - 1.05, 0, 9); up = 1.55 * g ** 1.15; fl = ease((t - 1.0) / .22)
    tx, ty, tz = C[0], C[1] - p[0] / 100, C[2] + p[2] / 100; sw = 9 * wave(t, 1.3) * (1 - fl)
    def h(F):
        about(F, (0, 0, 20 - 0 * g), 0, 0, 0); F.M = Tr(0, 0, 47 * (1 - fl) + 20 * fl) @ Rx(sw + 470 * g ** 1.1) @ Ry(-10 * fl) @ Tr(0, 0, -47 * (1 - fl) - 20 * fl)
        k = 13 * wave(t, 2.6); r = 13 * wave(t, 2.6, .5); w = 78 * (1 - fl) + (22 + 20 * wave(t, 3)) * fl
        hbird(F, .56, y=60 * t, hroll=20 + 6 * wave(t, 1.2) + 10 * fl, pitch=-20 * (1 - fl), up=1.45 + .6 * g, feet=((4 + k, 8, 3 + 5 * wave(t, 2.6, .25) + 6 * fl), (4 + r, -8, 3 + 5 * wave(t, 2.6, .75) + 4 * fl)), wings=(w, w), head=((22 - 40 * snap(t, .33) + 20 * snap(t, .72)) * (1 - fl), -16 * (1 - fl) * snap(t, .33) + 4 * fl, 0), hx=(7, -8 * (1 - fl)), lid=.36 - .30 * snap(t, .98, .08) + .0 * t, st=.045, puff=1.05, **talk(T0 + t))
    put('hero', h, tx + .30 * g, ty - .06 - .28 * ease(g / .16), tz - .57 + .06 * fl + up * .75, -100)
    for i, (x, y, z, v, s) in enumerate(((-.55, 4.0, .10, 3.0, 1), (.62, 3.55, .10, 3.9, 2), (1.25, 4.1, .14, 3.0, 3), (-.25, 3.7, .12, 2.2, 4))):       # what lies about goes up too
        zz = z + v * g ** 1.2
        def b(F):
            about(F, (0, 0, 0), 0, 30 * i + 240 * g * (-1) ** i, 200 * g)
            bread(F, np.eye(4)) if i == 0 else mug(F, (0, 0, -5), 0, '#ff4f9a') if i == 1 else phone(F, (0, 0, -8), '#18a08a', .9) if i == 2 else redbutton(F, (0, 0, -8), .6)
        put('it%d' % i, b, x, y, zz, -110, k=.016)
    for i in range(5): put('ch%d' % i, lambda F: chunk(F, (0, 0, 0), 15 + 5 * (i % 3), i), (-.75, .8, -.6, .62, 0)[i], 3.4 + .2 * i, .35 + (1.3 + .35 * i) * g + .1 * (i % 2), 40 * i)
    fcow(t, 'cow', 3.1, 9, .4 + 6.0 * g ** 1.2, 200, .8, pitch=-60 * g, roll=100 * g) if t > 1.06 else None
if __name__ == '__main__': import world as W; W.run(25, draw, cam)
