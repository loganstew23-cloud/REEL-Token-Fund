"""Shot 11: So that's the wolf's block (.9). I pay my respects (2.0)."""
import world as W; from world import *; from kit_q3 import *
DX, DY = .33, 2.62; PX, PY = -.23, 2.10
def draw(t):
    # ---- the wolf: sits like a king, chin up, looks down at him; one slow nod back
    nod = pop(t, 2.16, .16, .1, .22); sn = pop(t, .62, .08, .05, .2); look = snap(t, .3, .16)
    c = dog(DX, DY, 2.05, yaw=5, sit=1, head=17 + 3 * wave(t, .5) - 30 * nod + 7 * sn, lid=.5 + .12 * look + .3 * nod - .1 * sn, brow=.5, gaze=(.8, .7), mouth=.12 + .5 * sn, tail=30 + 16 * wave(t, 1.5), breath=1.2 * wave(t, .8) + 1.5 * sn, feet=(0, .6, 0, 0))
    # ---- the pigeon: sizes him up in snaps, then the deep bow with a wing out
    bow = ease((t - 1.52) / .5); up = snap(t, .12) ; hd = 4 - 24 * up + 34 * snap(t, .55) - 30 * snap(t, .95) + 14 * snap(t, 1.3)
    L = min(1, .34 + .44 * ease((t - 1.72) / .2) + .6 * blink(t, .75))
    bird(PX, PY, 0, yaw=9, head=hd * (1 - bow) + 26 * bow, gaze=(1, lerp(-.5, .5, bow)), lid=0, over=lambda F: lidded(F, L), rot=33 * bow + 1.2 * wave(t, .6), bob=2 * bow, tail=-10 * bow + 2 * wave(t, .7), flap=-0 + 34 * bow, puff=1 + .015 * wave(t, .6))
    # ---- shorty waits behind with the bag, taps her foot
    x, y = .70, 3.25; tap = max(0, wave(t, 2.2)); hold = {}; P = dict(lean=-4 + 1.5 * wave(t, .7), head=6, bob=3, **foot('F', 10, 0, 3, -12 * tap), **foot('B', -8, 0, 3)); P.update(reach(14, 50 + 1.5 * wave(t, .9), P['lean'], 3)); P.update(reach(27, 56, P['lean'], 3, back=True))
    def ex(F, H): hold['p'] = wpt(F, (backhand('lady', P, True) @ [0, 0, 1])[:2], (x, y, 0), LH, z=F.t[0][..., 2].max()); bag(F, H, 1, 6 * wave(t, .9))
    person('lady', x, y, LH, flip=True, extra=ex, mouth=.1, smile=-.8, **P)
    leash(hold['p'], c, .10)
def cam(t): aim((-.12 + .03 * t, .15, .74 - .03 * t), (.025, 2.4, .32), 92 + 4 * t, 2.2, 6)
if __name__ == '__main__': W.run(11, draw, cam)
