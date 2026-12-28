"""13: Two dogs met and went straight to sniffing ass. Ain't even say good morning."""
import world as W; from world import *; from kit_r3 import *
T0 = 29.25; CX, CY = .06, 3.55
def draw(t):
    go = ease((t - .98) / .56); side = ease((t - .86) / .30); K = .62; sp = 135; q = math.radians(-90 + sp * max(0, t - 1.42) * ease((t - 1.3) / .5)); D = .135
    for i, (b, r0, meet, back) in enumerate((('sausage', 1.22, .665, .16), ('poodle', 1.08, .50, .12))):
        s = 1 if i == 0 else -1; u = clamp(t / .62); r = r0 + (meet - r0) * (u * (2 - u) if u < 1 else 1); a = q + (0 if i == 0 else math.pi)
        lead = np.array((CX - s * r, CY)); yaw0 = 0 if i == 0 else 180; hv = np.array((-math.sin(a), math.cos(a))); ring_ = np.array((CX + D * math.cos(a), CY + D * math.sin(a))) - back * hv
        p = lead + (ring_ - lead) * (go, side); yaw = yaw0 + math.degrees(q) + 90; mv = (r0 - r) * 100 + go * 55 + max(0, math.degrees(q) + 90) * math.pi / 180 * 38; w = 1 - .55 * ease((t - .5) / .15) * (1 - ease((t - .9) / .15)); ph = mv / dstride(b, False, K)
        A = dogpose(b, 'walk', ph, K); A = mixpose(A, dogpose(b, 'stand'), 1 - w); nose = dict(neck=46, nod=-14) if b == 'sausage' else dict(neck=-12, nod=10); bum = dict(neck=66, nod=-10) if b == 'sausage' else dict(neck=-40, nod=16)
        n = ease((t - .35) / .3); m = ease((t - 1.0) / .4)
        for k in ('neck', 'nod'): A[k] = A[k] + (nose[k] - A[k]) * n; A[k] += (bum[k] - A[k]) * m
        sn = wave(t, 4.2, i * .35); put(b, lambda F: dog(F, b, A, wag=wave(t, 3.4 if t > .5 else 2, i * .3), head=((54 if i == 0 else 50) * m - 26 * path(t, (.80, 0), (.98, 1), (1.12, 1), (1.4, 0)), 3.5 * sn * max(n * .6, m), 4 * wave(t, .8, i * .5)), ear=.15 * sn, lid=.15 + .35 * m + .5 * blink(t, .7 + .1 * i, 2.2 + .3 * i, 3.4), open=0, st=.26, collar='#2f6fe0' if i else '#ffb52e'), p[0], p[1], 0, yaw)
    b_ = wave(t, 1.0); o = talk(T0 + t)['open']; tn = snap(t, 2.62); lk = 7 * (snap(t, 1.35) - 2 * snap(t, 1.95) + 2 * snap(t, 2.3)) * (1 - tn)
    put('hero', lambda F: pigeon(F, .5, pitch=-4 + b_ - 3 * tn, head=(lk * 1.0 + 12 * (1 - tn) - 122 * tn - 14 * snap(t, 3.45), -4 * snap(t, 1.05) + tn * (2 - 5 * o), 3 * b_ * (1 - tn) - 8 * snap(t, 3.45)), hx=(0, .6 * b_ + 4.5 * tn), lid=.36 - .10 * snap(t, 1.05) - .24 * tn + .9 * blink(t, .55, 2.64, 3.47), feet=((-2, 7, 0), (5, -7, 0)), **talk(T0 + t)), -.17, 1.55, 0, 42)
    boss_stroller(t, -1.9, 10.5, 0, .5, st=.45)
    put('poopman', lambda F: (person(F, 'poopman', lean=16, hands=((26, 20, 92), None), palm=((0, 0, -1), None), head=(0, 14, 0), smile=.7, st=.45), bag(F, (28, 20, 86), 0)), 1.42, 9.4, 0, 200)
    put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'sit'), wag=wave(t, 2), head=(25 * wave(t, .3), 0, 0), st=.45), .55, 9.6, 0, -70)
def cam(t): k = t / 4; aim((.02, -.60 + .14 * k, 1.05), (.02, 3.0, .18), 102 + 5 * k, 3.4, 6)
if __name__ == '__main__': W.run(13, draw, cam)
