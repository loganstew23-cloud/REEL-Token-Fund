"""kit of shots 32-37: hero with one free arm-wing, blend helpers, scraped pans"""
from world import *; import claybody
def key(t, *ks):
    """ks = (time, value), eased between; value = number or tuple"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: k = ease((t - a) / (b - a)); return u + (v - u) * k if np.isscalar(u) else tuple(np.array(u, float) * (1 - k) + np.array(v, float) * k)
    return ks[-1][1]
def arm(F, B, q, tip, pole=None, back=(-1, 0, -.1)):
    """one wing used as an arm: tip in body units (chest ahead +x, q = side), like pigeon() draws them"""
    d, d2 = '#5d6884', '#454e68'; r0 = A3((9, 14 * q, 8)); r1, r2 = ik(r0, A3(tip), 30, 36, pole or (-.2, q, -.2)); F.tube([r0, r1, r2], (6.5, 5.5, 3), d, 8, .8, B, seed=4); back = unit(A3(back))
    for j in range(11):
        u = j / 10; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); an = math.radians(178 - 66 * u ** 1.6) if u < .97 else math.radians(100); l = 21 + 4 * u; out = unit(r2 - r1 if u > .5 else r1 - r0); e = b_ + l * (back * abs(math.cos(an)) + out * abs(math.sin(an)))
        F.tube([b_, (b_ + e) / 2 + [0, 0, .8], e], (4.4, 5.2, 2.2), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .34, B, seed=j, side=np.cross(out, back))
def hero_arm(F, s, arms, back=(-1, 0, -.1), pole=None, **k):
    """hero, but wing i is an arm to arms[i] (tip in body units) or folded when None. Same outputs as pigeon()"""
    n0 = len(F.P) + (10 if k.get('legs', True) else 0) + 7; o = hero(F, s, **k)
    for i in (1, 0):
        if arms[i] is not None: del F.P[n0 + 4 * i:n0 + 4 * i + 4]
    for i, q in enumerate((1, -1)):
        if arms[i] is not None: arm(F, o['body'], q, arms[i], pole, back)
    return o
