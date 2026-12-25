"""27: So I stayed a week (.1-.8). Or a hour (1.25-1.8). He sways with them; the sun runs over him; he has no idea."""
import world as W; from world import *; from kit_p2 import *
from kit_q3 import reach
SX, SY, SZ = -.05, 1.32, .215
def draw(t):
    s_ = bpy.data.objects['sun']; k = 1 - (1 - min(1, t / 1.0)) ** 1.6; s_.rotation_euler = (math.radians(48 + 14 * abs(2 * k - 1)), 0, math.radians(-95 + 150 * k)); s_.data.color = [a + (b - a) * abs(2 * k - 1) ** 3 for a, b in zip((1, .92, .8), (1, .62, .34))]
    r = lambda o=0: wave(t, .55, .05 + o)                                                    # one slow rhythm for all three
    mv = 1 - ease((t - 1.12) / .15); up_ = snap(t, 1.22); us = snap(t, 1.80)
    # moss: beard, hand on the knee, nods; sunny: arms float over her head
    L = -2 + 6 * r(); person('moss', -.66, 3.0, 1.8, 0, key='mo', **{**HIGH, **sit(lean=L, head=5 * r(-.06) + 7 * pop(t, 1.35, .3, .2, .4), **reach(22, 29, L, 37, 'moss'), **reach(29, 28, L, 37, 'moss', True), lid=.5 + .3 * pop(t, .9, .2, .1, .2), gaze=(1, .4), mouth=.1)})
    N = 2 - 8 * r(); person('sunny', .73, 3.1, 1.7, 0, key='su', flip=True, **{**HIGH, **sit(lean=N, head=-5 * r(-.06) + 4, armF=16 + 5 * r(.12), elbF=-116 + 5 * r(.2), wrF=-10, armB=176 - 16 * r(.1), elbB=-12 + 22 * r(.25), wrB=20 * r(.35), gaze=(1, .4), mouth=.1 + .25 * pop(t, .5, .3, .4, .4))})
    sw = r(); hd = 8 * wave(t, .55, -.02) * mv - 46 * (up_ - us) - 4 * us; shrug = pop(t, 1.92, .12, .12, .2)
    def over(F): headband(F, t * .3, .15)
    hero2(SX + .018 * sw * mv, SY, SZ - .070, rot=7 * sw * mv, head=hd, turn=1 - .30 * us, gaze=(1 - .7 * us, -.6 * (up_ - us)), lid=(.50 + .05 * sw) * (1 - .4 * (up_ - us)) + .30 * blink(t, 1.62), legs=False, key='hero', bob=-3 * shrug, puff=1.03 + .02 * wave(t, .55, .3) + .05 * shrug, flap=24 * shrug, over=over)
    F = Fig('dz')                                                                            # flowers come up round his seat while he "stays a week"
    for n, (a, l, c) in enumerate(((-50, 15, '#fffaf2'), (-41, 25, '#ff9cc6'), (40, 14, '#ffd21c'), (49, 26, '#fffaf2'), (57, 12, '#ff9cc6'))):
        g = ease((t - .08 - .11 * n) / .3); m = chain(T(a, 0), Rot(8 * r(.1 * n))); l2 = l * g + .4; F.draw(M('p2st', [(-.8, 0), (.8, 0), (.6, -10), (-.6, -10)], '#4f8434', puff=.5, rings=1), chain(m, S(1, l2 / 10))); daisy(F, chain(m, T(0, -l2)), .1 + 1.15 * g, c)
    F.build('dz', (SX, SY - .12, 0), .60)
    smoke('sm', t + 6, -.15, 4.6, .5, rate=4, life=3.0, rise=.34, r=(.04, .20), alpha=.30, drift=.22, seed=2)
def cam(t): aim((-.03 + .04 * t, -.42, .64), (.02 + .01 * t, 1.6, .73), 61 + 1.0 * t, 1.75, 6)
def props():
    cushion('cu1', SX, SY + .02, -.005, .56, .46, .125, ['#ff3d8b', '#ffcf24', '#ff7a1c', '#38c6d8'], 1); cushion('cu2', SX + .02, SY + .02, .105, .46, .40, .12, ['#7b3fe0', '#18c5c0', '#f7e23c'], 4, 30); grass([(-.95, 2.1, .9), (.95, 2.0, .9), (-.45, 1.55, .6), (.48, 1.6, .7), (0, 4.6, 1), (-1.9, 4.4, 1), (1.9, 4.6, 1.1)])
if __name__ == '__main__': W.run(27, draw, cam, 'woods', props=props)
