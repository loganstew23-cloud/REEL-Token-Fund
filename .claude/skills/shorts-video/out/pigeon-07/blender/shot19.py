"""19: And doubled my bread (T0 35.67, 1.42 s). Two loaves drop in front of the hero (.12), two more on 'doubled' (.33), and on 'bread' (.77) so many that only his tuft and one eye are left"""
from kit_r3 import *
T0 = 35.67; HY, TZ = 2.03, .74; R = .062
def cam(t): d = t / 1.42; aim((.10 - .10 * d, .0, 1.18 - .02 * d), (.0, 1.9, .985 + .035 * ease((t - .7) / .4)), 92 - 4 * d, 1.72, 7)
# landing time, x, y, height of the middle over the table, yaw, tip
LV = ((.13, -.165, 1.62, .06, 3, 0), (.19, .185, 1.60, .06, -5, 0), (.35, .01, 1.62, .16, 3, 0), (.42, .345, 1.66, .16, 14, 0), (.72, -.335, 1.64, .16, -8, 0), (.77, .18, 1.63, .26, -6, 0), (.81, -.17, 1.63, .262, 5, 0), (.86, .02, 1.635, .36, -4, 0), (.90, .33, 1.64, .36, 12, 0), (.94, -.32, 1.64, .36, -9, 0), (.99, .16, 1.64, .46, 6, 0), (1.03, -.185, 1.645, .46, -5, 0), (1.09, .02, 1.65, .56, 8, 0))
def draw(t):
    floor(); back('wall', 4.4, band='#ff7a5c'); side(1, 2.6); side(-1, 2.6); m = talk(T0 + t)['open']
    put('tb', lambda F: longtable(F, 320, 112), 0, 1.92, 0, 90)
    hits = [l[0] for l in LV if l[0] <= t]; jolt = sum(math.exp(-14 * (t - a)) * math.sin(38 * (t - a)) for a in hits)
    for i, (a, x, y, z, yw, tp) in enumerate(LV):
        u = t - a
        if u < -.26: continue
        zz = z + 4.4 * u * u + 1.6 * -u if u < 0 else z + .022 * abs(math.sin(22 * u)) * math.exp(-13 * u); sq = 1 - .16 * math.exp(-18 * u) * math.cos(30 * u) if u >= 0 else 1.06
        put('lf%d' % i, lambda F: loaf(F, Rx(tp - 140 * min(0, u) * (1 if i % 2 else -1)) @ np.diag([1.12, 2 - sq, sq, 1.0]), 1.12), x, y, TZ + zz, yw)
    lk = snap(t, .06) * (1 - snap(t, .22)); l2 = snap(t, .30) * (1 - snap(t, .50)); l3 = snap(t, .70); pk = snap(t, 1.17, .12); dk = snap(t, .92) * (1 - pk)
    put('hero', lambda F: hero7(F, .56, st=.042, open=m, head=(-22 * lk + 26 * l2 + 6 * l3 * (1 - pk) + 2 * pk, 26 * lk + 24 * l2 - 16 * l3 * (1 - pk) * (1 - dk) + 8 * dk + 4 * pk, -8 * l2 + 12 * pk), hx=(-7 * dk, 36 * pk - 5 * l3 * (1 - pk) - 13 * dk), puff=1 + .05 * clamp(abs(jolt)), lid=.36 - .3 * max(lk, l2, l3 * (1 - pk)) + .9 * blink(t, .26, .54, 1.20), sw=3 * jolt), .0, HY, TZ + .008 * max(0, jolt), -90)
    def dust(F):
        q = np.random.RandomState(6)
        for a, x, y, z, *_ in LV:
            u = t - a
            if 0 < u < .5:
                for n in range(7): v = A3((q.uniform(-70, 70), q.uniform(-60, 10), q.uniform(20, 90))); r = q.uniform(.4, 1.1); p = A3((100 * x + q.uniform(-10, 10), 100 * y - 5, 100 * (TZ + z))) + v * u + A3((0, 0, -490 * u * u)); p[2] > 100 * TZ and F.blob(p, (r, r, r * .7), ('#e8b25a', '#d99a4a', '#f3d08a')[n % 3], 1, .2, seed=n)
            else: q.uniform(size=42)
    put('dust', dust, 0, 0)
    fan(t, 'boss', -.52, 2.95, -78, .80, 'clap', .2, st=.4); fan(t, 'hr', .56, 3.0, -102, .86, 'clap', .6, st=.4); fan(t, 'chart', .12, 3.7, -92, .9, 'jump', .35, st=.45)
if __name__ == '__main__': import world as W; W.run(19, draw, cam)
