"""37: Monday, God came back. (T0 58.58) golden doors on the cloud shake, light in the crack; hero rides a cow and tells us; on 'came back' the doors burst open: God on holiday in the light, coconut, suitcase; hero and cow freeze"""
from kit_r6 import *
T0 = 58.58; DY = 4.5; GX = .24
def draw(t):
    heaven(hole=(20, 320, 330)); sky(t, cows=0); b = clamp((t - .96) / .16); op = 0 if b <= 0 else 100 * (1 - (1 - b) ** 2) + 9 * math.sin(16 * (t - 1.1)) * math.exp(-5 * (t - 1.1)) * (t > 1.1); sh = max(0, .4 + t) * (t < .96) * (1.3 if (t % .33) < .15 else .15)
    def door(F):
        for s in (1, -1): F.tube([(0, 104 * s, 0), (0, 104 * s, 250)], 9, GOLD, 12, lump=.01, mat='horn'); F.blob((0, 104 * s, 266), (15, 15, 15), GOLD, 3, 0, mat='horn')
        F.tube([(0, 104 * math.cos(a), 238 + 58 * math.sin(a)) for a in np.linspace(0, math.pi, 15)], 9, GOLD, 12, lump=0, mat='horn', side=(1, 0, 0))
        F.tube([(-14, 0, 0), (-14, 0, 236)], 98, '#fff0c0', 24, .02, side=(1, 0, 0), mat='glow', lump=0, ends=False); F.blob((-14, 0, 236), (2, 98, 54), '#fff0c0', 3, 0, mat='glow')
        for s in (1, -1):
            m = Tr(6, 97 * s, 0) @ Rz(s * (op + .8 * sh * math.sin(70 * t))) @ Tr(0, -48 * s, 0); bx(F, (0, 0, 120), (6, 94, 240), '#fffaf0', m, seed=1); [bx(F, (3.4, 0, z), (2, 66, h), '#ffe28a', m, seed=2) for z, h in ((60, 76), (170, 100))]; star(F, m @ Tr(5, 0, 170), 22, GOLD); F.tube([(5, -34 * s, 104), (10, -34 * s, 112), (10, -34 * s, 134), (5, -34 * s, 142)], 2.6, GOLD, 8, M=m, lump=0, mat='horn')
    put('door', door, GX, DY, 0, -90)
    # light bursts out: sparks and torn bits of cloud
    if b > 0:
        def burst(F):
            q = np.random.RandomState(3); u = t - .98
            for i in range(26):
                a = q.uniform(0, 2 * math.pi); v = q.uniform(90, 330); r = v * (1 - math.exp(-3 * u)) / 1.6; p = (120 * u + 40 * q.uniform(), r * math.cos(a), 125 + r * math.sin(a) - 60 * u * u); k = q.uniform(2, 5.5) * clamp(1.25 - u * q.uniform(.9, 1.5)); k > .3 and (star(F, Tr(*p) @ Rx(200 * u + 50 * i), k * 1.7, '#ffd24a') if i % 3 else puff(F, p, k * 3.2, i))
        put('burst', burst, GX, DY - .2, 0, -90)
        v = ease((t - .98) / .75); ph = .30 + t * 1.25; w = walk(ph, 26); q = pose(w)
        def g(F):
            o = holiday(F, st=.26, **(q | dict(twist=0, lean=2 + 2 * wave(t, .8), hands=((27, 30, 116 + 2 * wave(t, 1.5)), (8, -48, 70)), palm=((.3, -1, 0), (0, 1, 0)), grip=(.62, .9), head=(-7 + 8 * wave(t, .7, .1), 1, 5 * wave(t, 1.2)), smile=1, brow=.8, elbow=((-.3, 1, -.5), None)))); suitcase(F, Tr(*o['hold'][1])); coconut(F, Tr(*(A3(o['hold'][0]) + [3, -3, 2])) @ Rx(8), 1.15)
        put('god', g, GX + .10, DY - .15 - 1.45 * v, 0, -92, k=.0115)
    # cow with the hero on her back
    j = snap(t, 1.00, .10); z = -.48 + .035 * wave(t, .7) - .05 * math.sin(math.pi * clamp((t - 1.0) / .3)); lk = snap(t, 1.34, .16)
    CP = (-.42, 2.25, z); put('cow', lambda F: cow(F, np.eye(4), t, chew=1 - j * (1 - lk), turn=lerp1(-52, 58, j) - 0 * lk, nod=-6 * j, lid=.35 - .33 * j, st=1), *CP, 8)
    jump = 26 * math.sin(math.pi * clamp((t - 1.0) / .26)); fl = clamp(1 - abs(t - 1.13) / .16)
    put('hero', lambda F: hero8(F, .56, y=40 * t, roll=14 + 20 * fl, up=1.6 + .5 * fl, z=jump, pitch=-4 - 5 * j, wings=(35 + 30 * wave(t, 9), 35 - 30 * wave(t, 9)) if fl > 0 else None, puff=1 + .12 * j, head=((6 - 26 * snap(t, .10) + 30 * snap(t, .42) - 20 * snap(t, .74)) * (1 - j) + j * (168 - 160 * lk), 2 - 10 * j * (1 - lk) + 4 * lk, 7 * lk), lid=.36 - .30 * j + .9 * blink(t, .56, 1.62), open=talk(T0 + t)['open'], st=.05), -.27, 2.25, z + 1.165, -84)
def cam(t): k = ease(t / 1.0); z = ease((t - 1.0) / .7); aim((.02 + .03 * k, -.55 + .20 * k + .1 * z, 1.36), (.05 + .10 * z, 2.4, 1.25 + .09 * z), 50 + 3 * k + 13 * z, 2.9, 9)
if __name__ == '__main__': import world as W; W.run(37, draw, cam)
