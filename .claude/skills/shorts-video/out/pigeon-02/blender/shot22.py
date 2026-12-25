"""I understood the geese."""
import world as W; from kit_p5 import *
BX, BY, HZ = -.125, 2.0, .545                                                                     # the head is at (BX + .13, HZ)
def swirl(F, E, r, a, col):
    """a slow spiral in the big pupil"""
    P = [(r * u * math.cos(a + 9.4 * u), r * u * math.sin(a + 9.4 * u)) for u in np.linspace(.12, 1, 22)]; w = [.09 * r * (1.2 - .6 * u) for u in np.linspace(0, 1, 22)]
    L = [(p[0] * (1 + q / max(.3, math.hypot(*p))), p[1] * (1 + q / max(.3, math.hypot(*p)))) for p, q in zip(P, w)]; K = [(p[0] * (1 - q / max(.3, math.hypot(*p))), p[1] * (1 - q / max(.3, math.hypot(*p)))) for p, q in zip(P, w)]
    for i in range(21): F.draw(mesh([L[i], L[i + 1], K[i + 1], K[i]], col, puff=.05, rings=1, jit=0), E, decal=True)
def draw(t):
    nod = pop(t, .42, .26, .05, .30) + .7 * pop(t, .98, .24, .04, .3); sw = wave(t, .35); hd = -5 + 3 * sw + 15 * nod; tr = 1.0
    def eye(F): swirl(F, chain(F.head, T(6.5 + .3, -57 + .2)), 4.6, -2.6 * t, '#b48cff')
    dove(BX, BY, 0, head=hd, lid=.30 + .07 * nod + .03 * sw, gaze=(.12, .08), pup=1.62, pink=.9, over=eye, puff=1.02, rot=1.5 * sw, step=1e-6)
    cx, cy, cz, R = BX + .135, BY - .02, HZ + .0, .225                                             # three geese as little planets: in front they pass under the eye, behind him over the tuft
    for i in range(3):
        a = 2 * math.pi * (i / 3 + .235 * t + .10); fr = math.sin(a); x = cx - R * math.cos(a); y = cy - .17 * fr; z = cz - .098 * fr + .006 * wave(t, .7, i / 3); left = fr < 0
        # front half (fr > 0): x grows with a -> flies right; back half: flies left
        hk = max(0, wave(t, 1.9, i * .37)) ** .6; goose(x, y, z, .135 if fr > 0 else .155, wave(t, 1.6, i / 3), honk=hk, neck=-10 * hk, head=-6 * hk, flip=left, key=f'pg{i}{int(left)}', lid=.45, tilt=(-6 if left else 6) * math.cos(a) * 1.5)
    col = [(1.0, .42, .72), (.58, .42, 1.0), (.25, .80, .88), (1.0, .70, .28)]
    cloud('back', 0, 7.5, .7, 3.2, 1.0, (1, .74, .84), 9, glow=.6)
    for i in range(14):                                                                       # dream light behind him, turning slowly
        a = 2 * math.pi * (i / 14 + .05 * t); r = (.34, .62)[i % 2] * (1 + .07 * wave(t, .5, i / 5)); cloud(f'dr{i}', r * math.cos(a), 3.0 + .05 * (i % 3), .55 + 1.25 * r * math.sin(a), .27 + .05 * (i % 3), .72, col[i % 4], i, glow=.55)
    for i in range(16):                                                                       # tiny sparks drifting up
        q = i * 2.399; u = (t * .25 + i * .173) % 1; x = BX + .40 * math.sin(q * 3.1) * .55; spark(f'spk{i}', x, 2.35, .26 + .55 * u + .1 * math.sin(q), (.012 + .006 * (i % 3)) * math.sin(math.pi * u) * (.65 + .35 * wave(t, 2.2, i * .3)))
def cam(t): aim((-.03 + .02 * t, .2, .62), (BX + .138, 2.0, HZ - .02), 172 + 9 * t, 1.78, 22)
def props(): grass([(-.3, 3.6, 1.1), (.5, 3.8, 1.1)])
if __name__ == '__main__': W.run(22, draw, cam, 'woods', props=props)
