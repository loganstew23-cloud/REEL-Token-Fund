"""14: "Girl, it's Tuesday." (T0 19.67) Pink light. He slaps both wings over his eyes on 'girl' (.09), the beak pokes out between them and scolds; on 'Tuesday' (.73) the feathers of one wing part like fingers: one huge eye looks"""
from kit_r2 import *
T0 = 19.67; GIRL, TUE = .09, .73
def cover(F, o, sg, k, gap=0, S=.5, trem=0):
    """wing sg over its own eye. k 0 beside the head .. 1 over the eye; gap 0..1 = the feathers part and the eye looks through"""
    H = o['head']; h = lambda *p: ap(H, p); out = (1 - k)
    wr = h(1.05 + .3 * out, sg * (1.22 + 1.5 * out), -1.0 - .9 * out); nrm = np.array(H[:3, :3] @ A3((.92, .38 * sg, .10))); nrm = nrm / np.linalg.norm(nrm)
    tips = []
    for j, (y, z, dx) in enumerate(((1.22, .52, .0), (.98, .84, .08), (.70, .88, .16), (.42, .66, .24))):
        g = gap * ((.70, .72, -.06, .06)[j]); gz = gap * ((-.35, -.02, -1.0, -.95)[j]); tips.append(h(1.02 - .30 * (y - 1.0) + dx + .25 * out + trem * .01 * (j - 1), sg * (y + g + 1.0 * out), z + gz - .9 * out))
    return arm(F, o, sg, wr, tips, pole=(.1, 1.0, -.35), l=(29, 27), nrm=nrm, w=5.6)
def draw(t):
    heaven(hole=(0, 130, 120), seed=5, n=50, tint=(1.0, .62, .80)); m = talk(T0 + t)['open']; k = snap(t, GIRL - .07, .11); hit = lag(t, GIRL + .04, 5, 8); g = snap(t, TUE, .12); lk = snap(t, 1.12, .08)
    def f(F):
        i0 = len(F.P); o = hero(F, .5, open=m, pitch=2 - 3 * m, puff=1 + .04 * g, head=(3 * wave(t, .7) * (1 - g) + 7 * snap(t, .42) * (1 - g) - 19 * g, 7 - 8 * hit - 6 * g - 3 * m, 4 * snap(t, .42) - 9 * g), hx=(0, 1.5 * g), lid=.36 * (1 - k) + (.9 * k) * (1 - g) + .02, tuft=1.3 * g, st=.042); unwing(F, i0, 0); unwing(F, i0, 1)
        g > .05 and eyes(F, o['head'], .40 + .30 * ease((t - TUE - .06) / .16) - .05 * hop((t - 1.12) / .16), (-.35 + .5 * lk, -.02), only=1, r=.357)
        for sg in (1, -1): cover(F, o, sg, k - .04 * abs(hit), g * (sg > 0), trem=wave(t, 9) * (1 - g))
    put('hero', f, 0, 1.55, .008, -90)
def cam(t): k = t / 1.5; aim((.05 - .02 * k, .66 + .06 * snap(t, TUE, .5), .48), (.0, 1.5, .405), 82 + 9 * snap(t, TUE, .14), .72, 6)
def pink(): lamp('pink', (.35, .75, .75), 10, (1, .16, .45), .25); lamp('pink2', (-.5, 1.9, .7), 6, (1, .25, .6), .2)
if __name__ == '__main__': import world as W; W.run(14, draw, cam, place='cloud', props=pink)
