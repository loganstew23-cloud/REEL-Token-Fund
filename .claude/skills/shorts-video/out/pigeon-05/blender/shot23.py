"""23: Ten seconds, whole place empty. Same view as 22: hat rolls in and falls over on 'empty' (1.58), a hanky sinks, the door swings, one small ghost"""
from kit_r4 import *
from kit_r3 import spook
from shot22 import far
T0 = 44.42; E_ = 1.58
def draw(t):
    far(); m = talk(T0 + t)['open']; u = min(t, E_ + .05) / (E_ + .05); s = 178 * (1 - (1 - u) ** 1.6)                         # cm rolled
    n = 40; H0, H1 = 228, 262; x, y = 9, 122; hd = H0 + (H1 - H0) * u
    for i in range(n): a = math.radians(hd + (H1 - hd) * (i + .5) / n); ds = (178 - s) / n; x -= ds * math.cos(a); y -= ds * math.sin(a)
    f = clamp((t - (E_ - .30)) / .30); ang = (90 - 8 * u - 5 * wave(t, 1.4) * u) * (1 - f ** 2.2); b = t - E_; ang += 11 * abs(math.sin(b * 17)) * math.exp(-6 * b) if b > 0 else 0
    put('hat', lambda F: loose_hat(F, 'sister', x, y, hd, ang, math.degrees(s / BR)), 0, 0)
    v = min(1, t / 1.9); hz = 122 * (1 - v) ** 1.15 + 1.5; sw = math.sin(t * 5.2) * (1 - v)
    put('hk', lambda F: hanky(F, (0, 0, 0), t * .6, 1.0), .34 + .09 * sw, 1.95, hz * .01, -80 + 30 * sw, tilt=-(88 - 40 * abs(sw)) , roll=25 * sw)
    put('leaf', lambda F: leaf(F, 5 + 19 * math.exp(-.9 * t) * abs(math.cos(3.1 * t + .3))), -.56, .60)
    gx, gy_ = -.29, 2.9; la = math.degrees(math.atan2(y * .01 - gy_, x * .01 - gx)) + 95; look = la if t < E_ + .1 else -48 + 92 * snap(t, E_ + .3); la = (la + 180) % 360 - 180; look = la * snap(t, .22) if t < E_ + .1 else look
    put('ghost', lambda F: (spook(F, open=m, t=t, turn=max(-80, min(80, look)), hem=.8), ghost_feet(F, (5, 6, 0), (7, -6, 0))), gx, gy_, 0, -90)
def cam(t): k = t / 2.17; aim((.03, -.60 + .16 * k, .62), (.02, 2.4, .42), 54, 2.4, 7)
if __name__ == '__main__': import world as W; W.run(23, draw, cam, place='altar', fill=(1.5, -32, 26))
