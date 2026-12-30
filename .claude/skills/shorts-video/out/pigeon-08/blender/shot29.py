"""29: then Gary called, he said (T0 43.33, 1.83 s). Dark. One black phone rings and hops in a beam of light, all the others are still; hero walks up to it, stops with one eye at it. On the TV behind him GARY, sad, with the receiver at his ear"""
from kit_r4 import *
T0 = 43.33; PX, PY = .23, 2.02
def cam(t): k = t / 1.83; aim((-.16 + .16 * k, .10 + .22 * k, 1.34), (.0, 2.2, 1.40), 60 + 3 * k, 1.9, 9)
def lights(): spot((PX - .1, 1.75, 3.6), (PX - .06, PY, DTOP), 420, 15); lightcone((PX - .1, 1.86, 4.2), (PX - .05, PY + .02, DTOP + .005), .07, .28, .05, 1.2); spot((-.2, 1.9, 2.3), (-.2, 3.1, 2.0), 60, 40, (.75, .88, 1), .8, .15)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(0, 2.25); moons(t, 1.25, 14, 5.2, 70, .9, -1.35); g = (t + .10) % .92; rg = 1.0 if g < .60 else 0
    put('black', lambda F: phone(F, (0, 0, 0), '#1b1c24', 1.35, yaw=4 * wave(t, 12) * rg, jump=rg * (1.0 + 1.1 * abs(wave(t, 9)))), PX, PY, DTOP, -104)
    for s in (1, -1):
        for i in range(3): rg and put('zz%d%d' % (s, i), lambda F: F.tube([((14 + 5 * i) * 0, s * (17 + 5 * i + 9 * ((t * 5) % 1)) * math.cos(a), 24 + (17 + 5 * i + 9 * ((t * 5) % 1)) * math.sin(a)) for a in np.linspace(.35, .95, 7)], .55 - .1 * i, '#ffe9a0', 6, lump=0, mat='glow'), PX, PY, DTOP, -90)
    for i, (x, y, c, w) in enumerate(((-.52, 2.52, '#ff2a22', -60), (-.24, 2.56, '#ffd24a', -100), (.10, 2.58, '#18a08a', -80), (.44, 2.50, '#ff7ab0', -115), (.56, 2.12, '#2f63e0', -100), (-.62, 2.2, '#ff7a3c', -70))): put('p%d' % i, lambda F: phone(F, (0, 0, 0), c, 1.0, seed=i), x, y, DTOP, w)
    d = 30 * ease((t - .12) / 1.05) ; fe, b = bwalk(d / .54, 9); mv = 1 if .15 < t < 1.12 else 0; near = snap(t, 1.20, .14); lk = snap(t, 1.52, .12)
    x = -.38 + d / 100; put('hero', lambda F: hbird(F, .54, y=8 * wave(t, .5), hroll=15 + 4 * wave(t, 1.3), feet=fe, pitch=-2 + 9 * near, head=(-26 * (1 - mv) * (t < .2) + (26 - 40 * lk) * near - 20 * lk, 4 + 10 * near * (1 - lk), 16 * near * (1 - lk)), hx=((5 - 10 * b) * mv + 9 * near * (1 - lk), 0), lid=.30 + .06 * lk + .6 * blink(t, .62), st=.045, **talk(T0 + t)), x, 2.00, DTOP, -22)
    def T(F):
        F.M = Sc(2.0); H = tv(F, np.eye(4), 'gary', '#8a4fd0', .26, back='#a9b8c8', head=(-7 + 3 * wave(t, .4), 7 + 3 * wave(t, .3), 5), smile=-.9, brow=.1 + .25 * snap(t, 1.2, .4), lid=.32 + .6 * blink(t, .5, 1.5), gaze=(0, .1), open=0); s = -1
        bigrec(F, H @ Tr(4.2, 11.2, -4.5) @ Rx(6) @ np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]) @ Sc(.62), '#1b1c24')
    put('tvg', T, -.20, 3.25, 1.60, -88)
if __name__ == '__main__': import world as W; W.run(29, draw, cam, place='night', props=lights, strength=.20, sun=(.35, 50, 150), fill=(.16, -32, 26))
