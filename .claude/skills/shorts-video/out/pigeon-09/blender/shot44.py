"""44: He said, yeah, you ain't even tip (T0 64.83). Over the hero's shoulder: KEVIN sucks in the rest of the fry, says it dead flat (his beak talks from .65 on), holds out an open wing on 'tip' (1.87): empty, a moth flies out of it. The hero's beak stays shut"""
from kit_r6 import *
T0 = 64.8333; KP, HP = (.118, 2.30, TOP, -99), (-.262, 1.74, TOP, 58)
def cam(t): k = ease(t / 2.3); aim((.02 + .03 * k, .60 + .10 * k, 1.27 - .02 * k), (.022 + .012 * k, 2.2, 1.125), 110 + 8 * k, 1.62 - .10 * k, 7)
def mothpos(t):                                                             # world: out of the palm, in loops past his face and away
    u = max(0, t - 1.82); return A3((-.012 - .02 * u + .022 * math.sin(17 * u), 2.05 - .10 * u, 1.05 + .62 * u + .025 * math.sin(15 * u)))
def draw(t):
    m = talk(T0 + t)['open'] if t > .62 else 0; dinner(t, plate=0, vase=0, men=0, seat=0); guests(t, ((1.75, 5.6, 1), (-1.02, 5.3, 0)))
    suck = ease((t - .04) / .30); gulp = bump(t, .44, .08, .14); up = ease((t - 1.44) / .22); op = snap(t, 1.77, .10); w = boing(t, 1.88, 4, 7)
    def kev(F):
        to = key(t, (1.40, (16, -21, -8)), (1.66, (36, -20, 3)), (1.76, (36, -20, 4)), (1.90, (39, -24, 11))); to = (to[0], to[1], to[2] - 2.2 * w)
        arm = dict(to=to, dirn=(.80 - .22 * op, -.05 - .55 * op, .60 - .48 * op), flat=1, pn=(.78, .28, .62), pad='#c9b8b4', fan=.75 * op, grip=1.1 - 1.2 * op, l=(34, 38), n=5, pole=(-.3, -.8, -.5)) if t > 1.40 else None
        o = bird(F, 'kevin', arms=(None, arm), hair=.92 + .10 * wave(t, .9) + .25 * boing(t, .52, 6, 5), st=.04, open=max(m, .16 * bump(t, .02, .05, .26), .05 * abs(wave(t, 3)) * (t < .4)), lid=max(.55 - .10 * m, .97 * blink(t, .60, 1.62)) + .08 * op,
                 head=(3 - 9 * snap(t, .70) + 13 * snap(t, 1.34) - 4 * snap(t, 1.86), 1 - 7 * gulp + 5 * snap(t, .72, .08) * (1 - snap(t, .95, .2)) - 2.5 * m, 6 * snap(t, 1.34) - 13 * op), hx=(2 * op, -1.5 * gulp), puff=1.12 + .02 * wave(t, .6), pitch=2 * wave(t, .4) + 3 * up)
        suck < .99 and fry(F, o['head'] @ Tr(1.42 - .9 * suck, .08, -.18) @ Rz(16 * (1 - suck)) @ Ry(6 + 9 * wave(t, 6) * (1 - suck)), 1.05 * (1 - suck) + .55, .085)
        return o
    o = put('kev', kev, *KP); mp = mothpos(t)
    hy = -4 + 5 * wave(t, .5) - 20 * snap(t, 1.62) - 4 * snap(t, 1.92) - 16 * snap(t, 2.12); hpit = -3 + 13 * snap(t, 1.62) - 16 * snap(t, 1.98) - 12 * snap(t, 2.16)      # looks at him, down at the wing, up after the moth
    put('hero', lambda F: bird(F, head=(hy, hpit, 5 * wave(t, .37)), lid=.10 + .85 * blink(t, 1.22), st=.05, tuft=.2 * bump(t, .72, .06, .3), tail=4 * wave(t, .6), puff=1 + .02 * wave(t, 1.2)), *HP)
    if t > 1.80:
        u = t - 1.82; put('moth', lambda F: moth(F, Rz(-60 + 50 * math.sin(9 * u)) @ Ry(-38) @ Rx(20 * math.sin(13 * u)), t, 1.0 * ease(.35 + u * 7)), *mp, 0); put('dust', lambda F: dust(F, (0, 0, 0), t - 1.80, 13, 3, 1.1), -.01, 2.05, 1.03)
if __name__ == '__main__': W.run(44, draw, cam, fill=(1.5, -20, 24))
