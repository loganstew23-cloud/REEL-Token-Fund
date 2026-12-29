"""19: 'That's what the FUCK (.67) I'm saying': close on the ghost, the beak talks through the cloth, a wing under the cloth slaps the air, feathers pop out"""
from kit_r3 import *
T0 = 37.83; P = (-13, -10, 97.5)
def draw(t):
    box(); unc(t, st=.34, hip=(0, 0, 63 + .5 * wave(t, .3))); m = talk(T0 + t)['open']; w = ease((t - .30) / .2); s1 = ease((t - .62) / .07); r = ease((t - .92) / .14); s2 = ease((t - 1.17) / .08)
    arm = -62 + 112 * w - 92 * s1 + 66 * r - 74 * s2 + ring_out(t, .69, 9, 6, 7) + ring_out(t, 1.25, 7, 6, 7); on = t > .30; hit = bump(t, .64, .06, .16) + .7 * bump(t, 1.18, .06, .16)
    turn = 14 * snap(t, .12) - 30 * snap(t, .40) + 20 * snap(t, .64) - 18 * snap(t, .95) + 22 * snap(t, 1.2) + 2 * wave(t, 1.1)
    put('g', lambda F: (spook(F, open=min(1, 1.25 * m), t=t, turn=turn, tall=1.10 - .05 * hit + .01 * wave(t, 1), flare=.95 + .25 * hit, lean=1 + 4 * hit + 2 * m, arms=(None, arm if on else None)), ghost_feet(F, (8, 7, 0), (10, -7, 0)), feathers(F, t - .66, (17, -36, 20), 5, 2), feathers(F, t - 1.2, (17, -36, 18), 3, 2)), *bp(*P), -76)
    guy(t, 3.85, x=-.98, st=.32, hip=(0, 0, 60), lean=-6 + wave(t, .6), head=(12 + 2 * wave(t, 9), 2 - 4 * hit, 4 * wave(t, .5)), lid=.0 + .9 * blink(t, .55, 1.45), brow=1.1, hands=((24, 27, 106 + wave(t, 8)), (20, -30, 84)))
    row(4.5, 200, -1.25); row(5.45, 330, -.9)
    for i, (w_, x, y) in enumerate((('sister', -1.02, 4.5), ('cousin', -1.55, 4.5), ('mother', -.30, 5.45), ('deacon', -.95, 5.45), ('niece', -1.6, 5.45))): scared(t, i, w_, x, y)
def scared(t, i, w, x, y, g=1): sitter(t, w, x, y, -90, .4, .4 * i, name=f'm{i}', head=(20 * (1 - g) + 6 * g + 3 * wave(t, .5, i), 6 - 10 * g + g * wave(t, 7, i), 0), lean=7 - 13 * g, brow=g, lid=.06 + .9 * blink((t + .4 * i) % 1.9, .5), hands=((22, 10 + 6 * g, 58 + 32 * g + g * wave(t, 7, i)), (22, -10 - 6 * g, 58 + 32 * g - g * wave(t, 7, i))), palm=((0, 0, -1), (0, 0, -1)) if g < .5 else ((1, 0, .2), (1, 0, .2)))
def cam(t): k = t / 1.75; aim((.30 - .04 * k, .30 + .10 * k, 1.36), (-.215, 2.1, 1.33), 98 + 6 * k, 1.85, 4)
if __name__ == '__main__': import world as W; W.run(19, draw, cam, place='church', fill=(1.6, -32, 26))
