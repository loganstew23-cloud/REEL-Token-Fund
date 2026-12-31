"""05: or some shit like that (T0 6.58, 1.42 s). Night, rain: he sits on his suitcase on the kerb, soaked; a car we do not see throws a whole puddle over him on 'some shit' (.42), he does not move; one slow blink on 'that' (.92), a drop falls off his beak"""
from kit_r1 import *
T0 = 6.58; HX, HY = .0, 1.98; K = KERB / 100; SPL = .30; WET = (.74, .78, .88)
def cam(t): k = t / 1.42; aim((-.10 + .05 * k, .45 + .08 * k, .62), (.0, 2.0, .345 - .004 * k), 116 + 6 * k, 1.42, 6)
def splash(t):
    """a sheet of puddle water from the left, over him and gone"""
    a = t - SPL
    if a < 0 or a > .6: return
    def g(F):
        def at(v, el, c, y0, vy): return A3((-60 + 100 * v * math.cos(el) * c, y0 + 100 * vy * c, 2 + 100 * (v * math.sin(el) * c - 4.9 * c * c)))
        for i in range(520):                                                 # drops, big ones clear, small ones white
            q = np.random.RandomState(900 + i); b = a - .13 * q.rand() ** 1.6
            if b <= 0: continue
            v = q.uniform(2.6, 4.3); el = math.radians(q.uniform(30, 77)); y0 = q.uniform(-32, -10); vy = q.uniform(-.25, .5); p = at(v, el, b, y0, vy); p = p + q.normal(0, 1.6, 3)
            if p[2] < 0 or p[0] > 75: continue
            big = q.rand() < .45; r = (q.uniform(.45, 1.25) if big else q.uniform(.14, .55)) * (1 - .55 * min(1, b * 2.4)); u = unit(A3((v * math.cos(el), vy, v * math.sin(el) - 9.8 * b))); l = q.uniform(.9, 2.2); F.tube([p - u * r * l * 1.4, p - u * r * .3, p + u * r * .5, p + u * r], (r * .30, r * .85, r * .9, r * .45), '#e4f2fc', 9, lump=0, seed=i, mat='water' if big or i % 3 else 'wet')
    put('splash', g, HX, HY)
def draw(t):
    kerb(HY); case_stand(HX, HY + .02, K, 6); lamppost(.62, 3.6, 2.2); rain(t, n=250, box=(-1.1, 1.1, 1.0, 5.0, 0, 2.2))
    puds(HY, (-6, -36, 46, 12), (44, -44, 20, 7))
    m = talk(T0 + t)['open']; hit = ease((t - SPL - .16) / .10) * (1 - ease((t - SPL - .34) / .25)); bl = ease((t - .90) / .13) * (1 - ease((t - 1.12) / .17)); w = ease((t - SPL - .16) / .2)
    def h(F):
        o = hero(F, .5, pitch=-20, z=0, feet=((29, 15, -3 + 2.0 * max(0, wave(t, 1.4))), (31, -14, -3)), head=(3 * wave(t, .4) + 8 * hit, 13 + 3 * hit - 2 * m, 5 - 11 * hit), hx=(3, -8 - 3 * hit + 1.5 * m), lid=max(.40, .97 * bl, .92 * hit), gaze=(0, .05), open=m, puff=.90 + .012 * wave(t, .8), st=.045, tuft=-2.2); HM = o['head']
        for i, (y, l) in enumerate(((.10, 1.0), (.36, .85), (-.16, .92), (-.44, .7), (.58, .6))): s_ = .05 * wave(t, 1.3, i * .3) + .25 * hit; F.tube([(-.10, y, .95), (.36, y * 1.1 + s_ * .3, 1.0), (.62 + .05 * i, y * 1.25 + s_, .98 - l * .26), (.80 + .03 * i, y * 1.3 + s_ * 1.4, .92 - l * .62)], (.09, .12, .10, .015), ('#5f6f9c', '#a9b6dc', '#4e5c86')[i % 3], 6, .45, HM, lump=.03, seed=i)
        if w > .02:                                                             # a wet leaf stays on his head
            fl = max(0, 1 - (t - SPL - .16) / .22); L_ = HM @ Tr(.34 - 1.1 * fl, -.46 - 1.5 * fl, .90 + 1.1 * fl) @ Rx(30 + 200 * fl) @ Ry(40) @ Rz(200 + 90 * fl); q = [(0, 0)] + [(r_ * math.cos(math.radians(a_)), r_ * math.sin(math.radians(a_))) for a_, r_ in ((-150, .62), (-120, .34), (-95, .80), (-62, .42), (-30, .92), (-12, .5), (0, 1.1), (12, .5), (30, .92), (62, .42), (95, .80), (120, .34), (150, .62), (178, .22))]; V = [(x * .8, y * .8, .10 - .34 * y * y - .16 * x * x) for x, y in q]; n_ = len(q) - 1; T_ = [(0, 1 + i, 1 + (i + 1) % n_) for i in range(n_)]; F.add(V, T_ + [z[::-1] for z in T_], '#f09a2c', 'wet', L_); F.tube([(-.1, 0, .11), (-.5, 0, .10), (-.85, .06, .16)], (.03, .035, .03), '#8a4a14', 5, M=L_, lump=0)
        i0 = len(F.P); wet(F, o, t, n=11, k=.85); remat(F, i0); bk = HM @ np.eye(4)
        for j, (t1, t2) in enumerate(((-.35, .22), (.50, 1.12), (1.14, 1.9))):                                   # drop grows on the tip of the beak, then falls
            if t1 <= t:
                g = clamp((t - t1) / (t2 - t1)); a = max(0, t - t2); p = ap(HM, (2.02, 0, -.42)) - A3((0, 0, .6 + .8 * g)) - A3((0, 0, 490 * a * a)); p[2] > -10 and drop(F, p, .45 + .75 * g, 1.2, '#d5ecfa')
        for y, z0 in ((.86, .35), (-.90, .1), (.55, -.5), (-.4, -.55)): u = (t * 1.1 + z0 * 3) % 1; F.blob((.42 - .3 * abs(y) * u, y, z0 - .9 * u), (.09, .06, .15), '#d5ecfa', 2, 0, HM @ Tr(.28, 0, 0), mat='wet') if u < .9 else 0
    put('hero', h, HX, HY - .01, K + .015, -84, cast=WET); splash(t)
if __name__ == '__main__': W.run(5, draw, cam, place='night', strength=1.0, expo=-.05)
