"""09: Lady hollered, HE IN A BETTER PLACE. (T0 17.83). Sister jumps up out of the pew, arms up, tears fly, the row ducks away from her"""
from kit_r2 import *
T0 = 17.8333; SX, SY = -.12, 2.55
def cam(t): k = t / 2.33; u = ease((t - .33) / .22); z = ease((t - .8) / 1.3); aim((.10 - .12 * k, .25, 1.18 + .06 * u), (SX + .04, 2.3, 1.02 + .36 * u + .05 * z), 68 + 28 * z, 2.0, 3.2)
def draw(t):
    m = talk(T0 + t)['open'] * snap(t, .84); u = ease((t - .37) / .2); row(SY); j = ease((t - .4) / .16) * (1 - .6 * ease((t - .9) / .8))
    def wet(F, o):
        v = max(0, t - .40); c = ap(o['head'], (10.6, 0, -7.2)) if v == 0 else A3((46 + 48 * v, -9 * v + 5 * wave(v, 1.4), 92 + 60 * v - 190 * v * v)); hanky(F, c, t)      # she throws the hanky away
        tears(F, o['head'], t, 1.4, 5, jet=u > .5)
    jump_up(t, 'sister', SX, SY, .37, st=.2, f=wet, open=min(1, 1.4 * m), lid=.10 + .4 * (1 - u) + .15 * m)
    sitter(t, 'deacon', SX - .62, SY + .03, -84, .3, .3, head=(-48 * j + 5 * wave(t, .4), 4 - 8 * j, -10 * j), lean=6 - 6 * j, hip=(0, -8 * j, 47), hands=((24, 11, 58), (24, -10, 58)) if j < .02 else (mix_((24, 11, 58), (24, 16, 88), j), mix_((24, -10, 58), (22, -12, 66), j)), palm=((.6, .6, -.5), (0, 0, -1)), lid=.02 + .9 * blink(t, .3, 1.5), brow=.8 * j)
    sitter(t, 'niece', SX + .62, SY, -97, .3, .7, cry=.9 if t < .4 else 0, head=(46 * j + 6 * wave(t, .5), 6 - 10 * j, 8 * j) if t >= .4 else (0, 14, 0), lid=.03 + .9 * blink(t, 1.2), brow=.7)
    mourners(t + .4, SY + 1.0, seed=1, who=('cousin', 'mother', 'preacher', 'niece'), x0=-1.05, dx=.68); mourners(t + 1.1, SY + 2.1, seed=2, who=('deacon', 'cousin', 'sister'), x0=-.85, dx=.8)
if __name__ == '__main__': import world as W; W.run(9, draw, cam)
