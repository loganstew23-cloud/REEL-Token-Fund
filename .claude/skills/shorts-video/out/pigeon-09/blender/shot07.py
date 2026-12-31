"""07: My picture? (T0 9.33, .92 s). Selfie with the wrong side: he turns his back to the phone, chest out, wing up, face to us; flash on 'picture' (.23), and the screen shows his behind"""
from kit_r1 import *
T0 = 9.33; FL = .25; K = KERB / 100; PX, PY = -.185, 2.25
def cam(t): k = t / .92; flash(t, FL, base=-.05, amp=1.7); aim((.16 - .05 * k, .46 + .07 * k, .52), (-.015, 2.0, .385), 92 + 4 * k, 1.36, 6)
def butt(F, m):
    """the photo: a pigeon from behind, flat on the screen"""
    F.blob((.05, 0, -.6), (.35, 3.0, 2.9), '#8f9bb8', 3, .02, m); [F.tube([(.35, y * .35, .2), (.5, y * .8, -2.0), (.42, y * 1.25, -4.6)], (.6, .75, .55), ('#454e68', '#5d6884')[i % 2], 7, .35, m, side=(1, 0, 0), seed=i) for i, y in enumerate((-2, -1, 0, 1, 2))]
    [F.tube([(.1, 1.3 * s, -2.8), (.1, 1.4 * s, -6.4)], .34, '#e8697a', 6, M=m) for s in (1, -1)]; [F.tube([(.1, 1.4 * s, -6.4), (.15, 1.4 * s + d, -7.3)], (.3, .16), '#e8697a', 5, M=m) for s in (1, -1) for d in (-.9, 0, .9)]
    [F.blob((.1, 2.7 * s, .1), (.4, 1.0, 2.3), '#5d6884', 2, .03, m) for s in (1, -1)]; F.blob((.0, 0, 3.6), (.3, 1.5, 1.7), '#7c89ae', 3, .02, m); F.tube([(.0, 0, 1.0), (.0, 0, 2.6)], (1.9, 1.5), '#22a07f', 8, .3, m, side=(1, 0, 0))
def draw(t):
    kerb(1.98); case_stand(PX - .10, PY + .17, K, 26); lamppost(.60, 3.9, 2.2)
    puds(1.98, (10, -36, 40, 10))
    a = t - FL; on = 1; ph = a > .05; lens = max(0, 1 - abs(a) / .07)
    put('fone', lambda F: bigfone(F, k=3.3, on=on, badge=0 if ph else 1, pic=butt if ph else None, lens=lens), PX, PY, K, -76, tilt=-8 + bounce(t, FL, 1.5, 5, 8))
    if lens > 0: put('flare', lambda F: [F.tube([(1.5, 0, 0), (1.5, 24 * lens * math.cos(b) * (1 - .4 * (i % 2)), 24 * lens * math.sin(b) * (1 - .4 * (i % 2)))], (1.7, .1), '#ffffff', 5, .4, side=(1, 0, 0), lump=0, mat='glow') for i, b in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1])], PX + .02, PY - .06, K + .60, -76)
    m = talk(T0 + t)['open']; po = snap(t, .02, .13); sq = snap(t, FL, .05) * (1 - snap(t, FL + .22, .14)); pr = snap(t, .58, .14)
    def h(F):
        o = hero(F, .5, pitch=-13 * po + 1.5 * wave(t, 1), head=(-10 - 8 * po + 10 * pr, 4 - 8 * po + 5 * sq - 6 * pr, -13 * po + 26 * pr), hx=(4 * po, 3 * po + 1.5 * m), wings=(82 * po + 7 * wave(t, 2.6), -44 + 5 * wave(t, 1.3)), lid=.36 + .10 * po + .22 * sq - .12 * pr, gaze=(0, 0), open=max(m, .10), puff=1.0 + .16 * po, st=.045, tuft=.9 * po + .6 * sq, tail=22 * po, feet=((2, 9, 0), (-2, -8, 0)))
    put('hero', h, .075, 1.93, K, -62)
if __name__ == '__main__': W.run(7, draw, cam, place='night', strength=.95, expo=-.05)
