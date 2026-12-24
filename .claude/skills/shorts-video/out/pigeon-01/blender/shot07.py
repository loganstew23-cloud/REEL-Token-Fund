"""07: the hand talks back. Phone jumps in the hand and shouts, Unc behind it recoils."""
from kit_q2 import *
HX, HY, HZ, K = .115, .95, 1.47, .018
def beat(t): return pop(t, .08, .05, .12, .1) + pop(t, .42, .05, .1, .1) + pop(t, .70, .05, .08, .1) + 1.25 * pop(t, .98, .05, .3, .12)
def draw(t):
    b = beat(t); bz = wave(t, 9) * min(1, b); rec = .55 * snap(t, .1, .14) + .75 * snap(t, 1.0, .12)
    # Unc; his phone arm is the big one in front
    F = W.Fig('unc7'); folk(F, 0, 0, 'shouter', dict(lean=3 - 6 * rec, head=4 - 7 * rec + 2 * bz, mouth=.3 + .35 * rec + .2 * b, smile=-.4, brow=-1.4 + 2.6 * min(1, rec), eye=1.1 + .34 * min(1.2, rec), gaze=(1.2, .8), blush=.6, armB=20 + 34 * rec, elbB=-60 - 40 * rec, breath=.8 * rec, bob=2, **foot('F', 8, 0, 2), **foot('B', -9, 0, 2)), 'real'); F.build('unc7', (-.225, 1.62, .0), 1.80, 6)
    # forearm, hand, phone
    ro = 194 + 7 * bz + 5 * b; F = W.Fig('arm7'); f = W.FK.WHO['shouter']; i = 'q2arm'; A = T(.35 * bz, -.55 * b) @ Rot(ro); sk = f['skin']; g = lambda a, c: mix(mix(sk, '#ffffff', .1), mix(sk, '#5a2436', .32), min(1, max(0, (c + 4) / 8)))
    F.draw(M(i + 'ha', [(-1.8, -6), (1.8, -6), (2.9, -2.6), (3.3, 1.2), (2.2, 4), (-2.4, 4.4), (-3.2, 1), (-2.8, -2.8)], g, puff=1.6, rings=2), A)
    L = T(.2 * bz, 0) @ Rot(203 + 2 * bz) @ T(0, -17); out = [(-5.4, -24), (5.4, -24), (5.4, -6), (5, 4), (4.4, 9.6), (2.8, 10.8), (-2.8, 10.8), (-4.4, 9), (-4.8, 3), (-5.4, -6)]
    F.draw(M(i + 'cu', [(-3, 9.4), (3, 9.4), (2.7, 13), (-2.7, 13)], mix(f['top'], '#ffffff', .1), puff=2, rings=2), L); F.draw(M(i + 'fo', out, lambda a, c: mix('#34313d', '#15131a', min(1, max(0, (c + 8) / 20))), puff=3.4, rings=3), L); FO._cloth(F, f, i, 'bfo', out, L)
    Hp = A @ T(.3 * bz, 1.1 * b) @ Rot(4 * bz); grip(F, Hp, sk); F.build('arm7', (HX, HY, HZ), 1.80, 4)
    # screen: an angry mouth made of light
    pt = lambda x, y: (lambda p: (p[0] * K, -p[1] * K))(Hp @ [x, y + 2, 1]); op = .25 + 1.15 * min(1.2, b) * (.7 + .3 * abs(wave(t, 5))); D = HY - .062
    n = 9; up = [(-1.7 + 3.4 * j / (n - 1), -op * math.sin(math.pi * j / (n - 1)) * (1.25 if j % 2 else .8)) for j in range(n)]; lo = [(a, -c * 1.1 + .12) for a, c in up]
    glow('scr7', [[pt(-1.95, -4.35), pt(1.95, -4.35), pt(1.95, 4.95), pt(-1.95, 4.95)]], (HX, D, HZ), (.01, .16, .32), 1.0)
    glow('mou7', [[pt(p[0], p[1] - 1.1) for p in (up[j], up[j + 1], lo[j + 1], lo[j])] for j in range(n - 1)], (HX, D - .004, HZ), (1, .03, .02), 1.0)
    glow('eye7', [[pt(s * .3, 2.6), pt(s * 1.6, 3.8), pt(s * 1.6, 2.9), pt(s * .3, 1.9)] for s in (-1, 1)], (HX, D - .004, HZ), (1, .03, .02), 1.0)
    st = []                                                                                 # sound streaks
    for j, a in enumerate((-52, -26, 0, 26, 54, 82)):
        q = min(1, b) * (.75 + .25 * wave(t, 6, j * .37)); r0 = 7.2 + 1.2 * b; r1 = r0 + .2 + (3.4 if j % 2 else 5) * q; a = math.radians(a); c, s = math.cos(a), math.sin(a); w = .42 * q + .001
        st.append([((r * c - e * s) * K, (r * s + e * c + 1.1) * K) for r, e in ((r0, -w * .5), (r1, -w), (r1, w), (r0, w * .5))])
    glow('str7', st, (HX, D + .02, HZ), (1, .55, .02), 1.3)
def cam(t): aim((.03, -.12 + .05 * t, 1.50), (.025, .95, 1.455), 72, 1.03, 5.6)
if __name__ == '__main__': W.run(7, draw, cam)
