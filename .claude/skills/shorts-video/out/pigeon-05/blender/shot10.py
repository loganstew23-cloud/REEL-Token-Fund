"""10: Ma'am, he right here. (T0 20.17). Hero shoots up out of the blanket in front of the hollering sister, wing down at unc"""
from kit_r2 import *
T0 = 20.1667; HB = (24, -8)
def cam(t): k = t / 1.67; aim((.98 - .10 * k, .62 + .06 * k, 1.60), (.245 + .03 * k, 2.35, 1.20 - .02 * k), 57 + 5 * k, 1.6, 4)
def draw(t):
    m = talk(T0 + t)['open']; box(); unc(t, st=.24, hip=(0, 0, 63 + .5 * wave(t, .3))); up = ease((t + .05) / .2); ov = math.sin(math.pi * clamp((t - .12) / .3)) * 5
    put('bl', lambda F: blanket(F, 6, 36, 98, bump=.9 * (1 - up) + .10, bx_=HB[0] - 2, t=t), *BOX); p = ease((t - 1.04) / .14); tap = p * 5 * abs(wave(max(0, t - 1.18), 2.6))
    z = 101.5 - 52 * (1 - up) + ov; tn = -92 * snap(t, .08) + 92 * snap(t, .66) + 50 * snap(t, 1.0) - 46 * snap(t, 1.36)
    put('hero', lambda F: hero(F, .56, pitch=-3 - 3 * p, puff=1 + .12 * (1 - snap(t, .3, .25)), head=(tn, 2 - 5 * m + 9 * snap(t, 1.0) * (1 - snap(t, 1.34)), -7 * snap(t, .3) + 7 * snap(t, .98) - 8 * snap(t, 1.36)), wings=(-66 + 40 * p - tap, -62) if p > .02 else None, lid=.38 + .9 * blink(t, .62, 1.5), st=.045, open=m), *bp(*HB, z), -74)
    g = snap(t, .12, .2)                                                    # the shock: hollering stops, arms sink a little, eyes go down to the bird
    def wet(F, o): tears(F, o['head'], t, 1.2, 5)
    a = 1 - .30 * ease((t - .25) / .5); jump_up(t + 2, 'sister', -.60, 3.35, 0, yaw=-68, st=.26, f=wet, arms=a, head=(4 * wave(t, .5), 3 + 7 * g, 5 * snap(t, .6)), open=0, lid=.02 + .9 * blink(t, .8), brow=.9)
    row(3.35); sitter(t, 'cousin', -1.3, 3.36, -80, .4, .2, cry=1); mourners(t + .9, 4.7, seed=1, who=('niece', 'deacon', 'mother', 'preacher'), x0=-2.6, dx=.72); mourners(t + .2, 5.8, seed=3, who=('sister', 'cousin', 'niece', 'deacon'), x0=-3.0, dx=.78)
if __name__ == '__main__': import world as W; W.run(10, draw, cam, fill=(1.9, -32, 26))
