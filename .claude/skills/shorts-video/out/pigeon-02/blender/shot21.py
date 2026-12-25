"""Then the big cloud hit me, and I ain't gon lie."""
import world as W; from kit_p5 import *
MX, MY, H = .78, 3.7, 1.8; BX, BY = .00, 2.75                                                     # moss, the hero
def cov(t): return ease((t - .38) / .5) * (1 - ease((t - 1.22) / .75))                             # how much smoke is on him
def blow(t): return ease((t - .06) / .12) * (1 - ease((t - .95) / .3))
def draw(t):
    b = blow(t); full = 1 - ease((t - .1) / .9); after = ease((t - 1.1) / .6)
    def kiss(F, r):                                                                         # lips pushed out while he blows
        sk = WHO['moss']['skin']; k = max(.02, b); m = chain(r['head'], T(6.4, -3.9), S(k)); F.draw(M('mlu', [(-2.6, -1.6), (.6, -2), (2.4, -1.2), (2.6, 0), (-2, .2)], mix(sk, '#a8343f', .5), puff=1.2, rings=2), m); F.draw(M('mll', [(-2, 0), (2.6, .2), (2.2, 1.4), (.4, 1.9), (-2, 1.4)], mix(sk, '#b8434c', .42), puff=1.2, rings=2), m)
    tip = {}
    def held(F, hd): tip['p'] = joint(F, hd, -52, .7)
    person('moss', MX, MY, H, flip=True, extra=held, over=kiss, key='moss', **{**HIGH, **sit(26, 37, 4 + 9 * b - 1 * after, armF=34 - 4 * after + 2 * wave(t, .4), elbF=-82, wrF=-12, armB=20, elbB=-50, head=-4 + 11 * b - 2 * after + 2 * wave(t, .45), gaze=(1, .9 * (1 - after) + .3), lid=.42 + .1 * after, brow=.9, mouth=.1, smile=.3 + .7 * after, blush=.6, breath=1 - 1.6 * ease((t - .05) / .9))})
    # smoke: a jet from the mouth that rolls down over the hero, then thins out
    mx, mz = MX - .34, .875; n = 38
    for i in range(n):
        t0 = .07 + .80 * (i / n) ** 1.15; u = t - t0
        if u <= 0: continue
        q = i * 2.39996; e = 1 - math.exp(-3.4 * u); gx, gz, gy = BX + .06 + .30 * math.cos(q) * (.35 + .65 * ((i * 7) % 11) / 11), .24 + .19 * math.sin(q) * (.4 + .6 * ((i * 5) % 9) / 9), BY - .22 - .10 * ((i * 3) % 7) / 7
        x = lerp(mx, gx, e) - .10 * max(0, u - .8); z = lerp(mz, gz, e ** 1.5) + .16 * max(0, u - .7) ** 1.4; y = lerp(MY - .16, gy, min(1, e * 1.15)); r = .026 + .135 * (1 - math.exp(-3.0 * u)); a = .62 * min(1, u / .06) * (1 - ease((t - 1.03 - .28 * ((i * 4) % 10) / 10) / .68))
        cloud(f'sm{i}', x, y, z, r, a, seed=i % 9, glow=.35)
    jx, jy, jz = at(tip['p'] * (-1, 1) if 0 else tip['p'], MX, MY, H / 100, .16); ember(jx, jy, jz, .009, 3); smoke('js', t, jx, jy, jz + .01, rate=8, life=.9, rise=.22, r=(.006, .035), alpha=.38, drift=.03)
    # the hero: normal, then changed
    d = ease((t - .95) / .1); gone = 1 - d; duck = pop(t, .30, .1, .3, .2); sw = wave(t - 1.0, .55); us = snap(t, 2.0, .5) * d
    hd = gone * (-10 + 16 * duck) + d * (6 + 11 * sw); lid = gone * (.30 - .22 * ease((t - .15) / .12)) + d * (.42 + .05 * wave(t, .8) + .45 * pop(t, 1.62, .18, .06, .22))
    def loose(F): tu = d; F.draw(M('lof', [(-9, 0), (-5, -2.6), (3, -3), (9, -.6), (4, 2.2), (-4, 2)], '#dfe5f4', puff=.8, rings=2), chain(F.head, T(-9, -66), Rot(200 - 26 * sw), S(1.25 * max(.01, tu))))
    dove(BX, BY, 0, head=hd, lid=lid, gaze=(1 - .7 * us, -.75 * gone + .1 * d), pup=1 + .75 * d, pink=1.0 * d, turn=1 - .22 * us, rot=-2 + 2.2 * wave(t - 1.0, .55, -.1) * d, over=loose, puff=1 + .08 * d, step=1e-6)
def cam(t): aim((.10 + .02 * t, 0, .72), (.30 + .01 * t, 3.2, .52), 136 + 2 * t, 2.95 + .25 * (1 - ease((t - .1) / .6)), 9)
def props(): grass([(-.75, 4.6, 1.2), (1.6, 4.6, 1.2), (.1, 5.2, 1.3), (-.4, 6.0, 1.3), (1.0, 6.4, 1.2)])
if __name__ == '__main__': W.run(21, draw, cam, 'woods', props=props)
