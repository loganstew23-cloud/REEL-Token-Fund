"""08: So now we got two moons (T0 11.08, 1.58 s). Night hill: fluffy dog howls at the moon; on 'two' (.74) a second moon pops up and bumps the first; the dog looks from one to the other, then at us"""
from kit_r1 import *
T0 = 11.0833; HIT = .84
def cam(t): k = ease(t / 1.5); view(1.66 - .12 * k, (-.02, .15, .95), (-.02, 3.0, 1.22 - .06 * k), 2.9, 5)
def draw(t):
    a = clamp((t - .56) / (HIT - .56)); u = max(0, t - HIT); p2 = 1 - (1 - a) ** 2; kick = 1 - math.exp(-5 * u)
    M1 = (.95 - 1.25 * kick + .10 * bounce(t, HIT, 1, 1.5, 3), 9.2, 3.0 + .75 * kick); M2 = (1.45 - .10 * kick, 8.4, -1.4 + 3.05 * p2 + .12 * bounce(t, HIT, 1, 2.2, 4))
    put('m1', lambda F: gmoon(F, 150, e=.17), *M1, -100 - 50 * kick); 
    if a > 0: put('m2', lambda F: gmoon(F, 125, '#ffd08a', .19), *M2, -80 + 40 * p2)
    def st(F):
        q = np.random.RandomState(8)
        for i in range(70): x, z = q.uniform(-1500, 1500), q.uniform(-100, 3600); r = q.uniform(3, 8) * (1 + .3 * math.sin(6 * t + i)); F.blob((x, 5000, z), (r,) * 3, '#8a8a9a', 1, 0, mat='glow')
    put('stars', st, 0, 0)
    put('hill', lambda F: (F.blob((0, 0, 0), (420, 260, 200), '#3f8f4a', 5, .015), [F.tube([(x, y, z), (x + 1, y, z + 5), (x + 4, y - 1, z + 9)], (1.4, 1.0, .2), '#57a85a', 5, seed=i) for i in range(160) for q in [np.random.RandomState(i)] for x, y in [(q.uniform(-130, 130), q.uniform(-110, 20))] for z in [200 * math.sqrt(1 - (x / 420) ** 2 - (y / 260) ** 2) - 1]]), -.1, 3.2, -1.40)
    hl = (1 - snap(t, .80, .10)); look2, back_, us = snap(t, .86), snap(t, 1.06), snap(t, 1.26)
    yaw = 14 * hl - 6 * look2 + 26 * back_ - 108 * us; pit = -46 * hl - 14 * (1 - hl) + 10 * look2 - 16 * back_ + 24 * us
    put('dog', lambda F: dog(F, 'fluffy', dogpose('fluffy', 'sit'), head=(yaw, pit, 12 * us), wag=.5 * wave(t, 1.5), open=.85 * hl + .05 * wave(t, 9) * hl + .25 * us, lid=.55 * hl + .9 * blink(t, 1.38), ear=-.4 * hl + .9 * (1 - hl), tongue=.2 + .5 * us, st=.3), -.42, 3.0, .575, 4)
    if 0 < u < .4: put('sp', lambda F: [star(F, Tr((40 + 160 * u) * math.cos(b), 0, (40 + 160 * u) * math.sin(b)) @ Rz(-90), 11 * (1 - u / .4)) for b in np.linspace(.3, 6, 7)], (M1[0] + M2[0]) / 2, 7.4, (M1[2] + M2[2]) / 2)
if __name__ == '__main__': W.run(8, draw, cam, place='night', fill=(1.5, -40, 30), sun=(2.2, 32, 150))
