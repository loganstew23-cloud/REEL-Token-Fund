"""05: So I flew up two feet. Straight up, hangs there bored; the dog runs through under him and brakes"""
import world as W; from kit_r1 import *
T0 = 9.6667; Y = 2.55; PX = -.12; XE = .26
def dogx(t): return XE - 2.9 * (1 - t / 1.25) ** 1.6 if t < 1.25 else XE   # full speed, then the skid
def draw(t):
    up = ease((t - .22) / .4); z = .90 * up + .035 * up * wave(t, 1.6); f = up * wave(t, 4.2); sq = 4 * max(0, 1 - abs(t - .16) / .12); bored = snap(t, .78)
    legs = [(-4 - 6 * up, 7, 5 * up + 160 * z * 0 + 0), (4 - 12 * up, -7, 5 * up)]
    yaw = -35 - 40 * ease((t - .3) / .35)
    put('hero', lambda F: pigeon(F, .5, pitch=-6 - 20 * up, z=-sq, feet=legs, wings=(16 + 42 * f, 16 + 42 * f) if t > .14 else None, head=(-125 + 95 * snap(t, .5) + 25 * bored + 40 * snap(t, 1.28) - 34 * snap(t, 1.55), 4 + 20 * bored - 3 * talk(T0 + t)['open'] + 14 * snap(t, 1.28) - 16 * snap(t, 1.55), 4 * wave(t, .8)), lid=.08 + .36 * bored + .8 * blink(t, .72, 1.3), st=.05, **talk(T0 + t)), PX, Y, z, yaw)
    x = dogx(t); ph = (x + 3) / RUN + .1; br = ease((t - .82) / .22); p = dogpose('fluffy', 'run', ph, 1.0); q = dogpose('fluffy', 'stand'); st_ = 1 - ease((t - 1.3) / .3)
    for i in range(4): tgt = A3(q['feet'][i]) + [(24 if i < 2 else 26) * st_, 0, 0]; p['feet'][i] = list(A3(p['feet'][i]) * (1 - br) + tgt * br)
    for k_, v in dict(z=q['z'] - 9 * st_, pitch=-9 * st_, neck=48, nod=0, tail=.2).items(): p[k_] = p[k_] * (1 - br) + v * br
    low = ease((t - .35) / .2) * (1 - ease((t - .98) / .25)); p['neck'] -= 42 * low; p['nod'] += 10 * low
    rundog(x, Y + .06, -48 * ease((t - .86) / .42), ph, t, st=.33, p=p, head=(-16 - 20 * wave(max(0, t - 1.2), 1.1) * ease((t - 1.25) / .2), 0, 0), lid=-.25 + 1.2 * blink(t, 1.45), ear=.5 - .9 * br * st_ + .1, open=.8 - .3 * br, wag=wave(t, 2.4), wind=dict(side=-1, back=1 - br, L_=14 - 4 * br))
    s = t - .86
    if s > 0:                                                              # grass and earth thrown up by the skid
        r = np.random.RandomState(4)
        def bits(F):
            F.blob((100 * XE, 100 * Y, -30), (1, 1, 1), '#5f9a3a', 1)      # never empty
            for i in range(60):
                a0 = r.uniform(0, .36); vx, vy, vz, sx = r.uniform(.5, 2.1), r.uniform(-.9, .1), r.uniform(1.2, 2.7), r.uniform(-.1, .1); u = s - a0
                if u <= 0: continue
                zz = vz * u - 4.9 * u * u
                if zz < -.01: continue
                bx_ = dogx(.86 + a0) + (.45 if i % 2 else -.2) + sx; F.blob((100 * (bx_ + vx * u), 100 * (Y - .3 + vy * u), 100 * zz + 1), (2.8, 1.0, .9) if i % 3 else (1.7, 1.5, 1.4), '#5f9a3a' if i % 3 else '#7a5a3c', 1, .1, Tr(0, 0, 0))
        put('bits', bits, 0, 0)
    man_bench(t, 1.62, 6.3, -112); boss_stroller(t + 3.6, -3.2, 8.4, 0, .55); sniffers(t + 9, -1.3, 6.2, 185); far_lady(t); far_spotty(t); far_shiba(t); far_poop(t)
def cam(t): k = t / 1.75; p = ease((t - .55) / .8); aim((.06, -.85, .78), (-.10 + .27 * p, Y, .73 + .07 * ease(t / .7)), 77 + 3 * k, 3.35, 5)
if __name__ == '__main__': W.run(5, draw, cam)
