"""15: Then BOOM (.46): silent prayer, both church doors fly open, light and dust, a boot in the air, every head whips round"""
from kit_r3 import *
T0 = 30.92; B = .46
def draw(t):
    u = t - B; a = 0 if u < 0 else 100 * (1 - math.exp(-16 * u) * math.cos(20 * u)); shut = -1.5 * bump(t, .2, .05, .12); door(max(0, a) + abs(shut)); flock(t, B, (2.3, 3.0))
    if u > -.05: guy(t, 4.42, arm=1, **LEAN_KICK)
    put('dust', lambda F: (burst(F, u, (20, 0, 0), 90), u > 0 and motes(F, t, 26, box_=(200, 170, 200))), 0, 3.8, 0, -90)
    if u > 0:                                                               # the draught throws the hankies and the hymn sheets up
        for i in range(5): q = np.random.RandomState(i + 3).uniform(-1, 1, 3); put(f'hk{i}', lambda F: hanky(F, (0, 0, 0), t * 2 + i, .75), math.copysign(.42 + .25 * abs(q[0]), (-1) ** i), 3.1 - 1.7 * (1 - math.exp(-2.2 * u)) - .1 * i, 1.05 + 1.5 * u - 1.3 * u * u + .25 * q[2], 300 * u * q[1], tilt=200 * u * q[2])
def cam(t): k = ease((t - B) / .5); aim((.03, -.25 + .05 * t + .18 * k, 1.42), (0, 3.0, 1.16), 61 + 3 * t + 5 * k, 3.0, 5)
if __name__ == '__main__': import world as W; W.run(15, draw, cam, place='church')
