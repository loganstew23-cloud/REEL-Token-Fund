"""26: You said you was going to the STORE (.2-1.2), Kevin (1.5). Beak to beak on the stump. Kevin digs the shopping bag out from behind himself: empty, a moth lives in it."""
from kit_p6 import *
KY, KZ = 2.3, .47; TAKE, SHOW = .80, 1.30
def props(): model('tree_stump_01', (0, KY + .1, 0), 0)
def draw(t):
    # ours: tall, dead still, leans in with small snaps; at the end the lid drops
    st = snap(t, .62) * .5 + snap(t, 1.62) * .5; lo = snap(t, 1.74, .12)
    fowl(-.27, KY - .06, KZ - .02, key='hero26', rot=-12 + 13 * st, head=4 - 7 * st, bob=-2, lid=.30 + .26 * lo - .1 * snap(t, .02), gaze=(1, 0), step=.0, puff=1 + .012 * wave(t, .6))
    # Kevin: leans away, eye slides off, turns round, comes back with the bag in the beak
    dig = ease((t - TAKE) / .16) * (1 - ease((t - SHOW) / .16)); got = t > (TAKE + SHOW) / 2 + .05; sh = snap(t, SHOW + .02, .14); off = snap(t, .34, .16); sway = 9 * math.exp(-3.5 * max(0, t - SHOW)) * math.sin(14 * (t - SHOW)) * sh
    def bag(F):
        if got: b = F.head @ np.array([31, -50, 1.0]); sack(F, chain(T(b[0], b[1]), Rot(sway * (1 if sh else 0))), 2.2)
    kev(.225, KY, KZ, key='kevb' if got else 'keva', red=1, flip=True, lid=.42 - .22 * pop(t, .06, .06, .2, .1), turn=1 - 1.8 * dig if t < 1.2 or dig > .02 else 1, rot=-9 * off - 4 * sh, head=6 - 6 * off + 26 * dig - 8 * sh, gaze=(1 - 1.9 * off * (1 - .55 * sh), -.5 * off), over=bag)
    if t > SHOW + .18:
        u = t - SHOW - .18; moth(.05 - .05 * math.sin(9 * u) - .12 * u, KY - .20, KZ + .22 + .75 * u, t, .56, r=14 * math.sin(11 * u))
    q = snap(t, .5, .5) - snap(t, 1.35, .5); person('sunny', -.43, 4.6, 1.7, **{**HIGH, 'gaze': (1, 0)}, **sit(armF=40, elbF=-60, armB=40, elbB=-60, head=4 + 3 * q))
def cam(t): aim((.55 - .04 * t, -.55 + .05 * t, .70), (.015, KY, .75), 156, 2.88, 9)
if __name__ == '__main__': W.run(26, draw, cam, 'woods', props=props)
