"""PIGEON 07 helpers of builder r1 (shots 02 to 07)"""
from world import *
def loc(p, x, y, z, yaw, k=.01):
    """world point (m) -> model point (cm) of a thing put at x, y, z, yaw"""
    d = A3(p) - A3((x, y, z)); a = math.radians(-yaw); return A3((d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), d[2])) / k
def wpt(p, x, y, z, yaw, k=.01):
    """model point (cm) -> world point (m)"""
    a = math.radians(yaw); p = A3(p) * k; return A3((x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), z + p[2]))
def lerp3(a, b, u): return A3(a) * (1 - u) + A3(b) * u
def partyhat(F, M, k=1.0):
    """cone hat, base at the origin of M, points to +z. cm"""
    M = M @ Sc(k); F.tube([(0, 0, 0), (0, 0, 5), (0, 0, 10), (0, 0, 15)], (5.6, 3.9, 2.1, .4), '#ff4f9a', 14, M=M, lump=0, ends=False)
    for i in range(3): z = 1.6 + 4.6 * i; F.tube([(0, 0, z), (0, 0, z + 1.7)], (5.6 - z * .345 + .25, 5.6 - (z + 1.7) * .345 + .25), ('#ffc52e', '#c8ff3a', '#2f8fe0')[i], 14, M=M, lump=0, ends=False)
    for i in range(9): a = i * 2.4; F.blob((1.5 * math.cos(a), 1.5 * math.sin(a), 15.2 + (i % 3) * .7), (1.5, 1.5, 1.5), '#ffffff', 1, .1, M, seed=i)
def grin(F, HM, who, o=0, w=3.3, h=1.5, smile=1, jaw=0):
    """huge toothy smile laid over the SHUT mouth of human_head(open=0). HM = head matrix, w half width, h height, o 0..1 opens it a bit more; jaw=1: use with human_head(open=o), the jaw goes with it (talking). head space, follows the skin"""
    P = clay.WHO[who]; f = clay.head_field(P, o * jaw, 0, smile); W = P.get('w', 1); X = np.linspace(4, 12, 81); S = L(P['skin']); lip = S * np.array([.80, .42, .42]) if P.get('lash') is None else S * .4 + L('#a8303c') * .6; n = 17
    def sx(y, z): d = f(np.stack([X, 0 * X + y, 0 * X + z], 1).astype(f32)); i = np.where(d < 0)[0]; return X[i[-1]] if len(i) else 5.0
    Y = np.linspace(-w, w, n); q = np.sqrt(np.clip(1 - (Y / w) ** 2, 0, 1)); zu = -6.75 + 1.25 * (Y / w) ** 2; zl = zu - (h + (2.8 if jaw else 1.6) * o) * q ** .8 - .05
    x0 = np.array([max(sx(y, a), sx(y, b), sx(y, (a + b) / 2)) for y, a, b in zip(Y, zu, zl)]); x0 = np.convolve(np.pad(x0, 2, mode='edge'), np.ones(5) / 5, 'valid'); U = np.stack([x0 + .12, Y, zu], 1); D = np.stack([x0 + .08, Y, zl], 1)
    T_ = [t for i in range(n - 1) for t in ((i, i + 1, i + n), (i + 1, i + 1 + n, i + n))]; F.add(np.concatenate([U, D]), T_ + [t[::-1] for t in T_], '#3a0a0c', 'skin', HM)
    at = lambda y, a: np.array([np.interp(y, Y, a[:, i]) for i in range(3)])
    for i in range(-5, 6):
        y = i * w / 5.9
        a, b = at(y, U), at(y, D); hh = a[2] - b[2]
        if hh < .3: continue
        g = max(.0, hh - 1.75) ; th = (hh - g) * (.60 if g > .1 else .56); V, F_ = ico(2); V = np.sign(V) * np.abs(V) ** .4
        for z, k in ((a[2] - th * .5, th * .5), (b[2] + (hh - g - th) * .5, (hh - g - th) * .5)): F.add(V * (.16, w / 12.2, max(.05, k)) + [a[0] + .06, y, z], F_, '#f6f1e4', 'horn', HM)
    for a, r in ((U, .30), (D, .36)): F.tube(a + [.02, 0, 0], np.maximum(.16, r * P.get('lips', 1) * np.maximum(.45, q)), lip, 8, M=HM, lump=0, mat='skin', side=(0, 0, 1))
